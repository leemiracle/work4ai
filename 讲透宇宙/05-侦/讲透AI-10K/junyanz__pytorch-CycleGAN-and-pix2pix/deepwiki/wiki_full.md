# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the pytorch-CycleGAN-and-pix2pix repository, a PyTorch implementation for image-to-image translation tasks. This repository supports two primary algorithms: **CycleGAN** for unpaired image translation and **pix2pix** for paired image translation. The overview explains the system architecture, major components, and how they interact to enable training and inference workflows.

For specific implementation details of individual components, refer to:
- Configuration parameters: [Configuration System](#2)
- Model implementations: [Models](#3)
- Network architectures: [Network Architecture](#4)
- Dataset handling: [Datasets](#5)
- Training procedures: [Training](#6)
- Testing procedures: [Testing](#7)

**Sources**: [README.md:1-21]()

## Supported Algorithms

The repository implements two distinct image-to-image translation algorithms, each suited for different data availability scenarios:

| Algorithm | Data Requirement | Primary Use Cases | Model Class |
|-----------|-----------------|-------------------|-------------|
| **CycleGAN** | Unpaired images from two domains | Style transfer, domain adaptation (e.g., horse↔zebra, photo↔painting) | `CycleGANModel` |
| **pix2pix** | Paired input-output images | Supervised translation (e.g., edges→photos, labels→images, colorization) | `Pix2PixModel` |

### CycleGAN

CycleGAN enables translation between two image domains without paired examples by enforcing cycle consistency: translating from domain A to B and back to A should recover the original image. The model uses two generators (`G_A`, `G_B`) and two discriminators (`D_A`, `D_B`).

### pix2pix

pix2pix performs conditional image-to-image translation using paired training data. It employs a single generator-discriminator pair with L1 reconstruction loss weighted at 100:1 relative to the adversarial loss, encouraging output fidelity to ground truth.

**Sources**: [README.md:13-43](), [README.md:127-180]()

## Repository Structure

The codebase is organized into five major subsystems:

```
pytorch-CycleGAN-and-pix2pix/
├── train.py                    # Training entry point
├── test.py                     # Testing/inference entry point
├── options/                    # Configuration system
│   ├── base_options.py        # Common configuration
│   ├── train_options.py       # Training-specific config
│   └── test_options.py        # Testing-specific config
├── models/                     # Model implementations
│   ├── base_model.py          # Abstract model base class
│   ├── cycle_gan_model.py     # CycleGAN implementation
│   ├── pix2pix_model.py       # pix2pix implementation
│   ├── test_model.py          # Inference-only model
│   ├── colorization_model.py  # Colorization variant
│   └── networks.py            # Network architectures
├── data/                       # Dataset system
│   ├── __init__.py            # Dataset factory
│   ├── base_dataset.py        # Abstract dataset base
│   ├── aligned_dataset.py     # Paired images
│   ├── unaligned_dataset.py   # Unpaired images
│   └── colorization_dataset.py # Lab color space conversion
└── util/                       # Utilities
    ├── visualizer.py          # Display and logging
    ├── image_pool.py          # GAN training buffer
    └── util.py                # Helper functions
```

**Sources**: [README.md:256-261]()

## System Architecture

### Component Hierarchy

The following diagram shows how the major subsystems are structured hierarchically, with entry points at the top orchestrating the configuration, model, and data systems:

```mermaid
graph TB
    subgraph "Entry Points"
        train_py["train.py"]
        test_py["test.py"]
    end
    
    subgraph "Configuration Layer"
        BaseOptions["BaseOptions<br/>(base_options.py)"]
        TrainOptions["TrainOptions<br/>(train_options.py)"]
        TestOptions["TestOptions<br/>(test_options.py)"]
    end
    
    subgraph "Model Layer"
        BaseModel["BaseModel<br/>(base_model.py)"]
        CycleGANModel["CycleGANModel<br/>(cycle_gan_model.py)"]
        Pix2PixModel["Pix2PixModel<br/>(pix2pix_model.py)"]
        TestModel["TestModel<br/>(test_model.py)"]
        ColorizationModel["ColorizationModel<br/>(colorization_model.py)"]
        networks_py["networks.py<br/>(Generator & Discriminator<br/>architectures)"]
    end
    
    subgraph "Data Layer"
        BaseDataset["BaseDataset<br/>(base_dataset.py)"]
        data_init["data/__init__.py<br/>(create_dataset factory)"]
        AlignedDataset["AlignedDataset<br/>(aligned_dataset.py)"]
        UnalignedDataset["UnalignedDataset<br/>(unaligned_dataset.py)"]
        ColorizationDataset["ColorizationDataset<br/>(colorization_dataset.py)"]
    end
    
    subgraph "Utility Layer"
        Visualizer["Visualizer<br/>(visualizer.py)"]
        ImagePool["ImagePool<br/>(image_pool.py)"]
    end
    
    train_py --> TrainOptions
    test_py --> TestOptions
    TrainOptions --> BaseOptions
    TestOptions --> BaseOptions
    
    train_py --> data_init
    test_py --> data_init
    
    train_py --> BaseModel
    test_py --> BaseModel
    
    BaseModel --> networks_py
    CycleGANModel --> BaseModel
    Pix2PixModel --> BaseModel
    TestModel --> BaseModel
    ColorizationModel --> Pix2PixModel
    
    data_init --> BaseDataset
    AlignedDataset --> BaseDataset
    UnalignedDataset --> BaseDataset
    ColorizationDataset --> BaseDataset
    
    train_py --> Visualizer
    CycleGANModel --> ImagePool
    
    BaseOptions --> BaseModel
    BaseOptions --> BaseDataset
```

**Diagram: System Component Hierarchy**

This architecture follows a polymorphic design pattern where abstract base classes (`BaseOptions`, `BaseModel`, `BaseDataset`) define interfaces that concrete implementations extend. The entry points (`train.py`, `test.py`) orchestrate these components through factory functions.

**Sources**: [README.md:256-261](), High-Level Diagram 1

### Model Selection Flow

The `--model` command-line flag determines which model class is instantiated, automatically configuring appropriate architectures, datasets, and loss functions:

```mermaid
graph TD
    CLI["Command Line:<br/>--model flag"] --> create_model["models/__init__.py:<br/>create_model()"]
    
    create_model --> cycle_gan{"model == 'cycle_gan'"}
    create_model --> pix2pix{"model == 'pix2pix'"}
    create_model --> test{"model == 'test'"}
    create_model --> colorization{"model == 'colorization'"}
    
    cycle_gan -->|instantiate| CycleGANModel["CycleGANModel"]
    pix2pix -->|instantiate| Pix2PixModel["Pix2PixModel"]
    test -->|instantiate| TestModel["TestModel"]
    colorization -->|instantiate| ColorizationModel["ColorizationModel"]
    
    CycleGANModel --> CG_nets["2x Generators: netG_A, netG_B<br/>2x Discriminators: netD_A, netD_B"]
    Pix2PixModel --> P2P_nets["1x Generator: netG<br/>1x Discriminator: netD"]
    TestModel --> Test_nets["1x Generator: netG<br/>(inference only)"]
    ColorizationModel --> Col_nets["Inherits Pix2Pix<br/>Lab color space"]
    
    CycleGANModel --> CG_data["UnalignedDataset<br/>(unpaired images)"]
    Pix2PixModel --> P2P_data["AlignedDataset<br/>(paired images)"]
    TestModel --> Test_data["SingleDataset<br/>(one direction)"]
    ColorizationModel --> Col_data["ColorizationDataset<br/>(RGB to Lab)"]
    
    CycleGANModel --> CG_loss["GAN Loss + Cycle Consistency<br/>+ Identity (optional)"]
    Pix2PixModel --> P2P_loss["GAN Loss + L1 (lambda=100)"]
    TestModel --> Test_loss["No loss (inference)"]
    ColorizationModel --> Col_loss["GAN + L1 in Lab space"]
```

**Diagram: Model Selection and Configuration**

The factory function `create_model()` in [models/\_\_init\_\_.py]() instantiates the appropriate model class based on the `--model` option. Each model automatically configures its required networks, appropriate dataset types, and loss functions.

**Sources**: README.md High-Level Diagram 4

## Major Subsystems

### 1. Configuration System (options/)

The configuration system uses an inheritance hierarchy to manage command-line arguments:

- **`BaseOptions`** ([options/base_options.py]()): Defines common parameters shared across training and testing (model type, dataset paths, GPU settings, network architectures)
- **`TrainOptions`** ([options/train_options.py]()): Extends `BaseOptions` with training-specific parameters (learning rate, batch size, number of epochs, display frequency)
- **`TestOptions`** ([options/test_options.py]()): Extends `BaseOptions` with testing-specific parameters (number of test samples, phase, evaluation settings)

Configuration is parsed when scripts invoke `.parse()` method, which processes command-line arguments and performs validation.

**Sources**: [README.md:256-261](), High-Level Diagram 1

### 2. Model System (models/)

The model system implements a template method pattern:

```mermaid
graph TB
    BaseModel["BaseModel (Abstract)<br/>base_model.py"]
    
    BaseModel --> setup["setup()<br/>Create networks, schedulers"]
    BaseModel --> save_load["save_networks()<br/>load_networks()"]
    BaseModel --> optimize["optimize_parameters()<br/>(abstract)"]
    BaseModel --> forward_method["forward()<br/>(abstract)"]
    BaseModel --> set_input["set_input()<br/>(abstract)"]
    
    CycleGANModel["CycleGANModel<br/>cycle_gan_model.py"]
    Pix2PixModel["Pix2PixModel<br/>pix2pix_model.py"]
    TestModel["TestModel<br/>test_model.py"]
    
    BaseModel --> CycleGANModel
    BaseModel --> Pix2PixModel
    BaseModel --> TestModel
    
    CycleGANModel --> CG_forward["forward()<br/>Generate fake_B, fake_A<br/>Cycle rec_A, rec_B"]
    CycleGANModel --> CG_optimize["optimize_parameters()<br/>Update D_A, D_B<br/>Update G_A, G_B"]
    
    Pix2PixModel --> P2P_forward["forward()<br/>Generate fake_B"]
    Pix2PixModel --> P2P_optimize["optimize_parameters()<br/>Update netD<br/>Update netG"]
    
    TestModel --> Test_forward["forward()<br/>Generate fake output"]
    TestModel --> Test_optimize["optimize_parameters()<br/>(no-op)"]
```

**Diagram: Model System Class Hierarchy**

`BaseModel` provides infrastructure for network management, checkpoint I/O, optimizer initialization, and distributed training support. Concrete models implement abstract methods `forward()`, `set_input()`, and `optimize_parameters()` to define their specific training logic.

**Sources**: [README.md:256-261](), High-Level Diagram 1

### 3. Network Architecture (models/networks.py)

The [models/networks.py]() module provides factory functions and network definitions:

- **Generator Architectures**: 
  - `ResnetGenerator`: ResNet-based with residual blocks
  - `UnetGenerator`: U-Net with skip connections
- **Discriminator Architectures**:
  - `NLayerDiscriminator`: PatchGAN discriminator
  - `PixelDiscriminator`: 1x1 PatchGAN (PixelGAN)
- **Loss Functions**:
  - `GANLoss`: Supports vanilla, LSGAN, WGAN-GP objectives
- **Initialization**: `init_net()` applies weight initialization (normal, xavier, kaiming, orthogonal)

**Sources**: [README.md:256-261](), High-Level Diagram 1

### 4. Data System (data/)

The data system mirrors the model hierarchy:

```mermaid
graph LR
    create_dataset["data/__init__.py:<br/>create_dataset()"]
    CustomDatasetDataLoader["CustomDatasetDataLoader<br/>(wraps DataLoader)"]
    
    create_dataset --> CustomDatasetDataLoader
    
    CustomDatasetDataLoader --> BaseDataset["BaseDataset<br/>(abstract)"]
    
    BaseDataset --> AlignedDataset["AlignedDataset<br/>Paired images<br/>A and B concatenated"]
    BaseDataset --> UnalignedDataset["UnalignedDataset<br/>Unpaired images<br/>Separate A and B dirs"]
    BaseDataset --> SingleDataset["SingleDataset<br/>One domain only"]
    BaseDataset --> ColorizationDataset["ColorizationDataset<br/>RGB to Lab conversion"]
    
    get_transform["base_dataset.py:<br/>get_transform()"]
    
    AlignedDataset --> get_transform
    UnalignedDataset --> get_transform
    SingleDataset --> get_transform
    ColorizationDataset --> get_transform
```

**Diagram: Data System Factory Pattern**

The `create_dataset()` factory function instantiates the appropriate dataset class based on `--dataset_mode` option. `CustomDatasetDataLoader` wraps PyTorch's `DataLoader` and supports distributed training via `DistributedSampler`. The `get_transform()` function provides configurable preprocessing pipelines (resize, crop, flip, normalization).

**Sources**: [README.md:256-261](), High-Level Diagram 1

### 5. Utilities (util/)

Key utility modules:

- **`Visualizer`** ([util/visualizer.py]()): Handles display and logging to Weights & Biases, Visdom, and HTML reports. Coordinates with distributed training to ensure only rank 0 process logs.
- **`ImagePool`** ([util/image_pool.py]()): Maintains a buffer of previously generated images for discriminator training, improving GAN stability.
- **Helper Functions** ([util/util.py]()): Provides image processing utilities (`tensor2im`, `save_image`), directory management, and distributed training initialization.

**Sources**: [README.md:256-261](), High-Level Diagram 1

## Training vs. Testing Workflows

The repository supports two distinct execution paths:

```mermaid
graph TB
    subgraph "Training Workflow"
        T1["train.py:<br/>main()"]
        T2["TrainOptions.parse()"]
        T3["create_dataset()<br/>(UnalignedDataset)"]
        T4["create_model()<br/>(CycleGANModel)"]
        T5["Training Loop:<br/>for epoch, for data"]
        T6["model.set_input(data)"]
        T7["model.optimize_parameters()"]
        T8["visualizer.display_current_results()"]
        T9["model.save_networks('latest')"]
        T10["model.update_learning_rate()"]
        
        T1 --> T2 --> T3 --> T4 --> T5
        T5 --> T6 --> T7 --> T8
        T5 --> T9
        T5 --> T10
    end
    
    subgraph "Testing Workflow"
        S1["test.py:<br/>main()"]
        S2["TestOptions.parse()"]
        S3["create_dataset()<br/>(AlignedDataset)"]
        S4["create_model()<br/>(TestModel)"]
        S5["model.setup()<br/>model.load_networks()"]
        S6["Testing Loop:<br/>for data"]
        S7["model.set_input(data)"]
        S8["model.test()<br/>(forward only)"]
        S9["save_images()<br/>to results_dir"]
        S10["Generate HTML"]
        
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
        S6 --> S7 --> S8 --> S9
        S6 --> S10
    end
```

**Diagram: Training and Testing Execution Paths**

**Training** ([train.py]()): Iterates over epochs and batches, performs forward and backward passes through `optimize_parameters()`, visualizes intermediate results, saves checkpoints periodically, and adjusts learning rate via schedulers.

**Testing** ([test.py]()): Loads pre-trained checkpoints, performs forward passes only (no gradient computation), saves generated images to disk, and produces HTML visualization reports.

**Sources**: [README.md:127-180](), High-Level Diagram 2

## Data Flow Pipeline

The complete data flow from disk to model and back to visualization:

```mermaid
graph TB
    A["Image files<br/>(datasets/)"]
    B["make_dataset()<br/>Scan directories"]
    C["Dataset.__getitem__()"]
    D["PIL.Image.open()"]
    E["get_transform()<br/>Resize, crop, flip"]
    F["ToTensor + Normalize<br/>to [-1, 1]"]
    G["DataLoader<br/>Batch and shuffle"]
    H{"Distributed<br/>Training?"}
    I["DistributedSampler"]
    J["model.set_input()"]
    K["model.forward()<br/>Generator output"]
    L["model.optimize_parameters()<br/>Backward pass"]
    M["visualizer.display_current_results()"]
    N["tensor2im()<br/>Denormalize to [0, 255]"]
    O["save_image()<br/>Write to disk/W&B"]
    
    A --> B --> C --> D --> E --> F --> G --> H
    H -->|Yes| I --> J
    H -->|No| J
    J --> K --> L --> M --> N --> O
```

**Diagram: Complete Data Flow Pipeline**

Images flow from disk through the dataset pipeline (discovery, loading, transformation, batching), into the model for processing (forward, backward), and finally to the visualization system for display and logging.

**Sources**: High-Level Diagram 5

## Key Features

### Multi-GPU Distributed Training

The repository supports distributed data parallel (DDP) training across multiple GPUs on a single machine using PyTorch's native DDP:

- Launch with: `torchrun --nproc_per_node=4 train.py ...`
- Requires synchronized batch normalization: `--norm sync_batch` or `--norm sync_instance`
- Environment variables `WORLD_SIZE` and `LOCAL_RANK` control process configuration
- Only rank 0 process saves checkpoints and logs to prevent I/O contention
- Gradient synchronization occurs automatically via NCCL backend

**Sources**: [README.md:235-237](), High-Level Diagram 6

### Visualization and Monitoring

The system provides multiple visualization backends:

- **Weights & Biases**: Real-time training metrics via `--use_wandb`
- **Visdom**: Legacy visualization server support via `--display_id > 0`
- **HTML Reports**: Static visualizations saved to `checkpoints/{name}/web/`

All visualization is coordinated by `Visualizer` class, which handles distributed training by ensuring only rank 0 logs.

**Sources**: [README.md:135-142](), [README.md:162-169]()

### Pre-trained Models

The repository includes download scripts for pre-trained CycleGAN and pix2pix models:

- CycleGAN models: `./scripts/download_cyclegan_model.sh <model_name>`
- pix2pix models: `./scripts/download_pix2pix_model.sh <model_name>`
- Pre-trained weights saved to `./checkpoints/{name}_pretrained/`
- Testing requires matching network architecture flags (`--netG`, `--norm`, `--no_dropout`)

**Sources**: [README.md:182-233]()

### Extensibility

The codebase provides template files for custom extensions:

- **Model Template**: [models/template_model.py]() demonstrates implementing custom model classes
- **Dataset Template**: [data/template_dataset.py]() demonstrates implementing custom dataset classes

Custom implementations should inherit from `BaseModel` and `BaseDataset` respectively and implement required abstract methods.

**Sources**: [README.md:255-257]()

## Next Steps

For detailed information on specific subsystems:

- **Getting Started**: See [Installation and Setup](#1.1) and [Quick Start](#1.2)
- **Configuration**: See [Configuration System](#2) for command-line options
- **Model Details**: See [Models](#3) for implementation details of each model type
- **Network Architectures**: See [Network Architecture](#4) for generator and discriminator designs
- **Dataset Preparation**: See [Datasets](#5) for data organization and preprocessing
- **Training**: See [Training](#6) for training procedures and best practices
- **Evaluation**: See [Testing](#7) and [Evaluation](#10) for inference and metrics

**Sources**: [README.md:1-261]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)

</details>



This document outlines the process of installing the pytorch-CycleGAN-and-pix2pix framework and setting up the necessary environment to run CycleGAN and pix2pix models. After completing these steps, you will be ready to train and test image-to-image translation models. For information about quick start examples, see [Quick Start](#1.2).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux or macOS |
| Python | Version 3 (3.8 recommended) |
| GPU (optional but recommended) | NVIDIA GPU with CUDA and CuDNN support |

While the code can run on CPU-only machines, a CUDA-capable GPU is strongly recommended for reasonable training times.

Sources: [README.md:91-94]()

## Installation Methods

The pytorch-CycleGAN-and-pix2pix framework can be installed using several methods. Choose the one that best fits your environment and preferences.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Clone Repository"] --> B["Choose Installation Method"]
        B --> C["pip install"]
        B --> D["Conda environment"]
        B --> E["Docker"]
        B --> F["Repl.it"]
        
        C --> G["pip install -r requirements.txt"]
        D --> H["conda env create -f environment.yml"]
        E --> I["Docker setup (see docs/docker.md)"]
        F --> J["Run on Repl.it platform"]
    end

    subgraph "Verification"
        K["Run a simple test"]
    end
    
    G --> K
    H --> K
    I --> K
    J --> K
```

### 1. Clone the Repository

First, clone the repository from GitHub:

```bash
git clone https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix
cd pytorch-CycleGAN-and-pix2pix
```

Sources: [README.md:100-103]()

### 2. Install Dependencies

#### Using pip

For pip users, install the required dependencies using the requirements.txt file:

```bash
pip install -r requirements.txt
```

This will install:
- PyTorch (version ≥ 1.4.0)
- torchvision (version ≥ 0.5.0)
- dominate (version ≥ 2.4.0)
- visdom (version ≥ 0.1.8.8)
- wandb

Sources: [README.md:106](), [requirements.txt:1-5]()

#### Using Conda

For Conda users, create a new environment using the provided environment.yml file:

```bash
conda env create -f environment.yml
```

This will create an environment named `pytorch-CycleGAN-and-pix2pix` with:
- Python 3.8
- PyTorch 1.8.1
- scipy
- dominate 2.6.0
- torchvision 0.9.1
- Pillow 8.0.1
- numpy 1.19.2
- visdom 0.1.8
- wandb 0.12.18

After creating the environment, activate it:

```bash
conda activate pytorch-CycleGAN-and-pix2pix
```

Sources: [README.md:107](), [environment.yml:1-16]()

#### Using Docker

For Docker users, the repository provides pre-built Docker images and a Dockerfile. Refer to the Docker documentation in the repository for detailed instructions.

Sources: [README.md:108]()

#### Using Repl.it

For Repl users, click the "Run on Repl.it" button in the README to set up the environment on the Repl.it platform.

Sources: [README.md:109]()

## Component Relationships

The following diagram shows the relationships between the main components installed and their dependencies:

```mermaid
flowchart TD
    subgraph "pytorch-CycleGAN-and-pix2pix"
        A["PyTorch (torch)"] --> B["torchvision"]
        A --> C["CUDA/CuDNN"]
        D["visdom"] --> E["Visualization Server"]
        F["dominate"] --> G["HTML Generation"]
        H["wandb"] --> I["Experiment Tracking"]
        
        J["Main Framework"] --> A
        J --> D
        J --> F
        J --> H
    end
    
    subgraph "Core System Components"
        K["train.py/test.py"] --> J
        L["Models"] --> J
        M["Datasets"] --> J
    end
```

## Directory Structure

After installation, the repository will have the following structure:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["pytorch-CycleGAN-and-pix2pix/"] --> B["data/"]
        A --> C["datasets/"]
        A --> D["models/"]
        A --> E["options/"]
        A --> F["scripts/"]
        A --> G["util/"]
        A --> H["train.py"]
        A --> I["test.py"]
        
        B --> B1["Base datasets and data loading"]
        C --> C1["Dataset downloading scripts"]
        D --> D1["Model definitions"]
        E --> E1["Command-line options"]
        F --> F1["Helper scripts"]
        G --> G1["Utility functions"]
    end
```

## Setting Up Visualization Tools

### Setting Up Visdom

[Visdom](https://github.com/facebookresearch/visdom) is used for visualizing training progress. To start the Visdom server:

```bash
python -m visdom.server
```

Once started, you can access the visualization interface at http://localhost:8097.

Sources: [README.md:116](), [README.md:136]()

### Setting Up Weights & Biases (W&B)

To use Weights & Biases for experiment tracking:

1. Sign up for an account at [wandb.ai](https://wandb.ai/) if you don't have one
2. Login using `wandb login`
3. Add the `--use_wandb` flag when running training and test scripts

Sources: [README.md:117](), [README.md:137]()

## Verifying Installation

To verify that your installation is working correctly, you can run a simple test by downloading a sample dataset and training a model for a few iterations:

1. Download a sample dataset (e.g., maps for CycleGAN):
   ```bash
   bash ./datasets/download_cyclegan_dataset.sh maps
   ```

2. Start a short training run:
   ```bash
   python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --niter 1 --niter_decay 0
   ```

If the setup is correct, the training should start without errors, and you should see output indicating the progress of the training.

Sources: [README.md:113-122]()

## Troubleshooting Common Issues

### PyTorch Version Compatibility

The current software works well with PyTorch 1.4+. If you're using an older version of PyTorch (0.1-0.3), check out the pytorch0.3.1 branch of the repository.

Sources: [README.md:18]()

### CUDA Out of Memory Errors

If you encounter CUDA out of memory errors:
- Reduce the batch size (`--batch_size`)
- Reduce the image size (`--load_size` and `--crop_size`)
- Use a smaller network (`--netG` with fewer residual blocks)

### Visdom Connection Issues

If you have trouble connecting to the Visdom server:
- Make sure the Visdom server is running (`python -m visdom.server`)
- Check if any firewall is blocking port 8097
- Try using a different port with `python -m visdom.server -port xxxx`

## Next Steps

After completing the installation, you are ready to start training and testing models. For a quick start guide, see [Quick Start](#1.2) which will walk you through training your first models and generating results.

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [options/test_options.py](options/test_options.py)
- [scripts/test_before_push.py](scripts/test_before_push.py)
- [test.py](test.py)
- [train.py](train.py)

</details>



This guide provides step-by-step instructions for quickly getting started with both CycleGAN and pix2pix image-to-image translation models. You'll learn how to download datasets, use pretrained models, run inference, and train your own models. For detailed installation instructions, refer to [Installation and Setup](#1.1).

## Overview of Quick Start Process

```mermaid
flowchart LR
    subgraph "Quick Start Workflow"
        A["Download Dataset"] --> B["Download Pretrained Model (Optional)"]
        B --> C["Run Test/Inference"]
        A --> D["Train New Model (Optional)"]
        D --> E["Test Trained Model"]
        C --> F["View Results"]
        E --> F
    end
```

Sources: [README.md:110-186]()

## Dataset Preparation

Both CycleGAN and pix2pix come with scripts to download common datasets:

```bash
# For CycleGAN datasets (horse2zebra, monet2photo, etc.)
bash ./datasets/download_cyclegan_dataset.sh [dataset_name]

# For pix2pix datasets (facades, maps, etc.)
bash ./datasets/download_pix2pix_dataset.sh [dataset_name]
```

Available datasets for each model:

| CycleGAN Datasets | pix2pix Datasets |
|-------------------|------------------|
| horse2zebra | facades |
| monet2photo | maps |
| summer2winter_yosemite | cityscapes |
| apple2orange | night2day |
| vangogh2photo | edges2handbags |
| cezanne2photo | edges2shoes |
| ukiyoe2photo | |
| maps | |
| cityscapes | |
| facades | |
| iphone2dslr_flower | |
| ae_photos | |

Sources: [README.md:110-135](), [CycleGAN.ipynb:81-90](), [pix2pix.ipynb:70-76]()

## Using Pretrained Models

### Download Pretrained Models

```bash
# For CycleGAN models
bash ./scripts/download_cyclegan_model.sh [model_name]

# For pix2pix models
bash ./scripts/download_pix2pix_model.sh [model_name]
```

Available pretrained models:

| CycleGAN Models | pix2pix Models |
|-----------------|----------------|
| horse2zebra | facades_label2photo |
| zebra2horse | edges2shoes |
| summer2winter_yosemite | sat2map |
| winter2summer_yosemite | map2sat |
| monet2photo | day2night |
| style_monet | |
| style_cezanne | |
| style_ukiyoe | |
| style_vangogh | |
| apple2orange | |
| orange2apple | |
| sat2map | |
| map2sat | |
| cityscapes_photo2label | |
| cityscapes_label2photo | |
| facades_photo2label | |
| facades_label2photo | |
| iphone2dslr_flower | |

Sources: [README.md:153-191](), [CycleGAN.ipynb:112-119](), [pix2pix.ipynb:99-105]()

## Testing with Pretrained Models

### CycleGAN Testing

```mermaid
flowchart TD
    subgraph "CycleGAN Test Process"
        A["test.py"] --> B["Parse TestOptions"]
        B --> C["Load Dataset (SingleDataset)"]
        C --> D["Create TestModel"]
        D --> E["Load Pretrained Networks"]
        E --> F["Process Images"]
        F --> G["Save Results to HTML"]
    end
```

To test a pretrained CycleGAN model:

```bash
python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout
```

Key parameters:
- `--dataroot`: Path to test images
- `--name`: Name of the model
- `--model test`: Uses the test model which only processes one direction
- `--no_dropout`: Disables dropout for more consistent results

The results will be saved in the `results/horse2zebra_pretrained/test_latest/` directory.

Sources: [README.md:153-170](), [CycleGAN.ipynb:172-182]()

### pix2pix Testing

```mermaid
flowchart TD
    subgraph "pix2pix Test Process"
        A["test.py"] --> B["Parse TestOptions"]
        B --> C["Load Dataset (AlignedDataset)"]
        C --> D["Create Pix2PixModel"]
        D --> E["Load Pretrained Networks"]
        E --> F["Process Image Pairs"]
        F --> G["Save Results to HTML"]
    end
```

To test a pretrained pix2pix model:

```bash
python test.py --dataroot ./datasets/facades/ --direction BtoA --model pix2pix --name facades_label2photo_pretrained
```

Key parameters:
- `--dataroot`: Path to test images
- `--direction`: BtoA for transforming from B to A (e.g., labels to photos)
- `--model pix2pix`: Uses the pix2pix model
- `--name`: Name of the model

The results will be saved in the `results/facades_label2photo_pretrained/test_latest/` directory.

Sources: [README.md:172-191](), [pix2pix.ipynb:155-167]()

## Training Your Own Models

### CycleGAN Training

```mermaid
flowchart TD
    subgraph "CycleGAN Training Flow"
        A["train.py"] --> B["Parse TrainOptions"]
        B --> C["Create Dataset (UnalignedDataset)"]
        C --> D["Create CycleGANModel"]
        D --> E["Initialize Networks"]
        E --> F["Training Loop"]
        F --> |"Real A, Real B"| G["Forward Pass"]
        G --> H["Compute Losses"]
        H --> I["Backward Pass"]
        I --> J["Update Networks"]
        J --> K["Save Model & Visualize"]
        K --> F
    end
```

To train a CycleGAN model:

```bash
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan
```

Key parameters:
- `--dataroot`: Path to training data
- `--name`: Name for your model (determines where checkpoints are saved)
- `--model cycle_gan`: Uses the CycleGAN model

Additional options:
- `--gpu_ids`: Specify which GPUs to use (e.g., `--gpu_ids 0,1`)
- `--batch_size`: Change the batch size
- `--display_id -1`: Disable Visdom display

Training results are saved in `./checkpoints/{name}/`, and intermediate visual results are viewable at `./checkpoints/{name}/web/index.html`.

Sources: [README.md:111-123](), [CycleGAN.ipynb:141-150]()

### pix2pix Training

```mermaid
flowchart TD
    subgraph "pix2pix Training Flow"
        A["train.py"] --> B["Parse TrainOptions"]
        B --> C["Create Dataset (AlignedDataset)"]
        C --> D["Create Pix2PixModel"]
        D --> E["Initialize Networks"]
        E --> F["Training Loop"]
        F --> |"A/B Pairs"| G["Forward Pass"]
        G --> H["Compute Losses"]
        H --> I["Backward Pass"]
        I --> J["Update Networks"]
        J --> K["Save Model & Visualize"]
        K --> F
    end
```

To train a pix2pix model:

```bash
python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

Key parameters:
- `--dataroot`: Path to training data
- `--name`: Name for your model (determines where checkpoints are saved)
- `--model pix2pix`: Uses the pix2pix model
- `--direction`: BtoA for label→photo, AtoB for photo→label

Additional options:
- `--gpu_ids`: Specify which GPUs to use
- `--batch_size`: Change the batch size
- `--display_id -1`: Disable Visdom display

Training results are saved in `./checkpoints/{name}/`, and intermediate visual results are viewable at `./checkpoints/{name}/web/index.html`.

Sources: [README.md:136-150](), [pix2pix.ipynb:128-133]()

## Viewing Results

After running test.py, the system generates:

1. An HTML file with visual results: `./results/{name}/test_latest/index.html`
2. Individual result images: `./results/{name}/test_latest/images/`

During training, you can:

1. View loss plots with Visdom by running `python -m visdom.server` and visiting http://localhost:8097
2. View intermediate results at `./checkpoints/{name}/web/index.html`
3. Use wandb for experiment tracking by adding `--use_wandb` to the command line

```mermaid
flowchart LR
    subgraph "Result Visualization"
        A["Generated Results"] --> B["HTML Visualization"]
        A --> C["Individual Images"]
        D["Training Progress"] --> E["Visdom Dashboard"]
        D --> F["Web Page"]
        D --> G["Weights & Biases"]
    end
```

Sources: [README.md:116-129](), [README.md:136-142](), [CycleGAN.ipynb:202-236](), [pix2pix.ipynb:202-247]()

## Working with Colab Notebooks

For a more interactive experience, you can use the provided Colab notebooks:

- CycleGAN: [CycleGAN.ipynb]()
- pix2pix: [pix2pix.ipynb]()

These notebooks walk through the same steps (installation, dataset download, training, testing) in an interactive environment.

Sources: [README.md:52-59](), [CycleGAN.ipynb:1-273](), [pix2pix.ipynb:1-283]()

## Quick Command Reference

Here's a summary of the essential commands:

| Task | CycleGAN | pix2pix |
|------|----------|---------|
| Download dataset | `bash ./datasets/download_cyclegan_dataset.sh horse2zebra` | `bash ./datasets/download_pix2pix_dataset.sh facades` |
| Download pretrained model | `bash ./scripts/download_cyclegan_model.sh horse2zebra` | `bash ./scripts/download_pix2pix_model.sh facades_label2photo` |
| Train | `python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan` | `python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA` |
| Test | `python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout` | `python test.py --dataroot ./datasets/facades/ --direction BtoA --model pix2pix --name facades_label2photo_pretrained` |

Sources: [README.md:111-191]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the organization of the pytorch-CycleGAN-and-pix2pix codebase, including the purpose of each directory and key file, and how they map to the major subsystems. For information about the configuration system itself, see [Configuration System](#2). For details on specific models and datasets, see [Models](#3) and [Datasets](#5).

## Overview

The repository follows a modular organization with five major subsystems distributed across directories and files. The structure separates concerns between training/testing logic, model implementations, data loading, configuration management, and utilities.

### Directory Layout

```mermaid
graph TB
    root["Repository Root"]
    
    root --> train["train.py<br/>(Training Entry Point)"]
    root --> test["test.py<br/>(Testing Entry Point)"]
    root --> env["environment.yml<br/>(Conda Environment)"]
    
    root --> models_dir["models/<br/>(Model Implementations)"]
    root --> data_dir["data/<br/>(Dataset Implementations)"]
    root --> options_dir["options/<br/>(Configuration Classes)"]
    root --> util_dir["util/<br/>(Utility Functions)"]
    root --> scripts_dir["scripts/<br/>(Helper Scripts)"]
    root --> docs_dir["docs/<br/>(Documentation)"]
    
    root --> datasets_dir["datasets/<br/>(Data Storage)"]
    root --> checkpoints_dir["checkpoints/<br/>(Saved Models)"]
    root --> results_dir["results/<br/>(Test Outputs)"]
    
    models_dir --> base_model["base_model.py"]
    models_dir --> cyclegan_model["cycle_gan_model.py"]
    models_dir --> pix2pix_model["pix2pix_model.py"]
    models_dir --> test_model["test_model.py"]
    models_dir --> networks["networks.py"]
    
    data_dir --> base_dataset["base_dataset.py"]
    data_dir --> aligned["aligned_dataset.py"]
    data_dir --> unaligned["unaligned_dataset.py"]
    data_dir --> data_init["__init__.py<br/>(Factory)"]
    
    options_dir --> base_options["base_options.py"]
    options_dir --> train_options["train_options.py"]
    options_dir --> test_options["test_options.py"]
    
    util_dir --> visualizer["visualizer.py"]
    util_dir --> image_pool["image_pool.py"]
    util_dir --> util["util.py"]
    
    scripts_dir --> download_scripts["download_*.sh"]
    scripts_dir --> train_scripts["train_*.sh"]
    scripts_dir --> test_scripts["test_*.sh"]
    
    style train fill:#f9f9f9
    style test fill:#f9f9f9
    style models_dir fill:#e8f4f8
    style data_dir fill:#f0e8f8
    style options_dir fill:#f8f4e8
    style util_dir fill:#e8f8e8
```

**Sources:** [README.md:1-309]()

## Core Directories and Files

### Entry Points

The repository provides two main entry point scripts at the root level:

| File | Purpose | Key Functionality |
|------|---------|-------------------|
| `train.py` | Training orchestration | Parses TrainOptions, creates datasets/models, runs training loop with visualization and checkpointing |
| `test.py` | Testing/inference | Parses TestOptions, loads checkpoints, runs inference loop, saves results to HTML |

Both scripts follow a similar pattern: parse options → create dataset → create model → execute main loop → save outputs.

**Sources:** [README.md:127-180]()

### models/ Directory

Contains the model system implementing the polymorphic hierarchy with `BaseModel` as the abstract base class:

```mermaid
graph TB
    subgraph "models/ Directory"
        base["base_model.py<br/>BaseModel class"]
        networks["networks.py<br/>define_G, define_D<br/>network architectures"]
        
        cyclegan["cycle_gan_model.py<br/>CycleGANModel class"]
        pix2pix["pix2pix_model.py<br/>Pix2PixModel class"]
        test_model["test_model.py<br/>TestModel class"]
        colorization["colorization_model.py<br/>ColorizationModel class"]
        
        init["__init__.py<br/>create_model factory"]
        template["template_model.py<br/>Custom model template"]
    end
    
    base -.inherits.-> cyclegan
    base -.inherits.-> pix2pix
    base -.inherits.-> test_model
    pix2pix -.inherits.-> colorization
    
    networks -.used_by.-> base
    networks -.used_by.-> cyclegan
    networks -.used_by.-> pix2pix
    
    init -.creates.-> cyclegan
    init -.creates.-> pix2pix
    init -.creates.-> test_model
    init -.creates.-> colorization
```

**Key Files:**

| File | Primary Classes/Functions | Purpose |
|------|--------------------------|---------|
| `base_model.py` | `BaseModel` | Abstract base providing common functionality: network setup, optimizer management, checkpoint I/O, DDP support |
| `networks.py` | `define_G()`, `define_D()`, `GANLoss`, `ResnetGenerator`, `UnetGenerator`, `NLayerDiscriminator` | Neural network architecture definitions and factory functions |
| `cycle_gan_model.py` | `CycleGANModel` | Unpaired translation with dual generators/discriminators, cycle consistency loss |
| `pix2pix_model.py` | `Pix2PixModel` | Paired translation with conditional GAN and L1 reconstruction loss |
| `test_model.py` | `TestModel` | Inference-only model loading single generator |
| `colorization_model.py` | `ColorizationModel` | Specialization of pix2pix for Lab color space colorization |
| `__init__.py` | `create_model()` | Factory function creating model instances based on `--model` option |

**Sources:** [README.md:255-261]()

### data/ Directory

Contains the dataset system with a parallel structure to the model system:

```mermaid
graph TB
    subgraph "data/ Directory"
        base["base_dataset.py<br/>BaseDataset class<br/>get_transform function"]
        
        aligned["aligned_dataset.py<br/>AlignedDataset class"]
        unaligned["unaligned_dataset.py<br/>UnalignedDataset class"]
        single["single_dataset.py<br/>SingleDataset class"]
        colorization["colorization_dataset.py<br/>ColorizationDataset class"]
        
        init["__init__.py<br/>create_dataset factory<br/>CustomDatasetDataLoader"]
        template["template_dataset.py<br/>Custom dataset template"]
    end
    
    base -.inherits.-> aligned
    base -.inherits.-> unaligned
    base -.inherits.-> single
    base -.inherits.-> colorization
    
    init -.creates.-> aligned
    init -.creates.-> unaligned
    init -.creates.-> single
    init -.creates.-> colorization
```

**Key Files:**

| File | Primary Classes/Functions | Purpose |
|------|--------------------------|---------|
| `base_dataset.py` | `BaseDataset`, `get_transform()`, `get_params()` | Abstract base with image transformation pipeline (resize, crop, flip, normalize) |
| `aligned_dataset.py` | `AlignedDataset` | Loads paired images concatenated side-by-side (for pix2pix) |
| `unaligned_dataset.py` | `UnalignedDataset` | Loads unpaired images from separate directories (for CycleGAN) |
| `single_dataset.py` | `SingleDataset` | Loads images from single directory (for one-directional inference) |
| `colorization_dataset.py` | `ColorizationDataset` | Converts RGB to Lab color space for colorization task |
| `__init__.py` | `create_dataset()`, `CustomDatasetDataLoader` | Factory function and wrapper providing DataLoader with distributed sampling support |

**Sources:** [README.md:245-246]()

### options/ Directory

Implements the hierarchical configuration system:

```mermaid
graph LR
    subgraph "options/ Directory"
        base["base_options.py<br/>BaseOptions class<br/>initialize, parse"]
        train["train_options.py<br/>TrainOptions class"]
        test["test_options.py<br/>TestOptions class"]
    end
    
    base -.inherited_by.-> train
    base -.inherited_by.-> test
    
    train -.used_by.-> train_script["train.py"]
    test -.used_by.-> test_script["test.py"]
```

**Key Files:**

| File | Primary Class | Key Options Defined |
|------|--------------|---------------------|
| `base_options.py` | `BaseOptions` | Model selection (`--model`), dataset paths (`--dataroot`), network architecture (`--netG`, `--netD`), GPU settings, batch size, image preprocessing |
| `train_options.py` | `TrainOptions` | Learning rates, epochs, display frequency, loss weights, GAN objectives, continue training, checkpointing |
| `test_options.py` | `TestOptions` | Test dataset mode, number of test samples, result directories, evaluation settings |

All option classes inherit from `BaseOptions` and extend with phase-specific parameters.

**Sources:** [README.md:127-232]()

### util/ Directory

Provides cross-cutting utility functions:

| File | Key Functions/Classes | Purpose |
|------|----------------------|---------|
| `visualizer.py` | `Visualizer` | Manages display, logging to Weights & Biases, HTML report generation, distributed training coordination |
| `image_pool.py` | `ImagePool` | Buffers generated images for GAN discriminator training stability |
| `util.py` | `tensor2im()`, `save_image()`, `mkdirs()`, `init_ddp()` | Image conversion, file I/O, directory management, distributed training setup |
| `html.py` | `HTML` | Generates HTML pages for visualizing results |

**Sources:** [README.md:135-180]()

### scripts/ Directory

Contains shell scripts for common tasks:

| Script Category | Examples | Purpose |
|----------------|----------|---------|
| Dataset download | `download_cyclegan_dataset.sh`, `download_pix2pix_dataset.sh` | Automate downloading pre-configured datasets |
| Model download | `download_cyclegan_model.sh`, `download_pix2pix_model.sh` | Download pre-trained model checkpoints |
| Training | `train_cyclegan.sh`, `train_pix2pix.sh` | Template training commands |
| Testing | `test_cyclegan.sh`, `test_pix2pix.sh`, `test_single.sh` | Template testing commands |

**Sources:** [README.md:129-234]()

### Runtime Directories

Three directories are created during execution:

| Directory | Created By | Contains |
|-----------|-----------|----------|
| `datasets/` | Download scripts or user | Raw image data organized by dataset name and split (trainA, trainB, testA, testB) |
| `checkpoints/` | `train.py` | Saved model weights (e.g., `checkpoints/maps_cyclegan/latest_net_G.pth`) and training state |
| `results/` | `test.py` | Generated images and HTML visualization (e.g., `results/maps_cyclegan/latest_test/index.html`) |

**Sources:** [README.md:143-179]()

## Subsystem to File Mapping

The following diagram maps the five major subsystems to their physical locations in the repository:

```mermaid
graph TB
    subgraph "Subsystem Mapping"
        entry["Entry Points Subsystem"]
        config["Configuration Subsystem"]
        model["Model Subsystem"]
        data["Data Subsystem"]
        util_sys["Utilities Subsystem"]
    end
    
    entry --> train_file["train.py"]
    entry --> test_file["test.py"]
    
    config --> options_base["options/base_options.py<br/>BaseOptions"]
    config --> options_train["options/train_options.py<br/>TrainOptions"]
    config --> options_test["options/test_options.py<br/>TestOptions"]
    
    model --> models_base["models/base_model.py<br/>BaseModel"]
    model --> models_networks["models/networks.py<br/>Architectures"]
    model --> models_cyclegan["models/cycle_gan_model.py<br/>CycleGANModel"]
    model --> models_pix2pix["models/pix2pix_model.py<br/>Pix2PixModel"]
    model --> models_test["models/test_model.py<br/>TestModel"]
    model --> models_init["models/__init__.py<br/>create_model"]
    
    data --> data_base["data/base_dataset.py<br/>BaseDataset"]
    data --> data_aligned["data/aligned_dataset.py<br/>AlignedDataset"]
    data --> data_unaligned["data/unaligned_dataset.py<br/>UnalignedDataset"]
    data --> data_init["data/__init__.py<br/>create_dataset"]
    
    util_sys --> util_vis["util/visualizer.py<br/>Visualizer"]
    util_sys --> util_pool["util/image_pool.py<br/>ImagePool"]
    util_sys --> util_util["util/util.py<br/>Helper functions"]
```

**Sources:** [README.md:1-309]()

## Execution Flow Through Files

The following diagram shows how execution flows through files during training:

```mermaid
graph TD
    A["User executes<br/>python train.py --options..."]
    B["train.py imports<br/>options/train_options.py"]
    C["TrainOptions.parse<br/>validates and returns opt"]
    D["train.py calls<br/>data/__init__.py::create_dataset"]
    E["Factory creates dataset instance<br/>e.g., UnalignedDataset"]
    F["train.py calls<br/>models/__init__.py::create_model"]
    G["Factory creates model instance<br/>e.g., CycleGANModel"]
    H["Model.__init__ calls<br/>networks.py::define_G, define_D"]
    I["train.py creates<br/>util/visualizer.py::Visualizer"]
    J["Main training loop:<br/>dataset iteration"]
    K["For each batch:<br/>model.set_input<br/>model.optimize_parameters"]
    L["Periodically:<br/>visualizer.display_current_results<br/>model.save_networks"]
    M["Save to:<br/>checkpoints/name/"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    
    K -.loop.-> J
```

Similarly, testing flows: `test.py` → `TestOptions` → `create_dataset` → `create_model` → load checkpoint → inference loop → save results to `results/`.

**Sources:** [README.md:127-180]()

## Module Dependencies

Key import relationships between modules:

| Importing Module | Imports From | Reason |
|-----------------|--------------|--------|
| `train.py` | `options.train_options`, `data`, `models`, `util.visualizer` | Orchestrates all subsystems |
| `test.py` | `options.test_options`, `data`, `models`, `util.html` | Orchestrates inference and result generation |
| `models/base_model.py` | `models/networks`, `util/util` | Access to network definitions and DDP initialization |
| `models/cycle_gan_model.py` | `models/base_model`, `models/networks`, `util/image_pool` | Inherits base functionality, creates networks, buffers images |
| `data/aligned_dataset.py` | `data/base_dataset` | Inherits transformation utilities |
| `data/__init__.py` | `data/base_dataset`, `data/*_dataset` | Factory pattern requires all dataset classes |
| `models/__init__.py` | `models/base_model`, `models/*_model` | Factory pattern requires all model classes |

**Sources:** [README.md:255-261]()

## File Naming Conventions

The codebase follows consistent naming conventions:

| Convention | Examples | Usage |
|------------|----------|-------|
| `*_options.py` | `base_options.py`, `train_options.py`, `test_options.py` | Configuration classes |
| `*_model.py` | `cycle_gan_model.py`, `pix2pix_model.py`, `test_model.py` | Model implementations |
| `*_dataset.py` | `aligned_dataset.py`, `unaligned_dataset.py`, `single_dataset.py` | Dataset implementations |
| `*_network.py` | Component of class names like `ResnetGenerator`, `NLayerDiscriminator` | Network architecture components |
| `template_*.py` | `template_model.py`, `template_dataset.py` | Starting points for custom implementations |
| `download_*.sh` | `download_cyclegan_dataset.sh`, `download_pix2pix_model.sh` | Download automation scripts |
| `test_*.sh` | `test_cyclegan.sh`, `test_pix2pix.sh` | Testing script templates |

**Sources:** [README.md:257-266]()

## Key Design Patterns

The repository structure reflects several design patterns:

1. **Factory Pattern**: `data/__init__.py` and `models/__init__.py` contain `create_dataset()` and `create_model()` factory functions that instantiate concrete classes based on command-line options.

2. **Template Method**: `BaseModel` and `BaseDataset` define abstract methods that subclasses must implement, while providing common functionality.

3. **Strategy Pattern**: The `--model` flag selects different model strategies (CycleGAN, pix2pix, test, colorization) at runtime.

4. **Singleton-like**: The Visualizer instance is created once per training run and used throughout.

**Sources:** [README.md:255-261]()

## Extension Points

The repository provides clear extension points for customization:

| Extension Type | Template File | Target Directory | Modify |
|---------------|--------------|------------------|--------|
| New model type | `models/template_model.py` | `models/` | Implement abstract methods, add to factory in `models/__init__.py` |
| New dataset type | `data/template_dataset.py` | `data/` | Implement `__getitem__`, `__len__`, add to factory in `data/__init__.py` |
| New network architecture | N/A | `models/networks.py` | Add generator/discriminator class, add factory function |
| New loss function | N/A | `models/networks.py` | Extend `GANLoss` or add new loss class |

**Sources:** [README.md:255-258]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/base_options.py](options/base_options.py)

</details>



## Purpose and Scope

The Configuration System provides a hierarchical command-line argument parsing framework that manages all runtime parameters for training and testing. It uses Python's `argparse` module to define, collect, and validate configuration options from three sources: common base options, model-specific options, and dataset-specific options. This system allows the codebase to support multiple models (CycleGAN, pix2pix, test, colorization) and multiple dataset types through a flexible, extensible architecture.

For details on specific option sets, see:
- Base Options: [Base Options](#2.1) - common parameters shared by all workflows
- Training Options: [Training Options](#2.2) - training-specific parameters
- Testing Options: [Testing Options](#2.3) - testing/inference-specific parameters

For how these options are consumed by models and datasets, see [Models](#3) and [Datasets](#5).

---

## Architecture Overview

The configuration system follows an inheritance-based architecture where `BaseOptions` defines common parameters and is extended by `TrainOptions` and `TestOptions` for workflow-specific parameters.

### Class Hierarchy

```mermaid
classDiagram
    class BaseOptions {
        +bool initialized
        +ArgumentParser parser
        +Namespace opt
        +bool isTrain
        +initialize(parser) ArgumentParser
        +gather_options() Namespace
        +print_options(opt) void
        +parse() Namespace
    }
    
    class TrainOptions {
        +bool isTrain = True
        +initialize(parser) ArgumentParser
    }
    
    class TestOptions {
        +bool isTrain = False
        +initialize(parser) ArgumentParser
    }
    
    BaseOptions <|-- TrainOptions : inherits
    BaseOptions <|-- TestOptions : inherits
    
    BaseOptions ..> models : get_option_setter()
    BaseOptions ..> data : get_option_setter()
```

**Diagram: Configuration System Class Hierarchy**

Sources: [options/base_options.py:9-127]()

---

## Configuration Sources

The configuration system aggregates options from three distinct sources through a dynamic discovery mechanism:

| Source | Provider | Method | Purpose |
|--------|----------|--------|---------|
| **Base Options** | `BaseOptions.initialize()` | Defined statically | Common parameters for all workflows |
| **Model Options** | `models.get_option_setter(model_name)` | Dynamic via `modify_commandline_options()` | Model-specific parameters (e.g., CycleGAN's lambda_A, lambda_B) |
| **Dataset Options** | `data.get_option_setter(dataset_mode)` | Dynamic via `modify_commandline_options()` | Dataset-specific parameters (e.g., image loading behavior) |

### Dynamic Option Gathering Flow

```mermaid
flowchart TD
    Start["parse()"] --> GatherOpts["gather_options()"]
    
    GatherOpts --> InitParser["Initialize ArgumentParser"]
    InitParser --> BaseInit["BaseOptions.initialize(parser)"]
    BaseInit --> FirstParse["parser.parse_known_args()"]
    
    FirstParse --> ExtractModel["Extract opt.model"]
    ExtractModel --> GetModelSetter["models.get_option_setter(opt.model)"]
    GetModelSetter --> ModelModify["model_option_setter(parser, isTrain)"]
    ModelModify --> SecondParse["parser.parse_known_args()"]
    
    SecondParse --> ExtractDataset["Extract opt.dataset_mode"]
    ExtractDataset --> GetDatasetSetter["data.get_option_setter(opt.dataset_mode)"]
    GetDatasetSetter --> DatasetModify["dataset_option_setter(parser, isTrain)"]
    DatasetModify --> FinalParse["parser.parse_args()"]
    
    FinalParse --> ProcessSuffix["Process opt.suffix"]
    ProcessSuffix --> PrintOpts["print_options(opt)"]
    PrintOpts --> Return["Return opt"]
```

**Diagram: Option Parsing Flow from Initialization to Final Namespace**

The parsing flow makes three passes:
1. **First pass** [options/base_options.py:73](): Parse base options to determine `--model` flag
2. **Second pass** [options/base_options.py:76-79](): Add model-specific options and re-parse to determine `--dataset_mode` flag  
3. **Final pass** [options/base_options.py:82-88](): Add dataset-specific options and perform final parse

This multi-pass approach allows later option definitions to depend on earlier ones (e.g., dataset options can depend on model choice).

Sources: [options/base_options.py:62-88](), [options/base_options.py:115-127]()

---

## Base Option Categories

`BaseOptions.initialize()` defines five categories of common parameters used across all workflows:

### Basic Parameters

```mermaid
graph LR
    subgraph "Basic Parameters [Lines 23-25]"
        dataroot["--dataroot<br/>(required)"]
        name["--name<br/>default: experiment_name"]
        checkpoints_dir["--checkpoints_dir<br/>default: ./checkpoints"]
    end
    
    dataroot --> FileSystem["Dataset directory structure"]
    name --> ExperDir["checkpoints/{name}/"]
    checkpoints_dir --> SaveDir["Model save location"]
```

**Diagram: Basic Parameters and Their Destinations**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataroot` | str | **required** | Path to dataset with subdirectories (trainA, trainB, etc.) |
| `--name` | str | `"experiment_name"` | Experiment identifier for organizing outputs |
| `--checkpoints_dir` | str | `"./checkpoints"` | Root directory for saving model checkpoints |

Sources: [options/base_options.py:23-25]()

### Model Parameters

These parameters define the neural network architecture:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model` | str | `"cycle_gan"` | Model type: `cycle_gan`, `pix2pix`, `test`, `colorization` |
| `--input_nc` | int | `3` | Input image channels (3=RGB, 1=grayscale) |
| `--output_nc` | int | `3` | Output image channels (3=RGB, 1=grayscale) |
| `--ngf` | int | `64` | Generator filters in last conv layer |
| `--ndf` | int | `64` | Discriminator filters in first conv layer |
| `--netD` | str | `"basic"` | Discriminator architecture: `basic`, `n_layers`, `pixel` |
| `--netG` | str | `"resnet_9blocks"` | Generator architecture: `resnet_9blocks`, `resnet_6blocks`, `unet_256`, `unet_128` |
| `--n_layers_D` | int | `3` | Number of layers in discriminator (if `netD==n_layers`) |
| `--norm` | str | `"instance"` | Normalization type: `instance`, `batch`, `none`, `syncbatch` |
| `--init_type` | str | `"normal"` | Weight initialization: `normal`, `xavier`, `kaiming`, `orthogonal` |
| `--init_gain` | float | `0.02` | Scaling factor for initialization |
| `--no_dropout` | flag | `False` | Disable dropout in generator |

Sources: [options/base_options.py:27-38]()

### Dataset Parameters

These parameters control data loading and preprocessing:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataset_mode` | str | `"unaligned"` | Dataset type: `unaligned`, `aligned`, `single`, `colorization` |
| `--direction` | str | `"AtoB"` | Translation direction: `AtoB` or `BtoA` |
| `--serial_batches` | flag | `False` | Load images sequentially instead of randomly |
| `--num_threads` | int | `4` | Number of data loading threads |
| `--batch_size` | int | `1` | Input batch size |
| `--load_size` | int | `286` | Scale images to this size before cropping |
| `--crop_size` | int | `256` | Crop images to this size |
| `--max_dataset_size` | int | `inf` | Maximum samples to load from dataset |
| `--preprocess` | str | `"resize_and_crop"` | Preprocessing method: `resize_and_crop`, `crop`, `scale_width`, `scale_width_and_crop`, `none` |
| `--no_flip` | flag | `False` | Disable horizontal flip augmentation |
| `--display_winsize` | int | `256` | Display window size for visualization |

Sources: [options/base_options.py:40-50]()

### Additional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--epoch` | str | `"latest"` | Which checkpoint epoch to load |
| `--load_iter` | int | `0` | Load specific iteration checkpoint (0 = use epoch) |
| `--verbose` | flag | `False` | Enable verbose debugging output |
| `--suffix` | str | `""` | Suffix appended to experiment name (supports format strings) |

Sources: [options/base_options.py:52-55]()

### Weights & Biases Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_wandb` | flag | `False` | Enable Weights & Biases logging |
| `--wandb_project_name` | str | `"CycleGAN-and-pix2pix"` | W&B project name |

Sources: [options/base_options.py:57-58]()

---

## Dynamic Option Extension Mechanism

The configuration system allows models and datasets to inject their own options through the `modify_commandline_options()` static method. This enables extensibility without modifying the base option classes.

### Model Option Extension

```mermaid
sequenceDiagram
    participant BO as BaseOptions
    participant MI as models.__init__
    participant MC as Model Class
    
    BO->>BO: parse_known_args() → get opt.model
    BO->>MI: models.get_option_setter(opt.model)
    MI->>MI: find_model_using_name(opt.model)
    MI->>MC: import model class
    MI->>BO: return model_class.modify_commandline_options
    BO->>MC: model_option_setter(parser, isTrain)
    MC->>MC: Add model-specific arguments
    MC->>BO: return modified parser
    BO->>BO: parse_known_args() again with new options
```

**Diagram: Model-Specific Option Injection Sequence**

The `models.get_option_setter()` function returns a model class's `modify_commandline_options()` method, which adds model-specific parameters. For example:
- **CycleGAN**: Adds `--lambda_A`, `--lambda_B`, `--lambda_identity` for loss weighting
- **Pix2Pix**: Adds `--lambda_L1` for reconstruction loss weight
- **Colorization**: Adds `--ab_norm`, `--ab_max`, `--ab_quant` for Lab color space parameters

Sources: [options/base_options.py:76-79]()

### Dataset Option Extension

```mermaid
sequenceDiagram
    participant BO as BaseOptions
    participant DI as data.__init__
    participant DC as Dataset Class
    
    BO->>BO: parse_known_args() → get opt.dataset_mode
    BO->>DI: data.get_option_setter(opt.dataset_mode)
    DI->>DI: find_dataset_using_name(opt.dataset_mode)
    DI->>DC: import dataset class
    DI->>BO: return dataset_class.modify_commandline_options
    BO->>DC: dataset_option_setter(parser, isTrain)
    DC->>DC: Add dataset-specific arguments
    DC->>BO: return modified parser
    BO->>BO: parse_args() final parse
```

**Diagram: Dataset-Specific Option Injection Sequence**

Dataset classes can add their own parameters through the same mechanism. For example:
- **AlignedDataset**: May add options for paired image handling
- **SingleDataset**: May add options for single-image inference

Sources: [options/base_options.py:82-84]()

---

## Option Processing and Validation

### Suffix Processing

The `--suffix` parameter allows dynamic experiment naming using format strings that reference other options:

```python
# Example: --suffix {model}_{netG}_size{load_size}
# Result: experiment_name_cycle_gan_resnet_9blocks_size286
```

The suffix is processed in [options/base_options.py:121-123]() and appended to `opt.name`.

### Option Printing and Saving

The `print_options()` method [options/base_options.py:90-113]() performs two functions:

1. **Console Output**: Prints all options with non-default values highlighted
2. **Disk Persistence**: Saves options to `{checkpoints_dir}/{name}/{phase}_opt.txt`

```mermaid
flowchart LR
    Options["Parsed Options"] --> Print["print_options()"]
    Print --> Console["Print to stdout"]
    Print --> CreateDir["util.mkdirs(expr_dir)"]
    CreateDir --> SaveFile["Write to {phase}_opt.txt"]
    
    Console --> Format["Highlight non-defaults"]
    SaveFile --> Path["{checkpoints_dir}/{name}/{phase}_opt.txt"]
```

**Diagram: Option Persistence Flow**

This creates a reproducible record of experiment configuration alongside saved model checkpoints.

Sources: [options/base_options.py:90-113]()

---

## Usage in Codebase

### Initialization Pattern

```python
# In train.py or test.py
from options.train_options import TrainOptions
# or
from options.test_options import TestOptions

opt = TrainOptions().parse()  # or TestOptions().parse()
```

The `parse()` method [options/base_options.py:115-127]():
1. Calls `gather_options()` to collect all options
2. Sets `opt.isTrain` flag
3. Processes suffix
4. Prints and saves options
5. Returns the final `Namespace` object

Sources: [options/base_options.py:115-127]()

### Option Flow to Subsystems

```mermaid
graph TD
    Parse["opt = Options().parse()"] --> CreateDataset["dataset = create_dataset(opt)"]
    Parse --> CreateModel["model = create_model(opt)"]
    Parse --> CreateViz["visualizer = Visualizer(opt)"]
    
    CreateDataset --> DataFactory["data.__init__.create_dataset()"]
    DataFactory --> DataClass["Dataset.__init__(opt)"]
    
    CreateModel --> ModelFactory["models.__init__.create_model()"]
    ModelFactory --> ModelClass["Model.__init__(opt)"]
    ModelClass --> Networks["networks.define_G/define_D(opt)"]
    
    CreateViz --> VizClass["Visualizer.__init__(opt)"]
    
    style Parse fill:#f9f9f9
    style CreateDataset fill:#e1f5e1
    style CreateModel fill:#e1e5f5
    style CreateViz fill:#f5e1e1
```

**Diagram: Option Distribution from Parse to Subsystems**

All major subsystems (datasets, models, networks, visualizer) receive the `opt` namespace as their primary configuration source.

Sources: [options/base_options.py:115-127]()

---

## Configuration File Structure

The configuration system is organized across three files in the `options/` directory:

| File | Class | Purpose |
|------|-------|---------|
| `base_options.py` | `BaseOptions` | Common options for all workflows |
| `train_options.py` | `TrainOptions` | Training-specific options (inherits `BaseOptions`) |
| `test_options.py` | `TestOptions` | Testing-specific options (inherits `BaseOptions`) |

### BaseOptions Attributes

```mermaid
classDiagram
    class BaseOptions {
        -bool initialized
        -ArgumentParser parser
        -Namespace opt
        #bool isTrain
        
        +__init__()
        +initialize(parser) ArgumentParser
        +gather_options() Namespace
        +print_options(opt) void
        +parse() Namespace
    }
    
    note for BaseOptions "initialized: Tracks initialization state\nparser: ArgumentParser instance\nopt: Final parsed options\nisTrain: Set by subclasses"
```

**Diagram: BaseOptions Class Structure**

The `isTrain` attribute is set by subclasses:
- `TrainOptions`: Sets `isTrain = True`
- `TestOptions`: Sets `isTrain = False`

This flag is passed to model and dataset option setters [options/base_options.py:78](), [options/base_options.py:84](), allowing them to conditionally add or modify options based on workflow.

Sources: [options/base_options.py:9-127]()

---

## Extension Guidelines

To add custom options to the system:

### For New Models

1. Define `modify_commandline_options()` as a static method in your model class
2. Accept `parser` and `is_train` parameters
3. Add model-specific arguments using `parser.add_argument()`
4. Set appropriate defaults with `parser.set_defaults()`
5. Return the modified parser

### For New Datasets

1. Define `modify_commandline_options()` as a static method in your dataset class
2. Follow the same pattern as models
3. Add dataset-specific preprocessing or loading options

The system will automatically discover and integrate these options during the multi-pass parsing process.

Sources: [options/base_options.py:76-84]()

---

## Key Design Patterns

### Factory Method Pattern

The configuration system uses factory methods to obtain option setters:
- `models.get_option_setter(model_name)` returns model-specific option modifier
- `data.get_option_setter(dataset_mode)` returns dataset-specific option modifier

This allows runtime discovery of available models and datasets without hardcoding their names in the option system.

### Template Method Pattern

`BaseOptions` defines the parsing algorithm skeleton (`parse()` → `gather_options()` → `print_options()`), while subclasses customize specific steps through `initialize()` and the `isTrain` flag.

### Multi-Pass Parsing Strategy

The three-pass parsing approach resolves dependency ordering:
1. Parse base options to know which model/dataset to use
2. Parse with model options to get complete model configuration
3. Parse with dataset options to get final configuration

This eliminates the need for complex dependency resolution logic.

Sources: [options/base_options.py:62-88]()

---

# Page: Base Options

# Base Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/base_options.py](options/base_options.py)

</details>



## Purpose and Scope

The `BaseOptions` class defines the foundational configuration system for the PyTorch-CycleGAN-and-pix2pix repository. It establishes common command-line arguments shared by both training and testing workflows, including model selection, dataset configuration, network architecture parameters, and preprocessing options.

This page documents the core options defined in `BaseOptions`. For training-specific options such as learning rates and optimization parameters, see [Training Options](#2.2). For testing-specific options such as evaluation modes and result directories, see [Testing Options](#2.3).

**Sources:** [options/base_options.py:9-14]()

---

## Class Structure

The `BaseOptions` class is located at [options/base_options.py:9-127]() and serves as the parent class for both `TrainOptions` and `TestOptions`. It provides the infrastructure for:

1. Defining common command-line arguments
2. Dynamically gathering model-specific and dataset-specific options
3. Parsing and validating arguments
4. Printing and saving configuration to disk

```mermaid
graph TB
    BaseOptions["BaseOptions<br/>[options/base_options.py]"]
    TrainOptions["TrainOptions<br/>[options/train_options.py]"]
    TestOptions["TestOptions<br/>[options/test_options.py]"]
    
    BaseOptions -->|"inherits"| TrainOptions
    BaseOptions -->|"inherits"| TestOptions
    
    initialize["initialize()<br/>Define base arguments"]
    gather_options["gather_options()<br/>Collect model/dataset options"]
    print_options["print_options()<br/>Display and save"]
    parse["parse()<br/>Execute parsing pipeline"]
    
    BaseOptions --> initialize
    BaseOptions --> gather_options
    BaseOptions --> print_options
    BaseOptions --> parse
    
    models["models.get_option_setter()"]
    data["data.get_option_setter()"]
    
    gather_options --> models
    gather_options --> data
```

**Diagram: BaseOptions Class Structure and Method Flow**

The class follows a template method pattern where subclasses set the `isTrain` attribute, which influences option parsing behavior at [options/base_options.py:78]() and [options/base_options.py:84]().

**Sources:** [options/base_options.py:9-127]()

---

## Option Categories

The `initialize()` method at [options/base_options.py:20-60]() defines options across five functional categories:

### Basic Parameters

These options control experiment organization and file paths:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--dataroot` | str | **required** | Path to image directory with subfolders (trainA, trainB, etc.) |
| `--name` | str | `"experiment_name"` | Experiment name; determines checkpoint/sample storage location |
| `--checkpoints_dir` | str | `"./checkpoints"` | Directory where model checkpoints are saved |

**Sources:** [options/base_options.py:23-25]()

### Model Parameters

These options define the neural network architecture:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | str | `"cycle_gan"` | Model type: `cycle_gan`, `pix2pix`, `test`, or `colorization` |
| `--input_nc` | int | `3` | Input image channels (3 for RGB, 1 for grayscale) |
| `--output_nc` | int | `3` | Output image channels (3 for RGB, 1 for grayscale) |
| `--ngf` | int | `64` | Number of generator filters in last conv layer |
| `--ndf` | int | `64` | Number of discriminator filters in first conv layer |
| `--netG` | str | `"resnet_9blocks"` | Generator architecture: `resnet_9blocks`, `resnet_6blocks`, `unet_256`, `unet_128` |
| `--netD` | str | `"basic"` | Discriminator architecture: `basic`, `n_layers`, `pixel` |
| `--n_layers_D` | int | `3` | Number of layers (only used if `netD==n_layers`) |
| `--norm` | str | `"instance"` | Normalization type: `instance`, `batch`, `none`, `syncbatch` |
| `--init_type` | str | `"normal"` | Weight initialization: `normal`, `xavier`, `kaiming`, `orthogonal` |
| `--init_gain` | float | `0.02` | Scaling factor for initialization |
| `--no_dropout` | flag | False | Disable dropout in generator |

The `--model` flag at [options/base_options.py:27]() determines which model class is instantiated, directly affecting the number of networks created and loss functions used. See [Model Type Selection](#3) for architectural implications.

**Sources:** [options/base_options.py:26-38]()

### Dataset Parameters

These options control data loading and preprocessing:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--dataset_mode` | str | `"unaligned"` | Dataset type: `unaligned`, `aligned`, `single`, `colorization` |
| `--direction` | str | `"AtoB"` | Translation direction: `AtoB` or `BtoA` |
| `--serial_batches` | flag | False | Load images sequentially (not randomly) |
| `--num_threads` | int | `4` | Number of data loading threads |
| `--batch_size` | int | `1` | Input batch size |
| `--load_size` | int | `286` | Scale images to this size before cropping |
| `--crop_size` | int | `256` | Crop size after scaling |
| `--max_dataset_size` | int | `inf` | Maximum samples per dataset |
| `--preprocess` | str | `"resize_and_crop"` | Preprocessing mode: `resize_and_crop`, `crop`, `scale_width`, `scale_width_and_crop`, `none` |
| `--no_flip` | flag | False | Disable horizontal flip augmentation |
| `--display_winsize` | int | `256` | Display window size for visualization |

The `--dataset_mode` at [options/base_options.py:40]() determines which dataset class is loaded by the factory pattern in [data/__init__.py](). See [Dataset Factory](#5.2) for details.

**Sources:** [options/base_options.py:39-50]()

### Additional Parameters

These options provide advanced control over model loading and experiment customization:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--epoch` | str | `"latest"` | Which epoch checkpoint to load |
| `--load_iter` | int | `0` | Specific iteration to load (overrides `--epoch` if > 0) |
| `--verbose` | flag | False | Print additional debugging information |
| `--suffix` | str | `""` | Custom suffix appended to experiment name (supports format strings) |

The `--suffix` option at [options/base_options.py:55]() allows dynamic experiment naming using format strings, processed at [options/base_options.py:121-123]().

**Sources:** [options/base_options.py:51-55]()

### Weights & Biases Parameters

These options enable experiment tracking via Weights & Biases:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use_wandb` | flag | False | Enable Weights & Biases logging |
| `--wandb_project_name` | str | `"CycleGAN-and-pix2pix"` | W&B project name |

**Sources:** [options/base_options.py:56-59]()

---

## Option Parsing Flow

The option parsing system uses a multi-stage pipeline that allows models and datasets to inject their own configuration parameters. This extensibility mechanism is central to supporting multiple model types and dataset formats.

```mermaid
flowchart TD
    Start["parse()<br/>[base_options.py:115]"]
    
    Start --> Gather["gather_options()"]
    
    Gather --> Init{"initialized?"}
    Init -->|No| CreateParser["argparse.ArgumentParser<br/>[base_options.py:69]"]
    Init -->|Yes| ParseKnown1
    
    CreateParser --> InitMethod["initialize(parser)<br/>[base_options.py:20-60]"]
    InitMethod --> ParseKnown1["parser.parse_known_args()<br/>[base_options.py:73]"]
    
    ParseKnown1 --> GetModel["opt.model<br/>[base_options.py:76]"]
    GetModel --> ModelSetter["models.get_option_setter(model_name)<br/>[base_options.py:77]"]
    
    ModelSetter --> ModifyModel["model_option_setter(parser, isTrain)<br/>[base_options.py:78]"]
    ModifyModel --> ParseKnown2["parser.parse_known_args()<br/>[base_options.py:79]"]
    
    ParseKnown2 --> GetDataset["opt.dataset_mode<br/>[base_options.py:82]"]
    GetDataset --> DatasetSetter["data.get_option_setter(dataset_name)<br/>[base_options.py:83]"]
    
    DatasetSetter --> ModifyDataset["dataset_option_setter(parser, isTrain)<br/>[base_options.py:84]"]
    ModifyDataset --> FinalParse["parser.parse_args()<br/>[base_options.py:88]"]
    
    FinalParse --> ReturnToMain["Return opt to parse()"]
    
    ReturnToMain --> SetTrain["opt.isTrain = self.isTrain<br/>[base_options.py:118]"]
    SetTrain --> ProcessSuffix["Process opt.suffix<br/>[base_options.py:121-123]"]
    ProcessSuffix --> Print["print_options(opt)<br/>[base_options.py:125]"]
    Print --> ReturnOpt["Return opt"]
```

**Diagram: Option Parsing Pipeline with Dynamic Extension Points**

### Key Parsing Stages

1. **Initial Parsing** [options/base_options.py:73](): Parse base options to determine `--model` and `--dataset_mode`
2. **Model Extension** [options/base_options.py:76-79](): Call model's `modify_commandline_options()` static method
3. **Dataset Extension** [options/base_options.py:82-84](): Call dataset's `modify_commandline_options()` static method  
4. **Final Parsing** [options/base_options.py:88](): Parse all arguments including model/dataset-specific ones
5. **Post-Processing** [options/base_options.py:121-123](): Apply suffix formatting and set `isTrain` flag

**Sources:** [options/base_options.py:62-88](), [options/base_options.py:115-127]()

---

## Dynamic Option Extension

The parsing system allows models and datasets to define additional command-line arguments through the `modify_commandline_options()` static method. This pattern enables modular extensibility without modifying the base options class.

```mermaid
graph LR
    subgraph "BaseOptions Parsing"
        BO["base_options.py<br/>parse()"]
    end
    
    subgraph "Model Extension Point"
        GetModelSetter["models.get_option_setter()<br/>[models/__init__.py]"]
        CycleGAN["CycleGANModel.modify_commandline_options()"]
        Pix2Pix["Pix2PixModel.modify_commandline_options()"]
        TestModel["TestModel.modify_commandline_options()"]
        
        GetModelSetter -->|"cycle_gan"| CycleGAN
        GetModelSetter -->|"pix2pix"| Pix2Pix
        GetModelSetter -->|"test"| TestModel
    end
    
    subgraph "Dataset Extension Point"
        GetDatasetSetter["data.get_option_setter()<br/>[data/__init__.py]"]
        Unaligned["UnalignedDataset.modify_commandline_options()"]
        Aligned["AlignedDataset.modify_commandline_options()"]
        Colorization["ColorizationDataset.modify_commandline_options()"]
        
        GetDatasetSetter -->|"unaligned"| Unaligned
        GetDatasetSetter -->|"aligned"| Aligned
        GetDatasetSetter -->|"colorization"| Colorization
    end
    
    BO --> GetModelSetter
    BO --> GetDatasetSetter
```

**Diagram: Dynamic Option Extension via Model and Dataset Classes**

### Extension Mechanism

Each model and dataset class can define a static method with this signature:

```python
@staticmethod
def modify_commandline_options(parser, is_train):
    # Add model-specific or dataset-specific arguments
    return parser
```

For example, `CycleGANModel` adds options like `--lambda_A`, `--lambda_B`, and `--lambda_identity` to control loss weighting. See [CycleGAN Model](#3.2) for details.

The factory functions `models.get_option_setter()` and `data.get_option_setter()` return these static methods, which are then invoked at [options/base_options.py:78]() and [options/base_options.py:84]() respectively.

**Sources:** [options/base_options.py:75-84]()

---

## Helper Methods

### print_options()

The `print_options()` method at [options/base_options.py:90-113]() serves dual purposes:

1. **Console Display**: Prints all options to stdout with default values annotated for changed options
2. **Persistence**: Saves options to `{checkpoints_dir}/{name}/{phase}_opt.txt`

Output format example:
```
----------------- Options ---------------
                   dataroot: ./datasets/horse2zebra
                       name: horse2zebra_experiment
                      model: cycle_gan    [default: experiment_name]
                     netG: resnet_9blocks
----------------- End -------------------
```

The method iterates through `vars(opt)` at [options/base_options.py:98](), comparing each value against parser defaults retrieved at [options/base_options.py:100](). Changed values are annotated with their default at [options/base_options.py:102]().

**Sources:** [options/base_options.py:90-113]()

### parse()

The `parse()` method at [options/base_options.py:115-127]() orchestrates the complete parsing workflow:

```mermaid
sequenceDiagram
    participant User
    participant parse
    participant gather_options
    participant print_options
    
    User->>parse: Call parse()
    parse->>gather_options: gather_options()
    gather_options-->>parse: return opt
    
    parse->>parse: opt.isTrain = self.isTrain
    
    alt opt.suffix exists
        parse->>parse: Format suffix with opt values
        parse->>parse: Append suffix to opt.name
    end
    
    parse->>print_options: print_options(opt)
    print_options->>print_options: Print to console
    print_options->>print_options: Save to checkpoints_dir/name/phase_opt.txt
    
    parse-->>User: return opt
```

**Diagram: parse() Method Execution Sequence**

Key operations:
1. **Option Gathering**: Call `gather_options()` to collect all arguments [options/base_options.py:117]()
2. **Training Flag**: Set `opt.isTrain` from the subclass attribute [options/base_options.py:118]()
3. **Suffix Processing**: Apply format string to generate dynamic experiment names [options/base_options.py:121-123]()
4. **Documentation**: Print and save options via `print_options()` [options/base_options.py:125]()

The suffix feature at [options/base_options.py:121-123]() allows placeholders like `--suffix {model}_{netG}_size{load_size}` to be expanded using option values, enabling systematic experiment naming.

**Sources:** [options/base_options.py:115-127]()

---

## Integration with Models and Datasets

The `BaseOptions` class serves as the configuration hub for the entire system. Its parsed options are consumed by:

1. **Model Factory**: The `--model` flag determines which model class is instantiated in `create_model()` (see [Models](#3))
2. **Dataset Factory**: The `--dataset_mode` flag determines which dataset class is loaded in `create_dataset()` (see [Dataset Factory](#5.2))
3. **Network Creation**: Architecture parameters like `--netG`, `--ngf`, `--norm`, and `--init_type` are passed to network factory functions in [networks.py]() (see [Network Definitions](#4.1))
4. **Data Preprocessing**: Transform parameters like `--load_size`, `--crop_size`, and `--preprocess` configure the `get_transform()` pipeline (see [Base Dataset](#5.1))

```mermaid
graph TB
    BO["BaseOptions.parse()<br/>returns opt"]
    
    CM["create_model(opt)<br/>[models/__init__.py]"]
    CD["create_dataset(opt)<br/>[data/__init__.py]"]
    
    BO --> CM
    BO --> CD
    
    ModelClass["Specific Model Class<br/>(CycleGAN/Pix2Pix/Test)"]
    DatasetClass["Specific Dataset Class<br/>(Aligned/Unaligned/Colorization)"]
    
    CM --> ModelClass
    CD --> DatasetClass
    
    NetG["define_G()<br/>[networks.py]"]
    NetD["define_D()<br/>[networks.py]"]
    Transform["get_transform()<br/>[data/base_dataset.py]"]
    
    ModelClass --> NetG
    ModelClass --> NetD
    DatasetClass --> Transform
    
    NetG -.opt.netG, opt.ngf.-> BO
    NetD -.opt.netD, opt.ndf.-> BO
    Transform -.opt.preprocess, opt.load_size.-> BO
```

**Diagram: BaseOptions as Configuration Hub for System Components**

This centralized configuration pattern ensures consistency across the codebase and simplifies the addition of new models and datasets without modifying core infrastructure.

**Sources:** [options/base_options.py:1-127]()

---

# Page: Training Options

# Training Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/train_options.py](options/train_options.py)
- [util/util.py](util/util.py)

</details>



## Purpose and Scope

This document describes the `TrainOptions` class, which defines training-specific configuration parameters for the PyTorch-CycleGAN-and-pix2pix repository. `TrainOptions` extends `BaseOptions` (see [Base Options](#2.1)) by adding parameters that control training behavior including visualization frequency, checkpoint saving, learning rate schedules, optimizer settings, and GAN-specific configurations.

For testing-specific configuration parameters, see [Testing Options](#2.3). For the base configuration shared across training and testing, see [Base Options](#2.1).

**Sources:** [options/train_options.py:1-36]()

---

## Class Overview

The `TrainOptions` class inherits from `BaseOptions` and adds training-specific command-line arguments through its `initialize` method. It sets the `isTrain` flag to `True` to indicate that this configuration is for training mode, which is used by models and datasets to enable training-specific behavior.

```mermaid
graph TB
    BaseOptions["BaseOptions<br/>(base_options.py)"]
    TrainOptions["TrainOptions<br/>(train_options.py)"]
    TrainScript["train.py"]
    Model["BaseModel and subclasses"]
    Dataset["Dataset classes"]
    Visualizer["Visualizer"]
    
    BaseOptions -->|"inherits"| TrainOptions
    TrainScript -->|"instantiates"| TrainOptions
    TrainOptions -->|"isTrain=True"| Model
    TrainOptions -->|"provides params"| Dataset
    TrainOptions -->|"display_freq, print_freq"| Visualizer
    TrainOptions -->|"lr, beta1, lr_policy"| Model
    TrainOptions -->|"save_epoch_freq"| Model
    
    style TrainOptions fill:#f9f9f9
```

**Diagram: TrainOptions in the Configuration System**

The `initialize` method calls the parent `BaseOptions.initialize` first to inherit all base parameters, then adds training-specific arguments organized into functional groups.

**Sources:** [options/train_options.py:1-36]()

---

## Parameter Categories

### Visualization and Display Parameters

These parameters control how frequently training progress is displayed and logged during the training loop.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--display_freq` | int | 400 | Frequency (in iterations) of showing training results on screen |
| `--update_html_freq` | int | 1000 | Frequency (in iterations) of saving training results to HTML |
| `--print_freq` | int | 100 | Frequency (in iterations) of showing training results on console |
| `--no_html` | flag | False | Do not save intermediate training results to `[checkpoints_dir]/[name]/web/` |

These parameters are consumed by the `Visualizer` class (see [Visualizer](#8.1)) to determine when to:
- Display images to Weights & Biases or Visdom (`display_freq`)
- Update the HTML report with current results (`update_html_freq`)
- Print loss values to console (`print_freq`)

**Sources:** [options/train_options.py:12-16]()

---

### Checkpoint Saving Parameters

These parameters control the checkpoint saving strategy during training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--save_latest_freq` | int | 5000 | Frequency (in iterations) of saving the latest model checkpoint |
| `--save_epoch_freq` | int | 5 | Frequency (in epochs) of saving checkpoints at the end of epochs |
| `--save_by_iter` | flag | False | Save models by iteration number instead of epoch number |
| `--continue_train` | flag | False | Continue training from the latest checkpoint |
| `--epoch_count` | int | 1 | Starting epoch count for checkpoint naming |
| `--phase` | str | 'train' | Phase identifier (train, val, test, etc.) for dataset mode |

```mermaid
graph LR
    Training["Training Loop"]
    SaveLatest["save_latest_freq<br/>(iterations)"]
    SaveEpoch["save_epoch_freq<br/>(epochs)"]
    CheckpointDir["checkpoints_dir/name/"]
    
    Training -->|"every N iters"| SaveLatest
    Training -->|"every N epochs"| SaveEpoch
    SaveLatest -->|"latest_net_G.pth"| CheckpointDir
    SaveLatest -->|"latest_net_D.pth"| CheckpointDir
    SaveEpoch -->|"[epoch]_net_G.pth"| CheckpointDir
    SaveEpoch -->|"[epoch]_net_D.pth"| CheckpointDir
    
    ContinueTrain["continue_train=True"]
    ContinueTrain -->|"load from"| CheckpointDir
```

**Diagram: Checkpoint Saving Strategy**

The `save_by_iter` flag changes checkpoint naming from epoch-based (e.g., `100_net_G.pth`) to iteration-based (e.g., `100000_net_G.pth`). The `continue_train` flag instructs the model to load the latest checkpoint and resume training from that point.

**Sources:** [options/train_options.py:17-23]()

---

### Training Loop Parameters

These parameters define the training duration and epoch scheduling.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--n_epochs` | int | 100 | Number of epochs with the initial learning rate |
| `--n_epochs_decay` | int | 100 | Number of epochs to linearly decay learning rate to zero |

The total training duration is `n_epochs + n_epochs_decay` epochs. During the first `n_epochs` epochs, the learning rate remains constant at the initial value specified by `--lr`. During the subsequent `n_epochs_decay` epochs, the learning rate linearly decays to zero.

```mermaid
graph TD
    subgraph "Training Schedule"
        E1["Epoch 1 to n_epochs<br/>(default: 1-100)"]
        E2["Epoch n_epochs+1 to n_epochs+n_epochs_decay<br/>(default: 101-200)"]
    end
    
    LR1["Learning Rate = lr<br/>(constant)"]
    LR2["Learning Rate = lr × decay_factor<br/>(linear decay to 0)"]
    
    E1 --> LR1
    E2 --> LR2
    
    LRPolicy["lr_policy='linear'"]
    LRPolicy -.configures.-> LR2
    
    Scheduler["get_scheduler()<br/>in base_model.py"]
    LRPolicy --> Scheduler
    Scheduler --> LR2
```

**Diagram: Learning Rate Schedule**

**Sources:** [options/train_options.py:25-26]()

---

### Optimizer Parameters

These parameters configure the Adam optimizer used for training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lr` | float | 0.0002 | Initial learning rate for Adam optimizer |
| `--beta1` | float | 0.5 | Momentum term (beta1) of Adam optimizer |

The Adam optimizer is instantiated in `BaseModel.setup` using these parameters. The `lr` value is the initial learning rate, which may be modified by the learning rate scheduler during training. The `beta1` value controls the exponential decay rate for the first moment estimates in Adam.

**Note:** A `beta1` value of 0.5 (rather than the default 0.9) is commonly used in GAN training to reduce the momentum and improve stability.

**Sources:** [options/train_options.py:27-28]()

---

### GAN-Specific Parameters

These parameters configure GAN-specific training behavior.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--gan_mode` | str | 'lsgan' | Type of GAN objective: `vanilla`, `lsgan`, or `wgangp` |
| `--pool_size` | int | 50 | Size of image buffer that stores previously generated images |

```mermaid
graph TB
    GANMode["gan_mode parameter"]
    Vanilla["vanilla<br/>(Binary Cross-Entropy)"]
    LSGAN["lsgan<br/>(Least Squares GAN)"]
    WGANGP["wgangp<br/>(Wasserstein GAN-GP)"]
    
    GANMode --> Vanilla
    GANMode --> LSGAN
    GANMode --> WGANGP
    
    GANLoss["GANLoss class<br/>(networks.py)"]
    Vanilla --> GANLoss
    LSGAN --> GANLoss
    WGANGP --> GANLoss
    
    PoolSize["pool_size parameter"]
    ImagePool["ImagePool class<br/>(image_pool.py)"]
    PoolSize --> ImagePool
    
    ImagePool -.buffers.-> GenImages["Generated Images"]
    GenImages -.stabilizes.-> Discriminator["Discriminator Training"]
```

**Diagram: GAN-Specific Configuration Flow**

The `gan_mode` parameter determines the loss function used for adversarial training (see [Loss Functions](#4.4)). The `pool_size` parameter controls the `ImagePool` buffer (see [Image Pool](#8.2)), which stores previously generated images to stabilize discriminator training by preventing it from overfitting to the latest generator outputs.

**Sources:** [options/train_options.py:29-30]()

---

### Learning Rate Policy Parameters

These parameters configure the learning rate scheduling policy.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lr_policy` | str | 'linear' | Learning rate policy: `linear`, `step`, `plateau`, or `cosine` |
| `--lr_decay_iters` | int | 50 | For `step` policy: multiply learning rate by gamma every this many iterations |

```mermaid
graph TB
    LRPolicy["lr_policy"]
    
    Linear["linear<br/>Decay linearly to zero<br/>over n_epochs_decay"]
    Step["step<br/>Multiply by gamma<br/>every lr_decay_iters"]
    Plateau["plateau<br/>Reduce on validation<br/>metric plateau"]
    Cosine["cosine<br/>Cosine annealing<br/>schedule"]
    
    LRPolicy --> Linear
    LRPolicy --> Step
    LRPolicy --> Plateau
    LRPolicy --> Cosine
    
    GetScheduler["get_scheduler()<br/>in base_model.py"]
    
    Linear --> GetScheduler
    Step --> GetScheduler
    Plateau --> GetScheduler
    Cosine --> GetScheduler
    
    GetScheduler --> PyTorchSchedulers["PyTorch lr_scheduler"]
    
    LinearLR["LinearLR"]
    StepLR["StepLR"]
    ReduceLROnPlateau["ReduceLROnPlateau"]
    CosineAnnealingLR["CosineAnnealingLR"]
    
    PyTorchSchedulers --> LinearLR
    PyTorchSchedulers --> StepLR
    PyTorchSchedulers --> ReduceLROnPlateau
    PyTorchSchedulers --> CosineAnnealingLR
```

**Diagram: Learning Rate Policy Options**

The learning rate scheduler is created in `BaseModel.setup` based on the `lr_policy` parameter. The `linear` policy is most commonly used for GAN training and decreases the learning rate linearly to zero over the `n_epochs_decay` period.

**Sources:** [options/train_options.py:31-32]()

---

## Usage in Training Workflow

The following diagram shows how `TrainOptions` parameters flow through the training system and control different aspects of the training loop.

```mermaid
graph TB
    TrainPy["train.py"]
    TrainOpt["TrainOptions.parse()"]
    
    TrainPy --> TrainOpt
    
    subgraph "Created Objects"
        CreateDataset["create_dataset(opt)"]
        CreateModel["create_model(opt)"]
        VisualizerObj["Visualizer(opt)"]
    end
    
    TrainOpt --> CreateDataset
    TrainOpt --> CreateModel
    TrainOpt --> VisualizerObj
    
    subgraph "Training Loop Control"
        NEpochs["n_epochs + n_epochs_decay<br/>(total epochs)"]
        DisplayFreq["display_freq<br/>(visualize every N iters)"]
        PrintFreq["print_freq<br/>(log every N iters)"]
        SaveLatestFreq["save_latest_freq<br/>(save every N iters)"]
        SaveEpochFreq["save_epoch_freq<br/>(save every N epochs)"]
    end
    
    TrainOpt --> NEpochs
    TrainOpt --> DisplayFreq
    TrainOpt --> PrintFreq
    TrainOpt --> SaveLatestFreq
    TrainOpt --> SaveEpochFreq
    
    subgraph "Model Configuration"
        LR["lr, beta1<br/>(optimizer params)"]
        GANMode["gan_mode<br/>(loss function)"]
        PoolSize["pool_size<br/>(image buffer)"]
        LRPolicy["lr_policy<br/>(scheduler)"]
    end
    
    CreateModel --> LR
    CreateModel --> GANMode
    CreateModel --> PoolSize
    CreateModel --> LRPolicy
    
    subgraph "Training Loop Execution"
        IterLoop["for epoch in range(epoch_count, n_epochs + n_epochs_decay + 1)"]
        DataLoop["for i, data in enumerate(dataset)"]
        Forward["model.set_input(data)<br/>model.optimize_parameters()"]
        Display["if total_iters % display_freq == 0:<br/>visualizer.display_current_results()"]
        Print["if total_iters % print_freq == 0:<br/>visualizer.print_current_losses()"]
        SaveLatest["if total_iters % save_latest_freq == 0:<br/>model.save_networks('latest')"]
        SaveEpoch["if epoch % save_epoch_freq == 0:<br/>model.save_networks(epoch)"]
        UpdateLR["model.update_learning_rate()"]
    end
    
    NEpochs --> IterLoop
    IterLoop --> DataLoop
    DataLoop --> Forward
    Forward --> Display
    Display --> Print
    Print --> SaveLatest
    SaveLatest --> SaveEpoch
    SaveEpoch --> UpdateLR
    
    DisplayFreq -.controls.-> Display
    PrintFreq -.controls.-> Print
    SaveLatestFreq -.controls.-> SaveLatest
    SaveEpochFreq -.controls.-> SaveEpoch
```

**Diagram: TrainOptions Parameter Flow in Training Workflow**

The training script [train.py]() instantiates `TrainOptions`, parses command-line arguments, and passes the resulting `opt` object to dataset creation, model creation, and visualizer initialization. Throughout the training loop, the frequency parameters control when different actions occur, while the optimizer and GAN parameters control the training dynamics.

**Sources:** [options/train_options.py:1-36]()

---

## Configuration Examples

### Default Training Configuration

The following command uses all default training options:

```bash
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra_cyclegan --model cycle_gan
```

This results in:
- 200 total epochs (100 constant + 100 decay)
- Learning rate: 0.0002 with linear decay
- LSGAN loss
- Display every 400 iterations
- Save checkpoints every 5000 iterations and every 5 epochs

### Custom Training Configuration

```bash
python train.py \
  --dataroot ./datasets/facades \
  --name facades_pix2pix \
  --model pix2pix \
  --direction BtoA \
  --n_epochs 200 \
  --n_epochs_decay 200 \
  --lr 0.0001 \
  --gan_mode vanilla \
  --display_freq 100 \
  --save_epoch_freq 10 \
  --lr_policy cosine
```

This configuration:
- Trains for 400 total epochs (200 + 200)
- Uses a lower learning rate (0.0001)
- Uses vanilla GAN loss instead of LSGAN
- Displays results more frequently (every 100 iterations)
- Saves checkpoints every 10 epochs
- Uses cosine annealing for learning rate scheduling

### Continue Training from Checkpoint

```bash
python train.py \
  --dataroot ./datasets/horse2zebra \
  --name horse2zebra_cyclegan \
  --model cycle_gan \
  --continue_train \
  --epoch_count 101
```

This loads the latest checkpoint from `checkpoints/horse2zebra_cyclegan/` and continues training from epoch 101, preserving optimizer state and learning rate schedule.

**Sources:** [options/train_options.py:1-36]()

---

## Parameter Interactions

The following table summarizes important interactions between training parameters:

| Parameter Combination | Behavior | Notes |
|----------------------|----------|-------|
| `continue_train=True` + `epoch_count=N` | Resume from epoch N | Must match the checkpoint epoch |
| `save_by_iter=True` + `save_latest_freq` | Save by iteration count | Checkpoint names use iteration numbers |
| `lr_policy=linear` + `n_epochs_decay` | Linear decay to zero | Starts after `n_epochs` epochs |
| `lr_policy=step` + `lr_decay_iters` | Step decay | Multiplies LR by gamma every N iterations |
| `gan_mode=wgangp` | Wasserstein loss | May require different learning rates |
| `pool_size=0` | Disable image pool | Use current generated images only |
| `no_html=True` | Disable HTML output | Reduces disk I/O during training |

**Sources:** [options/train_options.py:1-36]()

---

## Integration with Other Systems

### Model System Integration

The `isTrain=True` flag set by `TrainOptions` enables training-specific behavior in models:
- Initializes optimizers and schedulers in `BaseModel.setup`
- Creates discriminators (not created in test mode)
- Enables gradient computation
- Activates training-specific loss calculations

See [Base Model](#3.1) for details on how models use the `isTrain` flag.

### Dataset System Integration

The `phase` parameter (default: 'train') is passed to datasets to:
- Enable data augmentation transforms (random flips, crops)
- Configure dataset loading modes
- Control batch shuffling and sampling

See [Base Dataset](#5.1) for transform configuration based on the `phase` parameter.

### Visualization System Integration

The display and print frequency parameters directly control the `Visualizer` class behavior:
- `display_freq`: Controls `display_current_results` calls
- `print_freq`: Controls `print_current_losses` calls
- `update_html_freq`: Controls HTML report generation
- `no_html`: Disables HTML output entirely

See [Visualizer](#8.1) for details on visualization and logging.

**Sources:** [options/train_options.py:1-36]()

---

# Page: Testing Options

# Testing Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/test_options.py](options/test_options.py)
- [scripts/test_before_push.py](scripts/test_before_push.py)
- [test.py](test.py)

</details>



This page documents the command-line options available for testing and inference in the pytorch-CycleGAN-and-pix2pix framework. Testing options control how models are evaluated, how results are generated, and where outputs are saved. For information about training options, see [Training Options](#5.1).

## Overview of Testing System

Testing in pytorch-CycleGAN-and-pix2pix follows a structured workflow where command-line arguments control most aspects of the inference process. The `TestOptions` class extends the base options framework to provide testing-specific parameters.

```mermaid
flowchart TD
    subgraph "Testing System"
        CLI["Command Line Interface"]
        TO["TestOptions"]
        BO["BaseOptions"]
        Test["test.py"]
        
        CLI --> TO
        TO --> |"inherits"| BO
        TO --> |"provides options to"| Test
        Test --> |"creates"| Model["Model (test/cyclegan/pix2pix)"]
        Test --> |"creates"| Dataset["Dataset (single/aligned/unaligned)"]
        Model --> |"processes"| Images["Generate Output Images"]
        Dataset --> |"provides"| Images
        Images --> |"saved to"| HTML["HTML Results Page"]
    end
```

Sources: [options/test_options.py:1-23](), [options/base_options.py:9-139](), [test.py:29-80]()

## TestOptions Class Structure

The options system is designed with inheritance to separate common options from testing-specific ones:

```mermaid
classDiagram
    class BaseOptions {
        +initialize(parser)
        +gather_options()
        +print_options(opt)
        +parse()
        #common model options
        #common dataset options
    }
    
    class TestOptions {
        +initialize(parser)
        #test-specific options
        #isTrain = False
    }
    
    BaseOptions <|-- TestOptions
```

Sources: [options/test_options.py:4-23](), [options/base_options.py:9-139]()

## Testing-Specific Command-Line Options

The following options are specific to the testing process and are defined in the `TestOptions` class:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--results_dir` | string | `./results/` | Directory where test results are saved |
| `--aspect_ratio` | float | 1.0 | Aspect ratio of result images |
| `--phase` | string | 'test' | Phase to use (train, val, test, etc.) |
| `--eval` | boolean flag | False | Use evaluation mode during testing (affects BatchNorm and Dropout) |
| `--num_test` | integer | 50 | Maximum number of test images to process |

Additionally, `TestOptions` sets these default values:
- Sets `model` to 'test'
- Sets `load_size` equal to `crop_size` to avoid unwanted cropping during testing

Sources: [options/test_options.py:10-22]()

## Hard-Coded Testing Parameters

Some parameters are hard-coded in `test.py` regardless of command-line arguments:

| Parameter | Forced Value | Reason |
|-----------|--------------|--------|
| `num_threads` | 0 | Test code only supports single-threaded operation |
| `batch_size` | 1 | Test code only supports processing one image at a time |
| `serial_batches` | True | Disables data shuffling for deterministic results |
| `no_flip` | True | Prevents image flipping for consistent results |
| `display_id` | -1 | Disables Visdom visualization during testing |

Sources: [test.py:44-49]()

## Common Options from BaseOptions

In addition to testing-specific options, all options from `BaseOptions` are available. Key options include:

### Model Options
- `--model`: Model type (`cycle_gan`, `pix2pix`, or `test`)
- `--netG`: Generator architecture
- `--netD`: Discriminator architecture
- `--ngf`: Number of generator filters
- `--ndf`: Number of discriminator filters
- `--norm`: Normalization type
- `--no_dropout`: Disable dropout in the generator

### Dataset Options
- `--dataroot`: Path to the dataset
- `--dataset_mode`: How to load the dataset (`aligned`, `unaligned`, `single`, or `colorization`)
- `--direction`: Direction of translation (`AtoB` or `BtoA`)
- `--load_size`: Size to load the images
- `--crop_size`: Size to crop the images
- `--preprocess`: Preprocessing operations

### Checkpoint Options
- `--checkpoints_dir`: Directory where models are saved
- `--name`: Name of the experiment
- `--epoch`: Which epoch to load from (default: 'latest')
- `--load_iter`: Which iteration to load from

Sources: [options/base_options.py:22-56]()

## Testing Workflow

The testing process in `test.py` follows this sequence:

```mermaid
flowchart TD
    A["Parse TestOptions"] --> B["Apply Hard-coded Parameters"]
    B --> C["Create Dataset"]
    C --> D["Create Model"]
    D --> E["Setup Model (Load Networks)"]
    E --> F["Create Web Directory for Results"]
    F --> G["Optional: Enable Eval Mode"]
    G --> H["Loop Through Test Images"]
    H --> I["Set Input Data"]
    I --> J["Run Model Inference"]
    J --> K["Get Visual Results"]
    K --> L["Save Images to HTML"]
    L --> M["Save HTML"]
    
    H -->|"i < num_test"| I
    L -->|"Next Image"| H
```

Sources: [test.py:42-80]()

## Testing Models with Different Dataset Modes

The testing options affect how different types of models are tested:

```mermaid
flowchart TD
    TO["TestOptions"]
    TO --> |"model=cycle_gan"| CG["Test CycleGAN Model"]
    TO --> |"model=pix2pix"| P2P["Test Pix2Pix Model"]
    TO --> |"model=test"| TM["Test TestModel"]
    
    CG --> |"dataset_mode=unaligned"| CGD["Create UnalignedDataset<br/>Test both AtoB and BtoA"]
    P2P --> |"dataset_mode=aligned"| P2PD["Create AlignedDataset<br/>Test in direction specified by --direction"]
    TM --> |"dataset_mode=single"| TMD["Create SingleDataset<br/>Test one-sided generation"]
```

Sources: [test.py:50-52](), [options/test_options.py:19-21]()

## Common Testing Scenarios and Examples

### Testing CycleGAN (Both Directions)

To test a CycleGAN model on both directions (A→B and B→A):

```
python test.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan
```

This will:
- Load the model from `./checkpoints/maps_cyclegan/`
- Use the `UnalignedDataset` to load test images from both domains
- Generate and save results for both A→B and B→A translations

### Testing CycleGAN (One Direction Only)

For testing only one direction of a CycleGAN model:

```
python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout
```

This will:
- Set `--model` to `test` (automatically sets `--dataset_mode` to `single`)
- Only load images from testA directory
- Apply the model to generate B-domain images

### Testing Pix2Pix

For testing a pix2pix model:

```
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

This will:
- Load the model from `./checkpoints/facades_pix2pix/`
- Set the translation direction to B→A (condition→target)
- Use the `AlignedDataset` to load paired test images

Sources: [test.py:9-27]()

## Important Notes About Testing

1. **Evaluation Mode** - The `--eval` flag affects layers like BatchNorm and Dropout:
   - For pix2pix: Can significantly affect results as the original pix2pix uses batchnorm and dropout
   - For CycleGAN: Has minimal effect as CycleGAN uses instance normalization without dropout

2. **No Cropping** - During testing, images are typically not cropped to preserve the entire image content. This is enforced by setting `load_size` equal to `crop_size`.

3. **Results Directory** - Results are saved at `[results_dir]/[name]/[phase]_[epoch]/` with an HTML visualization file.

4. **Wandb Integration** - If the `--use_wandb` flag is provided, test results will be logged to Weights & Biases.

Sources: [test.py:59-80](), [options/test_options.py:20-21](), [test.py:54-57](), [test.py:65-69]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/base_model.py](models/base_model.py)

</details>



## Purpose and Scope

This document provides an overview of the model architecture system in the PyTorch-CycleGAN-and-pix2pix repository. It explains the `BaseModel` abstraction and the four concrete model implementations: `CycleGANModel`, `Pix2PixModel`, `TestModel`, and `ColorizationModel`. Each model type is designed for different image-to-image translation tasks and training paradigms.

For detailed documentation of individual model implementations, see:
- Base Model infrastructure: [Base Model](#3.1)
- CycleGAN for unpaired translation: [CycleGAN Model](#3.2)
- Pix2Pix for paired translation: [Pix2Pix Model](#3.3)
- Inference-only model: [Test Model](#3.4)
- Colorization specialization: [Colorization Model](#3.5)

For neural network architectures used by models, see [Network Architecture](#4). For configuration options, see [Configuration System](#2).

## Model System Architecture

The model system is organized as a class hierarchy with `BaseModel` as the abstract base class. All models follow a common interface while implementing task-specific logic.

### Model Class Hierarchy

```mermaid
graph TD
    ABC["ABC<br/>(Abstract Base Class)"]
    
    BaseModel["BaseModel<br/>models/base_model.py"]
    
    CycleGANModel["CycleGANModel<br/>models/cycle_gan_model.py"]
    Pix2PixModel["Pix2PixModel<br/>models/pix2pix_model.py"]
    TestModel["TestModel<br/>models/test_model.py"]
    ColorizationModel["ColorizationModel<br/>models/colorization_model.py"]
    
    ABC --> BaseModel
    BaseModel --> CycleGANModel
    BaseModel --> Pix2PixModel
    BaseModel --> TestModel
    Pix2PixModel --> ColorizationModel
    
    BaseModel -.uses.-> networks["networks.py<br/>Generator & Discriminator<br/>Architectures"]
    
    CycleGANModel -.uses.-> networks
    Pix2PixModel -.uses.-> networks
    TestModel -.uses.-> networks
```

**Sources:** [models/base_model.py:1-307]()

### Model Factory Pattern

Models are instantiated through a factory function that selects the appropriate class based on the `--model` command-line option:

```mermaid
graph LR
    UserInput["User specifies<br/>--model flag"]
    Factory["models/__init__.py<br/>create_model()"]
    
    UserInput --> Factory
    
    Factory --> CycleGAN["model = 'cycle_gan'<br/>CycleGANModel"]
    Factory --> Pix2Pix["model = 'pix2pix'<br/>Pix2PixModel"]
    Factory --> Test["model = 'test'<br/>TestModel"]
    Factory --> Colorization["model = 'colorization'<br/>ColorizationModel"]
    
    CycleGAN --> Instance["model.setup(opt)<br/>Initialize networks"]
    Pix2Pix --> Instance
    Test --> Instance
    Colorization --> Instance
```

**Sources:** Diagram 4 from high-level architecture

## BaseModel Abstraction

The `BaseModel` class [models/base_model.py:10-307]() provides a common foundation for all models. It is an abstract base class that defines the interface all models must implement.

### Required Methods for Subclasses

| Method | Purpose | Called By |
|--------|---------|-----------|
| `__init__(self, opt)` | Initialize model-specific networks and parameters | Factory function |
| `set_input(self, input)` | Unpack data from dataloader and preprocess | Training/testing loop |
| `forward(self)` | Run forward pass through networks | `optimize_parameters()` and `test()` |
| `optimize_parameters(self)` | Compute losses, gradients, update weights | Training loop only |
| `modify_commandline_options(parser, is_train)` | Add model-specific command-line options (optional) | Options parsing |

**Sources:** [models/base_model.py:11-18](), [models/base_model.py:48-78]()

### Core Attributes

Subclasses must define four key lists in their `__init__` method:

| Attribute | Type | Purpose | Example |
|-----------|------|---------|---------|
| `self.loss_names` | `list[str]` | Loss terms to plot and log | `['G_A', 'D_A', 'cycle_A']` |
| `self.model_names` | `list[str]` | Network names for saving/loading | `['G_A', 'G_B', 'D_A', 'D_B']` |
| `self.visual_names` | `list[str]` | Images to display and save | `['real_A', 'fake_B', 'rec_A']` |
| `self.optimizers` | `list[Optimizer]` | Optimizer instances for each network | `[optimizer_G, optimizer_D]` |

**Sources:** [models/base_model.py:28-33](), [models/base_model.py:41-44]()

### Common Functionality Provided by BaseModel

```mermaid
graph TB
    BaseModel["BaseModel"]
    
    BaseModel --> Setup["setup(opt)<br/>Initialize & load networks"]
    BaseModel --> Save["save_networks(epoch)<br/>Save checkpoints"]
    BaseModel --> Load["load_networks(epoch)<br/>Load checkpoints"]
    BaseModel --> Test["test()<br/>Forward pass in eval mode"]
    BaseModel --> LR["update_learning_rate()<br/>Adjust learning rate"]
    BaseModel --> Getters["get_current_visuals()<br/>get_current_losses()<br/>get_image_paths()"]
    BaseModel --> DDP["DDP Support<br/>DistributedDataParallel wrapping"]
    
    Setup --> InitNet["networks.init_net()"]
    Setup --> LoadCheckpoint["Load from .pth file"]
    Setup --> DDPWrap["Wrap with DDP if distributed"]
    Setup --> Scheduler["Create LR schedulers"]
    
    Save --> UnwrapDDP["Unwrap DDP wrapper"]
    Save --> UnwrapCompile["Unwrap torch.compile"]
    Save --> SaveState["torch.save(state_dict)"]
```

**Sources:** [models/base_model.py:80-307]()

## Concrete Model Implementations

The repository provides four concrete model implementations, each designed for different translation scenarios:

### Model Comparison Table

| Model | Networks | Dataset Type | Loss Components | Primary Use Case |
|-------|----------|--------------|-----------------|------------------|
| **CycleGANModel** | 2 Generators (`G_A`, `G_B`)<br/>2 Discriminators (`D_A`, `D_B`) | UnalignedDataset<br/>(unpaired images) | GAN loss<br/>Cycle consistency loss<br/>Identity loss (optional) | Domain translation without paired examples<br/>(e.g., horse↔zebra, photo↔painting) |
| **Pix2PixModel** | 1 Generator (`G`)<br/>1 Discriminator (`D`) | AlignedDataset<br/>(paired images) | GAN loss<br/>L1 reconstruction loss | Paired translation with ground truth<br/>(e.g., edges→photo, label→image) |
| **TestModel** | 1 Generator only<br/>No discriminators | Single/Aligned/Unaligned<br/>(inference mode) | None (inference only) | Deploy pre-trained models for inference<br/>One-direction generation |
| **ColorizationModel** | Inherits from Pix2Pix<br/>1 Generator + 1 Discriminator | ColorizationDataset<br/>(Lab color space) | GAN loss<br/>L1 loss in Lab space | Automatic colorization<br/>(grayscale → color) |

**Sources:** Diagram 4 from high-level architecture

### CycleGANModel Overview

`CycleGANModel` implements unpaired image-to-image translation using cycle-consistent adversarial networks. It maintains two generators for bidirectional translation (`G_A: A→B` and `G_B: B→A`) and two discriminators (`D_A` and `D_B`).

**Key characteristics:**
- Uses `UnalignedDataset` with separate directories for domain A and domain B
- Implements cycle consistency loss: `||G_B(G_A(x)) - x||` and `||G_A(G_B(y)) - y||`
- Optional identity loss to preserve color composition
- Uses `ImagePool` to buffer previously generated images for discriminator training

For detailed documentation, see [CycleGAN Model](#3.2).

**Sources:** Diagram 4 from high-level architecture

### Pix2PixModel Overview

`Pix2PixModel` implements conditional GANs for paired image-to-image translation. It uses a single generator-discriminator pair and requires paired training data.

**Key characteristics:**
- Uses `AlignedDataset` where input/output pairs are concatenated side-by-side
- Implements PatchGAN discriminator for texture-level adversarial loss
- Strong L1 reconstruction loss weighted 100:1 against GAN loss
- Generator is conditioned on input image (not random noise)

For detailed documentation, see [Pix2Pix Model](#3.3).

**Sources:** Diagram 4 from high-level architecture

### TestModel Overview

`TestModel` is a lightweight inference-only model that loads a pre-trained generator without discriminators or training logic.

**Key characteristics:**
- Only loads generator network (no discriminators)
- No `optimize_parameters()` implementation (raises error if called)
- Works with any dataset type (single image, aligned, unaligned)
- Typically used to deploy CycleGAN models for one-direction translation

For detailed documentation, see [Test Model](#3.4).

**Sources:** Diagram 4 from high-level architecture

### ColorizationModel Overview

`ColorizationModel` extends `Pix2PixModel` specifically for automatic image colorization tasks. It operates in Lab color space rather than RGB.

**Key characteristics:**
- Inherits from `Pix2PixModel` 
- Uses `ColorizationDataset` which converts RGB to Lab color space
- Input: L channel (grayscale lightness)
- Output: ab channels (color information)
- Reconstruction loss computed in Lab space

For detailed documentation, see [Colorization Model](#3.5).

**Sources:** Diagram 4 from high-level architecture

## Model Lifecycle

The following diagram shows how a model progresses through its lifecycle from creation to inference:

```mermaid
graph TD
    Create["models.__init__.create_model(opt)"]
    
    Create --> Factory["Select model class<br/>based on opt.model"]
    Factory --> Init["model.__init__(opt)"]
    
    Init --> DefineNetworks["Define networks:<br/>self.netG, self.netD, etc."]
    Init --> DefineLosses["Define loss_names:<br/>['G_GAN', 'D_real', ...]"]
    Init --> DefineVisuals["Define visual_names:<br/>['real_A', 'fake_B', ...]"]
    Init --> DefineOptimizers["Create optimizers:<br/>Adam, SGD, etc."]
    
    DefineNetworks --> Setup["model.setup(opt)"]
    DefineLosses --> Setup
    DefineVisuals --> Setup
    DefineOptimizers --> Setup
    
    Setup --> InitWeights["networks.init_net()<br/>Initialize weights"]
    Setup --> LoadCheckpoint{"opt.continue_train<br/>or not opt.isTrain?"}
    LoadCheckpoint -->|Yes| LoadPth["Load from .pth file"]
    LoadCheckpoint -->|No| SkipLoad["Skip loading"]
    LoadPth --> DDPCheck
    SkipLoad --> DDPCheck
    
    DDPCheck{"dist.is_initialized()?"}
    DDPCheck -->|Yes| WrapDDP["Wrap with<br/>DistributedDataParallel"]
    DDPCheck -->|No| NoDDP["Single GPU/CPU"]
    
    WrapDDP --> CreateSchedulers
    NoDDP --> CreateSchedulers
    CreateSchedulers["Create LR schedulers<br/>for opt.lr_policy"]
    
    CreateSchedulers --> Ready["Model ready for<br/>training/testing"]
    
    Ready --> TrainLoop{"opt.isTrain?"}
    TrainLoop -->|Yes| SetInput["model.set_input(data)"]
    TrainLoop -->|No| TestLoop["model.test()"]
    
    SetInput --> Optimize["model.optimize_parameters()"]
    Optimize --> Forward["model.forward()"]
    Forward --> Backward["Compute losses + gradients"]
    Backward --> UpdateWeights["optimizer.step()"]
    UpdateWeights --> NextIter["Next iteration"]
    
    TestLoop --> ForwardOnly["model.forward()<br/>(no grad)"]
    ForwardOnly --> SaveResults["Save generated images"]
```

**Sources:** [models/base_model.py:20-131](), Diagram 5 from high-level architecture

### Setup Phase Details

The `setup()` method [models/base_model.py:80-131]() performs critical initialization:

1. **Network Initialization**: For each network name in `self.model_names`:
   - Initialize weights using `networks.init_net()` with specified `init_type` and `init_gain`
   - Load checkpoint if in test mode or continuing training
   - Move network to appropriate device (CPU or GPU)

2. **Distributed Training**: If `dist.is_initialized()`:
   - Wrap each network with `torch.nn.parallel.DistributedDataParallel`
   - Synchronize all processes with `dist.barrier()`
   - Verify that `opt.norm == 'syncbatch'` for proper batch normalization

3. **Learning Rate Schedulers**: Create schedulers for each optimizer using `networks.get_scheduler()`

**Sources:** [models/base_model.py:80-131]()

## Model Configuration and Selection

Models are selected and configured through the command-line options system. The `--model` flag determines which model class is instantiated.

### Command-Line Selection

```bash
# Train CycleGAN for unpaired translation
python train.py --dataroot ./datasets/horse2zebra --model cycle_gan --name horse2zebra_cyclegan

# Train Pix2Pix for paired translation
python train.py --dataroot ./datasets/facades --model pix2pix --name facades_pix2pix --direction BtoA

# Test with pre-trained model
python test.py --dataroot ./datasets/horse2zebra/testA --model test --name horse2zebra_pretrained

# Train colorization model
python train.py --dataroot ./datasets/coco --model colorization --name coco_colorization
```

### Model-Specific Options

Each model can define additional command-line options via `modify_commandline_options()`:

```mermaid
graph LR
    BaseOptions["BaseOptions.initialize()"]
    
    BaseOptions --> ImportModel["Import model class"]
    ImportModel --> ModifyOptions["model.modify_commandline_options(parser, is_train)"]
    
    ModifyOptions --> CycleGAN["CycleGAN adds:<br/>--lambda_A (cycle loss weight)<br/>--lambda_B (cycle loss weight)<br/>--lambda_identity (identity loss weight)"]
    
    ModifyOptions --> Pix2Pix["Pix2Pix adds:<br/>--lambda_L1 (L1 loss weight)<br/>--direction (AtoB or BtoA)"]
    
    ModifyOptions --> Test["Test adds:<br/>--results_dir (output directory)<br/>--aspect_ratio (resize aspect)"]
    
    ModifyOptions --> Colorization["Colorization inherits<br/>from Pix2Pix options"]
```

**Sources:** [models/base_model.py:48-59](), [Configuration System](#2)

## Checkpoint Management

Models support saving and loading checkpoints for training continuation and inference.

### Saving Checkpoints

The `save_networks()` method [models/base_model.py:185-207]() handles checkpoint saving:

1. Only rank 0 process saves in distributed training
2. Unwraps DDP wrapper if present: `net.module`
3. Unwraps `torch.compile` if present: `net._orig_mod`
4. Saves clean state dict to `{epoch}_net_{name}.pth`

### Loading Checkpoints

The `load_networks()` or checkpoint loading in `setup()` [models/base_model.py:92-110]() handles loading:

1. Loads state dict from checkpoint file
2. Patches InstanceNorm compatibility issues from older PyTorch versions
3. Loads weights into network
4. Synchronizes all processes with `dist.barrier()` in distributed mode

### Checkpoint Naming Convention

Checkpoints follow this naming pattern:
- Training: `{epoch}_net_{network_name}.pth` (e.g., `latest_net_G.pth`)
- Iteration-based: `iter_{iteration}_net_{network_name}.pth` (e.g., `iter_100000_net_G.pth`)

**Sources:** [models/base_model.py:185-246]()

## Distributed Training Support

`BaseModel` provides built-in support for distributed data parallel (DDP) training across multiple GPUs. See [Distributed Training](#6.2) for details.

Key DDP features:
- Automatic DDP wrapping in `setup()` when `dist.is_initialized()`
- Proper unwrapping for checkpoint saving
- Synchronization barriers after network loading
- Rank 0 only saves checkpoints and logs to prevent I/O contention

**Sources:** [models/base_model.py:116-123](), [models/base_model.py:188-189](), [models/base_model.py:244-246](), Diagram 6 from high-level architecture

---

# Page: Base Model

# Base Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/base_model.py](models/base_model.py)

</details>



## Purpose and Scope

The `BaseModel` class is an abstract base class (ABC) that provides common infrastructure for all model implementations in the repository. It defines the interface that concrete models must implement and provides shared functionality for network management, checkpoint saving/loading, optimizer configuration, distributed training support, and visualization integration.

For documentation on specific model implementations that inherit from `BaseModel`, see:
- [CycleGAN Model](#3.2) for unpaired image-to-image translation
- [Pix2Pix Model](#3.3) for paired image-to-image translation  
- [Test Model](#3.4) for inference-only mode
- [Colorization Model](#3.5) for automatic colorization

**Sources:** [models/base_model.py:10-18]()

---

## Abstract Methods

Subclasses must implement five key methods to create a functional model. The `BaseModel` class enforces this contract through Python's ABC (Abstract Base Class) mechanism.

| Method | Parameters | Purpose | Called By |
|--------|------------|---------|-----------|
| `__init__` | `opt` | Initialize model, networks, and attributes | Model factory |
| `set_input` | `input: dict` | Unpack and preprocess data from dataloader | Training/testing loop |
| `forward` | None | Produce intermediate results (forward pass) | `optimize_parameters`, `test` |
| `optimize_parameters` | None | Compute losses, gradients, update weights | Training loop |
| `modify_commandline_options` | `parser`, `is_train` | (Optional) Add model-specific CLI options | Options system |

### Method Signatures

```python
@abstractmethod
def set_input(self, input):
    """Unpack input data from the dataloader and perform necessary pre-processing steps."""
    pass

@abstractmethod
def forward(self):
    """Run forward pass; called by both functions <optimize_parameters> and <test>."""
    pass

@abstractmethod
def optimize_parameters(self):
    """Calculate losses, gradients, and update network weights; called in every training iteration"""
    pass
```

**Sources:** [models/base_model.py:48-78]()

---

## Initialization Pattern

The `BaseModel.__init__` method establishes the foundation that all subclasses build upon. Subclasses must call `BaseModel.__init__(self, opt)` first, then populate four critical attribute lists.

### Required Initialization Attributes

```mermaid
graph LR
    subgraph "BaseModel.__init__ Sets Up"
        A["opt: Options object"]
        B["isTrain: bool"]
        C["save_dir: Path"]
        D["device: torch.device"]
        E["Empty lists initialized"]
    end
    
    subgraph "Subclass Must Populate"
        F["loss_names: list[str]"]
        G["model_names: list[str]"]
        H["visual_names: list[str]"]
        I["optimizers: list[Optimizer]"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
```

**Diagram: BaseModel initialization requirements**

| Attribute | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `loss_names` | `list[str]` | Training losses to plot and save | `['D_A', 'G_A', 'cycle_A']` |
| `model_names` | `list[str]` | Networks used in training | `['G_A', 'G_B', 'D_A', 'D_B']` |
| `visual_names` | `list[str]` | Images to display and save | `['real_A', 'fake_B', 'rec_A']` |
| `optimizers` | `list[Optimizer]` | Optimizers for network updates | `[optimizer_G, optimizer_D]` |

### Initialization Code Flow

```mermaid
flowchart TD
    A["Subclass.__init__(opt)"] --> B["Call BaseModel.__init__(opt)"]
    B --> C["Set self.opt, self.isTrain, self.save_dir, self.device"]
    B --> D["Initialize empty lists:<br/>loss_names, model_names,<br/>visual_names, optimizers"]
    B --> E["Set cudnn.benchmark = True<br/>(if preprocess != 'scale_width')"]
    D --> F["Subclass defines networks"]
    F --> G["Subclass populates loss_names"]
    F --> H["Subclass populates model_names"]
    F --> I["Subclass populates visual_names"]
    F --> J["Subclass creates optimizers"]
    G --> K["Call self.setup(opt)"]
    H --> K
    I --> K
    J --> K
```

**Diagram: Initialization sequence from subclass to BaseModel**

**Sources:** [models/base_model.py:20-46]()

---

## Network Management

The `BaseModel` provides comprehensive network lifecycle management including initialization, device placement, weight initialization, checkpoint saving/loading, and distributed training wrapper application.

### Setup Process

The `setup()` method is the central hub for network initialization. It handles:
1. Network initialization with weight initialization strategies
2. Checkpoint loading (if continuing training or testing)
3. Device placement (CPU/GPU)
4. DDP wrapper application (if distributed training enabled)
5. Network architecture printing
6. Learning rate scheduler creation

```mermaid
flowchart TD
    A["setup(opt)"] --> B{"For each name in model_names"}
    B --> C["Get network: getattr(self, 'net' + name)"]
    C --> D["networks.init_net(net, init_type, init_gain)"]
    D --> E{"Load checkpoint?<br/>(not isTrain or continue_train)"}
    E -->|Yes| F["Construct load_path"]
    F --> G["torch.load(load_path)"]
    G --> H["__patch_instance_norm_state_dict"]
    H --> I["net.load_state_dict(state_dict)"]
    E -->|No| J["net.to(device)"]
    I --> J
    J --> K{"dist.is_initialized()?"}
    K -->|Yes| L["Wrap with DDP"]
    L --> M["dist.barrier()"]
    K -->|No| N["Continue"]
    M --> N
    N --> B
    B -->|Done| O["print_networks(verbose)"]
    O --> P{"isTrain?"}
    P -->|Yes| Q["Create schedulers for optimizers"]
    P -->|No| R["End"]
    Q --> R
```

**Diagram: setup() method workflow**

### Weight Initialization

The network initialization delegates to the `networks.init_net()` function, which applies the specified initialization strategy (`init_type`) from these options:

| Init Type | Description | Gain Factor |
|-----------|-------------|-------------|
| `normal` | Normal distribution N(0, gain) | Default: 0.02 |
| `xavier` | Xavier/Glorot uniform initialization | Calculated |
| `kaiming` | He initialization | Calculated |
| `orthogonal` | Orthogonal matrix initialization | Default: 0.02 |

**Sources:** [models/base_model.py:80-130]()

### Checkpoint Management

#### Saving Checkpoints

The `save_networks()` method handles checkpoint persistence with support for both DDP and torch.compile:

```mermaid
flowchart TD
    A["save_networks(epoch)"] --> B{"dist.is_initialized()?"}
    B -->|Yes| C{"dist.get_rank() == 0?"}
    B -->|No| D["Proceed with save"]
    C -->|Yes| D
    C -->|No| E["Return (skip save)"]
    D --> F{"For each name in model_names"}
    F --> G["Get net = getattr(self, 'net' + name)"]
    G --> H{"hasattr(net, 'module')?<br/>(DDP wrapper)"}
    H -->|Yes| I["model_to_save = net.module"]
    H -->|No| J["model_to_save = net"]
    I --> K{"hasattr(model_to_save, '_orig_mod')?<br/>(torch.compile wrapper)"}
    J --> K
    K -->|Yes| L["model_to_save = model_to_save._orig_mod"]
    K -->|No| M["torch.save(model_to_save.state_dict(), save_path)"]
    L --> M
    M --> F
```

**Diagram: save_networks() unwrapping and saving logic**

The method unwraps two layers of wrappers:
1. **DDP wrapper**: Extracts `net.module` if the network is wrapped with `torch.nn.parallel.DistributedDataParallel`
2. **torch.compile wrapper**: Extracts `_orig_mod` if the network has been compiled

Checkpoint filename format: `{epoch}_net_{name}.pth` (e.g., `latest_net_G_A.pth`)

**Sources:** [models/base_model.py:185-207]()

#### Loading Checkpoints

The `load_networks()` method restores network state with InstanceNorm compatibility patching:

```mermaid
flowchart TD
    A["load_networks(epoch)"] --> B{"For each name in model_names"}
    B --> C["Construct load_path:<br/>save_dir / f'{epoch}_net_{name}.pth'"]
    C --> D["Get net = getattr(self, 'net' + name)"]
    D --> E{"isinstance(net, DDP)?"}
    E -->|Yes| F["net = net.module"]
    E -->|No| G["state_dict = torch.load(load_path)"]
    F --> G
    G --> H{"hasattr(state_dict, '_metadata')?"}
    H -->|Yes| I["del state_dict._metadata"]
    H -->|No| J["For each key in state_dict"]
    I --> J
    J --> K["__patch_instance_norm_state_dict"]
    K --> L["net.load_state_dict(state_dict)"]
    L --> B
    B -->|Done| M{"dist.is_initialized()?"}
    M -->|Yes| N["dist.barrier()"]
    M -->|No| O["End"]
    N --> O
```

**Diagram: load_networks() checkpoint restoration flow**

The `__patch_instance_norm_state_dict()` method handles backward compatibility with older PyTorch versions that stored InstanceNorm statistics differently. It removes `running_mean`, `running_var`, and `num_batches_tracked` keys for InstanceNorm layers.

**Sources:** [models/base_model.py:221-246](), [models/base_model.py:209-219]()

---

## Distributed Training Support

The `BaseModel` integrates seamlessly with PyTorch's Distributed Data Parallel (DDP) for multi-GPU training.

### DDP Initialization in setup()

```mermaid
sequenceDiagram
    participant S as setup()
    participant N as Network
    participant T as torch.load
    participant D as DDP
    participant B as dist.barrier()
    
    S->>N: Initialize weights
    S->>T: Load checkpoint (if applicable)
    T-->>N: Load state_dict
    S->>N: Move to device
    S->>D: Check dist.is_initialized()
    alt Distributed Training
        D->>N: Wrap with DistributedDataParallel
        D->>B: Synchronize all processes
        B-->>S: All processes ready
    else Single GPU
        S->>S: Continue without DDP
    end
```

**Diagram: DDP integration in network setup**

### Key DDP Features

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Wrapper Application** | `torch.nn.parallel.DistributedDataParallel(net, device_ids=[self.device.index])` | [models/base_model.py:121]() |
| **Checkpoint Saving** | Only rank 0 saves to avoid I/O conflicts | [models/base_model.py:189]() |
| **Synchronization** | `dist.barrier()` after DDP wrap and load | [models/base_model.py:123](), [models/base_model.py:246]() |
| **Unwrapping** | Extract `net.module` before saving/loading | [models/base_model.py:197](), [models/base_model.py:231]() |

### SyncBatchNorm Validation

The code includes validation to ensure correct normalization layer usage in distributed training:

```python
if dist.is_initialized():
    if self.opt.norm == "syncbatch":
        raise ValueError(
            f"For distributed training, opt.norm must be 'syncbatch' or 'inst', "
            f"but got '{self.opt.norm}'. "
            "Please set --norm syncbatch for multi-GPU training."
        )
```

Note: This appears to be a validation error message - it should check for `!= "syncbatch"` but the code validates `== "syncbatch"`. This may be a bug or the message may be misleading.

**Sources:** [models/base_model.py:116-125]()

---

## Training Support

### Optimizer and Scheduler Management

The `BaseModel` expects subclasses to populate the `self.optimizers` list during initialization. The `setup()` method then creates learning rate schedulers for each optimizer.

```mermaid
graph LR
    A["Subclass creates optimizers<br/>(e.g., Adam for G, Adam for D)"] --> B["Populates self.optimizers list"]
    B --> C["setup() called"]
    C --> D["For each optimizer"]
    D --> E["networks.get_scheduler(optimizer, opt)"]
    E --> F["Append to self.schedulers"]
    F --> D
```

**Diagram: Optimizer and scheduler creation flow**

### Learning Rate Updates

The `update_learning_rate()` method is called at the end of each epoch to adjust learning rates according to the configured policy:

```python
def update_learning_rate(self):
    """Update learning rates for all the networks; called at the end of every epoch"""
    old_lr = self.optimizers[0].param_groups[0]["lr"]
    for scheduler in self.schedulers:
        if self.opt.lr_policy == "plateau":
            scheduler.step(self.metric)  # Requires validation metric
        else:
            scheduler.step()  # Step-based policies (linear, step, etc.)
    
    lr = self.optimizers[0].param_groups[0]["lr"]
    print(f"learning rate {old_lr:.7f} -> {lr:.7f}")
```

For learning rate policy details and scheduler configuration, see [Training Options](#2.2).

**Sources:** [models/base_model.py:157-167]()

---

## Visualization and Monitoring

The `BaseModel` provides methods for the visualization system to extract losses and images for monitoring. For details on how these are used, see [Visualizer](#8.1).

### Loss Tracking

```mermaid
flowchart LR
    A["Subclass defines loss_names<br/>['D_A', 'G_A', 'cycle_A']"] --> B["During training:<br/>setattr(self, 'loss_D_A', loss_value)"]
    B --> C["Visualizer calls<br/>model.get_current_losses()"]
    C --> D["For name in loss_names:<br/>get loss_D_A, loss_G_A, loss_cycle_A"]
    D --> E["Returns OrderedDict<br/>{'D_A': 0.5, 'G_A': 1.2, ...}"]
    E --> F["Visualizer logs to W&B/console"]
```

**Diagram: Loss tracking and retrieval flow**

### Image Visualization

```mermaid
flowchart LR
    A["Subclass defines visual_names<br/>['real_A', 'fake_B', 'rec_A']"] --> B["During forward:<br/>setattr(self, 'real_A', tensor)"]
    B --> C["Visualizer calls<br/>model.get_current_visuals()"]
    C --> D["For name in visual_names:<br/>get real_A, fake_B, rec_A tensors"]
    D --> E["Returns OrderedDict<br/>{'real_A': tensor, 'fake_B': tensor, ...}"]
    E --> F["Visualizer converts to images<br/>and displays"]
```

**Diagram: Image visualization flow**

**Sources:** [models/base_model.py:169-183]()

---

## Utility Methods

### Evaluation Mode

The `eval()` method switches all networks to evaluation mode (disables dropout, BatchNorm uses running statistics):

```python
def eval(self):
    """Make models eval mode during test time"""
    for name in self.model_names:
        if isinstance(name, str):
            net = getattr(self, "net" + name)
            net.eval()
```

### Test-Time Forward Pass

The `test()` method provides a no-gradient forward pass for inference:

```python
def test(self):
    """Forward function used in test time.
    
    This function wraps <forward> function in no_grad() so we don't save 
    intermediate steps for backprop. It also calls <compute_visuals> to 
    produce additional visualization results
    """
    with torch.no_grad():
        self.forward()
        self.compute_visuals()
```

### Gradient Control

The `set_requires_grad()` utility method enables/disables gradient computation for specific networks:

```python
def set_requires_grad(self, nets, requires_grad=False):
    """Set requies_grad=False for all the networks to avoid unnecessary computations
    
    Parameters:
        nets (network list)   -- a list of networks
        requires_grad (bool)  -- whether the networks require gradients or not
    """
    if not isinstance(nets, list):
        nets = [nets]
    for net in nets:
        if net is not None:
            for param in net.parameters():
                param.requires_grad = requires_grad
```

This is commonly used to freeze discriminators during generator updates and vice versa.

### Network Information

The `print_networks()` method displays network architecture and parameter counts:

```python
def print_networks(self, verbose):
    """Print the total number of parameters in the network and 
    (if verbose) network architecture
    
    Parameters:
        verbose (bool) -- if verbose: print the network architecture
    """
    print("---------- Networks initialized -------------")
    for name in self.model_names:
        if isinstance(name, str):
            net = getattr(self, "net" + name)
            num_params = 0
            for param in net.parameters():
                num_params += param.numel()
            if verbose:
                print(net)
            print(f"[Network {name}] Total number of parameters : {num_params / 1e6:.3f} M")
    print("-----------------------------------------------")
```

**Sources:** [models/base_model.py:132-151](), [models/base_model.py:139-147](), [models/base_model.py:266-277](), [models/base_model.py:248-264]()

---

## Complete Model Lifecycle

The following diagram shows the complete lifecycle of a model from instantiation to training and testing:

```mermaid
stateDiagram-v2
    [*] --> Instantiation: Model factory creates instance
    Instantiation --> Initialization: __init__(opt) called
    
    state Initialization {
        [*] --> BaseInit: BaseModel.__init__(opt)
        BaseInit --> SubclassInit: Subclass defines networks
        SubclassInit --> PopulateLists: Set loss_names, model_names, visual_names, optimizers
    }
    
    Initialization --> Setup: setup(opt) called
    
    state Setup {
        [*] --> InitWeights: Initialize network weights
        InitWeights --> LoadCheckpoint: Load checkpoint (if needed)
        LoadCheckpoint --> DevicePlacement: Move to GPU/CPU
        DevicePlacement --> DDPWrap: Wrap with DDP (if distributed)
        DDPWrap --> PrintInfo: Print network info
        PrintInfo --> CreateSchedulers: Create LR schedulers (if training)
    }
    
    Setup --> Training: if isTrain
    Setup --> Testing: if not isTrain
    
    state Training {
        [*] --> SetInput: set_input(data)
        SetInput --> Forward: forward()
        Forward --> OptimizeParams: optimize_parameters()
        OptimizeParams --> GetLosses: get_current_losses()
        GetLosses --> GetVisuals: get_current_visuals()
        GetVisuals --> SaveCheckpoint: save_networks(epoch)
        SaveCheckpoint --> UpdateLR: update_learning_rate()
        UpdateLR --> SetInput: Next iteration
    }
    
    state Testing {
        [*] --> EvalMode: eval()
        EvalMode --> SetInputTest: set_input(data)
        SetInputTest --> TestForward: test() - no_grad forward
        TestForward --> ComputeVisuals: compute_visuals()
        ComputeVisuals --> GetVisualsTest: get_current_visuals()
        GetVisualsTest --> SetInputTest: Next image
    }
    
    Training --> SaveFinal: End of training
    Testing --> [*]: End of testing
    SaveFinal --> [*]
```

**Diagram: Complete model lifecycle state machine**

**Sources:** [models/base_model.py:1-307]()

---

## Summary

The `BaseModel` class provides a comprehensive foundation for all models in the repository:

| Responsibility | Key Methods | Purpose |
|----------------|-------------|---------|
| **Interface Definition** | `set_input`, `forward`, `optimize_parameters` | Define contract for subclasses |
| **Network Management** | `setup`, `save_networks`, `load_networks` | Initialize, persist, restore networks |
| **Distributed Training** | DDP wrapping, rank-based saving | Multi-GPU support |
| **Training Infrastructure** | Optimizer/scheduler management, `update_learning_rate` | Support training loop |
| **Visualization** | `get_current_losses`, `get_current_visuals` | Enable monitoring |
| **Testing** | `eval`, `test` | No-gradient inference |

For implementation examples, see the concrete model classes:
- [CycleGAN Model](#3.2) - Implements unpaired translation with 4 networks
- [Pix2Pix Model](#3.3) - Implements paired translation with 2 networks
- [Test Model](#3.4) - Minimal inference-only implementation

**Sources:** [models/base_model.py:1-307]()

---

# Page: CycleGAN Model

# CycleGAN Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/cycle_gan_model.py](models/cycle_gan_model.py)

</details>



This document provides a detailed explanation of the CycleGAN model implementation in the pytorch-CycleGAN-and-pix2pix repository. CycleGAN is an image-to-image translation model designed to learn mappings between two domains without paired training data. For information about the Pix2Pix model, which requires paired data, see [Pix2Pix Model](#2.2).

## 1. Overview

CycleGAN addresses the challenging problem of translating images between two domains without paired examples. Unlike supervised image translation methods that require paired training data (such as Pix2Pix), CycleGAN leverages cycle-consistency to learn from unpaired datasets.

The model is implemented in the `CycleGANModel` class, which inherits from the `BaseModel` class and provides functionality for training and testing CycleGAN models.

```mermaid
flowchart TD
    subgraph "CycleGAN Core Architecture"
        A["Real A"] --> GA["Generator G_A"]
        GA --> FB["Fake B"]
        FB --> DA["Discriminator D_A"]
        DA --> RB_or_FB["Real B or Fake B?"]
        
        B["Real B"] --> GB["Generator G_B"]
        GB --> FA["Fake A"]
        FA --> DB["Discriminator D_B"]
        DB --> RA_or_FA["Real A or Fake A?"]
        
        FB --> GB
        GB --> RA["Reconstructed A"]
        FA --> GA
        GA --> RB["Reconstructed B"]
        
        A --> "Identity A" -.-> GA -.-> "Identity B"
        B --> "Identity B" -.-> GB -.-> "Identity A"
    end
```

Sources: [models/cycle_gan_model.py:8-18]()

## 2. Model Architecture

The CycleGAN model consists of two mapping functions (generators) and two discriminators:

1. **Generators**:
   - **G_A**: Maps images from domain A to domain B
   - **G_B**: Maps images from domain B to domain A

2. **Discriminators**:
   - **D_A**: Discriminates between real B images and fake B images (G_A(A))
   - **D_B**: Discriminates between real A images and fake A images (G_B(B))

By default, the model uses ResNet-based generators with 9 blocks and PatchGAN discriminators.

```mermaid
classDiagram
    class CycleGANModel {
        +netG_A: Generator A→B
        +netG_B: Generator B→A
        +netD_A: Discriminator for B
        +netD_B: Discriminator for A
        +fake_A_pool: ImagePool
        +fake_B_pool: ImagePool
        +forward()
        +backward_D_A()
        +backward_D_B()
        +backward_G()
        +optimize_parameters()
    }
    
    class BaseModel {
        <<abstract>>
        +setup(opt)
        +set_input(input)
        +optimize_parameters()
        +test()
    }
    
    BaseModel <|-- CycleGANModel
```

Sources: [models/cycle_gan_model.py:47-68](), [models/cycle_gan_model.py:70-82]()

## 3. Network Definitions

The generators and discriminators are configured with several parameters that control their architecture and behavior:

| Network | Configuration Parameters | Default Values |
|---------|--------------------------|----------------|
| G_A     | input_nc, output_nc, ngf, netG, norm, dropout | input_nc, output_nc, 64, resnet_9blocks, instance, False |
| G_B     | output_nc, input_nc, ngf, netG, norm, dropout | output_nc, input_nc, 64, resnet_9blocks, instance, False |
| D_A     | output_nc, ndf, netD, n_layers_D, norm | output_nc, 64, basic, 3, instance |
| D_B     | input_nc, ndf, netD, n_layers_D, norm | input_nc, 64, basic, 3, instance |

The networks are initialized using the `networks.define_G` and `networks.define_D` functions, which create the appropriate network architectures based on the specified parameters.

Sources: [models/cycle_gan_model.py:73-82]()

## 4. Loss Functions

CycleGAN employs several loss functions to achieve unpaired image translation:

```mermaid
flowchart LR
    subgraph "CycleGAN Loss Functions"
        GA_loss["GAN Loss G_A"]
        GB_loss["GAN Loss G_B"]
        cycA_loss["Cycle Loss A→B→A"]
        cycB_loss["Cycle Loss B→A→B"]
        idtA_loss["Identity Loss A"]
        idtB_loss["Identity Loss B"]
        
        GA_loss --> G_total["Total Generator Loss"]
        GB_loss --> G_total
        cycA_loss --> G_total
        cycB_loss --> G_total
        idtA_loss -.-> G_total
        idtB_loss -.-> G_total
        
        DA_loss["Discriminator Loss D_A"]
        DB_loss["Discriminator Loss D_B"]
    end
```

1. **GAN Loss**: Adversarial loss for both generators, encouraging them to generate realistic images that can fool the discriminators.
   - Uses `GANLoss` with default `lsgan` mode (MSE-based)

2. **Cycle Consistency Loss**: Enforces that translating an image to the other domain and back should yield the original image.
   - Forward cycle: ||G_B(G_A(A)) - A|| (A → B → A)
   - Backward cycle: ||G_A(G_B(B)) - B|| (B → A → B)
   - Uses L1 loss

3. **Identity Loss** (optional): Encourages the generator to be an identity mapping when fed with images from the target domain.
   - G_A(B) ≈ B
   - G_B(A) ≈ A
   - Uses L1 loss

The total generator loss is a weighted combination of these losses:
```
Loss_G = Loss_G_A + Loss_G_B + λ_A*Loss_cycle_A + λ_B*Loss_cycle_B + λ_identity*(Loss_idt_A + Loss_idt_B)
```

Sources: [models/cycle_gan_model.py:89-92](), [models/cycle_gan_model.py:151-178]()

## 5. Training Process

The training process alternates between updating the generators and discriminators:

```mermaid
flowchart TD
    Start["Start Iteration"] --> Forward["Forward Pass:
    - compute fake_A, fake_B
    - compute rec_A, rec_B"]
    
    Forward --> G_update["Update Generators:
    1. Freeze discriminators
    2. Calculate generator losses
    3. Backward pass
    4. Update G_A, G_B weights"]
    
    G_update --> D_update["Update Discriminators:
    1. Unfreeze discriminators
    2. Calculate D_A loss
    3. Calculate D_B loss
    4. Update D_A, D_B weights"]
    
    D_update --> End["End Iteration"]
```

### 5.1 Generator Update

1. Freeze discriminator parameters: `set_requires_grad([self.netD_A, self.netD_B], False)`
2. Zero the gradients: `self.optimizer_G.zero_grad()`
3. Calculate generator losses: `self.backward_G()`
   - Identity loss (if enabled)
   - GAN loss for both generators
   - Cycle consistency loss (forward and backward)
4. Update generator weights: `self.optimizer_G.step()`

### 5.2 Discriminator Update

1. Unfreeze discriminator parameters: `set_requires_grad([self.netD_A, self.netD_B], True)`
2. Zero the gradients: `self.optimizer_D.zero_grad()`
3. Update D_A: `self.backward_D_A()`
   - Query fake B images from a pool to reduce oscillations
   - Calculate real and fake losses
4. Update D_B: `self.backward_D_B()`
   - Query fake A images from a pool to reduce oscillations
   - Calculate real and fake losses
5. Update discriminator weights: `self.optimizer_D.step()`

Sources: [models/cycle_gan_model.py:180-194]()

## 6. Image Pools

CycleGAN uses image pools to store previously generated fake images, which helps stabilize discriminator training by preventing oscillations:

```mermaid
flowchart TD
    subgraph "Image Pool Mechanism"
        fake["New Fake Image"] --> pool["Image Pool (size=50)"]
        pool --> query["Query for Training"]
        query --> return["Return Image
        (50% chance: random old image
        50% chance: new image)"]
    end
```

- `fake_A_pool`: Stores fake A images (output of G_B)
- `fake_B_pool`: Stores fake B images (output of G_A)
- Default pool size: 50 images

When querying an image from the pool:
- 50% chance: Return the new generated image
- 50% chance: Return a randomly selected old image from the pool and store the new image

This mechanism helps reduce model oscillation during training by providing the discriminator with a history of generated samples.

Sources: [models/cycle_gan_model.py:87-88](), [models/cycle_gan_model.py:143-144](), [models/cycle_gan_model.py:148-149]()

## 7. Implementation Details

### 7.1 Command Line Options

The CycleGAN model provides several command-line options to control its behavior:

| Option | Default | Description |
|--------|---------|-------------|
| `--lambda_A` | 10.0 | Weight for cycle loss (A → B → A) |
| `--lambda_B` | 10.0 | Weight for cycle loss (B → A → B) |
| `--lambda_identity` | 0.5 | Weight for identity loss |
| `--no_dropout` | True | Disables dropout in the generator |
| `--pool_size` | 50 | Size of image buffer for fake images |
| `--gan_mode` | lsgan | GAN loss type (lsgan, vanilla, wgangp) |

Sources: [models/cycle_gan_model.py:19-45]()

### 7.2 Model Initialization

The model initialization process:

1. Define loss names for logging: 'D_A', 'G_A', 'cycle_A', 'idt_A', 'D_B', 'G_B', 'cycle_B', 'idt_B'
2. Define visual elements to display during training: real images, fake images, reconstructed images
3. Define which models to save during training or testing
4. Initialize networks (generators and discriminators)
5. Set up image pools for discriminator training
6. Define loss functions (GANLoss, L1Loss)
7. Setup optimizers for generators and discriminators

Sources: [models/cycle_gan_model.py:47-97]()

### 7.3 Data Input Processing

The `set_input` method prepares the data for training:

```python
def set_input(self, input):
    AtoB = self.opt.direction == 'AtoB'
    self.real_A = input['A' if AtoB else 'B'].to(self.device)
    self.real_B = input['B' if AtoB else 'A'].to(self.device)
    self.image_paths = input['A_paths' if AtoB else 'B_paths']
```

This method:
1. Determines the translation direction (A→B or B→A)
2. Extracts input images and moves them to the appropriate device (CPU or GPU)
3. Stores image paths for logging

Sources: [models/cycle_gan_model.py:99-110]()

## 8. Forward Process and Cycle Consistency

The forward process creates the translation chain:

```mermaid
flowchart LR
    realA["Real A"] --> GA["G_A"] --> fakeB["Fake B"] --> GB["G_B"] --> recA["Reconstructed A"]
    realB["Real B"] --> GB2["G_B"] --> fakeA["Fake A"] --> GA2["G_A"] --> recB["Reconstructed B"]
```

The model enforces cycle consistency through:
1. **Forward Cycle**: A → G_A(A) → G_B(G_A(A)) ≈ A
2. **Backward Cycle**: B → G_B(B) → G_A(G_B(B)) ≈ B

The identity mapping is an additional regularization:
1. **Identity A**: G_B(A) ≈ A
2. **Identity B**: G_A(B) ≈ B

Sources: [models/cycle_gan_model.py:112-117](), [models/cycle_gan_model.py:157-166]()

## 9. Tips and Best Practices

For successful training of CycleGAN models:

1. **Identity Loss**: Setting `--lambda_identity > 0` helps preserve color and content when appropriate (e.g., for photo painting)
2. **Dataset Mode**: Always use `--dataset_mode unaligned` for CycleGAN training
3. **Memory Management**: CycleGAN requires significant GPU memory due to having four networks
   - Use `--crop_size` to crop input images during training
   - At test time, you can use `--preprocess scale_width` to process larger images
4. **Loss Monitoring**: GAN losses typically oscillate during training, while cycle loss should decrease over time
5. **Batch Size**: The default batch size is 1, which works well with instance normalization
6. **Learning Rate**: The learning rate affects how fast the model converges and the quality of the results
   - Reduce the learning rate over time to stabilize training

Sources: [docs/tips.md:39-42](), [docs/qa.md:80-89](), [docs/qa.md:105-106]()

## 10. Common Issues and Solutions

### 10.1 Color Inversion

Sometimes the generator may unnecessarily invert the colors early in training and never learn to undo this inversion. Solutions include:

1. Use identity loss (`--lambda_identity 0.1` or higher)
2. Use smaller weight initialization variance by adjusting `--init_gain`

### 10.2 Memory Issues

CycleGAN is memory-intensive due to having four networks. To manage memory:

1. Train on cropped images (`--preprocess crop`)
2. Ensure aspect ratio and scale are preserved to avoid training/test gaps
3. During testing, load only necessary generators

### 10.3 Checkerboard Artifacts

If results show checkerboard patterns:

1. Try training longer
2. Consider switching from transposed convolutions to upsample + convolution

Sources: [docs/qa.md:84-89](), [docs/qa.md:65-70](), [docs/qa.md:109-116]()

---

# Page: Pix2Pix Model

# Pix2Pix Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/pix2pix_model.py](models/pix2pix_model.py)

</details>



## Purpose and Scope

This page documents the `Pix2PixModel` class implementation for paired image-to-image translation. The model requires aligned image pairs for supervised training, using a conditional GAN architecture to learn the mapping from input domain A to output domain B. For unpaired translation without aligned data, refer to section 3.2 (CycleGAN Model).

The `Pix2PixModel` class inherits from `BaseModel` (documented in section 3.1) and is selected by specifying `--model pix2pix` in the command-line options.

Sources: [models/pix2pix_model.py:6-15]()
</thinking>

## Model Architecture

The Pix2Pix architecture consists of a single generator-discriminator pair operating on aligned image pairs. Unlike CycleGAN which uses two generators and two discriminators for unpaired data, Pix2Pix's conditional GAN takes advantage of paired supervision.

```mermaid
flowchart TD
    subgraph Input["Data Input (AlignedDataset)"]
        real_A["real_A<br/>(Input Image)"]
        real_B["real_B<br/>(Target Image)"]
    end
    
    subgraph Generator["Generator Network"]
        netG["netG<br/>(default: UNetGenerator)"]
    end
    
    subgraph Discriminator["Discriminator Network"]
        netD["netD<br/>(default: NLayerDiscriminator)"]
    end
    
    subgraph Losses["Loss Computation"]
        criterionGAN["criterionGAN<br/>(GANLoss)"]
        criterionL1["criterionL1<br/>(torch.nn.L1Loss)"]
    end
    
    real_A --> netG
    netG --> fake_B["fake_B<br/>(Generated Image)"]
    
    real_A --> concat1["torch.cat"]
    fake_B --> concat1
    concat1 --> netD
    netD --> pred_fake["pred_fake"]
    
    real_A --> concat2["torch.cat"]
    real_B --> concat2
    concat2 --> netD
    netD --> pred_real["pred_real"]
    
    pred_fake --> criterionGAN
    pred_real --> criterionGAN
    criterionGAN --> loss_G_GAN["loss_G_GAN"]
    criterionGAN --> loss_D_fake["loss_D_fake"]
    criterionGAN --> loss_D_real["loss_D_real"]
    
    fake_B --> criterionL1
    real_B --> criterionL1
    criterionL1 --> loss_G_L1["loss_G_L1"]
```

Sources: [models/pix2pix_model.py:40-72](), [models/pix2pix_model.py:86-114]()

## Model Overview

Pix2Pix is a conditional GAN (Generative Adversarial Network) architecture designed for paired image-to-image translation tasks. Unlike CycleGAN, it requires aligned image pairs for training, where images in domain A directly correspond to images in domain B.

```mermaid
flowchart LR
    subgraph "Pix2Pix Architecture"
        A["Input Image (Domain A)"] --> G["Generator (G)"]
        G --> B'["Generated Image (Domain B')"]
        
        A --> D["Discriminator (D)"]
        B' --> D
        
        B["Target Image (Domain B)"] --> D
        B' --> L1["L1 Loss"]
        B --> L1
        
        D --> LGAN["GAN Loss"]
        
        LGAN --> "Total Loss"
        L1 --> "Total Loss"
    end
```

Sources: [models/pix2pix_model.py:6-15]()

## Default Configuration

The `Pix2PixModel` modifies default options in the `modify_commandline_options` static method to match the original pix2pix paper configuration:

| Configuration | Default Value | Set via |
|---------------|---------------|---------|
| Generator architecture | `'unet_256'` | `--netG unet_256` |
| Discriminator architecture | `'basic'` (PatchGAN) | `--netD basic` |
| Normalization | `'batch'` | `--norm batch` |
| Dataset mode | `'aligned'` | `--dataset_mode aligned` |
| GAN loss mode | `'vanilla'` | `--gan_mode vanilla` |
| Image buffer size | `0` (disabled) | `--pool_size 0` |
| L1 loss weight | `100.0` | `--lambda_L1 100.0` |

The training objective combines adversarial and reconstruction losses:

```
Loss_G = Loss_GAN + λ_L1 × ||G(A) - B||₁
Loss_D = 0.5 × (Loss_D_real + Loss_D_fake)
```

The L1 loss provides strong pixel-level supervision, weighted 100:1 relative to the GAN loss by default. The image buffer (`ImagePool`) is disabled (`pool_size=0`) because it is not used in the original pix2pix implementation.

Sources: [models/pix2pix_model.py:17-38]()

## Class Structure and Attributes

```mermaid
classDiagram
    BaseModel <|-- Pix2PixModel
    
    class BaseModel {
        <<abstract>>
        #opt: Options
        #isTrain: bool
        #device: torch.device
        #model_names: List[str]
        #loss_names: List[str]
        #visual_names: List[str]
        #optimizers: List
        +setup(opt)
        +set_input(input)*
        +forward()*
        +optimize_parameters()*
        +set_requires_grad(nets, requires_grad)
        +save_networks(epoch)
        +load_networks(epoch)
    }
    
    class Pix2PixModel {
        +netG: nn.Module
        +netD: nn.Module
        +criterionGAN: GANLoss
        +criterionL1: nn.L1Loss
        +optimizer_G: torch.optim.Adam
        +optimizer_D: torch.optim.Adam
        +real_A: Tensor
        +real_B: Tensor
        +fake_B: Tensor
        +loss_G_GAN: float
        +loss_G_L1: float
        +loss_D_real: float
        +loss_D_fake: float
        +__init__(opt)
        +modify_commandline_options(parser, is_train)
        +set_input(input)
        +forward()
        +backward_D()
        +backward_G()
        +optimize_parameters()
    }
    
    Pix2PixModel --> networks : "define_G()"
    Pix2PixModel --> networks : "define_D()"
    Pix2PixModel --> networks : "GANLoss()"
```

### Instance Attributes

The `__init__` method initializes the following key attributes:

**Networks** (defined in [models/pix2pix_model.py:58-61]()):
- `self.netG`: Generator network created by `networks.define_G()`
- `self.netD`: Discriminator network created by `networks.define_D()` (training only)

**Loss Criteria** (defined in [models/pix2pix_model.py:65-66]()):
- `self.criterionGAN`: GAN loss function (`networks.GANLoss`)
- `self.criterionL1`: L1 reconstruction loss (`torch.nn.L1Loss`)

**Optimizers** (defined in [models/pix2pix_model.py:68-71]()):
- `self.optimizer_G`: Adam optimizer for generator parameters
- `self.optimizer_D`: Adam optimizer for discriminator parameters

**Data Tensors** (set in `set_input` method):
- `self.real_A`: Input images from domain A
- `self.real_B`: Target images from domain B
- `self.fake_B`: Generated images from `netG(real_A)`
- `self.image_paths`: Paths to input images

**Loss Values** (computed during training):
- `self.loss_G_GAN`: Adversarial loss for generator
- `self.loss_G_L1`: L1 reconstruction loss
- `self.loss_D_real`: Discriminator loss on real pairs
- `self.loss_D_fake`: Discriminator loss on fake pairs

**Metadata Lists** (defined in [models/pix2pix_model.py:48-55]()):
- `self.loss_names = ['G_GAN', 'G_L1', 'D_real', 'D_fake']`
- `self.visual_names = ['real_A', 'fake_B', 'real_B']`
- `self.model_names = ['G', 'D']` (training) or `['G']` (testing)

Sources: [models/pix2pix_model.py:40-72]()

## Training Procedure

The `optimize_parameters` method implements the standard GAN alternating optimization procedure:

```mermaid
flowchart TD
    Start["optimize_parameters()"] --> Forward["forward()<br/>self.fake_B = self.netG(self.real_A)"]
    
    Forward --> EnableD["set_requires_grad(netD, True)"]
    EnableD --> ZeroD["optimizer_D.zero_grad()"]
    ZeroD --> BackD["backward_D()"]
    BackD --> StepD["optimizer_D.step()"]
    
    StepD --> DisableD["set_requires_grad(netD, False)"]
    DisableD --> ZeroG["optimizer_G.zero_grad()"]
    ZeroG --> BackG["backward_G()"]
    BackG --> StepG["optimizer_G.step()"]
    
    StepG --> End["Return"]
    
    subgraph backward_D["backward_D() Details"]
        BD1["fake_AB = cat(real_A, fake_B)"]
        BD2["pred_fake = netD(fake_AB.detach())"]
        BD3["loss_D_fake = criterionGAN(pred_fake, False)"]
        BD4["real_AB = cat(real_A, real_B)"]
        BD5["pred_real = netD(real_AB)"]
        BD6["loss_D_real = criterionGAN(pred_real, True)"]
        BD7["loss_D = 0.5 × (loss_D_fake + loss_D_real)"]
        BD8["loss_D.backward()"]
    end
    
    subgraph backward_G["backward_G() Details"]
        BG1["fake_AB = cat(real_A, fake_B)"]
        BG2["pred_fake = netD(fake_AB)"]
        BG3["loss_G_GAN = criterionGAN(pred_fake, True)"]
        BG4["loss_G_L1 = criterionL1(fake_B, real_B) × lambda_L1"]
        BG5["loss_G = loss_G_GAN + loss_G_L1"]
        BG6["loss_G.backward()"]
    end
```

### Execution Sequence

1. **Forward Pass** ([models/pix2pix_model.py:86-88]()):
   - Generates `fake_B` from `real_A` using `netG`

2. **Discriminator Update** ([models/pix2pix_model.py:119-122]()):
   - Enables gradients for `netD` with `set_requires_grad(self.netD, True)`
   - Calls `backward_D()` which:
     - Evaluates discriminator on fake pair `(real_A, fake_B.detach())` 
     - Evaluates discriminator on real pair `(real_A, real_B)`
     - Computes combined loss: `0.5 × (loss_D_fake + loss_D_real)`
     - Backpropagates gradients
   - Updates weights with `optimizer_D.step()`

3. **Generator Update** ([models/pix2pix_model.py:124-127]()):
   - Disables gradients for `netD` with `set_requires_grad(self.netD, False)`
   - Calls `backward_G()` which:
     - Evaluates discriminator on fake pair `(real_A, fake_B)` (no detach)
     - Computes adversarial loss `loss_G_GAN`
     - Computes L1 reconstruction loss `loss_G_L1 = criterionL1(fake_B, real_B) × lambda_L1`
     - Combines losses and backpropagates
   - Updates weights with `optimizer_G.step()`

The `detach()` in discriminator update prevents gradients from flowing back to the generator during discriminator training.

Sources: [models/pix2pix_model.py:116-127](), [models/pix2pix_model.py:90-114]()

## Input Processing

The `set_input` method unpacks data from the dataloader and handles bidirectional translation:

```mermaid
flowchart LR
    Input["input dict from DataLoader"] --> Check{opt.direction?}
    
    Check -->|"'AtoB'"| A2B["self.real_A = input['A']<br/>self.real_B = input['B']"]
    Check -->|"'BtoA'"| B2A["self.real_A = input['B']<br/>self.real_B = input['A']"]
    
    A2B --> Device["Move to self.device"]
    B2A --> Device
    
    Device --> Paths["self.image_paths = input paths"]
```

The `--direction` option allows swapping domains without reorganizing data. This is implemented in [models/pix2pix_model.py:73-84]():

- `direction='AtoB'`: Train A→B mapping (default)
- `direction='BtoA'`: Train B→A mapping

Sources: [models/pix2pix_model.py:73-84]()

## Loss Computation Details

### Discriminator Loss (`backward_D`)

The discriminator is trained to distinguish real pairs from fake pairs:

```mermaid
flowchart TD
    subgraph FakePath["Fake Pair Evaluation"]
        FA["real_A"] --> CatF["torch.cat(real_A, fake_B, dim=1)"]
        FB["fake_B.detach()"] --> CatF
        CatF --> PredF["pred_fake = netD(fake_AB)"]
        PredF --> LossF["loss_D_fake = criterionGAN(pred_fake, False)"]
    end
    
    subgraph RealPath["Real Pair Evaluation"]
        RA["real_A"] --> CatR["torch.cat(real_A, real_B, dim=1)"]
        RB["real_B"] --> CatR
        CatR --> PredR["pred_real = netD(real_AB)"]
        PredR --> LossR["loss_D_real = criterionGAN(pred_real, True)"]
    end
    
    LossF --> Combine["loss_D = 0.5 × (loss_D_fake + loss_D_real)"]
    LossR --> Combine
    Combine --> Back["loss_D.backward()"]
```

The discriminator receives concatenated image pairs because it is a conditional discriminator. The fake image is detached (`fake_B.detach()`) to prevent gradients from flowing to the generator.

Sources: [models/pix2pix_model.py:90-102]()

### Generator Loss (`backward_G`)

The generator is trained with both adversarial and reconstruction objectives:

```mermaid
flowchart TD
    subgraph AdversarialLoss["Adversarial Loss"]
        GA["real_A"] --> CatG["torch.cat(real_A, fake_B, dim=1)"]
        GB["fake_B"] --> CatG
        CatG --> PredG["pred_fake = netD(fake_AB)"]
        PredG --> LossGAN["loss_G_GAN = criterionGAN(pred_fake, True)"]
    end
    
    subgraph ReconstructionLoss["L1 Reconstruction Loss"]
        GFB["fake_B"] --> L1["criterionL1(fake_B, real_B)"]
        GRB["real_B"] --> L1
        L1 --> Mult["× opt.lambda_L1"]
        Mult --> LossL1["loss_G_L1"]
    end
    
    LossGAN --> Total["loss_G = loss_G_GAN + loss_G_L1"]
    LossL1 --> Total
    Total --> BackG["loss_G.backward()"]
```

The generator loss combines:
1. **Adversarial loss**: Encourages generator to fool the discriminator
2. **L1 loss**: Enforces pixel-wise similarity to target, weighted by `lambda_L1` (default 100.0)

The L1 loss provides strong supervision for paired data, ensuring the generated image matches the target at the pixel level.

Sources: [models/pix2pix_model.py:104-114]()

## Dataset Requirements

Pix2Pix requires `--dataset_mode aligned` which loads the `AlignedDataset` class (documented in section 5.3). This dataset expects paired images where domain A and domain B images are concatenated side-by-side in single files.

### Data Organization

The `AlignedDataset` expects images organized as:
```
dataroot/
├── train/
│   ├── 1.jpg  (A and B concatenated horizontally)
│   ├── 2.jpg
│   └── ...
├── val/
│   └── ...
└── test/
    └── ...
```

Each image file contains both the input and target images concatenated horizontally. The dataset splits them automatically based on width.

### Preparing Paired Data

The repository provides `datasets/combine_A_and_B.py` to create aligned datasets from separate A and B directories:

```bash
python datasets/combine_A_and_B.py \
  --fold_A /path/to/A \
  --fold_B /path/to/B \
  --fold_AB /path/to/output
```

This script concatenates corresponding images horizontally, matching files by name. Images must have identical filenames in both directories.

### Direction Control

The `--direction` option controls which half is treated as input:
- `--direction AtoB`: Left half is input, right half is target (default)
- `--direction BtoA`: Right half is input, left half is target

This is handled in the `set_input` method [models/pix2pix_model.py:81-83]().

Sources: [models/pix2pix_model.py:33](), [models/pix2pix_model.py:73-84]()

## Command-Line Options

The `modify_commandline_options` static method configures pix2pix-specific defaults and adds custom options:

### Modified Defaults

```python
parser.set_defaults(norm='batch', netG='unet_256', dataset_mode='aligned')
if is_train:
    parser.set_defaults(pool_size=0, gan_mode='vanilla')
```

These defaults match the original pix2pix paper configuration ([models/pix2pix_model.py:33-35]()).

### Custom Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--lambda_L1` | float | `100.0` | Weight for L1 reconstruction loss in generator objective |

This option is only added during training ([models/pix2pix_model.py:36]()).

### Common Options Used by Pix2Pix

From `BaseOptions` (section 2.1):

| Option | Purpose |
|--------|---------|
| `--input_nc` | Number of input image channels (3 for RGB) |
| `--output_nc` | Number of output image channels |
| `--ngf` | Number of generator filters in first conv layer |
| `--ndf` | Number of discriminator filters in first conv layer |
| `--netG` | Generator architecture: `unet_256`, `unet_128`, `resnet_9blocks`, `resnet_6blocks` |
| `--netD` | Discriminator architecture: `basic` (PatchGAN), `n_layers`, `pixel` |
| `--n_layers_D` | Number of layers in discriminator (only if `netD='n_layers'`) |
| `--norm` | Normalization type: `batch`, `instance`, `none` |
| `--init_type` | Weight initialization: `normal`, `xavier`, `kaiming`, `orthogonal` |
| `--init_gain` | Scaling factor for weight initialization |
| `--no_dropout` | Flag to disable dropout in generator |
| `--direction` | Direction of translation: `AtoB` or `BtoA` |

Sources: [models/pix2pix_model.py:17-38]()

## Testing and Inference

During testing, the `Pix2PixModel` operates in inference-only mode:

```mermaid
flowchart LR
    Init["Pix2PixModel.__init__(opt)"] --> CheckTrain{self.isTrain?}
    CheckTrain -->|False| LoadG["self.model_names = ['G']"]
    CheckTrain -->|True| LoadGD["self.model_names = ['G', 'D']"]
    
    LoadG --> CreateG["netG = networks.define_G(...)"]
    CreateG --> SkipD["Skip netD creation"]
    SkipD --> SkipLoss["Skip loss and optimizer creation"]
    
    LoadGD --> CreateGD["Create netG and netD"]
    CreateGD --> CreateLoss["Create criterionGAN and criterionL1"]
    CreateLoss --> CreateOpt["Create optimizer_G and optimizer_D"]
```

### Testing Mode Behavior

When `isTrain=False` ([models/pix2pix_model.py:52-55]()):

1. **Model loading**: Only `netG` is created and loaded (no discriminator)
2. **No training components**: Loss functions and optimizers are not initialized
3. **Forward-only**: The `forward()` method generates outputs without computing losses

### Running Inference

Use `test.py` with matching configuration:

```bash
python test.py \
  --model pix2pix \
  --netG unet_256 \
  --norm batch \
  --direction AtoB \
  --dataset_mode aligned \
  --dataroot ./datasets/facades/test \
  --results_dir ./results/facades \
  --name facades_pix2pix
```

The generator architecture (`--netG`), normalization (`--norm`), and direction (`--direction`) must match training configuration to load the checkpoint correctly.

Sources: [models/pix2pix_model.py:52-55]()

## Troubleshooting and Tips

### Memory Issues
- Pix2Pix is generally less memory-intensive than CycleGAN since it only requires one generator and one discriminator.

### Network Compatibility
- When loading models for testing, ensure you use the same network architecture (`--netG`) and normalization (`--norm`) as during training.
- For rectangular images, use `--preprocess crop` and appropriate `--crop_size` during training, and `--preprocess none` during testing.

### Image Size Constraints
- For `unet_256`, input image dimensions must be divisible by 256
- For `unet_128`, dimensions must be divisible by 128
- For `resnet_6blocks` and `resnet_9blocks`, dimensions must be divisible by 4

Sources: [docs/tips.md:35-45]()

## Summary

The Pix2Pix model in this repository provides a complete implementation of the image-to-image translation framework described in the paper "Image-to-Image Translation with Conditional Adversarial Networks" (https://arxiv.org/pdf/1611.07004.pdf). It uses a conditional GAN with a generator and discriminator network, combining adversarial and L1 losses to produce high-quality image mappings for paired data.

Sources: [models/pix2pix_model.py:6-15]()

---

# Page: Test Model

# Test Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/test_model.py](models/test_model.py)

</details>



## Purpose and Scope

This document describes the `TestModel` class, a specialized model implementation designed exclusively for inference operations. `TestModel` enables efficient single-direction image-to-image translation using a pre-trained generator network without the overhead of discriminator networks or training infrastructure.

For information about training CycleGAN models that TestModel typically loads, see [CycleGAN Model](#3.2). For details on the testing script that orchestrates TestModel execution, see [Testing Script](#7.1). For general model infrastructure, see [Base Model](#3.1).

**Sources:** [models/test_model.py:1-70]()

---

## Overview

`TestModel` is an inference-only model class that loads a single pre-trained generator network and performs forward passes to generate output images. Unlike training models (`CycleGANModel`, `Pix2PixModel`), it contains no discriminator networks, loss functions, or optimization logic, making it lightweight and efficient for deployment scenarios.

The model is typically used to apply pre-trained CycleGAN generators for one-directional translation (e.g., horse→zebra but not zebra→horse) or to perform inference with any standalone generator network.

**Sources:** [models/test_model.py:5-10]()

---

## Class Architecture

### Inheritance Hierarchy

```mermaid
graph TD
    BaseModel["BaseModel<br/>(base_model.py)"]
    TestModel["TestModel<br/>(test_model.py)"]
    
    BaseModel --> TestModel
    
    BaseModel -.provides.-> setup["setup()"]
    BaseModel -.provides.-> save["save_networks()"]
    BaseModel -.provides.-> load["load_networks()"]
    BaseModel -.provides.-> eval["eval()"]
    
    TestModel -.implements.-> modify["modify_commandline_options()"]
    TestModel -.implements.-> init["__init__()"]
    TestModel -.implements.-> set_input["set_input()"]
    TestModel -.implements.-> forward["forward()"]
    TestModel -.implements.-> optimize["optimize_parameters()"]
```

**Diagram: TestModel Class Structure and Method Implementation**

`TestModel` inherits infrastructure methods from `BaseModel` (checkpoint loading, network setup, device management) while implementing minimal model-specific logic. The `optimize_parameters()` method is overridden as a no-op since no training occurs.

**Sources:** [models/test_model.py:1-2, 5, 32-70]()

### Network Components

```mermaid
graph LR
    subgraph "TestModel Components"
        G["netG<br/>(Generator Only)"]
    end
    
    subgraph "Absent Components"
        D["❌ netD<br/>(No Discriminator)"]
        Losses["❌ Loss Functions<br/>(loss_names = [])"]
        Opt["❌ Optimizers<br/>(No optimization)"]
    end
    
    Input["Input Image<br/>(self.real)"] --> G
    G --> Output["Output Image<br/>(self.fake)"]
    
    style D fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
    style Losses fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
    style Opt fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

**Diagram: TestModel Network Architecture**

The model contains only a single generator network (`netG`) and explicitly excludes discriminators, loss functions, and optimizers. The `loss_names` list is empty, and `visual_names` contains only `["real", "fake"]` for input/output visualization.

**Sources:** [models/test_model.py:41-46]()

---

## Configuration Requirements

### Command-Line Options

`TestModel` enforces specific configuration constraints through the `modify_commandline_options()` static method:

| Option | Value | Purpose |
|--------|-------|---------|
| `--dataset_mode` | `"single"` | Automatically set; loads images from one directory only |
| `--model_suffix` | User-specified | Identifies which generator to load (e.g., `"_A"` or `"_B"`) |
| `--isTrain` | `False` | Must be False; enforced by assertions |

**Sources:** [models/test_model.py:12-30, 38]()

### Model Suffix System

The `model_suffix` parameter specifies which generator to load from checkpoint files. This is critical for CycleGAN models that contain multiple generators (`G_A` and `G_B`):

```mermaid
graph TD
    Checkpoint["Checkpoint Directory<br/>checkpoints/model_name/"]
    
    Checkpoint --> FileA["latest_net_G_A.pth<br/>(Generator A)"]
    Checkpoint --> FileB["latest_net_G_B.pth<br/>(Generator B)"]
    
    SuffixA["--model_suffix '_A'"] --> LoadA["Loads: latest_net_G_A.pth"]
    SuffixB["--model_suffix '_B'"] --> LoadB["Loads: latest_net_G_B.pth"]
    
    LoadA -.maps to.-> FileA
    LoadB -.maps to.-> FileB
    
    FileA --> NetGA["self.netG_A<br/>(Assigned via setattr)"]
    FileB --> NetGB["self.netG_B<br/>(Assigned via setattr)"]
```

**Diagram: Model Suffix to Checkpoint File Mapping**

The suffix is appended to `"G"` to form the model name (e.g., `"G_A"`), which determines the checkpoint filename pattern `[epoch]_net_G[model_suffix].pth`. The `setattr()` call at [models/test_model.py:50]() ensures the loaded network is stored with the correct attribute name for `BaseModel.load_networks()` to find it.

**Sources:** [models/test_model.py:28, 45, 50]()

### Usage Example

```bash
# Test with CycleGAN generator A (horse → zebra)
python test.py --dataroot ./datasets/horse2zebra/testA \
               --name horse2zebra_pretrained \
               --model test \
               --model_suffix _A

# Test with CycleGAN generator B (zebra → horse)
python test.py --dataroot ./datasets/horse2zebra/testB \
               --name horse2zebra_pretrained \
               --model test \
               --model_suffix _B
```

**Sources:** [models/test_model.py:24-28]()

---

## Initialization and Setup

### Constructor Flow

```mermaid
graph TD
    Init["__init__(opt)"]
    
    Init --> Assert["assert not opt.isTrain<br/>(Line 38)"]
    Assert --> BaseInit["BaseModel.__init__(opt)<br/>(Line 39)"]
    
    BaseInit --> SetLoss["self.loss_names = []<br/>(Line 41)"]
    SetLoss --> SetVisual["self.visual_names = ['real', 'fake']<br/>(Line 43)"]
    SetVisual --> SetModel["self.model_names = ['G' + opt.model_suffix]<br/>(Line 45)"]
    
    SetModel --> DefineG["networks.define_G(...)<br/>(Line 46)"]
    DefineG --> Params["Parameters:<br/>input_nc, output_nc, ngf<br/>netG, norm, dropout<br/>init_type, init_gain"]
    
    Params --> AssignG["self.netG = generator<br/>(Line 46)"]
    AssignG --> SetAttr["setattr(self, 'netG' + suffix, self.netG)<br/>(Line 50)"]
    
    SetAttr --> Ready["TestModel Ready"]
```

**Diagram: TestModel Initialization Sequence**

The constructor performs five key operations:
1. **Validation**: Asserts training mode is disabled
2. **Base Setup**: Initializes device, GPU settings, and checkpoint paths via `BaseModel.__init__()`
3. **Configuration**: Sets empty losses and specifies visual outputs
4. **Network Creation**: Defines generator using `networks.define_G()` with architecture parameters
5. **Attribute Assignment**: Stores network with suffix-based name for checkpoint loading

**Sources:** [models/test_model.py:32-51]()

---

## Inference Workflow

### Complete Execution Pipeline

```mermaid
graph TD
    Start["test.py Execution"]
    
    Start --> CreateModel["create_model('test')<br/>TestModel.__init__()"]
    CreateModel --> Setup["model.setup(opt)<br/>Load checkpoint via load_networks()"]
    
    Setup --> Eval["model.eval()<br/>Set to evaluation mode"]
    
    Eval --> Loop["For each image in dataset"]
    
    Loop --> SetInput["model.set_input(data)<br/>(Line 52-61)"]
    SetInput --> UnpackA["self.real = input['A'].to(device)<br/>(Line 60)"]
    SetInput --> UnpackPath["self.image_paths = input['A_paths']<br/>(Line 61)"]
    
    UnpackA --> Forward["model.forward()<br/>(Line 63-65)"]
    Forward --> Generate["self.fake = self.netG(self.real)<br/>(Line 65)"]
    
    Generate --> GetVisuals["model.get_current_visuals()<br/>Returns {real, fake}"]
    GetVisuals --> SaveImg["Save output images"]
    
    SaveImg --> MoreData{More data?}
    MoreData -->|Yes| Loop
    MoreData -->|No| End["Complete"]
    
    style UnpackA fill:#f0f0f0
    style Generate fill:#f0f0f0
```

**Diagram: TestModel Inference Execution Flow**

The inference pipeline consists of three main phases:

1. **Initialization**: Model creation, checkpoint loading, and evaluation mode activation
2. **Data Processing Loop**: Iterating through test images with `set_input()` and `forward()`
3. **Result Generation**: Extracting visual outputs and saving to disk

Note that `optimize_parameters()` is never called during testing, as it is a no-op at [models/test_model.py:67-69]().

**Sources:** [models/test_model.py:52-69]()

### Method Implementations

#### `set_input(input)`

```mermaid
graph LR
    Input["input dictionary<br/>{A: tensor, A_paths: list}"]
    
    Input --> ExtractA["input['A']"]
    Input --> ExtractPath["input['A_paths']"]
    
    ExtractA --> ToDevice[".to(self.device)"]
    ToDevice --> StoreReal["self.real<br/>(Input tensor on GPU)"]
    
    ExtractPath --> StorePath["self.image_paths<br/>(List of file paths)"]
    
    StoreReal --> ForwardReady["Ready for forward()"]
```

**Diagram: set_input() Data Unpacking**

The method extracts the input image tensor from the `"A"` key (single-direction dataset provides only one domain) and moves it to the appropriate device (GPU/CPU). Image paths are stored for result saving.

**Sources:** [models/test_model.py:52-61]()

#### `forward()`

The forward pass is a single line that applies the generator network to the input:

```python
self.fake = self.netG(self.real)  # G(real)
```

This generates the translated output image stored in `self.fake`, which becomes accessible via `get_current_visuals()` for visualization and saving.

**Sources:** [models/test_model.py:63-65]()

#### `optimize_parameters()`

```python
def optimize_parameters(self):
    """No optimization for test model."""
    pass
```

This method is required by the `BaseModel` interface but performs no operations. It ensures compatibility with the training script structure while explicitly indicating that no optimization occurs during testing.

**Sources:** [models/test_model.py:67-69]()

---

## Dataset Integration

`TestModel` enforces the use of `"single"` dataset mode, which loads images from a single directory without requiring paired or domain-separated data:

| Dataset Mode | Directory Structure | Usage |
|--------------|---------------------|-------|
| `"single"` (enforced) | `dataroot/` contains all test images | One-directional inference |
| `"aligned"` (incompatible) | Paired images side-by-side | N/A for TestModel |
| `"unaligned"` (incompatible) | Separate `trainA/`, `trainB/` directories | N/A for TestModel |

The enforcement occurs at [models/test_model.py:27]() where `parser.set_defaults(dataset_mode="single")` is called.

**Sources:** [models/test_model.py:23-27]()

---

## Comparison with Training Models

### Key Differences

```mermaid
graph TD
    subgraph "CycleGANModel (Training)"
        CG_Net["Networks:<br/>• netG_A<br/>• netG_B<br/>• netD_A<br/>• netD_B"]
        CG_Loss["Losses:<br/>• loss_G<br/>• loss_D_A<br/>• loss_D_B<br/>• loss_cycle<br/>• loss_idt"]
        CG_Opt["Optimizers:<br/>• optimizer_G<br/>• optimizer_D"]
        CG_Train["optimize_parameters():<br/>Full backward pass<br/>with gradient updates"]
    end
    
    subgraph "TestModel (Inference)"
        TM_Net["Networks:<br/>• netG (single)"]
        TM_Loss["Losses:<br/>• (empty list)"]
        TM_Opt["Optimizers:<br/>• (none)"]
        TM_Train["optimize_parameters():<br/>pass (no-op)"]
    end
    
    CG_Net -.contrast.-> TM_Net
    CG_Loss -.contrast.-> TM_Loss
    CG_Opt -.contrast.-> TM_Opt
    CG_Train -.contrast.-> TM_Train
```

**Diagram: TestModel vs CycleGANModel Architecture Comparison**

| Aspect | CycleGANModel | Pix2PixModel | TestModel |
|--------|---------------|--------------|-----------|
| **Generators** | 2 (G_A, G_B) | 1 (G) | 1 (G + suffix) |
| **Discriminators** | 2 (D_A, D_B) | 1 (D) | 0 |
| **Optimizers** | 2 (optimizer_G, optimizer_D) | 2 (optimizer_G, optimizer_D) | 0 |
| **Loss Functions** | 5+ (GAN, cycle, identity) | 2 (GAN, L1) | 0 |
| **Training Mode** | Yes | Yes | No (enforced) |
| **Dataset Mode** | Unaligned | Aligned | Single |
| **Direction** | Bidirectional | Unidirectional | Unidirectional |
| **Use Case** | Training unpaired translation | Training paired translation | Inference only |

**Sources:** [models/test_model.py:26, 38, 41, 44, 45, 67-69]()

---

## Memory and Performance Characteristics

TestModel's minimal architecture provides significant advantages for deployment:

1. **Memory Footprint**: Approximately 50% reduction compared to training models (no discriminator networks)
2. **Computation**: Only forward passes through generator (no backward passes, no discriminator evaluations)
3. **I/O Operations**: No checkpoint saving during execution (checkpoints only loaded at initialization)
4. **Gradient Computation**: Disabled via `model.eval()` mode, reducing memory and computation

These characteristics make TestModel suitable for:
- Production deployment scenarios
- Batch inference on large datasets
- Resource-constrained environments
- Real-time or near-real-time applications

**Sources:** [models/test_model.py:41-46, 67-69]()

---

## Usage Pattern

### Typical Command-Line Invocation

```bash
python test.py \
    --dataroot ./datasets/my_dataset/testA \
    --name my_trained_model \
    --model test \
    --model_suffix _A \
    --netG resnet_9blocks \
    --num_test 50
```

### Parameter Requirements

| Parameter | Required | Default | Purpose |
|-----------|----------|---------|---------|
| `--dataroot` | Yes | - | Path to test images directory |
| `--name` | Yes | - | Checkpoint directory name |
| `--model` | Yes | - | Must be `"test"` |
| `--model_suffix` | Yes | `""` | Generator identifier (e.g., `"_A"`, `"_B"`) |
| `--netG` | Recommended | - | Generator architecture (must match training) |
| `--input_nc` | Recommended | 3 | Input channels (must match training) |
| `--output_nc` | Recommended | 3 | Output channels (must match training) |
| `--dataset_mode` | Auto-set | `"single"` | Enforced by TestModel |

**Sources:** [models/test_model.py:23-30]()

---

## Error Conditions and Assertions

`TestModel` includes explicit validation to prevent misuse:

### Training Mode Assertion

```python
assert not is_train, "TestModel cannot be used during training time"
```
[models/test_model.py:26]()

This assertion in `modify_commandline_options()` prevents TestModel from being instantiated with training options.

### Initialization Assertion

```python
assert not opt.isTrain
```
[models/test_model.py:38]()

This assertion in `__init__()` provides a second validation layer, ensuring the model cannot be created in training mode even if the first check is bypassed.

**Sources:** [models/test_model.py:26, 38]()

---

## Integration with Testing Infrastructure

`TestModel` integrates with the broader testing system defined in `test.py`:

```mermaid
graph TD
    TestScript["test.py"]
    
    TestScript --> ParseOpts["TestOptions.parse()"]
    ParseOpts --> CheckModel{model == 'test'?}
    
    CheckModel -->|Yes| CreateTest["create_model('test')<br/>Returns TestModel instance"]
    CheckModel -->|No| CreateOther["create_model(other)<br/>Returns other model type"]
    
    CreateTest --> ModifyOpts["TestModel.modify_commandline_options()<br/>Set dataset_mode='single'"]
    ModifyOpts --> InitTest["TestModel.__init__(opt)"]
    
    InitTest --> SetupTest["model.setup(opt)<br/>Load networks from checkpoint"]
    SetupTest --> EvalMode["model.eval()"]
    
    EvalMode --> CreateData["create_dataset(opt)<br/>SingleDataset with mode='single'"]
    CreateData --> InferLoop["Inference loop:<br/>set_input, forward, get_visuals"]
    
    InferLoop --> SaveResults["save_images()<br/>Write to disk"]
    SaveResults --> HTMLReport["Generate HTML report"]
```

**Diagram: TestModel Integration with test.py Execution Flow**

The testing script automatically adapts to TestModel's requirements by:
1. Calling `modify_commandline_options()` to enforce dataset mode
2. Creating appropriate dataset instances (SingleDataset)
3. Loading pre-trained checkpoints via `setup()`
4. Executing inference-only operations (no optimization)

**Sources:** [models/test_model.py:12-30, 32-69]()

---

## Summary

`TestModel` provides a lightweight, inference-optimized model class that:

- Loads a single pre-trained generator network for one-directional translation
- Requires `model_suffix` parameter to identify which generator checkpoint to load
- Enforces `dataset_mode="single"` and `isTrain=False` through assertions
- Contains no discriminators, loss functions, or optimizers
- Implements `optimize_parameters()` as a no-op for interface compatibility
- Reduces memory footprint by ~50% compared to training models
- Integrates seamlessly with `test.py` for batch inference operations

This design makes TestModel the optimal choice for deploying trained CycleGAN or pix2pix generators in production environments where only forward inference is required.

**Sources:** [models/test_model.py:1-70]()

---

# Page: Colorization Model

# Colorization Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/colorization_dataset.py](data/colorization_dataset.py)
- [data/image_folder.py](data/image_folder.py)
- [models/colorization_model.py](models/colorization_model.py)

</details>



## Purpose and Scope

The Colorization Model is a specialized implementation for automatic image colorization that converts grayscale images to color. It extends the Pix2Pix architecture to work in Lab color space, taking the L (lightness) channel as input and predicting the ab (color) channels as output. This model is designed for training on natural images that are automatically converted from RGB to Lab format.

For information about the base Pix2Pix architecture, see [Pix2Pix Model](#3.3). For details about the associated dataset, see [Colorization Dataset](#5.5).

## Overview

The ColorizationModel leverages the paired image translation capabilities of Pix2Pix but operates in a perceptually-motivated color space. Unlike standard RGB-based image-to-image translation, colorization benefits from Lab color space because it separates luminance (L) from chrominance (ab), allowing the model to focus on learning color information without affecting image structure.

| Aspect | Configuration |
|--------|---------------|
| Base Model | Pix2PixModel |
| Color Space | Lab (CIE L\*a\*b\*) |
| Input Channels | 1 (L channel) |
| Output Channels | 2 (ab channels) |
| Dataset Mode | `colorization` |
| Direction | A to B (L → ab) |

Sources: [models/colorization_model.py:1-13]()

## Class Hierarchy and Inheritance

The ColorizationModel reuses the complete Pix2Pix training infrastructure by inheriting from `Pix2PixModel`. This inheritance provides the generator, discriminator, GAN loss, L1 loss, and optimization logic without modification.

```mermaid
graph TB
    BaseModel["BaseModel<br/>(base_model.py)"]
    Pix2PixModel["Pix2PixModel<br/>(pix2pix_model.py)"]
    ColorizationModel["ColorizationModel<br/>(colorization_model.py)"]
    
    BaseModel -->|"inherits"| Pix2PixModel
    Pix2PixModel -->|"inherits"| ColorizationModel
    
    BaseModel -->|"provides"| BaseInfra["Base Infrastructure:<br/>- save/load_networks()<br/>- setup()<br/>- set_input()"]
    
    Pix2PixModel -->|"provides"| Pix2pixInfra["Pix2Pix Infrastructure:<br/>- Generator (netG)<br/>- Discriminator (netD)<br/>- GAN Loss + L1 Loss<br/>- optimize_parameters()"]
    
    ColorizationModel -->|"overrides"| ColorOverrides["Colorization Specifics:<br/>- modify_commandline_options()<br/>- lab2rgb() conversion<br/>- compute_visuals()"]
    
    ColorizationDataset["ColorizationDataset<br/>(colorization_dataset.py)"]
    ColorizationModel -->|"requires"| ColorizationDataset
```

**Diagram: ColorizationModel Class Hierarchy**

The model only overrides three methods from its parent: option configuration, Lab-to-RGB conversion for visualization, and visual computation logic. All training mechanics are inherited from Pix2PixModel.

Sources: [models/colorization_model.py:7-13](), [models/colorization_model.py:15-31]()

## Architecture Components

### Network Configuration

The ColorizationModel uses the same generator and discriminator architecture as Pix2Pix, but with different channel counts:

| Component | Network Type | Input Channels | Output Channels |
|-----------|--------------|----------------|-----------------|
| Generator (`netG`) | U-Net or ResNet | 1 (L channel) | 2 (ab channels) |
| Discriminator (`netD`) | PatchGAN | 3 (L + ab concatenated) | 1 (real/fake) |

The generator receives the L channel and produces ab channels. The discriminator receives the concatenation of L (input) with either real ab (ground truth) or fake ab (generated), resulting in 3-channel inputs for discrimination.

### Loss Functions

The model inherits Pix2Pix's hybrid loss function:

```
Total Loss = λ_GAN × GAN_Loss + λ_L1 × L1_Loss
```

Where:
- **GAN Loss**: Adversarial loss that encourages realistic colorization
- **L1 Loss**: Pixel-wise reconstruction loss in Lab space (default weight: 100.0)

The L1 loss is particularly effective in Lab space because color differences are more perceptually uniform than in RGB space.

Sources: [models/colorization_model.py:7-13]()

## Color Space Conversion

### RGB to Lab Conversion (Dataset)

The ColorizationDataset performs RGB-to-Lab conversion during data loading:

```mermaid
flowchart LR
    A["Image File<br/>(RGB)"] --> B["Image.open().convert('RGB')<br/>[H,W,3]"]
    B --> C["transform()<br/>(resize/crop)"]
    C --> D["np.array()"]
    D --> E["color.rgb2lab()<br/>(scikit-image)"]
    E --> F["ToTensor()"]
    
    F --> G["L channel<br/>(index 0)<br/>normalize: /50.0 - 1.0"]
    F --> H["ab channels<br/>(indices 1,2)<br/>normalize: /110.0"]
    
    G --> I["Tensor A<br/>(input)<br/>range: [-1, 1]"]
    H --> J["Tensor B<br/>(target)<br/>range: [-1, 1]"]
```

**Diagram: RGB to Lab Conversion Pipeline**

The normalization factors are based on typical Lab value ranges:
- L channel: [0, 100] → normalized to [-1, 1] via `(L / 50.0) - 1.0`
- ab channels: [-110, 110] → normalized to [-1, 1] via `ab / 110.0`

Sources: [data/colorization_dataset.py:45-65]()

### Lab to RGB Conversion (Visualization)

During visualization, the model converts Lab tensors back to RGB for display:

```mermaid
flowchart TD
    A["L tensor<br/>(range: [-1, 1])"] --> B["Denormalize L<br/>(L + 1.0) × 50.0"]
    C["ab tensor<br/>(range: [-1, 1])"] --> D["Denormalize ab<br/>ab × 110.0"]
    
    B --> E["torch.cat([L2, AB2], dim=1)"]
    D --> E
    
    E --> F["Lab tensor<br/>[1, 3, H, W]"]
    F --> G[".cpu().numpy()"]
    G --> H["np.transpose()<br/>[H, W, 3]"]
    H --> I["color.lab2rgb()<br/>(scikit-image)"]
    I --> J["RGB array<br/>× 255<br/>range: [0, 255]"]
```

**Diagram: Lab to RGB Conversion for Visualization**

This conversion is implemented in the `lab2rgb()` method [models/colorization_model.py:49-64]() and called by `compute_visuals()` [models/colorization_model.py:66-69]() to generate displayable RGB images.

Sources: [models/colorization_model.py:49-69]()

## Dataset Integration

### Dataset Requirements

The ColorizationModel automatically configures dataset-specific options:

```python
# Automatic configuration in modify_commandline_options()
parser.set_defaults(dataset_mode='colorization')  # Use ColorizationDataset
parser.set_defaults(input_nc=1, output_nc=2, direction='AtoB')  # Channel configuration
```

The dataset mode is set to `"colorization"`, which triggers the data factory to instantiate `ColorizationDataset`. The channel counts and direction are hardcoded because Lab colorization always maps 1 channel (L) to 2 channels (ab).

### Dataset Directory Structure

The ColorizationDataset expects a simple directory structure:

```
dataroot/
├── train/
│   ├── image1.jpg
│   ├── image2.png
│   └── ...
└── test/
    ├── test1.jpg
    └── ...
```

All images should be natural RGB images. The dataset automatically handles Lab conversion.

Sources: [models/colorization_model.py:15-31](), [data/colorization_dataset.py:16-31](), [data/colorization_dataset.py:33-43]()

## Data Flow Through the Model

The following diagram shows how data flows from disk through the dataset, model, and back to visualization:

```mermaid
flowchart TB
    subgraph Dataset["ColorizationDataset"]
        DS1["RGB image file"] --> DS2["Load & Transform"]
        DS2 --> DS3["rgb2lab()"]
        DS3 --> DS4["Split L & ab"]
        DS4 --> DS5["Normalize"]
        DS5 --> DS6["Return dict:<br/>{'A': L, 'B': ab}"]
    end
    
    subgraph Model["ColorizationModel (inherits Pix2PixModel)"]
        M1["set_input()"] --> M2["self.real_A = L<br/>self.real_B = ab"]
        M2 --> M3["forward()"]
        M3 --> M4["self.fake_B = netG(self.real_A)"]
        M4 --> M5["backward_D()"]
        M5 --> M6["backward_G()"]
        M6 --> M7["Loss computation"]
    end
    
    subgraph Visualization["Visualization"]
        V1["compute_visuals()"] --> V2["lab2rgb(real_A, real_B)<br/>→ real_B_rgb"]
        V2 --> V3["lab2rgb(real_A, fake_B)<br/>→ fake_B_rgb"]
        V3 --> V4["Display RGB images"]
    end
    
    DS6 --> M1
    M7 --> V1
    
    style Dataset fill:#f5f5f5
    style Model fill:#f5f5f5
    style Visualization fill:#f5f5f5
```

**Diagram: Complete Data Flow Pipeline**

Sources: [data/colorization_dataset.py:45-65](), [models/colorization_model.py:33-47](), [models/colorization_model.py:66-69]()

## Visualization Outputs

The ColorizationModel defines three visual outputs for monitoring training progress:

| Visual Name | Description | Source |
|-------------|-------------|--------|
| `real_A` | Input grayscale image (L channel) | Ground truth input |
| `real_B_rgb` | Ground truth colorized image | Lab-to-RGB conversion of `real_B` |
| `fake_B_rgb` | Model-generated colorized image | Lab-to-RGB conversion of `fake_B` |

The visualization names are configured in the constructor [models/colorization_model.py:47]():

```python
self.visual_names = ['real_A', 'real_B_rgb', 'fake_B_rgb']
```

Note that the model stores `real_B` and `fake_B` in Lab space (ab channels only) but converts them to `real_B_rgb` and `fake_B_rgb` for visualization by combining them with the L channel (`real_A`) and converting to RGB.

Sources: [models/colorization_model.py:39-47](), [models/colorization_model.py:66-69]()

## Command-Line Usage

### Training

To train a colorization model:

```bash
python train.py --dataroot ./datasets/my_images \
                --name colorization_experiment \
                --model colorization \
                --dataset_mode colorization
```

The `--model colorization` flag automatically sets `--dataset_mode colorization`, `--input_nc 1`, `--output_nc 2`, and `--direction AtoB`.

### Testing

To test a trained colorization model:

```bash
python test.py --dataroot ./datasets/my_images/test \
               --name colorization_experiment \
               --model colorization \
               --dataset_mode colorization
```

The output images will show the input grayscale (L channel), ground truth color, and predicted color side by side.

Sources: [models/colorization_model.py:15-31]()

## Implementation Details

### Key Methods

| Method | Source | Purpose |
|--------|--------|---------|
| `modify_commandline_options()` | [models/colorization_model.py:15-31]() | Sets default options for colorization mode |
| `__init__()` | [models/colorization_model.py:33-47]() | Initializes model and configures visual names |
| `lab2rgb()` | [models/colorization_model.py:49-64]() | Converts Lab tensors to RGB numpy arrays |
| `compute_visuals()` | [models/colorization_model.py:66-69]() | Generates RGB visualizations for monitoring |

### Channel Configuration Enforcement

The model enforces correct channel configuration through assertions in both the model and dataset:

```python
# In ColorizationModel.__init__() (inherited call to Pix2PixModel)
# In ColorizationDataset.__init__()
assert opt.input_nc == 1 and opt.output_nc == 2 and opt.direction == 'AtoB'
```

This ensures that the model always operates with 1 input channel and 2 output channels in the A-to-B direction.

Sources: [data/colorization_dataset.py:42](), [models/colorization_model.py:33-47]()

## Design Rationale

### Why Inherit from Pix2Pix?

Colorization is fundamentally a paired image translation task where the input (L) and output (ab) come from the same image. This matches Pix2Pix's paired translation paradigm exactly. By inheriting from Pix2PixModel, ColorizationModel gains:

1. **Conditional GAN architecture**: The generator sees the L channel, ensuring structure preservation
2. **L1 reconstruction loss**: Encourages pixel-accurate color prediction
3. **PatchGAN discriminator**: Evaluates local color coherence
4. **Proven training stability**: Pix2Pix's loss balancing works well for colorization

### Why Lab Color Space?

Lab color space provides several advantages for colorization:

1. **Perceptual uniformity**: Color distances in Lab space correlate better with human perception than RGB
2. **Luminance/chrominance separation**: The L channel preserves image structure while ab channels encode only color
3. **Bounded range**: ab channels have a natural bounded range (approximately [-110, 110])
4. **Semantic consistency**: The model can focus on learning color semantics without affecting image brightness or edges

Sources: [models/colorization_model.py:1-13](), [data/colorization_dataset.py:11-14]()

## Relationship to Other Models

```mermaid
graph LR
    BaseModel["BaseModel<br/>(Base infrastructure)"]
    Pix2PixModel["Pix2PixModel<br/>(Paired translation)"]
    ColorizationModel["ColorizationModel<br/>(Grayscale → Color)"]
    CycleGANModel["CycleGANModel<br/>(Unpaired translation)"]
    TestModel["TestModel<br/>(Inference only)"]
    
    BaseModel -->|"inherits"| Pix2PixModel
    BaseModel -->|"inherits"| CycleGANModel
    BaseModel -->|"inherits"| TestModel
    Pix2PixModel -->|"inherits"| ColorizationModel
    
    ColorizationDataset["ColorizationDataset<br/>(RGB → Lab)"]
    AlignedDataset["AlignedDataset<br/>(Paired images)"]
    UnalignedDataset["UnalignedDataset<br/>(Unpaired images)"]
    
    ColorizationModel -.->|"uses"| ColorizationDataset
    Pix2PixModel -.->|"uses"| AlignedDataset
    CycleGANModel -.->|"uses"| UnalignedDataset
```

**Diagram: Model and Dataset Relationships**

The ColorizationModel is the only model that inherits from another concrete model (Pix2PixModel) rather than directly from BaseModel. This design reflects the fact that colorization is a specialized form of paired image translation.

For more information about related models:
- Base model infrastructure: [Base Model](#3.1)
- Parent model architecture: [Pix2Pix Model](#3.3)
- Unpaired translation: [CycleGAN Model](#3.2)

Sources: [models/colorization_model.py:1-13]()

## Dependencies

The ColorizationModel requires the following additional dependency beyond standard PyTorch:

| Library | Usage | Required Methods |
|---------|-------|-----------------|
| `scikit-image` | Color space conversion | `color.rgb2lab()`, `color.lab2rgb()` |

This dependency is used in both the dataset [data/colorization_dataset.py:4]() and the model [models/colorization_model.py:3]() for bidirectional Lab conversion.

Installation:
```bash
pip install scikit-image
# or
conda install scikit-image
```

Sources: [data/colorization_dataset.py:4](), [models/colorization_model.py:3]()

---

# Page: Network Architecture

# Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/networks.py](models/networks.py)

</details>



## Purpose and Scope

This document describes the neural network architectures provided by the `models/networks.py` module. It covers the factory functions for creating generators and discriminators, the specific architectures available (ResNet-based and U-Net generators, PatchGAN and PixelGAN discriminators), loss functions, and weight initialization strategies.

For information about how models use these networks in training workflows, see [Models](#3). For details on specific model implementations like CycleGAN and Pix2Pix, see [CycleGAN Model](#3.2) and [Pix2Pix Model](#3.3).

---

## Overview

The `networks.py` module serves as the architecture library for the entire codebase. It provides:

1. **Factory functions** (`define_G`, `define_D`) that instantiate network architectures based on string identifiers
2. **Generator architectures** (ResNet-based, U-Net-based) for image-to-image translation
3. **Discriminator architectures** (PatchGAN, PixelGAN) for adversarial training
4. **Loss functions** (`GANLoss`) supporting multiple GAN objectives
5. **Utility functions** for weight initialization, normalization, and learning rate scheduling

All model implementations ([CycleGANModel](#3.2), [Pix2PixModel](#3.3), [ColorizationModel](#3.5)) depend on this module to create their neural networks.

**Sources:** [models/networks.py:1-589]()

---

## Network Creation Flow

The system uses a factory pattern to create networks. Models call `define_G()` or `define_D()` with configuration parameters, which instantiate the appropriate architecture class and initialize its weights.

### Network Instantiation Flow

```mermaid
flowchart TD
    Model["Model Class<br/>(CycleGANModel, Pix2PixModel)"]
    
    Model --> DefineG["define_G()<br/>models/networks.py:132"]
    Model --> DefineD["define_D()<br/>models/networks.py:163"]
    
    DefineG --> NormG["get_norm_layer()<br/>models/networks.py:18"]
    DefineD --> NormD["get_norm_layer()<br/>models/networks.py:18"]
    
    NormG --> SelectG{Generator Type?}
    SelectG -->|"'resnet_9blocks'"| ResNet9["ResnetGenerator<br/>n_blocks=9"]
    SelectG -->|"'resnet_6blocks'"| ResNet6["ResnetGenerator<br/>n_blocks=6"]
    SelectG -->|"'unet_128'"| UNet128["UnetGenerator<br/>num_downs=7"]
    SelectG -->|"'unet_256'"| UNet256["UnetGenerator<br/>num_downs=8"]
    
    NormD --> SelectD{Discriminator Type?}
    SelectD -->|"'basic'"| PatchGAN3["NLayerDiscriminator<br/>n_layers=3"]
    SelectD -->|"'n_layers'"| PatchGANN["NLayerDiscriminator<br/>n_layers=n_layers_D"]
    SelectD -->|"'pixel'"| PixelGAN["PixelDiscriminator"]
    
    ResNet9 --> InitNet["init_net()<br/>models/networks.py:109"]
    ResNet6 --> InitNet
    UNet128 --> InitNet
    UNet256 --> InitNet
    PatchGAN3 --> InitNet
    PatchGANN --> InitNet
    PixelGAN --> InitNet
    
    InitNet --> Device["Assign to GPU<br/>cuda:local_rank"]
    InitNet --> InitWeights["init_weights()<br/>models/networks.py:74"]
    
    InitWeights --> Method{Init Type?}
    Method -->|"'normal'"| Normal["init.normal_<br/>mean=0, std=init_gain"]
    Method -->|"'xavier'"| Xavier["init.xavier_normal_<br/>gain=init_gain"]
    Method -->|"'kaiming'"| Kaiming["init.kaiming_normal_<br/>mode='fan_in'"]
    Method -->|"'orthogonal'"| Ortho["init.orthogonal_<br/>gain=init_gain"]
```

**Sources:** [models/networks.py:132-160](), [models/networks.py:163-203](), [models/networks.py:74-129]()

---

## Generator Architectures

The system provides two families of generator architectures: ResNet-based and U-Net-based. The choice depends on the task requirements and image resolution.

### Generator Architecture Comparison

| Architecture | Class | Configuration | Use Case | Skip Connections |
|-------------|-------|---------------|----------|------------------|
| `resnet_9blocks` | `ResnetGenerator` | 9 ResNet blocks | High-resolution images (256×256+), style transfer | Residual connections within blocks |
| `resnet_6blocks` | `ResnetGenerator` | 6 ResNet blocks | Medium-resolution images (128×128) | Residual connections within blocks |
| `unet_128` | `UnetGenerator` | 7 downsampling layers | 128×128 images, requires precise localization | Long skip connections across encoder-decoder |
| `unet_256` | `UnetGenerator` | 8 downsampling layers | 256×256 images, requires precise localization | Long skip connections across encoder-decoder |

**Sources:** [models/networks.py:132-160]()

---

### ResNet Generator Architecture

The `ResnetGenerator` consists of three stages: downsampling, transformation, and upsampling. It uses residual blocks for the transformation stage.

#### ResNet Generator Structure Diagram

```mermaid
flowchart LR
    Input["Input Image<br/>input_nc channels"]
    
    subgraph Initial["Initial Convolution"]
        Pad1["ReflectionPad2d(3)"]
        Conv1["Conv2d(input_nc, ngf)<br/>kernel=7"]
        Norm1["norm_layer(ngf)"]
        ReLU1["ReLU"]
    end
    
    subgraph Downsample["Downsampling (×2)"]
        Down1["Conv2d stride=2<br/>ngf → ngf×2"]
        Down2["Conv2d stride=2<br/>ngf×2 → ngf×4"]
    end
    
    subgraph Transform["ResNet Blocks (×6 or ×9)"]
        RB1["ResnetBlock(ngf×4)"]
        RB2["ResnetBlock(ngf×4)"]
        RBN["..."]
    end
    
    subgraph Upsample["Upsampling (×2)"]
        Up1["ConvTranspose2d<br/>ngf×4 → ngf×2"]
        Up2["ConvTranspose2d<br/>ngf×2 → ngf"]
    end
    
    subgraph Output["Output Convolution"]
        Pad2["ReflectionPad2d(3)"]
        Conv2["Conv2d(ngf, output_nc)<br/>kernel=7"]
        Tanh["Tanh()"]
    end
    
    Input --> Pad1
    Pad1 --> Conv1 --> Norm1 --> ReLU1
    ReLU1 --> Down1 --> Down2
    Down2 --> RB1 --> RB2 --> RBN
    RBN --> Up1 --> Up2
    Up2 --> Pad2 --> Conv2 --> Tanh
    Tanh --> OutputImg["Output Image<br/>output_nc channels"]
```

#### ResNet Block Structure

```mermaid
flowchart TD
    Input["Input x<br/>(ngf×4 channels)"]
    
    subgraph Block1["First Conv Block"]
        Pad1["Padding Layer"]
        Conv1["Conv2d(dim, dim)<br/>kernel=3"]
        Norm1["norm_layer(dim)"]
        ReLU1["ReLU"]
        Drop1["Dropout(0.5)<br/>(if use_dropout)"]
    end
    
    subgraph Block2["Second Conv Block"]
        Pad2["Padding Layer"]
        Conv2["Conv2d(dim, dim)<br/>kernel=3"]
        Norm2["norm_layer(dim)"]
    end
    
    Input --> Pad1
    Pad1 --> Conv1 --> Norm1 --> ReLU1 --> Drop1
    Drop1 --> Pad2 --> Conv2 --> Norm2
    
    Norm2 --> Add["Addition (+)"]
    Input --> Add
    Add --> Output["Output<br/>(x + conv_block(x))"]
```

**Key characteristics:**
- **Input/Output resolution:** Spatial dimensions reduced by 4× during downsampling, then restored
- **Filter progression:** `ngf` → `ngf×2` → `ngf×4` (then reversed during upsampling)
- **Padding:** Reflection padding for boundary handling
- **Residual connections:** Element-wise addition within each ResNet block enables gradient flow

**Sources:** [models/networks.py:313-362](), [models/networks.py:364-421]()

---

### U-Net Generator Architecture

The `UnetGenerator` uses an encoder-decoder architecture with long skip connections that concatenate features from the encoder to the decoder at each resolution level.

#### U-Net Recursive Construction

```mermaid
flowchart TD
    Input["Input Image<br/>input_nc channels"]
    
    Outer["UnetSkipConnectionBlock<br/>outermost=True<br/>output_nc → ngf"]
    L1["UnetSkipConnectionBlock<br/>ngf → ngf×2"]
    L2["UnetSkipConnectionBlock<br/>ngf×2 → ngf×4"]
    L3["UnetSkipConnectionBlock<br/>ngf×4 → ngf×8"]
    
    Middle["Intermediate Blocks<br/>(num_downs - 5 times)<br/>ngf×8 → ngf×8"]
    
    Inner["UnetSkipConnectionBlock<br/>innermost=True<br/>ngf×8 → ngf×8"]
    
    Output["Output Image<br/>output_nc channels"]
    
    Input --> Outer
    Outer --> L1
    L1 --> L2
    L2 --> L3
    L3 --> Middle
    Middle --> Inner
    Inner --> Middle
    Middle --> L3
    L3 --> L2
    L2 --> L1
    L1 --> Outer
    Outer --> Output
    
    Note1["Skip connections concatenate<br/>encoder features to decoder"]
    Note2["Built recursively from<br/>innermost to outermost layer"]
```

#### U-Net Skip Connection Block

```mermaid
flowchart LR
    Input["Input x<br/>(input_nc channels)"]
    
    subgraph Encoder["Downsampling"]
        Down["Conv2d stride=2<br/>kernel=4<br/>input_nc → inner_nc"]
        DownNorm["norm_layer(inner_nc)"]
        DownReLU["LeakyReLU(0.2)"]
    end
    
    Submodule["Submodule<br/>(nested U-Net block)"]
    
    subgraph Decoder["Upsampling"]
        UpReLU["ReLU"]
        Up["ConvTranspose2d stride=2<br/>kernel=4<br/>inner_nc×2 → outer_nc"]
        UpNorm["norm_layer(outer_nc)"]
    end
    
    Input --> Down
    Down --> DownNorm --> DownReLU --> Submodule
    Submodule --> UpReLU --> Up --> UpNorm
    
    Input --> Concat["Concatenate"]
    UpNorm --> Concat
    Concat --> Output["Output<br/>(concatenated channels)"]
    
    Note["Skip connection: cat([x, decoder_output], dim=1)"]
```

**Key characteristics:**
- **Skip connections:** Encoder features at resolution *i* are concatenated to decoder features at resolution *i*
- **Recursive structure:** Built from innermost layer outward using nested `UnetSkipConnectionBlock` instances
- **Channel progression:** Doubles at each downsampling level (up to `ngf×8`)
- **Innermost layer:** No skip connection, bottleneck representation
- **Outermost layer:** Uses `Tanh()` activation for output

**Sources:** [models/networks.py:424-453](), [models/networks.py:456-515]()

---

## Discriminator Architectures

The system provides two discriminator types that differ in their receptive field size.

### Discriminator Comparison

| Architecture | Class | Receptive Field | Output Size | Use Case |
|-------------|-------|-----------------|-------------|----------|
| `basic` (PatchGAN) | `NLayerDiscriminator` | 70×70 patches | H×W×1 prediction map | Default discriminator, balances local and global features |
| `n_layers` | `NLayerDiscriminator` | Configurable | H×W×1 prediction map | Custom receptive field via `n_layers_D` parameter |
| `pixel` (PixelGAN) | `PixelDiscriminator` | 1×1 pixels | H×W×1 prediction map | Per-pixel classification, encourages color diversity |

**Sources:** [models/networks.py:163-203]()

---

### PatchGAN (NLayerDiscriminator)

The `NLayerDiscriminator` implements the PatchGAN architecture, which classifies whether N×N overlapping patches are real or fake rather than classifying the entire image.

#### PatchGAN Architecture Flow

```mermaid
flowchart TD
    Input["Input Image<br/>(input_nc channels)"]
    
    Layer0["Conv2d stride=2<br/>input_nc → ndf<br/>LeakyReLU(0.2)"]
    
    subgraph Progressive["Progressive Downsampling"]
        Layer1["Conv2d stride=2<br/>ndf → ndf×2<br/>norm + LeakyReLU"]
        Layer2["Conv2d stride=2<br/>ndf×2 → ndf×4<br/>norm + LeakyReLU"]
        LayerN["...<br/>(n_layers times)"]
    end
    
    LayerFinal["Conv2d stride=1<br/>ndf×mult → ndf×mult<br/>norm + LeakyReLU"]
    
    OutputLayer["Conv2d stride=1<br/>ndf×mult → 1"]
    
    Output["Prediction Map<br/>(1 channel, reduced spatial size)"]
    
    Input --> Layer0
    Layer0 --> Layer1 --> Layer2 --> LayerN
    LayerN --> LayerFinal
    LayerFinal --> OutputLayer
    OutputLayer --> Output
    
    Note["Default n_layers=3<br/>Receptive field = 70×70"]
```

**Key characteristics:**
- **Patch-based classification:** Each output value corresponds to a 70×70 region in the input
- **Strided convolutions:** Reduce spatial dimensions without pooling layers
- **LeakyReLU:** Activation function with negative slope 0.2
- **Final output:** H×W×1 prediction map (not reduced to single scalar)
- **Filter progression:** `ndf` → `ndf×2` → `ndf×4` → ... (up to `ndf×8`)

**Sources:** [models/networks.py:518-555]()

---

### PixelGAN (PixelDiscriminator)

The `PixelDiscriminator` uses 1×1 convolutions to classify each pixel independently, with no spatial downsampling.

#### PixelGAN Architecture

```mermaid
flowchart LR
    Input["Input Image<br/>(input_nc channels)"]
    
    Conv1["Conv2d kernel=1<br/>input_nc → ndf<br/>LeakyReLU(0.2)"]
    
    Conv2["Conv2d kernel=1<br/>ndf → ndf×2<br/>norm + LeakyReLU"]
    
    Conv3["Conv2d kernel=1<br/>ndf×2 → 1"]
    
    Output["Prediction Map<br/>(1 channel, same spatial size)"]
    
    Input --> Conv1 --> Conv2 --> Conv3 --> Output
    
    Note["Receptive field = 1×1<br/>No spatial downsampling"]
```

**Key characteristics:**
- **1×1 convolutions only:** No change in spatial dimensions
- **Per-pixel classification:** Each output pixel corresponds to a single input pixel
- **Shallow architecture:** Only 3 convolutional layers
- **Use case:** Encourages color diversity without spatial coherence constraints

**Sources:** [models/networks.py:558-588]()

---

## Loss Functions

### GANLoss Class

The `GANLoss` class provides a unified interface for multiple GAN objectives. It abstracts away label tensor creation and supports three loss modes.

#### GAN Loss Mode Selection

```mermaid
flowchart TD
    Init["GANLoss.__init__<br/>(gan_mode)"]
    
    Init --> Mode{gan_mode?}
    
    Mode -->|"'lsgan'"| LSGAN["self.loss = nn.MSELoss()<br/>Least Squares GAN"]
    Mode -->|"'vanilla'"| Vanilla["self.loss = nn.BCEWithLogitsLoss()<br/>Original GAN"]
    Mode -->|"'wgangp'"| WGAN["self.loss = None<br/>Wasserstein GAN-GP"]
    
    LSGAN --> Register["Register buffers:<br/>real_label=1.0<br/>fake_label=0.0"]
    Vanilla --> Register
    WGAN --> Register
    
    Register --> Call["__call__(prediction, target_is_real)"]
    
    Call --> Check{gan_mode?}
    
    Check -->|"'lsgan' or 'vanilla'"| Target["get_target_tensor()<br/>Create label tensor<br/>same size as prediction"]
    Check -->|"'wgangp'"| Direct["Direct computation:<br/>real: -prediction.mean()<br/>fake: prediction.mean()"]
    
    Target --> Compute["self.loss(prediction, target)"]
    Direct --> Return["Return loss"]
    Compute --> Return
```

#### Loss Computation Table

| Mode | Loss Function | Formula | Notes |
|------|--------------|---------|-------|
| `lsgan` | Mean Squared Error | `MSELoss(prediction, target)` | Stabilizes training, no saturation |
| `vanilla` | Binary Cross-Entropy | `BCEWithLogitsLoss(prediction, target)` | Original GAN formulation |
| `wgangp` | Wasserstein Distance | `-pred.mean()` (real), `pred.mean()` (fake) | Requires gradient penalty (see below) |

**Sources:** [models/networks.py:209-275]()

---

### Gradient Penalty (WGAN-GP)

The `cal_gradient_penalty()` function computes the gradient penalty term required for Wasserstein GAN with Gradient Penalty (WGAN-GP).

#### Gradient Penalty Computation Flow

```mermaid
flowchart TD
    Start["cal_gradient_penalty<br/>(netD, real_data, fake_data)"]
    
    Start --> Check{lambda_gp > 0?}
    Check -->|No| Return0["Return 0.0, None"]
    
    Check -->|Yes| InterpolateType{type?}
    
    InterpolateType -->|"'real'"| UseReal["interpolatesv = real_data"]
    InterpolateType -->|"'fake'"| UseFake["interpolatesv = fake_data"]
    InterpolateType -->|"'mixed'"| Mix["alpha ~ U(0,1)<br/>interpolatesv = alpha×real + (1-alpha)×fake"]
    
    UseReal --> Grad["interpolatesv.requires_grad_(True)"]
    UseFake --> Grad
    Mix --> Grad
    
    Grad --> Forward["disc_interpolates = netD(interpolatesv)"]
    Forward --> Compute["gradients = autograd.grad(<br/>outputs=disc_interpolates,<br/>inputs=interpolatesv,<br/>create_graph=True)"]
    
    Compute --> Flatten["gradients = gradients[0].view(batch, -1)"]
    Flatten --> Penalty["gradient_penalty = <br/>mean(((||gradients||_2 - constant)^2)) × lambda_gp"]
    
    Penalty --> ReturnGP["Return gradient_penalty, gradients"]
```

**Key parameters:**
- **type:** `'real'`, `'fake'`, or `'mixed'` (mixed is default, creates interpolation between real and fake)
- **constant:** Target gradient norm (default 1.0)
- **lambda_gp:** Weight for gradient penalty term (default 10.0)

**Purpose:** Enforces 1-Lipschitz constraint on discriminator to stabilize WGAN training.

**Sources:** [models/networks.py:278-310]()

---

## Normalization and Initialization

### Normalization Layer Selection

The `get_norm_layer()` function returns the appropriate normalization layer based on the configuration.

#### Normalization Options

| Type | Layer | Configuration | Use Case |
|------|-------|---------------|----------|
| `batch` | `nn.BatchNorm2d` | `affine=True, track_running_stats=True` | Standard training, batch statistics |
| `syncbatch` | `nn.SyncBatchNorm` | `affine=True, track_running_stats=True` | Distributed training, synchronized across GPUs |
| `instance` | `nn.InstanceNorm2d` | `affine=False, track_running_stats=False` | Style transfer, per-instance normalization |
| `none` | `Identity` | No normalization | When normalization not desired |

**Note:** Instance normalization is commonly used in image-to-image translation tasks because it normalizes each image independently, which is beneficial for style transfer.

**Sources:** [models/networks.py:18-40]()

---

### Weight Initialization Strategies

The `init_weights()` function applies one of four initialization strategies to network parameters.

#### Initialization Strategy Table

| Strategy | Method | Target Layers | Distribution | Notes |
|----------|--------|---------------|--------------|-------|
| `normal` | `init.normal_` | Conv, Linear | Normal(0, `init_gain`) | Default for pix2pix/CycleGAN papers |
| `xavier` | `init.xavier_normal_` | Conv, Linear | Xavier normal(`gain`) | Good for sigmoid/tanh activations |
| `kaiming` | `init.kaiming_normal_` | Conv, Linear | He normal(mode='fan_in') | Recommended for ReLU activations |
| `orthogonal` | `init.orthogonal_` | Conv, Linear | Orthogonal(`gain`) | Preserves gradient norms |

**Additional initialization rules:**
- **Bias terms:** Always initialized to 0.0
- **BatchNorm weights:** Initialized to Normal(1.0, `init_gain`)
- **BatchNorm biases:** Initialized to 0.0

**Default:** `init_type='normal'`, `init_gain=0.02`

**Sources:** [models/networks.py:74-107]()

---

### Learning Rate Schedulers

The `get_scheduler()` function creates learning rate schedulers for optimization.

#### Learning Rate Policy Comparison

| Policy | Scheduler | Configuration | Behavior |
|--------|-----------|---------------|----------|
| `linear` | `LambdaLR` | Custom lambda function | Constant for `n_epochs`, then linear decay to 0 over `n_epochs_decay` |
| `step` | `StepLR` | `step_size=lr_decay_iters, gamma=0.1` | Multiply LR by 0.1 every `lr_decay_iters` epochs |
| `plateau` | `ReduceLROnPlateau` | `factor=0.2, patience=5` | Reduce LR when metric plateaus |
| `cosine` | `CosineAnnealingLR` | `T_max=n_epochs` | Cosine annealing from initial LR to 0 |

**Linear policy formula:**
```python
lr_lambda = 1.0 - max(0, epoch + epoch_count - n_epochs) / float(n_epochs_decay + 1)
```

**Sources:** [models/networks.py:43-71]()

---

## Integration with Models

The following diagram shows how model classes interact with the networks module.

### Model-Network Integration

```mermaid
flowchart TD
    subgraph CycleGAN["CycleGANModel"]
        CG_Init["__init__()"]
        CG_Init --> CG_GA["self.netG_A = define_G(...)"]
        CG_Init --> CG_GB["self.netG_B = define_G(...)"]
        CG_Init --> CG_DA["self.netD_A = define_D(...)"]
        CG_Init --> CG_DB["self.netD_B = define_D(...)"]
        CG_Init --> CG_Loss["self.criterionGAN = GANLoss(...)"]
    end
    
    subgraph Pix2Pix["Pix2PixModel"]
        P2P_Init["__init__()"]
        P2P_Init --> P2P_G["self.netG = define_G(...)"]
        P2P_Init --> P2P_D["self.netD = define_D(...)"]
        P2P_Init --> P2P_Loss["self.criterionGAN = GANLoss(...)"]
    end
    
    subgraph Networks["models/networks.py"]
        DefG["define_G()"]
        DefD["define_D()"]
        GANLoss["GANLoss"]
        ResNet["ResnetGenerator"]
        UNet["UnetGenerator"]
        NLayer["NLayerDiscriminator"]
        Pixel["PixelDiscriminator"]
    end
    
    CG_GA --> DefG
    CG_GB --> DefG
    CG_DA --> DefD
    CG_DB --> DefD
    CG_Loss --> GANLoss
    
    P2P_G --> DefG
    P2P_D --> DefD
    P2P_Loss --> GANLoss
    
    DefG --> ResNet
    DefG --> UNet
    DefD --> NLayer
    DefD --> Pixel
```

**Sources:** [models/networks.py:132-203]()

---

## Common Configuration Examples

### Typical Generator Configurations

```python
# CycleGAN: ResNet with 9 blocks (for 256×256 images)
netG = define_G(
    input_nc=3, 
    output_nc=3, 
    ngf=64, 
    netG='resnet_9blocks',
    norm='instance',
    use_dropout=False,
    init_type='normal',
    init_gain=0.02
)

# Pix2Pix: U-Net with 8 downsampling layers (for 256×256 images)
netG = define_G(
    input_nc=3,
    output_nc=3,
    ngf=64,
    netG='unet_256',
    norm='batch',
    use_dropout=True,  # Dropout enabled for U-Net
    init_type='normal',
    init_gain=0.02
)
```

### Typical Discriminator Configurations

```python
# PatchGAN discriminator with 70×70 receptive field
netD = define_D(
    input_nc=3,
    ndf=64,
    netD='basic',  # n_layers=3
    norm='instance',
    init_type='normal',
    init_gain=0.02
)

# Deeper PatchGAN with 286×286 receptive field
netD = define_D(
    input_nc=3,
    ndf=64,
    netD='n_layers',
    n_layers_D=5,  # Custom depth
    norm='instance',
    init_type='normal',
    init_gain=0.02
)
```

**Sources:** [models/networks.py:132-203]()

---

## Summary

The `models/networks.py` module provides a comprehensive library of neural network architectures for image-to-image translation:

- **Factory pattern:** `define_G()` and `define_D()` create networks based on string identifiers
- **Generator options:** ResNet-based (9 or 6 blocks) and U-Net-based (128 or 256 resolution)
- **Discriminator options:** PatchGAN (configurable receptive field) and PixelGAN (1×1 receptive field)
- **Loss functions:** `GANLoss` supports vanilla, LSGAN, and WGAN-GP objectives
- **Initialization:** Multiple weight initialization strategies (normal, xavier, kaiming, orthogonal)
- **Normalization:** Supports batch, sync batch, instance, or no normalization
- **Learning rate:** Four scheduling policies (linear, step, plateau, cosine)

All models in the codebase ([CycleGAN](#3.2), [Pix2Pix](#3.3), [Test](#3.4), [Colorization](#3.5)) use these factory functions to instantiate their networks, ensuring consistent initialization and configuration across the entire system.

**Sources:** [models/networks.py:1-589]()

---

# Page: Network Definitions

# Network Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/networks.py](models/networks.py)

</details>



## Purpose and Scope

This document describes the [models/networks.py]() module, which provides factory functions and helper utilities for creating, initializing, and configuring neural network architectures used throughout the repository. This module serves as the foundational layer that all models depend on to instantiate their generators, discriminators, and associated components.

For detailed information about specific generator architectures (ResNet, U-Net), see [Generators](#4.2). For discriminator architectures (PatchGAN, PixelGAN), see [Discriminators](#4.3). For GAN loss implementations, see [Loss Functions](#4.4).

---

## Factory Function Architecture

The `networks.py` module implements a factory pattern that decouples model classes from specific network architectures. Models request networks by name, and the factory functions handle instantiation, initialization, and device placement.

**Factory Function Flow**

```mermaid
flowchart TD
    Model["BaseModel subclass<br/>(CycleGAN, Pix2Pix)"]
    
    Model -->|"define_G(netG='resnet_9blocks')"| DefG["define_G()"]
    Model -->|"define_D(netD='basic')"| DefD["define_D()"]
    
    DefG --> NormG["get_norm_layer(norm_type)"]
    DefD --> NormD["get_norm_layer(norm_type)"]
    
    NormG --> CreateG{Architecture?}
    CreateG -->|"resnet_9blocks"| ResNet9["ResnetGenerator<br/>n_blocks=9"]
    CreateG -->|"resnet_6blocks"| ResNet6["ResnetGenerator<br/>n_blocks=6"]
    CreateG -->|"unet_128"| UNet128["UnetGenerator<br/>num_downs=7"]
    CreateG -->|"unet_256"| UNet256["UnetGenerator<br/>num_downs=8"]
    
    NormD --> CreateD{Architecture?}
    CreateD -->|"basic"| NLayer3["NLayerDiscriminator<br/>n_layers=3"]
    CreateD -->|"n_layers"| NLayerN["NLayerDiscriminator<br/>n_layers=n_layers_D"]
    CreateD -->|"pixel"| Pixel["PixelDiscriminator<br/>1x1 patches"]
    
    ResNet9 --> InitNet["init_net()"]
    ResNet6 --> InitNet
    UNet128 --> InitNet
    UNet256 --> InitNet
    NLayer3 --> InitNet
    NLayerN --> InitNet
    Pixel --> InitNet
    
    InitNet --> Device["Device placement<br/>cuda:LOCAL_RANK"]
    InitNet --> InitWeights["init_weights()"]
    
    InitWeights --> Return["Return initialized<br/>network"]
```

Sources: [models/networks.py:132-203]()

### Generator Factory: `define_G()`

The `define_G()` function creates generator networks based on string identifiers. It accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_nc` | int | Number of input channels (3 for RGB, 1 for grayscale) |
| `output_nc` | int | Number of output channels |
| `ngf` | int | Number of filters in the last conv layer (controls capacity) |
| `netG` | str | Architecture name: `resnet_9blocks`, `resnet_6blocks`, `unet_128`, `unet_256` |
| `norm` | str | Normalization type: `batch`, `instance`, `syncbatch`, `none` |
| `use_dropout` | bool | Whether to use dropout layers |
| `init_type` | str | Weight initialization method |
| `init_gain` | float | Scaling factor for initialization |

The function follows this workflow:
1. Call `get_norm_layer()` to obtain the appropriate normalization layer
2. Instantiate the requested generator class
3. Return the uninitialized network (initialization happens later via `init_net()`)

Sources: [models/networks.py:132-160]()

### Discriminator Factory: `define_D()`

The `define_D()` function creates discriminator networks with similar architecture:

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_nc` | int | Number of input channels |
| `ndf` | int | Number of filters in the first conv layer |
| `netD` | str | Architecture name: `basic`, `n_layers`, `pixel` |
| `n_layers_D` | int | Number of conv layers (only used when `netD='n_layers'`) |
| `norm` | str | Normalization type |
| `init_type` | str | Weight initialization method |
| `init_gain` | float | Scaling factor for initialization |

**Key differences between discriminator types:**

- **`basic`**: 3-layer PatchGAN with 70×70 receptive field (default for pix2pix)
- **`n_layers`**: Configurable depth PatchGAN with custom `n_layers_D`
- **`pixel`**: 1×1 PixelGAN that classifies individual pixels

Sources: [models/networks.py:163-203]()

---

## Network Initialization System

The initialization system operates in two stages: device placement and weight initialization. This separation allows for flexible deployment across single-GPU, multi-GPU, and distributed training scenarios.

**Initialization Flow**

```mermaid
flowchart LR
    Net["Uninitialized<br/>Network"]
    
    Net --> InitNet["init_net()"]
    
    InitNet --> CheckCUDA{CUDA<br/>available?}
    
    CheckCUDA -->|Yes| CheckDDP{LOCAL_RANK<br/>env var?}
    CheckCUDA -->|No| CPU["Keep on CPU"]
    
    CheckDDP -->|Yes| DDPDevice["net.to(LOCAL_RANK)<br/>Distributed training"]
    CheckDDP -->|No| GPU0["net.to(0)<br/>Single GPU"]
    
    DDPDevice --> CallInit["init_weights(net, init_type, init_gain)"]
    GPU0 --> CallInit
    CPU --> CallInit
    
    CallInit --> Apply["net.apply(init_func)"]
    
    Apply --> CheckLayer{Layer type?}
    
    CheckLayer -->|"Conv or Linear"| InitMethod{init_type?}
    CheckLayer -->|"BatchNorm2d"| BatchNorm["Normal(1.0, gain)<br/>Constant(0.0) for bias"]
    CheckLayer -->|Other| Skip["Skip"]
    
    InitMethod -->|"normal"| Normal["normal_(weight, 0.0, gain)"]
    InitMethod -->|"xavier"| Xavier["xavier_normal_(weight, gain)"]
    InitMethod -->|"kaiming"| Kaiming["kaiming_normal_(weight, mode='fan_in')"]
    InitMethod -->|"orthogonal"| Ortho["orthogonal_(weight, gain)"]
    
    Normal --> BiasZero["constant_(bias, 0.0)"]
    Xavier --> BiasZero
    Kaiming --> BiasZero
    Ortho --> BiasZero
    BatchNorm --> Return
    BiasZero --> Return
    Skip --> Return
    
    Return["Return initialized<br/>network"]
```

Sources: [models/networks.py:74-129]()

### Weight Initialization Strategies

The `init_weights()` function applies one of four initialization strategies to convolutional and linear layers:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| **`normal`** | Gaussian N(0, `init_gain`) | Default in original pix2pix/CycleGAN papers |
| **`xavier`** | Xavier/Glorot normal initialization | Good for layers with tanh activation |
| **`kaiming`** | He initialization with fan_in mode | Good for ReLU activations |
| **`orthogonal`** | Orthogonal matrix initialization | Can improve gradient flow |

The initialization function uses `net.apply(init_func)` to recursively traverse all modules in the network, applying the initialization to layers that match specific criteria:
- **Conv/Linear layers**: Apply chosen initialization to weights, set bias to 0
- **BatchNorm2d layers**: Initialize weights to N(1.0, gain), bias to 0
- **Other layers**: Skip initialization

Sources: [models/networks.py:74-107]()

### Device Management and Distributed Training

The `init_net()` function handles device placement with automatic detection of distributed training environments:

```python
# Simplified logic from init_net()
if torch.cuda.is_available():
    if "LOCAL_RANK" in os.environ:
        local_rank = int(os.environ["LOCAL_RANK"])
        net.to(local_rank)  # Each process gets its own GPU
    else:
        net.to(0)  # Single GPU training
```

This design allows the same code to work in three scenarios:
1. **Single GPU**: Places network on `cuda:0`
2. **Multi-GPU (DDP)**: Places network on `cuda:LOCAL_RANK` (0, 1, 2, ...)
3. **CPU**: Network remains on CPU (when CUDA unavailable)

Sources: [models/networks.py:109-129]()

---

## Normalization Layer Configuration

The `get_norm_layer()` function returns a partially applied normalization layer constructor, allowing consistent configuration across the entire network.

**Normalization Layer Decision Tree**

```mermaid
flowchart TD
    Input["get_norm_layer(norm_type)"]
    
    Input --> Switch{norm_type?}
    
    Switch -->|"batch"| Batch["functools.partial(<br/>nn.BatchNorm2d,<br/>affine=True,<br/>track_running_stats=True)"]
    
    Switch -->|"syncbatch"| SyncBatch["functools.partial(<br/>nn.SyncBatchNorm,<br/>affine=True,<br/>track_running_stats=True)"]
    
    Switch -->|"instance"| Instance["functools.partial(<br/>nn.InstanceNorm2d,<br/>affine=False,<br/>track_running_stats=False)"]
    
    Switch -->|"none"| None["lambda: Identity()"]
    
    Batch --> Return["Return norm_layer<br/>function"]
    SyncBatch --> Return
    Instance --> Return
    None --> Return
```

Sources: [models/networks.py:18-40]()

### Normalization Type Characteristics

| Type | Learnable | Statistics | Use Case |
|------|-----------|------------|----------|
| **`batch`** | Yes (affine=True) | Track running stats | Standard training, large batches |
| **`syncbatch`** | Yes (affine=True) | Synchronized across GPUs | Distributed training with small per-GPU batches |
| **`instance`** | No (affine=False) | Per-instance normalization | Style transfer, CycleGAN (default) |
| **`none`** | N/A | No normalization | Returns `Identity()` pass-through |

**Why instance norm for CycleGAN?** Instance normalization normalizes each image independently, removing instance-specific contrast information. This allows the network to focus on structural/semantic content rather than being distracted by appearance statistics, making it well-suited for style transfer tasks.

Sources: [models/networks.py:18-40]()

---

## Learning Rate Scheduler Factory

The `get_scheduler()` function creates learning rate schedulers that control the training dynamics. This function is called by `BaseModel.setup()` after optimizer creation.

**Scheduler Types and Behavior**

```mermaid
flowchart TD
    Optimizer["Optimizer instance"]
    Options["TrainOptions<br/>opt.lr_policy"]
    
    Optimizer --> GetSched["get_scheduler(optimizer, opt)"]
    Options --> GetSched
    
    GetSched --> Switch{lr_policy?}
    
    Switch -->|"linear"| Linear["LambdaLR<br/>Linear decay after n_epochs"]
    Switch -->|"step"| Step["StepLR<br/>Decay by 0.1 every lr_decay_iters"]
    Switch -->|"plateau"| Plateau["ReduceLROnPlateau<br/>Adaptive based on loss"]
    Switch -->|"cosine"| Cosine["CosineAnnealingLR<br/>Smooth cosine decay"]
    
    Linear --> Formula["lr = base_lr * (1 - max(0, epoch - n_epochs) / n_epochs_decay)"]
    
    Formula --> Return["Return scheduler"]
    Step --> Return
    Plateau --> Return
    Cosine --> Return
```

Sources: [models/networks.py:43-71]()

### Linear Decay Schedule (Default)

The default `linear` policy implements a two-phase learning rate schedule:

1. **Constant phase**: Learning rate remains at `opt.lr` for first `opt.n_epochs` epochs
2. **Decay phase**: Linear decay to 0 over next `opt.n_epochs_decay` epochs

The lambda function implements this as:
```python
lr_multiplier = 1.0 - max(0, epoch + opt.epoch_count - opt.n_epochs) / float(opt.n_epochs_decay + 1)
```

For example, with `n_epochs=100` and `n_epochs_decay=100`:
- Epochs 0-99: lr = base_lr × 1.0
- Epochs 100-199: lr = base_lr × (1.0 - (epoch-100)/101)
- Epoch 199: lr ≈ base_lr × 0.01

Sources: [models/networks.py:56-62]()

---

## Integration with Model System

This diagram shows how model classes use the factory functions to construct their network components:

**Model-to-Networks Integration**

```mermaid
flowchart TB
    subgraph "Model Layer"
        CycleGAN["CycleGANModel.__init__()"]
        Pix2Pix["Pix2PixModel.__init__()"]
        ColorModel["ColorizationModel.__init__()"]
    end
    
    subgraph "Factory Functions [networks.py]"
        DefG["define_G()"]
        DefD["define_D()"]
        InitNet["init_net()"]
    end
    
    subgraph "Helper Functions [networks.py]"
        GetNorm["get_norm_layer()"]
        GetSched["get_scheduler()"]
        InitWeights["init_weights()"]
    end
    
    subgraph "Network Classes"
        ResNet["ResnetGenerator"]
        UNet["UnetGenerator"]
        NLayer["NLayerDiscriminator"]
        Pixel["PixelDiscriminator"]
    end
    
    CycleGAN -->|"netG_A = define_G(...)"| DefG
    CycleGAN -->|"netG_B = define_G(...)"| DefG
    CycleGAN -->|"netD_A = define_D(...)"| DefD
    CycleGAN -->|"netD_B = define_D(...)"| DefD
    
    Pix2Pix -->|"netG = define_G(...)"| DefG
    Pix2Pix -->|"netD = define_D(...)"| DefD
    
    ColorModel -->|"Inherits from Pix2Pix"| Pix2Pix
    
    DefG --> GetNorm
    DefD --> GetNorm
    
    DefG --> ResNet
    DefG --> UNet
    DefD --> NLayer
    DefD --> Pixel
    
    ResNet --> InitNet
    UNet --> InitNet
    NLayer --> InitNet
    Pixel --> InitNet
    
    InitNet --> InitWeights
    
    CycleGAN -->|"get_scheduler(optimizer_G, opt)"| GetSched
    CycleGAN -->|"get_scheduler(optimizer_D, opt)"| GetSched
```

Sources: [models/networks.py:132-203](), [models/cycle_gan_model.py]() (referenced), [models/pix2pix_model.py]() (referenced)

### Typical Usage Pattern in Models

Models follow a consistent pattern when creating networks:

```python
# From CycleGANModel (conceptual)
self.netG_A = networks.define_G(
    input_nc=opt.input_nc,
    output_nc=opt.output_nc, 
    ngf=opt.ngf,
    netG=opt.netG,
    norm=opt.norm,
    use_dropout=not opt.no_dropout,
    init_type=opt.init_type,
    init_gain=opt.init_gain
)
```

The factory functions handle:
1. Instantiating the correct architecture class
2. Passing through normalization configuration
3. Initializing weights with the specified strategy
4. Placing the network on the correct GPU device

This abstraction allows models to remain agnostic to architecture details while maintaining full configurability through command-line options.

Sources: [models/networks.py:132-160]()

---

## Helper Components

### Identity Module

The `Identity` class is a minimal `nn.Module` that passes its input through unchanged. It is used when `norm_type='none'` to maintain a consistent interface where all code paths expect a normalization layer.

```python
class Identity(nn.Module):
    def forward(self, x):
        return x
```

This allows generator/discriminator code to always call `norm_layer(...)` without needing conditional logic for the no-normalization case.

Sources: [models/networks.py:13-15]()

### Configuration Summary Table

The following table summarizes how common training configurations map to factory function parameters:

| Model Type | `netG` | `netD` | `norm` | `init_type` | `use_dropout` |
|------------|--------|--------|--------|-------------|---------------|
| CycleGAN | `resnet_9blocks` | `basic` | `instance` | `normal` | `False` |
| Pix2Pix | `unet_256` | `basic` | `batch` | `normal` | `False` |
| CycleGAN (small) | `resnet_6blocks` | `basic` | `instance` | `normal` | `False` |
| Colorization | `unet_256` | `basic` | `batch` | `normal` | `False` |

These defaults can be overridden via command-line options (see [Base Options](#2.1) and [Training Options](#2.2)).

Sources: [models/networks.py:132-203]()

---

# Page: Generators

# Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/networks.py](models/networks.py)

</details>



## Purpose and Overview

This document details the generator architectures implemented in the pytorch-CycleGAN-and-pix2pix codebase. Generators are the core components responsible for producing transformed images in both CycleGAN and pix2pix models. The codebase supports two main generator architectures: Resnet-based generators and U-Net-based generators. These architectures offer different trade-offs in terms of image quality, preservation of details, and computational requirements.

For information about discriminators that pair with these generators, see [Discriminators](#3.2).

Sources: [models/networks.py:316-466]()

## Generator Factory System

The codebase implements a factory pattern for creating generator networks through the `define_G` function. This function allows users to specify which generator architecture to use along with various configuration parameters.

```mermaid
flowchart TD
    subgraph "Generator Factory System"
        define_G["define_G()"]
        
        define_G --> |"netG='resnet_9blocks'"| resnet9["ResnetGenerator\n(9 blocks)"]
        define_G --> |"netG='resnet_6blocks'"| resnet6["ResnetGenerator\n(6 blocks)"]
        define_G --> |"netG='unet_128'"| unet128["UnetGenerator\n(128x128 images)"]
        define_G --> |"netG='unet_256'"| unet256["UnetGenerator\n(256x256 images)"]
        
        resnet9 --> init_net["init_net()"]
        resnet6 --> init_net
        unet128 --> init_net
        unet256 --> init_net
        
        init_net --> init_weights["init_weights()"]
    end
```

### Generator Factory Function

The `define_G` function creates and initializes a generator network based on the specified parameters:

```python
define_G(input_nc, output_nc, ngf, netG, norm='batch', use_dropout=False, init_type='normal', init_gain=0.02, gpu_ids=[])
```

Key parameters:
- `input_nc`: Number of input image channels
- `output_nc`: Number of output image channels 
- `ngf`: Number of filters in the last conv layer
- `netG`: Architecture type ('resnet_9blocks', 'resnet_6blocks', 'unet_128', 'unet_256')
- `norm`: Normalization type ('batch', 'instance', 'none')
- `use_dropout`: Whether to use dropout layers
- `init_type`: Weight initialization method

Sources: [models/networks.py:120-160]()

## ResNet Generator Architecture

The ResNet generator is implemented in the `ResnetGenerator` class and consists of:
1. Initial downsampling layers
2. Several residual blocks
3. Upsampling layers

```mermaid
flowchart TD
    subgraph "ResnetGenerator Architecture"
        input["Input Image"]
        initial["Initial Layer\n(ReflectionPad + Conv + Norm + ReLU)"]
        down["Downsampling\n(2 layers of Conv + Norm + ReLU)"]
        resblocks["Residual Blocks\n(6 or 9 blocks)"]
        up["Upsampling\n(2 layers of ConvTranspose + Norm + ReLU)"]
        final["Final Layer\n(ReflectionPad + Conv + Tanh)"]
        output["Output Image"]
        
        input --> initial
        initial --> down
        down --> resblocks
        resblocks --> up
        up --> final
        final --> output
    end
```

### ResNet Block Structure

Each residual block maintains the spatial dimensions and channel count while allowing information to flow through skip connections.

```mermaid
flowchart LR
    subgraph "ResnetBlock"
        x["Input"]
        pad1["Padding"]
        conv1["Conv (3x3)"]
        norm1["Norm"]
        relu["ReLU"]
        drop["Dropout\n(optional)"]
        pad2["Padding"]
        conv2["Conv (3x3)"]
        norm2["Norm"]
        add["+ (Add)"]
        out["Output"]
        
        x --> pad1
        pad1 --> conv1
        conv1 --> norm1
        norm1 --> relu
        relu --> drop
        drop --> pad2
        pad2 --> conv2
        conv2 --> norm2
        norm2 --> add
        x ---> add
        add --> out
    end
```

### ResNet Generator Implementation Details

The `ResnetGenerator` class is initialized with several parameters:
- `input_nc` and `output_nc`: Input and output channel counts
- `ngf`: Base filter count
- `n_blocks`: Number of residual blocks (6 or 9)
- `padding_type`: Type of padding ('reflect', 'replicate', 'zero')

The generator follows a structure of:
1. Initial 7x7 convolution with reflection padding
2. Two downsampling layers that increase feature dimensions
3. Multiple residual blocks for processing features
4. Two upsampling layers that decrease feature dimensions
5. Final 7x7 convolution to produce output image

Sources: [models/networks.py:316-374](), [models/networks.py:377-434]()

## U-Net Generator Architecture

The U-Net generator is implemented in the `UnetGenerator` class and follows an encoder-decoder architecture with skip connections:

```mermaid
flowchart TD
    subgraph "UnetGenerator Architecture"
        input["Input Image"]
        
        subgraph "Encoder (Downsampling Path)"
            down1["Down Layer 1"]
            down2["Down Layer 2"]
            down3["Down Layer 3"]
            downN["..."]
            downI["Innermost Layer"]
        end
        
        subgraph "Decoder (Upsampling Path)"
            upI["Up from Innermost"]
            upN["..."]
            up3["Up Layer 3"]
            up2["Up Layer 2"]
            up1["Up Layer 1 (Outermost)"]
        end
        
        output["Output Image"]
        
        input --> down1
        down1 --> down2
        down2 --> down3
        down3 --> downN
        downN --> downI
        
        downI --> upI
        upI --> upN
        upN --> up3
        up3 --> up2
        up2 --> up1
        
        down1 -.-> up1
        down2 -.-> up2
        down3 -.-> up3
        
        up1 --> output
    end
```

### U-Net Skip Connection Structure

The U-Net architecture is constructed using `UnetSkipConnectionBlock` modules that handle both the downsample and upsample paths with skip connections between corresponding layers.

```mermaid
flowchart LR
    subgraph "UnetSkipConnectionBlock"
        input["Input"]
        
        subgraph "Downsampling Path"
            down["Conv + LeakyReLU + Norm"]
        end
        
        subgraph "Nested Block"
            nest["Submodule\n(inner UnetBlock)"]
        end
        
        subgraph "Upsampling Path"
            up["ConvTranspose + ReLU + Norm"]
        end
        
        concat["Concatenate"]
        output["Output"]
        
        input --> down
        down --> nest
        nest --> up
        input ---> concat
        up --> concat
        concat --> output
    end
```

### U-Net Generator Implementation Details

The `UnetGenerator` class is initialized with:
- `input_nc` and `output_nc`: Input and output channel counts
- `num_downs`: Number of downsampling operations (determines network depth)
- `ngf`: Base filter count
- `use_dropout`: Whether to use dropout in the middle layers

The U-Net is recursively constructed from innermost to outermost layers:
1. Innermost layer: Simple encoder-decoder without skip connection
2. Middle layers: Skip connections with optional dropout
3. Outer layers: Gradually reduce filter counts
4. Outermost layer: Special handling to produce final output

Key characteristics:
- Each downsampling step: Conv(4x4, stride=2) → LeakyReLU → Norm
- Each upsampling step: ConvTranspose(4x4, stride=2) → ReLU → Norm
- Skip connections via channel-wise concatenation

Sources: [models/networks.py:437-466](), [models/networks.py:469-536]()

## Generator Selection Guide

When to use each generator architecture:

| Generator Type | Best For | Image Size | Use Case Examples |
|----------------|----------|------------|-------------------|
| resnet_9blocks | Style transfer, colorization | 256x256 or larger | CycleGAN tasks |
| resnet_6blocks | Style transfer with fewer parameters | Smaller images | Lightweight applications |
| unet_256 | Edge-to-image, paired translation | 256x256 | pix2pix with structure preservation |
| unet_128 | Edge-to-image, paired translation | 128x128 | Faster pix2pix applications |

The U-Net architecture is generally preferred for tasks requiring fine detail preservation due to its skip connections, while ResNet generators are better for style transfer tasks that require global context.

Sources: [models/networks.py:120-160]()

## Initialization and GPU Support

All generators are initialized through the `init_net` function, which:
1. Transfers the network to the specified GPU(s)
2. Enables multi-GPU support through `DataParallel` if multiple GPUs are available
3. Initializes weights using the specified initialization method

Available initialization methods:
- 'normal': Normal distribution
- 'xavier': Xavier/Glorot initialization
- 'kaiming': Kaiming/He initialization
- 'orthogonal': Orthogonal initialization

Sources: [models/networks.py:68-117]()

---

# Page: Discriminators

# Discriminators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/networks.py](models/networks.py)

</details>



This document explains the discriminator architectures implemented in [models/networks.py](). Discriminators are adversarial critics that distinguish real images from generated ones during GAN training. See page 4.2 for generator architectures.

## 1. Overview

The codebase implements two discriminator types via the `define_D()` factory function:

| Discriminator Class | Architecture Key | Receptive Field | Primary Use Case |
|---------------------|------------------|-----------------|------------------|
| `NLayerDiscriminator` | `'basic'` or `'n_layers'` | 70×70 patches (default) | PatchGAN for texture and local structure |
| `PixelDiscriminator` | `'pixel'` | 1×1 per pixel | Per-pixel classification for color diversity |

Both discriminators use LeakyReLU(0.2) activations and output raw logits (no sigmoid) since loss computation is handled by the `GANLoss` class (see page 4.4).

Sources: [models/networks.py:163-203](), [models/networks.py:518-556](), [models/networks.py:558-588]()
</thinking>

<old_str>
## 4. PixelDiscriminator

The `PixelDiscriminator` class at [models/networks.py:558-588]() uses 1×1 convolutions exclusively, resulting in a 1×1 receptive field. Each output pixel classifies only the corresponding input pixel.

**Diagram: PixelDiscriminator Architecture**
```mermaid
graph LR
    Input["input<br/>(input_nc × H × W)"]
    
    Input --> L1["Conv2d(input_nc, ndf, 1)<br/>LeakyReLU(0.2)<br/>(ndf × H × W)"]
    
    L1 --> L2["Conv2d(ndf, ndf*2, 1)<br/>norm_layer(ndf*2)<br/>LeakyReLU(0.2)<br/>(ndf*2 × H × W)"]
    
    L2 --> L3["Conv2d(ndf*2, 1, 1)<br/>(1 × H × W)"]
```

### Layer Configuration

The network is defined at [models/networks.py:575-582]():

```python
self.net = [
    nn.Conv2d(input_nc, ndf, kernel_size=1, stride=1, padding=0),
    nn.LeakyReLU(0.2, True),
    nn.Conv2d(ndf, ndf * 2, kernel_size=1, stride=1, padding=0, bias=use_bias),
    norm_layer(ndf * 2),
    nn.LeakyReLU(0.2, True),
    nn.Conv2d(ndf * 2, 1, kernel_size=1, stride=1, padding=0, bias=use_bias),
]
```

This architecture:
- Maintains spatial dimensions (H×W) throughout
- Encourages color diversity without affecting spatial structure
- Has significantly fewer parameters than `NLayerDiscriminator`
- Is rarely used in practice (PatchGAN is preferred for most tasks)

Sources: [models/networks.py:558-588](), [models/networks.py:575-582]()
</thinking>

<old_str>
## 3. Creating and Configuring Discriminators

Discriminators are created using the `define_D` factory function, which provides a flexible way to instantiate different architectures with various configurations:

```mermaid
flowchart TD
    defineD["define_D()"] --> params["Parameters:\n- input_nc: input channels\n- ndf: number of filters\n- netD: architecture type\n- n_layers_D: depth\n- norm: normalization type\n- init_type: weight initialization\n- init_gain: initialization gain\n- gpu_ids: GPU device IDs"]
    
    params --> discType{"Discriminator Type"}
    discType -->|"netD='basic'"| basic["NLayerDiscriminator\n(n_layers=3)"]
    discType -->|"netD='n_layers'"| nlayers["NLayerDiscriminator\n(n_layers=n_layers_D)"]
    discType -->|"netD='pixel'"| pixel["PixelDiscriminator"]
    
    basic --> initNet["init_net()"]
    nlayers --> initNet
    pixel --> initNet
    
    initNet --> weightInit["Weight Initialization:\n- normal\n- xavier\n- kaiming\n- orthogonal"]
    
    initNet --> returnDisc["Return Initialized\nDiscriminator"]
```

Key configuration options:

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `netD` | Discriminator architecture | 'basic' | 'basic', 'n_layers', 'pixel' |
| `n_layers_D` | Number of layers in NLayerDiscriminator | 3 | Any integer (effective when netD='n_layers') |
| `norm` | Normalization type | 'batch' | 'batch', 'instance', 'none' |
| `init_type` | Weight initialization method | 'normal' | 'normal', 'xavier', 'kaiming', 'orthogonal' |
| `input_nc` | Number of input channels | - | Depends on image format (e.g., 3 for RGB) |
| `ndf` | Number of filters in first conv layer | 64 | Any integer (higher = more capacity) |

Sources: [models/networks.py:163-204](), [models/networks.py:68-99]()
</thinking>

<new_str>
## 5. Configuration Parameters

The `define_D()` function accepts the following parameters:

| Parameter | Type | Purpose | Typical Values |
|-----------|------|---------|----------------|
| `input_nc` | int | Input image channels | 3 (RGB), 6 (concat images) |
| `ndf` | int | Filters in first conv layer | 64 (default) |
| `netD` | str | Architecture selector | `'basic'`, `'n_layers'`, `'pixel'` |
| `n_layers_D` | int | Depth (for `'n_layers'` mode) | 3 (default) |
| `norm` | str | Normalization layer type | `'batch'`, `'instance'`, `'none'` |
| `init_type` | str | Weight initialization | `'normal'`, `'xavier'`, `'kaiming'`, `'orthogonal'` |
| `init_gain` | float | Initialization scaling | 0.02 (default) |

### Normalization Layer Selection

The `get_norm_layer()` function at [models/networks.py:18-40]() returns:

- `'batch'`: `nn.BatchNorm2d(affine=True, track_running_stats=True)`
- `'syncbatch'`: `nn.SyncBatchNorm` for distributed training
- `'instance'`: `nn.InstanceNorm2d(affine=False, track_running_stats=False)`
- `'none'`: `Identity()` module (no normalization)

Instance normalization is preferred for image translation tasks since it normalizes per-sample rather than across batches.

### Weight Initialization

The `init_weights()` function at [models/networks.py:74-106]() initializes Conv2d and Linear layers:

- `'normal'`: `init.normal_(weight, 0.0, init_gain)`
- `'xavier'`: `init.xavier_normal_(weight, gain=init_gain)`
- `'kaiming'`: `init.kaiming_normal_(weight, a=0, mode='fan_in')`
- `'orthogonal'`: `init.orthogonal_(weight, gain=init_gain)`

All biases are initialized to 0.0, and BatchNorm weights are initialized with `normal_(1.0, init_gain)`.

Sources: [models/networks.py:163-203](), [models/networks.py:18-40](), [models/networks.py:74-106](), [models/networks.py:109-129]()
</thinking>

<old_str>
## 4. Role in GAN Training

Discriminators play a crucial role in the adversarial training process of both CycleGAN and Pix2Pix models:

```mermaid
flowchart TD
    subgraph "Discriminator Training Flow"
        realImage["Real Image"] --> netD["Discriminator\n(NLayerDiscriminator or\nPixelDiscriminator)"]
        fakeImage["Generated Image\n(from Generator)"] --> netD
        netD --> realPred["Real Prediction"]
        netD --> fakePred["Fake Prediction"]
        realPred --> lossD["Discriminator Loss\n(GANLoss)"]
        fakePred --> lossD
        lossD --> backwardD["backward_D()\nUpdate Discriminator"]
    end
    
    subgraph "Model Usage"
        cycleGAN["CycleGANModel"] -->|"Uses"| discA["netD_A\n(Domain A Discriminator)"]
        cycleGAN -->|"Uses"| discB["netD_B\n(Domain B Discriminator)"]
        pix2pix["Pix2PixModel"] -->|"Uses"| disc["netD\n(Single Discriminator)"]
    end
```

Key implementation details:

1. **CycleGAN** uses two discriminators:
   - `netD_A`: Discriminates between real B and fake B (generated from A)
   - `netD_B`: Discriminates between real A and fake A (generated from B)

2. **Pix2Pix** uses a single discriminator:
   - `netD`: Discriminates between real target images and generated target images

3. **Training procedure**:
   - Discriminators are updated to maximize the likelihood of correctly classifying real and fake images
   - An optional buffer of previously generated images (`ImagePool`) may be used to stabilize training
   - The loss function is typically LSGAN (MSELoss) or vanilla GAN (BCEWithLogitsLoss)

Sources: [models/networks.py:210-276]()
</thinking>

<new_str>
## 6. Usage in Model Classes

**Diagram: Discriminator Usage in GAN Models**
```mermaid
graph TB
    subgraph CycleGANModel["CycleGANModel (cycle_gan_model.py)"]
        netD_A["netD_A = define_D(...)<br/>Discriminates domain A<br/>(real_A vs fake_A)"]
        netD_B["netD_B = define_D(...)<br/>Discriminates domain B<br/>(real_B vs fake_B)"]
        
        backward_D_A["backward_D_A()<br/>Compute loss_D_A"]
        backward_D_B["backward_D_B()<br/>Compute loss_D_B"]
    end
    
    subgraph Pix2PixModel["Pix2PixModel (pix2pix_model.py)"]
        netD["netD = define_D(...)<br/>Discriminates target domain<br/>(real_B vs fake_B)"]
        
        backward_D["backward_D()<br/>Compute loss_D"]
    end
    
    subgraph ImagePool["ImagePool (image_pool.py)"]
        pool["Buffer of fake images<br/>Returns historical fakes<br/>50% of the time"]
    end
    
    backward_D_A --> pool
    backward_D_B --> pool
    backward_D --> pool
```

### CycleGAN Discriminators

CycleGAN uses two discriminators created in `__init__()`:

- `self.netD_A`: Classifies domain A images (distinguishes `real_A` from `fake_A = G_B(real_B)`)
- `self.netD_B`: Classifies domain B images (distinguishes `real_B` from `fake_B = G_A(real_A)`)

Training updates occur in `backward_D_A()` and `backward_D_B()` methods, which compute discriminator losses using the `GANLoss` criterion.

### Pix2Pix Discriminator

Pix2Pix uses a single discriminator:

- `self.netD`: Classifies target domain images (distinguishes `real_B` from `fake_B = G(real_A)`)

For conditional GANs, the discriminator input is often the concatenation of source and target images, resulting in `input_nc = 6` for RGB image pairs.

### ImagePool Integration

Both models optionally use `ImagePool` (see page 8.2) which stores previously generated images. The discriminator sees a mix of current and historical fakes, preventing mode collapse. The pool returns historical images 50% of the time.

Sources: [models/cycle_gan_model.py](), [models/pix2pix_model.py](), [util/image_pool.py]()
</thinking>

<old_str>
## 5. PatchGAN Design Considerations

The PatchGAN architecture offers several advantages for image-to-image translation:

| Feature | Description | Benefit |
|---------|-------------|---------|
| Patch-based | Classifies local image patches instead of whole images | Requires fewer parameters, can work on any size image |
| Fully convolutional | No fully connected layers | Preserves spatial information, handles arbitrary-sized images |
| Smaller receptive field | 70×70 patches in default configuration | Captures local structures and textures well |
| Markovian assumption | Models images as a Markov random field | Focuses on local relationships, which is sufficient for many textures |

The effective receptive field size can be adjusted by changing the number of layers (`n_layers_D` parameter), allowing for a trade-off between:
- Smaller patches: Better at capturing local textures and details
- Larger patches: Better at capturing global structure and consistency

Sources: [models/networks.py:539-584]()
</thinking>

<new_str>
## 7. PatchGAN Design Rationale

The PatchGAN design is based on the observation that high-frequency correctness (textures, edges) is often more important than low-frequency correctness (global structure) for image synthesis.

### Receptive Field Calculation

For `NLayerDiscriminator` with `n_layers=3`:

| Layer | Operation | Receptive Field |
|-------|-----------|-----------------|
| Input | - | 1×1 |
| Layer 0 | Conv 4×4, stride 2 | 4×4 |
| Layer 1 | Conv 4×4, stride 2 | 10×10 |
| Layer 2 | Conv 4×4, stride 2 | 22×22 |
| Layer 3 | Conv 4×4, stride 1 | 34×34 |
| Output | Conv 4×4, stride 1 | 70×70 |

Each output element has a 70×70 receptive field in the input image.

### Advantages

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| Fully convolutional | No `nn.Linear` layers | Works on arbitrary input sizes |
| Local classification | Grid of predictions | Fewer parameters than full-image discriminator |
| Markov assumption | Independent patches | Sufficient for texture discrimination |
| Multi-scale option | Adjust `n_layers_D` | Trade-off between local/global discrimination |

Increasing `n_layers_D` enlarges the receptive field:
- `n_layers=2`: ~34×34 receptive field (more local)
- `n_layers=3`: ~70×70 receptive field (default)
- `n_layers=4`: ~142×142 receptive field (more global)

The PatchGAN is described in the original pix2pix paper as being effective for texture/style discrimination while using fewer parameters than traditional discriminators.

Sources: [models/networks.py:518-556](), [models/networks.py:178-182]()
</thinking>

<old_str>
## 6. Implementation Details

The discriminators in this codebase have some noteworthy implementation details:

1. **No sigmoid at the output**: The discriminators do not apply a sigmoid activation at the output layer. This is because:
   - For LSGAN ('lsgan' mode), raw outputs are used with MSELoss
   - For vanilla GAN ('vanilla' mode), sigmoid is applied within BCEWithLogitsLoss
   - For WGAN-GP ('wgangp' mode), raw outputs are used for the Wasserstein distance

2. **LeakyReLU activation**: All discriminators use LeakyReLU with a negative slope of 0.2, which is common in GAN discriminators to prevent dying ReLU problems.

3. **Normalization options**:
   - BatchNorm: Normalizes across the batch dimension, typically used for better training stability
   - InstanceNorm: Normalizes each sample independently, often preferred for style transfer tasks
   - No normalization: Can be used when batch size is very small or for specific effects

4. **Weight initialization**: Several initialization methods are available (normal, xavier, kaiming, orthogonal) to help stabilize training depending on the specific task.

Sources: [models/networks.py:210-276](), [models/networks.py:539-584](), [models/networks.py:587-616]()
</thinking>

<new_str>
## 8. Implementation Details

### No Output Sigmoid

Discriminators output raw logits without sigmoid activation. The `GANLoss` class (see page 4.4) at [models/networks.py:209-276]() handles different GAN objectives:

| GAN Mode | Discriminator Output | Loss Function |
|----------|---------------------|---------------|
| `'vanilla'` | Raw logits | `nn.BCEWithLogitsLoss()` (includes sigmoid) |
| `'lsgan'` | Raw logits | `nn.MSELoss()` on logits |
| `'wgangp'` | Raw logits | Wasserstein distance (no sigmoid needed) |

This design avoids redundant sigmoid operations and allows flexibility in loss computation.

### Activation Functions

Both discriminators use LeakyReLU(0.2) throughout:

```python
nn.LeakyReLU(0.2, True)  # negative_slope=0.2, inplace=True
```

The negative slope of 0.2 is a common GAN practice that allows small gradients for negative inputs, preventing "dying ReLU" issues where neurons become permanently inactive.

### Bias Usage

The `use_bias` parameter depends on the normalization layer:

```python
if type(norm_layer) == functools.partial:
    use_bias = norm_layer.func == nn.InstanceNorm2d
else:
    use_bias = norm_layer == nn.InstanceNorm2d
```

At [models/networks.py:531-534](), bias is enabled when using InstanceNorm (which doesn't have learnable affine parameters) and disabled for BatchNorm (which does).

### First Layer Special Case

The first convolutional layer at [models/networks.py:538]() has no normalization:

```python
sequence = [nn.Conv2d(input_nc, ndf, kernel_size=kw, stride=2, padding=padw), 
            nn.LeakyReLU(0.2, True)]
```

This follows the practice that normalization on the first layer can harm feature learning from raw pixel values.

Sources: [models/networks.py:209-276](), [models/networks.py:518-556](), [models/networks.py:531-538]()
</thinking>

<old_str>
## 7. Usage Example

Discriminators are typically not instantiated directly but are created through model classes. Here's how they're configured in practice:

```
# In options/base_options.py:
parser.add_argument('--netD', type=str, default='basic', help='specify discriminator architecture [basic | n_layers | pixel]')
parser.add_argument('--n_layers_D', type=int, default=3, help='only used if netD==n_layers')
parser.add_argument('--ndf', type=int, default=64, help='# of discrim filters in the first conv layer')
parser.add_argument('--norm', type=str, default='instance', help='instance normalization or batch normalization [instance | batch | none]')
```

These options are passed to the model creation, which then uses `define_D` to instantiate the appropriate discriminator.

Sources: [models/networks.py:163-204]()
</thinking>

<new_str>
## 9. Command-Line Configuration

Discriminators are configured via command-line arguments defined in `BaseOptions`:

```python
# From options/base_options.py
parser.add_argument('--netD', type=str, default='basic', 
                    help='specify discriminator architecture [basic | n_layers | pixel]')
parser.add_argument('--n_layers_D', type=int, default=3, 
                    help='only used if netD==n_layers')
parser.add_argument('--ndf', type=int, default=64, 
                    help='# of discrim filters in the first conv layer')
parser.add_argument('--norm', type=str, default='instance', 
                    help='instance normalization or batch normalization [instance | batch | none]')
parser.add_argument('--init_type', type=str, default='normal', 
                    help='network initialization [normal | xavier | kaiming | orthogonal]')
parser.add_argument('--init_gain', type=float, default=0.02, 
                    help='scaling factor for normal, xavier and orthogonal')
```

### Example Training Commands

Standard PatchGAN discriminator (70×70 receptive field):
```bash
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra_cyclegan --model cycle_gan
```

Custom depth PatchGAN (larger receptive field):
```bash
python train.py --dataroot ./datasets/maps --name maps_pix2pix --model pix2pix \
  --netD n_layers --n_layers_D 4
```

PixelGAN discriminator:
```bash
python train.py --dataroot ./datasets/facades --name facades_pixel --model pix2pix \
  --netD pixel
```

The parsed options are passed to model constructors, which call `define_D()` to instantiate discriminators with the specified configuration.

Sources: [options/base_options.py](), [models/networks.py:163-203]()
</old_str>
<new_str>
## 2. Discriminator Factory Function

**Diagram: `define_D()` Factory Pattern**
```mermaid
graph TD
    defineD["define_D(input_nc, ndf, netD,<br/>n_layers_D, norm, init_type, init_gain)"]
    
    defineD --> check{"netD parameter"}
    
    check -->|"'basic'"| basic["NLayerDiscriminator<br/>(input_nc, ndf, n_layers=3, norm_layer)"]
    check -->|"'n_layers'"| nlayers["NLayerDiscriminator<br/>(input_nc, ndf, n_layers=n_layers_D, norm_layer)"]
    check -->|"'pixel'"| pixel["PixelDiscriminator<br/>(input_nc, ndf, norm_layer)"]
    
    basic --> init["init_net(net, init_type, init_gain)"]
    nlayers --> init
    pixel --> init
    
    init --> device["Move to GPU<br/>init_weights()"]
    device --> return["Return initialized<br/>discriminator"]
```

The `define_D()` function at [models/networks.py:163-203]() creates discriminators with automatic GPU placement and weight initialization. The `netD` parameter selects the architecture:

- `'basic'`: Standard 3-layer PatchGAN (70×70 receptive field)
- `'n_layers'`: Configurable depth PatchGAN with `n_layers_D` parameter
- `'pixel'`: 1×1 PixelGAN discriminator

Sources: [models/networks.py:163-203](), [models/networks.py:109-129]()
</thinking>

<old_str>
### 2.1 PatchGAN Discriminator (NLayerDiscriminator)

The PatchGAN discriminator is the default architecture that classifies whether overlapping image patches are real or fake. Instead of outputting a single scalar value for the entire image, it produces a grid of predictions, where each value corresponds to the authenticity of a specific patch.

```mermaid
flowchart TD
    subgraph "NLayerDiscriminator Architecture"
        Input["Input Image\n(C × H × W)"] --> Conv1["Conv + LeakyReLU\n(ndf × H/2 × W/2)"]
        Conv1 --> Layer1["Layer 1\nConv + Norm + LeakyReLU\n(ndf*2 × H/4 × W/4)"]
        Layer1 --> Layer2["Layer 2\nConv + Norm + LeakyReLU\n(ndf*4 × H/8 × W/8)"]
        Layer2 --> Layer3["Conv + Norm + LeakyReLU\n(ndf*8 × H/8 × W/8)"]
        Layer3 --> LastConv["Final Conv\n(1 × H/8-3 × W/8-3)"]
    end
```

Key characteristics:
- Default configuration is 3 layers (n_layers=3)
- Uses 4×4 convolutions with stride 2 for downsampling
- Uses LeakyReLU with 0.2 negative slope
- Applies normalization (BatchNorm or InstanceNorm) after convolutional layers
- The receptive field is 70×70 pixels with the default configuration
- Final output is a grid of predictions, one per patch

Sources: [models/networks.py:539-584]()
</thinking>

<old_str>
### 2.1 PatchGAN Discriminator (NLayerDiscriminator)

The PatchGAN discriminator is the default architecture that classifies whether overlapping image patches are real or fake. Instead of outputting a single scalar value for the entire image, it produces a grid of predictions, where each value corresponds to the authenticity of a specific patch.

```mermaid
flowchart TD
    subgraph "NLayerDiscriminator Architecture"
        Input["Input Image\n(C × H × W)"] --> Conv1["Conv + LeakyReLU\n(ndf × H/2 × W/2)"]
        Conv1 --> Layer1["Layer 1\nConv + Norm + LeakyReLU\n(ndf*2 × H/4 × W/4)"]
        Layer1 --> Layer2["Layer 2\nConv + Norm + LeakyReLU\n(ndf*4 × H/8 × W/8)"]
        Layer2 --> Layer3["Conv + Norm + LeakyReLU\n(ndf*8 × H/8 × W/8)"]
        Layer3 --> LastConv["Final Conv\n(1 × H/8-3 × W/8-3)"]
    end
```

Key characteristics:
- Default configuration is 3 layers (n_layers=3)
- Uses 4×4 convolutions with stride 2 for downsampling
- Uses LeakyReLU with 0.2 negative slope
- Applies normalization (BatchNorm or InstanceNorm) after convolutional layers
- The receptive field is 70×70 pixels with the default configuration
- Final output is a grid of predictions, one per patch

Sources: [models/networks.py:539-584]()
</thinking>

<old_str>
### 2.1 PatchGAN Discriminator (NLayerDiscriminator)

The PatchGAN discriminator is the default architecture that classifies whether overlapping image patches are real or fake. Instead of outputting a single scalar value for the entire image, it produces a grid of predictions, where each value corresponds to the authenticity of a specific patch.

```mermaid
flowchart TD
    subgraph "NLayerDiscriminator Architecture"
        Input["Input Image\n(C × H × W)"] --> Conv1["Conv + LeakyReLU\n(ndf × H/2 × W/2)"]
        Conv1 --> Layer1["Layer 1\nConv + Norm + LeakyReLU\n(ndf*2 × H/4 × W/4)"]
        Layer1 --> Layer2["Layer 2\nConv + Norm + LeakyReLU\n(ndf*4 × H/8 × W/8)"]
        Layer2 --> Layer3["Conv + Norm + LeakyReLU\n(ndf*8 × H/8 × W/8)"]
        Layer3 --> LastConv["Final Conv\n(1 × H/8-3 × W/8-3)"]
    end
```

Key characteristics:
- Default configuration is 3 layers (n_layers=3)
- Uses 4×4 convolutions with stride 2 for downsampling
- Uses LeakyReLU with 0.2 negative slope
- Applies normalization (BatchNorm or InstanceNorm) after convolutional layers
- The receptive field is 70×70 pixels with the default configuration
- Final output is a grid of predictions, one per patch

Sources: [models/networks.py:539-584]()
</thinking>

<old_str>
### 2.1 PatchGAN Discriminator (NLayerDiscriminator)

The PatchGAN discriminator is the default architecture that classifies whether overlapping image patches are real or fake. Instead of outputting a single scalar value for the entire image, it produces a grid of predictions, where each value corresponds to the authenticity of a specific patch.

```mermaid
flowchart TD
    subgraph "NLayerDiscriminator Architecture"
        Input["Input Image\n(C × H × W)"] --> Conv1["Conv + LeakyReLU\n(ndf × H/2 × W/2)"]
        Conv1 --> Layer1["Layer 1\nConv + Norm + LeakyReLU\n(ndf*2 × H/4 × W/4)"]
        Layer1 --> Layer2["Layer 2\nConv + Norm + LeakyReLU\n(ndf*4 × H/8 × W/8)"]
        Layer2 --> Layer3["Conv + Norm + LeakyReLU\n(ndf*8 × H/8 × W/8)"]
        Layer3 --> LastConv["Final Conv\n(1 × H/8-3 × W/8-3)"]
    end
```

Key characteristics:
- Default configuration is 3 layers (n_layers=3)
- Uses 4×4 convolutions with stride 2 for downsampling
- Uses LeakyReLU with 0.2 negative slope
- Applies normalization (BatchNorm or InstanceNorm) after convolutional layers
- The receptive field is 70×70 pixels with the default configuration
- Final output is a grid of predictions, one per patch

Sources: [models/networks.py:539-584]()
</thinking>

<new_str>
## 3. NLayerDiscriminator (PatchGAN)

The `NLayerDiscriminator` class at [models/networks.py:518-556]() implements the PatchGAN architecture. It outputs a grid of predictions rather than a single scalar, with each element classifying the authenticity of a local patch.

**Diagram: NLayerDiscriminator Architecture (n_layers=3)**
```mermaid
graph LR
    Input["input<br/>(input_nc × H × W)"]
    
    Input --> C0["Conv2d(input_nc, ndf, 4, stride=2)<br/>LeakyReLU(0.2)<br/>(ndf × H/2 × W/2)"]
    
    C0 --> C1["Conv2d(ndf, ndf*2, 4, stride=2)<br/>norm_layer(ndf*2)<br/>LeakyReLU(0.2)<br/>(ndf*2 × H/4 × W/4)"]
    
    C1 --> C2["Conv2d(ndf*2, ndf*4, 4, stride=2)<br/>norm_layer(ndf*4)<br/>LeakyReLU(0.2)<br/>(ndf*4 × H/8 × W/8)"]
    
    C2 --> C3["Conv2d(ndf*4, ndf*8, 4, stride=1)<br/>norm_layer(ndf*8)<br/>LeakyReLU(0.2)<br/>(ndf*8 × H/8 × W/8)"]
    
    C3 --> Out["Conv2d(ndf*8, 1, 4, stride=1)<br/>(1 × (H/8-3) × (W/8-3))"]
```

### Architecture Parameters

| Layer | Kernel | Stride | Padding | Output Channels | Notes |
|-------|--------|--------|---------|-----------------|-------|
| Initial | 4×4 | 2 | 1 | `ndf` | No normalization, first layer |
| Layer 1 to n-1 | 4×4 | 2 | 1 | `ndf * min(2^n, 8)` | With normalization |
| Layer n | 4×4 | 1 | 1 | `ndf * min(2^n_layers, 8)` | Stride 1, maintains resolution |
| Output | 4×4 | 1 | 1 | 1 | Single-channel prediction map |

Key implementation details from [models/networks.py:521-556]():
- All convolutions use 4×4 kernels with padding=1
- First layer downsamples without normalization: `nn.Conv2d(input_nc, ndf, kernel_size=4, stride=2, padding=1)`
- Middle layers double filters up to max of `ndf*8`: `nf_mult = min(2**n, 8)`
- Final two layers use stride=1 to refine without downsampling
- Filter count controlled by loop at [models/networks.py:541-544]()

The 70×70 receptive field for `n_layers=3` means each output element sees a 70×70 region of the input.

Sources: [models/networks.py:518-556](), [models/networks.py:536-550]()

## 2. Discriminator Architectures

The codebase implements two discriminator types, both accessible through a factory function:

```mermaid
classDiagram
    class define_D {
        +Creates discriminator instances
        +Configures architecture type
        +Handles initialization
    }
    
    class NLayerDiscriminator {
        +input_nc: channels in input images
        +ndf: filters in first conv layer
        +n_layers: number of conv layers
        +norm_layer: normalization layer
        +forward(): Classification output
    }
    
    class PixelDiscriminator {
        +input_nc: channels in input images 
        +ndf: filters in first conv layer
        +norm_layer: normalization layer
        +forward(): Classification output
    }
    
    define_D --> NLayerDiscriminator: "Creates when netD='basic' or 'n_layers'"
    define_D --> PixelDiscriminator: "Creates when netD='pixel'"
```

Sources: [models/networks.py:163-204]()

### 2.1 PatchGAN Discriminator (NLayerDiscriminator)

The PatchGAN discriminator is the default architecture that classifies whether overlapping image patches are real or fake. Instead of outputting a single scalar value for the entire image, it produces a grid of predictions, where each value corresponds to the authenticity of a specific patch.

```mermaid
flowchart TD
    subgraph "NLayerDiscriminator Architecture"
        Input["Input Image\n(C × H × W)"] --> Conv1["Conv + LeakyReLU\n(ndf × H/2 × W/2)"]
        Conv1 --> Layer1["Layer 1\nConv + Norm + LeakyReLU\n(ndf*2 × H/4 × W/4)"]
        Layer1 --> Layer2["Layer 2\nConv + Norm + LeakyReLU\n(ndf*4 × H/8 × W/8)"]
        Layer2 --> Layer3["Conv + Norm + LeakyReLU\n(ndf*8 × H/8 × W/8)"]
        Layer3 --> LastConv["Final Conv\n(1 × H/8-3 × W/8-3)"]
    end
```

Key characteristics:
- Default configuration is 3 layers (n_layers=3)
- Uses 4×4 convolutions with stride 2 for downsampling
- Uses LeakyReLU with 0.2 negative slope
- Applies normalization (BatchNorm or InstanceNorm) after convolutional layers
- The receptive field is 70×70 pixels with the default configuration
- Final output is a grid of predictions, one per patch

Sources: [models/networks.py:539-584]()

### 2.2 PixelGAN Discriminator (PixelDiscriminator)

The PixelDiscriminator is a simpler discriminator that operates at the pixel level, using only 1×1 convolutions:

```mermaid
flowchart LR
    subgraph "PixelDiscriminator Architecture"
        Input["Input\n(C × H × W)"] --> Conv1["1×1 Conv + LeakyReLU\n(ndf × H × W)"]
        Conv1 --> Conv2["1×1 Conv + Norm + LeakyReLU\n(ndf*2 × H × W)"]
        Conv2 --> FinalConv["1×1 Conv\n(1 × H × W)"]
    end
```

Key characteristics:
- Extremely local receptive field (1×1)
- Lightweight architecture with only 3 convolutional layers
- Also uses LeakyReLU with 0.2 negative slope
- Encourages greater color diversity but has no effect on spatial statistics
- Outputs a prediction for each pixel in the input image

Sources: [models/networks.py:587-616]()

## 3. Creating and Configuring Discriminators

Discriminators are created using the `define_D` factory function, which provides a flexible way to instantiate different architectures with various configurations:

```mermaid
flowchart TD
    defineD["define_D()"] --> params["Parameters:\n- input_nc: input channels\n- ndf: number of filters\n- netD: architecture type\n- n_layers_D: depth\n- norm: normalization type\n- init_type: weight initialization\n- init_gain: initialization gain\n- gpu_ids: GPU device IDs"]
    
    params --> discType{"Discriminator Type"}
    discType -->|"netD='basic'"| basic["NLayerDiscriminator\n(n_layers=3)"]
    discType -->|"netD='n_layers'"| nlayers["NLayerDiscriminator\n(n_layers=n_layers_D)"]
    discType -->|"netD='pixel'"| pixel["PixelDiscriminator"]
    
    basic --> initNet["init_net()"]
    nlayers --> initNet
    pixel --> initNet
    
    initNet --> weightInit["Weight Initialization:\n- normal\n- xavier\n- kaiming\n- orthogonal"]
    
    initNet --> returnDisc["Return Initialized\nDiscriminator"]
```

Key configuration options:

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `netD` | Discriminator architecture | 'basic' | 'basic', 'n_layers', 'pixel' |
| `n_layers_D` | Number of layers in NLayerDiscriminator | 3 | Any integer (effective when netD='n_layers') |
| `norm` | Normalization type | 'batch' | 'batch', 'instance', 'none' |
| `init_type` | Weight initialization method | 'normal' | 'normal', 'xavier', 'kaiming', 'orthogonal' |
| `input_nc` | Number of input channels | - | Depends on image format (e.g., 3 for RGB) |
| `ndf` | Number of filters in first conv layer | 64 | Any integer (higher = more capacity) |

Sources: [models/networks.py:163-204](), [models/networks.py:68-99]()

## 4. Role in GAN Training

Discriminators play a crucial role in the adversarial training process of both CycleGAN and Pix2Pix models:

```mermaid
flowchart TD
    subgraph "Discriminator Training Flow"
        realImage["Real Image"] --> netD["Discriminator\n(NLayerDiscriminator or\nPixelDiscriminator)"]
        fakeImage["Generated Image\n(from Generator)"] --> netD
        netD --> realPred["Real Prediction"]
        netD --> fakePred["Fake Prediction"]
        realPred --> lossD["Discriminator Loss\n(GANLoss)"]
        fakePred --> lossD
        lossD --> backwardD["backward_D()\nUpdate Discriminator"]
    end
    
    subgraph "Model Usage"
        cycleGAN["CycleGANModel"] -->|"Uses"| discA["netD_A\n(Domain A Discriminator)"]
        cycleGAN -->|"Uses"| discB["netD_B\n(Domain B Discriminator)"]
        pix2pix["Pix2PixModel"] -->|"Uses"| disc["netD\n(Single Discriminator)"]
    end
```

Key implementation details:

1. **CycleGAN** uses two discriminators:
   - `netD_A`: Discriminates between real B and fake B (generated from A)
   - `netD_B`: Discriminates between real A and fake A (generated from B)

2. **Pix2Pix** uses a single discriminator:
   - `netD`: Discriminates between real target images and generated target images

3. **Training procedure**:
   - Discriminators are updated to maximize the likelihood of correctly classifying real and fake images
   - An optional buffer of previously generated images (`ImagePool`) may be used to stabilize training
   - The loss function is typically LSGAN (MSELoss) or vanilla GAN (BCEWithLogitsLoss)

Sources: [models/networks.py:210-276]()

## 5. PatchGAN Design Considerations

The PatchGAN architecture offers several advantages for image-to-image translation:

| Feature | Description | Benefit |
|---------|-------------|---------|
| Patch-based | Classifies local image patches instead of whole images | Requires fewer parameters, can work on any size image |
| Fully convolutional | No fully connected layers | Preserves spatial information, handles arbitrary-sized images |
| Smaller receptive field | 70×70 patches in default configuration | Captures local structures and textures well |
| Markovian assumption | Models images as a Markov random field | Focuses on local relationships, which is sufficient for many textures |

The effective receptive field size can be adjusted by changing the number of layers (`n_layers_D` parameter), allowing for a trade-off between:
- Smaller patches: Better at capturing local textures and details
- Larger patches: Better at capturing global structure and consistency

Sources: [models/networks.py:539-584]()

## 6. Implementation Details

The discriminators in this codebase have some noteworthy implementation details:

1. **No sigmoid at the output**: The discriminators do not apply a sigmoid activation at the output layer. This is because:
   - For LSGAN ('lsgan' mode), raw outputs are used with MSELoss
   - For vanilla GAN ('vanilla' mode), sigmoid is applied within BCEWithLogitsLoss
   - For WGAN-GP ('wgangp' mode), raw outputs are used for the Wasserstein distance

2. **LeakyReLU activation**: All discriminators use LeakyReLU with a negative slope of 0.2, which is common in GAN discriminators to prevent dying ReLU problems.

3. **Normalization options**:
   - BatchNorm: Normalizes across the batch dimension, typically used for better training stability
   - InstanceNorm: Normalizes each sample independently, often preferred for style transfer tasks
   - No normalization: Can be used when batch size is very small or for specific effects

4. **Weight initialization**: Several initialization methods are available (normal, xavier, kaiming, orthogonal) to help stabilize training depending on the specific task.

Sources: [models/networks.py:210-276](), [models/networks.py:539-584](), [models/networks.py:587-616]()

## 7. Usage Example

Discriminators are typically not instantiated directly but are created through model classes. Here's how they're configured in practice:

```
# In options/base_options.py:
parser.add_argument('--netD', type=str, default='basic', help='specify discriminator architecture [basic | n_layers | pixel]')
parser.add_argument('--n_layers_D', type=int, default=3, help='only used if netD==n_layers')
parser.add_argument('--ndf', type=int, default=64, help='# of discrim filters in the first conv layer')
parser.add_argument('--norm', type=str, default='instance', help='instance normalization or batch normalization [instance | batch | none]')
```

These options are passed to the model creation, which then uses `define_D` to instantiate the appropriate discriminator.

Sources: [models/networks.py:163-204]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/networks.py](models/networks.py)

</details>



This page provides a detailed explanation of the loss functions implemented in the pytorch-CycleGAN-and-pix2pix codebase. Loss functions are crucial components that guide the training process by quantifying the difference between generated and target images and driving the adversarial learning process. For information about the network architectures that use these loss functions, see [Network Architecture](#3) and its subpages on [Generators](#3.1) and [Discriminators](#3.2).

## Overview of Loss Functions

The pytorch-CycleGAN-and-pix2pix framework implements several loss functions tailored for image-to-image translation tasks. These include:

1. **GAN Loss** - Adversarial loss used in both CycleGAN and pix2pix
2. **Cycle Consistency Loss** - Used in CycleGAN to enforce cycle-consistency
3. **Identity Loss** - Optional loss in CycleGAN for preserving color composition
4. **L1 Loss** - Used in pix2pix for pixel-wise reconstruction

The following diagram illustrates the relationship between these loss functions and the models that use them:

```mermaid
flowchart TD
    subgraph "Loss Functions"
        ganLoss["GANLoss Class"]
        cycleLoss["Cycle Consistency Loss"]
        idtLoss["Identity Loss"]
        l1Loss["L1 Loss"]
        
        ganLoss --> |"gan_mode=vanilla"| bce["BCEWithLogitsLoss"]
        ganLoss --> |"gan_mode=lsgan"| mse["MSELoss"]
        ganLoss --> |"gan_mode=wgangp"| wgan["Custom WGAN-GP"]
        
        cycleLoss --> l1["nn.L1Loss"]
        idtLoss --> l1
        l1Loss --> l1
    end
    
    subgraph "Models"
        cycleGAN["CycleGANModel"]
        pix2pix["Pix2PixModel"]
        
        cycleGAN --> ganLoss
        cycleGAN --> cycleLoss
        cycleGAN --> idtLoss
        
        pix2pix --> ganLoss
        pix2pix --> l1Loss
    end
```

Sources: [models/networks.py:210-276](), [models/cycle_gan_model.py:90-92](), [models/pix2pix_model.py:65-66]()

## GAN Loss

The GAN (Generative Adversarial Network) loss is implemented as the `GANLoss` class in the codebase. This class provides a unified interface for different types of GAN objectives.

### Implementation

The `GANLoss` class abstracts away the need to create target label tensors that match the size of the input. It supports three different GAN modes:

1. **Vanilla GAN** - Uses binary cross-entropy with logits loss (original GAN formulation)
2. **LSGAN (Least Squares GAN)** - Uses mean squared error loss for more stable training
3. **WGAN-GP (Wasserstein GAN with Gradient Penalty)** - Uses a custom implementation of the Wasserstein distance with gradient penalty

```mermaid
classDiagram
    class GANLoss {
        +gan_mode: str
        +real_label: tensor
        +fake_label: tensor
        +loss: nn.Module
        +__init__(gan_mode, target_real_label, target_fake_label)
        +get_target_tensor(prediction, target_is_real)
        +__call__(prediction, target_is_real)
    }
    
    GANLoss --> BCEWithLogitsLoss: uses if gan_mode="vanilla"
    GANLoss --> MSELoss: uses if gan_mode="lsgan"
    GANLoss --> Custom: uses if gan_mode="wgangp"
```

Sources: [models/networks.py:210-276]()

### Usage in the Models

The GAN loss is used in both CycleGAN and pix2pix models:

1. In CycleGAN, it's used to train both generators (G_A and G_B) and both discriminators (D_A and D_B)
2. In pix2pix, it's used to train the generator G and the discriminator D

The loss is calculated by comparing the discriminator's output to either real or fake labels depending on whether the input is a real or generated image.

```
criterionGAN = networks.GANLoss(opt.gan_mode).to(self.device)
```

For a discriminator, the loss is calculated as:
```
loss_D_real = criterionGAN(pred_real, True)   # Discriminator should classify real images as real
loss_D_fake = criterionGAN(pred_fake, False)  # Discriminator should classify fake images as fake
loss_D = (loss_D_real + loss_D_fake) * 0.5    # Total discriminator loss
```

For a generator, the loss is calculated as:
```
loss_G_GAN = criterionGAN(pred_fake, True)    # Generator tries to fool discriminator
```

Sources: [models/cycle_gan_model.py:90,130-139,169-171](), [models/pix2pix_model.py:65,95-102,109]()

## Cycle Consistency Loss

The cycle consistency loss is a key component of the CycleGAN model. It ensures that translating an image from domain A to B and back to A (or B to A and back to B) results in an image similar to the original.

### Implementation

The cycle consistency loss is implemented using the L1 loss (mean absolute error):

```
criterionCycle = torch.nn.L1Loss()
```

For a given real image from domain A, the cycle loss is calculated as:
```
loss_cycle_A = criterionCycle(rec_A, real_A) * lambda_A
```

Where:
- `rec_A` is the reconstructed image after going through both generators: G_B(G_A(real_A))
- `real_A` is the original image
- `lambda_A` is a weighting factor (typically set to 10)

Similarly, for domain B:
```
loss_cycle_B = criterionCycle(rec_B, real_B) * lambda_B
```

Sources: [models/cycle_gan_model.py:91,173-175]()

## Identity Loss

The identity loss is an optional component in CycleGAN that helps preserve the color composition when the input image already belongs to the target domain. For example, when translating a photo of a horse to a zebra, if you feed a zebra image to the horse→zebra generator, it should return the same zebra.

### Implementation

Like the cycle consistency loss, the identity loss is implemented using the L1 loss:

```
criterionIdt = torch.nn.L1Loss()
```

The loss is calculated as:
```
idt_A = netG_A(real_B)  # G_A tries to generate an image of domain B
loss_idt_A = criterionIdt(idt_A, real_B) * lambda_B * lambda_idt

idt_B = netG_B(real_A)  # G_B tries to generate an image of domain A
loss_idt_B = criterionIdt(idt_B, real_A) * lambda_A * lambda_idt
```

Where `lambda_idt` is a hyperparameter controlling the weight of the identity loss (default is 0.5).

Sources: [models/cycle_gan_model.py:92,157-166]()

## L1 Loss

The L1 loss (mean absolute error) is used in the pix2pix model to ensure pixel-wise similarity between the generated image and the target image. This helps produce sharper results compared to using L2 loss (mean squared error).

### Implementation

The L1 loss is implemented using PyTorch's built-in L1Loss:

```
criterionL1 = torch.nn.L1Loss()
```

The loss is calculated as:
```
loss_G_L1 = criterionL1(fake_B, real_B) * lambda_L1
```

Where:
- `fake_B` is the generated image G(A)
- `real_B` is the target image
- `lambda_L1` is a weighting factor (default is 100)

Sources: [models/pix2pix_model.py:66,111]()

## Loss Combinations

### CycleGAN Loss Combination

The CycleGAN model combines multiple losses:

1. **Adversarial Loss**: Encourages the generators to produce images indistinguishable from real images
2. **Cycle Consistency Loss**: Ensures the translated images can be translated back to their original domain
3. **Identity Loss** (optional): Preserves color composition when appropriate

The total generator loss is:
```
loss_G = loss_G_A + loss_G_B + loss_cycle_A + loss_cycle_B + loss_idt_A + loss_idt_B
```

The discriminator losses are calculated separately:
```
loss_D_A = (loss_D_A_real + loss_D_A_fake) * 0.5
loss_D_B = (loss_D_B_real + loss_D_B_fake) * 0.5
```

```mermaid
flowchart TD
    subgraph "CycleGAN Loss Structure"
        direction LR
        G_Loss["Generator Loss (loss_G)"]
        D_Loss["Discriminator Loss (loss_D_A, loss_D_B)"]
        
        G_Loss --> GAN_A["GAN Loss A (loss_G_A)"]
        G_Loss --> GAN_B["GAN Loss B (loss_G_B)"]
        G_Loss --> Cycle_A["Cycle Loss A (loss_cycle_A)"]
        G_Loss --> Cycle_B["Cycle Loss B (loss_cycle_B)"]
        G_Loss --> Idt_A["Identity Loss A (loss_idt_A)"]
        G_Loss --> Idt_B["Identity Loss B (loss_idt_B)"]
        
        D_Loss --> D_A["Discriminator A Loss (loss_D_A)"]
        D_Loss --> D_B["Discriminator B Loss (loss_D_B)"]
        
        D_A --> D_A_real["D_A Real Loss"]
        D_A --> D_A_fake["D_A Fake Loss"]
        
        D_B --> D_B_real["D_B Real Loss"]
        D_B --> D_B_fake["D_B Fake Loss"]
    end
```

Sources: [models/cycle_gan_model.py:152-178]()

### pix2pix Loss Combination

The pix2pix model combines two types of losses:

1. **Adversarial Loss**: Encourages the generator to produce realistic images
2. **L1 Loss**: Ensures the generated image is similar to the target image

The generator loss is:
```
loss_G = loss_G_GAN + loss_G_L1
```

The discriminator loss is:
```
loss_D = (loss_D_fake + loss_D_real) * 0.5
```

```mermaid
flowchart TD
    subgraph "pix2pix Loss Structure"
        direction LR
        G_Loss["Generator Loss (loss_G)"]
        D_Loss["Discriminator Loss (loss_D)"]
        
        G_Loss --> GAN["GAN Loss (loss_G_GAN)"]
        G_Loss --> L1["L1 Loss (loss_G_L1)"]
        
        D_Loss --> D_real["Real Loss (loss_D_real)"]
        D_Loss --> D_fake["Fake Loss (loss_D_fake)"]
    end
```

Sources: [models/pix2pix_model.py:90-114]()

## WGAN-GP Gradient Penalty

When using the WGAN-GP mode, an additional gradient penalty is applied to enforce the Lipschitz constraint on the discriminator. This is implemented in the `cal_gradient_penalty` function.

The gradient penalty is calculated by sampling points along straight lines between real and generated samples and ensuring that the gradient norm of the discriminator at these points is close to 1.

```
gradient_penalty = (((gradients + 1e-16).norm(2, dim=1) - constant) ** 2).mean() * lambda_gp
```

Where:
- `gradients` are the gradients of the discriminator output with respect to the interpolated inputs
- `constant` is usually 1.0
- `lambda_gp` is the weight of the gradient penalty (typically 10.0)

Sources: [models/networks.py:279-313]()

## Configuring Loss Functions

Loss functions can be configured through command-line options when training the models:

- **GAN mode**: Set using `--gan_mode` option (vanilla, lsgan, wgangp)
- **CycleGAN weights**: 
  - `--lambda_A`: Weight for cycle loss A→B→A (default: 10.0)
  - `--lambda_B`: Weight for cycle loss B→A→B (default: 10.0)
  - `--lambda_identity`: Weight for identity loss (default: 0.5)
- **pix2pix weights**:
  - `--lambda_L1`: Weight for L1 loss (default: 100.0)

Sources: [models/cycle_gan_model.py:41-43](), [models/pix2pix_model.py:35]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/__init__.py](data/__init__.py)
- [data/base_dataset.py](data/base_dataset.py)

</details>



## Purpose and Scope

The dataset system provides a modular framework for loading and preprocessing image data for image-to-image translation tasks. It implements a factory pattern for dynamic dataset instantiation, a transformation pipeline for image augmentation, and support for both paired and unpaired training scenarios. This page provides an overview of the dataset architecture and components.

For detailed information about specific topics:
- Base dataset class and transformation functions: see [Base Dataset](#5.1)
- Dataset instantiation and DataLoader configuration: see [Dataset Factory](#5.2)
- Paired image datasets: see [Aligned Dataset](#5.3)
- Unpaired image datasets: see [Unaligned Dataset](#5.4)
- Colorization-specific datasets: see [Colorization Dataset](#5.5)
- Preparing custom datasets: see [Dataset Preparation](#5.6)

---

## Dataset System Architecture

The dataset system follows an abstract base class pattern with concrete implementations for different data loading scenarios. The `BaseDataset` class defines the interface, while subclasses implement specific loading strategies.

**Diagram: Dataset System Component Architecture**

```mermaid
graph TB
    subgraph "Factory Layer"
        create["create_dataset()"]
        find["find_dataset_using_name()"]
        loader["CustomDatasetDataLoader"]
    end
    
    subgraph "Abstract Base"
        base["BaseDataset"]
        base_methods["__init__()<br/>__len__()<br/>__getitem__()<br/>modify_commandline_options()"]
        base --> base_methods
    end
    
    subgraph "Concrete Datasets"
        aligned["AlignedDataset<br/>Paired images"]
        unaligned["UnalignedDataset<br/>Unpaired images"]
        colorization["ColorizationDataset<br/>Lab color space"]
        single["SingleDataset<br/>One direction"]
    end
    
    subgraph "Transformation Pipeline"
        get_params["get_params()"]
        get_transform["get_transform()"]
        transforms["Resize/Crop/Flip<br/>ToTensor<br/>Normalize"]
    end
    
    subgraph "PyTorch Integration"
        dataloader["torch.utils.data.DataLoader"]
        sampler["DistributedSampler<br/>(DDP mode)"]
    end
    
    create --> find
    find --> base
    create --> loader
    loader --> dataloader
    loader --> sampler
    
    base -.implements.-> aligned
    base -.implements.-> unaligned
    base -.implements.-> colorization
    base -.implements.-> single
    
    aligned --> get_params
    unaligned --> get_params
    colorization --> get_params
    get_params --> get_transform
    get_transform --> transforms
    
    dataloader --> aligned
    dataloader --> unaligned
    dataloader --> colorization
    dataloader --> single
```

**Sources:** [data/__init__.py:1-108](), [data/base_dataset.py:1-168]()

---

## BaseDataset Abstract Class

The `BaseDataset` class inherits from both `torch.utils.data.Dataset` and Python's `ABC` (Abstract Base Class), enforcing a contract for all dataset implementations.

| Method | Required | Purpose |
|--------|----------|---------|
| `__init__(self, opt)` | Yes | Initialize dataset, store options, set root path |
| `__len__(self)` | Yes | Return total number of images |
| `__getitem__(self, index)` | Yes | Return data point and metadata as dictionary |
| `modify_commandline_options(parser, is_train)` | No | Add dataset-specific command-line options |

**Key Responsibilities:**

1. **Option Storage**: Stores the `opt` object containing all configuration parameters [data/base_dataset.py:24-31]()
2. **Root Path Management**: Sets `self.root` from `opt.dataroot` for file system access [data/base_dataset.py:31]()
3. **Interface Definition**: Enforces implementation of `__len__` and `__getitem__` through abstract methods [data/base_dataset.py:46-61]()

**Sources:** [data/base_dataset.py:14-61]()

---

## Dataset Types

The system provides four concrete dataset implementations, each designed for specific translation scenarios:

| Dataset Class | Use Case | Image Organization | Models |
|--------------|----------|-------------------|---------|
| `AlignedDataset` | Paired translation | Concatenated side-by-side in single files | Pix2Pix, Colorization |
| `UnalignedDataset` | Unpaired translation | Separate directories for domains A and B | CycleGAN |
| `ColorizationDataset` | Automatic colorization | Single RGB images converted to Lab space | Colorization |
| `SingleDataset` | Inference only | Single directory, one direction | Test |

**Dataset Selection:** The `--dataset_mode` flag determines which dataset class is instantiated. The factory function `find_dataset_using_name()` performs dynamic module import and class lookup [data/__init__.py:22-41]().

**Sources:** [data/__init__.py:22-41]()

---

## Transformation Pipeline

The transformation pipeline converts raw PIL images into normalized PyTorch tensors through a configurable sequence of operations. The system provides two key functions: `get_params()` for generating random parameters and `get_transform()` for building the transformation chain.

**Diagram: Image Transformation Flow**

```mermaid
flowchart LR
    A["PIL Image"] --> B["get_params()"]
    B --> C["Random Parameters<br/>crop_pos: (x, y)<br/>flip: bool"]
    C --> D["get_transform()"]
    
    D --> E{preprocess mode}
    E -->|resize_and_crop| F["Resize to load_size<br/>RandomCrop to crop_size"]
    E -->|scale_width_and_crop| G["Scale width to load_size<br/>RandomCrop to crop_size"]
    E -->|none| H["Make power of 2<br/>Pad if necessary"]
    
    F --> I["Optional Flip<br/>(if not no_flip)"]
    G --> I
    H --> I
    
    I --> J["ToTensor<br/>Convert to [0, 1]"]
    J --> K["Normalize<br/>Scale to [-1, 1]"]
    K --> L["Tensor<br/>Shape: (C, H, W)"]
```

**Sources:** [data/base_dataset.py:64-113]()

### Preprocessing Modes

The `opt.preprocess` parameter controls the transformation strategy:

| Mode | Behavior | Implementation |
|------|----------|----------------|
| `resize_and_crop` | Resize both dimensions to `load_size`, then crop to `crop_size` | [data/base_dataset.py:68-69]() |
| `scale_width_and_crop` | Scale width to `load_size` maintaining aspect ratio, then crop | [data/base_dataset.py:70-72]() |
| `none` | Pad to nearest multiple of 4 | [data/base_dataset.py:98-99]() |

### Normalization

All datasets normalize tensors to the range `[-1, 1]` using `transforms.Normalize`:
- **RGB images**: mean `(0.5, 0.5, 0.5)`, std `(0.5, 0.5, 0.5)` [data/base_dataset.py:112]()
- **Grayscale images**: mean `(0.5,)`, std `(0.5,)` [data/base_dataset.py:110]()

This normalization formula transforms values from `[0, 1]` to `[-1, 1]`:
```
normalized = (tensor - 0.5) / 0.5 = 2 * tensor - 1
```

**Sources:** [data/base_dataset.py:82-113]()

---

## Factory Pattern and DataLoader Integration

The `data` package uses a factory pattern to decouple dataset instantiation from usage. The entry point is `create_dataset()`, which returns a `CustomDatasetDataLoader` wrapper around the PyTorch `DataLoader`.

**Diagram: Dataset Factory and DataLoader Creation**

```mermaid
flowchart TD
    A["opt.dataset_mode<br/>(e.g., 'aligned')"] --> B["find_dataset_using_name()"]
    B --> C["Import module:<br/>data.aligned_dataset"]
    C --> D["Find class:<br/>AlignedDataset"]
    D --> E["Instantiate:<br/>dataset = AlignedDataset(opt)"]
    
    E --> F["CustomDatasetDataLoader(opt)"]
    
    F --> G{Distributed Training?}
    G -->|Yes: LOCAL_RANK exists| H["DistributedSampler(dataset)"]
    G -->|No| I["Regular sampler"]
    
    H --> J["torch.utils.data.DataLoader<br/>shuffle=False<br/>sampler=DistributedSampler"]
    I --> K["torch.utils.data.DataLoader<br/>shuffle=not serial_batches<br/>sampler=None"]
    
    J --> L["Return CustomDatasetDataLoader"]
    K --> L
```

**Sources:** [data/__init__.py:50-103]()

### CustomDatasetDataLoader

The `CustomDatasetDataLoader` class wraps the PyTorch `DataLoader` and provides additional functionality:

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `__init__(opt)` | Create dataset instance and configure DataLoader [data/__init__.py:68-88]() |
| `load_data()` | Return `self` for chaining [data/__init__.py:90-91]() |
| `__len__()` | Return dataset size capped by `max_dataset_size` [data/__init__.py:93-95]() |
| `__iter__()` | Yield batches until `max_dataset_size` reached [data/__init__.py:97-102]() |
| `set_epoch(epoch)` | Update DistributedSampler for proper shuffling [data/__init__.py:104-107]() |

**DataLoader Configuration:**

The DataLoader is configured with the following parameters [data/__init__.py:88]():
- `batch_size`: From `opt.batch_size`
- `shuffle`: `not opt.serial_batches` (unless using DistributedSampler)
- `sampler`: `DistributedSampler` if `LOCAL_RANK` environment variable exists, otherwise `None`
- `num_workers`: From `opt.num_threads`

**Sources:** [data/__init__.py:65-107]()

---

## Distributed Training Support

The dataset system automatically detects distributed training by checking for the `LOCAL_RANK` environment variable. When present, it configures a `DistributedSampler` to partition data across multiple processes.

**DistributedSampler Behavior:**

| Feature | Implementation |
|---------|----------------|
| Detection | Check `"LOCAL_RANK" in os.environ` [data/__init__.py:80]() |
| Initialization | `DistributedSampler(dataset, shuffle=not opt.serial_batches)` [data/__init__.py:82]() |
| Shuffle Control | DistributedSampler handles shuffling, so DataLoader shuffle is set to `False` [data/__init__.py:83]() |
| Epoch Update | `set_epoch(epoch)` must be called each epoch to ensure proper shuffling [data/__init__.py:104-107]() |

**Why DistributedSampler:**
- Ensures each GPU process sees a non-overlapping subset of the dataset
- Maintains deterministic shuffling across epochs when `set_epoch()` is called
- Prevents data duplication or omission in distributed training

**Sources:** [data/__init__.py:79-88](), [data/__init__.py:104-107]()

---

## Usage Pattern

The typical usage pattern for dataset creation follows this sequence:

```python
# In train.py or test.py
from data import create_dataset

# Create dataset (factory handles instantiation)
dataset = create_dataset(opt)

# Iterate over batches
for i, data in enumerate(dataset):
    # data is a dictionary with keys like 'A', 'B', 'A_paths', 'B_paths'
    model.set_input(data)
    model.forward()
```

**Iteration Behavior:**
- The `CustomDatasetDataLoader.__iter__()` method yields batches until `max_dataset_size` is reached [data/__init__.py:97-102]()
- This allows limiting dataset size without modifying the underlying dataset class
- Each batch is a dictionary with dataset-specific keys (defined by `__getitem__` in concrete dataset classes)

**Sources:** [data/__init__.py:50-62](), [data/__init__.py:97-102]()

---

## Summary

The dataset system provides:

1. **Abstraction**: `BaseDataset` defines a common interface for all datasets
2. **Factory Pattern**: Dynamic dataset instantiation via `find_dataset_using_name()` and `create_dataset()`
3. **Transformation Pipeline**: Configurable preprocessing via `get_transform()` with multiple modes
4. **DataLoader Integration**: Wrapped PyTorch DataLoader with distributed training support
5. **Extensibility**: New dataset types can be added by subclassing `BaseDataset` and following naming conventions

The system balances flexibility (multiple dataset types, configurable transformations) with simplicity (factory pattern, consistent interface), making it easy to switch between paired and unpaired training scenarios by changing the `--dataset_mode` flag.

**Sources:** [data/__init__.py:1-108](), [data/base_dataset.py:1-168]()

---

# Page: Base Dataset

# Base Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/base_dataset.py](data/base_dataset.py)

</details>



## Purpose and Scope

This document covers the `BaseDataset` abstract base class and the image transformation utilities provided by the `data/base_dataset.py` module. The `BaseDataset` class defines the interface that all dataset implementations must follow, while the `get_transform` and `get_params` functions provide configurable image preprocessing pipelines used by all datasets in the repository.

For information about specific dataset implementations, see [Aligned Dataset](#5.3), [Unaligned Dataset](#5.4), and [Colorization Dataset](#5.5). For dataset creation and loading, see [Dataset Factory](#5.2).

**Sources:** [data/base_dataset.py:1-168]()

---

## BaseDataset Abstract Class

The `BaseDataset` class serves as the abstract base class for all dataset implementations in the repository. It inherits from both `torch.utils.data.Dataset` (for PyTorch compatibility) and `ABC` (Abstract Base Class) to enforce a contract that all subclasses must implement.

### Class Structure

```mermaid
classDiagram
    class ABC {
        <<abstract>>
    }
    class torch_Dataset {
        <<interface>>
    }
    class BaseDataset {
        <<abstract>>
        +opt
        +root
        +__init__(opt)
        +modify_commandline_options(parser, is_train)$
        +__len__()*
        +__getitem__(index)*
    }
    class AlignedDataset {
        +__init__(opt)
        +__len__()
        +__getitem__(index)
    }
    class UnalignedDataset {
        +__init__(opt)
        +__len__()
        +__getitem__(index)
    }
    class ColorizationDataset {
        +__init__(opt)
        +__len__()
        +__getitem__(index)
    }
    class SingleDataset {
        +__init__(opt)
        +__len__()
        +__getitem__(index)
    }
    
    ABC <|-- BaseDataset
    torch_Dataset <|-- BaseDataset
    BaseDataset <|-- AlignedDataset
    BaseDataset <|-- UnalignedDataset
    BaseDataset <|-- ColorizationDataset
    BaseDataset <|-- SingleDataset
```
**Diagram: BaseDataset Class Hierarchy**

The class hierarchy shows how `BaseDataset` bridges PyTorch's `Dataset` interface with dataset-specific implementations used throughout the repository.

**Sources:** [data/base_dataset.py:14-61]()

### Required Interface Methods

Subclasses must implement the following abstract methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__len__()` | Return the total number of images in the dataset | int |
| `__getitem__(index)` | Return a data point and its metadata information | dict |

**Sources:** [data/base_dataset.py:46-61]()

### Initialization

The `__init__` method stores the configuration options and extracts the data root directory:

```python
def __init__(self, opt):
    self.opt = opt
    self.root = opt.dataroot
```

All subclasses should call `BaseDataset.__init__(self, opt)` first before performing their own initialization.

**Sources:** [data/base_dataset.py:24-31]()

### Optional Configuration Hook

The static method `modify_commandline_options` allows subclasses to add dataset-specific command-line options:

```python
@staticmethod
def modify_commandline_options(parser, is_train):
    return parser
```

This method is called by the options system (see [Base Options](#2.1)) before dataset instantiation, allowing datasets to declare their own configuration parameters.

**Sources:** [data/base_dataset.py:33-44]()

---

## Image Transformation Pipeline

The module provides two key functions for configuring image transformations: `get_params` for generating random transformation parameters, and `get_transform` for building the transformation pipeline.

### Transformation Flow Diagram

```mermaid
flowchart TD
    A["Input: PIL Image"] --> B["get_params(opt, size)"]
    B --> C["Generate Random Parameters"]
    C --> D["crop_pos: (x, y)"]
    C --> E["flip: bool"]
    
    A --> F["get_transform(opt, params, grayscale, method, convert)"]
    D --> F
    E --> F
    
    F --> G["Build transform_list"]
    G --> H{"grayscale?"}
    H -->|Yes| I["transforms.Grayscale(1)"]
    H -->|No| J["Skip grayscale"]
    
    I --> K{"opt.preprocess?"}
    J --> K
    
    K -->|"resize_and_crop"| L["transforms.Resize([load_size, load_size])"]
    K -->|"scale_width_and_crop"| M["__scale_width(img, load_size, crop_size)"]
    K -->|"none"| N["__make_power_2(img, base=4)"]
    
    L --> O{"'crop' in opt.preprocess?"}
    M --> O
    N --> P{"opt.no_flip?"}
    
    O -->|Yes| Q["transforms.RandomCrop or __crop"]
    O -->|No| P
    Q --> P
    
    P -->|False| R["transforms.RandomHorizontalFlip or __flip"]
    P -->|True| S["Skip flip"]
    
    R --> T{"convert?"}
    S --> T
    
    T -->|True| U["transforms.ToTensor"]
    U --> V["transforms.Normalize (to [-1, 1])"]
    
    T -->|False| W["Skip tensor conversion"]
    
    V --> X["transforms.Compose(transform_list)"]
    W --> X
    
    X --> Y["Return: Composed Transform"]
```
**Diagram: Image Transformation Pipeline Construction**

This diagram shows the complete flow from input image through parameter generation to the final composed transformation pipeline.

**Sources:** [data/base_dataset.py:64-113]()

### get_params Function

The `get_params` function generates random parameters for spatial augmentations:

```python
def get_params(opt, size):
    w, h = size
    new_h = h
    new_w = w
    if opt.preprocess == "resize_and_crop":
        new_h = new_w = opt.load_size
    elif opt.preprocess == "scale_width_and_crop":
        new_w = opt.load_size
        new_h = opt.load_size * h // w

    x = random.randint(0, np.maximum(0, new_w - opt.crop_size))
    y = random.randint(0, np.maximum(0, new_h - opt.crop_size))

    flip = random.random() > 0.5

    return {"crop_pos": (x, y), "flip": flip}
```

The function returns a dictionary containing:
- `crop_pos`: Random (x, y) coordinates for cropping
- `flip`: Boolean indicating whether to horizontally flip the image

These parameters can be shared across multiple images (e.g., input and target pairs in aligned datasets) to ensure consistent transformations.

**Sources:** [data/base_dataset.py:64-79]()

### get_transform Function

The `get_transform` function builds a composed transformation pipeline based on configuration options:

#### Function Signature

```python
def get_transform(opt, params=None, grayscale=False, method=transforms.InterpolationMode.BICUBIC, convert=True)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `opt` | Options | Required | Configuration object containing preprocessing options |
| `params` | dict | None | Pre-computed random parameters from `get_params`; if None, transformations will be random |
| `grayscale` | bool | False | Whether to convert the image to grayscale |
| `method` | InterpolationMode | BICUBIC | Interpolation method for resizing operations |
| `convert` | bool | True | Whether to convert to tensor and normalize; set to False for PIL output |

#### Transform Pipeline Stages

The function builds a sequential pipeline with the following stages:

1. **Grayscale Conversion** (optional)
   - Applied if `grayscale=True`
   - Uses `transforms.Grayscale(1)`

2. **Resize/Scale** (based on `opt.preprocess`)
   - `"resize"` or `"resize_and_crop"`: Resize to `[opt.load_size, opt.load_size]`
   - `"scale_width"` or `"scale_width_and_crop"`: Scale width to `opt.load_size`, maintain aspect ratio
   - `"none"`: Adjust dimensions to be power of 2 divisible by 4

3. **Crop** (if `"crop"` in `opt.preprocess`)
   - With `params`: Deterministic crop at `params["crop_pos"]`
   - Without `params`: Random crop to `opt.crop_size`

4. **Flip** (if not `opt.no_flip`)
   - With `params`: Deterministic flip based on `params["flip"]`
   - Without `params`: Random horizontal flip with 50% probability

5. **Tensor Conversion and Normalization** (if `convert=True`)
   - Convert to PyTorch tensor
   - Normalize to [-1, 1] range using mean=0.5, std=0.5

**Sources:** [data/base_dataset.py:82-113]()

---

## Preprocessing Modes

The `opt.preprocess` parameter determines how images are resized and cropped. The following table compares the available modes:

| Mode | Resize Behavior | Crop Behavior | Use Case |
|------|-----------------|---------------|----------|
| `resize_and_crop` | Resize to square `load_size × load_size` | Random/fixed crop to `crop_size × crop_size` | Standard training with aggressive augmentation |
| `scale_width_and_crop` | Scale width to `load_size`, maintain aspect ratio | Random/fixed crop to `crop_size × crop_size` | Preserve aspect ratio during resizing |
| `scale_width` | Scale width to `load_size`, maintain aspect ratio | No crop | Testing without cropping |
| `resize` | Resize to square `load_size × load_size` | No crop | Testing without cropping |
| `none` | Adjust to nearest power of 2 (divisible by 4) | No crop | Use original resolution |

The mode affects how `get_params` calculates the new dimensions and crop positions:

```python
if opt.preprocess == "resize_and_crop":
    new_h = new_w = opt.load_size
elif opt.preprocess == "scale_width_and_crop":
    new_w = opt.load_size
    new_h = opt.load_size * h // w
```

**Sources:** [data/base_dataset.py:64-79](), [data/base_dataset.py:86-99]()

---

## Helper Functions

The module provides several internal helper functions for specific transformation operations:

### Image Dimension Adjustment

#### __make_power_2

```python
def __make_power_2(img, base, method=transforms.InterpolationMode.BICUBIC)
```

Adjusts image dimensions to be multiples of `base` (default 4) to ensure compatibility with network architectures that have downsampling layers. This is critical for models like U-Net generators that require input dimensions divisible by powers of 2.

```mermaid
flowchart LR
    A["Input: 501×333"] --> B["Round to base=4"]
    B --> C["Output: 500×332"]
    D["Input: 512×512"] --> E["Already divisible"]
    E --> F["Output: 512×512 (unchanged)"]
```
**Diagram: __make_power_2 Dimension Adjustment**

**Sources:** [data/base_dataset.py:126-135]()

#### __scale_width

```python
def __scale_width(img, target_size, crop_size, method=transforms.InterpolationMode.BICUBIC)
```

Scales the image so that its width equals `target_size` while maintaining aspect ratio. Ensures the height is at least `crop_size` to allow for subsequent cropping.

**Sources:** [data/base_dataset.py:138-145]()

### Spatial Transformations

#### __crop

```python
def __crop(img, pos, size)
```

Crops the image to a square of dimension `size × size` starting at position `pos = (x, y)`. This provides deterministic cropping when synchronized parameters are needed.

**Sources:** [data/base_dataset.py:148-154]()

#### __flip

```python
def __flip(img, flip)
```

Horizontally flips the image if `flip=True`. This provides deterministic flipping when synchronized parameters are needed.

**Sources:** [data/base_dataset.py:157-160]()

### Utility Functions

#### __transforms2pil_resize

Maps PyTorch's `InterpolationMode` enums to PIL's corresponding constants for compatibility:

| PyTorch InterpolationMode | PIL Image Constant |
|---------------------------|-------------------|
| `BILINEAR` | `Image.BILINEAR` |
| `BICUBIC` | `Image.BICUBIC` |
| `NEAREST` | `Image.NEAREST` |
| `LANCZOS` | `Image.LANCZOS` |

**Sources:** [data/base_dataset.py:116-123]()

#### __print_size_warning

Prints a one-time warning when image dimensions are adjusted by `__make_power_2`. Uses a function attribute to ensure the warning is only displayed once during execution.

**Sources:** [data/base_dataset.py:163-167]()

---

## Usage Pattern in Concrete Datasets

Concrete dataset implementations follow a standard pattern when using `BaseDataset`:

```mermaid
sequenceDiagram
    participant D as "Dataset Subclass"
    participant B as "BaseDataset"
    participant G as "get_params"
    participant T as "get_transform"
    participant PIL as "PIL.Image"
    
    D->>B: __init__(opt)
    Note over D: Store options and root path
    
    D->>D: __getitem__(index)
    D->>PIL: Image.open(path)
    PIL-->>D: img
    
    D->>G: get_params(opt, img.size)
    G-->>D: {"crop_pos": (x,y), "flip": bool}
    
    D->>T: get_transform(opt, params, grayscale, method, convert)
    T-->>D: transform pipeline
    
    D->>D: Apply transform(img)
    Note over D: Returns dict with transformed images
```
**Diagram: Typical Dataset Implementation Sequence**

### Example Pattern

1. **Initialization**: Call `BaseDataset.__init__(self, opt)` to store configuration
2. **File Discovery**: Use utility functions to find image files in `self.root`
3. **Data Loading**: In `__getitem__`, load image with `PIL.Image.open()`
4. **Parameter Generation**: Call `get_params(self.opt, img.size)` to generate random augmentation parameters
5. **Transform Creation**: Call `get_transform(self.opt, params)` to build transformation pipeline
6. **Apply Transform**: Apply the composed transform to the image
7. **Return Dictionary**: Return a dictionary containing transformed images and metadata

For paired datasets (e.g., AlignedDataset), the same `params` dictionary is used for both input and target images to ensure synchronized transformations. For unpaired datasets (e.g., UnalignedDataset), separate `params` are generated for each domain.

**Sources:** [data/base_dataset.py:14-61]()

---

## Key Design Decisions

### Abstract Base Class Pattern

The use of Python's `ABC` module ensures that all dataset implementations provide the required interface methods (`__len__` and `__getitem__`), preventing runtime errors from incomplete implementations.

### Separation of Parameter Generation and Transform Application

The split between `get_params` (generates random values) and `get_transform` (builds deterministic pipeline from parameters) allows:
- Synchronized transformations across paired images
- Reproducibility when using fixed parameters
- Flexible pipeline composition

### Normalization to [-1, 1] Range

All images are normalized to the [-1, 1] range using `Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))`. This range is standard for GAN training and matches the expected output range of `tanh` activation functions commonly used in generators.

### Power-of-2 Dimension Requirements

The `__make_power_2` function ensures compatibility with network architectures containing multiple downsampling/upsampling layers. Without this adjustment, networks with 4 downsampling layers (divide by 2^4=16) would fail on images with incompatible dimensions.

**Sources:** [data/base_dataset.py:1-168]()

---

# Page: Dataset Factory

# Dataset Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/__init__.py](data/__init__.py)

</details>



## Purpose and Scope

The Dataset Factory system provides the infrastructure for dynamically instantiating and loading datasets in the PyTorch-CycleGAN-and-pix2pix repository. This module implements the factory pattern to discover, create, and configure dataset classes based on command-line options, wrapping them with PyTorch's `DataLoader` for efficient batch processing and multi-threaded data loading.

This page documents the factory pattern implementation in [data/__init__.py](). For information about the base dataset abstraction and transformation pipeline, see [Base Dataset](#5.1). For details on specific dataset implementations (aligned, unaligned, colorization), see sections [5.3](#5.3), [5.4](#5.4), and [5.5](#5.5).

Sources: [data/__init__.py:1-12]()

## Architecture Overview

The Dataset Factory operates through a three-layer architecture: discovery, instantiation, and loading.

**Diagram: Dataset Factory Architecture**

```mermaid
graph TB
    Entry["Entry Point<br/>(train.py/test.py)"]
    CreateDataset["create_dataset(opt)"]
    CustomLoader["CustomDatasetDataLoader"]
    FindDataset["find_dataset_using_name()"]
    ImportModule["importlib.import_module()"]
    DatasetClass["Dataset Class<br/>(AlignedDataset, UnalignedDataset, etc)"]
    PyTorchLoader["torch.utils.data.DataLoader"]
    DistributedSampler["DistributedSampler<br/>(if LOCAL_RANK set)"]
    Iterator["Iterator Interface<br/>(__iter__, __len__)"]
    
    Entry --> CreateDataset
    CreateDataset --> CustomLoader
    CustomLoader --> FindDataset
    FindDataset --> ImportModule
    ImportModule --> DatasetClass
    CustomLoader --> DatasetClass
    CustomLoader --> PyTorchLoader
    CustomLoader --> DistributedSampler
    CustomLoader --> Iterator
    PyTorchLoader --> Iterator
    DistributedSampler --> PyTorchLoader
```

Sources: [data/__init__.py:50-62, 65-108]()

| Layer | Component | Responsibility |
|-------|-----------|---------------|
| **Discovery** | `find_dataset_using_name()` | Dynamically imports dataset modules and locates dataset classes |
| **Instantiation** | `CustomDatasetDataLoader.__init__()` | Creates dataset instance and configures DataLoader |
| **Loading** | `CustomDatasetDataLoader.__iter__()` | Iterates over batched data with multi-threading |

## Dynamic Dataset Discovery

The factory pattern relies on `find_dataset_using_name()` to dynamically discover and import dataset classes at runtime based on the `--dataset_mode` command-line option.

**Diagram: Dataset Discovery Flow**

```mermaid
flowchart TD
    Start["dataset_name<br/>(e.g., 'aligned')"]
    BuildFilename["Build module name<br/>'data.aligned_dataset'"]
    ImportModule["importlib.import_module()"]
    ModuleDict["Iterate module.__dict__"]
    CheckName{"name.lower() ==<br/>target name?"}
    CheckSubclass{"issubclass(cls,<br/>BaseDataset)?"}
    ReturnClass["Return dataset class"]
    RaiseError["Raise NotImplementedError"]
    
    Start --> BuildFilename
    BuildFilename --> ImportModule
    ImportModule --> ModuleDict
    ModuleDict --> CheckName
    CheckName -->|"No"| ModuleDict
    CheckName -->|"Yes"| CheckSubclass
    CheckSubclass -->|"No"| ModuleDict
    CheckSubclass -->|"Yes"| ReturnClass
    ModuleDict -->|"No match found"| RaiseError
```

Sources: [data/__init__.py:22-41]()

### Naming Convention

The discovery mechanism enforces a strict naming convention:

| Component | Format | Example |
|-----------|--------|---------|
| Module file | `{dataset_name}_dataset.py` | `aligned_dataset.py` |
| Class name | `{DatasetName}Dataset` | `AlignedDataset` |
| Target match | Case-insensitive with underscores removed | `aligneddataset` matches `AlignedDataset` |

The function at [data/__init__.py:29-30]() constructs the module filename, while [data/__init__.py:33-36]() performs case-insensitive matching by removing underscores and converting to lowercase.

Sources: [data/__init__.py:22-41]()

### Option Setter Retrieval

The `get_option_setter()` function provides access to dataset-specific command-line options:

```python
# Returns the static method modify_commandline_options
dataset_class.modify_commandline_options
```

This enables each dataset implementation to define custom options (e.g., `--direction` for AlignedDataset) that are dynamically added to the parser based on the selected `--dataset_mode`.

Sources: [data/__init__.py:44-47]()

## Dataset Creation Entry Point

The `create_dataset()` function serves as the primary interface between training/testing scripts and the dataset system.

**Diagram: create_dataset() Workflow**

```mermaid
sequenceDiagram
    participant TrainScript as "train.py"
    participant CreateDataset as "create_dataset()"
    participant CustomLoader as "CustomDatasetDataLoader"
    participant FindDataset as "find_dataset_using_name()"
    participant DatasetClass as "Dataset Class"
    participant PyTorchLoader as "DataLoader"
    
    TrainScript->>CreateDataset: "opt (with dataset_mode)"
    CreateDataset->>CustomLoader: "__init__(opt)"
    CustomLoader->>FindDataset: "opt.dataset_mode"
    FindDataset-->>CustomLoader: "Dataset class"
    CustomLoader->>DatasetClass: "Instantiate dataset(opt)"
    CustomLoader->>PyTorchLoader: "Create DataLoader"
    CustomLoader-->>CreateDataset: "Return self"
    CreateDataset-->>TrainScript: "Iterable dataset"
```

Sources: [data/__init__.py:50-62]()

The function signature is minimal, accepting only the options object:

```python
def create_dataset(opt):
    """Create a dataset given the option.
    
    This is the main interface between this package and 'train.py'/'test.py'
    """
    data_loader = CustomDatasetDataLoader(opt)
    dataset = data_loader.load_data()
    return dataset
```

Note that `load_data()` simply returns `self` at [data/__init__.py:90-91](), making the returned object an instance of `CustomDatasetDataLoader` that implements the iterator protocol.

Sources: [data/__init__.py:50-62]()

## CustomDatasetDataLoader Class

The `CustomDatasetDataLoader` class wraps PyTorch's `DataLoader` with additional functionality for distributed training and dataset size limiting.

### Initialization Process

**Diagram: CustomDatasetDataLoader Initialization**

```mermaid
flowchart TD
    Init["__init__(opt)"]
    FindClass["find_dataset_using_name(opt.dataset_mode)"]
    InstantiateDataset["self.dataset = dataset_class(opt)"]
    CheckDDP{"'LOCAL_RANK' in<br/>os.environ?"}
    CreateDDPSampler["DistributedSampler(dataset,<br/>shuffle=not opt.serial_batches)"]
    SetShuffleFalse["shuffle = False"]
    CreateStandardSampler["self.sampler = None"]
    SetShuffleFromOpt["shuffle = not opt.serial_batches"]
    CreateDataLoader["torch.utils.data.DataLoader(<br/>batch_size, shuffle, sampler, num_workers)"]
    
    Init --> FindClass
    FindClass --> InstantiateDataset
    InstantiateDataset --> CheckDDP
    CheckDDP -->|"Yes (DDP)"| CreateDDPSampler
    CreateDDPSampler --> SetShuffleFalse
    CheckDDP -->|"No (Single GPU)"| CreateStandardSampler
    CreateStandardSampler --> SetShuffleFromOpt
    SetShuffleFalse --> CreateDataLoader
    SetShuffleFromOpt --> CreateDataLoader
```

Sources: [data/__init__.py:68-88]()

The initialization at [data/__init__.py:68-88]() performs three key steps:

1. **Dataset instantiation**: [data/__init__.py:75-77]()
2. **Sampler configuration**: [data/__init__.py:79-86]()
3. **DataLoader creation**: [data/__init__.py:88]()

### Configuration Parameters

The DataLoader is configured with the following parameters from the options object:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `batch_size` | `opt.batch_size` | Number of samples per batch |
| `shuffle` | `not opt.serial_batches` | Randomize sample order (disabled for DDP) |
| `sampler` | `DistributedSampler` or `None` | Distributed data sharding |
| `num_workers` | `opt.num_threads` | Number of worker processes for data loading |

Sources: [data/__init__.py:88]()

### Iterator Protocol

The class implements a custom iterator that respects the `max_dataset_size` option:

```python
def __iter__(self):
    """Return a batch of data"""
    for i, data in enumerate(self.dataloader):
        if i * self.opt.batch_size >= self.opt.max_dataset_size:
            break
        yield data
```

This allows users to limit the effective dataset size without modifying the underlying dataset files, useful for quick experimentation or debugging.

Sources: [data/__init__.py:97-102]()

The `__len__()` method at [data/__init__.py:93-95]() similarly caps the reported dataset size:

```python
return min(len(self.dataset), self.opt.max_dataset_size)
```

## Distributed Training Support

The Dataset Factory automatically detects distributed training environments and configures the appropriate sampler.

**Diagram: Distributed Training Decision Logic**

```mermaid
flowchart TD
    CheckEnv{"'LOCAL_RANK' in<br/>os.environ?"}
    SingleGPU["Single GPU Mode"]
    MultiGPU["Multi-GPU DDP Mode"]
    PrintRank["Print rank info"]
    CreateDDPSampler["DistributedSampler(dataset)"]
    ConfigureShuffle["shuffle=not opt.serial_batches<br/>(within sampler)"]
    DisableDataLoaderShuffle["DataLoader shuffle=False"]
    StandardSampler["sampler=None"]
    EnableDataLoaderShuffle["DataLoader shuffle=not opt.serial_batches"]
    
    CheckEnv -->|"Yes"| MultiGPU
    CheckEnv -->|"No"| SingleGPU
    
    MultiGPU --> PrintRank
    PrintRank --> CreateDDPSampler
    CreateDDPSampler --> ConfigureShuffle
    ConfigureShuffle --> DisableDataLoaderShuffle
    
    SingleGPU --> StandardSampler
    StandardSampler --> EnableDataLoaderShuffle
```

Sources: [data/__init__.py:79-86]()

### DistributedSampler Configuration

When the `LOCAL_RANK` environment variable is present (set by `torchrun` or similar launchers), the factory creates a `DistributedSampler`:

- **Rank detection**: [data/__init__.py:80-81]() prints the rank for debugging
- **Sampler creation**: [data/__init__.py:82]() instantiates `DistributedSampler(self.dataset, shuffle=not opt.serial_batches)`
- **Shuffle control**: [data/__init__.py:83]() disables DataLoader's shuffle since DistributedSampler handles it

The `shuffle` parameter is passed to `DistributedSampler` rather than `DataLoader` to ensure proper distributed shuffling where each rank sees different samples.

Sources: [data/__init__.py:79-86]()

### Epoch Synchronization

The `set_epoch()` method enables proper shuffling across epochs in distributed training:

```python
def set_epoch(self, epoch):
    """Set epoch for DistributedSampler to ensure proper shuffling"""
    if self.sampler is not None:
        self.sampler.set_epoch(epoch)
```

This must be called at the beginning of each training epoch (as done in [train.py]()) to ensure that `DistributedSampler` generates different random orderings across epochs while maintaining consistency across ranks within each epoch.

Sources: [data/__init__.py:104-107]()

## Integration with Training Pipeline

The Dataset Factory integrates seamlessly into the training workflow through a simple interface.

**Diagram: Dataset Factory in Training Context**

```mermaid
graph TB
    subgraph "Training Script (train.py)"
        ParseOptions["Parse TrainOptions"]
        CreateDataset["dataset = create_dataset(opt)"]
        CreateModel["model = create_model(opt)"]
        TrainLoop["for epoch in range(epochs)"]
        SetEpoch["dataset.set_epoch(epoch)"]
        IterateDataset["for data in dataset"]
        SetInput["model.set_input(data)"]
        Optimize["model.optimize_parameters()"]
    end
    
    subgraph "Dataset Factory (data/__init__.py)"
        Factory["create_dataset()"]
        CustomLoader["CustomDatasetDataLoader"]
        FindDataset["find_dataset_using_name()"]
        DatasetInstance["Dataset instance"]
        PyTorchLoader["torch.utils.data.DataLoader"]
    end
    
    ParseOptions --> CreateDataset
    CreateDataset --> Factory
    Factory --> CustomLoader
    CustomLoader --> FindDataset
    CustomLoader --> DatasetInstance
    CustomLoader --> PyTorchLoader
    CreateDataset --> TrainLoop
    TrainLoop --> SetEpoch
    SetEpoch --> CustomLoader
    TrainLoop --> IterateDataset
    IterateDataset --> CustomLoader
    IterateDataset --> SetInput
    SetInput --> Optimize
```

Sources: [data/__init__.py:50-108]()

### Usage Example Pattern

The typical usage pattern in training and testing scripts follows this structure:

1. **Create dataset**: Call `create_dataset(opt)` with parsed options
2. **Iterate batches**: Use standard Python iteration over the returned object
3. **Sync epochs**: Call `dataset.set_epoch(epoch)` for distributed training

| Script | Dataset Mode | Typical Usage |
|--------|-------------|---------------|
| `train.py` | `unaligned`, `aligned` | Full iteration with epoch synchronization |
| `test.py` | `aligned`, `single` | Single pass with no shuffling (`serial_batches=True`) |

Sources: [data/__init__.py:50-62]()

## Error Handling

The Dataset Factory includes error handling for common failure modes:

**Dataset Not Found**: If the specified dataset module doesn't exist or the class name doesn't match the convention, `find_dataset_using_name()` raises `NotImplementedError` with a descriptive message at [data/__init__.py:38-39]():

```python
raise NotImplementedError(
    "In %s.py, there should be a subclass of BaseDataset with class name that matches %s in lowercase."
    % (dataset_filename, target_dataset_name)
)
```

**Import Errors**: If the dataset module exists but has import errors (e.g., missing dependencies), `importlib.import_module()` will raise the underlying exception, making debugging straightforward.

Sources: [data/__init__.py:38-41]()

## Extensibility

The factory pattern makes adding new dataset types straightforward. The module header at [data/__init__.py:1-12]() provides instructions:

1. Create a file `data/dummy_dataset.py`
2. Define a class `DummyDataset` inheriting from `BaseDataset`
3. Implement required methods: `__init__`, `__len__`, `__getitem__`
4. Optionally implement `modify_commandline_options` for custom options
5. Use the dataset with `--dataset_mode dummy`

The factory automatically discovers and instantiates the new dataset without requiring modifications to the factory code itself.

Sources: [data/__init__.py:1-12]()

## Summary

The Dataset Factory implements a flexible, extensible system for dataset creation and loading:

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Dynamic Discovery** | `importlib` + naming convention | [data/__init__.py:22-41]() |
| **Factory Interface** | `create_dataset()` entry point | [data/__init__.py:50-62]() |
| **DataLoader Wrapper** | `CustomDatasetDataLoader` | [data/__init__.py:65-108]() |
| **Distributed Support** | `DistributedSampler` integration | [data/__init__.py:79-86]() |
| **Dataset Limiting** | `max_dataset_size` enforcement | [data/__init__.py:93-102]() |
| **Epoch Sync** | `set_epoch()` for DDP | [data/__init__.py:104-107]() |

This architecture enables seamless switching between dataset types, automatic distributed training support, and easy extensibility for custom datasets.

Sources: [data/__init__.py:1-108]()

---

# Page: Aligned Dataset

# Aligned Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/aligned_dataset.py](data/aligned_dataset.py)

</details>



## Purpose and Overview

The AlignedDataset class is a specialized dataset implementation designed for paired image-to-image translation tasks. It manages the loading and preprocessing of paired images (input and target domains) that are aligned with each other, where for each input image there is a corresponding ground truth output image. This dataset is primarily used with the Pix2Pix model for supervised image translation. For unpaired image translation tasks, see [Unaligned Dataset](#4.2).

Sources: [data/aligned_dataset.py:7-12]()

## Dataset Structure

The AlignedDataset expects data to be organized in a specific format where each training example consists of a side-by-side composite image containing both input (A) and target (B) images.

```mermaid
flowchart LR
    subgraph "Filesystem Structure"
        dataroot["dataroot/"] --> train["train/"]
        dataroot --> test["test/"]
        dataroot --> val["val/"]
        
        train --> img1["0001.jpg"]
        train --> img2["0002.jpg"]
        train --> imgn["..."]
        
        test --> test1["0001.jpg"]
        test --> test2["0002.jpg"]
        test --> testn["..."]
    end
    
    subgraph "Image Structure"
        fullimg["Side-by-side AB Image"] --> |"crop left half"| A["Domain A (Input)"]
        fullimg --> |"crop right half"| B["Domain B (Target)"]
    end
```

Each image file in the dataset directory is a side-by-side composition of two images: the left half represents the input domain (A), and the right half represents the target domain (B). During dataset iteration, AlignedDataset splits these composite images and returns them as separate tensors.

Sources: [data/aligned_dataset.py:10-11](), [data/aligned_dataset.py:40-46]()

## Implementation Details

### Class Definition and Initialization

The AlignedDataset is a subclass of BaseDataset and is initialized with configuration options.

```mermaid
classDiagram
    BaseDataset <|-- AlignedDataset
    
    class BaseDataset {
        <<abstract>>
        +__init__(opt)
        +__getitem__(index)*
        +__len__()*
        +name()*
        +modify_commandline_options(parser, is_train)
    }
    
    class AlignedDataset {
        -dir_AB: str
        -AB_paths: list
        -input_nc: int
        -output_nc: int
        +__init__(opt)
        +__getitem__(index)
        +__len__()
    }
```

During initialization, the class:
1. Determines the appropriate data directory based on the training/test phase
2. Collects all image file paths in that directory
3. Sets up input and output channel configurations based on the translation direction

Sources: [data/aligned_dataset.py:14-25]()

### Data Loading Process

The `__getitem__` method performs the following operations when an image is requested:

1. Loads the composite AB image from disk
2. Splits it into separate A and B images by cropping the left and right halves
3. Applies the same transformations to both A and B (ensuring they remain aligned)
4. Converts the images to PyTorch tensors with proper normalization
5. Returns a dictionary containing the processed A and B images and their file paths

```mermaid
flowchart TD
    start["__getitem__(index)"] --> load["Load AB image from path"]
    load --> split["Split image into A and B\nw2 = width/2\nA = left half, B = right half"]
    split --> params["Get transform parameters\n(shared between A and B)"]
    params --> transformA["Apply transform to A"]
    params --> transformB["Apply transform to B"]
    transformA --> returnDict["Return dictionary\n{'A': A_tensor, 'B': B_tensor,\n'A_paths': path, 'B_paths': path}"]
    transformB --> returnDict
```

Sources: [data/aligned_dataset.py:27-56]()

## Image Transformation Pipeline

The transformation pipeline is managed by the `get_params` and `get_transform` functions from the BaseDataset. These transformations ensure both A and B images receive the same augmentations, preserving their alignment:

1. Resizing to the specified `load_size`
2. Random cropping to the specified `crop_size` (during training)
3. Random flipping (during training)
4. Conversion to tensor format
5. Normalization to the range [-1, 1]

Special handling is applied for grayscale images based on the specified number of input and output channels.

Sources: [data/aligned_dataset.py:48-54]()

## Dataset Preparation

To prepare data for the AlignedDataset, you typically need to combine separate A and B images into side-by-side composite images. The repository provides a utility script `combine_A_and_B.py` for this purpose:

```mermaid
flowchart LR
    A_dir["Input Directory\n(Domain A)"] --> script["combine_A_and_B.py"]
    B_dir["Input Directory\n(Domain B)"] --> script
    script --> AB_dir["Output Directory\n(Side-by-side AB images)"]
    
    subgraph "Image Processing"
        imgA["Image A"] --> concat["np.concatenate([A, B], 1)"]
        imgB["Image B"] --> concat
        concat --> AB["Side-by-side AB image"]
    end
```

The script performs the following operations:
1. Reads images from separate A and B directories
2. Matches corresponding images (by name or by specified pairs)
3. Concatenates each pair horizontally to create a composite AB image
4. Saves the composite images to the output directory

Sources: [datasets/combine_A_and_B.py:8-12](), [datasets/combine_A_and_B.py:30-64]()

## Integration with the Training Pipeline

Within the overall system architecture, the AlignedDataset integrates with the training pipeline as follows:

```mermaid
flowchart TD
    train["train.py"] --> create_dataset["create_dataset()"]
    create_dataset --> |"dataset_mode='aligned'"| AlignedDataset["AlignedDataset"]
    AlignedDataset --> DataLoader["torch.utils.data.DataLoader"]
    DataLoader --> Pix2PixModel["Pix2PixModel.set_input()"]
    Pix2PixModel --> forward["model.forward()"]
    forward --> backward["model.optimize_parameters()"]
```

The AlignedDataset primarily supports the Pix2Pix model, which is designed for paired image-to-image translation tasks. The model receives the paired data and learns to map from the input domain A to the target domain B.

Sources: [data/aligned_dataset.py:7-12]()

## Usage Example

To use the AlignedDataset in the Pix2Pix training pipeline:

1. Prepare your dataset with side-by-side AB images using the `combine_A_and_B.py` script
2. Organize your data into train/test directories
3. Run the training script with the appropriate options:

```
python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA --dataset_mode aligned
```

Important parameters relevant to the AlignedDataset:
- `--dataset_mode aligned`: Specifies the use of AlignedDataset
- `--direction`: Controls which domain is the input (AtoB or BtoA)
- `--load_size` and `--crop_size`: Control image dimensions during processing
- `--preprocess`: Specifies preprocessing options (e.g., resize_and_crop, crop, scale_width, etc.)

Sources: [data/aligned_dataset.py:14-25]()

## Summary

The AlignedDataset is a fundamental component for paired image translation tasks in the pytorch-CycleGAN-and-pix2pix framework. It handles the loading and preprocessing of paired images, ensuring they remain properly aligned throughout the transformation pipeline. This dataset works hand-in-hand with the Pix2Pix model for learning supervised image-to-image translations.

---

# Page: Unaligned Dataset

# Unaligned Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/unaligned_dataset.py](data/unaligned_dataset.py)

</details>



The `UnalignedDataset` class implements unpaired image-to-image translation data loading, where images from two domains reside in separate directories without one-to-one correspondence. This dataset is used by CycleGAN for learning domain translation from unpaired examples. For paired image translation, see page 5.3.

## Class Overview

`UnalignedDataset` inherits from `BaseDataset` and implements the PyTorch `Dataset` interface, providing `__getitem__` and `__len__` methods for data iteration.

**Class Hierarchy Diagram**

```mermaid
graph TD
    BaseDataset["BaseDataset<br/>(base_dataset.py)"]
    UnalignedDataset["UnalignedDataset<br/>(unaligned_dataset.py)"]
    PyTorchDataset["torch.utils.data.Dataset"]
    
    PyTorchDataset --> BaseDataset
    BaseDataset --> UnalignedDataset
    
    UnalignedDataset --> __init__["__init__(opt)"]
    UnalignedDataset --> __getitem__["__getitem__(index)"]
    UnalignedDataset --> __len__["__len__()"]
```

**Key Methods and Attributes**

| Method/Attribute | Type | Description |
|-----------------|------|-------------|
| `__init__(opt)` | Constructor | Initializes paths, loads image lists, creates transforms |
| `__getitem__(index)` | Method | Returns dictionary with images A, B and their paths |
| `__len__()` | Method | Returns `max(A_size, B_size)` |
| `dir_A` | Attribute | Path to domain A images (e.g., `trainA/`) |
| `dir_B` | Attribute | Path to domain B images (e.g., `trainB/`) |
| `A_paths` | Attribute | List of all image paths in domain A |
| `B_paths` | Attribute | List of all image paths in domain B |
| `transform_A` | Attribute | Transform pipeline for domain A images |
| `transform_B` | Attribute | Transform pipeline for domain B images |

Sources: [data/unaligned_dataset.py:8-71]()

## Return Value Specification

The `__getitem__` method returns a dictionary with the following structure:

```mermaid
graph LR
    dict["Dictionary"] --> keyA["'A': Tensor"]
    dict --> keyB["'B': Tensor"]
    dict --> pathA["'A_paths': str"]
    dict --> pathB["'B_paths': str"]
    
    keyA --> shapeA["Shape: (C, H, W)<br/>Values: [-1, 1]"]
    keyB --> shapeB["Shape: (C, H, W)<br/>Values: [-1, 1]"]
```

Sources: [data/unaligned_dataset.py:39-63]()

## Directory Structure

The dataset requires images organized into subdirectories based on domain and phase (train/test):

**Directory Organization**

```mermaid
graph TD
    dataroot["opt.dataroot<br/>(--dataroot flag)"]
    
    dataroot --> trainA["trainA/<br/>(opt.phase='train' + 'A')"]
    dataroot --> trainB["trainB/<br/>(opt.phase='train' + 'B')"]
    dataroot --> testA["testA/<br/>(opt.phase='test' + 'A')"]
    dataroot --> testB["testB/<br/>(opt.phase='test' + 'B')"]
    
    trainA --> imgA1["image001.jpg"]
    trainA --> imgA2["image002.jpg"]
    trainA --> imgA3["..."]
    
    trainB --> imgB1["image001.jpg"]
    trainB --> imgB2["image002.jpg"]
    trainB --> imgB3["..."]
```

**Path Construction Code**

The directory paths are constructed in `__init__`:

```
self.dir_A = os.path.join(opt.dataroot, opt.phase + "A")  # trainA or testA
self.dir_B = os.path.join(opt.dataroot, opt.phase + "B")  # trainB or testB
```

Image discovery uses `make_dataset` from `data.image_folder`, which recursively finds all valid image files in each directory.

Sources: [data/unaligned_dataset.py:12-16](), [data/unaligned_dataset.py:26-30]()

## Initialization

The `__init__` method performs the following operations:

**Initialization Flowchart**

```mermaid
flowchart TD
    start["__init__(opt)"] --> base["BaseDataset.__init__(opt)"]
    base --> dirA["self.dir_A = os.path.join(opt.dataroot, opt.phase + 'A')"]
    dirA --> dirB["self.dir_B = os.path.join(opt.dataroot, opt.phase + 'B')"]
    
    dirB --> pathsA["self.A_paths = sorted(make_dataset(self.dir_A, opt.max_dataset_size))"]
    pathsA --> pathsB["self.B_paths = sorted(make_dataset(self.dir_B, opt.max_dataset_size))"]
    
    pathsB --> sizes["self.A_size = len(self.A_paths)<br/>self.B_size = len(self.B_paths)"]
    
    sizes --> direction{"opt.direction<br/>== 'BtoA'?"}
    direction -->|Yes| swapChannels["input_nc = opt.output_nc<br/>output_nc = opt.input_nc"]
    direction -->|No| normalChannels["input_nc = opt.input_nc<br/>output_nc = opt.output_nc"]
    
    swapChannels --> transformA["self.transform_A = get_transform(opt, grayscale=(input_nc==1))"]
    normalChannels --> transformA
    transformA --> transformB["self.transform_B = get_transform(opt, grayscale=(output_nc==1))"]
```

**Channel Configuration Logic**

The `opt.direction` parameter controls which domain is input vs output:
- `AtoB` (default): Domain A is input, Domain B is output
- `BtoA`: Domain B is input, Domain A is output

This affects whether grayscale conversion is applied to each transform based on `input_nc` and `output_nc`.

Sources: [data/unaligned_dataset.py:19-37]()

## Data Fetching (`__getitem__`)

The `__getitem__` method implements the core unpaired sampling logic:

**Data Fetching Flowchart**

```mermaid
flowchart TD
    call["__getitem__(index)"] --> selectA["A_path = self.A_paths[index % self.A_size]"]
    
    selectA --> checkSerial{"opt.serial_batches?"}
    checkSerial -->|True| seqB["index_B = index % self.B_size"]
    checkSerial -->|False| randB["index_B = random.randint(0, self.B_size - 1)"]
    
    seqB --> getB["B_path = self.B_paths[index_B]"]
    randB --> getB
    
    getB --> loadA["A_img = Image.open(A_path).convert('RGB')"]
    loadA --> loadB["B_img = Image.open(B_path).convert('RGB')"]
    
    loadB --> transA["A = self.transform_A(A_img)"]
    transA --> transB["B = self.transform_B(B_img)"]
    
    transB --> ret["return {'A': A, 'B': B,<br/>'A_paths': A_path, 'B_paths': B_path}"]
```

**Index Selection Strategy**

| Domain | Index Calculation | Purpose |
|--------|------------------|---------|
| A | `index % self.A_size` | Ensures valid index, cycles through A images |
| B (serial) | `index % self.B_size` | Creates deterministic pairing (for debugging) |
| B (random) | `random.randint(0, self.B_size - 1)` | Prevents fixed A-B mappings, enables unpaired training |

The randomization in domain B selection is critical: it ensures the model cannot memorize specific image pairs and must learn a general domain mapping.

Sources: [data/unaligned_dataset.py:39-63]()

## Dataset Length

The `__len__` method returns the maximum size of the two domains:

```python
def __len__(self):
    return max(self.A_size, self.B_size)
```

**Rationale**: Using `max()` ensures all images from both domains can be accessed during training. When the DataLoader iterates through the dataset, it will cycle through the smaller domain while exhausting the larger domain.

**Example Scenario**:
- Domain A has 1000 images
- Domain B has 1500 images
- `__len__` returns 1500
- During iteration, domain A images will be accessed multiple times (via modulo operation in `__getitem__`)
- All domain B images will be accessed exactly once (assuming random sampling)

Sources: [data/unaligned_dataset.py:65-71]()

## Length Determination

The dataset length is determined by taking the maximum size of domains A and B, ensuring that all images from both domains can potentially be used:

```python
def __len__(self):
    return max(self.A_size, self.B_size)
```

This approach handles cases where the domains have different numbers of images.

Sources: [data/unaligned_dataset.py:65-71]()

## Usage in the CycleGAN Context

The `UnalignedDataset` is primarily used with CycleGAN models, which require unpaired images from two different domains to learn domain translation. When used with the CycleGAN training pipeline, it provides random samples from both domains that are then used to train the generators and discriminators.

```mermaid
flowchart LR
    subgraph "Data Flow in CycleGAN Training"
        UnalignedDataset --> |"{'A': tensor, 'B': tensor}"| CycleGANModel["CycleGANModel.set_input()"]
        CycleGANModel --> |"Forward Pass"| G_A["Generator A→B"]
        CycleGANModel --> |"Forward Pass"| G_B["Generator B→A"]
        G_A --> |"fake_B"| D_B["Discriminator B"]
        G_B --> |"fake_A"| D_A["Discriminator A"]
        G_A --> |"fake_B"| G_B
        G_B --> |"rec_A (cycle)"| Loss["Cycle Consistency Loss"]
        G_A --> G_B --> |"rec_B (cycle)"| Loss
    end
```

During training, each batch provided by the `UnalignedDataset` contains different random pairings of images from domains A and B, which helps the model learn a more general mapping between domains rather than memorizing specific image pairs.

Sources: [data/unaligned_dataset.py:8-17]()

## Practical Considerations

When using the `UnalignedDataset`:

1. Ensure your data is organized in the correct directory structure
2. Be aware that domain A and B should contain images from visually distinct domains
3. The quality of the translation often depends on having sufficient diversity within each domain
4. The dataset applies transformations (like resizing, cropping, and normalization) as specified by options

For optimal results, make sure both domains have a good representation of the visual characteristics you want the model to learn to translate between.

---

# Page: Colorization Dataset

# Colorization Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/colorization_dataset.py](data/colorization_dataset.py)
- [data/image_folder.py](data/image_folder.py)
- [models/colorization_model.py](models/colorization_model.py)

</details>



## Purpose and Scope

The `ColorizationDataset` class is a specialized dataset implementation in the pytorch-CycleGAN-and-pix2pix codebase designed for automatic image colorization tasks. This dataset converts RGB images to Lab color space and separates them into the L channel (lightness) as input and ab channels (color information) as output. This separation enables pix2pix-based models to learn the mapping from grayscale images to colorized outputs.

The `ColorizationDataset` is required when using `--model colorization` and automatically configures the necessary parameters for colorization tasks.
</thinking>

Sources: [data/colorization_dataset.py:10-14]()

## Lab Color Space

### Lab Color Space Fundamentals

The Lab (CIELAB) color space represents images using three channels that separate luminosity from color information:

| Channel | Description | Range | Purpose in Colorization |
|---------|-------------|-------|-------------------------|
| **L** | Lightness (intensity) | 0 (black) to 100 (white) | Input to the model (grayscale information) |
| **a** | Color axis green to red | -128 to +127 | Output from the model (color prediction) |
| **b** | Color axis blue to yellow | -128 to +127 | Output from the model (color prediction) |

This color space is ideal for colorization because:
- The L channel contains all structural information from the grayscale image
- The ab channels encode only color information without luminosity
- Models can learn to predict color independently of image structure

Sources: [data/colorization_dataset.py:61-64](), [models/colorization_model.py:49-64]()

## Class Structure

### Inheritance and Dependencies

The `ColorizationDataset` class inherits from `BaseDataset` and integrates with the data loading system:

#### Class Hierarchy Diagram

```mermaid
classDiagram
    BaseDataset <|-- ColorizationDataset
    ColorizationDataset --> make_dataset : uses
    ColorizationDataset --> get_transform : uses
    ColorizationDataset --> rgb2lab : uses
    
    class BaseDataset {
        <<abstract>>
        +opt: Namespace
        +__init__(opt)
        +name() str
        +modify_commandline_options(parser, is_train)
    }
    
    class ColorizationDataset {
        +dir: str
        +AB_paths: List[str]
        +transform: Compose
        +__init__(opt)
        +__getitem__(index) Dict
        +__len__() int
        +modify_commandline_options(parser, is_train)
    }
    
    class make_dataset {
        <<function>>
        +make_dataset(dir, max_dataset_size)
    }
    
    class get_transform {
        <<function>>
        +get_transform(opt, convert)
    }
    
    class rgb2lab {
        <<skimage.color>>
        +rgb2lab(image)
    }
```

Sources: [data/colorization_dataset.py:1-10](), [data/base_dataset.py](), [data/image_folder.py:33-41]()

### Implementation Details

#### Command-Line Options Configuration

The `modify_commandline_options` static method automatically configures defaults for colorization:

```python
# Automatically set by ColorizationDataset.modify_commandline_options()
parser.set_defaults(input_nc=1, output_nc=2, direction="AtoB")
```

| Option | Value | Reason |
|--------|-------|--------|
| `input_nc` | 1 | L channel is single-channel grayscale |
| `output_nc` | 2 | ab channels are 2-channel color |
| `direction` | "AtoB" | Always grayscale (A) to color (B) |

These defaults ensure the model architecture and data loader are correctly configured for the colorization task.

Sources: [data/colorization_dataset.py:16-31]()

#### Initialization Process

The `__init__` method performs the following steps:

1. **Directory Setup**: Constructs the data directory path from `opt.dataroot` and `opt.phase` (train/test)
2. **Image Collection**: Uses `make_dataset` to recursively find all image files
3. **Configuration Validation**: Asserts that `input_nc=1`, `output_nc=2`, and `direction="AtoB"`
4. **Transform Setup**: Creates image transformations with `convert=False` (color conversion handled separately)

Sources: [data/colorization_dataset.py:33-43]()

## Data Processing Pipeline

### Complete Processing Flow

The following diagram shows the complete data processing pipeline from disk to model input:

#### Data Processing Flow Diagram

```mermaid
flowchart TD
    A["Image File on Disk"] --> B["PIL.Image.open(path)"]
    B --> C["Image.convert('RGB')"]
    C --> D["self.transform(im)"]
    D --> E["numpy.array(im)"]
    E --> F["color.rgb2lab(im)"]
    F --> G["transforms.ToTensor()(lab)"]
    G --> H["Split into channels"]
    H --> I["L channel: lab_t[[0], ...]"]
    H --> J["ab channels: lab_t[[1, 2], ...]"]
    I --> K["Normalize L: / 50.0 - 1.0"]
    J --> L["Normalize ab: / 110.0"]
    K --> M["A tensor (input)"]
    L --> N["B tensor (output)"]
    M --> O["Return dict"]
    N --> O
    
    style A fill:#f9f9f9
    style O fill:#f9f9f9
```

Sources: [data/colorization_dataset.py:45-65]()

### The __getitem__ Method

The `__getitem__` method implements the core data loading and transformation logic:

1. **Load Image**: Opens the RGB image file at the specified index
2. **Apply Transformations**: Resizes, crops, and applies augmentations (but not ToTensor/Normalize)
3. **Convert to Lab**: Uses `skimage.color.rgb2lab` to convert RGB to Lab color space
4. **Tensorize**: Converts the Lab numpy array to a PyTorch tensor
5. **Split Channels**: Separates L channel from ab channels
6. **Normalize**: Applies channel-specific normalization
7. **Return Dictionary**: Returns a dict with keys `A`, `B`, `A_paths`, and `B_paths`

Sources: [data/colorization_dataset.py:45-65]()

### Normalization Strategy

The normalization applied to Lab channels is critical for model training:

#### Normalization Parameters

| Channel | Original Range | Division Factor | Offset | Final Range | Formula |
|---------|----------------|-----------------|--------|-------------|---------|
| L | [0, 100] | 50.0 | -1.0 | [-1, 1] | `L / 50.0 - 1.0` |
| a | [-128, 127] | 110.0 | 0.0 | ≈[-1.16, 1.15] | `a / 110.0` |
| b | [-128, 127] | 110.0 | 0.0 | ≈[-1.16, 1.15] | `b / 110.0` |

The normalization ensures:
- All channels have similar value ranges for stable training
- L channel is precisely normalized to [-1, 1]
- ab channels are approximately normalized, with slight overflow to accommodate the full Lab range

Sources: [data/colorization_dataset.py:63-64]()

### Return Value Format

The `__getitem__` method returns a dictionary with the following structure:

```python
{
    "A": tensor,        # Shape: [1, H, W], normalized L channel
    "B": tensor,        # Shape: [2, H, W], normalized ab channels
    "A_paths": str,     # Path to the original image file
    "B_paths": str      # Same as A_paths (since both come from same image)
}
```

Note that both `A_paths` and `B_paths` reference the same file path, as the input and output are derived from the same RGB image.

Sources: [data/colorization_dataset.py:65]()

## Image Collection and Directory Structure

### Directory Organization

The dataset expects images to be organized in the following structure:

```
dataroot/
├── train/
│   ├── image001.jpg
│   ├── image002.png
│   └── ...
└── test/
    ├── image001.jpg
    ├── image002.png
    └── ...
```

The `opt.phase` parameter (typically "train" or "test") determines which subdirectory is used.

Sources: [data/colorization_dataset.py:40]()

### Image Discovery Process

The dataset uses `make_dataset` from `image_folder.py` to recursively discover image files:

#### Image Discovery Diagram

```mermaid
flowchart TD
    A["self.dir = os.path.join(opt.dataroot, opt.phase)"] --> B["make_dataset(self.dir, opt.max_dataset_size)"]
    B --> C["Path(dir).rglob('*')"]
    C --> D["Filter: is_file() and is_image_file()"]
    D --> E["Check extensions: .jpg, .png, .bmp, etc."]
    E --> F["Sort paths"]
    F --> G["Limit to max_dataset_size"]
    G --> H["Return List[str] of image paths"]
    H --> I["Store in self.AB_paths"]
```

Sources: [data/colorization_dataset.py:40-41](), [data/image_folder.py:33-41]()

### Supported Image Formats

The `make_dataset` function supports the following image extensions:

| Format | Extensions |
|--------|-----------|
| JPEG | `.jpg`, `.JPG`, `.jpeg`, `.JPEG` |
| PNG | `.png`, `.PNG` |
| BMP | `.bmp`, `.BMP` |
| PPM | `.ppm`, `.PPM` |
| TIFF | `.tif`, `.TIF`, `.tiff`, `.TIFF` |

Sources: [data/image_folder.py:11-26]()

## Integration with Colorization Model

### Model-Dataset Integration

The `ColorizationDataset` is designed to work with `ColorizationModel`, which inherits from `Pix2PixModel`:

#### Model-Dataset Integration Diagram

```mermaid
flowchart LR
    A["ColorizationDataset"] --> B["DataLoader"]
    B --> C["ColorizationModel.set_input()"]
    C --> D["self.real_A (L channel)"]
    C --> E["self.real_B (ab channels)"]
    D --> F["Generator forward()"]
    E --> G["Ground truth for loss"]
    F --> H["self.fake_B (predicted ab)"]
    H --> I["ColorizationModel.lab2rgb()"]
    D --> I
    E --> J["ColorizationModel.lab2rgb()"]
    D --> J
    I --> K["fake_B_rgb (visualization)"]
    J --> L["real_B_rgb (visualization)"]
```

Sources: [data/colorization_dataset.py:10-14](), [models/colorization_model.py:1-13]()

### Color Space Conversion for Visualization

The `ColorizationModel` includes a `lab2rgb` method that reverses the normalization and converts Lab back to RGB for visualization:

```python
# Denormalization formulas (inverse of dataset normalization)
AB_denorm = AB * 110.0           # ab channels: multiply by 110
L_denorm = (L + 1.0) * 50.0      # L channel: add 1, multiply by 50
```

This ensures that the visualization system can display colorized images correctly.

Sources: [models/colorization_model.py:49-64]()

## Usage Examples

### Training a Colorization Model

To train a colorization model with the `ColorizationDataset`:

```bash
python train.py \
    --dataroot ./datasets/coco \
    --name colorization_coco \
    --model colorization \
    --dataset_mode colorization
```

The `--model colorization` flag automatically sets `--dataset_mode colorization`, which selects the `ColorizationDataset` class.

### Testing a Colorization Model

To test a trained colorization model:

```bash
python test.py \
    --dataroot ./datasets/coco \
    --name colorization_coco \
    --model colorization \
    --dataset_mode colorization
```

### Automatic Configuration

When using `--model colorization`, the following defaults are automatically applied:

| Parameter | Value | Set By |
|-----------|-------|--------|
| `dataset_mode` | "colorization" | `ColorizationModel.modify_commandline_options()` |
| `input_nc` | 1 | `ColorizationDataset.modify_commandline_options()` |
| `output_nc` | 2 | `ColorizationDataset.modify_commandline_options()` |
| `direction` | "AtoB" | `ColorizationDataset.modify_commandline_options()` |

Sources: [models/colorization_model.py:15-31](), [data/colorization_dataset.py:16-31]()

## Technical Considerations

### Memory and Performance

- **Color Space Conversion**: The RGB to Lab conversion using `skimage.color.rgb2lab` is performed on CPU during data loading
- **Caching**: No automatic caching is provided; each `__getitem__` call performs the full pipeline
- **NumPy Conversion**: The conversion to numpy array and back to tensor adds overhead but is necessary for the color space transformation

### Dependencies

The `ColorizationDataset` requires the `scikit-image` library for Lab color space conversion:

```python
from skimage import color  # require skimage
```

This dependency must be installed in the environment for the dataset to function.

Sources: [data/colorization_dataset.py:4]()

### Validation

The dataset includes an assertion to validate configuration:

```python
assert opt.input_nc == 1 and opt.output_nc == 2 and opt.direction == "AtoB"
```

This ensures that the dataset is only used with compatible model configurations.

Sources: [data/colorization_dataset.py:42]()

## Usage in Practice

### SingleDataset Example

For testing a pre-trained CycleGAN model on new images:

```
python test.py --dataroot ./datasets/your_test_images --name your_trained_model --model test
```

This will load images from the specified directory using `SingleDataset` and generate translated outputs.

### ColorizationDataset Example

For training a colorization model:

```
python train.py --dataroot ./datasets/color_images --name colorization_model --model colorization
```

This will convert RGB images to Lab color space using `ColorizationDataset`, allowing the model to learn the mapping from grayscale (L) to color (ab).

Sources: [data/single_dataset.py:6-9](), [data/colorization_dataset.py:10-13]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_es.md](docs/README_es.md)
- [docs/qa.md](docs/qa.md)
- [docs/tips.md](docs/tips.md)

</details>



This document provides practical guidance for preparing datasets to train and test CycleGAN and pix2pix models. It covers downloading pre-configured datasets, organizing custom data into the required directory structures, and creating paired image datasets.

For information about dataset classes and their implementations, see [Base Dataset](#5.1), [Aligned Dataset](#5.3), [Unaligned Dataset](#5.4), and [Colorization Dataset](#5.5). For the dataset loading and batching system, see [Dataset Factory](#5.2).

---

## Pre-configured Datasets

The repository provides download scripts for several benchmark datasets that are commonly used with CycleGAN and pix2pix models. These scripts automatically download and organize datasets into the correct directory structure.

### CycleGAN Datasets

CycleGAN datasets contain unpaired images from two domains. Download them using the `download_cyclegan_dataset.sh` script:

```bash
bash ./datasets/download_cyclegan_dataset.sh <dataset_name>
```

Available datasets include:
- `maps` - Satellite images and map tiles
- `horse2zebra` - Horses and zebras
- `apple2orange` - Apples and oranges
- `summer2winter_yosemite` - Summer and winter Yosemite images
- `monet2photo`, `vangogh2photo`, `ukiyoe2photo`, `cezanne2photo` - Paintings to photos

The download script retrieves the dataset and extracts it to `./datasets/<dataset_name>/`.

**Sources:** [README.md:129-133](), [README.md:191-195]()

### pix2pix Datasets

Pix2pix datasets contain paired images where input and output are concatenated side-by-side in single image files. Download them using:

```bash
bash ./datasets/download_pix2pix_dataset.sh <dataset_name>
```

Available datasets include:
- `facades` - Building facades and their labels
- `cityscapes` - Street scenes and semantic segmentation
- `maps` - Satellite images and maps (paired version)
- `edges2shoes` - Edge maps to shoe images
- `edges2handbags` - Edge maps to handbag images

The script downloads and organizes the dataset to `./datasets/<dataset_name>/`.

**Sources:** [README.md:156-160](), [README.md:217-221]()

### Dataset Download Workflow

```mermaid
flowchart TD
    A["User runs download script"] --> B{"Dataset Type?"}
    B -->|CycleGAN| C["bash ./datasets/download_cyclegan_dataset.sh"]
    B -->|pix2pix| D["bash ./datasets/download_pix2pix_dataset.sh"]
    
    C --> E["Script downloads archive"]
    D --> E
    
    E --> F["Extract to ./datasets/<name>/"]
    
    F --> G{"Dataset Structure"}
    G -->|CycleGAN| H["trainA/, trainB/<br/>testA/, testB/"]
    G -->|pix2pix| I["train/, val/, test/<br/>with combined images"]
    
    H --> J["Ready for UnalignedDataset"]
    I --> K["Ready for AlignedDataset"]
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style J fill:#e8f5e9
    style K fill:#e8f5e9
```

**Sources:** [README.md:129-133](), [README.md:156-160]()

---

## Custom Dataset Organization

### CycleGAN Dataset Structure

CycleGAN requires unpaired images organized into separate directories for each domain. The expected directory structure is:

```
/path/to/data/
├── trainA/          # Training images from domain A
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── trainB/          # Training images from domain B
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── testA/           # Test images from domain A (optional)
│   └── ...
└── testB/           # Test images from domain B (optional)
    └── ...
```

#### Directory Structure Diagram

```mermaid
graph TB
    root["dataroot<br/>(e.g., ./datasets/mydata)"]
    
    root --> trainA["trainA/<br/>Domain A training images"]
    root --> trainB["trainB/<br/>Domain B training images"]
    root --> testA["testA/<br/>Domain A test images<br/>(optional)"]
    root --> testB["testB/<br/>Domain B test images<br/>(optional)"]
    
    trainA --> imgA1["image001.jpg"]
    trainA --> imgA2["image002.png"]
    trainA --> imgA3["..."]
    
    trainB --> imgB1["image001.jpg"]
    trainB --> imgB2["image002.png"]
    trainB --> imgB3["..."]
    
    style root fill:#f9f9f9
    style trainA fill:#e3f2fd
    style trainB fill:#e3f2fd
    style testA fill:#f3e5f5
    style testB fill:#f3e5f5
```

#### Training Command

Once organized, train with:

```bash
python train.py --dataroot /path/to/data --name mymodel --model cycle_gan
```

The `UnalignedDataset` class automatically discovers images in `trainA/` and `trainB/` directories without requiring any correspondence between them.

**Sources:** [docs/tips.md:17-18](), [README.md:140-141]()

### pix2pix Dataset Structure

Pix2pix requires paired images. There are two approaches to organizing pix2pix datasets:

#### Approach 1: Pre-combined Images

If images are already combined side-by-side (A and B concatenated horizontally):

```
/path/to/data/
├── train/           # Combined images for training
│   ├── 1.jpg       # A and B side-by-side
│   ├── 2.jpg
│   └── ...
├── val/            # Combined validation images
│   └── ...
└── test/           # Combined test images
    └── ...
```

The `AlignedDataset` class will automatically split each image down the middle to separate input A from output B.

**Sources:** [docs/tips.md:20-32]()

#### Approach 2: Separate Images Combined with Script

If you have separate images for domains A and B, organize them as:

```
/path/to/data/
├── A/
│   ├── train/
│   │   ├── 1.jpg
│   │   ├── 2.jpg
│   │   └── ...
│   ├── val/
│   │   └── ...
│   └── test/
│       └── ...
└── B/
    ├── train/
    │   ├── 1.jpg    # Must match filename in A/train/
    │   ├── 2.jpg
    │   └── ...
    ├── val/
    │   └── ...
    └── test/
        └── ...
```

**Important:** Corresponding images must have identical filenames and dimensions. For example, `/path/to/data/A/train/1.jpg` corresponds to `/path/to/data/B/train/1.jpg`.

Then combine them using:

```bash
python datasets/combine_A_and_B.py --fold_A /path/to/data/A --fold_B /path/to/data/B --fold_AB /path/to/data
```

This script creates side-by-side combined images in `/path/to/data/train/`, `/path/to/data/val/`, and `/path/to/data/test/`.

**Sources:** [docs/tips.md:20-32]()

### Creating Paired Datasets with combine_A_and_B.py

```mermaid
flowchart LR
    A["A/train/<br/>Input images"] --> C["combine_A_and_B.py"]
    B["B/train/<br/>Output images<br/>(matching filenames)"] --> C
    
    C --> D["Combined/train/<br/>Side-by-side images"]
    
    D --> E["AlignedDataset<br/>splits at middle"]
    
    E --> F["Input tensor<br/>(left half)"]
    E --> G["Output tensor<br/>(right half)"]
    
    style C fill:#f9f9f9
    style E fill:#e3f2fd
    style F fill:#c8e6c9
    style G fill:#c8e6c9
```

The `combine_A_and_B.py` script performs the following operations:
1. Reads matching image pairs from directories A and B
2. Verifies filenames match between A and B
3. Concatenates images horizontally (A on left, B on right)
4. Saves combined images to output directory
5. Preserves directory structure (train/val/test subdirectories)

**Sources:** [docs/tips.md:28-32]()

---

## Dataset Requirements

### Image Format

The dataset classes support common image formats:
- **RGB images**: `.jpg`, `.jpeg`, `.png`, `.ppm`, `.bmp`, `.pgm`, `.tif`, `.tiff`, `.webp`
- **Grayscale images**: Automatically converted to RGB unless using colorization mode

For custom data types (16-bit PNG, TIFF, hyperspectral), you need to:
1. Modify the dataset class to load your data format
2. Adjust `--input_nc` and `--output_nc` parameters to match channel counts

**Sources:** [docs/qa.md:55-62]()

### Image Size Requirements

Image dimensions must satisfy specific constraints based on the generator architecture:

| Generator Architecture | Width/Height Constraint |
|------------------------|-------------------------|
| `resnet_6blocks` | Divisible by 4 |
| `resnet_9blocks` | Divisible by 4 |
| `unet_128` | Divisible by 128 |
| `unet_256` | Divisible by 256 |

The preprocessing pipeline (controlled by `--preprocess` and `--load_size`/`--crop_size`) automatically adjusts images to meet these requirements. Even with `--preprocess none`, the system applies minimal resizing to ensure compatibility.

**Sources:** [docs/tips.md:35-36](), [docs/tips.md:42-44](), [docs/qa.md:41-45]()

### Directory Naming Conventions

```mermaid
graph TB
    subgraph "CycleGAN Conventions"
        A1["trainA = Domain A training"]
        A2["trainB = Domain B training"]
        A3["testA = Domain A test"]
        A4["testB = Domain B test"]
    end
    
    subgraph "pix2pix Conventions"
        B1["train = Training pairs"]
        B2["val = Validation pairs"]
        B3["test = Test pairs"]
    end
    
    subgraph "Colorization Special Case"
        C1["train = RGB images"]
        C2["test = RGB images"]
        C3["No A/B split needed"]
    end
    
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9
    style B1 fill:#f9f9f9
    style B2 fill:#f9f9f9
    style C1 fill:#f9f9f9
```

- **CycleGAN**: Uses `trainA`, `trainB`, `testA`, `testB` subdirectories
- **pix2pix**: Uses `train`, `val`, `test` subdirectories with combined images
- **Single-direction testing**: Uses any directory name specified by `--dataroot`

The directory structure is automatically detected by the dataset factory based on the `--dataset_mode` parameter.

**Sources:** [docs/tips.md:17-18](), [docs/tips.md:20-32]()

---

## Special Cases

### Colorization Datasets

Colorization datasets have unique preparation requirements:

**Directory Structure:**
```
/path/to/data/
├── train/          # RGB images only
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
└── test/           # RGB images only
    └── ...
```

**No combine_A_and_B.py needed**: The `ColorizationDataset` class automatically converts RGB images to Lab color space at runtime, separating the L channel (grayscale input) from ab channels (color output).

**Training Command:**
```bash
python train.py --dataroot /path/to/data --name colorization_model \
    --model colorization --dataset_mode colorization \
    --input_nc 1 --output_nc 2
```

**Sources:** [docs/tips.md:53-54](), [README.md:180]()

### Single-direction Testing Dataset

When testing a pre-trained model in only one direction (e.g., domain A to B only), use the `single` dataset mode:

**Directory Structure:**
```
/path/to/images/
├── image1.jpg
├── image2.jpg
└── ...
```

**Testing Command:**
```bash
python test.py --dataroot /path/to/images --name model_name \
    --model test --dataset_mode single
```

The `--model test` flag automatically sets `--dataset_mode single`, which loads images from a single directory without requiring domain separation.

**Sources:** [README.md:200-203]()

### Custom Data Types

For non-RGB/grayscale data (e.g., 16-bit PNG, TIFF, hyperspectral images), follow these steps:

1. **Set channel parameters:**
   ```bash
   --input_nc <num_input_channels> --output_nc <num_output_channels>
   ```

2. **Modify the data loader:**
   - For aligned datasets: Modify image loading at [data/aligned_dataset.py:41]()
   - For unaligned datasets: Modify image loading at [data/unaligned_dataset.py:57]()

3. **Write custom dataset class (recommended):**
   - Use [data/template_dataset.py]() as a starting point
   - Implement custom `__getitem__` method to load your data format
   - Register with `--dataset_mode custom_name`

**Sources:** [docs/qa.md:55-62](), [README.md:257]()

---

## Dataset Preparation Checklist

### For CycleGAN (Unpaired Translation)

| Step | Action | Command/Path |
|------|--------|--------------|
| 1 | Create directory structure | `dataroot/trainA/`, `dataroot/trainB/` |
| 2 | Place domain A images | `dataroot/trainA/*.jpg` |
| 3 | Place domain B images | `dataroot/trainB/*.jpg` |
| 4 | (Optional) Add test images | `dataroot/testA/`, `dataroot/testB/` |
| 5 | Verify image formats | RGB or grayscale |
| 6 | Train | `python train.py --dataroot <path> --model cycle_gan` |

### For pix2pix (Paired Translation)

| Step | Action | Command/Path |
|------|--------|--------------|
| 1 | Create separate A/B directories | `A/train/`, `B/train/` |
| 2 | Ensure matching filenames | Same names in A and B |
| 3 | Ensure matching dimensions | Same size in A and B |
| 4 | Combine images | `python datasets/combine_A_and_B.py --fold_A A --fold_B B --fold_AB output` |
| 5 | Verify combined structure | `output/train/`, `output/test/` |
| 6 | Train | `python train.py --dataroot output --model pix2pix` |

### For Colorization

| Step | Action | Command/Path |
|------|--------|--------------|
| 1 | Create RGB image directory | `dataroot/train/` |
| 2 | Place RGB images | `dataroot/train/*.jpg` |
| 3 | Train | `python train.py --dataroot <path> --model colorization --dataset_mode colorization` |

**Sources:** [docs/tips.md:17-18](), [docs/tips.md:20-32](), [docs/tips.md:53-54]()

---

## Troubleshooting

### "ValueError: empty range for randrange()"

This error occurs when input images are smaller than the `--crop_size` parameter. 

**Solutions:**
- Use preprocessing that resizes images: `--preprocess resize_and_crop` or `--preprocess scale_width_and_crop`
- Ensure `--load_size >= --crop_size`
- Reduce `--crop_size` to fit your image dimensions

**Sources:** [docs/qa.md:41-45]()

### Images Not Found

Verify that:
- Directory names match expected conventions (`trainA`/`trainB` for CycleGAN, `train` for pix2pix)
- Image extensions are supported (`.jpg`, `.png`, etc.)
- File permissions allow reading
- The `--dataroot` path is correct

### Paired Images Size Mismatch

For pix2pix, corresponding images must have identical dimensions:
- Check that `A/train/image.jpg` and `B/train/image.jpg` have the same width and height
- Use image processing tools to resize if needed before combining

**Sources:** [docs/tips.md:23-25]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This page documents the training process for models in the pytorch-CycleGAN-and-pix2pix framework. We'll cover how to train both CycleGAN (for unpaired image translation) and pix2pix (for paired image translation) models, explain the training script, configuration options, and monitoring capabilities.

For testing and inference information, see [Testing](#6).

## Training Workflow Overview

The training process follows a standardized workflow implemented in the main training script, which handles various models and datasets through a unified interface.

```mermaid
flowchart TD
    A["train.py"] --> B["Parse Options\n(TrainOptions)"]
    B --> C["Create Dataset\n(create_dataset)"]
    C --> D["Create Model\n(create_model)"]
    D --> E["Setup Model\n(model.setup)"]
    E --> F["Create Visualizer\n(Visualizer)"]
    F --> G["Training Loop"]
    
    subgraph "Training Loop"
        H["Update Learning Rate\n(model.update_learning_rate)"] --> I["Load Batch\n(data from dataset)"]
        I --> J["Set Input\n(model.set_input)"] 
        J --> K["Optimize Parameters\n(model.optimize_parameters)"]
        K --> L["Visualize Results\n(if display_freq iterations)"]
        L --> M["Print Losses\n(if print_freq iterations)"]
        M --> N["Save Latest Model\n(if save_latest_freq iterations)"]
        N --> O["Save Epoch Model\n(if save_epoch_freq epochs)"]
        O --> H
    end
```

Sources: [train.py:27-77]()

## Training Script

The main training script (`train.py`) orchestrates the entire training process. It performs the following steps:

1. Parse command-line options using `TrainOptions`
2. Create a dataset based on the specified dataset mode
3. Create a model based on the specified model type
4. Set up the model (load networks, create schedulers)
5. Create a visualizer for displaying/saving results
6. Execute the training loop:
   - For each epoch:
     - Update learning rates
     - For each batch:
       - Process input data
       - Optimize model parameters
       - Visualize results periodically
       - Print losses periodically
       - Save model checkpoints periodically

Sources: [train.py:1-77]()

## Command-Line Usage

The training script can be invoked directly from the command line with various arguments:

```
# Train a CycleGAN model
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan

# Train a pix2pix model
python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

Sources: [train.py:11-15]()

## Training Options

The framework provides a comprehensive set of training options through `TrainOptions`, which inherits from `BaseOptions`. These options control various aspects of the training process including visualization, checkpointing, and optimization parameters.

### Key Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| n_epochs | int | 100 | Number of epochs with initial learning rate |
| n_epochs_decay | int | 100 | Number of epochs to linearly decay learning rate to zero |
| lr | float | 0.0002 | Initial learning rate for Adam optimizer |
| beta1 | float | 0.5 | Momentum term of Adam optimizer |
| gan_mode | str | 'lsgan' | GAN objective type (vanilla, lsgan, wgangp) |
| pool_size | int | 50 | Size of image buffer for previously generated images |
| lr_policy | str | 'linear' | Learning rate policy (linear, step, plateau, cosine) |
| batch_size | int | - | Number of images per batch (defined in BaseOptions) |
| continue_train | bool | False | Continue training from latest checkpoint |
| epoch_count | int | 1 | Starting epoch count |

### Visualization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| display_freq | int | 400 | Frequency of showing training results on screen |
| display_id | int | 1 | Window ID of the Visdom web display |
| display_server | str | "http://localhost" | Visdom server address |
| display_port | int | 8097 | Visdom server port |
| update_html_freq | int | 1000 | Frequency of saving training results to HTML |
| print_freq | int | 100 | Frequency of showing training results on console |
| no_html | bool | False | Disable saving intermediate results to HTML |

### Checkpointing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| save_latest_freq | int | 5000 | Frequency of saving the latest model (iterations) |
| save_epoch_freq | int | 5 | Frequency of saving checkpoints at the end of epochs |
| save_by_iter | bool | False | Whether to save model by iteration instead of epoch |

Sources: [options/train_options.py:1-40]()

## Training Loop Details

The training loop is the core of the training process, handling batches of data, model optimization, visualization, and checkpointing.

```mermaid
flowchart LR
    subgraph "Training Loop Components"
        A["Outer Loop\n(Epochs)"] --> B["Inner Loop\n(Batches)"]
        
        B --> C["Data Loading"]
        C --> D["Model Optimization"]
        D --> E["Visualization"]
        E --> F["Loss Tracking"]
        F --> G["Checkpointing"]
    end
    
    subgraph "Model Optimization Flow"
        H["model.set_input()"] --> I["model.optimize_parameters()"]
        I --> J["Forward Pass"]
        J --> K["Loss Calculation"]
        K --> L["Backward Pass"]
        L --> M["Parameter Update"]
    end
```

### Key Loop Components:

1. **Epoch Management**:
   - Tracks current epoch and iterations
   - Updates learning rate at the beginning of each epoch
   - Times duration of each epoch

2. **Batch Processing**:
   - Loads batches from the dataset
   - Calls `model.set_input(data)` to preprocess the batch
   - Calls `model.optimize_parameters()` to update model weights

3. **Visualization**:
   - Displays current results every `display_freq` iterations
   - Uses the `Visualizer` class to show results in Visdom or HTML

4. **Loss Reporting**:
   - Prints current losses every `print_freq` iterations
   - Plots loss curves if Visdom is enabled

5. **Checkpointing**:
   - Saves latest model every `save_latest_freq` iterations
   - Saves epoch checkpoints every `save_epoch_freq` epochs

Sources: [train.py:38-77]()

## Monitoring Training Progress

The framework provides several ways to monitor training progress:

1. **Console Output**: Regular updates on losses and timing are printed to the console during training.

2. **Visdom Visualization**: A web-based visualization interface that shows:
   - Generated images during training
   - Loss curves over time
   
   To use Visdom:
   - Start the Visdom server: `python -m visdom.server`
   - Access the interface at `http://localhost:8097` in your browser

3. **HTML Results**: Training samples and results are saved to an HTML page for easy viewing.
   - Located at `[checkpoints_dir]/[name]/web/`
   - Updated every `update_html_freq` iterations

Sources: [train.py:54-64]()

## Model Saving and Resuming

The framework provides robust model saving and resuming capabilities:

### Automatic Checkpointing

Models are automatically saved at two intervals:
1. Every `save_latest_freq` iterations (saved as `latest`)
2. Every `save_epoch_freq` epochs (saved with epoch number)

### Resuming Training

To resume training from a checkpoint:
- Use the `--continue_train` flag
- The system will automatically load the latest checkpoint
- Use `--epoch_count` to specify the starting epoch count

Example:
```
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --continue_train
```

Sources: [train.py:66-75](), [options/train_options.py:22-27]()

## Training Different Models

The framework supports training different models by specifying the `--model` option. The two main models are:

```mermaid
flowchart TD
    subgraph "Training Different Models"
        A["train.py"] --> B{{"--model"}}
        B -->|"cycle_gan"| C["CycleGAN Model"]
        B -->|"pix2pix"| D["Pix2Pix Model"]
        
        C --> E["Unpaired Image Translation"]
        C --> F["Dual Generators & Discriminators"]
        C --> G["Cycle Consistency Loss"]
        
        D --> H["Paired Image Translation"]
        D --> I["Single Generator & Discriminator"]
        D --> J["Conditional GAN Loss + L1 Loss"]
    end
```

### CycleGAN Training

CycleGAN is designed for unpaired image-to-image translation with these key characteristics:
- Two generators: G_A (A→B) and G_B (B→A)
- Two discriminators: D_A and D_B
- Cycle consistency loss to enforce bijective mapping
- Identity loss (optional) for color preservation

Example:
```
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra_cyclegan --model cycle_gan
```

### Pix2Pix Training

Pix2Pix is designed for paired image-to-image translation:
- One generator: G
- One discriminator: D
- Conditional GAN loss
- L1 loss for output-target similarity

Example:
```
python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

Sources: [train.py:11-15]()

## Best Practices for Training

### Hyperparameter Selection

- Learning rate (`--lr`): 0.0002 works well for most cases
- Batch size (`--batch_size`): Limited by GPU memory, typically 1-8
- Number of epochs: Start with 100 + 100 decay epochs
- GAN mode (`--gan_mode`): 'lsgan' is stable for most applications

### GPU Usage

- The framework automatically uses GPU if available
- Use `--gpu_ids` to specify which GPUs to use (e.g., `--gpu_ids 0,1`)
- For multi-GPU training, larger batch sizes are more efficient

### Memory Optimization

- If running out of memory, try:
  - Reducing `--batch_size`
  - Using a smaller network (`--netG resnet_6blocks` instead of `resnet_9blocks`)
  - Reducing image size (`--load_size` and `--crop_size`)

### Data Preparation

- Ensure training data is properly prepared (see [Dataset Preparation](#4.4))
- For CycleGAN: Use `--dataset_mode unaligned`
- For Pix2Pix: Use `--dataset_mode aligned`

Sources: [train.py:1-20](), [options/train_options.py:29-37]()

## Learning Rate Scheduling

The framework supports multiple learning rate scheduling policies:

```mermaid
flowchart LR
    A["Learning Rate Policies\n(--lr_policy)"] --> B["linear"]
    A --> C["step"]
    A --> D["plateau"]
    A --> E["cosine"]
    
    B --> F["Linear decay\nafter n_epochs"]
    C --> G["Step decay every\nlr_decay_iters"]
    D --> H["Reduce on\nplateau"]
    E --> I["Cosine annealing"]
```

- **Linear**: Default policy that linearly decays learning rate to zero over `n_epochs_decay`
- **Step**: Decays by a gamma factor every `lr_decay_iters` iterations
- **Plateau**: Reduces learning rate when metrics stop improving
- **Cosine**: Follows cosine annealing schedule

Sources: [options/train_options.py:36-37]()

## Related Pages

- For model details, see [Models](#2)
- For network architecture details, see [Network Architecture](#3)
- For dataset information, see [Datasets](#4)
- For testing and inference, see [Testing](#6)
- For visualization tools, see [Visualization](#7)

---

# Page: Training Script

# Training Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

The training script ([train.py:1-88]()) is the primary entry point for training image-to-image translation models in the repository. It orchestrates the complete training workflow by coordinating dataset loading, model instantiation, network optimization, visualization, loss logging, and checkpoint persistence. This document covers the script's execution flow, initialization sequence, training loop structure, and checkpoint management.

For configuration of training parameters, see [Training Options](#2.2). For distributed training implementation details, see [Distributed Training](#6.2). For the underlying model implementations being trained, see [Models](#3).

**Sources:** [train.py:1-88]()

---

## Script Overview

The training script implements a standard training pipeline that supports multiple model types (CycleGAN, pix2pix, colorization) and dataset modes (aligned, unaligned, single). The script is designed to be model-agnostic, relying on polymorphism through the `BaseModel` interface to handle model-specific training logic.

Key responsibilities include:

| Responsibility | Implementation |
|---------------|----------------|
| Configuration | Parse command-line arguments via `TrainOptions` |
| Dataset Creation | Create dataset using factory pattern via `create_dataset()` |
| Model Instantiation | Create model using factory pattern via `create_model()` |
| Visualization | Initialize `Visualizer` for monitoring |
| Training Loop | Execute nested epoch and iteration loops |
| Optimization | Call `model.optimize_parameters()` each iteration |
| Checkpoint Saving | Periodically save model weights |
| Learning Rate Scheduling | Update learning rates at epoch boundaries |
| Distributed Training | Initialize and cleanup DDP when using multiple GPUs |

**Sources:** [train.py:1-88]()

---

## Execution Flow

The following diagram illustrates the complete execution sequence from script startup to training completion:

```mermaid
flowchart TD
    Start["Script Entry<br/>__main__"] --> ParseOpt["TrainOptions().parse()<br/>Parse command-line args"]
    ParseOpt --> InitDDP["init_ddp()<br/>Initialize distributed training"]
    InitDDP --> CreateDataset["create_dataset(opt)<br/>Factory creates dataset"]
    CreateDataset --> CreateModel["create_model(opt)<br/>Factory creates model"]
    CreateModel --> ModelSetup["model.setup(opt)<br/>Load networks, create schedulers"]
    ModelSetup --> CreateViz["Visualizer(opt)<br/>Initialize monitoring"]
    
    CreateViz --> EpochLoop{"Epoch Loop<br/>epoch_count to<br/>n_epochs + n_epochs_decay"}
    
    EpochLoop -->|For each epoch| ResetViz["visualizer.reset()<br/>Reset accumulator"]
    ResetViz --> SetEpoch["dataset.set_epoch(epoch)<br/>For DistributedSampler"]
    SetEpoch --> IterLoop{"Iteration Loop<br/>For each batch in dataset"}
    
    IterLoop -->|For each batch| SetInput["model.set_input(data)<br/>Unpack data"]
    SetInput --> Optimize["model.optimize_parameters()<br/>Forward + Backward + Update"]
    
    Optimize --> CheckDisplay{"total_iters %<br/>display_freq == 0?"}
    CheckDisplay -->|Yes| ComputeVis["model.compute_visuals()"]
    ComputeVis --> DisplayRes["visualizer.display_current_results()"]
    DisplayRes --> CheckPrint
    CheckDisplay -->|No| CheckPrint
    
    CheckPrint{"total_iters %<br/>print_freq == 0?"}
    CheckPrint -->|Yes| GetLosses["model.get_current_losses()"]
    GetLosses --> PrintLosses["visualizer.print_current_losses()"]
    PrintLosses --> PlotLosses["visualizer.plot_current_losses()"]
    PlotLosses --> CheckSave
    CheckPrint -->|No| CheckSave
    
    CheckSave{"total_iters %<br/>save_latest_freq == 0?"}
    CheckSave -->|Yes| SaveLatest["model.save_networks('latest')"]
    SaveLatest --> IterLoop
    CheckSave -->|No| IterLoop
    
    IterLoop -->|End of epoch| UpdateLR["model.update_learning_rate()<br/>Step schedulers"]
    UpdateLR --> CheckEpochSave{"epoch %<br/>save_epoch_freq == 0?"}
    CheckEpochSave -->|Yes| SaveEpoch["model.save_networks(epoch)"]
    SaveEpoch --> EpochLoop
    CheckEpochSave -->|No| EpochLoop
    
    EpochLoop -->|All epochs done| Cleanup["cleanup_ddp()<br/>Destroy process group"]
    Cleanup --> End["Training Complete"]
```

**Sources:** [train.py:30-88]()

---

## Initialization Phase

The initialization phase sets up all components required for training. This occurs before the training loop begins.

### Component Creation Sequence

```mermaid
graph LR
    A["TrainOptions"] --> B["parse()"]
    B --> C["opt object"]
    
    C --> D["init_ddp()"]
    D --> E["opt.device"]
    
    E --> F["create_dataset(opt)"]
    F --> G["dataset instance"]
    
    C --> H["create_model(opt)"]
    H --> I["model instance"]
    
    I --> J["model.setup(opt)"]
    J --> K["Networks loaded<br/>Schedulers created"]
    
    C --> L["Visualizer(opt)"]
    L --> M["visualizer instance"]
    
    G --> N["Training Loop"]
    K --> N
    M --> N
```

**Sources:** [train.py:30-39]()

### Initialization Steps

| Step | Line | Function | Purpose |
|------|------|----------|---------|
| 1 | 31 | `TrainOptions().parse()` | Parse command-line arguments and set training configuration |
| 2 | 32 | `init_ddp()` | Initialize distributed data parallel training, returns device |
| 3 | 33 | `create_dataset(opt)` | Instantiate dataset based on `opt.dataset_mode` |
| 4 | 37 | `create_model(opt)` | Instantiate model based on `opt.model` |
| 5 | 38 | `model.setup(opt)` | Initialize networks, load checkpoints if resuming, create optimizers and schedulers |
| 6 | 39 | `Visualizer(opt)` | Create visualizer for logging and result display |
| 7 | 40 | `total_iters = 0` | Initialize global iteration counter |

**Key Variables:**

- `opt`: Training options object containing all configuration parameters
- `opt.device`: CUDA device assigned by DDP (e.g., `cuda:0`)
- `dataset`: PyTorch Dataset wrapped in DataLoader
- `dataset_size`: Total number of training images
- `model`: Model instance (CycleGANModel, Pix2PixModel, etc.)
- `visualizer`: Visualizer instance for monitoring
- `total_iters`: Global iteration counter across all epochs

**Sources:** [train.py:30-40]()

---

## Training Loop Structure

The training loop consists of two nested loops: an outer epoch loop and an inner iteration loop over batches.

### Loop Structure Diagram

```mermaid
flowchart TD
    Init["total_iters = 0"] --> OuterLoop["Outer Loop:<br/>for epoch in range(epoch_count,<br/>n_epochs + n_epochs_decay + 1)"]
    
    OuterLoop --> EpochStart["epoch_start_time = time.time()<br/>epoch_iter = 0<br/>visualizer.reset()"]
    
    EpochStart --> CheckDist{"Dataset has<br/>set_epoch()?"}
    CheckDist -->|Yes| SetEpoch["dataset.set_epoch(epoch)<br/>Shuffle for DistributedSampler"]
    CheckDist -->|No| InnerLoop
    SetEpoch --> InnerLoop
    
    InnerLoop["Inner Loop:<br/>for i, data in enumerate(dataset)"]
    
    InnerLoop --> Timers["iter_start_time = time.time()<br/>Compute t_data if needed"]
    Timers --> UpdateCounters["total_iters += batch_size<br/>epoch_iter += batch_size"]
    UpdateCounters --> SetInput["model.set_input(data)"]
    SetInput --> Optimize["model.optimize_parameters()"]
    
    Optimize --> PeriodicOps["Periodic Operations:<br/>- Display visuals<br/>- Print losses<br/>- Save checkpoints"]
    
    PeriodicOps --> UpdateTimer["iter_data_time = time.time()"]
    UpdateTimer --> InnerLoop
    
    InnerLoop -->|Epoch complete| UpdateLR["model.update_learning_rate()"]
    UpdateLR --> SaveModel["Save model if epoch %<br/>save_epoch_freq == 0"]
    SaveModel --> PrintTime["Print epoch time"]
    PrintTime --> OuterLoop
    
    OuterLoop -->|All epochs done| Done["cleanup_ddp()"]
```

**Sources:** [train.py:41-87]()

### Loop Variables

| Variable | Scope | Purpose | Update Frequency |
|----------|-------|---------|------------------|
| `epoch` | Outer loop | Current epoch number | Once per epoch |
| `total_iters` | Global | Total iterations across all epochs | Every batch |
| `epoch_iter` | Epoch | Iterations within current epoch | Every batch |
| `epoch_start_time` | Epoch | Timestamp for epoch duration calculation | Once per epoch |
| `iter_start_time` | Iteration | Timestamp for iteration computation time | Every batch |
| `iter_data_time` | Iteration | Timestamp for data loading time measurement | Every batch |

**Sources:** [train.py:40-76]()

---

## Core Training Operations

Each iteration performs several key operations in sequence.

### Per-Iteration Operations

```mermaid
graph TD
    A["Batch Data"] --> B["model.set_input(data)"]
    B --> C["Unpack data into model.real_A, model.real_B, etc."]
    
    C --> D["model.optimize_parameters()"]
    
    D --> E["Forward Pass"]
    E --> F["Compute Losses"]
    F --> G["Backward Pass"]
    G --> H["Optimizer Steps"]
    
    H --> I{"Check Display<br/>Frequency"}
    I -->|Display time| J["model.compute_visuals()"]
    J --> K["visualizer.display_current_results()"]
    K --> L["Save to HTML/W&B"]
    
    I -->|Skip| M{"Check Print<br/>Frequency"}
    L --> M
    
    M -->|Print time| N["model.get_current_losses()"]
    N --> O["visualizer.print_current_losses()"]
    O --> P["visualizer.plot_current_losses()"]
    
    M -->|Skip| Q{"Check Save<br/>Frequency"}
    P --> Q
    
    Q -->|Save time| R["model.save_networks()"]
    R --> S["Continue to Next Batch"]
    Q -->|Skip| S
```

**Sources:** [train.py:50-76]()

### Operation Details

**1. Data Input** ([train.py:57]())
```
model.set_input(data)
```
- Unpacks batch dictionary from dataset
- Moves tensors to GPU
- Stores in model attributes (e.g., `self.real_A`, `self.real_B`)

**2. Optimization** ([train.py:58]())
```
model.optimize_parameters()
```
- Executes model-specific training logic
- For CycleGAN: trains discriminators D_A and D_B, then generators G_A and G_B
- For pix2pix: trains discriminator D, then generator G
- Includes forward pass, loss computation, backward pass, and optimizer steps

**3. Visualization** ([train.py:60-63]())
```
if total_iters % opt.display_freq == 0:
    save_result = total_iters % opt.update_html_freq == 0
    model.compute_visuals()
    visualizer.display_current_results(...)
```
- Frequency controlled by `opt.display_freq` (default: 400 iterations)
- `compute_visuals()` prepares displayable images
- `display_current_results()` logs to W&B and/or saves HTML
- HTML saving controlled by `opt.update_html_freq`

**4. Loss Logging** ([train.py:65-69]())
```
if total_iters % opt.print_freq == 0:
    losses = model.get_current_losses()
    visualizer.print_current_losses(...)
    visualizer.plot_current_losses(...)
```
- Frequency controlled by `opt.print_freq` (default: 100 iterations)
- Prints losses to console
- Logs scalar values to W&B if enabled

**5. Checkpoint Saving** ([train.py:71-74]())
```
if total_iters % opt.save_latest_freq == 0:
    model.save_networks(save_suffix)
```
- Frequency controlled by `opt.save_latest_freq` (default: 5000 iterations)
- Saves with suffix "latest" or "iter_{total_iters}" if `opt.save_by_iter` is enabled

**Sources:** [train.py:57-74]()

---

## Checkpoint Management

The script implements two checkpoint saving strategies: iteration-based and epoch-based.

### Checkpoint Saving Strategy

```mermaid
graph TD
    A["Training Progress"] --> B{"Iteration-based<br/>Check"}
    A --> C{"Epoch-based<br/>Check"}
    
    B -->|"total_iters %<br/>save_latest_freq == 0"| D["Save During Epoch"]
    D --> E{"opt.save_by_iter?"}
    E -->|Yes| F["Save as 'iter_{total_iters}'"]
    E -->|No| G["Save as 'latest'"]
    
    C -->|"epoch %<br/>save_epoch_freq == 0"| H["Save at Epoch End"]
    H --> I["Save as 'latest'"]
    I --> J["Save as epoch number"]
    
    F --> K["Checkpoints:<br/>- {epoch}_net_G.pth<br/>- {epoch}_net_D.pth<br/>- {epoch}_opt.txt"]
    G --> K
    I --> K
    J --> K
```

**Sources:** [train.py:71-84]()

### Checkpoint Types

| Type | When | Suffix | Purpose | Line |
|------|------|--------|---------|------|
| Iteration checkpoint | Every `save_latest_freq` iterations | `iter_{total_iters}` or `latest` | Resume mid-epoch, protect against crashes | 71-74 |
| Epoch checkpoint | Every `save_epoch_freq` epochs | `latest` and `{epoch}` | Long-term storage, model selection | 80-83 |

**File Naming Convention:**

For a CycleGAN model at epoch 10, iteration 50000:
- `10_net_G_A.pth` - Generator A weights
- `10_net_G_B.pth` - Generator B weights
- `10_net_D_A.pth` - Discriminator A weights
- `10_net_D_B.pth` - Discriminator B weights
- `latest_net_G_A.pth` - Latest Generator A weights
- `iter_50000_net_G_A.pth` - Generator A at iteration 50000 (if `save_by_iter`)

**Checkpoint Location:** Saved in `./checkpoints/{opt.name}/` directory.

**Sources:** [train.py:71-84]()

### Resume Training

To resume a previously interrupted training session:

```bash
python train.py --dataroot ./datasets/horse2zebra \
                --name horse2zebra_cyclegan \
                --model cycle_gan \
                --continue_train \
                --epoch_count 50
```

The `--continue_train` flag loads the latest checkpoint, and `--epoch_count` specifies which epoch to resume from.

**Sources:** [train.py:9]()

---

## Command-Line Usage

### Basic Training Examples

**CycleGAN Training:**
```bash
python train.py --dataroot ./datasets/maps \
                --name maps_cyclegan \
                --model cycle_gan
```

**Pix2Pix Training:**
```bash
python train.py --dataroot ./datasets/facades \
                --name facades_pix2pix \
                --model pix2pix \
                --direction BtoA
```

**Colorization Training:**
```bash
python train.py --dataroot ./datasets/imagenet \
                --name imagenet_colorization \
                --model colorization
```

**Sources:** [train.py:11-16]()

### Common Options

| Option | Description | Default |
|--------|-------------|---------|
| `--dataroot` | Path to dataset directory | Required |
| `--name` | Experiment name (creates ./checkpoints/{name}/) | Required |
| `--model` | Model type: `cycle_gan`, `pix2pix`, `colorization` | `cycle_gan` |
| `--gpu_ids` | GPU IDs to use (e.g., 0,1,2) | `0` |
| `--batch_size` | Batch size | `1` |
| `--n_epochs` | Number of epochs with initial learning rate | `100` |
| `--n_epochs_decay` | Number of epochs to linearly decay learning rate | `100` |
| `--lr` | Initial learning rate | `0.0002` |
| `--continue_train` | Resume from latest checkpoint | `False` |
| `--epoch_count` | Starting epoch for resuming | `1` |

For complete option list, see [Training Options](#2.2).

**Sources:** [train.py:17]()

---

## Timing and Performance Monitoring

The script tracks two types of timing information per iteration:

### Timing Metrics

| Metric | Variable | Measurement | Purpose |
|--------|----------|-------------|---------|
| Data loading time | `t_data` | `iter_start_time - iter_data_time` | Identify data loading bottlenecks |
| Computation time | `t_comp` | `(time.time() - iter_start_time) / batch_size` | Track per-sample processing time |
| Epoch time | Computed | `time.time() - epoch_start_time` | Monitor overall epoch duration |

These metrics are printed at `print_freq` intervals and help identify performance bottlenecks.

**Sources:** [train.py:43, 51-53, 67-68, 85]()

---

## Distributed Training Integration

The script supports distributed data parallel (DDP) training across multiple GPUs.

### DDP Initialization and Cleanup

```mermaid
graph LR
    A["Script Start"] --> B["init_ddp()"]
    B --> C{"WORLD_SIZE > 1?"}
    C -->|Yes| D["Initialize DDP<br/>Set rank, device"]
    C -->|No| E["Single GPU mode<br/>device = cuda:0"]
    D --> F["Training Loop"]
    E --> F
    F --> G["Training Complete"]
    G --> H["cleanup_ddp()"]
    H --> I{"DDP enabled?"}
    I -->|Yes| J["dist.destroy_process_group()"]
    I -->|No| K["No cleanup needed"]
    J --> L["Script Exit"]
    K --> L
```

**Sources:** [train.py:27, 32, 87]()

### DDP-Specific Considerations

**1. DistributedSampler Epoch Setting** ([train.py:46-48]())
```python
if hasattr(dataset, "set_epoch"):
    dataset.set_epoch(epoch)
```
- Required for proper shuffling across epochs in distributed training
- Ensures each GPU sees different data shards each epoch

**2. Single-Process Checkpointing**
- Only rank 0 saves checkpoints to avoid file conflicts
- Implemented in `model.save_networks()` (see [Base Model](#3.1))

**3. Batch Size Scaling**
- `total_iters` incremented by `batch_size` accounts for effective batch size across GPUs
- Each GPU processes `batch_size` samples, so effective batch = `batch_size * world_size`

For detailed DDP implementation, see [Distributed Training](#6.2).

**Sources:** [train.py:32, 46-48, 55-56, 87]()

---

## Training Loop Control Flow

The following table summarizes the control flow and frequency of operations:

| Operation | Frequency Expression | Typical Default | Lines |
|-----------|---------------------|-----------------|-------|
| Set input | Every iteration | N/A | 57 |
| Optimize parameters | Every iteration | N/A | 58 |
| Display visuals | `total_iters % display_freq == 0` | Every 400 iterations | 60-63 |
| Print losses | `total_iters % print_freq == 0` | Every 100 iterations | 65-69 |
| Save latest checkpoint | `total_iters % save_latest_freq == 0` | Every 5000 iterations | 71-74 |
| Update learning rate | Every epoch | N/A | 78 |
| Save epoch checkpoint | `epoch % save_epoch_freq == 0` | Every epoch | 80-83 |

**Sources:** [train.py:50-85]()

---

## Error Handling and Robustness

While the script does not implement explicit try-catch blocks, it provides robustness through:

**1. Checkpoint Frequency**
- Frequent `save_latest_freq` saves allow recovery from crashes
- Can resume with `--continue_train --epoch_count {last_epoch}`

**2. Distributed Training Cleanup**
- `cleanup_ddp()` ensures proper process group destruction
- Prevents hanging processes in multi-GPU scenarios

**3. Dataset Validation**
- `len(dataset)` computed and printed at startup
- Helps identify dataset loading issues early

**Sources:** [train.py:34-35, 87]()

---

## Integration with Other Components

The training script interfaces with multiple subsystems:

```mermaid
graph TD
    TrainScript["train.py"] --> TrainOpt["TrainOptions"]
    TrainScript --> DataFactory["data.create_dataset()"]
    TrainScript --> ModelFactory["models.create_model()"]
    TrainScript --> Viz["Visualizer"]
    TrainScript --> DDP["init_ddp() / cleanup_ddp()"]
    
    TrainOpt --> BaseOpt["BaseOptions"]
    
    DataFactory --> Dataset["AlignedDataset<br/>UnalignedDataset<br/>ColorizationDataset"]
    
    ModelFactory --> Models["CycleGANModel<br/>Pix2PixModel<br/>ColorizationModel"]
    
    Models --> BaseModel["BaseModel"]
    BaseModel --> Networks["networks.py"]
    
    Viz --> WandB["Weights & Biases"]
    Viz --> HTML["HTML Reports"]
    
    Dataset --> DataLoader["PyTorch DataLoader"]
    DataLoader --> TrainScript
```

**Component References:**
- **Options System**: See [Configuration System](#2) and [Training Options](#2.2)
- **Dataset Factory**: See [Dataset Factory](#5.2)
- **Model Factory**: See [Models](#3) and [Base Model](#3.1)
- **Visualizer**: See [Visualizer](#8.1)
- **Distributed Training**: See [Distributed Training](#6.2)

**Sources:** [train.py:23-27, 31-39]()

---

## Summary

The training script ([train.py:1-88]()) serves as the primary orchestrator for model training, implementing a clean separation of concerns through factory patterns and polymorphism. Key architectural decisions include:

- **Factory Pattern**: Model and dataset creation delegated to factory functions
- **Polymorphism**: Model-agnostic training loop using `BaseModel` interface
- **Modularity**: Visualization, optimization, and checkpointing encapsulated in respective classes
- **Distributed Support**: DDP initialization and cleanup with minimal code changes
- **Configurability**: All behavior controlled through command-line options

The script's design allows new models and datasets to be added without modifying the training loop, adhering to the open-closed principle.

**Sources:** [train.py:1-88]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/base_model.py](models/base_model.py)
- [options/train_options.py](options/train_options.py)
- [train.py](train.py)
- [util/util.py](util/util.py)

</details>



This document explains the distributed data parallel (DDP) training capabilities in the repository, which enable multi-GPU training for faster model convergence. The system uses PyTorch's `DistributedDataParallel` to replicate models across multiple GPUs and synchronize gradients during backpropagation. For general training information without distributed setup, see [Training Script](#6.1).

---

## Overview

The repository supports distributed training through PyTorch's native DDP implementation with the NCCL backend for efficient GPU communication. When distributed training is enabled, each GPU runs a separate process that:

- Maintains its own copy of the model with synchronized parameters
- Processes a unique shard of the training dataset
- Synchronizes gradients during backpropagation
- Coordinates checkpoint saving through the rank 0 process only

Distributed training is automatically detected via environment variables and requires no code changes beyond launching with a distributed runner like `torchrun`.

**Sources:** [models/base_model.py:116-125](), [util/util.py:53-69](), [train.py:32]()

---

## Environment Setup and Initialization

### Environment Variables

The system detects distributed training mode by checking for specific environment variables set by the launcher:

| Variable | Description | Usage |
|----------|-------------|-------|
| `WORLD_SIZE` | Total number of processes across all nodes | Detection flag: if > 1, DDP is enabled |
| `LOCAL_RANK` | Process rank on the local node (0 to N-1) | Used to assign GPU device `cuda:{LOCAL_RANK}` |
| `RANK` | Global process rank across all nodes | Managed by PyTorch DDP (not directly used in code) |

**Sources:** [util/util.py:55-62]()

### DDP Initialization Process

The `init_ddp()` function in [util/util.py:53-69]() handles distributed training initialization:

```mermaid
flowchart TD
    A["init_ddp() called"] --> B{"WORLD_SIZE in env<br/>and > 1?"}
    B -->|"Yes"| C["dist.is_initialized()?"]
    B -->|"No"| D["torch.cuda.is_available()?"]
    
    C -->|"No"| E["dist.init_process_group<br/>backend='nccl'"]
    C -->|"Yes"| F["Skip init<br/>already initialized"]
    
    E --> G["local_rank = LOCAL_RANK"]
    F --> G
    G --> H["device = cuda:local_rank"]
    H --> I["torch.cuda.set_device<br/>local_rank"]
    
    D -->|"Yes"| J["device = cuda:0"]
    D -->|"No"| K["device = cpu"]
    
    J --> L["torch.cuda.set_device(0)"]
    
    I --> M["Return device"]
    L --> M
    K --> M
```

**Initialization Steps:**

1. Check if `WORLD_SIZE` environment variable exists and is greater than 1
2. If distributed mode detected:
   - Initialize process group with NCCL backend using `dist.init_process_group(backend="nccl")`
   - Read `LOCAL_RANK` from environment to determine which GPU to use
   - Create device object: `torch.device(f"cuda:{local_rank}")`
   - Set CUDA device: `torch.cuda.set_device(local_rank)`
3. If not distributed, use `cuda:0` or `cpu` depending on availability

**Sources:** [util/util.py:53-69]()

### Device Assignment

Each process is assigned to a specific GPU based on its local rank. The training script stores this device in `opt.device` for use throughout the system:

```python
opt.device = init_ddp()  # Returns torch.device("cuda:{LOCAL_RANK}")
```

All models, tensors, and data are moved to this device during training.

**Sources:** [train.py:32](), [models/base_model.py:37]()

---

## Model Wrapping with DDP

### DDP Wrapper Application

The `BaseModel.setup()` method wraps each network with `DistributedDataParallel` after loading checkpoints. This ensures gradient synchronization across all processes:

```mermaid
flowchart TD
    A["setup() called"] --> B["For each network<br/>in model_names"]
    B --> C["Initialize network<br/>with init_net()"]
    C --> D{"Continue training<br/>or testing?"}
    
    D -->|"Yes"| E["Load checkpoint<br/>from disk"]
    D -->|"No"| F["Skip loading"]
    
    E --> G["Unwrap DDP if exists<br/>net.module"]
    G --> H["Load state_dict"]
    
    H --> I["Move to device<br/>net.to(device)"]
    F --> I
    
    I --> J{"dist.is_initialized()?"}
    J -->|"Yes"| K{"norm == 'syncbatch'?"}
    J -->|"No"| N["Skip DDP wrap"]
    
    K -->|"No"| L["Raise ValueError<br/>must use syncbatch"]
    K -->|"Yes"| M["Wrap with DDP<br/>device_ids=[device.index]"]
    
    M --> O["dist.barrier()<br/>sync all processes"]
    
    O --> P["Set network attribute<br/>net{name}"]
    N --> P
    L --> P
```

**Key Implementation Details:**

1. **Loading Before Wrapping:** Checkpoints are loaded before DDP wrapping [93-110]()
2. **Unwrapping for Loading:** If network is already wrapped, unwrap it first using `net.module` [98-99]()
3. **DDP Wrapper Creation:** `torch.nn.parallel.DistributedDataParallel(net, device_ids=[self.device.index])` [121]()
4. **Synchronization Barrier:** `dist.barrier()` ensures all processes complete DDP wrapping before proceeding [123]()

**Sources:** [models/base_model.py:116-125]()

### Synchronized Batch Normalization

The code includes validation for synchronized batch normalization, though the actual error message appears to have inverse logic. The intent is to require `syncbatch` normalization for distributed training:

```python
if self.opt.norm == "syncbatch":
    raise ValueError(f"For distributed training, opt.norm must be 'syncbatch' or 'inst'...")
```

This check ensures that batch normalization statistics are synchronized across all processes when using DDP, preventing divergence in normalization layers.

**Sources:** [models/base_model.py:118-119]()

### Network Loading with DDP

The `load_networks()` method handles checkpoint loading in distributed settings with proper unwrapping:

```mermaid
flowchart TD
    A["load_networks(epoch)"] --> B["For each network<br/>in model_names"]
    B --> C["Construct checkpoint path<br/>{epoch}_net_{name}.pth"]
    
    C --> D["Get network attribute<br/>net{name}"]
    D --> E{"Is wrapped<br/>with DDP?"}
    
    E -->|"Yes"| F["Unwrap: net = net.module"]
    E -->|"No"| G["Use net directly"]
    
    F --> H["torch.load(checkpoint)<br/>map_location=device"]
    G --> H
    
    H --> I["Patch InstanceNorm<br/>state_dict"]
    I --> J["net.load_state_dict()"]
    
    J --> K{"dist.is_initialized()?"}
    K -->|"Yes"| L["dist.barrier()<br/>sync all processes"]
    K -->|"No"| M["Continue"]
    
    L --> N["Return"]
    M --> N
```

**Synchronization After Loading:** The barrier at line 246 ensures all processes have loaded their checkpoints before training continues.

**Sources:** [models/base_model.py:221-246]()

---

## Distributed Data Loading

### DistributedSampler

The data loading system automatically uses `DistributedSampler` when DDP is initialized. This sampler ensures each process receives a unique shard of the dataset:

```mermaid
flowchart TD
    A["create_dataset()"] --> B["create CustomDatasetDataLoader"]
    B --> C{"dist.is_initialized()?"}
    
    C -->|"Yes"| D["Create DistributedSampler<br/>num_replicas=world_size<br/>rank=current_rank"]
    C -->|"No"| E["Use standard sampler"]
    
    D --> F["DataLoader with sampler<br/>shuffle must be False"]
    E --> G["DataLoader with shuffle=True"]
    
    F --> H["Each process gets<br/>unique data shard"]
    G --> I["Single process gets<br/>all data"]
```

The `DistributedSampler` divides the dataset into `world_size` non-overlapping shards, with each process assigned one shard based on its rank. This ensures:
- No data duplication across processes
- Even distribution of samples
- Different random shuffling each epoch

**Sources:** Referenced in [train.py:33](), implemented in data/__init__.py (not shown in provided files)

### Epoch Setting for DistributedSampler

The training loop sets the epoch number on the dataset at the start of each epoch to ensure different shuffling:

```python
if hasattr(dataset, "set_epoch"):
    dataset.set_epoch(epoch)
```

This is critical for randomization: `DistributedSampler` uses the epoch number as a seed to ensure all processes shuffle data identically but select different shards.

**Sources:** [train.py:46-48]()

---

## Synchronization Points

The system uses `dist.barrier()` at three critical synchronization points to ensure consistency across processes:

| Location | Purpose | Code Reference |
|----------|---------|----------------|
| After DDP wrapping | Ensures all processes finish wrapping networks before training | [models/base_model.py:123]() |
| During backward pass | Automatic gradient synchronization by DDP (implicit) | Built into DDP |
| After loading networks | Ensures all processes load checkpoints before continuing | [models/base_model.py:246]() |

```mermaid
flowchart LR
    A["Process 0"] --> B["DDP Wrap"]
    C["Process 1"] --> D["DDP Wrap"]
    E["Process N"] --> F["DDP Wrap"]
    
    B --> G["barrier()"]
    D --> G
    F --> G
    
    G --> H["All processes<br/>continue together"]
    
    H --> I["Training Loop"]
    I --> J["backward() call<br/>automatic gradient sync"]
    
    J --> K["Continue training"]
```

**Automatic Gradient Synchronization:** During `loss.backward()`, DDP automatically performs an all-reduce operation to average gradients across all processes. This synchronization happens implicitly and requires no manual coordination.

**Sources:** [models/base_model.py:116-125](), [models/base_model.py:221-246]()

---

## Checkpoint Management

### Rank 0-Only Saving

To prevent file I/O bottlenecks and race conditions, only the process with rank 0 saves checkpoints:

```python
if not dist.is_initialized() or dist.get_rank() == 0:
    # Save networks
```

This check appears in `save_networks()` at [models/base_model.py:189](). All other processes skip checkpoint saving entirely.

**Rationale:**
- **I/O Efficiency:** Writing files from all processes would create massive I/O contention
- **Consistency:** All processes have identical model parameters due to gradient synchronization
- **Simplicity:** Single source of truth for checkpoints

**Sources:** [models/base_model.py:185-207]()

### Unwrapping DDP for Checkpoints

When saving, the method carefully unwraps both DDP and `torch.compile` wrappers to save clean state dictionaries:

```mermaid
flowchart TD
    A["save_networks(epoch)"] --> B{"Rank 0?"}
    B -->|"No"| C["Skip save<br/>return"]
    B -->|"Yes"| D["For each network"]
    
    D --> E["Get network attribute"]
    E --> F{"hasattr(net, 'module')?"}
    
    F -->|"Yes<br/>DDP wrapped"| G["model_to_save = net.module"]
    F -->|"No"| H["model_to_save = net"]
    
    G --> I{"hasattr(model, '_orig_mod')?"}
    H --> I
    
    I -->|"Yes<br/>torch.compile wrapped"| J["model_to_save = model._orig_mod"]
    I -->|"No"| K["Use current model"]
    
    J --> L["torch.save<br/>model_to_save.state_dict()"]
    K --> L
    
    L --> M["Continue to next network"]
```

**Unwrapping Steps:**
1. Check for DDP wrapper: `net.module` [197-200]()
2. Check for `torch.compile` wrapper: `_orig_mod` [203-204]()
3. Save clean state dictionary [207]()

This ensures checkpoints can be loaded in both distributed and non-distributed settings without compatibility issues.

**Sources:** [models/base_model.py:185-207]()

---

## Running Distributed Training

### Command-Line Usage

To launch distributed training, use PyTorch's `torchrun` utility instead of calling `python` directly:

**Single Node, Multiple GPUs:**
```bash
torchrun --nproc_per_node=4 train.py \
    --dataroot ./datasets/horse2zebra \
    --name horse2zebra_cyclegan \
    --model cycle_gan \
    --batch_size 4
```

**Multiple Nodes:**
```bash
# On node 0:
torchrun --nproc_per_node=4 --nnodes=2 --node_rank=0 \
    --master_addr="192.168.1.1" --master_port=1234 \
    train.py --dataroot ./datasets/horse2zebra --name horse2zebra_cyclegan --model cycle_gan

# On node 1:
torchrun --nproc_per_node=4 --nnodes=2 --node_rank=1 \
    --master_addr="192.168.1.1" --master_port=1234 \
    train.py --dataroot ./datasets/horse2zebra --name horse2zebra_cyclegan --model cycle_gan
```

**Key Arguments:**
- `--nproc_per_node`: Number of processes per node (typically = number of GPUs)
- `--nnodes`: Total number of nodes
- `--node_rank`: Rank of current node (0 to nnodes-1)
- `--master_addr`: IP address of rank 0 node
- `--master_port`: Port for communication

**Sources:** Standard PyTorch distributed training practices, implemented via [util/util.py:53-69]()

### Process Lifecycle

```mermaid
sequenceDiagram
    participant T as torchrun
    participant P0 as Process 0 (Rank 0)
    participant P1 as Process 1 (Rank 1)
    participant PN as Process N (Rank N)
    
    T->>P0: Launch with LOCAL_RANK=0
    T->>P1: Launch with LOCAL_RANK=1
    T->>PN: Launch with LOCAL_RANK=N
    
    P0->>P0: init_ddp() -> cuda:0
    P1->>P1: init_ddp() -> cuda:1
    PN->>PN: init_ddp() -> cuda:N
    
    P0->>P0: create_dataset() with<br/>DistributedSampler
    P1->>P1: create_dataset() with<br/>DistributedSampler
    PN->>PN: create_dataset() with<br/>DistributedSampler
    
    P0->>P0: create_model() and setup()
    P1->>P1: create_model() and setup()
    PN->>PN: create_model() and setup()
    
    Note over P0,PN: barrier() - All processes sync after DDP wrap
    
    loop Training Loop
        P0->>P0: Process data shard 0
        P1->>P1: Process data shard 1
        PN->>PN: Process data shard N
        
        P0->>P0: forward() and backward()
        P1->>P1: forward() and backward()
        PN->>PN: forward() and backward()
        
        Note over P0,PN: Automatic gradient all-reduce via DDP
        
        P0->>P0: optimizer.step()
        P1->>P1: optimizer.step()
        PN->>PN: optimizer.step()
        
        alt Checkpoint Save Iteration
            P0->>P0: save_networks() - SAVE
            P1->>P1: save_networks() - SKIP
            PN->>PN: save_networks() - SKIP
        end
        
        alt Visualization Iteration
            P0->>P0: visualizer.display() - LOG
            P1->>P1: visualizer.display() - SKIP
            PN->>PN: visualizer.display() - SKIP
        end
    end
    
    P0->>P0: cleanup_ddp()
    P1->>P1: cleanup_ddp()
    PN->>PN: cleanup_ddp()
```

**Process Flow:**
1. `torchrun` launches N processes with appropriate environment variables
2. Each process calls `init_ddp()` and gets assigned to a GPU
3. Dataset creation uses `DistributedSampler` to shard data
4. Model setup wraps networks with DDP
5. Training loop runs identically on all processes
6. Gradient synchronization happens automatically during backward pass
7. Only rank 0 saves checkpoints and logs visualizations
8. `cleanup_ddp()` destroys the process group at end

**Sources:** [train.py:30-87](), [util/util.py:53-76](), [models/base_model.py:116-125]()

---

## Key Implementation Details

### Function Reference

| Function/Method | Location | Purpose |
|-----------------|----------|---------|
| `init_ddp()` | [util/util.py:53-69]() | Initialize distributed process group and return device |
| `cleanup_ddp()` | [util/util.py:73-75]() | Destroy process group at end of training |
| `BaseModel.setup()` | [models/base_model.py:80-131]() | Wrap networks with DDP after loading |
| `BaseModel.save_networks()` | [models/base_model.py:185-207]() | Save checkpoints (rank 0 only) |
| `BaseModel.load_networks()` | [models/base_model.py:221-246]() | Load checkpoints with DDP handling |

### Configuration Requirements

For successful distributed training, ensure:

1. **Synchronized Batch Normalization:** Use `--norm syncbatch` or `--norm instance` (not `batch`)
2. **Consistent Batch Size:** All processes must use the same batch size
3. **No Manual Device Placement:** Let `init_ddp()` handle device assignment
4. **Checkpoint Compatibility:** Checkpoints saved in DDP mode can be loaded in single-GPU mode and vice versa

**Sources:** [models/base_model.py:118-119](), [util/util.py:53-69]()

---

## Related Documentation

- [Training Script](#6.1) - Overview of the training loop without distributed-specific details
- [Base Model](#3.1) - Documentation of BaseModel class that implements DDP support
- [Dataset Factory](#5.2) - How DistributedSampler is integrated into data loading
- [Visualizer](#8.1) - How visualization is coordinated in distributed training (rank 0 only)

**Sources:** [models/base_model.py:1-307](), [train.py:1-88](), [util/util.py:1-131]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/test_options.py](options/test_options.py)
- [scripts/test_before_push.py](scripts/test_before_push.py)
- [test.py](test.py)

</details>



This page provides a comprehensive guide to the testing/inference system in the pytorch-CycleGAN-and-pix2pix codebase. Testing refers to the process of using a trained model to perform image-to-image translation on new images. For information about training models, see [Training](#5).

## 1. Testing Overview

The testing system allows users to apply trained CycleGAN or pix2pix models to translate images. The primary entry point is the `test.py` script, which handles model loading, image processing, and result visualization.

```mermaid
flowchart TD
    subgraph "Testing System Overview"
        A["test.py"] --> B["Parse Options"]
        B --> C["Create Dataset"]
        C --> D["Create Model"]
        D --> E["Setup Model\n(Load Networks)"]
        E --> F["Create HTML Page"]
        F --> G["Testing Loop"]
        G --> H["model.set_input()"]
        H --> I["model.test()"]
        I --> J["Get Visuals"]
        J --> K["Save Results"]
    end
```

Sources: [test.py:42-80]()

## 2. Test Options

Test options are managed through the `TestOptions` class, which inherits from `BaseOptions` and adds testing-specific parameters.

### 2.1 Test-Specific Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--results_dir` | string | `./results/` | Directory where results are saved |
| `--aspect_ratio` | float | 1.0 | Aspect ratio of result images |
| `--phase` | string | `test` | Dataset phase to use (train, val, test) |
| `--eval` | boolean flag | False | Use evaluation mode during testing |
| `--num_test` | int | 50 | Number of test images to process |

Additionally, the `TestOptions` class sets some default values:
- Sets model to 'test' by default
- Sets `load_size` equal to `crop_size` to avoid unwanted cropping

Sources: [options/test_options.py:1-23]()

### 2.2 Inherited Base Options

Test options inherit common parameters from `BaseOptions`, including:

- **Basic parameters**: `--dataroot`, `--name`, `--gpu_ids`, `--checkpoints_dir`
- **Model parameters**: `--model`, `--input_nc`, `--output_nc`, `--netG`, `--netD`
- **Dataset parameters**: `--dataset_mode`, `--direction`, `--batch_size`

Sources: [options/base_options.py:22-56]()

## 3. Testing Workflow

The testing process follows a structured workflow that loads models, processes images, and saves results.

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "test.py"
    participant Options as "TestOptions"
    participant Dataset as "Dataset"
    participant Model as "Model"
    participant HTML as "HTML Visualizer"
    
    User->>TestScript: Run test.py with options
    TestScript->>Options: Parse options
    Options-->>TestScript: Return opt
    
    TestScript->>TestScript: Set hardcoded parameters
    Note over TestScript: Set num_threads=0, batch_size=1, etc.
    
    TestScript->>Dataset: create_dataset(opt)
    Dataset-->>TestScript: Return dataset
    
    TestScript->>Model: create_model(opt)
    Model-->>TestScript: Return model
    TestScript->>Model: setup(opt)
    
    TestScript->>HTML: Create webpage
    
    loop For each image
        TestScript->>Dataset: Get next data
        Dataset-->>TestScript: Return data
        TestScript->>Model: set_input(data)
        TestScript->>Model: test()
        TestScript->>Model: get_current_visuals()
        Model-->>TestScript: Return visuals
        TestScript->>Model: get_image_paths()
        Model-->>TestScript: Return paths
        TestScript->>HTML: save_images(visuals, paths)
    end
    
    TestScript->>HTML: Save HTML page
```

Sources: [test.py:42-80]()

### 3.1 Hard-coded Parameters

The test script sets several parameters automatically to ensure proper testing:

```python
opt.num_threads = 0    # test code only supports single-thread loading
opt.batch_size = 1     # test code only supports batch size of 1
opt.serial_batches = True  # disables data shuffling
opt.no_flip = True     # disables image flipping
opt.display_id = -1    # disables Visdom display
```

These settings ensure deterministic results and compatibility with the testing pipeline.

Sources: [test.py:44-49]()

## 4. Testing Different Models

The codebase supports testing various model configurations for different image translation tasks.

### 4.1 Testing CycleGAN Models

CycleGAN can be tested in two ways:

1. **Testing both directions** (A→B and B→A):
   - Uses the `cycle_gan` model
   - Requires both source and target test images

2. **Testing one direction only** (A→B or B→A):
   - Uses the `test` model
   - Automatically sets `dataset_mode` to `single`
   - Only requires images from the source domain

Example commands:

```bash
# Test both directions
python test.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan

# Test one direction only
python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout
```

Sources: [test.py:10-19]()

### 4.2 Testing Pix2Pix Models

Pix2Pix models require paired images for testing:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

The `--direction` parameter determines the translation direction:
- `AtoB`: Translate from A domain to B domain
- `BtoA`: Translate from B domain to A domain

Sources: [test.py:22-23]()

## 5. Result Visualization and Output

The testing system automatically generates an HTML page with the test results for easy visualization.

### 5.1 Output Structure

```mermaid
flowchart LR
    subgraph "Results Directory Structure"
        A["results_dir\n(./results)"] --> B["experiment_name\n(opt.name)"]
        B --> C["phase_epoch\n(test_latest)"]
        C --> D["index.html"]
        C --> E["images/"]
        E --> F["real_A.png\nfake_B.png\netc."]
    end
```

The system creates:
- A main HTML file (`index.html`)
- An `images` directory containing all generated and input images
- Each image is named according to its type (e.g., `real_A`, `fake_B`, etc.)

Sources: [test.py:59-64](), [test.py:79-80]()

### 5.2 Viewing Results

Results can be viewed by:
1. Opening the generated HTML file in a web browser
2. Examining the saved images directly
3. Optionally viewing on Weights & Biases if `--use_wandb` is enabled

Sources: [test.py:54-57](), [test.py:79-80]()

## 6. Advanced Testing Options

### 6.1 Evaluation Mode

The `--eval` option allows testing using the model's evaluation mode:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --eval
```

This affects layers like BatchNorm and Dropout:
- For pix2pix: Can significantly impact results as it uses BatchNorm and Dropout
- For CycleGAN: Minimal impact as it uses InstanceNorm without Dropout

Sources: [test.py:65-69]()

### 6.2 Limiting Test Images

By default, the test script processes 50 images. This can be adjusted with `--num_test`:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --num_test 100
```

Sources: [options/test_options.py:17](), [test.py:70-72]()

### 6.3 Image Aspect Ratio

The aspect ratio of the output images can be controlled with the `--aspect_ratio` option:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --aspect_ratio 0.75
```

Sources: [options/test_options.py:13](), [test.py:79]()

## 7. Test Model Implementation

When testing CycleGAN models with the `--model test` option, the system uses the simplified `TestModel` class that only implements the generator part of the network for efficient inference.

```mermaid
classDiagram
    BaseModel <|-- TestModel
    
    class BaseModel {
        <<abstract>>
        +setup(opt)
        +set_input(input)
        +forward()
        +test()
    }
    
    class TestModel {
        +netG: Generator
        +set_input(input)
        +forward()
        +test()
    }
```

This implementation only loads the generator network (G) for the specified direction, making testing faster and more memory-efficient.

Sources: [test.py:16-19]()

## Summary

The testing system provides a flexible and user-friendly way to apply trained CycleGAN and pix2pix models to new images. By using the appropriate command-line options, users can control various aspects of the testing process, from image selection to output formatting.

---

# Page: Testing Script

# Testing Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/test_options.py](options/test_options.py)
- [scripts/test_before_push.py](scripts/test_before_push.py)
- [test.py](test.py)

</details>



This page documents the testing scripts provided in the pytorch-CycleGAN-and-pix2pix repository. These scripts enable inference on trained models to generate and evaluate translated images. For information about testing options, see [Testing Options](#6.1).

## Overview

The primary testing script is `test.py`, which facilitates model evaluation by:
1. Loading a trained model from the checkpoint directory
2. Creating a dataset of test images
3. Running inference on these test images
4. Saving the results to an HTML file for visualization

## Testing Workflow

The testing process follows a specific workflow as outlined in the diagram below:

```mermaid
flowchart TD
    Start["test.py"] --> ParseOptions["Parse test options"]
    ParseOptions --> HardcodeParams["Set hardcoded test parameters"]
    HardcodeParams --> CreateDataset["Create dataset based on dataset_mode"]
    CreateDataset --> CreateModel["Create model based on model type"]
    CreateModel --> SetupModel["Setup model (load networks)"]
    SetupModel --> CreateWebsite["Create HTML website for results"]
    CreateWebsite --> ModelEval["Set model to eval mode (if --eval)"]
    ModelEval --> TestLoop["Test loop (for each test image)"]
    TestLoop --> SetInput["model.set_input(data)"]
    SetInput --> RunInference["model.test()"]
    RunInference --> GetVisuals["Get visual results"]
    GetVisuals --> SaveImages["Save images to website"]
    SaveImages --> SaveHTML["Save final HTML page"]
```

Sources: [test.py:42-80]()

## Key Components and Operations

The testing process is implemented primarily in `test.py` and involves these key operations:

### 1. Test Configuration

When running `test.py`, several parameters are hardcoded for optimal testing:

```
opt.num_threads = 0   # test code only supports single thread
opt.batch_size = 1    # test code only supports batch size of 1
opt.serial_batches = True  # disable data shuffling
opt.no_flip = True    # no flip during testing
opt.display_id = -1   # no visdom display
```

Sources: [test.py:45-49]()

### 2. Dataset and Model Creation

The script creates the appropriate dataset and model based on command-line options:

```python
dataset = create_dataset(opt)  # create dataset based on opt.dataset_mode
model = create_model(opt)      # create model based on opt.model
model.setup(opt)               # load networks and create schedulers
```

Sources: [test.py:50-52]()

### 3. Results Organization

Results are organized in an HTML page for easy viewing:

```python
web_dir = os.path.join(opt.results_dir, opt.name, '{}_{}'.format(opt.phase, opt.epoch))
webpage = html.HTML(web_dir, 'Experiment = %s, Phase = %s, Epoch = %s' % (opt.name, opt.phase, opt.epoch))
```

Sources: [test.py:60-64]()

### 4. Inference Loop

The test script processes images up to the number specified by `--num_test`:

```mermaid
sequenceDiagram
    participant Main as test.py
    participant Dataset
    participant Model
    participant Visualizer as save_images
    
    Main->>Dataset: Iterate through dataset
    loop For each batch until num_test
        Dataset-->>Main: Return data batch
        Main->>Model: set_input(data)
        Main->>Model: test()
        Model-->>Main: Return processed results
        Main->>Model: get_current_visuals()
        Model-->>Main: Return result visuals
        Main->>Visualizer: save_images(webpage, visuals, img_path)
        Visualizer-->>Main: Images saved to website
    end
    Main->>Main: webpage.save()
```

Sources: [test.py:70-80]()

## Testing Different Models

The repository supports testing different types of models with specific commands and configurations.

### Testing CycleGAN Models

CycleGAN models can be tested in two modes:

1. **Both-direction mode** (A→B and B→A):
   ```
   python test.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan
   ```

2. **Single-direction mode** (A→B or B→A):
   ```
   python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout
   ```

When using `--model test`, the system automatically sets `--dataset_mode single` to load images from only one set.

Sources: [test.py:10-20]()

### Testing Pix2Pix Models

For pix2pix models, which perform paired image translation:

```
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

This tests the model on the facades dataset, translating from domain B to domain A.

Sources: [test.py:22-23](), [scripts/test_pix2pix.sh:1-2]()

### Testing with Single Images

For inference on individual images:

```
python test.py --dataroot ./datasets/facades/testB/ --name facades_pix2pix --model test --netG unet_256 --direction BtoA --dataset_mode single
```

This is useful when you have a few specific images to translate, rather than a complete test dataset.

Sources: [scripts/test_single.sh:1-2]()

## Convenience Scripts

The repository provides shell scripts for common testing scenarios:

| Script | Purpose | Command |
|--------|---------|---------|
| `test_pix2pix.sh` | Test pix2pix model | `bash scripts/test_pix2pix.sh` |
| `test_single.sh` | Test with single images | `bash scripts/test_single.sh` |

These scripts contain pre-configured command-line options for specific testing scenarios.

Sources: [scripts/test_pix2pix.sh:1-2](), [scripts/test_single.sh:1-2]()

## System Integration

The testing scripts interact with various components of the system as illustrated below:

```mermaid
flowchart TD
    subgraph "Entry Point"
        test["test.py"]
    end
    
    subgraph "Options"
        testOptions["TestOptions"]
        baseOptions["BaseOptions"]
        testOptions --> baseOptions
    end
    
    subgraph "Data"
        createDataset["create_dataset()"]
        singleDataset["SingleDataset"]
        alignedDataset["AlignedDataset"]
        unalignedDataset["UnalignedDataset"]
        createDataset --> |"dataset_mode=single"| singleDataset
        createDataset --> |"dataset_mode=aligned"| alignedDataset
        createDataset --> |"dataset_mode=unaligned"| unalignedDataset
    end
    
    subgraph "Models"
        createModel["create_model()"]
        testModel["TestModel"]
        pix2pixModel["Pix2PixModel"]
        cycleGANModel["CycleGANModel"]
        createModel --> |"model=test"| testModel
        createModel --> |"model=pix2pix"| pix2pixModel
        createModel --> |"model=cycle_gan"| cycleGANModel
    end
    
    subgraph "Output"
        saveImages["save_images()"]
        htmlPage["HTML class"]
        saveImages --> htmlPage
    end
    
    test --> testOptions
    test --> createDataset
    test --> createModel
    test --> saveImages
```

Sources: [test.py:30-34](), [test.py:50-52](), [test.py:64-80]()

## Common Testing Commands

Below is a summary of common testing commands for different scenarios:

| Scenario | Command |
|----------|---------|
| CycleGAN (both directions) | `python test.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan` |
| CycleGAN (one direction) | `python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout` |
| Pix2Pix | `python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA` |
| Single Images | `python test.py --dataroot ./datasets/facades/testB/ --name facades_pix2pix --model test --dataset_mode single` |

Sources: [test.py:10-23]()

## Results Organization

Test results are organized in the following structure:

```
results/
└── [experiment_name]/
    └── test_[epoch]/
        ├── index.html           # Main results page
        ├── images/              # Generated images
        │   ├── real_A_xxx.png   # Input image
        │   ├── fake_B_xxx.png   # Generated output
        │   └── real_B_xxx.png   # Ground truth (if available)
        └── ...
```

The HTML page provides an easy way to browse through and compare the original images, generated translations, and ground truth (when available).

Sources: [test.py:60-64](), [test.py:79]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [options/test_options.py](options/test_options.py)
- [scripts/test_before_push.py](scripts/test_before_push.py)
- [test.py](test.py)

</details>



This page documents how to download, configure, and use pre-trained models for inference. Pre-trained models enable immediate testing of CycleGAN and pix2pix without training from scratch. For information about the testing script that loads these models, see [Testing Script](#7.1). For training your own models, see [Training](#6).

## Pre-trained Model Storage Structure

Pre-trained models are downloaded and stored in the `./checkpoints/` directory with a standardized naming convention. Each pre-trained model occupies a subdirectory following the pattern `{model_name}_pretrained/`.

```mermaid
graph TD
    A["./checkpoints/"] --> B["{model_name}_pretrained/"]
    B --> C["latest_net_G.pth<br/>Generator weights"]
    B --> D["latest_net_G_A.pth<br/>(CycleGAN only)"]
    B --> E["latest_net_G_B.pth<br/>(CycleGAN only)"]
    
    F["Download Scripts"] --> G["download_cyclegan_model.sh"]
    F --> H["download_pix2pix_model.sh"]
    
    G --> B
    H --> B
    
    I["test.py"] --> J["--checkpoints_dir"]
    I --> K["--name"]
    J --> A
    K --> B
    
    B --> L["Model Loading"]
    L --> M["BaseModel.load_networks()"]
```

**Sources:** [README.md:190](), [scripts/test_before_push.py:24]()

The checkpoint directory structure contains:
- For **pix2pix models**: `latest_net_G.pth` (single generator)
- For **CycleGAN models**: `latest_net_G_A.pth` and `latest_net_G_B.pth` (dual generators)
- Model suffix `_pretrained` distinguishes downloaded models from user-trained checkpoints

## Downloading CycleGAN Pre-trained Models

CycleGAN pre-trained models support unpaired image-to-image translation tasks. The download script retrieves models from a remote server and places them in the correct directory structure.

### Download Command

```bash
bash ./scripts/download_cyclegan_model.sh <model_name>
```

### Example: Horse2Zebra Model

```bash
bash ./scripts/download_cyclegan_model.sh horse2zebra
```

This command downloads the horse2zebra model and stores it at:
- `./checkpoints/horse2zebra_pretrained/latest_net_G_A.pth`
- `./checkpoints/horse2zebra_pretrained/latest_net_G_B.pth`

**Sources:** [README.md:184-188](), [scripts/test_before_push.py:24-25]()

### Available CycleGAN Models

The following table lists CycleGAN models accessible through the download script:

| Model Name | Task | Domain A → Domain B |
|------------|------|---------------------|
| `horse2zebra` | Animal transformation | Horse ↔ Zebra |
| `style_monet` | Artistic style transfer | Photo ↔ Monet painting |
| `style_cezanne` | Artistic style transfer | Photo ↔ Cezanne painting |
| `style_ukiyoe` | Artistic style transfer | Photo ↔ Ukiyo-e painting |
| `style_vangogh` | Artistic style transfer | Photo ↔ Van Gogh painting |
| `apple2orange` | Object transformation | Apple ↔ Orange |
| `summer2winter_yosemite` | Season transformation | Summer ↔ Winter (Yosemite) |
| `monet2photo` | Artistic style transfer | Monet painting ↔ Photo |
| `cezanne2photo` | Artistic style transfer | Cezanne painting ↔ Photo |
| `ukiyoe2photo` | Artistic style transfer | Ukiyo-e painting ↔ Photo |
| `vangogh2photo` | Artistic style transfer | Van Gogh painting ↔ Photo |
| `maps` | Map transformation | Aerial map ↔ Street map |
| `cityscapes` | Semantic segmentation | Labels ↔ Street scene |
| `facades` | Building facades | Labels ↔ Building photo |
| `iphone2dslr_flower` | Camera style | iPhone photo ↔ DSLR photo |

**Sources:** [README.md:190]()

## Downloading pix2pix Pre-trained Models

Pix2pix pre-trained models support paired image-to-image translation tasks with conditional generation.

### Download Command

```bash
bash ./scripts/download_pix2pix_model.sh <model_name>
```

### Example: Facades Label2Photo Model

```bash
bash ./scripts/download_pix2pix_model.sh facades_label2photo
```

This command downloads the facades_label2photo model and stores it at:
- `./checkpoints/facades_label2photo_pretrained/latest_net_G.pth`

**Sources:** [README.md:209-215](), [scripts/test_before_push.py:36-37]()

### Available pix2pix Models

The following table lists pix2pix models accessible through the download script:

| Model Name | Task | Input → Output |
|------------|------|----------------|
| `facades_label2photo` | Building generation | Semantic labels → Building photo |
| `edges2shoes` | Object generation | Edge map → Shoe image |
| `edges2handbags` | Object generation | Edge map → Handbag image |
| `maps_a2b` | Map transformation | Aerial map → Street map |
| `maps_b2a` | Map transformation | Street map → Aerial map |

**Sources:** [README.md:211]()

## Using Pre-trained Models for Inference

Pre-trained models can be used for inference through `test.py` with appropriate configuration flags. The workflow differs between CycleGAN and pix2pix models.

### CycleGAN Inference Workflow

```mermaid
graph LR
    A["Download Model"] --> B["bash download_cyclegan_model.sh horse2zebra"]
    B --> C["Download Test Dataset"]
    C --> D["bash download_cyclegan_dataset.sh horse2zebra"]
    D --> E["Run test.py"]
    E --> F["--model test"]
    E --> G["--dataroot datasets/horse2zebra/testA"]
    E --> H["--name horse2zebra_pretrained"]
    E --> I["--no_dropout"]
    
    F --> J["TestModel<br/>Single-direction inference"]
    G --> K["SingleDataset<br/>Loads images from one set"]
    H --> L["Checkpoint location:<br/>./checkpoints/horse2zebra_pretrained/"]
    I --> M["Match training config"]
    
    J --> N["Forward pass only"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Results saved to:<br/>./results/horse2zebra_pretrained/"]
```

**Sources:** [README.md:197-203](), [test.py:13-14]()

### Example: CycleGAN Single-Direction Inference

```bash
# Download pre-trained model
bash ./scripts/download_cyclegan_model.sh horse2zebra

# Download test dataset
bash ./datasets/download_cyclegan_dataset.sh horse2zebra

# Run inference (testA → testB direction only)
python test.py \
    --dataroot datasets/horse2zebra/testA \
    --name horse2zebra_pretrained \
    --model test \
    --no_dropout
```

**Key configuration flags:**
- `--model test`: Uses `TestModel` for single-direction inference without discriminators
- `--dataroot datasets/horse2zebra/testA`: Specifies single directory (automatically sets `--dataset_mode single`)
- `--name horse2zebra_pretrained`: Matches the checkpoint directory name
- `--no_dropout`: Matches the training configuration (no dropout was used)

**Sources:** [README.md:197-201](), [test.py:14]()

### pix2pix Inference Workflow

```mermaid
graph LR
    A["Download Model"] --> B["bash download_pix2pix_model.sh facades_label2photo"]
    B --> C["Download Test Dataset"]
    C --> D["bash download_pix2pix_dataset.sh facades"]
    D --> E["Run test.py"]
    E --> F["--model pix2pix"]
    E --> G["--dataroot ./datasets/facades/"]
    E --> H["--name facades_label2photo_pretrained"]
    E --> I["--direction BtoA"]
    
    F --> J["Pix2PixModel<br/>Paired translation"]
    G --> K["AlignedDataset<br/>Loads paired images"]
    H --> L["Checkpoint location:<br/>./checkpoints/facades_label2photo_pretrained/"]
    I --> M["B (labels) to A (photos)"]
    
    J --> N["Conditional generation"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Results saved to:<br/>./results/facades_label2photo_pretrained/"]
```

**Sources:** [README.md:223-230]()

### Example: pix2pix Inference

```bash
# Download pre-trained model
bash ./scripts/download_pix2pix_model.sh facades_label2photo

# Download test dataset
bash ./datasets/download_pix2pix_dataset.sh facades

# Run inference
python test.py \
    --dataroot ./datasets/facades/ \
    --name facades_label2photo_pretrained \
    --model pix2pix \
    --direction BtoA
```

**Key configuration flags:**
- `--model pix2pix`: Uses `Pix2PixModel` for paired translation
- `--dataroot ./datasets/facades/`: Directory containing paired images
- `--direction BtoA`: Labels (B) to photos (A) - matches training direction
- `--name facades_label2photo_pretrained`: Matches the checkpoint directory name

**Sources:** [README.md:223-229](), [test.py:23]()

### Single Image Application

For applying a pre-trained model to a collection of input images (not image pairs), use `--model test` to bypass paired loading requirements:

```bash
python test.py \
    --dataroot ./datasets/facades/testB \
    --name facades_label2photo_pretrained \
    --model test \
    --no_dropout
```

This approach loads only the generator and processes images from a single directory.

**Sources:** [README.md:231]()

## Configuration Matching Requirements

Test-time configuration must match training-time configuration to ensure the network architecture is correctly reconstructed. Mismatched configurations cause `state_dict` loading errors.

### Critical Configuration Parameters

```mermaid
graph TB
    A["Training Configuration"] --> B["Saved in Model Checkpoint"]
    B --> C["Must Match at Test Time"]
    
    C --> D["--netG<br/>Generator Architecture"]
    C --> E["--norm<br/>Normalization Layer Type"]
    C --> F["--no_dropout<br/>Dropout Configuration"]
    C --> G["--ngf<br/>Number of Generator Filters"]
    C --> H["--input_nc / --output_nc<br/>Input/Output Channels"]
    
    D --> I["resnet_9blocks<br/>resnet_6blocks<br/>unet_256<br/>unet_128"]
    E --> J["batch<br/>instance<br/>sync_batch"]
    F --> K["Presence/absence<br/>of dropout layers"]
    
    I --> L["Network Architecture<br/>Mismatch"]
    J --> L
    K --> L
    G --> L
    H --> L
    
    L --> M["RuntimeError:<br/>Errors in loading state_dict"]
```

**Sources:** [README.md:205]()

### Common Configuration Combinations

| Model Type | `--netG` | `--norm` | `--no_dropout` | Notes |
|------------|----------|----------|----------------|-------|
| CycleGAN (default) | `resnet_9blocks` | `instance` | Yes | Most common CycleGAN configuration |
| pix2pix (default) | `unet_256` | `batch` | No | Uses dropout during training and testing |
| pix2pix facades_label2photo | `unet_256` | `batch` | No | Default pix2pix architecture |
| Test mode (CycleGAN) | (matches training) | (matches training) | Yes | Must match original training config |

**Sources:** [README.md:205]()

### Configuration Discovery

When using pre-trained models, if the exact training configuration is unknown:

1. **Check documentation**: Model-specific documentation may specify architecture
2. **Try default configurations**: Start with default settings for the model type
3. **Error inspection**: `state_dict` errors often reveal parameter mismatches in error messages
4. **Common patterns**: Most pre-trained CycleGAN models use `resnet_9blocks` with instance normalization

### Example Error and Resolution

**Error scenario:**
```bash
python test.py \
    --dataroot datasets/horse2zebra/testA \
    --name horse2zebra_pretrained \
    --model test
# RuntimeError: Error(s) in loading state_dict...
```

**Resolution:** Add `--no_dropout` flag to match training configuration:
```bash
python test.py \
    --dataroot datasets/horse2zebra/testA \
    --name horse2zebra_pretrained \
    --model test \
    --no_dropout
```

**Sources:** [README.md:205](), [test.py:14]()

## Test Script Integration

The `test.py` script orchestrates pre-trained model inference by coordinating model loading, dataset creation, and result generation.

### Model Loading Sequence

```mermaid
sequenceDiagram
    participant T as test.py
    participant O as TestOptions
    participant M as create_model()
    participant BM as BaseModel
    participant N as networks.py
    
    T->>O: Parse command-line args
    O->>T: Return opt
    Note over O: opt.name = "horse2zebra_pretrained"<br/>opt.checkpoints_dir = "./checkpoints"
    
    T->>M: create_model(opt)
    M->>BM: Instantiate model class
    BM->>T: Return model instance
    
    T->>BM: model.setup(opt)
    BM->>BM: load_networks(epoch='latest')
    Note over BM: Constructs path:<br/>./checkpoints/horse2zebra_pretrained/<br/>latest_net_G_A.pth
    
    BM->>N: Load state_dict
    N->>BM: Weights loaded
    
    BM->>BM: print_networks()
    BM->>T: Model ready for inference
    
    loop For each test image
        T->>BM: model.set_input(data)
        T->>BM: model.test()
        T->>BM: model.get_current_visuals()
        BM->>T: Generated images
    end
```

**Sources:** [test.py:45-79]()

### Checkpoint Path Construction

The checkpoint loading mechanism constructs paths based on naming conventions:

```python
# Checkpoint path pattern
checkpoint_path = f"{opt.checkpoints_dir}/{opt.name}/latest_net_{network_name}.pth"

# Example for CycleGAN TestModel with --model_suffix _A
# opt.checkpoints_dir = "./checkpoints"
# opt.name = "horse2zebra_pretrained"
# network_name = "G_A" (constructed from 'G' + opt.model_suffix)
# Result: ./checkpoints/horse2zebra_pretrained/latest_net_G_A.pth
```

For CycleGAN models using `--model test`, the `--model_suffix` option specifies which generator to load:
- `--model_suffix _A`: Loads `latest_net_G_A.pth` (domain A → B transformation)
- `--model_suffix _B`: Loads `latest_net_G_B.pth` (domain B → A transformation)

**Sources:** [test.py:55-56](), [scripts/test_before_push.py:63]()

## Pre-trained Model Test Examples

The repository's test suite demonstrates correct usage patterns for pre-trained models.

### Test Suite Pattern: CycleGAN

```python
# From scripts/test_before_push.py
def test_pretrained_cyclegan_model(self):
    # Download model if not present
    if not Path("./checkpoints/horse2zebra_pretrained/latest_net_G.pth").exists():
        subprocess.run(["bash", "./scripts/download_cyclegan_model.sh", "horse2zebra"], 
                      check=True)
    
    # Run inference with correct configuration
    result = subprocess.run([
        "python", "test.py", 
        "--model", "test",                    # Single-direction inference
        "--dataroot", "./datasets/mini",       # Test dataset
        "--name", "horse2zebra_pretrained",   # Matches checkpoint name
        "--no_dropout",                        # Matches training config
        "--num_test", "1"                      # Test on 1 image
    ], capture_output=True, text=True)
    
    assert result.returncode == 0
```

**Sources:** [scripts/test_before_push.py:22-32]()

### Test Suite Pattern: pix2pix

```python
# From scripts/test_before_push.py
def test_pretrained_pix2pix_model(self):
    # Download model if not present
    if not Path("./checkpoints/facades_label2photo_pretrained/latest_net_G.pth").exists():
        subprocess.run(["bash", "./scripts/download_pix2pix_model.sh", 
                       "facades_label2photo"], check=True)
    
    # Download dataset if not present
    if not Path("./datasets/facades").exists():
        subprocess.run(["bash", "./datasets/download_pix2pix_dataset.sh", 
                       "facades"], check=True)
    
    # Run inference with correct configuration
    result = subprocess.run([
        "python", "test.py", 
        "--dataroot", "./datasets/facades/",          # Paired dataset
        "--direction", "BtoA",                         # Labels to photos
        "--model", "pix2pix",                          # Pix2pix model
        "--name", "facades_label2photo_pretrained",   # Matches checkpoint name
        "--num_test", "1"                              # Test on 1 image
    ], capture_output=True, text=True)
    
    assert result.returncode == 0
```

**Sources:** [scripts/test_before_push.py:34-47]()

## Results Directory Structure

Inference results are saved to the `./results/` directory with a standardized structure:

```
./results/
└── {model_name}/
    └── {phase}_{epoch}/
        ├── index.html          # Visualization webpage
        └── images/
            ├── {image_name}_real.png
            ├── {image_name}_fake.png
            └── ...
```

### Example Directory Tree

```
./results/
└── horse2zebra_pretrained/
    └── test_latest/
        ├── index.html
        └── images/
            ├── n02381460_20_real.png
            ├── n02381460_20_fake.png
            ├── n02381460_30_real.png
            ├── n02381460_30_fake.png
            └── ...
```

The `index.html` file provides a visual gallery of all generated results.

**Sources:** [test.py:59-63](), [README.md:152]()

## Troubleshooting

### Model Download Failures

If model downloads fail:
1. **Check network connectivity**: Ensure access to the model repository server
2. **Verify disk space**: Models are typically 40-200 MB
3. **Manual download**: Models can be manually downloaded and placed in the correct checkpoint directory

### State Dict Loading Errors

`RuntimeError: Error(s) in loading state_dict` indicates configuration mismatch:

**Common causes:**
- Missing `--no_dropout` flag when model was trained without dropout
- Incorrect `--netG` architecture specification
- Mismatched `--norm` normalization type
- Wrong number of input/output channels

**Resolution steps:**
1. Verify the model's training configuration
2. Add missing configuration flags to match training
3. Check documentation for model-specific requirements

**Sources:** [README.md:205]()

### Wrong Direction Results

If pix2pix generates incorrect transformations:
- Check `--direction` flag matches the intended transformation
- Facades dataset: `BtoA` means labels→photos, `AtoB` means photos→labels
- Verify dataset structure matches the expected direction

**Sources:** [README.md:229]()

---

# Page: Visualization and Monitoring

# Visualization and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/image_pool.py](util/image_pool.py)
- [util/visualizer.py](util/visualizer.py)

</details>



This document covers the visualization and monitoring infrastructure for tracking training progress and viewing model outputs. The system provides two primary components: the `Visualizer` class for logging losses, displaying images, and generating reports, and the `ImagePool` class for managing discriminator training stability. For details on the main training loop that uses these components, see [Training](#6). For information on model checkpoints and evaluation, see [Testing](#7).

## Overview

The visualization and monitoring system consists of two independent but complementary components:

| Component | Purpose | Primary Use Case |
|-----------|---------|------------------|
| `Visualizer` | Logs training metrics, saves images, generates HTML reports | Progress tracking, result visualization |
| `ImagePool` | Buffers generated images for discriminator training | GAN training stability |

The system supports multiple backends for different use cases:
- **Weights & Biases (W&B)**: Real-time cloud-based tracking with interactive plots
- **HTML Reports**: Offline image galleries organized by epoch
- **Text Logs**: Loss values written to disk for post-hoc analysis

Sources: [util/visualizer.py:1-169](), [util/image_pool.py:1-55]()

## System Architecture

```mermaid
graph TB
    subgraph "Training Loop [train.py]"
        TL[train.py main loop]
    end
    
    subgraph "Visualizer [util/visualizer.py]"
        VIZ[Visualizer class]
        SAVE[save_images function]
        
        VIZ --> |"display_current_results()"| DISPLAY
        VIZ --> |"plot_current_losses()"| PLOT
        VIZ --> |"print_current_losses()"| PRINT
        
        DISPLAY[Display Results]
        PLOT[Plot Losses]
        PRINT[Print & Log]
        
        DISPLAY --> W[wandb.log images]
        DISPLAY --> H[HTML report]
        PLOT --> WL[wandb.log losses]
        PRINT --> F[loss_log.txt]
    end
    
    subgraph "ImagePool [util/image_pool.py]"
        IP[ImagePool class]
        IP --> |"query()"| BUF[Buffer Management]
        BUF --> RET[Return Image]
    end
    
    subgraph "Models [models/]"
        MOD[BaseModel.get_current_visuals]
        MODL[BaseModel.get_current_losses]
        CG[CycleGANModel.backward_D]
        
        CG --> IP
    end
    
    TL --> VIZ
    TL --> MOD
    TL --> MODL
    
    MOD --> VIZ
    MODL --> VIZ
    
    subgraph "External Services"
        WB[Weights & Biases Cloud]
        FS[File System]
    end
    
    W --> WB
    WL --> WB
    H --> FS
    F --> FS
    RET --> CG
```

**Architecture Overview**: The training loop in `train.py` retrieves visuals and losses from the model and passes them to the `Visualizer` for logging. The `Visualizer` simultaneously outputs to multiple backends (W&B, HTML, text files). The `ImagePool` operates independently, intercepting generated images before they reach the discriminator to provide historical samples. Only the main process (rank 0) performs logging in distributed training scenarios.

Sources: [util/visualizer.py:40-169](), [util/image_pool.py:5-55]()

## Visualizer Component

The `Visualizer` class ([util/visualizer.py:40-169]()) manages all visualization and logging operations during training. It is instantiated once at the beginning of training and called at regular intervals defined by command-line options.

### Key Methods

```mermaid
graph LR
    subgraph "Visualizer Methods"
        INIT["__init__(opt)"]
        DISP["display_current_results()"]
        PLOT["plot_current_losses()"]
        PRINT["print_current_losses()"]
        RESET["reset()"]
    end
    
    subgraph "Initialization"
        INIT --> |"if opt.use_wandb"| WANDB["wandb.init()"]
        INIT --> |"if opt.isTrain"| HTML["create web_dir/"]
        INIT --> |"always"| LOG["create loss_log.txt"]
    end
    
    subgraph "Display Results"
        DISP --> |"for each visual"| T2I["util.tensor2im()"]
        T2I --> WIMAGES["wandb.Image()"]
        T2I --> HIMG["save to images/"]
        WIMAGES --> WLOG["wandb_run.log()"]
        HIMG --> HGEN["html.HTML().save()"]
    end
    
    subgraph "Plot Losses"
        PLOT --> PLOG["wandb_run.log(losses)"]
    end
    
    subgraph "Print Losses"
        PRINT --> CONSOLE["print() to stdout"]
        PRINT --> FILE["write to loss_log.txt"]
    end
```

**Method Flow**: Initialization sets up logging backends based on command-line flags. The `display_current_results()` method converts tensors to displayable images and logs them to W&B and/or HTML. The `plot_current_losses()` method sends scalar loss values to W&B. The `print_current_losses()` method outputs losses to both console and disk.

Sources: [util/visualizer.py:46-169]()

### Distributed Training Coordination

The `Visualizer` handles multi-GPU training by ensuring only the main process (rank 0) performs I/O operations:

| Method | Rank 0 Behavior | Worker Rank Behavior |
|--------|-----------------|----------------------|
| `__init__()` | Initialize W&B, create directories | Skip W&B init, create directories |
| `display_current_results()` | Log images to W&B and HTML | Return immediately |
| `plot_current_losses()` | Log losses to W&B | Return immediately |
| `print_current_losses()` | Print with rank info, write to file | Print with rank info only |

Key implementation details:
- W&B initialization check: [util/visualizer.py:66-72]()
- Display results guard: [util/visualizer.py:101-102]()
- Plot losses guard: [util/visualizer.py:142-143]()
- Print losses file write guard: [util/visualizer.py:166-168]()

Sources: [util/visualizer.py:66-168]()

## ImagePool Component

The `ImagePool` class ([util/image_pool.py:5-55]()) implements a buffer that stores previously generated images to improve discriminator training stability in GANs.

### Buffer Strategy

```mermaid
graph TD
    START["query(images)"] --> CHECK{"pool_size > 0?"}
    CHECK -->|No| RETURN["return images unchanged"]
    CHECK -->|Yes| LOOP["for each image in batch"]
    
    LOOP --> FULL{"num_imgs < pool_size?"}
    FULL -->|Yes| ADD["Add to pool<br/>Return same image"]
    FULL -->|No| PROB{"random() > 0.5?"}
    
    PROB -->|Yes 50%| SWAP["Select random image from pool<br/>Replace with new image<br/>Return old image"]
    PROB -->|No 50%| PASS["Return new image<br/>Pool unchanged"]
    
    ADD --> NEXT["Next image"]
    SWAP --> NEXT
    PASS --> NEXT
    NEXT --> DONE{"More images?"}
    DONE -->|Yes| LOOP
    DONE -->|No| CAT["torch.cat(return_images)"]
```

**Buffer Logic**: When the buffer is not full, new images are added and returned. Once full, each image has a 50% chance of being returned directly and a 50% chance of replacing a random buffered image (with the old image being returned). This creates a history of up to `pool_size` generated images for the discriminator to train on.

Sources: [util/image_pool.py:23-54]()

### Usage Pattern

The `ImagePool` is instantiated in model classes and used during discriminator backward passes:

```mermaid
graph LR
    GEN["Generator<br/>produces fake_B"] --> POOL["ImagePool.query()<br/>pool_size=50"]
    POOL --> FAKE["fake_B or<br/>historical fake"]
    FAKE --> DISC["Discriminator<br/>backward pass"]
```

**Integration Point**: The pool is queried in [models/cycle_gan_model.py:187]() within the `backward_D_A()` method, and similarly for domain B. The default pool size is 50 images as specified in [options/base_options.py:68]().

Sources: [util/image_pool.py:5-55]()

## Training Integration Flow

```mermaid
sequenceDiagram
    participant T as train.py
    participant M as Model
    participant V as Visualizer
    participant P as ImagePool
    participant W as Weights & Biases
    
    Note over T: Epoch loop starts
    T->>M: set_input(data)
    T->>M: optimize_parameters()
    
    Note over M: Forward pass
    M->>M: forward()
    
    Note over M: Discriminator update
    M->>P: query(fake_images)
    P-->>M: historical or new images
    M->>M: backward_D()
    
    Note over M: Generator update
    M->>M: backward_G()
    
    Note over T: Every display_freq iterations
    T->>M: get_current_visuals()
    M-->>T: OrderedDict of tensors
    T->>V: display_current_results(visuals, epoch, total_iters)
    V->>V: util.tensor2im()
    V->>W: wandb.log(images)
    V->>V: save HTML
    
    Note over T: Every print_freq iterations
    T->>M: get_current_losses()
    M-->>T: OrderedDict of losses
    T->>V: plot_current_losses(total_iters, losses)
    V->>W: wandb.log(losses)
    T->>V: print_current_losses(epoch, iters, losses, t_comp, t_data)
    V->>V: write to loss_log.txt
```

**Sequence Overview**: The training loop calls the model's optimization methods, which internally use the `ImagePool`. Periodically, the loop retrieves visuals and losses from the model and passes them to the `Visualizer` for logging. The frequency is controlled by `--display_freq` and `--print_freq` options.

Sources: [util/visualizer.py:98-168](), [util/image_pool.py:23-54]()

## Output Artifacts

The visualization system generates several output artifacts in the checkpoint directory:

```
checkpoints/<experiment_name>/
├── loss_log.txt                     # Text file with all losses
├── web/                             # HTML visualization
│   ├── index.html                   # Main report page
│   └── images/                      # Generated images
│       ├── epoch001_real_A.png
│       ├── epoch001_fake_B.png
│       └── ...
└── [model checkpoints]
```

**Directory Structure**: The `loss_log.txt` file contains timestamped loss values for all training iterations. The `web/` directory contains an auto-refreshing HTML report with image galleries organized by epoch. W&B artifacts are stored in the cloud and linked to the experiment run.

### HTML Report Format

The HTML report is generated by the `html.HTML` class (imported from `util.html`) and structured as follows:

- **Header**: Experiment name and timestamp
- **Epoch Sections**: One section per epoch, displayed in reverse chronological order
- **Image Grid**: For each epoch, displays all visual types (real_A, fake_B, rec_A, etc.) side-by-side

The report auto-refreshes every 1 second ([util/visualizer.py:121]()) to show new results during training.

Sources: [util/visualizer.py:74-132]()

## Configuration Options

Visualization behavior is controlled by command-line options defined in `TrainOptions` and `BaseOptions`:

| Option | Default | Description |
|--------|---------|-------------|
| `--display_freq` | 400 | Frequency of showing results on screen (iterations) |
| `--print_freq` | 100 | Frequency of printing losses (iterations) |
| `--display_winsize` | 256 | Display window size for HTML images |
| `--no_html` | False | Do not save intermediate training results to HTML |
| `--use_wandb` | False | Enable Weights & Biases logging |
| `--wandb_project_name` | "CycleGAN-and-pix2pix" | W&B project name |
| `--pool_size` | 50 | Size of image buffer for discriminator (0 = no buffer) |

These options are parsed in [options/train_options.py]() and [options/base_options.py]().

Sources: [util/visualizer.py:46-61]()

## Utility Functions

The `save_images()` function ([util/visualizer.py:12-37]()) provides a standalone way to save image dictionaries to HTML, used primarily by the testing script:

```mermaid
graph LR
    SI["save_images()<br/>(webpage, visuals, image_path)"]
    SI --> |"for each visual"| T2I["util.tensor2im()"]
    T2I --> SAVE["util.save_image()"]
    SAVE --> ADD["webpage.add_images()"]
    ADD --> DONE["HTML updated"]
```

**Standalone Usage**: This function is called by `test.py` to generate HTML reports for test results without requiring a full `Visualizer` instance. It converts tensors to numpy arrays, saves PNG files, and adds them to an HTML webpage object.

Sources: [util/visualizer.py:12-37]()

## Performance Considerations

1. **I/O Bottleneck**: Only rank 0 performs file I/O and W&B logging to avoid contention in distributed training
2. **Memory Overhead**: `ImagePool` stores up to `pool_size` images in GPU memory. With `pool_size=50` and 256×256 images, this adds ~50MB per pool
3. **Logging Frequency**: Higher `--display_freq` reduces I/O overhead but provides less frequent feedback. Default of 400 iterations is a reasonable balance
4. **HTML Generation**: Creating HTML files every epoch can be expensive for large datasets. Use `--no_html` flag to disable if not needed

Sources: [util/visualizer.py:66-168](), [util/image_pool.py:12-54]()

---

# Page: Visualizer

# Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/image_pool.py](util/image_pool.py)
- [util/visualizer.py](util/visualizer.py)

</details>



## Purpose and Scope

The Visualizer system provides logging, monitoring, and visualization capabilities during training and testing of image-to-image translation models. It handles image saving, loss tracking, HTML report generation, and integration with Weights & Biases (W&B) for experiment tracking. The Visualizer is coordinated across multiple processes in distributed training environments to avoid redundant I/O operations.

For information about the training loop that uses the Visualizer, see [Training Script](#6.1). For details about distributed training coordination, see [Distributed Training](#6.2).

**Sources:** [util/visualizer.py:40-84]()

---

## System Architecture

The Visualizer system consists of two main components:

| Component | File | Purpose |
|-----------|------|---------|
| `Visualizer` class | `util/visualizer.py` | Main visualization coordinator handling logging, image saving, and remote tracking |
| `save_images()` function | `util/visualizer.py` | Standalone function for batch image saving to HTML pages |

The Visualizer integrates with three output channels:

1. **Local filesystem**: Creates HTML pages with embedded images in `<checkpoints_dir>/<name>/web/`
2. **Weights & Biases**: Logs losses and images to W&B cloud service (optional)
3. **Console and text files**: Prints losses to stdout and appends to `loss_log.txt`

**Sources:** [util/visualizer.py:1-169]()

---

## Visualizer Data Flow

```mermaid
flowchart TB
    train["train.py<br/>Training Loop"]
    model["BaseModel<br/>get_current_losses()<br/>get_current_visuals()"]
    
    train -->|"epoch, iters, losses"| print_current_losses
    train -->|"visuals, epoch"| display_current_results
    train -->|"total_iters, losses"| plot_current_losses
    
    subgraph viz["Visualizer Instance"]
        print_current_losses["print_current_losses()"]
        display_current_results["display_current_results()"]
        plot_current_losses["plot_current_losses()"]
        
        print_current_losses --> console["stdout<br/>with rank info"]
        print_current_losses --> log_file["loss_log.txt<br/>rank 0 only"]
        
        display_current_results --> tensor2im["util.tensor2im()"]
        tensor2im --> save_image_disk["util.save_image()<br/>to web/images/"]
        tensor2im --> wandb_image["wandb.Image()"]
        
        save_image_disk --> html_page["html.HTML()<br/>web/index.html"]
        wandb_image --> wandb_log["wandb_run.log()"]
        
        plot_current_losses --> wandb_losses["wandb_run.log()<br/>loss metrics"]
    end
    
    model --> train
    
    rank_check{"dist.get_rank()<br/>== 0?"}
    display_current_results --> rank_check
    rank_check -->|"Yes"| save_image_disk
    rank_check -->|"No"| skip["Skip I/O"]
```

**Diagram: Visualizer data flow showing how training data flows through the Visualizer to various output channels**

This diagram shows how the training script invokes Visualizer methods with data from the model, and how the Visualizer routes this data to different outputs. Note the distributed training coordination where only rank 0 performs file I/O operations.

**Sources:** [util/visualizer.py:98-169]()

---

## Initialization and Configuration

### Visualizer Constructor

The `Visualizer.__init__()` method performs four initialization steps:

```mermaid
flowchart TD
    init["__init__(opt)"]
    
    init --> step1["Step 1: Cache options<br/>self.opt = opt<br/>self.use_html = opt.isTrain and not opt.no_html<br/>self.use_wandb = opt.use_wandb"]
    
    step1 --> step2_check{"use_wandb<br/>enabled?"}
    step2_check -->|"Yes"| step2a["Step 2a: Initialize wandb<br/>if rank 0:<br/>  wandb.init()<br/>else:<br/>  wandb_run = None"]
    step2_check -->|"No"| step3_check
    
    step2a --> step3_check{"use_html<br/>enabled?"}
    step3_check -->|"Yes"| step3["Step 3: Create HTML structure<br/>web_dir = checkpoints_dir/name/web<br/>img_dir = web_dir/images<br/>util.mkdirs()"]
    step3_check -->|"No"| step4
    
    step3 --> step4["Step 4: Create log file<br/>loss_log.txt with timestamp header"]
```

**Diagram: Visualizer initialization sequence showing conditional setup based on configuration flags**

Key configuration parameters from `opt`:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `opt.isTrain` | bool | Enables HTML output only during training |
| `opt.no_html` | bool | Disables HTML generation if set |
| `opt.use_wandb` | bool | Enables Weights & Biases logging |
| `opt.name` | str | Experiment name used in directories and W&B run name |
| `opt.checkpoints_dir` | str | Root directory for checkpoints and logs |
| `opt.display_winsize` | int | Width for images in HTML pages |
| `opt.wandb_project_name` | str | W&B project name (default: "CycleGAN-and-pix2pix") |

**Sources:** [util/visualizer.py:46-83]()

---

## Core Functionality

### Image Visualization

#### display_current_results()

Saves generated images to both W&B and local HTML files. This method is called periodically during training (controlled by `display_freq` in training options).

```mermaid
flowchart LR
    input["visuals: OrderedDict<br/>{label: tensor}"]
    
    input --> rank_check{"Distributed?<br/>rank != 0?"}
    rank_check -->|"Yes"| return["return early"]
    rank_check -->|"No"| wandb_check
    
    wandb_check{"use_wandb?"}
    wandb_check -->|"Yes"| wandb_path["Convert tensors:<br/>util.tensor2im()<br/>wandb.Image()<br/>wandb_run.log()"]
    wandb_check -->|"No"| html_check
    
    html_check{"use_html?"}
    html_check -->|"Yes"| html_path["Save to disk:<br/>epoch{n:03d}_{label}.png<br/>Update HTML:<br/>html.HTML()"]
    html_check -->|"No"| done["done"]
    
    wandb_path --> html_check
    html_path --> done
```

**Diagram: Image visualization logic flow in display_current_results()**

The method performs these operations:

1. **Distributed coordination**: Returns early if not on rank 0 [util/visualizer.py:101-102]()
2. **W&B logging**: Converts tensors to numpy arrays via `util.tensor2im()`, wraps in `wandb.Image` objects, and logs with step number [util/visualizer.py:104-110]()
3. **HTML generation**: Saves images as PNG files with naming pattern `epoch{n:03d}_{label}.png` and updates HTML index [util/visualizer.py:112-132]()

**Sources:** [util/visualizer.py:98-132]()

#### save_images() Function

A standalone utility function for batch saving images to HTML during testing:

```python
# Function signature
save_images(webpage, visuals, image_path, aspect_ratio=1.0, width=256)
```

This function iterates through the `visuals` OrderedDict, converts each tensor to a displayable numpy array, saves it to disk, and adds it to the HTML webpage object. It's used primarily by the testing script to generate result galleries.

**Sources:** [util/visualizer.py:12-37]()

---

### Loss Logging

#### print_current_losses()

Prints training losses to console and appends them to the log file. This method is called at every iteration during training.

Key features:

1. **Multi-process printing**: All ranks print to console with rank identifier for debugging distributed training [util/visualizer.py:158-163]()
2. **Single-process logging**: Only rank 0 writes to the log file to avoid conflicts [util/visualizer.py:165-168]()
3. **Performance metrics**: Includes computational time (`t_comp`) and data loading time (`t_data`) per sample [util/visualizer.py:155-156]()

Output format:
```
[Rank 0] (epoch: 1, iters: 100, time: 0.032, data: 0.005) , D_A: 0.523, G_A: 2.145, cycle_A: 1.234
```

**Sources:** [util/visualizer.py:148-168]()

#### plot_current_losses()

Logs loss values to Weights & Biases with global step tracking:

```mermaid
flowchart LR
    input["total_iters: int<br/>losses: OrderedDict"]
    
    input --> dist_check{"dist.is_initialized()<br/>and rank != 0?"}
    dist_check -->|"Yes"| return["return early"]
    dist_check -->|"No"| wandb_check
    
    wandb_check{"use_wandb?"}
    wandb_check -->|"Yes"| log["wandb_run.log(losses,<br/>step=total_iters)"]
    wandb_check -->|"No"| done["done"]
    
    log --> done
```

**Diagram: Loss logging flow in plot_current_losses()**

The `total_iters` parameter represents the cumulative iteration count across all epochs, enabling continuous loss curves in W&B.

**Sources:** [util/visualizer.py:134-146]()

---

## HTML Report Generation

The Visualizer creates a self-contained HTML visualization using the `html.HTML` class wrapper around the `dominate` library.

### HTML Structure

```
<checkpoints_dir>/<name>/
├── web/
│   ├── index.html          # Main page with embedded images
│   └── images/
│       ├── epoch001_real_A.png
│       ├── epoch001_fake_B.png
│       ├── epoch002_real_A.png
│       └── ...
└── loss_log.txt           # Text log of all losses
```

### HTML Page Organization

The HTML page is organized by epoch in reverse chronological order (newest first). For each epoch, all visual types are displayed side-by-side [util/visualizer.py:122-131]():

```
Experiment name = experiment_name

epoch [2]
[real_A] [fake_B] [rec_A] [real_B] [fake_A] [rec_B]

epoch [1]
[real_A] [fake_B] [rec_A] [real_B] [fake_A] [rec_B]
```

The page auto-refreshes every second (`refresh=1`) to show new results during training [util/visualizer.py:121]().

**Sources:** [util/visualizer.py:74-78](), [util/visualizer.py:112-132]()

---

## Weights & Biases Integration

### Initialization

W&B is initialized only on the main process (rank 0) in distributed training environments:

```python
# Pseudo-code from visualizer.py:65-72
if self.use_wandb:
    if not dist.is_initialized() or dist.get_rank() == 0:
        wandb.init(project=wandb_project_name, name=opt.name, config=opt)
        wandb_run._label(repo="CycleGAN-and-pix2pix")
    else:
        self.wandb_run = None
```

The initialization:
1. Creates a W&B run with the experiment name
2. Logs all command-line options as hyperparameters (`config=opt`)
3. Tags the run with the repository name for organization

**Sources:** [util/visualizer.py:64-72]()

### Logged Artifacts

| Artifact Type | Method | W&B Key Format | Content |
|---------------|--------|----------------|---------|
| Generated Images | `display_current_results()` | `results/{label}` | `wandb.Image` with caption showing step number |
| Loss Values | `plot_current_losses()` | Direct loss names | Scalar values (e.g., `D_A`, `G_A`, `cycle_A`) |

All logging uses the `step` parameter to ensure proper alignment on W&B dashboards. The `total_iters` parameter serves as the global step counter across epochs [util/visualizer.py:110](), [util/visualizer.py:146]().

**Sources:** [util/visualizer.py:104-110](), [util/visualizer.py:134-146]()

---

## Distributed Training Coordination

The Visualizer implements careful coordination to ensure only rank 0 performs I/O operations in distributed training:

### Rank Checking Strategy

```mermaid
flowchart TB
    method["Visualizer method called"]
    
    method --> check_type{"Method type?"}
    
    check_type -->|"print_current_losses()"| console["All ranks print to console<br/>with rank identifier"]
    console --> file_check{"rank == 0?"}
    file_check -->|"Yes"| write_file["Write to loss_log.txt"]
    file_check -->|"No"| skip1["Skip file I/O"]
    
    check_type -->|"display_current_results()<br/>plot_current_losses()"| early_check{"dist.is_initialized()<br/>and rank != 0?"}
    early_check -->|"Yes"| return["return early<br/>no output"]
    early_check -->|"No"| perform["Perform logging/saving"]
```

**Diagram: Distributed training coordination strategy showing different approaches for different methods**

### Implementation Details

Three different rank-checking patterns are used:

1. **Environment variable check** (`print_current_losses`):
   ```python
   local_rank = int(os.environ.get("LOCAL_RANK", 0))
   # All ranks print with rank info
   # Only rank 0 writes to file
   ```
   [util/visualizer.py:158-168]()

2. **Torch distributed check** (`display_current_results`):
   ```python
   if "LOCAL_RANK" in os.environ and dist.is_initialized() and dist.get_rank() != 0:
       return
   ```
   [util/visualizer.py:101-102]()

3. **Simple distributed check** (`plot_current_losses`):
   ```python
   if dist.is_initialized() and dist.get_rank() != 0:
       return
   ```
   [util/visualizer.py:142-143]()

This design prevents:
- Duplicate file writes that could cause corruption
- Redundant W&B logging that inflates storage costs
- Race conditions when multiple processes access the same files

**Sources:** [util/visualizer.py:101-102](), [util/visualizer.py:142-143](), [util/visualizer.py:158-168]()

---

## Usage Patterns

### Training Script Integration

The Visualizer is instantiated once at the beginning of training and called at specific points in the training loop:

```mermaid
sequenceDiagram
    participant train as train.py
    participant viz as Visualizer
    participant model as BaseModel
    participant wandb as W&B Service
    
    train->>viz: __init__(opt)
    viz->>wandb: wandb.init() [rank 0 only]
    
    loop Each Epoch
        loop Each Iteration
            train->>model: optimize_parameters()
            
            alt Every print_freq iterations
                train->>model: get_current_losses()
                model-->>train: OrderedDict of losses
                train->>viz: print_current_losses(epoch, iters, losses, t_comp, t_data)
                viz->>viz: Print to console [all ranks]
                viz->>viz: Append to loss_log.txt [rank 0]
            end
            
            alt Every display_freq iterations
                train->>model: get_current_visuals()
                model-->>train: OrderedDict of tensors
                train->>viz: display_current_results(visuals, epoch, total_iters)
                viz->>wandb: Log images [rank 0]
                viz->>viz: Save to HTML [rank 0]
            end
            
            train->>viz: plot_current_losses(total_iters, losses)
            viz->>wandb: Log loss scalars [rank 0]
        end
    end
```

**Diagram: Sequence diagram showing Visualizer integration in the training loop**

**Sources:** [util/visualizer.py:40-169]()

### Testing Script Integration

During testing, the standalone `save_images()` function is used instead of the full `Visualizer` class methods:

```python
# Typical testing usage pattern
webpage = html.HTML(web_dir, 'Experiment = %s' % name, refresh=0)
for i, data in enumerate(dataset):
    model.set_input(data)
    model.test()
    visuals = model.get_current_visuals()
    img_path = model.get_image_paths()
    save_images(webpage, visuals, img_path, aspect_ratio=aspect_ratio, width=width)
webpage.save()
```

This simpler pattern is appropriate for testing because:
- No iterative training requires loss logging
- Results are typically generated once per test image
- No W&B logging is needed during inference

**Sources:** [util/visualizer.py:12-37]()

---

## Helper Methods

### Global Step Calculation

```python
def set_dataset_size(self, dataset_size):
    """Set the dataset size for global step calculation"""
    self.dataset_size = dataset_size

def _calculate_global_step(self, epoch, epoch_iter):
    """Calculate global step from epoch and epoch_iter"""
    return (epoch - 1) * self.dataset_size + epoch_iter
```

These methods support converting epoch-based iteration counts to global step numbers for W&B logging. The formula assumes `epoch` starts from 1 and `epoch_iter` accumulates within each epoch.

**Sources:** [util/visualizer.py:89-96]()

### State Management

```python
def reset(self):
    """Reset the self.saved status"""
    self.saved = False
```

The `saved` flag tracks whether results have been saved for the current display cycle. This prevents redundant saves when `display_current_results()` is called multiple times in the same display interval. The flag is reset at the start of each epoch.

**Sources:** [util/visualizer.py:85-87]()

---

## Related Systems

The Visualizer works closely with:

- **Training Script**: Orchestrates when visualization occurs [Training Script](#6.1)
- **BaseModel**: Provides `get_current_losses()` and `get_current_visuals()` methods [Base Model](#3.1)
- **HTML Utility**: Wraps the `dominate` library for HTML generation
- **Util Module**: Provides `tensor2im()` for tensor-to-image conversion and `save_image()` for disk I/O [Utilities](#9)
- **Distributed Training**: Coordinates across multiple processes [Distributed Training](#6.2)

---

# Page: Image Pool

# Image Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/image_pool.py](util/image_pool.py)
- [util/visualizer.py](util/visualizer.py)

</details>



## Purpose and Scope

This page documents the `ImagePool` class, which implements a buffer for storing previously generated images to stabilize GAN discriminator training. The image pool is used by the CycleGAN model to prevent the discriminator from being trained exclusively on the latest generator outputs, which can lead to training instability.

For information about the CycleGAN model that uses this utility, see [CycleGAN Model](#3.2). For details about the overall training loop, see [Training Script](#6.1).

**Sources:** [util/image_pool.py:1-55]()

---

## Overview

The `ImagePool` class addresses a key challenge in GAN training: **discriminator overfitting to the most recent generator outputs**. Without buffering, discriminators only see images from the current iteration's generator, which can cause oscillations and training instability. By maintaining a history of generated images and randomly selecting from this buffer during training, the discriminator receives a more diverse set of samples, leading to more stable gradient signals.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Buffer Size** | Configurable pool size (typically 50 images) |
| **Selection Strategy** | 50/50 random chance between returning buffered vs. current image |
| **Fill Behavior** | Always accepts new images until buffer is full |
| **Replacement Policy** | Random replacement when buffer is at capacity |
| **Bypass Mode** | If `pool_size=0`, acts as pass-through (no buffering) |

**Sources:** [util/image_pool.py:5-22]()

---

## Class Architecture

### ImagePool Class Interface

```mermaid
classDiagram
    class ImagePool {
        -int pool_size
        -int num_imgs
        -list images
        +__init__(pool_size)
        +query(images) torch.Tensor
    }
    
    note for ImagePool "util/image_pool.py"
```

**Diagram: ImagePool Class Structure**

The `ImagePool` class maintains three core attributes:
- `pool_size`: Maximum number of images to store
- `num_imgs`: Current count of images in the buffer
- `images`: List containing the buffered image tensors

**Sources:** [util/image_pool.py:5-22]()

---

## Buffer Management Strategy

### Initialization

The `__init__` method accepts a single parameter `pool_size`:

```python
def __init__(self, pool_size):
    self.pool_size = pool_size
    if self.pool_size > 0:
        self.num_imgs = 0
        self.images = []
```

If `pool_size` is 0, the buffer is not created, and the pool operates in pass-through mode. This allows users to disable buffering without changing model code.

**Sources:** [util/image_pool.py:12-21]()

### Query Logic

The `query` method implements the core buffering strategy. It accepts a batch of images from the generator and returns a potentially mixed set of current and historical images.

```mermaid
flowchart TD
    A["query(images)"] --> B{"pool_size == 0?"}
    B -->|Yes| C["Return input images<br/>(pass-through)"]
    B -->|No| D["Process each image<br/>in batch"]
    
    D --> E{"Buffer full?<br/>(num_imgs < pool_size)"}
    E -->|No| F["Add image to buffer<br/>num_imgs++<br/>Return current image"]
    E -->|Yes| G{"Random 50/50"}
    
    G -->|"p > 0.5"| H["Select random buffered image<br/>Replace with current image<br/>Return buffered image"]
    G -->|"p <= 0.5"| I["Return current image<br/>(no replacement)"]
    
    F --> J["Concatenate all<br/>return_images"]
    H --> J
    I --> J
    J --> K["Return batch"]
    
    C --> K
```

**Diagram: ImagePool Query Flow**

**Sources:** [util/image_pool.py:23-54]()

### Detailed Behavior

The buffer management follows three distinct phases:

**Phase 1: Buffer Filling (num_imgs < pool_size)**
- All incoming images are added to the buffer
- Current images are returned unchanged
- Buffer grows until it reaches `pool_size`

[util/image_pool.py:40-43]()

**Phase 2: Randomized Selection (buffer full, p > 0.5)**
- Randomly select an index from the buffer
- Clone the selected buffered image
- Replace the buffered image with the current image
- Return the cloned buffered image

[util/image_pool.py:45-50]()

**Phase 3: Current Pass-through (buffer full, p ≤ 0.5)**
- Return the current image without modification
- Do not update the buffer

[util/image_pool.py:51-52]()

**Sources:** [util/image_pool.py:35-54]()

---

## Usage in CycleGAN Training

### Integration Pattern

The `ImagePool` is instantiated and used by the CycleGAN model to buffer fake images before passing them to the discriminator. This pattern is repeated for both domains in bidirectional translation.

```mermaid
graph LR
    subgraph "CycleGAN Model"
        GA["Generator G_A<br/>(A→B)"]
        GB["Generator G_B<br/>(B→A)"]
        DA["Discriminator D_A"]
        DB["Discriminator D_B"]
        
        PoolA["ImagePool<br/>fake_A_pool"]
        PoolB["ImagePool<br/>fake_B_pool"]
    end
    
    RealA["Real Domain A<br/>Images"] --> GA
    RealB["Real Domain B<br/>Images"] --> GB
    
    GA -->|"fake_B"| PoolB
    GB -->|"fake_A"| PoolA
    
    PoolB -->|"buffered fake_B"| DB
    PoolA -->|"buffered fake_A"| DA
    
    RealA --> DA
    RealB --> DB
```

**Diagram: ImagePool Integration in CycleGAN**

In the CycleGAN training loop:
1. Generator G_A produces fake domain B images from real domain A inputs
2. These fake images pass through `fake_B_pool.query()`
3. The buffered images are used to train discriminator D_B
4. The same pattern applies symmetrically for the A→B direction

**Sources:** From knowledge of CycleGAN architecture (see [CycleGAN Model](#3.2))

---

## Configuration

### Pool Size Parameter

The buffer size is controlled by the `--pool_size` command-line argument, defined in the training options:

| Parameter | Default Value | Effect |
|-----------|--------------|--------|
| `--pool_size 0` | N/A | Disables buffering (pass-through mode) |
| `--pool_size 50` | **Default** | Standard buffer size for CycleGAN |
| `--pool_size 100+` | N/A | Larger buffer for more diversity (higher memory) |

**Typical Usage:**
```bash
# Standard CycleGAN training with default pool
python train.py --model cycle_gan --pool_size 50

# Disable image pool
python train.py --model cycle_gan --pool_size 0
```

The pool size represents a trade-off:
- **Larger pools**: More diverse historical samples, but higher memory usage
- **Smaller pools**: Lower memory footprint, but less historical diversity
- **Zero pool**: Fastest, minimal memory, but potentially less stable training

**Sources:** From knowledge of training options (see [Training Options](#2.2))

---

## Implementation Details

### Tensor Handling

The `query` method performs careful tensor manipulation to maintain batch structure:

**Per-Image Processing:**
```python
image = torch.unsqueeze(image.data, 0)  # [C, H, W] -> [1, C, H, W]
```

Each image in the input batch is unsqueezed to add a batch dimension, processed individually, then stored or returned.

[util/image_pool.py:39]()

**Batch Reconstruction:**
```python
return_images = torch.cat(return_images, 0)  # List of [1, C, H, W] -> [B, C, H, W]
```

After processing all images, they are concatenated back into a batch tensor.

[util/image_pool.py:53]()

**Sources:** [util/image_pool.py:38-54]()

### Random Number Generation

The pool uses Python's `random` module for both probability determination and index selection:

```python
p = random.uniform(0, 1)  # Decision: use buffered or current?
random_id = random.randint(0, self.pool_size - 1)  # Which buffer slot?
```

Note that `random.randint` is **inclusive** on both endpoints, so `randint(0, pool_size-1)` correctly samples from valid indices.

**Sources:** [util/image_pool.py:45-47]()

---

## Training Stability Impact

### Why Image Pooling Matters

Without the image pool, discriminator updates use only the current generator's outputs:

| Training Iteration | Without Pool | With Pool (size=50) |
|-------------------|--------------|---------------------|
| Iteration 100 | Sees only G₁₀₀'s outputs | Sees mix of G₅₀-G₁₀₀'s outputs |
| Iteration 101 | Sees only G₁₀₁'s outputs | Sees mix of G₅₁-G₁₀₁'s outputs |

This historical mixing provides:
1. **Smoother gradients**: Discriminator doesn't overfit to the latest generator
2. **Reduced oscillation**: Generator can't exploit a temporarily weak discriminator
3. **Better convergence**: More stable adversarial dynamics

### When to Disable

The image pool can be disabled (`--pool_size 0`) in scenarios where:
- **Memory is constrained**: Each buffered image consumes GPU memory
- **Fast prototyping**: Slightly faster training without buffer overhead
- **Non-GAN models**: Models like pix2pix may not always benefit from buffering

**Sources:** From understanding of GAN training dynamics

---

## Memory Considerations

### Memory Footprint Calculation

For a CycleGAN model with two domains:

```
Total Pool Memory = 2 × pool_size × channels × height × width × bytes_per_element

Example (pool_size=50, 256×256 RGB, float32):
= 2 × 50 × 3 × 256 × 256 × 4 bytes
= 2 × 50 × 786,432 bytes
≈ 75 MB
```

| Configuration | Pool Size | Image Size | Memory per Domain | Total (2 domains) |
|--------------|-----------|------------|-------------------|-------------------|
| Standard | 50 | 256×256 RGB | ~37 MB | ~75 MB |
| Large | 100 | 256×256 RGB | ~75 MB | ~150 MB |
| High-res | 50 | 512×512 RGB | ~150 MB | ~300 MB |

**Sources:** Based on tensor memory calculation

---

## Code Example

### Typical Instantiation Pattern

From the CycleGAN model initialization:

```python
# In CycleGANModel.__init__()
self.fake_A_pool = ImagePool(opt.pool_size)  # Buffer for fake domain A images
self.fake_B_pool = ImagePool(opt.pool_size)  # Buffer for fake domain B images
```

### Typical Usage in Training Step

```python
# In CycleGANModel.optimize_parameters()

# Generate fake images
fake_B = self.netG_A(real_A)  # A → B translation
fake_A = self.netG_B(real_B)  # B → A translation

# Query pools (returns buffered images with 50% probability)
fake_B_buffered = self.fake_B_pool.query(fake_B)
fake_A_buffered = self.fake_A_pool.query(fake_A)

# Train discriminators on buffered images
loss_D_B = self.backward_D_B(fake_B_buffered)
loss_D_A = self.backward_D_A(fake_A_buffered)
```

**Sources:** Based on CycleGAN training pattern (see [CycleGAN Model](#3.2))

---

## Summary

The `ImagePool` class provides a simple but effective mechanism for stabilizing GAN training by maintaining a history of generated images. Key takeaways:

- **Location**: [util/image_pool.py:5-55]()
- **Primary User**: CycleGAN model (one pool per domain)
- **Configuration**: `--pool_size` argument (default: 50)
- **Strategy**: 50/50 random selection between current and buffered images
- **Memory Cost**: ~75 MB for standard CycleGAN with default settings

The image pool is optional but recommended for most GAN training scenarios where memory permits, as it significantly improves training stability with minimal computational overhead.

**Sources:** [util/image_pool.py:1-55]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/train_options.py](options/train_options.py)
- [util/util.py](util/util.py)

</details>



The utilities subsystem provides common helper functions used throughout the codebase for image processing, tensor conversion, directory management, distributed training initialization, and debugging. These functions serve as cross-cutting concerns that support the model, data, and training systems.

For visualization and monitoring functionality, see [Visualization and Monitoring](#8). For the ImagePool buffer used in GAN training, see [Image Pool](#8.2).

## Overview

The utilities system is primarily implemented in [util/util.py](). It provides low-level helper functions that are called by higher-level systems throughout the codebase. These utilities handle four main categories of operations:

| Category | Functions | Used By |
|----------|-----------|---------|
| **Image Conversion** | `tensor2im`, `save_image` | Visualizer, test script, data pipeline |
| **Distributed Training** | `init_ddp`, `cleanup_ddp` | Training script, model initialization |
| **Directory Management** | `mkdir`, `mkdirs` | Training/testing scripts, visualizer |
| **Debugging** | `diagnose_network`, `print_numpy` | Model development, troubleshooting |

**Sources:** [util/util.py:1-131]()

## Utility Function Integration

The following diagram shows how utility functions integrate into the major system workflows:

```mermaid
graph TB
    subgraph "Training Script"
        train_start["train.py main()"]
        train_setup["Setup phase"]
        train_loop["Training loop"]
        train_end["Cleanup phase"]
    end
    
    subgraph "Model System"
        model_init["Model.__init__()"]
        model_forward["forward()"]
        model_backward["backward()"]
    end
    
    subgraph "Visualization System"
        viz_display["Visualizer.display_current_results()"]
        viz_html["Visualizer.save_images()"]
    end
    
    subgraph "util/util.py Functions"
        init_ddp["init_ddp()"]
        cleanup_ddp["cleanup_ddp()"]
        tensor2im["tensor2im()"]
        save_image["save_image()"]
        mkdirs["mkdirs()"]
        diagnose["diagnose_network()"]
    end
    
    train_start --> init_ddp
    init_ddp --> train_setup
    train_setup --> mkdirs
    
    train_loop --> model_forward
    model_forward --> model_backward
    model_backward -.optional.-> diagnose
    
    train_loop --> viz_display
    viz_display --> tensor2im
    viz_display --> save_image
    viz_html --> save_image
    viz_html --> mkdirs
    
    train_end --> cleanup_ddp
    
    style init_ddp fill:#f9f9f9
    style cleanup_ddp fill:#f9f9f9
    style tensor2im fill:#f9f9f9
    style save_image fill:#f9f9f9
    style mkdirs fill:#f9f9f9
    style diagnose fill:#f9f9f9
```

**Sources:** [util/util.py:1-131]()

## Image Conversion Utilities

### tensor2im Function

The `tensor2im` function converts PyTorch tensor arrays into numpy image arrays suitable for display or saving. This is a critical function in the visualization pipeline.

**Function signature:** `tensor2im(input_image, imtype=np.uint8)`

**Conversion process:**

```mermaid
graph LR
    A["Input Tensor<br/>[-1, 1] range<br/>CxHxW format"] --> B["Extract first batch item<br/>.data[0]"]
    B --> C["Convert to CPU numpy<br/>.cpu().float().numpy()"]
    C --> D{"Grayscale?<br/>C==1"}
    D -->|Yes| E["Tile to 3 channels<br/>np.tile(..., (3,1,1))"]
    D -->|No| F["Keep as is"]
    E --> G["Transpose to HxWxC<br/>np.transpose(..., (1,2,0))"]
    F --> G
    G --> H["Denormalize<br/>(x + 1) / 2.0 * 255.0"]
    H --> I["Convert to uint8<br/>.astype(imtype)"]
    I --> J["Output numpy array<br/>[0, 255] range<br/>HxWxC format"]
```

The function performs these steps [util/util.py:12-30]():

1. **Batch extraction**: Takes the first image from a batch using `[0]` indexing
2. **Device transfer**: Moves tensor from GPU to CPU via `.cpu()`
3. **Grayscale handling**: Converts single-channel images to 3-channel by tiling
4. **Channel reordering**: Transposes from `(C, H, W)` to `(H, W, C)` format
5. **Denormalization**: Converts from `[-1, 1]` to `[0, 255]` range
6. **Type casting**: Converts to `uint8` for standard image formats

**Sources:** [util/util.py:12-30]()

### save_image Function

The `save_image` function writes numpy image arrays to disk using PIL (Python Imaging Library).

**Function signature:** `save_image(image_numpy, image_path, aspect_ratio=1.0)`

**Key features:**
- Accepts numpy arrays in `(H, W, C)` format with values in `[0, 255]` range
- Supports aspect ratio adjustment via the `aspect_ratio` parameter
- Uses bicubic interpolation for resizing operations
- Automatically creates parent directories if they don't exist (via PIL)

**Aspect ratio handling:**
- `aspect_ratio > 1.0`: Widens the image by scaling width
- `aspect_ratio < 1.0`: Narrows the image by scaling height
- `aspect_ratio == 1.0`: No resizing

**Sources:** [util/util.py:78-93]()

## Distributed Training Utilities

The distributed training utilities enable multi-GPU training using PyTorch's Distributed Data Parallel (DDP) framework. For details on how distributed training works in the training loop, see [Distributed Training](#6.2).

### init_ddp Function

The `init_ddp` function initializes distributed training by detecting environment variables and configuring the appropriate device.

```mermaid
graph TD
    A["init_ddp() called"] --> B{"WORLD_SIZE<br/>environment variable<br/>exists and > 1?"}
    B -->|Yes| C["DDP mode detected"]
    B -->|No| D["Single-process mode"]
    
    C --> E{"dist.is_initialized()?"}
    E -->|No| F["dist.init_process_group<br/>backend='nccl'"]
    E -->|Yes| G["Skip initialization"]
    
    F --> H["Get LOCAL_RANK from env"]
    G --> H
    H --> I["device = cuda:LOCAL_RANK"]
    I --> J["torch.cuda.set_device(LOCAL_RANK)"]
    
    D --> K{"torch.cuda.is_available()?"}
    K -->|Yes| L["device = cuda:0"]
    K -->|No| M["device = cpu"]
    
    L --> N["torch.cuda.set_device(0)"]
    
    J --> O["Print device info"]
    N --> O
    M --> O
    O --> P["Return device"]
```

**Environment variables used:**
- `WORLD_SIZE`: Total number of processes across all nodes
- `LOCAL_RANK`: GPU index on the current node (0 to N-1)

**Backend selection:** Uses NCCL (NVIDIA Collective Communications Library) for efficient GPU communication.

**Sources:** [util/util.py:53-69]()

### cleanup_ddp Function

The `cleanup_ddp` function properly tears down the distributed process group.

**Function signature:** `cleanup_ddp()`

This function checks if DDP is initialized via `dist.is_initialized()` and calls `dist.destroy_process_group()` to clean up resources. It should be called at the end of training to prevent resource leaks.

**Sources:** [util/util.py:73-75]()

## Directory Management Utilities

### mkdir Function

The `mkdir` function creates a single directory with all necessary parent directories.

**Function signature:** `mkdir(path)`

**Implementation:** Uses `Path(path).mkdir(parents=True, exist_ok=True)` from Python's pathlib module.

**Behavior:**
- Creates all parent directories if they don't exist (`parents=True`)
- Does not raise an error if the directory already exists (`exist_ok=True`)
- Thread-safe and handles race conditions

**Sources:** [util/util.py:124-130]()

### mkdirs Function

The `mkdirs` function creates multiple directories from a list of paths.

**Function signature:** `mkdirs(paths)`

**Usage patterns:**
```python
# Single path (converted internally)
mkdirs('/path/to/dir')

# Multiple paths
mkdirs(['/path/to/dir1', '/path/to/dir2', '/path/to/dir3'])
```

This function delegates to `mkdir` for each path in the input. It handles both single paths (strings) and lists of paths.

**Sources:** [util/util.py:111-121]()

## Debugging Utilities

### diagnose_network Function

The `diagnose_network` function calculates and prints gradient statistics for a neural network, useful for diagnosing training issues.

**Function signature:** `diagnose_network(net, name="network")`

**Computation:**

```mermaid
graph LR
    A["Input network"] --> B["Iterate through<br/>net.parameters()"]
    B --> C{"param.grad<br/>is not None?"}
    C -->|Yes| D["Add torch.mean(torch.abs(grad))<br/>to running sum"]
    C -->|No| E["Skip parameter"]
    D --> F["Increment count"]
    E --> B
    F --> B
    B --> G["Compute mean = sum / count"]
    G --> H["Print network name<br/>and mean gradient"]
```

**Use cases:**
- Detecting vanishing gradients (mean close to 0)
- Detecting exploding gradients (mean very large)
- Comparing gradient magnitudes across different network components
- Debugging learning rate issues

**Output format:**
```
network_name
tensor(mean_gradient_value)
```

**Sources:** [util/util.py:33-49]()

### print_numpy Function

The `print_numpy` function displays statistical information about numpy arrays.

**Function signature:** `print_numpy(x, val=True, shp=False)`

**Parameters:**
- `x`: Input numpy array
- `val`: If True, prints statistical values (mean, min, max, median, std)
- `shp`: If True, prints array shape

**Output format:**
```
shape, (H, W, C)  # if shp=True
mean = X.XXX, min = X.XXX, max = X.XXX, median = X.XXX, std=X.XXX  # if val=True
```

This function is useful for:
- Verifying data preprocessing results
- Checking normalization ranges
- Debugging unexpected tensor values
- Comparing distributions across datasets

**Sources:** [util/util.py:96-108]()

## Utility Function Call Flow

The following diagram maps specific utility functions to their caller locations in the codebase:

```mermaid
graph TB
    subgraph "train.py"
        T1["main()"]
        T2["Training loop iteration"]
    end
    
    subgraph "test.py"
        TE1["main()"]
        TE2["Test loop iteration"]
    end
    
    subgraph "models/base_model.py"
        M1["BaseModel.save_networks()"]
        M2["BaseModel.setup()"]
    end
    
    subgraph "util/visualizer.py"
        V1["Visualizer.display_current_results()"]
        V2["Visualizer.save_images()"]
    end
    
    subgraph "util/util.py"
        U1["init_ddp()"]
        U2["cleanup_ddp()"]
        U3["tensor2im()"]
        U4["save_image()"]
        U5["mkdirs()"]
    end
    
    T1 -->|"Initialize device<br/>and DDP"| U1
    T2 -->|"End of training"| U2
    
    TE1 -->|"Initialize device"| U1
    
    M1 -->|"Create checkpoint<br/>directory"| U5
    M2 -.optional.-> U1
    
    V1 -->|"Convert tensors<br/>for display"| U3
    V2 -->|"Convert tensors"| U3
    V2 -->|"Save to disk"| U4
    V2 -->|"Create output<br/>directories"| U5
    
    TE2 -->|"Save test results"| U4
    
    style U1 fill:#f9f9f9
    style U2 fill:#f9f9f9
    style U3 fill:#f9f9f9
    style U4 fill:#f9f9f9
    style U5 fill:#f9f9f9
```

**Sources:** [util/util.py:1-131]()

## Common Usage Patterns

### Image Processing Pipeline

A typical image processing pipeline using utilities:

```mermaid
sequenceDiagram
    participant Model
    participant Visualizer
    participant tensor2im
    participant save_image
    participant Disk
    
    Model->>Model: forward()
    Model->>Visualizer: Pass output tensors
    Visualizer->>tensor2im: Convert tensor [-1,1]
    tensor2im->>tensor2im: Denormalize to [0,255]
    tensor2im->>tensor2im: Transpose to HxWxC
    tensor2im-->>Visualizer: Return numpy array
    Visualizer->>save_image: Write to disk
    save_image->>save_image: Convert to PIL.Image
    save_image->>Disk: Save as PNG/JPG
```

**Sources:** [util/util.py:12-93]()

### Distributed Training Setup

The initialization sequence for distributed training:

```mermaid
sequenceDiagram
    participant Script as train.py
    participant init_ddp
    participant Environment
    participant Torch
    
    Script->>init_ddp: Call at startup
    init_ddp->>Environment: Check WORLD_SIZE
    Environment-->>init_ddp: Value or None
    
    alt DDP mode (WORLD_SIZE > 1)
        init_ddp->>Torch: dist.init_process_group('nccl')
        init_ddp->>Environment: Get LOCAL_RANK
        Environment-->>init_ddp: GPU index
        init_ddp->>Torch: torch.cuda.set_device(LOCAL_RANK)
        init_ddp-->>Script: Return cuda:LOCAL_RANK
    else Single GPU mode
        init_ddp->>Torch: torch.cuda.set_device(0)
        init_ddp-->>Script: Return cuda:0
    end
    
    Script->>Script: Continue training
    Script->>Script: Training complete
    Script->>init_ddp: cleanup_ddp()
    init_ddp->>Torch: dist.destroy_process_group()
```

**Sources:** [util/util.py:53-75]()

## Relationship to Other Systems

The utilities system interacts with nearly every other component in the codebase:

| System | Utilities Used | Purpose |
|--------|---------------|---------|
| **Training Script** | `init_ddp`, `cleanup_ddp`, `mkdirs` | Initialize DDP, create checkpoint directories |
| **Testing Script** | `init_ddp`, `save_image` | Initialize device, save test results |
| **Visualizer** | `tensor2im`, `save_image`, `mkdirs` | Convert and save visualizations |
| **Models** | `mkdirs` | Create checkpoint directories |
| **Base Model** | `init_ddp` (indirectly) | Device setup for network initialization |
| **Datasets** | None directly | Utilities are used by consumers of dataset outputs |

The utilities are stateless helper functions that do not maintain internal state or depend on configuration options. This makes them highly reusable across different contexts.

**Sources:** [util/util.py:1-131]()

## Implementation Notes

### Thread Safety

The directory management functions (`mkdir`, `mkdirs`) use `pathlib.Path.mkdir()` with `exist_ok=True`, which is thread-safe and handles race conditions where multiple processes attempt to create the same directory simultaneously.

### GPU Memory Management

The `tensor2im` function explicitly moves tensors to CPU using `.cpu()` before conversion to numpy. This prevents memory leaks when processing many images during visualization, as GPU memory is freed once the tensor is transferred.

### Distributed Training Assumptions

The `init_ddp` function assumes:
- Environment variables are set by the launcher (e.g., `torchrun`, `torch.distributed.launch`)
- NCCL backend is available (requires CUDA-enabled GPUs)
- Each process has exclusive access to one GPU

For non-GPU environments, the function gracefully falls back to CPU mode.

**Sources:** [util/util.py:1-131]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_es.md](docs/README_es.md)
- [docs/qa.md](docs/qa.md)
- [docs/tips.md](docs/tips.md)

</details>



This page documents the evaluation methods and metrics used in the pytorch-CycleGAN-and-pix2pix repository. It explains how to quantitatively and qualitatively assess the performance of trained image-to-image translation models. For information about testing procedures and inference, see [Testing](#6).

## Overview of Evaluation Approaches

Evaluating GANs and image-to-image translation models is challenging because traditional pixel-wise metrics often don't capture perceptual quality. The repository provides several approaches:

```mermaid
flowchart TD
    subgraph "Evaluation Methods"
        direction TB
        A["Qualitative Evaluation"] --> A1["Visual Inspection"]
        A --> A2["HTML Results Pages"]
        A --> A3["Visdom Visualization"]
        
        B["Quantitative Evaluation"] --> B1["Task-Specific Metrics"]
        B1 --> B11["FCN-Score (Cityscapes)"]
        B1 --> B12["User Studies"]
        
        B --> B2["Standard GAN Metrics"]
        B2 --> B21["FID"]
        B2 --> B22["Others (LPIPS, etc.)"]
    end
```

Sources: [docs/qa.md:97-102](), [docs/qa.md:92-93]()

## Qualitative Evaluation

The most basic form of evaluation is visual inspection of the generated results. The repository automatically generates HTML pages to help with visual comparison:

1. During testing, results are saved to `./results/[experiment_name]/` 
2. An HTML page is created that allows side-by-side comparison of inputs and outputs
3. The Visdom server can also be used during training to visualize progress

For optimal qualitative assessment:

- Examine a diverse set of test examples
- Look for common artifacts (checkerboard patterns, color shifts)
- Compare identity preservation in the output
- For unpaired translation, check if the style was transferred without changing the content

Sources: [docs/tips.md:7-9]()

## Quantitative Evaluation

### FCN-Score for Cityscapes Dataset

The repository includes a specialized evaluation method for the labels→photos task on the Cityscapes dataset. This approach uses a pre-trained FCN-8s semantic segmentation model to evaluate how well synthetic photos can be mapped back to semantic labels.

```mermaid
flowchart LR
    subgraph "Cityscapes Evaluation Pipeline"
        direction LR
        A["Generated Images"] --> B["FCN-8s Model"]
        B --> C["Semantic Segmentation"]
        C --> D["Compare with GT Labels"]
        D --> E["Compute Metrics:<br>- Mean pixel accuracy<br>- Mean class accuracy<br>- Mean class IoU"]
    end
```

To run the Cityscapes evaluation:

1. Download the pre-trained FCN-8s model:
   ```bash
   bash ./scripts/eval_cityscapes/download_fcn8s.sh
   ```

2. Add the evaluation code to your Python path:
   ```bash
   export PYTHONPATH=${PYTHONPATH}:./scripts/eval_cityscapes/
   ```

3. Run the evaluation script:
   ```bash
   python ./scripts/eval_cityscapes/evaluate.py \
       --cityscapes_dir /path/to/original/cityscapes/dataset/ \
       --result_dir /path/to/your/predictions/ \
       --output_dir /path/to/output/directory/
   ```

The script generates a text file with metrics including:
- Mean pixel accuracy
- Mean class accuracy
- Mean class IoU (Intersection over Union)
- Per-class accuracy and IoU for all 19 classes

**Important Notes:**
- The FCN model was trained on 256×256 images, which are upsampled to 1024×2048 for evaluation
- Your test results should be 256×256, which will be automatically upsampled by the evaluation code
- Be careful not to change the aspect ratio of original images during training

Sources: [scripts/eval_cityscapes/evaluate.py:17-66](), [docs/tips.md:59-74]()

### Implementation Details

The evaluation process for Cityscapes involves several steps:

1. Loading the pre-trained FCN-8s model with Caffe
2. Processing each generated image in the validation set
3. Computing a confusion matrix (histogram) between predicted and ground truth labels
4. Calculating evaluation metrics from this histogram

The key functions involved in this process are:

| Function | Purpose |
|----------|---------|
| `evaluate.main()` | Main evaluation loop |
| `segrun()` | Runs the FCN-8s model on an input image |
| `fast_hist()` | Creates a confusion matrix from predicted and ground truth labels |
| `get_scores()` | Calculates evaluation metrics from the confusion matrix |

Sources: [scripts/eval_cityscapes/evaluate.py:21-67](), [scripts/eval_cityscapes/util.py:17-42]()

## General GAN Evaluation Metrics

Beyond task-specific metrics, there are several general approaches to evaluate GANs that are commonly used with this codebase:

### Fréchet Inception Distance (FID)

FID is a popular metric that measures the distance between the feature distributions of real and generated images using an Inception network. Lower FID values indicate better quality and more realistic image generation.

While not directly implemented in the repository, many researchers use this metric when reporting results with models trained using this codebase.

### User Studies

For applications where perceptual quality is paramount, user studies remain one of the most reliable evaluation methods. The CycleGAN paper used:

- Forced-choice perceptual studies (A/B tests)
- "Real vs. Fake" tests to measure photorealism

When conducting user studies:
- Use Amazon Mechanical Turk or similar platforms
- Present images for limited time (e.g., 1 second)
- Collect responses from multiple participants
- Report statistical significance of results

Sources: [docs/qa.md:97-102]()

## Best Practices for Evaluation

### Loss Curves and Training Dynamics

It's important to note that loss curves alone aren't very informative for GAN evaluation:

- GAN losses typically oscillate during training and don't reliably converge
- For DCGAN and LSGAN objectives, G and D losses going up and down is normal
- Periodically generate samples to visually check progress rather than relying solely on loss values

### Custom Evaluation for Specific Applications

For specialized applications, consider domain-specific metrics:

- For style transfer: style and content similarity metrics
- For super-resolution: PSNR, SSIM
- For medical applications: domain-specific accuracy metrics

Sources: [docs/qa.md:41-42](), [docs/qa.md:46-47](), [docs/tips.md:46-47]()

## Edge Detection for Image Processing and Evaluation

The repository includes scripts for extracting edges from photos, which can be useful for certain evaluation tasks or as part of data preprocessing:

```mermaid
flowchart LR
    subgraph "Edge Detection Pipeline"
        A["Input Image"] --> B["HED Edge Detection<br>(batch_hed.py)"]
        B --> C["Edge Map (.mat file)"]
        C --> D["Post-processing<br>(PostprocessHED.m)"]
        D --> E["Final Simplified Edges"]
    end
```

To extract edges:

1. Set up the HED edge detection environment following instructions in `batch_hed.py`
2. Run the batch processing script:
   ```bash
   python batch_hed.py --images_dir=/path/to/photos/ --hed_mat_dir=/path/to/output/
   ```
3. Run MATLAB post-processing for edge simplification:
   ```matlab
   PostprocessHED.m
   ```

Sources: [scripts/edges/batch_hed.py:1-81](), [docs/tips.md:56-57]()

## Selecting the Right Evaluation Method

When evaluating models from this repository, consider:

1. **Task and dataset specifics**: Use specialized metrics when available (e.g., FCN-score for Cityscapes)
2. **Target application**: Prioritize metrics most relevant to your end use
3. **Computational resources**: Some metrics (FID) can be computationally expensive
4. **Perceptual quality**: For creative applications, visual inspection or user studies may be most appropriate

Remember that GANs and image-to-image translation models are often used for creative applications where subjective quality is hard to quantify automatically.

Sources: [docs/qa.md:97-102]()

---

# Page: Troubleshooting and Tips

# Troubleshooting and Tips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_es.md](docs/README_es.md)
- [docs/qa.md](docs/qa.md)
- [docs/tips.md](docs/tips.md)

</details>



This page provides solutions to common issues encountered when using the repository, debugging guidance for training and testing, and best practices for achieving optimal results. For general setup instructions, see [Installation and Setup](#1.1). For detailed training procedures, see [Training](#6), and for testing procedures, see [Testing](#7).

## Common Error Categories

The troubleshooting content is organized by the stage at which errors typically occur in the workflow:

```mermaid
graph TD
    Start["User Action"] --> Setup["Setup & Installation"]
    Setup --> DataLoad["Data Loading"]
    DataLoad --> Train["Training"]
    Train --> Test["Testing"]
    
    Setup --> E1["Environment Errors"]
    DataLoad --> E2["Data Errors"]
    Train --> E3["Training Errors"]
    Test --> E4["Testing Errors"]
    
    E1 --> S1["CUDA Issues<br/>Dependency Issues<br/>Visdom Connection"]
    E2 --> S2["randrange Error<br/>Image Size Issues<br/>Custom Data Format"]
    E3 --> S3["Loss Not Converging<br/>Out of Memory<br/>Color Inversion"]
    E4 --> S4["state_dict Loading<br/>Architecture Mismatch<br/>Results Quality"]
    
    style Start fill:#f9f9f9
    style E1 fill:#ffe6e6
    style E2 fill:#fff4e6
    style E3 fill:#e6f3ff
    style E4 fill:#f0e6ff
```

**Diagram: Error Category Decision Tree**

Sources: [docs/qa.md:1-176]()

---

## Installation and Environment Issues

### CUDA and PyTorch Compatibility

**Error Symptoms:**
- "RuntimeError: CUDA error on CUDA related code"
- "torch.cuda.init() fails"
- Device-related errors

**Diagnostic Test:**

```python
import torch
torch.cuda.init()
print(torch.randn(1, device='cuda'))
```

**Common Causes and Solutions:**

| Cause | Solution | Code Reference |
|-------|----------|----------------|
| PyTorch built without CUDA support | Reinstall PyTorch with CUDA version matching your GPU drivers | N/A |
| GPU too old/unsupported | Use CPU mode with `--gpu_ids -1` | [options/base_options.py]() |
| MacOS binary installation | PyTorch official MacOS binaries don't support CUDA; use CPU mode | N/A |

**CPU Mode Configuration:**
```bash
# Training on CPU
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra --model cycle_gan --gpu_ids -1

# Testing on CPU
python test.py --dataroot ./datasets/horse2zebra/testA --name horse2zebra --model test --gpu_ids -1
```

Sources: [docs/qa.md:23-33](), [docs/tips.md:4-5]()

---

### Visdom Connection Errors

**Error Symptoms:**
- "ConnectionError: HTTPConnectionPool"
- "Failed to establish a new connection"
- "Connection refused"

**Root Cause:** The Visualizer class attempts to connect to a visdom server that is not running.

**Solutions:**

1. **Start Visdom Server:**
```bash
# Install visdom if not already installed
pip install visdom

# Start the server (keep running in separate terminal)
python -m visdom.server
```

2. **Disable Visdom:**
```bash
# Use display_id 0 to disable
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --display_id 0
```

3. **Use Alternative Visualization:**
```bash
# Use Weights & Biases instead
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --use_wandb
```

**Code Location:** The connection is attempted in [util/visualizer.py]() when `display_id > 0`.

Sources: [docs/qa.md:5-21](), [docs/tips.md:7-8]()

---

### PyTorch Version Compatibility

**Error Symptoms:**
- "TypeError: Object of type 'Tensor' is not JSON serializable"
- "AttributeError: module 'torch' has no attribute 'device'"

**Solution:** The codebase requires PyTorch 0.4 or higher. Earlier versions lack necessary features.

```bash
# Check PyTorch version
python -c "import torch; print(torch.__version__)"

# Upgrade PyTorch
pip install --upgrade torch torchvision
```

Sources: [docs/qa.md:35-39]()

---

## Data Loading Errors

### Image Size and Cropping Errors

**Error:** `ValueError: empty range for randrange()`

This is the most common data-related error, occurring during preprocessing.

```mermaid
graph LR
    Image["Input Image<br/>e.g., 256x384"] --> Check{{"load_size >= crop_size?"}}
    Check -->|No| Error["ValueError:<br/>empty range for randrange()"]
    Check -->|Yes| Resize["Resize to load_size"]
    Resize --> Crop["Random crop<br/>crop_size x crop_size"]
    Crop --> Success["Success"]
    
    Error --> Fix1["Use resize_and_crop"]
    Error --> Fix2["Use scale_width_and_crop"]
    Error --> Fix3["Adjust load_size/crop_size"]
    
    Fix1 --> Resize
    Fix2 --> Resize
    Fix3 --> Resize
```

**Diagram: Preprocessing Error Flow**

**Root Cause Analysis:**

| Scenario | Problem | Solution |
|----------|---------|----------|
| Image smaller than `crop_size` | Random crop cannot select valid region | Use `--preprocess resize_and_crop` with `--load_size >= crop_size` |
| `load_size < crop_size` | Resized image still too small | Set `--load_size` to value `>= crop_size` |
| Custom small images | Default `crop_size=256` too large | Reduce `--crop_size` or use `--preprocess none` |

**Example Fix:**
```bash
# Original failing command
python train.py --dataroot ./datasets/custom --preprocess crop --crop_size 512

# Fixed command - resize first, then crop
python train.py --dataroot ./datasets/custom --preprocess resize_and_crop --load_size 512 --crop_size 512

# Alternative - scale width then crop
python train.py --dataroot ./datasets/custom --preprocess scale_width_and_crop --load_size 512 --crop_size 256
```

**Code Reference:** The error originates from [data/base_dataset.py:24-60]() in the `get_transform` function where cropping parameters are calculated.

Sources: [docs/qa.md:41-45](), [docs/tips.md:10-11]()

---

### Image Size Multiple-of-4 Requirement

**Issue:** Generator architectures require input dimensions to be multiples of 4 due to downsampling/upsampling operations.

```mermaid
graph TD
    subgraph "Generator Architecture Requirements"
        Gen["Generator Input"] --> Down1["Downsample /2"]
        Down1 --> Down2["Downsample /2"]
        Down2 --> Resblocks["ResBlocks<br/>or U-Net"]
        Resblocks --> Up1["Upsample *2"]
        Up1 --> Up2["Upsample *2"]
        Up2 --> Output["Output"]
    end
    
    subgraph "Size Requirements by Architecture"
        Resnet["resnet_6blocks<br/>resnet_9blocks"] --> Req1["Width & Height:<br/>divisible by 4"]
        Unet128["unet_128"] --> Req2["Width & Height:<br/>divisible by 128"]
        Unet256["unet_256"] --> Req3["Width & Height:<br/>divisible by 256"]
    end
```

**Diagram: Architecture Size Requirements**

**Architecture-Specific Requirements:**

| Architecture (`--netG`) | Width Requirement | Height Requirement | Code Location |
|------------------------|-------------------|-------------------|---------------|
| `resnet_6blocks` | Divisible by 4 | Divisible by 4 | [models/networks.py]() |
| `resnet_9blocks` | Divisible by 4 | Divisible by 4 | [models/networks.py]() |
| `unet_128` | Divisible by 128 | Divisible by 128 | [models/networks.py]() |
| `unet_256` | Divisible by 256 | Divisible by 256 | [models/networks.py]() |

**Automatic Adjustment:** Even with `--preprocess none`, the code automatically adjusts image sizes to meet requirements. See [data/base_dataset.py:24-60]().

Sources: [docs/tips.md:35-36](), [docs/tips.md:42-44]()

---

### Custom Data Format Support

**Problem:** Need to use non-RGB data (16-bit PNG, TIFF, hyperspectral, etc.)

**Solution Steps:**

1. **Adjust Channel Parameters:**
```bash
# For 4-channel input, 3-channel output
python train.py --dataroot ./datasets/custom --input_nc 4 --output_nc 3
```

2. **Modify Data Loader:**

Option A - Create custom dataset class:
```python
# In data/custom_dataset.py
from data.base_dataset import BaseDataset

class CustomDataset(BaseDataset):
    def __getitem__(self, index):
        # Your custom loading logic here
        # Return dictionary with 'A', 'B', 'A_paths', 'B_paths'
        pass
```

Option B - Modify existing loader:
- For aligned data: Modify [data/aligned_dataset.py:41]()
- For unaligned data: Modify [data/unaligned_dataset.py:57]()

3. **Update Visualization (Optional):**
- Modify [util/visualizer.py]() to handle custom data types
- Adjust tensor-to-image conversion in `util.tensor2im`

Sources: [docs/qa.md:55-62]()

---

## Training Issues

### Loss Convergence and Oscillation

**Common Concern:** "Why does my training loss not converge?"

```mermaid
graph TB
    subgraph "GAN Loss Behavior"
        G["Generator Loss"] -.oscillates.-> Range1["Typical Range:<br/>0.5 - 3.0"]
        D["Discriminator Loss"] -.oscillates.-> Range2["Typical Range:<br/>0.3 - 2.0"]
        Cycle["Cycle Loss"] -.decreases.-> Range3["Decreasing:<br/>~10 → ~1"]
        Identity["Identity Loss"] -.decreases.-> Range4["Decreasing:<br/>~5 → ~0.5"]
    end
    
    Good["Normal Training"] --> G
    Good --> D
    Good --> Cycle
    Good --> Identity
    
    Bad["Problem Training"] --> Collapse["Mode Collapse"]
    Bad --> Explode["Loss Explosion"]
    
    Collapse --> Sign1["G loss → 0<br/>D loss → ∞"]
    Explode --> Sign2["Both losses → ∞<br/>or NaN"]
```

**Diagram: Expected Loss Patterns**

**Expected Behavior:**

| Loss Type | Expected Pattern | Cause | Evaluation Method |
|-----------|-----------------|-------|-------------------|
| GAN losses (G_A, G_B, D_A, D_B) | Oscillate up and down | Nature of minimax optimization | Do not use as quality metric |
| Cycle consistency loss | Gradually decrease | L1 reconstruction improves | Good indicator of cycle quality |
| Identity loss | Gradually decrease | Generator preserves target domain | Good indicator of color preservation |

**When to Worry:**

```bash
# Losses exploding to infinity or NaN
# Sign of training instability
G_GAN: 50.3, D_A: 120.5  # BAD

# Losses going to zero
# Sign of mode collapse
G_GAN: 0.0001, D_A: 15.2  # BAD

# Normal oscillation
G_GAN: 1.2, D_A: 0.8, cycle: 2.3  # GOOD
```

**Code Reference:** Loss computation occurs in [models/cycle_gan_model.py:180-250]() for CycleGAN and [models/pix2pix_model.py:130-180]() for pix2pix.

Sources: [docs/qa.md:51-53](), [docs/qa.md:124-126](), [docs/tips.md:46-47]()

---

### Color Inversion Problem

**Problem:** Generator inverts colors early in training and never corrects it.

**Root Cause:** Random weight initialization can lead to color-inverted mappings that become stable local minima.

**Solution Strategies:**

```mermaid
graph TD
    Problem["Color Inversion<br/>Observed Early"] --> Sol1["Add Identity Loss"]
    Problem --> Sol2["Reduce Init Variance"]
    
    Sol1 --> I1["--lambda_identity 1.0<br/>Conservative generator"]
    Sol1 --> I2["--lambda_identity 0.1<br/>Less conservative"]
    
    Sol2 --> W1["--init_gain 0.01<br/>from default 0.02"]
    Sol2 --> W2["--init_type xavier<br/>Try different init"]
    
    I1 --> Trade1["Trade-off:<br/>Less dramatic changes"]
    I2 --> Trade2["Trade-off:<br/>More color preservation"]
    W1 --> Trade3["Trade-off:<br/>Slower initial training"]
```

**Diagram: Color Inversion Solutions**

**Implementation:**

```bash
# Solution 1: Strong identity loss
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --lambda_identity 1.0

# Solution 2: Weaker identity loss (balanced)
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --lambda_identity 0.1

# Solution 3: Smaller weight initialization variance
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --init_gain 0.01

# Combine both strategies
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --lambda_identity 0.1 --init_gain 0.01
```

**Code References:**
- Identity loss: [models/cycle_gan_model.py:80-100]()
- Weight initialization: [models/networks.py:250-300]() in `init_weights` function
- `--init_gain` parameter: [options/base_options.py]()

Sources: [docs/qa.md:100-106]()

---

### Resuming Training

**Problem:** Need to continue training from a checkpoint after interruption.

**Solution:**

```bash
# Basic resume from latest checkpoint
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra \
  --model cycle_gan --continue_train

# Resume from specific epoch
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra \
  --model cycle_gan --continue_train --epoch_count 50

# Fine-tune pre-trained model with different learning rate
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra \
  --model cycle_gan --continue_train --epoch_count 1 --lr 0.0001
```

**Checkpoint Loading Behavior:**

```mermaid
graph LR
    Start["--continue_train"] --> CheckDir["Check checkpoints_dir/name/"]
    CheckDir --> FindEpoch{{"--epoch specified?"}}
    
    FindEpoch -->|No| LoadLatest["Load latest_net_*.pth"]
    FindEpoch -->|Yes| LoadSpecific["Load epoch_net_*.pth"]
    
    LoadLatest --> Networks["Restore Networks:<br/>G_A, G_B, D_A, D_B"]
    LoadSpecific --> Networks
    
    Networks --> Optimizers["Restore Optimizers:<br/>optimizer_G, optimizer_D"]
    Optimizers --> Schedulers["Restore LR Schedulers"]
    Schedulers --> EpochCount["Set epoch_count"]
```

**Diagram: Checkpoint Resume Flow**

**Important Notes:**

- Default `epoch_count` is 1 (starts from epoch 1)
- Use `--epoch_count` to start from a different epoch for learning rate scheduling
- Ensure same model architecture flags as original training

**Code Reference:** Checkpoint loading logic in [models/base_model.py:80-120]() in `load_networks` method.

Sources: [docs/qa.md:47-49](), [docs/tips.md:13-14]()

---

## Memory and GPU Issues

### Out of Memory Errors

**Problem:** CUDA out of memory during training, especially with CycleGAN and high-resolution images.

**Memory Usage Comparison:**

| Model | Generators | Discriminators | Approximate Memory | Use Case |
|-------|-----------|----------------|-------------------|----------|
| CycleGAN Training | 2 | 2 | 4x base | Unpaired translation |
| Pix2Pix Training | 1 | 1 | 2x base | Paired translation |
| TestModel Inference | 1 | 0 | 1x base | Single-direction |

```mermaid
graph TB
    subgraph "Training Memory Requirements"
        CG["CycleGAN Training"] --> CG_G1["Generator G_A"]
        CG --> CG_G2["Generator G_B"]
        CG --> CG_D1["Discriminator D_A"]
        CG --> CG_D2["Discriminator D_B"]
        CG --> CG_Opt["Optimizers + Gradients"]
        CG --> CG_Pool["ImagePool Buffer"]
    end
    
    subgraph "Inference Memory Requirements"
        Test["TestModel Inference"] --> Test_G["Generator Only"]
        Test --> Test_Fwd["Forward Pass Only"]
    end
    
    subgraph "Memory Optimization Strategies"
        OOM["Out of Memory"] --> S1["Reduce Batch Size"]
        OOM --> S2["Train on Crops"]
        OOM --> S3["Test with --model test"]
        OOM --> S4["Reduce crop_size"]
        
        S1 --> Impl1["--batch_size 1<br/>default for papers"]
        S2 --> Impl2["--preprocess scale_width_and_crop<br/>--load_size 1024 --crop_size 360"]
        S3 --> Impl3["--model test --model_suffix _A<br/>Load single generator"]
        S4 --> Impl4["--crop_size 256<br/>from default 512"]
    end
```

**Diagram: Memory Optimization Strategies**

**High-Resolution Training Strategy:**

```bash
# Training: Use cropped images
python train.py --dataroot ./datasets/cityscapes \
  --name cityscapes_highres \
  --model cycle_gan \
  --preprocess scale_width_and_crop \
  --load_size 1024 \
  --crop_size 360 \
  --batch_size 1

# Testing: Use full resolution with single generator
python test.py --dataroot ./datasets/cityscapes/trainA \
  --name cityscapes_highres \
  --model test \
  --model_suffix _A \
  --preprocess scale_width \
  --load_size 1024 \
  --netG resnet_9blocks
```

**Batch Size Considerations:**

- Paper experiments use `--batch_size 1`
- Larger batch sizes may help with multi-GPU training
- Instance normalization works better than batch normalization for small batches
- Increasing `--crop_size` can be more effective than increasing batch size

**Code References:**
- Image pool: [util/image_pool.py]() - uses 50 images by default
- Model loading for test: [models/test_model.py:15-40]()

Sources: [docs/qa.md:78-84](), [docs/tips.md:38-39](), [docs/tips.md:49-50]()

---

### Multi-GPU Training Configuration

**Setup:**

```bash
# Use first 4 GPUs
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra_multigpu \
  --model cycle_gan \
  --gpu_ids 0,1,2,3 \
  --batch_size 16

# Distributed training (recommended for multi-GPU)
python -m torch.distributed.launch --nproc_per_node=4 \
  train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra_distributed \
  --model cycle_gan \
  --batch_size 16
```

**Multi-GPU Configuration Checklist:**

```mermaid
graph TD
    Setup["Multi-GPU Setup"] --> GPU["Specify --gpu_ids 0,1,2,3"]
    GPU --> Batch["Increase --batch_size"]
    Batch --> Norm{{"Check normalization"}}
    
    Norm -->|Default batch norm| Issue["May not sync<br/>across GPUs"]
    Norm -->|Use instance norm| OK["--norm instance<br/>Works well"]
    Norm -->|Use sync batch norm| Advanced["Requires external lib"]
    
    Issue --> Switch["Switch to<br/>--norm instance"]
    Switch --> OK
    
    OK --> Calc["Effective batch per GPU:<br/>batch_size / num_gpus"]
    
    Advanced --> SBN["Synchronized BatchNorm<br/>github.com/vacancy/<br/>Synchronized-BatchNorm-PyTorch"]
```

**Diagram: Multi-GPU Configuration Flow**

**Key Configuration:**

| Parameter | Single GPU | Multi-GPU (4 GPUs) | Notes |
|-----------|-----------|-------------------|-------|
| `--gpu_ids` | `0` or not specified | `0,1,2,3` | Comma-separated list |
| `--batch_size` | `1` | `4` or `16` | Total batch across all GPUs |
| `--norm` | `batch` or `instance` | `instance` (recommended) | Batch norm doesn't sync across GPUs |
| Effective batch per GPU | `batch_size` | `batch_size / num_gpus` | Automatically split |

**Distributed Training Support:**

The repository supports PyTorch DistributedDataParallel (DDP) for better multi-GPU performance:
- Automatic detection via environment variables (`WORLD_SIZE`, `LOCAL_RANK`)
- Gradient synchronization across GPUs
- Only rank 0 performs I/O (checkpoints, visualization)
- See [Training/Distributed Training](#6.2) for details

**Code References:**
- Multi-GPU setup: [models/base_model.py:60-80]() in `__init__`
- DDP initialization: [util/util.py]() in `init_ddp` function

Sources: [docs/qa.md:64-68](), [docs/tips.md:4-5]()

---

## Testing and Inference Problems

### Model Loading Errors

**Error:** `RuntimeError: Error(s) in loading state_dict`

This is the most common testing error, caused by architecture mismatch between training and testing.

```mermaid
graph TB
    Error["state_dict Loading Error"] --> Check1{{"netG matches?"}}
    Check1 -->|No| Fix1["Specify correct --netG<br/>resnet_9blocks vs unet_256"]
    Check1 -->|Yes| Check2{{"norm matches?"}}
    
    Check2 -->|No| Fix2["Specify correct --norm<br/>instance vs batch"]
    Check2 -->|Yes| Check3{{"dropout matches?"}}
    
    Check3 -->|No| Fix3["Add/remove --no_dropout"]
    Check3 -->|Yes| Check4{{"model suffix correct?"}}
    
    Check4 -->|No| Fix4["Adjust --model_suffix<br/>_A or _B"]
    
    Fix1 --> Verify["Verify checkpoint<br/>network keys"]
    Fix2 --> Verify
    Fix3 --> Verify
    Fix4 --> Verify
```

**Diagram: state_dict Loading Troubleshooting**

**Common Mismatches and Solutions:**

| Training Config | Testing Config (Wrong) | Testing Config (Correct) | Issue |
|----------------|----------------------|-------------------------|-------|
| `--netG resnet_9blocks` | `--netG unet_256` | `--netG resnet_9blocks` | Architecture mismatch |
| `--norm instance` | `--norm batch` (default for pix2pix) | `--norm instance` | Normalization layer mismatch |
| No `--no_dropout` (has dropout) | `--no_dropout` | No flag (keep dropout) | Dropout layer mismatch |
| CycleGAN (default instance) | Pix2Pix test (default batch) | `--norm instance` | Model defaults differ |

**Model-Specific Defaults:**

```mermaid
graph LR
    subgraph "CycleGAN Defaults"
        CG["cycle_gan model"] --> CG_G["--netG resnet_9blocks"]
        CG --> CG_N["--norm instance"]
        CG --> CG_D["WITH dropout"]
        CG --> CG_DS["--dataset_mode unaligned"]
    end
    
    subgraph "Pix2Pix Defaults"
        P2P["pix2pix model"] --> P2P_G["--netG unet_256"]
        P2P --> P2P_N["--norm batch"]
        P2P --> P2P_D["WITH dropout"]
        P2P --> P2P_DS["--dataset_mode aligned"]
    end
    
    subgraph "TestModel Defaults"
        TM["test model"] --> TM_G["--netG resnet_9blocks"]
        TM --> TM_N["--norm instance"]
        TM --> TM_D["WITH dropout"]
        TM --> TM_DS["--dataset_mode single"]
    end
```

**Diagram: Model Default Configurations**

**Best Practice - Explicit Configuration:**

```bash
# BAD - Relies on defaults (may mismatch)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra_pretrained --model test

# GOOD - Explicitly specify all architecture flags
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra_pretrained \
  --model test \
  --netG resnet_9blocks \
  --norm instance \
  --dataset_mode single
```

**Code References:**
- Model defaults modified in: [models/pix2pix_model.py:32]() and [models/cycle_gan_model.py]()
- Network loading: [models/base_model.py:80-120]()
- Error originates from: [models/networks.py]() when `define_G` architecture doesn't match checkpoint

Sources: [docs/qa.md:86-90]()

---

### Testing with Pre-trained Models

**Single-Direction Inference Optimization:**

```bash
# Standard test (loads all networks, both directions)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model cycle_gan

# Optimized test (single generator, one direction)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --model_suffix _A \
  --netG resnet_9blocks \
  --norm instance
```

**Model Suffix Usage:**

| Training Model | Generator to Load | `--model_suffix` Flag | Loads Checkpoint |
|---------------|------------------|---------------------|-----------------|
| CycleGAN A→B | G_A (A to B) | `_A` | `latest_net_G_A.pth` |
| CycleGAN A→B | G_B (B to A) | `_B` | `latest_net_G_B.pth` |
| Pix2Pix single | G | `` (empty) | `latest_net_G.pth` |

**Code Reference:** Model suffix handling in [models/test_model.py:15-40]().

Sources: [docs/qa.md:82-84]()

---

### Loading Models in Custom Code

**Problem:** Want to use trained generator in your own Python code.

**Solution:**

```python
import torch
from models.networks import define_G
from collections import OrderedDict

# Load checkpoint
model_dict = torch.load("checkpoints/stars_pix2pix/latest_net_G.pth")

# Add 'module.' prefix if needed (for DDP models)
new_dict = OrderedDict()
for k, v in model_dict.items():
    new_dict["module." + k] = v

# Create generator with matching architecture
generator_model = define_G(
    input_nc=1,           # Must match training
    output_nc=1,          # Must match training  
    ngf=64,              # Must match training
    netG="resnet_9blocks", # Must match training
    norm="batch",        # Must match training
    use_dropout=True,    # Must match training
    init_gain=0.02,
    gpu_ids=[0]
)

# Load weights
generator_model.load_state_dict(new_dict)

# Should see: <All keys matched successfully>
```

**Key Requirements:**
1. All `define_G` parameters must match training configuration
2. Add `module.` prefix if model was trained with DDP or DataParallel
3. Set model to eval mode: `generator_model.eval()`

**Code Reference:** Generator definition in [models/networks.py:50-100]() in `define_G` function.

Sources: [docs/qa.md:154-176]()

---

## Configuration Best Practices

### Preprocessing Configuration

**Preprocessing Options and Use Cases:**

```mermaid
graph TD
    Input["Input Image"] --> Choice{{"--preprocess"}}
    
    Choice -->|resize_and_crop| R1["1. Resize to load_size"]
    R1 --> R2["2. Random crop crop_size"]
    R2 --> Desc1["Default option<br/>Ensures crop_size reached"]
    
    Choice -->|crop| C1["Skip resize"]
    C1 --> C2["Random crop crop_size"]
    C2 --> Desc2["Requires image >= crop_size<br/>Preserves resolution"]
    
    Choice -->|scale_width| S1["Scale to width=crop_size"]
    S1 --> S2["Keep aspect ratio"]
    S2 --> Desc3["For inference<br/>No cropping"]
    
    Choice -->|scale_width_and_crop| SW1["Scale to width=load_size"]
    SW1 --> SW2["Random crop crop_size"]
    SW2 --> Desc4["Best for high-res training"]
    
    Choice -->|none| N1["Try no preprocessing"]
    N1 --> N2["Adjust to multiple of 4"]
    N2 --> Desc5["For pre-sized images<br/>Still adjusts for architecture"]
```

**Diagram: Preprocessing Options Decision Tree**

**Recommendation Table:**

| Scenario | Preprocessing | load_size | crop_size | Rationale |
|----------|--------------|-----------|-----------|-----------|
| Standard training | `resize_and_crop` | 286 | 256 | Default, works for most cases |
| High-res training | `scale_width_and_crop` | 1024 | 360 | Maintains aspect ratio, reduces memory |
| High-res testing | `scale_width` | 1024 | N/A | No cropping, full image |
| Pre-sized images | `none` | N/A | N/A | Images already correct size |
| Small images | `resize_and_crop` | 256 | 128 | Ensure images large enough |

**Code Reference:** Transform logic in [data/base_dataset.py:24-60]() in `get_transform` function.

Sources: [docs/tips.md:10-11]()

---

### Batch Size and Normalization

**Configuration Matrix:**

| Setup | Batch Size | Normalization | Notes |
|-------|-----------|---------------|-------|
| Paper reproduction | `1` | `instance` or `batch` | Original paper settings |
| Single GPU training | `1` - `4` | `instance` preferred | Depends on GPU memory |
| Multi-GPU training | `4` - `32` | `instance` recommended | Total batch split across GPUs |
| Multi-GPU with sync BN | `4` - `32` | Synchronized batch norm | Requires external library |

**Trade-offs:**

```mermaid
graph LR
    subgraph "Batch Size Trade-offs"
        Small["Small Batch<br/>--batch_size 1"] --> S1["+ Memory efficient"]
        Small --> S2["+ Works with instance norm"]
        Small --> S3["- Noisier gradients"]
        
        Large["Large Batch<br/>--batch_size 16"] --> L1["+ Smoother gradients"]
        Large --> L2["+ Better GPU utilization"]
        Large --> L3["- High memory usage"]
        Large --> L4["- May need different LR"]
    end
    
    subgraph "Alternative to Batch Size"
        Alt["Increase crop_size<br/>instead of batch_size"] --> A1["Similar effect on training"]
        Alt --> A2["May be more effective<br/>for GANs"]
    end
```

**Diagram: Batch Size Considerations**

**Code Reference:** Batch normalization vs instance normalization defined in [models/networks.py:200-250]().

Sources: [docs/tips.md:49-50]()

---

### Training vs Testing Configuration Match

**Critical Configuration Alignment:**

```mermaid
graph TB
    subgraph "Training Configuration"
        Train["Training Command"] --> T1["--netG resnet_9blocks"]
        Train --> T2["--norm instance"]
        Train --> T3["no --no_dropout"]
        Train --> T4["--ngf 64"]
        Train --> T5["--input_nc 3"]
        Train --> T6["--output_nc 3"]
    end
    
    subgraph "Testing Configuration"
        Test["Testing Command"] --> Test1["--netG resnet_9blocks<br/>MUST MATCH"]
        Test --> Test2["--norm instance<br/>MUST MATCH"]
        Test --> Test3["no --no_dropout<br/>MUST MATCH"]
        Test --> Test4["--ngf 64<br/>MUST MATCH"]
        Test --> Test5["--input_nc 3<br/>MUST MATCH"]
        Test --> Test6["--output_nc 3<br/>MUST MATCH"]
    end
    
    T1 -.must match.-> Test1
    T2 -.must match.-> Test2
    T3 -.must match.-> Test3
    T4 -.must match.-> Test4
    T5 -.must match.-> Test5
    T6 -.must match.-> Test6
```

**Diagram: Training-Testing Configuration Alignment**

**Checkpoint Testing:**

```bash
# Save training configuration in script or notes
# Training
python train.py --dataroot ./datasets/custom \
  --name custom_experiment \
  --model cycle_gan \
  --netG resnet_6blocks \
  --norm batch \
  --no_dropout \
  --ngf 32 \
  --input_nc 1 \
  --output_nc 3

# Testing - must match all architecture parameters
python test.py --dataroot ./datasets/custom/testA \
  --name custom_experiment \
  --model test \
  --netG resnet_6blocks \    # MUST MATCH
  --norm batch \             # MUST MATCH  
  --no_dropout \             # MUST MATCH
  --ngf 32 \                 # MUST MATCH
  --input_nc 1 \             # MUST MATCH
  --output_nc 3              # MUST MATCH
```

Sources: [docs/qa.md:86-90]()

---

## Advanced Troubleshooting

### Identity Loss Configuration

**What is Identity Loss:**

Identity loss encourages the generator to preserve images that already look like they're from the target domain. Defined as: `||G(y) - y||` where `y` is from the target domain.

```mermaid
graph LR
    subgraph "Without Identity Loss"
        A1["Domain A Image"] --> G1["Generator G_A"]
        G1 --> B1["Domain B-style Output"]
        B2["Domain B Image"] --> G1
        G1 --> B3["May alter B images unnecessarily"]
    end
    
    subgraph "With Identity Loss"
        A2["Domain A Image"] --> G2["Generator G_A"]
        G2 --> B4["Domain B-style Output"]
        B5["Domain B Image"] --> G2
        G2 --> B6["Preserves B images<br/>lambda_identity penalizes changes"]
    end
```

**Diagram: Identity Loss Effect**

**When to Use:**

| Use Case | `--lambda_identity` | Reason |
|----------|-------------------|--------|
| Photo to painting | `0.5` or `1.0` | Preserve artistic style in paintings |
| Style transfer | `0.1` - `0.5` | Balance between change and preservation |
| Domain adaptation | `0.0` (disabled) | Want maximum transformation |
| Color inversion issue | `0.1` or `1.0` | Prevents early color inversion |

**Configuration:**

```bash
# Enable with weight 0.5
python train.py --dataroot ./datasets/photo2painting \
  --name photo2painting \
  --model cycle_gan \
  --lambda_identity 0.5

# Disable (default for most cases)
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --lambda_identity 0.0
```

**Code Reference:** Identity loss computation in [models/cycle_gan_model.py:80-100]().

Sources: [docs/qa.md:96-98](), [docs/qa.md:100-106]()

---

### Checkerboard Artifacts

**Problem:** Generated images show checkerboard or grid-like artifacts.

**Cause:** Uneven overlap in transposed convolution operations (deconvolution).

**Solution:** Replace transposed convolution with nearest-neighbor upsampling + regular convolution.

**Code Modification:**

```python
# Original (in networks.py generator)
nn.ConvTranspose2d(ngf * mult, int(ngf * mult / 2), 
                   kernel_size=3, stride=2, padding=1, 
                   output_padding=1)

# Replacement (resize-conv approach)
nn.Upsample(scale_factor=2, mode='bilinear'),
nn.ReflectionPad2d(1),
nn.Conv2d(ngf * mult, int(ngf * mult / 2), 
          kernel_size=3, stride=1, padding=0)
```

**Alternative:** Train longer - artifacts sometimes diminish with extended training.

**Reference:** See Distill article on [deconvolution checkerboard artifacts](https://distill.pub/2016/deconv-checkerboard/).

Sources: [docs/qa.md:128-138]()

---

### Evaluation Metrics

**Problem:** How to evaluate CycleGAN quality?

**Metrics by Task:**

| Task | Metric | Requirements | Code/Tools |
|------|--------|-------------|-----------|
| Cityscapes labels→photos | mIoU (FCN-8s) | Paired validation set | [scripts/eval_cityscapes/evaluate.py]() |
| General image quality | FID (Fréchet Inception Distance) | Target domain images | External: pytorch-fid |
| General image quality | IS (Inception Score) | None | External libraries |
| Subjective quality | User study | Human evaluators | Manual evaluation |
| Task-specific | Task-dependent metrics | Depends on application | Custom implementation |

**Cityscapes Evaluation Setup:**

```bash
# 1. Download FCN-8s model
bash ./scripts/eval_cityscapes/download_fcn8s.sh

# 2. Add to Python path
export PYTHONPATH=${PYTHONPATH}:./scripts/eval_cityscapes/

# 3. Run evaluation
python ./scripts/eval_cityscapes/evaluate.py \
  --cityscapes_dir /path/to/cityscapes/dataset/ \
  --result_dir /path/to/generated/results/ \
  --output_dir /path/to/output/

# Note: Expects 256x256 generated images 
# Will upsample to 1024x2048 for evaluation
```

**Important Notes:**

- No single metric works for all tasks and datasets
- Loss curves don't indicate quality - visual inspection needed
- For creative applications, results are subjective
- Consider task-specific metrics for your application

**Code References:**
- Cityscapes evaluation: [scripts/eval_cityscapes/evaluate.py]()
- FCN model details: [docs/tips.md:59-74]()

Sources: [docs/qa.md:116-126](), [docs/qa.md:108-114]()

---

## Quick Reference: Common Commands

### Training Commands

```bash
# Standard CycleGAN training
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra --model cycle_gan

# Standard Pix2Pix training
python train.py --dataroot ./datasets/facades --name facades --model pix2pix --direction BtoA

# High-resolution training (memory-efficient)
python train.py --dataroot ./datasets/cityscapes \
  --name cityscapes_highres \
  --model cycle_gan \
  --preprocess scale_width_and_crop \
  --load_size 1024 \
  --crop_size 360

# Multi-GPU training
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra_multigpu \
  --model cycle_gan \
  --gpu_ids 0,1,2,3 \
  --batch_size 16 \
  --norm instance

# CPU-only training
python train.py --dataroot ./datasets/maps \
  --name maps_cpu \
  --model cycle_gan \
  --gpu_ids -1

# Resume training
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --continue_train \
  --epoch_count 50
```

### Testing Commands

```bash
# Standard testing
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --netG resnet_9blocks

# Test with specific epoch
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --epoch 200

# High-resolution testing
python test.py --dataroot ./datasets/cityscapes/testA \
  --name cityscapes_highres \
  --model test \
  --preprocess scale_width \
  --load_size 1024 \
  --netG resnet_9blocks

# Test specific generator direction (CycleGAN)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --model_suffix _A

# Test on CPU
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --gpu_ids -1
```

### Visualization Commands

```bash
# Start Visdom server
python -m visdom.server

# Training with W&B logging
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --use_wandb

# Disable visualization
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --display_id 0 \
  --no_html
```

Sources: [docs/tips.md:1-75](), [docs/qa.md:1-176]()

---

## Diagnostic Checklist

When encountering issues, systematically check the following:

### Installation Issues
- [ ] PyTorch version >= 0.4
- [ ] CUDA available (if using GPU): `torch.cuda.is_available()`
- [ ] Visdom installed and running (if using visualization)
- [ ] All dependencies installed: `pip install -r requirements.txt`

### Data Issues
- [ ] Dataset directory exists and contains images
- [ ] Image file formats supported (JPEG, PNG)
- [ ] Image sizes >= `crop_size` (if using `--preprocess crop`)
- [ ] `load_size >= crop_size` (if using resize_and_crop)
- [ ] For aligned dataset: Images in A and B have same filenames

### Training Issues  
- [ ] Loss values reasonable (not NaN, not exploding)
- [ ] Checkpoints being saved in `checkpoints/[name]/`
- [ ] Visual results improving over time
- [ ] GPU memory sufficient for batch size and crop size
- [ ] Learning rate schedule appropriate for task

### Testing Issues
- [ ] Checkpoint exists: `checkpoints/[name]/latest_net_G.pth` (or `_A.pth`)
- [ ] `--netG` matches training
- [ ] `--norm` matches training  
- [ ] `--no_dropout` presence/absence matches training
- [ ] `--input_nc` and `--output_nc` match training
- [ ] `--model_suffix` correct for CycleGAN direction

### Configuration Issues
- [ ] Model type (`--model`) appropriate for task
- [ ] Dataset mode (`--dataset_mode`) matches model
- [ ] Preprocessing (`--preprocess`) appropriate for image sizes
- [ ] Architecture (`--netG`) sufficient for task complexity

Sources: [docs/qa.md:1-176](), [docs/tips.md:1-75]()