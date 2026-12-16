# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the MultiNeRF codebase, which implements three Neural Radiance Field (NeRF) variants published in CVPR 2022: Mip-NeRF 360, Ref-NeRF, and RawNeRF. It covers the purpose, core functionality, and high-level architecture of the system. For detailed instructions on installation, see [Installation and Setup](#1.1).

## What is MultiNeRF?

MultiNeRF is a research codebase written in [JAX](https://github.com/google/jax) that integrates three advanced Neural Radiance Field (NeRF) techniques:

1. **Mip-NeRF 360**: Enhances NeRF for unbounded 360° scenes with improved anti-aliasing
2. **Ref-NeRF**: Specializes in realistic rendering of reflective surfaces
3. **RawNeRF**: Enables reconstruction from noisy, low-light raw images

The codebase is a fork of the original mip-NeRF implementation and provides a unified framework for experimenting with these NeRF variants.

Sources: [README.md:5-16]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    A["train.py"] --> B["internal/train_utils.py"]
    A --> C["internal/configs.py"]
    A --> D["internal/datasets.py"]
    
    E["render.py"] --> C
    E --> D
    E --> F["internal/models.py"]
    
    B --> F
    B --> G["internal/robustnerf.py"]
    
    D --> H["internal/camera_utils.py"]
    
    C -.->|"loads"| J["configs/*.gin"]
    
    F --> K["internal/stepfun.py"]
    F --> L["internal/geopoly.py"]
    F --> M["internal/render.py"]
    
    subgraph "Core Components"
        B["Training Utilities"]
        C["Configuration"]
        D["Dataset Loading"]
        F["NeRF Model"]
    end
    
    subgraph "Entry Points"
        A["Training"]
        E["Rendering"]
    end
```

Sources: [train.py](), [render.py](), [internal/train_utils.py](), [internal/configs.py](), [internal/datasets.py](), [internal/models.py](), [internal/robustnerf.py](), [internal/camera_utils.py](), [internal/stepfun.py](), [internal/geopoly.py](), [internal/render.py]()

The system consists of two main entry points (`train.py` and `render.py`) that interact with four core components:

1. **Configuration System**: Manages parameters using Gin configuration files
2. **Dataset System**: Handles loading and processing of images and camera poses
3. **Model System**: Implements the neural network architecture for scene representation
4. **Training Utilities**: Provides functions for model optimization

### Data Flow Pipeline

```mermaid
flowchart LR
    A["Raw Images"] --> B["COLMAP"]
    B --> C["Camera Poses"]
    
    A --> D["Image Resizing"]
    D --> E["Multi-resolution Images"]
    
    C --> F["Dataset Loading"]
    E --> F
    
    F --> G["Ray Generation"]
    G --> H["Training Loop"]
    
    H --> I["NeRF Model"]
    I --> J["Loss Calculation"]
    J --> H
    
    I --> K["Trained Model"]
    K --> L["Novel View Rendering"]
    
    subgraph "Preprocessing"
        A
        B
        C
        D
        E
    end
    
    subgraph "Training"
        F
        G
        H
        I
        J
    end
    
    subgraph "Inference"
        K
        L
    end
```

Sources: [README.md:64-91](), [internal/datasets.py:152-470](), [scripts/local_colmap_and_resize.sh]()

The data flow involves three main stages:

1. **Preprocessing**: Raw images are processed with COLMAP to calculate camera poses and resized to multiple resolutions
2. **Training**: The Dataset system loads images and camera poses, generates rays, and trains the NeRF model
3. **Inference**: The trained model is used to render novel views from arbitrary camera positions

## Key Features and Capabilities

| Feature | Description |
|---------|-------------|
| **Multi-variant Support** | Implements Mip-NeRF 360, Ref-NeRF, and RawNeRF in a unified framework |
| **Custom Dataset Support** | Supports using custom datasets with built-in COLMAP integration |
| **Flexible Configuration** | Provides a Gin-based configuration system with preset configs for different scenarios |
| **Multi-resolution Processing** | Handles multiple image resolutions for efficient training |
| **Rendering Pipeline** | Generates novel views and video renders from trained models |

Sources: [README.md:46-60](), [configs/*.gin]()

## Dataset System

MultiNeRF includes a versatile dataset system that can load data from various formats. All dataset implementations inherit from the base `Dataset` class, which handles ray generation and batch preparation.

```mermaid
classDiagram
    Dataset <|-- Blender
    Dataset <|-- LLFF
    Dataset <|-- TanksAndTemplesNerfPP
    Dataset <|-- TanksAndTemplatesFVS
    Dataset <|-- DTU
    
    class Dataset {
        +_load_renderings(config)
        +_make_ray_batch()
        +next_train()
        +next_test()
    }
    
    class LLFF {
        +_load_renderings(config)
    }
    
    note for Dataset "Base class for all datasets\nHandles ray generation\nand batch preparation"
    
    note for LLFF "Main loader for COLMAP-posed data"
```

Sources: [internal/datasets.py:152-799](), [README.md:116-158]()

## Quick Start Workflow

The basic workflow for using MultiNeRF consists of:

1. **Setup**: Install dependencies and prepare the environment
2. **Data Preparation**: Process images with COLMAP to calculate camera poses
   ```bash
   bash scripts/local_colmap_and_resize.sh my_dataset_dir
   ```
3. **Training**: Train a NeRF model on your dataset
   ```bash
   python -m train --gin_configs=configs/360.gin --gin_bindings="Config.data_dir='my_dataset_dir'"
   ```
4. **Rendering**: Render novel views or video using the trained model
   ```bash
   python -m render --gin_configs=configs/360.gin --gin_bindings="Config.render_path=True"
   ```

For detailed instructions on each step, refer to:
- [Installation and Setup](#1.1)
- [Training a Model](#2.1)
- [Rendering Novel Views](#2.2)
- [Using Custom Datasets](#2.3)

Sources: [README.md:19-60](), [README.md:63-91]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for setting up the MultiNeRF repository on your system. It covers the installation of required dependencies, environment configuration, and verification of the setup. For information about training models or preparing datasets, see [Training a Model](#2.1) and [Using Custom Datasets](#2.3).

## Overview of MultiNeRF

MultiNeRF is an implementation of multiple Neural Radiance Field (NeRF) variants, specifically:
- Mip-NeRF 360
- Ref-NeRF
- RawNeRF

The codebase is implemented in JAX and is a fork of the original mip-NeRF repository. Before proceeding with installation, note that this is a research codebase and should be treated accordingly.

## System Requirements

MultiNeRF requires the following:
- Python 3.9
- Conda (recommended for environment management)
- Git
- GPU or TPU for training (recommended, CPU-only is possible but very slow)
- COLMAP (for processing your own data)

## Installation Process

The installation process consists of several steps, shown in the diagram below:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Install pycolmap"]
    D --> E["Configure JAX for GPU/TPU"]
    E --> F["Verify Installation"]
    
    subgraph "Environment Setup"
        B
        C
    end
    
    subgraph "Additional Components"
        D
        E
    end
    
    subgraph "Validation"
        F
    end
```

Sources: [README.md:19-42]()

### 1. Clone the Repository

Begin by cloning the MultiNeRF repository from GitHub and navigating to the project directory:

```bash
git clone https://github.com/google-research/multinerf.git
cd multinerf
```

Sources: [README.md:22-24]()

### 2. Create a Conda Environment

It's recommended to use a dedicated Conda environment for MultiNeRF:

```bash
conda create --name multinerf python=3.9
conda activate multinerf
```

Sources: [README.md:27-28]()

### 3. Install Dependencies

Prepare pip and install the required packages:

```bash
conda install pip
pip install --upgrade pip
pip install -r requirements.txt
```

The `requirements.txt` file includes all necessary Python packages, including JAX, Flax, and other dependencies.

Sources: [README.md:31-35]()

### 4. Install pycolmap

MultiNeRF uses a specific version of pycolmap for camera pose estimation. It must be installed manually from a specific repository:

```bash
git clone https://github.com/rmbrualla/pycolmap.git ./internal/pycolmap
```

Note: This is different from the PyPI version of pycolmap. The repository version must be used.

Sources: [README.md:37-38]()

### 5. Configure JAX for GPU/TPU Support

By default, JAX installs with CPU-only support. To use GPUs or TPUs, you'll need to update your JAX installation. The specific command depends on your hardware:

```mermaid
flowchart LR
    A["JAX Environment"] --> B{"Hardware Type"}
    B -->|"NVIDIA GPU"| C["Install CUDA-compatible JAX"]
    B -->|"TPU"| D["Install TPU-compatible JAX"]
    B -->|"CPU only"| E["Use default JAX installation"]
    
    C --> F["pip install --upgrade jax[cuda]"]
    D --> G["pip install --upgrade jax[tpu]"]
```

For specific installation instructions for your hardware, refer to the [official JAX installation guide](https://github.com/google/jax#installation).

Sources: [README.md:43]()

### 6. Verify Installation

To confirm that your installation is working correctly, run the unit tests:

```bash
./scripts/run_all_unit_tests.sh
```

All tests should pass if the installation was successful.

Sources: [README.md:41-42]()

## Dependencies Architecture

The following diagram illustrates how MultiNeRF relates to its key dependencies:

```mermaid
graph TD
    A["MultiNeRF"] --> B["JAX"]
    A --> C["Flax"]
    A --> D["pycolmap"]
    A --> E["Gin Config"]
    
    subgraph "Core ML Framework"
        B["JAX - Neural Network Framework"]
        C["Flax - Neural Network Library"]
    end
    
    subgraph "Data Processing"
        D["pycolmap - Camera Pose Estimation"]
    end
    
    subgraph "Configuration"
        E["Gin Config - Dependency Injection"]
    end
    
    B --> F["XLA Compiler"]
    F --> G["GPU/TPU Acceleration"]
    
    D --> H["COLMAP Binary"]
```

Sources: [README.md:15-16](), [README.md:37-38](), [README.md:48-50]()

## Troubleshooting Common Issues

### Out of Memory Errors

If you encounter OOM (Out of Memory) errors during training, you may need to reduce the batch size by modifying `Config.batch_size` in your configuration. When reducing batch size, remember to:

1. Increase the number of training iterations proportionally
2. Decrease the learning rate by the same factor you decreased the batch size

For example, if you reduce batch size by half, double the training iterations and halve the learning rate.

Sources: [README.md:55-60]()

### JAX GPU/TPU Configuration Issues

If JAX fails to detect your GPU or TPU, check:
- CUDA and cuDNN installation (for NVIDIA GPUs)
- Environment variables like `XLA_FLAGS`
- JAX version compatibility with your hardware

### COLMAP Installation

If you plan to use your own data, you'll need a working COLMAP installation. COLMAP is not installed by the requirements.txt file and must be installed separately. Refer to the [COLMAP installation guide](https://colmap.github.io/install.html) for instructions specific to your operating system.

## Next Steps

After completing the installation and setup process, you're ready to:

1. Train a model with existing datasets - See [Training a Model](#2.1)
2. Render novel views from a trained model - See [Rendering Novel Views](#2.2)
3. Use your own custom datasets - See [Using Custom Datasets](#2.3)

Sources: [README.md:45-60](), [README.md:62-91]()

---

# Page: Key Components and Architecture

# Key Components and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/configs.py](internal/configs.py)
- [internal/datasets.py](internal/datasets.py)
- [internal/train_utils.py](internal/train_utils.py)

</details>



This document provides a technical overview of the MultiNeRF codebase architecture, explaining the main components and how they interact with each other. For installation instructions, see [Installation and Setup](#1.1), and for getting started with training and rendering, see [Getting Started](#2).

## System Overview

MultiNeRF is a JAX-based implementation of multiple Neural Radiance Field (NeRF) variants, combining approaches from Mip-NeRF 360, Ref-NeRF, and RawNeRF. The system enables training of NeRF models on various datasets and rendering novel views from trained models.

```mermaid
flowchart TD
    subgraph "Entry Points"
        A["train.py"]
        B["render.py"]
    end

    subgraph "Core Systems"
        C["Dataset System"]
        D["Model System"]
        E["Training System"]
        F["Rendering System"]
        G["Configuration System"]
    end

    A --> E
    A --> C
    A --> D
    A --> G
    
    B --> F
    B --> C
    B --> D
    B --> G
    
    E --> D
    F --> D
    
    C --> trainData["Training Data"]
    C --> testData["Test Data"]
    C --> renderPath["Render Path"]
```

Sources: [README.md:15-17](), [train_utils.py:15-16]()

## Core Components

The MultiNeRF system consists of five main components: the dataset system, model system, training system, rendering system, and configuration system. Each component is designed to be modular and follows a clear separation of concerns.

### Dataset System

The dataset system handles loading, processing, and batching of data for training and rendering. It supports various dataset formats including Blender, LLFF (forward-facing), Tanks and Temples, and DTU datasets.

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +images
        +camtoworlds
        +pixtocams
        +height, width
        +_load_renderings(config)
        +_make_ray_batch()
        +_next_train()
        +_next_test()
    }
    
    Dataset <|-- LLFF
    Dataset <|-- Blender
    Dataset <|-- TanksAndTemplesNerfPP
    Dataset <|-- TanksAndTemplesFVS
    Dataset <|-- DTU
    
    class LLFF {
        +_load_renderings(config)
    }
    
    class Blender {
        +_load_renderings(config)
    }
```

Sources: [datasets.py:15-16](), [datasets.py:152-153](), [datasets.py:189-193]()

The dataset system operates as a separate thread, continuously generating batches of ray data that are stored in a queue for the training system to consume. Each dataset subclass implements `_load_renderings()` which loads images and camera poses, while the base class provides methods for generating rays and creating batches.

```mermaid
flowchart TD
    A["Raw Images/Poses"] --> B["NeRFSceneManager/COLMAP"]
    B --> C["Camera Parameters<br>(pixtocams, camtoworlds)"]
    A --> D["Image Loading"]
    D --> E["Processed Images"]
    
    C --> F["Ray Generation"]
    E --> F
    
    F --> G["Ray Batches"]
    
    G --> H["Training System"]
    
    subgraph "Dataset Thread"
        B
        C
        D
        E
        F
        G
    end
```

Sources: [datasets.py:43-52](), [datasets.py:360-361](), [datasets.py:368-383]()

### Model System

The model system defines the NeRF architecture, including the Multi-Layer Perceptrons (MLPs) for density and color prediction, and the volume rendering process.

```mermaid
flowchart LR
    subgraph "Model Architecture"
        A["Ray Input"] --> B["Sampling<br>(PropMLP)"]
        B --> C["Density Proposals"]
        C --> D["Importance Sampling"]
        D --> E["NerfMLP"]
        
        E --> F["Density"]
        E --> G["Color"]
        
        F --> H["Volume Rendering"]
        G --> H
        
        H --> I["Final RGB Output"]
    end
```

Sources: [README.md:116-117](), [train_utils.py:274-280]()

The system uses two main MLPs:
1. **PropMLP**: Used for coarse sampling to identify regions of interest along rays
2. **NerfMLP**: Used for fine sampling to predict detailed density and color values

The MLPs are constructed in the `models.py` file and are applied to ray batches to produce renderings.

### Training System

The training system orchestrates model training, including gradient computation, loss calculation, and parameter updates.

```mermaid
flowchart TD
    A["train_step"] --> B["loss_fn"]
    
    B --> C["compute_data_loss"]
    B --> D["interlevel_loss"]
    B --> E["distortion_loss"]
    B --> F["orientation_loss"]
    B --> G["predicted_normal_loss"]
    
    C --> H["Calculate Gradients"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Clip Gradients"]
    I --> J["Apply Gradients"]
    J --> K["Update Model State"]
```

Sources: [train_utils.py:221-224](), [train_utils.py:239-247](), [train_utils.py:265-339]()

The primary function in the training system is `train_step`, which:
1. Takes a batch of rays and corresponding ground truth images
2. Computes model outputs (colors and densities)
3. Calculates various losses (data loss, interlevel loss, distortion loss, etc.)
4. Computes and applies gradients to update model parameters

### Rendering System

The rendering system handles novel view synthesis from trained models. It processes rays for novel viewpoints and produces RGB images.

```mermaid
flowchart TD
    A["render_eval_fn"] --> B["model.apply"]
    B --> C["Volume Rendering"]
    C --> D["Rendered Images"]
    
    E["render.py"] --> F["create_render_fn"]
    F --> A
    
    G["Camera Parameters<br>(for novel views)"] --> H["cast_ray_batch"]
    H --> I["Ray Data"]
    I --> A
```

Sources: [train_utils.py:377-378](), [train_utils.py:380-388](), [README.md:81-90]()

The rendering system uses the same model as the training system but applies it to rays from novel viewpoints. The main function is `render_eval_fn`, which:
1. Takes a trained model and rays for novel viewpoints
2. Computes model outputs (colors and densities)
3. Performs volume rendering to produce final RGB images

### Configuration System

The configuration system manages all parameters used throughout the MultiNeRF system, from dataset loading to model training and rendering.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["gin.parse_config_files_and_bindings"]
    C["Config Files (.gin)"] --> B
    
    B --> D["Config Object"]
    
    D --> E["Dataset Configuration"]
    D --> F["Model Configuration"]
    D --> G["Training Configuration"]
    D --> H["Rendering Configuration"]
    
    subgraph "Config Types"
        I["Blender Config"]
        J["LLFF Config"]
        K["360 Config"]
        L["RawNeRF Config"]
    end
```

Sources: [configs.py:15-16](), [configs.py:46-173](), [configs.py:183-192]()

The configuration system uses Gin, a lightweight configuration framework, to manage parameters. The main class is `Config`, which defines all configurable parameters with default values. These parameters control every aspect of the system, from dataset loading to model architecture to training hyperparameters.

## Data Flow

This section describes how data flows through the MultiNeRF system during training and rendering.

```mermaid
flowchart TD
    A["Raw Images"] --> B["Dataset Loading"]
    Z["Camera Poses"] --> B
    
    B --> C["Ray Generation"]
    C --> D["Training Batch"]
    
    D --> E["Model Forward Pass"]
    E --> F["Loss Calculation"]
    F --> G["Parameter Update"]
    G --> E
    
    E --> H["Trained Model"]
    
    I["Novel Camera Poses"] --> J["Ray Generation<br>(for novel views)"]
    H --> K["Rendering"]
    J --> K
    
    K --> L["Novel View Images"]
```

Sources: [README.md:63-91](), [train_utils.py:274-280]()

### Training Flow

1. **Data Loading**:
   - Images and camera poses are loaded from disk
   - Camera parameters are processed (extrinsics and intrinsics)
   - Images are preprocessed (resizing, normalization, etc.)

2. **Ray Generation**:
   - For each pixel in the training images, rays are cast from the camera
   - Rays are organized into batches for training

3. **Model Prediction**:
   - The model takes ray batches as input
   - Rays are sampled at multiple points along their lengths
   - The PropMLP generates initial density estimates
   - The NerfMLP refines these estimates and produces color values
   - Volume rendering combines these values to produce final RGB outputs

4. **Loss Calculation**:
   - The predicted RGB values are compared to ground truth values
   - Various losses are calculated (data loss, distortion loss, etc.)
   - Gradients are computed and applied to model parameters

### Rendering Flow

1. **Novel View Specification**:
   - Novel camera poses are specified (either programmatically or manually)
   - Rays are cast from these novel viewpoints

2. **Model Prediction**:
   - The trained model is applied to these rays
   - Volume rendering produces RGB values for each ray

3. **Image Reconstruction**:
   - RGB values are combined to form the final rendered image

## Implementation Details

### Core File Structure

| File | Purpose |
|------|---------|
| train.py | Main entry point for training models |
| render.py | Main entry point for rendering novel views |
| internal/configs.py | Configuration system and parameter definitions |
| internal/datasets.py | Dataset loading and ray generation |
| internal/models.py | NeRF model architecture definitions |
| internal/train_utils.py | Training loop and optimization functions |
| internal/camera_utils.py | Camera transformations and ray casting utilities |
| internal/render.py | Volume rendering functions |
| internal/stepfun.py | Utility functions for sampling along rays |

Sources: [README.md:47-50]()

### Thread-based Data Pipeline

The dataset system uses a threading model to continuously generate batches of ray data while the training loop is running:

```mermaid
flowchart LR
    subgraph "Dataset Thread"
        A["_load_renderings"] --> B["_next_train"]
        B --> C["_queue.put"]
    end
    
    subgraph "Main Training Thread"
        D["_queue.get"] --> E["train_step"]
        E --> F["Parameter Update"]
        F --> D
    end
    
    C --> D
```

Sources: [datasets.py:189-218](), [datasets.py:250-329](), [datasets.py:359-361]()

The dataset thread runs an infinite loop that:
1. Calls `_next_train()` or `_next_test()` to generate a batch of rays
2. Puts the batch into a queue
3. Waits until the main thread removes a batch from the queue
4. Repeats the process

The main training thread:
1. Gets a batch from the queue
2. Processes the batch through the model
3. Updates model parameters
4. Repeats the process

This design allows for efficient data loading and processing, as data is prepared in advance while the model is being trained.

## Model Integration

MultiNeRF integrates three NeRF variants:

1. **Mip-NeRF 360**: Extends NeRF to handle 360° scenes with unbounded backgrounds through anti-aliased conical frustums and a coordinate-based regularization.

2. **Ref-NeRF**: Introduces surface normals and reflections into the model, improving rendering of reflective surfaces.

3. **RawNeRF**: Adapts NeRF to work with raw images, preserving details in highlights and shadows.

```mermaid
flowchart TD
    subgraph "MultiNeRF Integration"
        A["Base NeRF Implementation"]
        
        A --> B["Mip-NeRF 360<br>Unbounded Scenes"]
        A --> C["Ref-NeRF<br>Surface Normals/Reflection"]
        A --> D["RawNeRF<br>Raw Image Processing"]
        
        B --> E["Integrated Model"]
        C --> E
        D --> E
    end
```

Sources: [README.md:1-17](), [README.md:271-282]()

The integration is achieved through a unified model architecture with configurable components that can be enabled or disabled through the configuration system, allowing the user to select the appropriate features for their specific use case.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This document provides a quick start guide for using the MultiNeRF codebase to train Neural Radiance Field models and render novel views. It covers the essential steps from installation to running your first model. For detailed information about training configurations, see [Training a Model](#2.1), for rendering specifics, see [Rendering Novel Views](#2.2), and for working with your own datasets, see [Using Custom Datasets](#2.3).

## Installation and Prerequisites

Before using MultiNeRF, you need to set up your environment with the required dependencies:

```bash
# Clone the repo
git clone https://github.com/google-research/multinerf.git
cd multinerf

# Create and activate a conda environment
conda create --name multinerf python=3.9
conda activate multinerf

# Prepare pip
conda install pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

# Install pycolmap (custom fork)
git clone https://github.com/rmbrualla/pycolmap.git ./internal/pycolmap

# Run unit tests to verify installation
./scripts/run_all_unit_tests.sh
```

You'll also need to install JAX with GPU/TPU support based on your hardware.

Sources: [README.md:21-43]()

## Basic Workflow

The typical MultiNeRF workflow consists of three main stages:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Training"]
    B --> C["Novel View Rendering"]
    
    subgraph "1. Data Preparation"
        A1["Raw Images"] --> A2["COLMAP Processing"]
        A2 --> A3["Camera Poses"]
    end
    
    subgraph "2. Model Training"
        B1["train.py"] --> B2["Dataset Loading"]
        B2 --> B3["Training Loop"]
        B3 --> B4["Checkpoints"]
    end
    
    subgraph "3. Novel View Rendering"
        C1["render.py"] --> C2["Load Checkpoint"]
        C2 --> C3["Generate Views"]
        C3 --> C4["Output Video"]
    end
    
    A --- A1
    B --- B1
    C --- C1
```

Sources: [README.md:64-91]()

## Quick Start Guide

### 1. Preparing Your Data

For MultiNeRF to work with your images, you need to:

1. **Organize your images**: Place all input images in a directory.
2. **Run COLMAP**: Process your images to calculate camera poses.

```bash
DATA_DIR=my_dataset_dir
bash scripts/local_colmap_and_resize.sh ${DATA_DIR}
```

This script:
- Runs COLMAP to estimate camera poses
- Creates downsampled versions of your images (2x, 4x, 8x)
- Organizes data in the structure MultiNeRF expects

Sources: [README.md:96-108]()

### 2. Training a Model

Train your NeRF model using the `train.py` script:

```bash
python -m train \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = '${DATA_DIR}'" \
  --gin_bindings="Config.checkpoint_dir = '${DATA_DIR}/checkpoints'" \
  --logtostderr
```

The training process:

```mermaid
flowchart TD
    A["train.py"] --> B["Load Configuration"]
    B --> C["Load Dataset"]
    C --> D["Initialize Model"]
    D --> E["Setup Training Loop"]
    E --> F["Optimization Process"]
    F --> G["Save Checkpoints"]
    
    subgraph "Model Training Pipeline"
        E1["Get Batch"] --> E2["Generate Rays"]
        E2 --> E3["Forward Pass"]
        E3 --> E4["Calculate Loss"]
        E4 --> E5["Update Weights"]
        E5 --> E1
    end
    
    E --- E1
```

During training, you'll see progress information printed to the console, including:
- Current step
- Loss values
- PSNR (Peak Signal-to-Noise Ratio)
- Learning rate
- Processing speed (rays per second)

TensorBoard logs are saved to the checkpoint directory for monitoring training progress.

Sources: [train.py:44-224](), [README.md:71-77]()

### 3. Rendering Novel Views

Once your model is trained, render novel views using the `render.py` script:

```bash
python -m render \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = '${DATA_DIR}'" \
  --gin_bindings="Config.checkpoint_dir = '${DATA_DIR}/checkpoints'" \
  --gin_bindings="Config.render_dir = '${DATA_DIR}/render'" \
  --gin_bindings="Config.render_path = True" \
  --gin_bindings="Config.render_path_frames = 480" \
  --gin_bindings="Config.render_video_fps = 60" \
  --logtostderr
```

This command:
1. Loads your trained model
2. Renders a smooth camera path with 480 frames
3. Creates a video at 60 FPS
4. Saves the output to `${DATA_DIR}/render/`

Sources: [README.md:79-91]()

## Configuration System

MultiNeRF uses [Gin](https://github.com/google/gin-config) for configuration management. The codebase includes several pre-defined configurations in the `configs/` directory:

| Configuration | Description |
|---------------|-------------|
| `360.gin` | For 360° captures (like mip-NeRF 360) |
| `blender.gin` | For synthetic datasets |
| `llff.gin` | For forward-facing captures |
| `llff_raw.gin` | For raw (HDR) forward-facing captures |
| `llff_rawnerf.gin` | For RawNeRF HDR unbounded captures |

You can customize training by providing additional bindings on the command line:

```bash
--gin_bindings="Config.batch_size = 4096"
--gin_bindings="Config.max_steps = 250000"
```

For large scenes or limited memory, reduce the batch size and adjust the learning rate proportionally:

```bash
--gin_bindings="Config.batch_size = 2048"  # Half the default
--gin_bindings="Config.lr_init = 0.0005"   # Half the default
--gin_bindings="Config.max_steps = 500000" # Double the default
```

Sources: [README.md:47-60]()

## MultiNeRF System Components

The MultiNeRF codebase structure and the relationships between key components:

```mermaid
graph TD
    A["train.py"] --> B["configs.py"]
    A --> C["datasets.py"]
    A --> D["models.py"]
    A --> E["train_utils.py"]
    
    F["render.py"] --> B
    F --> C
    F --> D
    
    subgraph "Core Components"
        B["configs.py<br/>Configuration Loading"]
        C["datasets.py<br/>Dataset Management"]
        D["models.py<br/>NeRF Model Implementation"]
        E["train_utils.py<br/>Training Utilities"]
    end
    
    subgraph "Entry Points"
        A["train.py<br/>Training Script"]
        F["render.py<br/>Rendering Script"]
    end
    
    G["local_colmap_and_resize.sh"] --> C
    
    subgraph "Configuration Files"
        H["configs/*.gin<br/>Pre-defined Settings"]
    end
    
    B --> H
```

Sources: [README.md:135-149]()

## Troubleshooting Common Issues

### Out of Memory Errors

If you encounter OOM (Out of Memory) errors, adjust the following:

1. Reduce batch size:
   ```bash
   --gin_bindings="Config.batch_size = 2048"  # Reduced from default
   ```

2. Adjust learning rate proportionally:
   ```bash
   --gin_bindings="Config.lr_init = 0.0005"   # Scaled accordingly
   ```

3. Increase training steps to compensate:
   ```bash
   --gin_bindings="Config.max_steps = 500000" # Increased to compensate
   ```

Sources: [README.md:55-60]()

### Camera Coordinate Systems

MultiNeRF requires camera poses in the OpenGL coordinate system, but tools like COLMAP often provide poses in OpenCV format. If you need to convert:

```python
# Convert from OpenCV to OpenGL coordinate system
camtoworlds_opengl = camtoworlds_opencv @ np.diag([1, -1, -1, 1])
```

This conversion flips the y-axis (from down to up) and z-axis (from forwards to backwards).

Sources: [README.md:192-204]()

## Next Steps

After getting familiar with the basic workflow, you might want to explore:

1. [Training a Model](#2.1) - Advanced training configurations and techniques
2. [Rendering Novel Views](#2.2) - Additional rendering options and customization
3. [Using Custom Datasets](#2.3) - Detailed guide for preparing and using custom data
4. [Core Systems](#3) - Deep dive into the technical details of MultiNeRF components

---

# Page: Training a Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/360.gin](configs/360.gin)
- [configs/blender_256.gin](configs/blender_256.gin)
- [configs/llff_256.gin](configs/llff_256.gin)
- [internal/train_utils.py](internal/train_utils.py)
- [train.py](train.py)

</details>



This document provides a comprehensive guide on how to train Neural Radiance Field (NeRF) models using the MultiNeRF framework. It covers the essential steps, configuration options, and training workflow. For information about rendering with a trained model, see [Rendering Novel Views](#2.2), and for preparing custom datasets, see [Using Custom Datasets](#2.3).

## Overview of the Training System

Training a NeRF model in MultiNeRF involves loading a dataset, configuring the model architecture, defining optimization parameters, and executing the training loop. The process uses JAX for efficient execution on accelerators (GPUs/TPUs) and Gin for configuration management.

**Training System Architecture**

```mermaid
flowchart TD
    config["Load Configuration (Gin)"] --> dataset["Load Dataset"]
    dataset --> modelSetup["Setup Model"]
    modelSetup --> optimizer["Create Optimizer"]
    optimizer --> trainLoop["Main Training Loop"]
    
    trainLoop --> processBatch["Process Batch"]
    processBatch --> computeLoss["Compute Loss"]
    computeLoss --> computeGrads["Compute Gradients"]
    computeGrads --> updateParams["Update Parameters"]
    updateParams --> checkComplete{"Training\nComplete?"}
    
    checkComplete -->|"No"| processBatch
    checkComplete -->|"Yes"| finalCheckpoint["Final Checkpoint"]
    
    trainLoop -.-> periodicOps["Periodic Operations"]
    periodicOps -.-> checkpoint["Checkpointing"]
    periodicOps -.-> evaluation["Evaluation"]
    periodicOps -.-> logging["Logging Metrics"]
```

Sources: [train.py:44-290](), [internal/train_utils.py:221-246]()

## Basic Training Command

To train a MultiNeRF model, use the `train.py` script with an appropriate configuration file:

```bash
python -m train \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = 'PATH_TO_DATASET'" \
  --gin_bindings="Config.checkpoint_dir = 'PATH_TO_CHECKPOINTS'" \
  --logtostderr
```

This command loads the specified Gin configuration file, sets the data and checkpoint directories, and starts the training process.

Sources: [README.md:71-78]()

## Configuration System

MultiNeRF uses Gin configuration files to define model architecture, optimization parameters, and training behavior. The repository includes several predefined configurations:

| Configuration File | Purpose |
|-------------------|---------|
| `configs/360.gin` | For 360° scene captures |
| `configs/blender_256.gin` | For Blender synthetic datasets |
| `configs/llff_256.gin` | For forward-facing LLFF datasets |

You can override any configuration parameter using `--gin_bindings` in the command line.

Common configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `Config.dataset_loader` | Type of dataset to load ('llff', 'blender', etc.) |
| `Config.batch_size` | Number of rays per training batch |
| `Config.max_steps` | Total number of training steps |
| `Config.lr_init` | Initial learning rate |
| `Config.lr_final` | Final learning rate (decays over training) |
| `Model.num_levels` | Number of sampling levels (usually 2) |
| `Model.num_prop_samples` | Number of samples for proposal network |
| `Model.num_nerf_samples` | Number of samples for fine network |

Sources: [configs/360.gin:1-19](), [configs/blender_256.gin:1-30](), [configs/llff_256.gin:1-29]()

## Training Workflow

**Detailed Training Flow**

```mermaid
flowchart TD
    subgraph loadConfig["Configuration Loading"]
        ginConfig["Gin Config Files"] --> loadParams["Load Parameters"]
        cmdLine["Command Line Args"] --> loadParams
    end
    
    subgraph dataLoading["Data Loading"]
        loadDataset["datasets.load_dataset()"] --> trainDataset["Training Dataset"]
        loadDataset --> testDataset["Test Dataset"]
    end
    
    subgraph modelSetup["Model & Optimizer Setup"]
        setupModel["train_utils.setup_model()"] --> constructModel["models.construct_model()"]
        setupModel --> createOptimizer["create_optimizer()"]
        setupModel --> createTrainStep["create_train_step()"]
        setupModel --> createRenderFn["create_render_fn()"]
    end
    
    subgraph trainLoop["Training Loop"]
        batchGen["Get Batch"] --> pmapTrain["train_pstep()"]
        pmapTrain --> calcLosses["Compute Losses"]
        calcLosses --> applyGrads["Apply Gradients"]
        applyGrads --> updateModel["Update Model State"]
        updateModel --> checkDone{"Training\nComplete?"}
        checkDone -->|"No"| batchGen
    end
    
    subgraph periodicOps["Periodic Operations"]
        checkPeriod{"Checkpoint\nInterval?"}
        evalPeriod{"Evaluation\nInterval?"}
        logPeriod{"Logging\nInterval?"}
        
        checkPeriod -->|"Yes"| saveCheckpoint["Save Checkpoint"]
        evalPeriod -->|"Yes"| evalRender["Render Test Image"]
        evalRender --> calcMetrics["Calculate Metrics"]
        logPeriod -->|"Yes"| logStats["Log Statistics"]
    end
    
    loadConfig --> dataLoading
    dataLoading --> modelSetup
    modelSetup --> trainLoop
    trainLoop -.-> checkPeriod
    trainLoop -.-> evalPeriod
    trainLoop -.-> logPeriod
```

Sources: [train.py:44-100](), [train.py:110-218]()

### 1. Configuration Loading

MultiNeRF loads training configuration from Gin config files and command-line bindings using `configs.load_config()`. 

### 2. Dataset Loading

The training and test datasets are loaded using `datasets.load_dataset()`:

```python
dataset = datasets.load_dataset('train', config.data_dir, config)
test_dataset = datasets.load_dataset('test', config.data_dir, config)
```

Source: [train.py:50-56]()

### 3. Model Setup

The model, optimizer, and training functions are set up using `train_utils.setup_model()`:

```mermaid
flowchart TD
    setupModel["train_utils.setup_model()"] --> model["Model"]
    setupModel --> state["TrainState"]
    setupModel --> renderEvalFn["render_eval_pfn"]
    setupModel --> trainPstep["train_pstep"]
    setupModel --> lrFn["Learning Rate Function"]
    
    model --> propMLP["PropMLP (Coarse Network)"]
    model --> nerfMLP["NerfMLP (Fine Network)"]
    
    state --> params["Model Parameters"]
    state --> optimizer["Optax Optimizer"]
    
    lrFn --> decaySchedule["Learning Rate\nDecay Schedule"]
```

Sources: [train.py:67-68](), [internal/train_utils.py:399-419]()

### 4. Training Loop

The main training loop processes batches of data, computes losses and gradients, and updates the model parameters:

```python
for step, batch in zip(range(init_step, num_steps + 1), pdataset):
    # Get learning rate for current step
    learning_rate = lr_fn(step)
    train_frac = jnp.clip((step - 1) / (config.max_steps - 1), 0, 1)
    
    # Run one step of training
    state, stats, rngs = train_pstep(
        rngs, state, batch, cameras, train_frac, loss_threshold)
    
    # Periodic operations (logging, checkpointing, evaluation)
    if step % config.print_every == 0:
        # Log statistics
    if step % config.checkpoint_every == 0:
        # Save checkpoint
    if step % config.train_render_every == 0:
        # Render test image and compute metrics
```

Sources: [train.py:110-224](), [train.py:225-283]()

## Loss Computation and Optimization

The training step computes multiple loss components to optimize the model:

```mermaid
flowchart LR
    batchRays["Batch of Rays"] --> modelForward["Model Forward Pass"]
    
    modelForward --> renderings["Renderings"]
    modelForward --> rayHistory["Ray History"]
    
    renderings --> dataLoss["compute_data_loss()"]
    rayHistory --> interlevelLoss["interlevel_loss()"]
    rayHistory --> distortionLoss["distortion_loss()"]
    rayHistory --> orientationLoss["orientation_loss()"]
    rayHistory --> normalLoss["predicted_normal_loss()"]
    
    dataLoss --> totalLoss["Total Loss"]
    interlevelLoss --> totalLoss
    distortionLoss --> totalLoss
    orientationLoss --> totalLoss
    normalLoss --> totalLoss
    
    totalLoss --> gradients["Compute Gradients"]
    gradients --> clipGradients["Clip Gradients"]
    clipGradients --> applyGradients["Apply Gradients"]
```

Sources: [internal/train_utils.py:72-197](), [internal/train_utils.py:247-339]()

### Loss Functions

MultiNeRF uses several loss components for optimization:

1. **Data Loss**: Compares rendered RGB values to ground truth images
   ```python
   data_loss, stats = compute_data_loss(batch, renderings, rays, loss_threshold, config)
   ```

2. **Interlevel Loss**: Ensures consistency between different sampling levels
   ```python
   interlevel_loss(ray_history, config)
   ```

3. **Distortion Loss**: Reduces distortion in the sampling pattern
   ```python
   distortion_loss(ray_history, config)
   ```

4. **Orientation Loss**: Ensures normals are facing the camera (used in Ref-NeRF)
   ```python
   orientation_loss(rays, model, ray_history, config)
   ```

5. **Predicted Normal Loss**: Ensures consistency between predicted and computed normals
   ```python
   predicted_normal_loss(model, ray_history, config)
   ```

Sources: [internal/train_utils.py:72-197](), [internal/train_utils.py:265-312]()

## Monitoring Training Progress

MultiNeRF provides several ways to monitor training progress:

1. **Console Output**: Prints loss, PSNR, and other metrics periodically
   ```
   step/max_steps: loss=0.12345, psnr=28.345, lr=5.0e-4 | data=0.12, 1000 r/s
   ```

2. **TensorBoard Logs**: Detailed metrics visualized in TensorBoard
   - Loss values, PSNR, learning rate
   - Gradient statistics
   - Rendered test images

3. **Checkpoint Files**: Saved model states for resuming training or evaluation

Sources: [train.py:141-218](), [train.py:219-224]()

## Advanced Training Options and Troubleshooting

### Handling Out-of-Memory (OOM) Errors

If you encounter OOM errors, adjust the batch size and related parameters:

```bash
python -m train \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.batch_size = 1024" \
  --gin_bindings="Config.lr_init = 5e-4" \
  --gin_bindings="Config.max_steps = 500000" \
  --logtostderr
```

Note: When reducing batch size, also scale down learning rate and increase the number of steps proportionally.

Source: [README.md:55-60]()

### Selecting the Appropriate Config

For different dataset types, use the appropriate configuration file:

| Dataset Type | Recommended Config |
|--------------|-------------------|
| 360° captures | `configs/360.gin` |
| Blender synthetic | `configs/blender_256.gin` |
| Forward-facing | `configs/llff_256.gin` |

Sources: [configs/360.gin:1-19](), [configs/blender_256.gin:1-30](), [configs/llff_256.gin:1-29]()

### Training with Custom Datasets

To train on your own dataset:

1. Prepare the data using COLMAP (see [Using Custom Datasets](#2.3))
2. Use the appropriate config file (usually `configs/360.gin` for custom captures)
3. Set the data directory to your dataset location

Source: [README.md:66-91]()

## Conclusion

This document covered the process of training a NeRF model using the MultiNeRF framework. By following the steps outlined here, you can train high-quality neural radiance fields for various scenes and datasets, adjusting configuration parameters to suit your specific requirements.

For information about rendering with a trained model, see [Rendering Novel Views](#2.2), and for preparing custom datasets, see [Using Custom Datasets](#2.3).

---

# Page: Rendering Novel Views

# Rendering Novel Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide for rendering novel views using a trained MultiNeRF model. It covers how to use the rendering system to generate new viewpoints that weren't in the original training data. If you're looking for information about training a model, see [Training a Model](#2.1), and for details about the underlying rendering system implementation, see [Rendering System](#3.4).

## 1. Understanding Novel View Rendering

Novel view rendering is the process of generating images from viewpoints that don't exist in the original dataset using a trained Neural Radiance Field (NeRF) model. The rendering process samples points along camera rays, uses the trained model to predict densities and colors at these points, and then performs volume rendering to produce the final image.

```mermaid
flowchart LR
    A["Trained Model"] --> B["Camera Ray Generation"]
    B --> C["Point Sampling"]
    C --> D["Density & Color Prediction"]
    D --> E["Volume Rendering"]
    E --> F["Final Rendered Image"]

    subgraph "User Inputs"
        G["Camera Path Definition"]
        H["Rendering Parameters"]
    end
    
    G --> B
    H --> C
```

Sources: [README.md:79-91]()

## 2. Using the Render Script

The primary tool for rendering novel views is the `render.py` script. This script loads a trained model from a checkpoint directory and renders new viewpoints based on the provided configuration.

### 2.1 Basic Usage

The basic command structure for rendering is:

```
python -m render \
  --gin_configs=<config_file> \
  --gin_bindings="Config.data_dir = '<data_dir>'" \
  --gin_bindings="Config.checkpoint_dir = '<checkpoint_dir>'" \
  --gin_bindings="Config.render_dir = '<output_dir>'" \
  [additional options] \
  --logtostderr
```

Sources: [README.md:81-90]()

### 2.2 Rendering Workflow

```mermaid
flowchart TD
    A["render.py"] --> B["Load Configuration"]
    B --> C["Load Dataset"]
    C --> D["Create Model"]
    D --> E["Load Checkpoint"]
    E --> F["Generate Rays"]
    F --> G["Render Images"]
    G --> H["Save Results"]
    
    I["configs/*.gin"] --> B
    J["Trained Checkpoint"] --> E
    K["Camera Parameters"] --> F
```

Sources: [README.md:47-50](), [README.md:81-90]()

## 3. Rendering Options

MultiNeRF provides several options for controlling the rendering process:

### 3.1 Rendering Test Views vs. Custom Camera Paths

By default, the render script will render the test views from your dataset. To render a custom camera path instead, use:

```
--gin_bindings="Config.render_path = True"
```

Sources: [README.md:86]()

### 3.2 Camera Path Generation

When rendering a custom path, you can control the number of frames and the video FPS:

```
--gin_bindings="Config.render_path_frames = 480"
--gin_bindings="Config.render_video_fps = 60"
```

The system uses the `camera_utils.generate_ellipse_path` function to create a smooth elliptical path around the scene. This works best when your scene has been normalized using `camera_utils.transform_poses_pca`.

```mermaid
flowchart LR
    A["Camera Poses from Dataset"] --> B["transform_poses_pca()"]
    B --> C["Normalized Scene Space"]
    C --> D["generate_ellipse_path()"]
    D --> E["Smooth Camera Path"]
    E --> F["Novel View Rendering"]
```

Sources: [README.md:87-88](), [README.md:210-211]()

## 4. Detailed Configuration Options

The following table shows important configuration parameters for rendering:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `Config.data_dir` | Directory containing the dataset | `'my_dataset_dir'` |
| `Config.checkpoint_dir` | Directory containing model checkpoints | `'my_dataset_dir/checkpoints'` |
| `Config.render_dir` | Output directory for rendered results | `'my_dataset_dir/render'` |
| `Config.render_path` | Whether to render a path (True) or test views (False) | `True` |
| `Config.render_path_frames` | Number of frames in the rendered path | `480` |
| `Config.render_video_fps` | Frames per second for the output video | `60` |
| `Config.factor` | Downsample factor for rendering resolution | `2` |

Sources: [README.md:81-90](), [README.md:101]()

## 5. Rendering Pipeline Internals

When you run the render script, the following process occurs:

```mermaid
sequenceDiagram
    participant U as "User"
    participant R as "render.py"
    participant C as "configs.py"
    participant D as "datasets.py"
    participant M as "models.py"
    participant CR as "Camera Rays"
    participant V as "Volume Rendering"
    participant O as "Output"
    
    U->>R: Run render.py with args
    R->>C: Parse gin config
    R->>D: Load dataset
    R->>M: Create model
    R->>R: Load checkpoint weights
    
    loop For each camera/frame
        R->>CR: Generate camera rays
        CR->>M: Evaluate model on rays
        M->>V: Perform volume rendering
        V->>O: Write output image/video
    end
    
    O->>U: Return rendered results
```

Sources: [README.md:79-91]()

## 6. Example Rendering Commands

### 6.1 Render Test Views

```
python -m render \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = 'my_dataset_dir'" \
  --gin_bindings="Config.checkpoint_dir = 'my_dataset_dir/checkpoints'" \
  --gin_bindings="Config.render_dir = 'my_dataset_dir/render'" \
  --logtostderr
```

### 6.2 Render a Camera Path with 480 Frames at 60 FPS

```
python -m render \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = 'my_dataset_dir'" \
  --gin_bindings="Config.checkpoint_dir = 'my_dataset_dir/checkpoints'" \
  --gin_bindings="Config.render_dir = 'my_dataset_dir/render'" \
  --gin_bindings="Config.render_path = True" \
  --gin_bindings="Config.render_path_frames = 480" \
  --gin_bindings="Config.render_video_fps = 60" \
  --logtostderr
```

Sources: [README.md:81-90]()

## 7. Output Files

After rendering completes, you can find the following in your output directory:

- Individual frame images (PNG format)
- Color videos (MP4 format, if rendering a path)
- Depth videos (MP4 format, if rendering a path)
- Metric files (if rendering test views)

The output video will be located at `<render_dir>/rgb_video.mp4`.

Sources: [README.md:91]()

## 8. Troubleshooting

### 8.1 Out of Memory Errors

If you encounter out of memory errors during rendering, you can:

1. Reduce the rendering resolution by using a higher `Config.factor` value
2. Use a smaller batch size for rendering with `Config.render_chunk`

Sources: [README.md:55-60]()

### 8.2 Camera Path Issues

If the camera path doesn't generate good viewpoints:

1. Make sure your scene has been normalized properly with `transform_poses_pca`
2. Adjust the path shape using the `camera_utils.generate_ellipse_path` parameters

Sources: [README.md:210-211]()

---

# Page: Using Custom Datasets

# Using Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/datasets.py](internal/datasets.py)
- [scripts/local_colmap_and_resize.sh](scripts/local_colmap_and_resize.sh)

</details>



This document provides step-by-step instructions for preparing and using your own custom datasets with MultiNeRF. It covers two primary approaches: using COLMAP to generate camera poses from images, and creating a custom dataloader when you already have camera pose information from another source. For details about dataset loading internals and implementation details, see [Dataset System](#3.1).

## Workflow Overview

When working with custom datasets in MultiNeRF, you'll typically follow one of two workflows, depending on whether you need to calculate camera poses.

```mermaid
flowchart TD
    subgraph "Option 1: New Images (No Existing Poses)"
        A1["Raw Images"] --> B1["Run COLMAP via local_colmap_and_resize.sh"]
        B1 --> C1["Sparse Reconstruction + Multi-resolution Images"]
        C1 --> D1["Train MultiNeRF"]
        D1 --> E1["Render Results"]
    end
    
    subgraph "Option 2: Data with Existing Poses"
        A2["Images + Camera Poses from External Source"] --> B2["Create Custom Dataset Class"]
        B2 --> C2["Format Data to Meet MultiNeRF Requirements"]
        C2 --> D2["Train MultiNeRF"]
        D2 --> E2["Render Results"]
    end
```

Sources: [README.md:62-93]()

## Option 1: Using COLMAP for Camera Pose Estimation

If you have a collection of images without camera pose information, MultiNeRF provides a streamlined process for calculating poses using COLMAP.

### Directory Setup

1. Create a directory for your dataset: `my_dataset_dir/`
2. Create a subdirectory for your source images: `my_dataset_dir/images/`
3. Copy your input images into the images directory

### Running COLMAP

MultiNeRF includes a script that runs COLMAP and creates multi-resolution versions of your images:

```bash
bash scripts/local_colmap_and_resize.sh my_dataset_dir
```

This will:
- Run COLMAP feature extraction, matching, and bundle adjustment
- Create 2x, 4x, and 8x downsampled versions of your images in separate directories
- Generate camera pose information in COLMAP format

The script uses the OPENCV camera model by default, which is a perspective pinhole camera with radial and tangential distortion coefficients. If your images were captured with a fisheye lens, use:

```bash
bash scripts/local_colmap_and_resize.sh my_dataset_dir OPENCV_FISHEYE
```

For very large datasets (>500 images), you should modify the script to use a vocabulary tree matcher instead of the exhaustive matcher for better performance. See the commented-out section in the script for details.

Sources: [README.md:94-110](), [scripts/local_colmap_and_resize.sh:1-93]()

### Training and Rendering

After running the COLMAP script, you can train MultiNeRF on your dataset:

```bash
python -m train \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = 'my_dataset_dir'" \
  --gin_bindings="Config.checkpoint_dir = 'my_dataset_dir/checkpoints'" \
  --logtostderr
```

Once training is complete, render your results:

```bash
python -m render \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.data_dir = 'my_dataset_dir'" \
  --gin_bindings="Config.checkpoint_dir = 'my_dataset_dir/checkpoints'" \
  --gin_bindings="Config.render_dir = 'my_dataset_dir/render'" \
  --gin_bindings="Config.render_path = True" \
  --gin_bindings="Config.render_path_frames = 480" \
  --gin_bindings="Config.render_video_fps = 60" \
  --logtostderr
```

Your output video will be saved in `my_dataset_dir/render/`.

Sources: [README.md:71-91]()

## Option 2: Using Data with Existing Poses (Custom Dataloader)

If you already have camera pose data from another source (like SLAM or other 3D reconstruction software), you'll need to create a custom dataloader that inherits from the base `Dataset` class.

### Dataset Class Hierarchy

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +__init__(split, data_dir, config)
        +_load_renderings(config)* 
        +_make_ray_batch(pix_x_int, pix_y_int, cam_idx, lossmult)
        +generate_ray_batch(cam_idx)
        +_next_train()
        +_next_test()
    }
    
    Dataset <|-- Blender
    Dataset <|-- LLFF
    Dataset <|-- TanksAndTemplesNerfPP
    Dataset <|-- TanksAndTemplesFVS
    Dataset <|-- DTU
    Dataset <|-- YourCustomDataset

    class YourCustomDataset {
        +_load_renderings(config)
    }
    
    note for YourCustomDataset "Must set: images, camtoworlds,\npixtocams, height, width"
```

Sources: [internal/datasets.py:189-504](), [README.md:116-152]()

### Implementing a Custom Dataloader

To create a custom dataloader, you need to implement a new class that inherits from `Dataset` and overrides the `_load_renderings` method:

```python
class MyNewDataset(Dataset):
  def _load_renderings(self, config):
    # Your implementation here
    # Must set: images, camtoworlds, pixtocams, height, width
```

In this method, you must set the following attributes:

1. `images`: `[N, height, width, 3]` numpy array of RGB images
2. `camtoworlds`: `[N, 3, 4]` numpy array of camera-to-world extrinsic pose matrices
3. `pixtocams`: `[N, 3, 3]` or `[3, 3]` numpy array of inverse intrinsic matrices
4. `height`: int, height of images
5. `width`: int, width of images

Optionally, you can also set:
- `distortion_params`: dictionary with lens distortion parameters
- `focal`: float, focal length for pinhole rendering

Sources: [README.md:150-170](), [internal/datasets.py:367-384]()

## Data Format Requirements

### Image Requirements

- All images must have the same resolution
- Typically stored as RGB color arrays with values in range [0, 1]

### Camera Pose Format (camera-to-world extrinsic matrices)

MultiNeRF uses the **OpenGL coordinate system** convention where:
- x-axis points to the right
- y-axis points upward
- z-axis points backward along the camera's focal axis

If your pose data is in the OpenCV/COLMAP convention (right, down, forwards), you need to convert it:

```python
camtoworlds_opengl = camtoworlds_opencv @ np.diag([1, -1, -1, 1])
```

For best performance with default configs, scale your camera poses to fit within the [-1, 1]³ cube. The helper function `camera_utils.transform_poses_pca` can be used to align the scene ground plane with the x-y plane and scale appropriately.

Sources: [README.md:177-210]()

### Intrinsic Matrix Format

The `pixtocams` attribute should contain inverse intrinsic matrices in **OpenCV format**:

```python
camtopix = np.array([
  [focal,     0,  width/2],
  [    0, focal, height/2],
  [    0,     0,        1],
])
pixtocam = np.linalg.inv(camtopix)
```

You can create this matrix using provided helpers:
- `camera_utils.get_pixtocam(focal, width, height)`
- `camera_utils.intrinsic_matrix(focal_x, focal_y, principal_x, principal_y)`

Sources: [README.md:212-233]()

## Custom Dataset Loading Process

The following diagram illustrates how custom datasets are loaded and processed in MultiNeRF:

```mermaid
sequenceDiagram
    participant User
    participant train.py
    participant load_dataset
    participant CustomDataset
    participant _load_renderings
    participant _make_ray_batch
    
    User->>train.py: Run training with custom dataset
    train.py->>load_dataset: Load dataset
    load_dataset->>CustomDataset: Create dataset instance
    CustomDataset->>_load_renderings: Load images and poses
    _load_renderings-->>CustomDataset: Set required attributes
    CustomDataset->>CustomDataset: Start prefetching thread
    CustomDataset-->>train.py: Return dataset object
    loop During training
        train.py->>CustomDataset: Get next batch
        CustomDataset->>_make_ray_batch: Generate rays for training
        _make_ray_batch-->>CustomDataset: Return batch with rays and RGB data
        CustomDataset-->>train.py: Return batch
    end
```

Sources: [internal/datasets.py:43-52](), [internal/datasets.py:246-361](), [internal/datasets.py:386-449]()

## Handling Special Cases

### Lens Distortion

If your camera has significant lens distortion, you can provide distortion parameters in the `distortion_params` dictionary:

```python
distortion_params = {
    'k1': 0.1,  # First radial distortion coefficient
    'k2': 0.01, # Second radial distortion coefficient
    'p1': 0.001, # First tangential distortion coefficient
    'p2': 0.0001 # Second tangential distortion coefficient
}
```

For fisheye lenses, use the OPENCV_FISHEYE camera model in COLMAP, which uses parameters `k1`, `k2`, `k3`, and `k4`.

Sources: [internal/datasets.py:122-147]()

### Multi-resolution Images

The COLMAP script automatically creates downsampled versions of your images (2x, 4x, 8x). You can use these for faster training by setting `Config.factor = 4` in your training command.

Sources: [scripts/local_colmap_and_resize.sh:74-93]()

## Tips and Best Practices

1. **Image Quality**: Higher quality images produce better results. Avoid blurry or poorly exposed images.

2. **Scene Coverage**: Capture images with good coverage of your scene from multiple angles.

3. **Overlap**: Ensure sufficient overlap between images for reliable feature matching in COLMAP.

4. **Memory Management**: If you encounter out-of-memory errors during training, reduce `Config.batch_size` and adjust learning rate accordingly.

5. **Pose Scaling**: For best results, ensure your camera poses are scaled to fit within the [-1, 1]³ cube.

6. **Camera Paths**: Use `camera_utils.generate_ellipse_path` to create nice elliptical paths for rendering videos of 360° scenes.

7. **Fisheye Cameras**: If using fisheye lenses, make sure to specify the OPENCV_FISHEYE camera model when running COLMAP.

Sources: [README.md:55-60](), [README.md:196-210]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/configs.py](internal/configs.py)
- [internal/datasets.py](internal/datasets.py)
- [internal/train_utils.py](internal/train_utils.py)

</details>



This page provides an overview of the main systems that comprise MultiNeRF, documenting how they interconnect and their individual responsibilities. For detailed information on each system, please refer to the corresponding sub-pages.

## Introduction

MultiNeRF is a JAX-based implementation that combines three advanced Neural Radiance Field (NeRF) variants: Mip-NeRF 360, Ref-NeRF, and RawNeRF. The codebase integrates these techniques into a unified framework for training and rendering high-quality 3D scenes from 2D images.

The core systems of MultiNeRF are:

1. **Dataset System**: Handles loading and processing of different dataset formats and generates rays for training and evaluation.
2. **Model Architecture**: Defines the hierarchical NeRF model architecture used for scene representation.
3. **Training System**: Manages the training loop, loss computation, and optimization process.
4. **Rendering System**: Handles the rendering of novel views from a trained model.

## System Interaction Diagram

The diagram below illustrates how these core systems interact with each other:

```mermaid
flowchart TD
    DS["Dataset System\n(internal/datasets.py)"] -->|"Rays & RGB Values"| TS
    TS["Training System\n(internal/train_utils.py)"] -->|"Forward Pass"| MA
    MA["Model Architecture\n(internal/models.py)"] -->|"Renderings"| TS
    TS -->|"Parameter Updates"| MA
    MA -->|"Trained Model"| RS
    CF["Config System\n(internal/configs.py)"] -->|"Configuration"| DS
    CF -->|"Configuration"| TS
    CF -->|"Configuration"| MA
    CF -->|"Configuration"| RS
    RS["Rendering System\n(render.py)"] -->|"Novel Views"| OUT["Output Images"]
    
    subgraph "Entry Points"
        Train["train.py"]
        Render["render.py"]
    end
    
    Train -->|"Calls"| TS
    Render -->|"Calls"| RS
```

Sources: [README.md:15-16](), [internal/train_utils.py:15-38](), [internal/configs.py:15-16](), [internal/datasets.py:15-16]()

## Data Flow Overview

The MultiNeRF pipeline follows this sequence:

1. **Configuration**: The `Config` class in `configs.py` defines parameters for datasets, training, and rendering, loaded via the Gin configuration framework.

2. **Dataset Loading**: The `Dataset` class in `datasets.py` loads images and camera poses from disk, handling various formats through specialized subclasses.

3. **Ray Generation**: For each pixel, rays are cast through the scene using camera parameters.

4. **Training**: The training system runs these rays through the model, computes losses between rendered and ground-truth values, and updates model parameters.

5. **Rendering**: For novel view synthesis, the rendering system generates rays for new camera viewpoints and produces output images.

## Dataset System

The Dataset System loads and processes different dataset formats, generating rays for training and evaluation. For detailed information, see [Dataset System](#3.1).

```mermaid
classDiagram
    direction TB
    
    class Dataset {
        +images: np.ndarray
        +camtoworlds: np.ndarray
        +pixtocams: np.ndarray
        +height: int
        +width: int
        +_load_renderings(config)*
        +_make_ray_batch(pix_x_int, pix_y_int, cam_idx)
        +_next_train()
        +_next_test()
        +generate_ray_batch(cam_idx)
    }
    
    class Blender {
        +_load_renderings(config)
    }
    
    class LLFF {
        +_load_renderings(config)
    }
    
    class TanksAndTemplesNerfPP {
        +_load_renderings(config)
    }
    
    class TanksAndTemplesFVS {
        +_load_renderings(config)
    }
    
    class DTU {
        +_load_renderings(config)
    }
    
    class load_dataset {
        <<function>>
    }
    
    Dataset <|-- Blender
    Dataset <|-- LLFF
    Dataset <|-- TanksAndTemplesNerfPP
    Dataset <|-- TanksAndTemplesFVS
    Dataset <|-- DTU
    
    load_dataset --> Dataset
```

The base `Dataset` class operates as a background thread that continuously loads batches of data into a queue, providing a seamless supply of training data. Each subclass implements the abstract `_load_renderings` method to handle format-specific data loading.

### Dataset Thread and Queue System

```mermaid
sequenceDiagram
    participant TrainingLoop as "Training Loop"
    participant DatasetThread as "Dataset Thread"
    participant Queue as "self._queue"
    
    Note over DatasetThread: Initialized with daemon=True
    DatasetThread->>Queue: put(self._next_fn()) [Initial batch]
    DatasetThread->>DatasetThread: start()
    
    loop Training
        TrainingLoop->>Queue: get() [Removes batch]
        DatasetThread->>Queue: put(self._next_fn()) [New batch]
    end
```

Sources: [internal/datasets.py:189-266](), [internal/datasets.py:43-52]()

### Supported Dataset Formats

| Class | Description | Key Features |
|-------|-------------|--------------|
| `Blender` | Synthetic dataset used in original NeRF | JSON metadata, optional TIFF support |
| `LLFF` | Forward-facing real-world scenes | COLMAP pose estimation, multi-resolution images |
| `TanksAndTemplesNerfPP` | Large-scale scenes processed by NeRF++ | Handles unbounded scenes |
| `TanksAndTemplesFVS` | Same dataset, different processing | Free View Synthesis approach |
| `DTU` | Multi-view stereo dataset | Controlled lighting conditions |

Sources: [internal/datasets.py:507-912]()

## Model Architecture

The Model Architecture defines the NeRF model used in MultiNeRF. For detailed information, see [Model Architecture](#3.2).

```mermaid
flowchart TD
    RayInput["Ray Input\n(utils.Rays)"] --> PropMLP
    PropMLP["PropMLP\n(Proposal Network)"] -->|"Density Samples"| ImportanceSampling["Importance Sampling"]
    ImportanceSampling --> NerfMLP["NerfMLP\n(Main Network)"]
    NerfMLP -->|"Density & Color"| VolumeRender["Volume Rendering\n(internal/render.py)"]
    VolumeRender --> Output["Rendered Output"]
    
    subgraph "Hierarchical Sampling"
        PropMLP
        ImportanceSampling
    end
    
    subgraph "Fine Detail Computation"
        NerfMLP
        VolumeRender
    end
```

The MultiNeRF model uses a hierarchical architecture:

1. **PropMLP**: A smaller MLP that generates coarse density estimates to identify regions of interest along each ray.
2. **Importance Sampling**: Uses the PropMLP outputs to focus computation on relevant portions of the ray.
3. **NerfMLP**: The main network that predicts detailed density and color values.
4. **Volume Rendering**: Integrates the predictions along each ray to produce the final pixel color.

Sources: [README.md:5-8]()

## Training System

The Training System manages the training loop, loss computation, and optimization. For detailed information, see [Training System](#3.3).

```mermaid
flowchart TD
    setup_model["setup_model()"] --> create_train_step["create_train_step()"]
    setup_model --> create_optimizer["create_optimizer()"]
    setup_model --> create_render_fn["create_render_fn()"]
    
    create_train_step --> train_step["train_step()"]
    
    train_step -->|"Rays & RGB"| model_apply["model.apply()"]
    model_apply -->|"Renderings"| compute_losses["compute_losses()"]
    
    subgraph "Loss Functions"
        compute_data_loss["compute_data_loss()"]
        interlevel_loss["interlevel_loss()"]
        distortion_loss["distortion_loss()"]
        orientation_loss["orientation_loss()"]
        predicted_normal_loss["predicted_normal_loss()"]
    end
    
    compute_losses --> compute_data_loss
    compute_losses --> interlevel_loss
    compute_losses --> distortion_loss
    compute_losses --> orientation_loss
    compute_losses --> predicted_normal_loss
    
    compute_losses -->|"Gradients"| clip_gradients["clip_gradients()"]
    clip_gradients --> apply_gradients["TrainState.apply_gradients()"]
```

The training system is implemented in `train_utils.py` and includes these key components:

1. **`setup_model`**: Initializes the model, optimizer, and training/rendering functions.
2. **`create_train_step`**: Creates the JAX pmap'ed training function.
3. **Loss Functions**: Various specialized losses for data fidelity and regularization.

### Key Loss Functions

| Loss Function | Purpose | Implementation |
|---------------|---------|----------------|
| `compute_data_loss` | Main photometric loss between rendered and ground truth | [internal/train_utils.py:72-136]() |
| `interlevel_loss` | Ensures consistency between proposal and final distributions | [internal/train_utils.py:139-150]() |
| `distortion_loss` | Prevents sampling pathologies | [internal/train_utils.py:153-159]() |
| `orientation_loss` | Encourages normals to face the camera (Ref-NeRF) | [internal/train_utils.py:162-178]() |
| `predicted_normal_loss` | Supervises predicted normals (Ref-NeRF) | [internal/train_utils.py:181-197]() |

Sources: [internal/train_utils.py:221-346](), [internal/train_utils.py:399-419]()

## Rendering System

The Rendering System renders novel views from a trained model. For detailed information, see [Rendering System](#3.4).

```mermaid
flowchart TD
    RenderEntry["render.py"] --> ConfigLoad["Load Config"]
    ConfigLoad --> ModelLoad["Load Checkpointed Model"]
    ModelLoad --> CameraSetup["Setup Camera Path"]
    CameraSetup --> RayGeneration["Generate Rays\n(camera_utils.cast_ray_batch)"]
    RayGeneration --> RenderEvalFn["render_eval_pfn\n(created by create_render_fn)"]
    RenderEvalFn --> ModelApply["model.apply()"]
    ModelApply --> AssembleImage["Assemble Rays into Image"]
    AssembleImage --> SaveOutput["Save Output"]
```

The rendering system loads a trained model checkpoint and uses it to render novel views from specified camera positions. It can generate individual images or smooth camera paths for video rendering.

Sources: [internal/train_utils.py:377-396](), [README.md:79-91]()

## Configuration System

All MultiNeRF systems are configured through a centralized configuration framework using Gin:

```mermaid
flowchart TD
    GinConfig["Gin Config Files\n(configs/*.gin)"] --> ParseConfig["parse_config_files_and_bindings()"]
    CmdArgs["Command Line Arguments"] --> ParseConfig
    ParseConfig --> ConfigObject["Config Object\n(internal/configs.py)"]
    
    ConfigObject --> Dataset["Dataset System"]
    ConfigObject --> Model["Model Architecture"]
    ConfigObject --> Training["Training System"]
    ConfigObject --> Rendering["Rendering System"]
```

The `Config` class defines all parameters for datasets, training, and rendering. Configuration files are loaded using Gin, which allows for flexible parameter binding.

Sources: [internal/configs.py:45-172](), [internal/configs.py:183-192]()

## Summary

The MultiNeRF codebase is organized around these four core systems, each with a specific responsibility:

1. **Dataset System**: Handles data loading and ray generation
2. **Model Architecture**: Defines the neural networks and rendering pipeline
3. **Training System**: Manages the training process and loss calculation
4. **Rendering System**: Renders novel views from trained models

These systems are designed to be modular and flexible, allowing for experimentation with different dataset formats, model architectures, and training strategies.

Sources: [README.md:1-13]()

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/datasets.py](internal/datasets.py)

</details>



The Dataset System in MultiNeRF is responsible for loading, processing, and providing image and camera data for training and rendering Neural Radiance Fields (NeRF). This system handles multiple dataset formats, manages data batching, and generates ray data that serves as input to the NeRF models. This page covers the core dataset architecture, supported dataset types, and the data loading pipeline.

For information about preparing custom datasets, see [Using Custom Datasets](#2.3). For details on supported dataset formats, see [Supported Dataset Formats](#3.1.1).

## Core Architecture

The dataset system is built around an abstract base class `Dataset` that defines the interface and common functionality for all dataset implementations. This class is a threading.Thread subclass that runs in parallel to the main training thread, prefetching batches to optimize training throughput.

```mermaid
classDiagram
    class "Dataset" {
        <<abstract>>
        +__init__(split, data_dir, config)
        +__iter__()
        +__next__()
        +peek()
        +run()
        +size
        +_load_renderings(config)*
        +_make_ray_batch()
        +_next_train()
        +_next_test()
        +generate_ray_batch()
    }
    
    "Dataset" <|-- "Blender"
    "Dataset" <|-- "LLFF"
    "Dataset" <|-- "TanksAndTemplesNerfPP"
    "Dataset" <|-- "TanksAndTemplesFVS"
    "Dataset" <|-- "DTU"
    
    class "load_dataset()" {
        <<function>>
    }
    "load_dataset()" --> "Dataset"
```

Sources: [internal/datasets.py:152-504]()

The primary dataset-related components are:

1. **Dataset Base Class**: Abstract class providing the interface and core functionality for all dataset implementations
2. **Dataset Implementations**: Concrete classes for specific dataset formats
3. **Loading/Processing Utilities**: Helper functions for loading images, poses, and other metadata
4. **Ray Generation**: Code for converting pixel coordinates and camera parameters into rays

## Data Flow

The dataset system transforms raw image and camera data into batches of rays used for training or rendering NeRF models.

```mermaid
flowchart TD
    A["Raw Data on Disk"] --> B["load_dataset()"]
    B --> C["Dataset._load_renderings()"]
    C --> |"Images, Poses"| D["Dataset initialization"]
    D --> E["Queue initialization"]
    
    E --> |"Train mode"| F["_next_train()"]
    E --> |"Test mode"| G["_next_test()"]
    
    F --> H["_make_ray_batch()"]
    G --> H
    
    H --> I["camera_utils.cast_ray_batch()"]
    I --> J["Ray batch for training/rendering"]
    
    subgraph "Dataset Thread"
        F
        G
        H
        I
    end
    
    subgraph "Training Thread"
        K["train.py"]
        J --> K
    end
```

Sources: [internal/datasets.py:245-362](), [internal/datasets.py:386-498]()

## Dataset Base Class

The `Dataset` class ([internal/datasets.py:189-504]()) is a threading.Thread subclass that manages data loading and processing. Key aspects include:

1. **Queue-based Prefetching**: Uses a queue to prefetch batches in a background thread
2. **Abstract Interface**: Defines the interface that all dataset implementations must provide
3. **Ray Generation**: Contains functionality for generating rays from camera parameters

The dataset initialization process:

```mermaid
sequenceDiagram
    participant train as "train.py"
    participant loader as "load_dataset()"
    participant dataset as "Dataset"
    participant impl as "Dataset Implementation"
    
    train->>loader: load_dataset(split, dir, config)
    loader->>impl: create dataset instance
    impl->>dataset: __init__(split, dir, config)
    dataset->>impl: _load_renderings(config)
    impl-->>dataset: set images, camtoworlds, etc.
    dataset->>dataset: initialize queue
    dataset->>dataset: start() thread
    dataset-->>loader: dataset instance
    loader-->>train: dataset instance
```

Sources: [internal/datasets.py:246-329]()

### Key Methods and Properties

| Method/Property | Purpose |
|-----------------|---------|
| `__init__(split, data_dir, config)` | Initializes the dataset, loads data, and starts the thread |
| `__iter__()`, `__next__()` | Iteration interface for getting batches |
| `_load_renderings(config)` | Abstract method that concrete implementations must define to load data |
| `_make_ray_batch(pix_x_int, pix_y_int, cam_idx, lossmult)` | Creates batches of rays from pixel coordinates |
| `_next_train()` | Samples random rays for training |
| `_next_test()` | Samples full images for testing |
| `generate_ray_batch(cam_idx)` | Generates rays for a specific camera |

Sources: [internal/datasets.py:246-329](), [internal/datasets.py:367-504]()

## Dataset Implementations

MultiNeRF provides concrete implementations for various dataset formats:

```mermaid
flowchart TD
    A["load_dataset()"] --> B{"config.dataset_loader"}
    B -->|"blender"| C["Blender"]
    B -->|"llff"| D["LLFF"]
    B -->|"tat_nerfpp"| E["TanksAndTemplesNerfPP"]
    B -->|"tat_fvs"| F["TanksAndTemplesFVS"]
    B -->|"dtu"| G["DTU"]
    
    C --> H["Dataset Base Class"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    subgraph "Loading Helpers"
        I["load_blender_posedata()"]
        J["NeRFSceneManager"]
    end
    
    D --> J
    D --> I
```

Sources: [internal/datasets.py:43-52](), [internal/datasets.py:507-912]()

### LLFF Dataset Implementation

LLFF (Local Light Field Fusion) is the primary dataset format used with COLMAP for custom scenes. This implementation is especially important as it handles most real-world captured data.

The LLFF dataset loader ([internal/datasets.py:563-718]()) performs these key actions:

1. Loads poses from COLMAP or Blender format
2. Optionally scales images according to the downsampling factor
3. Handles raw image data if in `rawnerf_mode`
4. Processes camera intrinsics and distortion parameters
5. Generates appropriate camera paths for rendering novel views

Sources: [internal/datasets.py:563-718]()

### Blender Dataset Implementation

The Blender dataset loader ([internal/datasets.py:507-561]()) handles synthetic data from Blender, including:

1. Loading RGB images and optional depth/normal maps
2. Processing transparency (alpha) channels
3. Handling camera parameters in the Blender format

Sources: [internal/datasets.py:507-561]()

## Data Processing Flow

The `Dataset` class manages several important data processing steps:

### 1. Loading Images and Camera Parameters

During initialization, the dataset loads images and camera parameters by calling the implementation-specific `_load_renderings` method. This establishes the core data needed for the rest of the pipeline.

### 2. Ray Generation

Rays are generated from pixel coordinates and camera parameters using the following process:

```mermaid
flowchart TD
    A["_next_train()/_next_test()"] --> B["Select pixel coordinates"]
    B --> C["Select camera indices"]
    C --> D["_make_ray_batch()"]
    D --> E["camera_utils.cast_ray_batch()"]
    E --> F["Create utils.Batch object"]
    
    subgraph "Ray Generation"
        G["pixels_to_rays()"]
        H["compute_ray_directions"]
        I["transform_directions_to_world"]
        J["compute_ray_origins"]
    end
    
    E --> G
    G --> H
    H --> I
    I --> J
```

Sources: [internal/datasets.py:386-449](), [internal/datasets.py:451-498]()

### 3. Batch Sampling Strategies

During training, the dataset uses one of these sampling strategies:

1. **Random Patch Sampling**: Samples small patches of pixels (default)
2. **All Images Sampling**: Samples randomly across all training images
3. **Single Image Sampling**: Samples from one image at a time

This is controlled by the `Config.batching` parameter.

Sources: [internal/datasets.py:451-484]()

## Dataset Attributes and Data Structure

After initialization, a dataset instance contains these key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `images` | np.ndarray | RGB image data [N, H, W, 3] |
| `camtoworlds` | np.ndarray | Camera-to-world matrices [N, 3, 4] |
| `pixtocams` | np.ndarray | Inverse intrinsic matrices [N, 3, 3] or [3, 3] |
| `distortion_params` | dict | Camera distortion parameters |
| `height`, `width` | int | Image dimensions |
| `focal` | float | Focal length |
| `near`, `far` | float | Near and far plane values for rays |

These attributes are used throughout the system to generate rays and process data.

Sources: [internal/datasets.py:220-243]()

## Dataset System Interface

The dataset system provides a clean interface for the training code to fetch batches of data:

```python
# In training code
dataset = load_dataset(split, train_dir, config)
for step in range(num_steps):
    batch = next(dataset)  # Get next batch
    # Process batch in training step
```

Each batch contains:
- `rays`: Ray origins, directions, and metadata
- `rgb`: Target RGB values
- Optional: `disps` (disparities), `normals` (surface normals), `alphas` (transparency)

This interface abstracts away all the complexity of loading data, generating rays, and managing batches.

Sources: [internal/datasets.py:332-345]()

## Special Camera Handling

The dataset system supports various camera models through the `NeRFSceneManager` class, which processes COLMAP data:

1. **Perspective Cameras**: Standard pinhole camera model
2. **Fisheye Cameras**: For wide-angle lenses
3. **Distortion Models**: Radial and tangential distortion parameters

Camera parameters are converted to the NeRF coordinate system (right, up, backward) from COLMAP's system (right, down, forward).

Sources: [internal/datasets.py:55-149]()

## Summary

The Dataset System is a critical component of MultiNeRF that:

1. Provides a unified interface for different dataset formats
2. Handles threading and queue management for efficient data loading
3. Converts raw image and camera data into ray batches for NeRF training
4. Supports various camera models and distortion parameters
5. Provides customizable sampling strategies for different training scenarios

This design allows MultiNeRF to work with diverse datasets while maintaining a clean, efficient interface for the training code.

---

# Page: Supported Dataset Formats

# Supported Dataset Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/blender_256.gin](configs/blender_256.gin)
- [configs/llff_256.gin](configs/llff_256.gin)
- [internal/datasets.py](internal/datasets.py)

</details>



This document provides a technical overview of the various dataset formats supported by the MultiNeRF system. It covers how each format is structured and processed, focusing on their specific characteristics and requirements. For information about the dataset loading pipeline implementation, see [Dataset Loading Pipeline](#3.1.2).

## Dataset System Architecture

The MultiNeRF codebase provides a modular system for handling different dataset formats through a common interface. Each dataset format is implemented as a subclass of the abstract `Dataset` base class.

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +__init__(split, data_dir, config)
        +_load_renderings(config)*
        +_next_train()
        +_next_test()
        +__next__()
        +generate_ray_batch(cam_idx)
    }
    class Blender {
        +_load_renderings(config)
    }
    class LLFF {
        +_load_renderings(config)
    }
    class TanksAndTemplesNerfPP {
        +_load_renderings(config)
    }
    class TanksAndTemplesFVS {
        +_load_renderings(config)
    }
    class DTU {
        +_load_renderings(config)
    }
    Dataset <|-- Blender
    Dataset <|-- LLFF
    Dataset <|-- TanksAndTemplesNerfPP
    Dataset <|-- TanksAndTemplesFVS
    Dataset <|-- DTU
    
    note for Dataset "Abstract base class that implements\ncommon functionality for all dataset formats"
    note for Blender "Synthetic dataset format with\nground truth camera parameters"
    note for LLFF "Real-world forward-facing scenes\nwith COLMAP-generated poses"
```

Sources: [internal/datasets.py:189-346](), [internal/datasets.py:43-52]()

## Dataset Selection

Datasets are loaded using the `load_dataset` function, which maps the configuration's `dataset_loader` parameter to the appropriate dataset class.

```mermaid
flowchart TD
    config["Config.dataset_loader"] --> load_dataset["load_dataset()"]
    load_dataset --> dataset_dict{"Dataset type?"}
    dataset_dict -->|"'blender'"| blender["Blender"]
    dataset_dict -->|"'llff'"| llff["LLFF"]
    dataset_dict -->|"'tat_nerfpp'"| tat_nerfpp["TanksAndTemplesNerfPP"]
    dataset_dict -->|"'tat_fvs'"| tat_fvs["TanksAndTemplesFVS"]
    dataset_dict -->|"'dtu'"| dtu["DTU"]
    blender --> instance["Dataset instance"]
    llff --> instance
    tat_nerfpp --> instance
    tat_fvs --> instance
    dtu --> instance
```

Sources: [internal/datasets.py:43-52]()

## Supported Formats

### 1. Blender

The Blender dataset format is designed for synthetic scenes rendered with Blender. It provides ground truth camera parameters and scene geometry.

#### Format Structure
- `transforms_*.json`: Camera transformations and parameters
- `*.png`: RGB+Alpha images (or `*_{R,G,B,A}.tiff` for raw format)
- Optional: `*_disp.tiff`: Disparity maps
- Optional: `*_normal.png`: Surface normal maps

#### Key Features
- Clean, synthetic data with perfect camera parameters
- Full 360° coverage of objects
- Ground truth depth and normal maps available
- White background by default (alpha composited)

Sources: [internal/datasets.py:507-561](), [configs/blender_256.gin:1-30]()

### 2. LLFF (Local Light Field Fusion)

The LLFF dataset format is designed for real-world forward-facing scenes, typically captured with a handheld camera and processed with COLMAP for camera pose estimation.

#### Format Structure
- `images/`: Original images
- `images_*/`: Downsampled images at different resolutions
- `sparse/0/`: COLMAP sparse reconstruction
  - `cameras.bin`: Camera intrinsics
  - `images.bin`: Camera poses
  - `points3D.bin`: Sparse point cloud
- Optional: `poses_bounds.npy`: Pre-computed poses and scene bounds

#### Key Features
- Supports both forward-facing and 360° capture patterns
- Handles COLMAP-derived camera poses
- Support for variable exposure values from EXIF data
- Optional RawNeRF mode for raw unprocessed images
- Multiple downsampling factors for multi-resolution training

Sources: [internal/datasets.py:563-718](), [configs/llff_256.gin:1-29]()

### 3. Tanks and Temples (NeRF++)

The Tanks and Temples dataset format as processed by NeRF++ is designed for large, unbounded scenes.

#### Format Structure
- `{train,test,camera_path}/`: Split directories containing:
  - `pose/`: Camera pose matrices
  - `intrinsics/`: Camera intrinsic matrices
  - `rgb/`: RGB images

#### Key Features
- Specialized for large-scale scenes
- Separate directories for training, testing, and rendering paths
- Precomputed camera poses and intrinsics

Sources: [internal/datasets.py:720-765]()

### 4. Tanks and Temples (FVS)

The Tanks and Temples dataset format as processed by Free View Synthesis (FVS) is an alternative format for the same dataset.

#### Format Structure
- `dense/ibr3d_*/`: Multiple resolution levels
  - `im_*.png`: RGB images
  - `Ks.npy`: Camera intrinsics
  - `Rs.npy`: Rotation matrices
  - `ts.npy`: Translation vectors

#### Key Features
- Multiple resolution levels available
- Separate matrices for intrinsics, rotation, and translation
- World-to-camera pose conversion handled internally

Sources: [internal/datasets.py:768-831]()

### 5. DTU

The DTU (Danish Technical University) dataset format contains multi-view images of objects with structured lighting conditions.

#### Format Structure
- `scan*/`: Scan directories
  - `rect_*_*_r5000.png` or `rect_*_*_r7000.png`: Rectified images with different lighting conditions
  - `../../cal18/pos_*.txt`: Camera projection matrices

#### Key Features
- Multiple light conditions available
- Precisely calibrated camera projection matrices
- Typically contains 49 or 65 images per object
- Camera poses require conversion to NeRF coordinate system

Sources: [internal/datasets.py:833-911]()

## Dataset Format Comparison

| Format | Scene Type | Camera Poses | Scale | Special Features |
|--------|------------|--------------|-------|------------------|
| Blender | Synthetic | Ground truth | Object-scale | Normal/disparity maps |
| LLFF | Real-world | COLMAP | Variable | Forward-facing or 360° |
| Tanks & Temples (NeRF++) | Real-world | Provided | Large-scale | Unbounded scenes |
| Tanks & Temples (FVS) | Real-world | Provided | Large-scale | Multiple resolutions |
| DTU | Real-world | Calibrated | Object-scale | Multiple lighting conditions |

## Data Loading Flow

The following diagram illustrates how data flows from the raw dataset files to the training pipeline:

```mermaid
flowchart TD
    subgraph "Dataset Files"
        images["Images (.png/.jpg/.tiff)"]
        camera_data["Camera Data\n(poses, intrinsics)"]
        metadata["Optional Metadata\n(depth, normals, EXIF)"]
    end
    
    subgraph "Dataset Class"
        load_renderings["_load_renderings()"]
        process_cameras["Process Camera Parameters"]
        process_images["Process Images"]
        generate_rays["Generate Rays"]
    end
    
    subgraph "Training Loop"
        next_train["_next_train()"]
        next_test["_next_test()"]
        make_ray_batch["_make_ray_batch()"]
    end
    
    images --> process_images
    camera_data --> process_cameras
    metadata --> load_renderings
    
    process_images --> load_renderings
    process_cameras --> load_renderings
    
    load_renderings --> next_train
    load_renderings --> next_test
    
    next_train --> make_ray_batch
    next_test --> make_ray_batch
    
    make_ray_batch --> batch["Ray Batch for Training/Testing"]
```

Sources: [internal/datasets.py:368-384](), [internal/datasets.py:451-504]()

## Configuring Dataset Formats

Dataset formats are specified in configuration files using the `Config.dataset_loader` parameter, which maps to the appropriate dataset class implementation. Additional dataset-specific parameters can be configured as needed.

### Example Configuration Snippets

**Blender Dataset:**
```
Config.dataset_loader = 'blender'
Config.near = 2
Config.far = 6
```

**LLFF Dataset:**
```
Config.dataset_loader = 'llff'
Config.near = 0.
Config.far = 1.
Config.factor = 4
Config.forward_facing = True
```

Sources: [configs/blender_256.gin:1-5](), [configs/llff_256.gin:1-6]()

## Common Dataset Operations

All dataset formats provide a common interface for:

1. Loading images and camera parameters
2. Generating rays for training and testing
3. Creating batches of ray data
4. Handling train/test splits

This unified interface allows the training and rendering code to operate on any dataset format without format-specific logic.

Sources: [internal/datasets.py:386-448]()

---

# Page: Dataset Loading Pipeline

# Dataset Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/datasets.py](internal/datasets.py)
- [scripts/local_colmap_and_resize.sh](scripts/local_colmap_and_resize.sh)

</details>



This page documents the dataset loading pipeline in MultiNeRF, which is responsible for preparing and delivering image data, camera parameters, and ray batches required for training and rendering NeRF models. For information about supported dataset formats, see [Supported Dataset Formats](#3.1.1).

## Overview

The dataset loading pipeline handles everything from camera pose estimation and image preprocessing to ray generation and batch creation. It employs a multithreaded approach to prefetch data batches during training, ensuring efficient GPU utilization.

```mermaid
flowchart TD
    A["Raw Images"] --> B["Preprocessing"]
    B --> C["Dataset Loading"]
    C --> D["Ray Generation"]
    D --> E["Batch Creation"]

    subgraph "Preprocessing"
        B1["COLMAP Processing"] --> B2["Multi-resolution Image Creation"]
    end

    subgraph "Dataset Loading"
        C1["Dataset Selection"] --> C2["Image Loading"]
        C2 --> C3["Camera Parameter Loading"]
    end

    subgraph "Ray Generation"
        D1["Pixel Coordinate Sampling"] --> D2["Ray Casting"]
    end

    subgraph "Batch Creation"
        E1["Training Batches\n(Random Rays)"] 
        E2["Testing Batches\n(Full Images)"]
    end

    B --> B1
    C --> C1
    D --> D1
    E --> E1
    E --> E2
```

Sources: [internal/datasets.py:15-65](), [internal/datasets.py:189-244]()

## Dataset Preprocessing

Before images can be used for training, they need to be processed to extract camera parameters and create multi-resolution versions for efficient training.

### COLMAP Integration

MultiNeRF uses COLMAP to extract camera poses from images. The `local_colmap_and_resize.sh` script automates this process:

1. Feature extraction identifies keypoints in images
2. Feature matching establishes correspondences between images
3. Bundle adjustment computes camera poses and 3D scene structure

```mermaid
flowchart LR
    A["Input Images"] --> B["Feature Extraction"]
    B --> C["Feature Matching"]
    C --> D["Bundle Adjustment"]
    D --> E["Camera Parameters\n(poses, intrinsics)"]
```

Sources: [scripts/local_colmap_and_resize.sh:25-62]()

### Multi-resolution Image Creation

To support multi-scale training, the preprocessing script creates multiple downsampled versions of the original images:

- `images_2`: 50% of original size
- `images_4`: 25% of original size 
- `images_8`: 12.5% of original size

This allows the model to be trained efficiently at different resolutions.

Sources: [scripts/local_colmap_and_resize.sh:75-93]()

## Dataset Class Hierarchy

The dataset system uses an object-oriented design with an abstract base class and specific implementations for different dataset formats.

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +__init__(split, data_dir, config)
        +_load_renderings(config)*
        +_make_ray_batch(pix_x_int, pix_y_int, cam_idx)
        +_next_train()
        +_next_test()
        +generate_ray_batch(cam_idx)
        +run()
    }
    class Blender {
        +_load_renderings(config)
    }
    class LLFF {
        +_load_renderings(config)
    }
    class TanksAndTemplesNerfPP {
        +_load_renderings(config)
    }
    class TanksAndTemplesFVS {
        +_load_renderings(config)
    }
    class DTU {
        +_load_renderings(config)
    }
    
    Dataset <|-- Blender
    Dataset <|-- LLFF
    Dataset <|-- TanksAndTemplesNerfPP
    Dataset <|-- TanksAndTemplesFVS
    Dataset <|-- DTU
```

Sources: [internal/datasets.py:43-52](), [internal/datasets.py:189-504](), [internal/datasets.py:507-912]()

## Dataset Loading Process

The loading process begins with the `load_dataset` function, which selects the appropriate dataset implementation based on the provided configuration.

```mermaid
flowchart TD
    A["load_dataset(split, train_dir, config)"] --> B{"config.dataset_loader?"}
    B -->|"'blender'"| C["Blender Class"]
    B -->|"'llff'"| D["LLFF Class"]
    B -->|"'tat_nerfpp'"| E["TanksAndTemplesNerfPP Class"]
    B -->|"'tat_fvs'"| F["TanksAndTemplesFVS Class"]
    B -->|"'dtu'"| G["DTU Class"]
    
    C --> H["_load_renderings()"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Load Images"]
    H --> J["Load Camera Parameters"]
    
    I --> K["self.images"]
    J --> L["self.camtoworlds\nself.pixtocams\nself.distortion_params"]
    
    K --> M["Dataset Instance"]
    L --> M
```

Sources: [internal/datasets.py:43-52](), [internal/datasets.py:368-384]()

### Dataset Initialization

When a `Dataset` instance is created:

1. The base class initializes common attributes and parameters
2. The specific dataset implementation's `_load_renderings()` method loads the data
3. Camera rays are generated based on the loaded parameters
4. A background thread is started to prefetch data batches

The instance then provides an iterator interface to access batches of data during training or testing.

Sources: [internal/datasets.py:246-362]()

### Thread-based Prefetching

The `Dataset` class uses a thread-based approach to prefetch data batches, which helps hide I/O and processing latency:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant Dataset as "Dataset Thread"
    participant Queue as "Queue (size=3)"
    
    Dataset->>Queue: Put initial batch
    
    loop Training
        Training->>Queue: Get batch
        Dataset->>Queue: Put next batch
        
        Training->>Training: Process batch
    end
```

Sources: [internal/datasets.py:246-262](), [internal/datasets.py:359-361]()

## Ray Generation

A critical part of the dataset pipeline is converting 2D pixel coordinates to 3D rays for volume rendering.

### Ray Casting

The `_make_ray_batch` method handles the conversion from pixel coordinates to rays:

```mermaid
flowchart LR
    A["Pixel Coordinates\n(x, y)"] --> B["camera_utils.cast_ray_batch()"]
    C["Camera Parameters\n(pixtocams, camtoworlds,\ndistortion_params)"] --> B
    B --> D["Ray Origins\nand Directions"]
    D --> E["utils.Rays Object"]
```

Sources: [internal/datasets.py:386-449]()

### Batch Creation

For training, random patches of pixels are sampled from random images to create diverse batches:

```mermaid
flowchart TD
    A["_next_train()"] --> B["Random Camera Index Selection"]
    A --> C["Random Pixel Patch Selection"]
    B --> D["_make_ray_batch()"]
    C --> D
    D --> E["Training Batch\n(utils.Batch)"]
```

For testing or rendering, rays are generated for an entire image:

```mermaid
flowchart TD
    A["_next_test()"] --> B["Select next camera"]
    B --> C["generate_ray_batch(cam_idx)"]
    C --> D["Cast rays for all pixels"]
    D --> E["Test Batch\n(utils.Batch)"]
```

Sources: [internal/datasets.py:451-504]()

## Dataset-specific Loading Implementation

Each dataset type implements the `_load_renderings` method differently based on its data format. Here's a comparison of key differences:

| Dataset Type | Image Source | Camera Parameter Source | Special Features |
|--------------|--------------|-------------------------|-----------------|
| Blender      | PNG/TIFF files | `transforms_*.json` | Alpha channel handling |
| LLFF         | Image directory | COLMAP/poses_bounds.npy | Forward-facing scenes, exposure values |
| TanksAndTemplesNerfPP | RGB directory | Pose/intrinsics files | - |
| TanksAndTemplesFVS | Dense directory | Ks, Rs, ts files | Coordinate system conversion |
| DTU          | Image directory | Projection matrix files | Camera decomposition |

Sources: [internal/datasets.py:507-912]()

## Camera Models and Parameters

MultiNeRF supports various camera models through the `NeRFSceneManager` class, which extends PyCOLMAP's scene manager.

```mermaid
flowchart TD
    A["NeRFSceneManager.process()"] --> B["Load Cameras & Images"]
    B --> C["Extract Intrinsics\n(fx, fy, cx, cy)"]
    B --> D["Extract Extrinsics\n(rotation, translation)"]
    C --> E["Calculate pixtocam Matrix"]
    D --> F["Calculate camtoworld Matrix"]
    E --> G["Camera Parameters"]
    F --> G
```

The system handles various distortion models:
- Perspective (no distortion)
- Simple Radial (k1)
- Radial (k1, k2)
- OpenCV (k1, k2, p1, p2)
- OpenCV Fisheye (k1, k2, k3, k4)

Sources: [internal/datasets.py:55-149]()

## Summary

The dataset loading pipeline in MultiNeRF handles the complex process of preparing data for NeRF training and rendering. It provides:

1. Efficient data loading with thread-based prefetching
2. Support for multiple dataset formats with a unified interface
3. Camera model handling through COLMAP integration
4. Ray generation for training batches and testing images
5. Flexible batch creation strategies for different training scenarios

This modular design allows MultiNeRF to work with a variety of datasets while maintaining a consistent interface for the training system.

Sources: [internal/datasets.py:15-912](), [scripts/local_colmap_and_resize.sh:1-93]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/360.gin](configs/360.gin)
- [internal/train_utils.py](internal/train_utils.py)

</details>



This document details the Neural Radiance Field (NeRF) model architecture used in MultiNeRF. It covers the hierarchical structure of the model, how it processes ray inputs, and the key components that enable high-quality novel view synthesis. For information about training the model, see [Training System](#3.3), and for specifics about ray sampling and volume rendering techniques, see [Ray Sampling and Volume Rendering](#3.2.2).

## Overview of MultiNeRF Model Design

The MultiNeRF architecture combines approaches from multiple NeRF variants (Mip-NeRF 360, Ref-NeRF, and RawNeRF) into a unified framework. It employs a hierarchical sampling strategy with two primary components:

1. **Proposal Network (PropMLP)**: Generates coarse density estimates to identify regions of interest
2. **NeRF Network (NerfMLP)**: Processes samples in regions of interest to predict detailed density and color values

These components work together to efficiently allocate computational resources where they matter most, enabling high-quality rendering while managing computational complexity.

```mermaid
flowchart TD
    subgraph "MultiNeRF Model Architecture"
        A["Input Rays"] --> B["Proposal Network (PropMLP)"]
        B --> C["Density Proposals"]
        C --> D["Importance Sampling"]
        D --> E["NeRF Network (NerfMLP)"]
        E --> F["Density & RGB Predictions"]
        F --> G["Volume Rendering"]
        G --> H["Final RGB Output"]
    end
```

Sources: [internal/train_utils.py:217-347](), [configs/360.gin:6-18]()

## Hierarchical Model Structure

The MultiNeRF model implements a hierarchical structure consisting of multiple processing levels. Each level refines the sampling of the 3D scene, allowing the model to concentrate computation on areas that contribute most to the final rendered image.

```mermaid
graph TD
    subgraph "Model Construction"
        A["construct_model()"] --> B["Model class"]
        B --> C["PropMLP"]
        B --> D["NerfMLP"]
    end
    
    subgraph "Ray Processing Pipeline"
        E["Ray Input"] --> F["PropMLP Sampling"]
        F --> G["PropMLP Density Estimation"]
        G --> H["Importance Sampling"]
        H --> I["NerfMLP Processing"]
        I --> J1["Density Prediction"]
        I --> J2["Color Prediction"]
        J1 --> K["Volume Rendering"]
        J2 --> K
        K --> L["Rendered Output"]
    end
```

Sources: [internal/train_utils.py:411-414]()

## Key Model Components

### PropMLP (Proposal Network)

The Proposal Network is a lightweight MLP that processes input rays and produces initial density estimates. It focuses on identifying regions in space where objects are likely to exist, allowing the system to allocate more samples to these important regions.

Key characteristics of PropMLP:
- Processes coordinate inputs after applying coordinate warping (typically coordinate contraction)
- Uses a relatively shallow network (default: 4 layers with 256 units per layer)
- Outputs only density predictions (RGB prediction is disabled)
- Can be configured to disable density normal calculations for efficiency

```mermaid
classDiagram
    class PropMLP {
        +warp_fn: function
        +net_depth: int
        +net_width: int
        +disable_density_normals: bool
        +disable_rgb: bool
        +process(points): density
    }
```

Sources: [configs/360.gin:8-13]()

### NerfMLP (Main NeRF Network)

The NerfMLP is the primary network responsible for high-quality scene representation. It processes the samples identified by the proposal network to produce detailed density and color information for rendering.

Key characteristics of NerfMLP:
- Deeper and wider network than PropMLP (default: 8 layers with 1024 units per layer)
- Processes samples with importance sampling based on PropMLP's output
- Outputs both density and RGB color values
- Can optionally output additional information like surface normals

```mermaid
classDiagram
    class NerfMLP {
        +warp_fn: function
        +net_depth: int
        +net_width: int
        +disable_density_normals: bool
        +process(points, viewdirs): (density, rgb)
    }
```

Sources: [configs/360.gin:15-18]()

## Coordinate Systems and Space Warping

A critical aspect of MultiNeRF's architecture is its handling of coordinate systems, particularly for unbounded scenes. The model applies coordinate warping functions to map the unbounded 3D space into a bounded representation that neural networks can process more effectively.

Key space warping concepts:
- **Coordinate Contraction**: Maps unbounded 3D space to a bounded volume
- Applied to both PropMLP and NerfMLP inputs
- Implemented through the `coord.contract` function specified in configurations

```mermaid
flowchart LR
    A["Unbounded 3D Space"] --> B["coord.contract()"]
    B --> C["Bounded Representation"]
    C --> D["Neural Network Processing"]
```

Sources: [configs/360.gin:9](), [configs/360.gin:15]()

## Volume Rendering Process

The MultiNeRF architecture integrates density and color predictions from the network into final rendered images through volume rendering:

1. For each ray, samples are taken along its path
2. PropMLP provides initial density estimates
3. Importance sampling focuses computation on relevant regions
4. NerfMLP predicts refined density and color values
5. Volume rendering integrates these values to produce the final pixel color

For bounded scenes, the model can be configured with an opaque background (`Model.opaque_background = True`), which improves rendering quality for 360° scenes.

```mermaid
sequenceDiagram
    participant Ray
    participant PropMLP
    participant Sampler
    participant NerfMLP
    participant Renderer
    
    Ray->>PropMLP: Sample points along ray
    PropMLP->>Sampler: Provide density estimates
    Sampler->>NerfMLP: Generate importance-weighted samples
    NerfMLP->>Renderer: Output density & color
    Renderer->>Ray: Integrate to final pixel color
```

Sources: [configs/360.gin:7]()

## Model Creation and Initialization

The model is constructed using the `construct_model` function, which creates and initializes the PropMLP and NerfMLP networks based on configuration parameters. The model creation process includes:

1. Generating dummy rays for initialization
2. Creating the model structure with PropMLP and NerfMLP components
3. Initializing model parameters with random values
4. Setting up the rendering pipeline

```mermaid
flowchart TB
    A["setup_model()"] --> B["dummy_rays()"]
    B --> C["construct_model()"]
    C --> D1["Create PropMLP"]
    C --> D2["Create NerfMLP"]
    D1 --> E["Initialize Model Parameters"]
    D2 --> E
    E --> F["Return Model + Variables"]
```

Sources: [internal/train_utils.py:399-419]()

## Model Configuration Options

The model architecture is highly configurable through Gin configuration files. Key configuration options include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `Model.raydist_fn` | Function for ray distance calculations | `jnp.reciprocal` |
| `Model.opaque_background` | Whether to use opaque background for bounded scenes | `True` |
| `PropMLP.warp_fn` | Coordinate warping function for PropMLP | `coord.contract` |
| `PropMLP.net_depth` | Number of hidden layers in PropMLP | `4` |
| `PropMLP.net_width` | Width of hidden layers in PropMLP | `256` |
| `NerfMLP.net_depth` | Number of hidden layers in NerfMLP | `8` |
| `NerfMLP.net_width` | Width of hidden layers in NerfMLP | `1024` |

Sources: [configs/360.gin:1-18]()

## Integration with Training and Rendering

The model architecture is integrated with the training and rendering systems through specialized functions that handle forward passes, gradient computation, and visualization:

1. During training, the model is applied to ray batches to generate renderings and compute losses
2. For inference, the model renders full images by processing all rays in the image

The functions `create_train_step` and `create_render_fn` in [internal/train_utils.py]() handle these integration points, connecting the model architecture to the rest of the MultiNeRF system.

Sources: [internal/train_utils.py:221-346](), [internal/train_utils.py:377-396]()

---

# Page: PropMLP and NerfMLP

# PropMLP and NerfMLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/360.gin](configs/360.gin)
- [configs/blender_256.gin](configs/blender_256.gin)
- [internal/train_utils.py](internal/train_utils.py)

</details>



## Purpose and Overview

This document provides a technical deep-dive into the two main Multi-Layer Perceptrons (MLPs) that form the backbone of the neural radiance field (NeRF) model in MultiNeRF: the PropMLP and NerfMLP. These networks work together in a hierarchical sampling architecture to efficiently render novel views from trained neural representations.

PropMLP serves as the proposal network for coarse density estimation, while NerfMLP handles the fine-grained color and density prediction. Understanding these components is essential for comprehending the overall model architecture discussed in [Model Architecture](#3.2).

## Two-Stage Architecture Overview

The MultiNeRF model uses a hierarchical two-stage approach to efficiently render 3D scenes:

```mermaid
flowchart TD
    subgraph "Stage 1: Coarse Sampling"
        A["Ray Input"] --> B["Initial Point Sampling"]
        B --> C["PropMLP"]
        C --> D["Density Proposals"]
    end
    
    subgraph "Stage 2: Fine Sampling"
        D --> E["Importance Sampling"]
        E --> F["NerfMLP"]
        F --> G1["Density"] & G2["RGB Color"]
        G1 & G2 --> H["Volume Rendering"]
    end
    
    H --> I["Final Rendered Output"]
```

Sources: [internal/train_utils.py:272-280](). [configs/blender_256.gin:9-12]().

## PropMLP: The Proposal Network

PropMLP is a lightweight MLP that provides coarse density estimation to determine where along a ray the model should focus computation. Its primary role is to identify regions in space that are likely to contain visible content.

### Architecture and Properties

```mermaid
classDiagram
    class PropMLP {
        +net_depth: int
        +net_width: int
        +warp_fn: function
        +max_deg_point: int
        +basis_shape: string
        +basis_subdivisions: int
        +disable_rgb: bool
        +disable_density_normals: bool
        +forward(positions) output
    }
    
    PropMLP --> "Output" : produces
    
    class "Output" {
        +density: float[]
        +normals~optional~: vector[]
    }
```

Sources: [configs/360.gin:9-13](). [configs/blender_256.gin:13-18]().

### Key Characteristics

- **Lightweight Design**: Typically configured with a shallower network depth (usually 4) and narrower width (256 neurons) compared to NerfMLP
- **Density-Focused**: Usually has RGB output disabled (`disable_rgb = True`) as it only needs to predict density
- **Spatial Optimization**: Often uses coordinate warping functions (like `coord.contract`) to better handle unbounded scenes
- **Configurable Sampling**: Determines where the follow-up fine sampling stage should focus

### Typical Configuration

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| net_depth | 4 | Number of hidden layers |
| net_width | 256 | Neurons per hidden layer |
| disable_rgb | True | Disables color output (only density needed) |
| warp_fn | coord.contract | Coordinate transformation for unbounded scenes |
| max_deg_point | 16 | Maximum degree for positional encoding |

Sources: [configs/360.gin:9-13](). [configs/blender_256.gin:13-18]().

## NerfMLP: The Fine Detail Network

NerfMLP is a more comprehensive MLP that handles the detailed rendering of both density and color. It operates on a more focused set of sample points determined by the PropMLP output.

### Architecture and Properties

```mermaid
classDiagram
    class NerfMLP {
        +net_depth: int
        +net_width: int
        +warp_fn: function
        +max_deg_point: int
        +basis_shape: string
        +basis_subdivisions: int
        +disable_density_normals: bool
        +forward(positions, viewdirs) output
    }
    
    NerfMLP --> "Output" : produces
    
    class "Output" {
        +density: float[]
        +rgb: float[3][]
        +normals~optional~: vector[]
        +normals_pred~optional~: vector[]
    }
```

Sources: [configs/360.gin:15-18](). [configs/blender_256.gin:20-24]().

### Key Characteristics

- **Complex Architecture**: Deeper network (typically 8 layers) and wider (up to 1024 neurons per layer)
- **View-Dependent Effects**: Incorporates viewing direction to model view-dependent appearance effects
- **Complete Rendering**: Produces both density and RGB color output
- **Optional Normal Prediction**: Can generate surface normals for additional supervision or rendering effects

### Typical Configuration

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| net_depth | 8 | Number of hidden layers |
| net_width | 256-1024 | Neurons per hidden layer |
| disable_density_normals | True/False | Controls normal computation from density |
| warp_fn | coord.contract | Coordinate transformation for unbounded scenes |
| max_deg_point | 16 | Maximum degree for positional encoding |

Sources: [configs/360.gin:15-18](). [configs/blender_256.gin:20-24]().

## Interaction Between PropMLP and NerfMLP

The two networks operate in sequence during both training and inference:

```mermaid
sequenceDiagram
    participant Ray as "Ray Input"
    participant Sampler1 as "Initial Sampler"
    participant PropMLP as "PropMLP"
    participant Sampler2 as "Importance Sampler"
    participant NerfMLP as "NerfMLP"
    participant Renderer as "Volume Renderer"
    
    Ray->>Sampler1: Ray origin and direction
    Sampler1->>PropMLP: Sample points along ray
    PropMLP->>Sampler2: Density predictions
    Sampler2->>NerfMLP: Focused sample points
    NerfMLP->>Renderer: Density and RGB values
    Renderer->>Ray: Final pixel color
    
    Note over PropMLP,Sampler2: Interlevel loss connects these outputs
```

Sources: [internal/train_utils.py:139-150]().

### Data Flow and Optimization

1. **Initial Sampling**: Coarse samples are generated along each ray
2. **PropMLP Evaluation**: PropMLP predicts density at these sample points
3. **Importance Sampling**: Based on PropMLP's output, a new set of samples is generated focusing on high-density regions
4. **NerfMLP Evaluation**: NerfMLP predicts both density and color at these refined sample points
5. **Volume Rendering**: The outputs are combined via volume rendering to produce the final pixel color

### Training Connection: Interlevel Loss

A special "interlevel loss" connects the outputs of both MLPs during training, ensuring consistency between the coarse and fine representations:

```python
def interlevel_loss(ray_history, config):
  """Computes the interlevel loss defined in mip-NeRF 360."""
  # Stop the gradient from the interlevel loss onto the NeRF MLP.
  last_ray_results = ray_history[-1]  # NerfMLP results
  c = jax.lax.stop_gradient(last_ray_results['sdist'])
  w = jax.lax.stop_gradient(last_ray_results['weights'])
  loss_interlevel = 0.
  for ray_results in ray_history[:-1]:  # PropMLP results
    cp = ray_results['sdist']
    wp = ray_results['weights']
    loss_interlevel += jnp.mean(stepfun.lossfun_outer(c, w, cp, wp))
  return config.interlevel_loss_mult * loss_interlevel
```

Sources: [internal/train_utils.py:139-150]().

## Usage in Model Training

During training, both MLPs are optimized together through a combination of loss functions:

```mermaid
flowchart TD
    A["Input Batch"] --> B["Ray Generation"]
    B --> C["Model Forward Pass"]
    C --> D["PropMLP Output"] & E["NerfMLP Output"]
    
    D & E --> F1["Data Loss"]
    D & E --> F2["Interlevel Loss"]
    D & E --> F3["Distortion Loss"]
    D & E --> F4["Orientation Loss"]
    D & E --> F5["Normal Loss"]
    
    F1 & F2 & F3 & F4 & F5 --> G["Total Loss"]
    G --> H["Gradient Computation"]
    H --> I["Parameter Updates"]
```

Sources: [internal/train_utils.py:242-314]().

### Loss Function Components

1. **Data Loss**: Measures the difference between rendered and ground truth pixels
2. **Interlevel Loss**: Ensures consistency between PropMLP and NerfMLP outputs
3. **Distortion Loss**: Regularizes the spacing of samples to avoid clustering
4. **Orientation Loss** (optional): Ensures normals face toward the camera
5. **Predicted Normal Loss** (optional): Aligns predicted normals with geometric normals

Sources: [internal/train_utils.py:139-197]().

## Configuration and Tuning

The behavior and performance of PropMLP and NerfMLP can be fine-tuned through configuration parameters:

### Common Configuration Patterns

| Scene Type | PropMLP Settings | NerfMLP Settings | Notes |
|------------|------------------|------------------|-------|
| Bounded (Blender) | Shallow (4×256), No RGB | Medium (8×256) | For contained scenes with controlled lighting |
| Unbounded (360°) | Shallow (4×256), No RGB, Coordinate contraction | Deep (8×1024), Coordinate contraction | For real-world, unbounded scenes |

Sources: [configs/360.gin:9-18](). [configs/blender_256.gin:13-24]().

### Performance Considerations

- **PropMLP Size**: Increasing the size of PropMLP can improve the accuracy of density proposals but with diminishing returns
- **NerfMLP Size**: The size of NerfMLP has a direct impact on the quality of rendered outputs but also increases memory usage and training time
- **Sampling Counts**: The number of samples for each network (`num_prop_samples` and `num_nerf_samples`) affects both quality and performance

Sources: [configs/blender_256.gin:9-12]().

## Conclusion

PropMLP and NerfMLP work together as a hierarchical system to efficiently model and render 3D scenes. The two-stage approach allows MultiNeRF to focus computational resources on the most relevant parts of the scene, resulting in higher quality renderings with reasonable computational requirements.

Understanding how these two networks interact is essential for effectively configuring, training, and debugging MultiNeRF models, as well as for extending the system with custom functionality.

---

# Page: Ray Sampling and Volume Rendering

# Ray Sampling and Volume Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/train_utils.py](internal/train_utils.py)
- [tests/stepfun_test.py](tests/stepfun_test.py)

</details>



This page documents how ray sampling and volume rendering are implemented in the MultiNeRF codebase. These processes are central to the NeRF rendering pipeline, transforming 3D point predictions into rendered 2D images. For information about the MLPs that predict densities and colors at these sample points, see [PropMLP and NerfMLP](#3.2.1).

## 1. Overview

Ray sampling refers to the process of selecting points along rays cast from a camera, while volume rendering is the technique used to accumulate density and color predictions along these rays into final pixel values. MultiNeRF implements a hierarchical sampling approach with two stages:

1. **Coarse sampling**: Generate initial sample points and density proposals
2. **Fine sampling**: Use importance sampling to focus computation where content is likely present

```mermaid
flowchart LR
    A["Ray Casting"] --> B["Coarse Sampling"]
    B --> C["PropMLP"]
    C --> D["Density Proposals"]
    D --> E["Importance Sampling"]
    E --> F["Fine Sampling"]
    F --> G["NerfMLP"]
    G --> H["Density & Color Predictions"]
    H --> I["Volume Rendering"]
    I --> J["Rendered Pixel"]
```

Sources: [internal/train_utils.py:272-280](internal/train_utils.py:272-280)

## 2. Ray Sampling

### 2.1 Hierarchical Sampling Approach

MultiNeRF uses a two-stage hierarchical sampling strategy to efficiently allocate computation:

```mermaid
flowchart TD
    subgraph "Coarse Sampling Stage"
        A["Input Ray"] --> B["Uniform or Stratified Sampling"]
        B --> C["PropMLP"]
        C --> D["Density Weights"]
    end

    subgraph "Fine Sampling Stage"
        D --> E["Importance Sampling"]
        E --> F["Combined Sample Points"]
        F --> G["NerfMLP"]
    end

    style A fill:white,stroke:black
    style G fill:white,stroke:black
```

This hierarchical approach first identifies regions of interest along each ray, then focuses additional samples in those regions.

Sources: [internal/train_utils.py:139-150](internal/train_utils.py:139-150)

### 2.2 Sample Point Generation

Sample points along each ray are represented using:
- Sample positions (distances along the ray)
- Weights (importance of each sample) 

The `stepfun` module provides core functionality for manipulating these sample distributions:

```mermaid
classDiagram
    class Ray {
        origin
        direction
        viewdirs
    }
    
    class SamplePoints {
        t: distances along ray
        weights: importance of points
    }
    
    class StepFunction {
        sample(): Generate points
        resample(): Refine sampling
        importance_sampling()
    }
    
    Ray --> SamplePoints: "generates"
    StepFunction --> SamplePoints: "manipulates"
```

Sources: [tests/stepfun_test.py:201-225](tests/stepfun_test.py:201-225), [tests/stepfun_test.py:302-409](tests/stepfun_test.py:302-409)

### 2.3 Importance Sampling

After the PropMLP generates initial density predictions, importance sampling redistributes samples to focus on regions with high expected content. This is implemented through the `sample` and `sample_intervals` functions in the `stepfun` module:

```mermaid
flowchart LR
    A["Initial Samples"] --> B["Compute Weights"]
    B --> C["Build CDF"]
    C --> D["Inverse Transform Sampling"]
    D --> E["New Sample Points"]

    style A fill:white,stroke:black
    style E fill:white,stroke:black
```

The `sample` function in `stepfun` can generate samples using both deterministic and randomized approaches, with options for single or multiple jitter patterns.

Sources: [tests/stepfun_test.py:388-409](tests/stepfun_test.py:388-409), [tests/stepfun_test.py:442-473](tests/stepfun_test.py:442-473)

## 3. Volume Rendering

### 3.1 Rendering Equation

Volume rendering in MultiNeRF follows the classical volume rendering equation. For each ray, the rendered color is computed as a weighted sum of colors along the ray, where weights are determined by density values.

Mathematically:

```
Color(r) = ∑_i w_i × c_i
```

Where:
- `r` is the ray
- `w_i` is the weight for sample i (derived from density)
- `c_i` is the color at sample i

The weights `w_i` are computed using the formula:

```
w_i = T_i × (1 - exp(-σ_i × δ_i))
T_i = exp(-∑_{j<i} σ_j × δ_j)
```

Where:
- `σ_i` is the density at sample i
- `δ_i` is the distance between adjacent samples
- `T_i` is the accumulated transmittance

Sources: [internal/train_utils.py:272-280](internal/train_utils.py:272-280)

### 3.2 Alpha Compositing Implementation

The implementation uses alpha compositing to accumulate colors and densities along each ray:

```mermaid
flowchart TD
    A["Sample points with\ncolor and density"] --> B["Convert density to alpha"]
    B --> C["Compute transmittance"]
    C --> D["Calculate weights"]
    D --> E["Weighted sum of colors"]
    E --> F["Final pixel color"]
    
    style A fill:white,stroke:black
    style F fill:white,stroke:black
```

This rendering process is applied to each ray to produce the final rendered image.

Sources: [internal/train_utils.py:153-159](internal/train_utils.py:153-159)

## 4. Integration with Training

The ray sampling and volume rendering systems are tightly integrated with the training process. Several specialized loss functions ensure optimal sampling and rendering:

### 4.1 Interlevel Loss

The interlevel loss ensures consistency between the coarse and fine sampling levels:

```python
def interlevel_loss(ray_history, config):
  last_ray_results = ray_history[-1]
  c = jax.lax.stop_gradient(last_ray_results['sdist'])
  w = jax.lax.stop_gradient(last_ray_results['weights'])
  loss_interlevel = 0.
  for ray_results in ray_history[:-1]:
    cp = ray_results['sdist']
    wp = ray_results['weights']
    loss_interlevel += jnp.mean(stepfun.lossfun_outer(c, w, cp, wp))
  return config.interlevel_loss_mult * loss_interlevel
```

This loss encourages the coarse sampling level to focus on the same regions as the fine sampling level.

Sources: [internal/train_utils.py:139-150](internal/train_utils.py:139-150)

### 4.2 Distortion Loss

The distortion loss, a key contribution from mip-NeRF 360, improves sampling quality by penalizing non-uniform sample distributions:

```python
def distortion_loss(ray_history, config):
  last_ray_results = ray_history[-1]
  c = last_ray_results['sdist']
  w = last_ray_results['weights']
  loss = jnp.mean(stepfun.lossfun_distortion(c, w))
  return config.distortion_loss_mult * loss
```

This encourages more uniform sampling and reduces rendering artifacts.

Sources: [internal/train_utils.py:153-159](internal/train_utils.py:153-159), [tests/stepfun_test.py:201-225](tests/stepfun_test.py:201-225)

## 5. Ray Sample Manipulation

The `stepfun` module provides various utilities for manipulating ray samples, which are essential for the sampling and rendering operations:

### 5.1 Key Functions

| Function | Purpose |
|----------|---------|
| `sample` | Generate sample points from a given distribution |
| `resample` | Redistribute sample points along an interval |
| `searchsorted` | Find indices in a sorted array for query points |
| `query` | Evaluate a step function at arbitrary positions |
| `lossfun_distortion` | Compute distortion loss for regularization |
| `inner_outer` | Compute inner and outer measures between histograms |
| `weighted_percentile` | Calculate weighted percentiles of a distribution |

Sources: [tests/stepfun_test.py:54-147](tests/stepfun_test.py:54-147), [tests/stepfun_test.py:740-789](tests/stepfun_test.py:740-789)

### 5.2 Sample Efficiency Optimizations

MultiNeRF includes several optimizations to make ray sampling and volume rendering efficient:

```mermaid
flowchart LR
    A["Raw Sampled Points"] --> B["Sample Batching"]
    B --> C["GPU-accelerated Resampling"]
    C --> D["Importance Weights"]
    D --> E["Efficient Rendering"]

    style A fill:white,stroke:black
    style E fill:white,stroke:black
```

The code includes special handling for GPU and TPU processing with the `use_gpu_resampling` option.

Sources: [tests/stepfun_test.py:415-438](tests/stepfun_test.py:415-438)

## 6. Practical Considerations

### 6.1 Quality vs. Speed Tradeoffs

The number of sample points directly affects both rendering quality and computation time:

| Parameter | Effect on Quality | Effect on Speed |
|-----------|------------------|----------------|
| Number of coarse samples | Medium impact | Linear slowdown |
| Number of fine samples | High impact | Linear slowdown |
| Using randomized sampling | Reduces banding | Minimal impact |
| Single vs. multiple jitter | Affects noise pattern | Minimal impact |

Sources: [tests/stepfun_test.py:302-409](tests/stepfun_test.py:302-409)

### 6.2 Troubleshooting Rendering Issues

Common issues with ray sampling and volume rendering include:

1. **Floaters**: Isolated points in empty space, often fixed by adjusting distortion loss
2. **Missing thin structures**: May require more sample points
3. **Banding artifacts**: Can be reduced by using randomized sampling
4. **Blurry results**: May indicate insufficient sample resolution in important regions

These can typically be addressed by tuning sampling parameters and loss weights.

Sources: [internal/train_utils.py:153-159](internal/train_utils.py:153-159)

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/train_utils.py](internal/train_utils.py)
- [train.py](train.py)

</details>



This document describes the training system of MultiNeRF, which provides a robust and efficient pipeline for training Neural Radiance Field (NeRF) models. The training system handles the optimization process, loss computation, and evaluation during training. For information about the models being trained, see [Model Architecture](#3.2), and for details about rendering, see [Rendering System](#3.4).

## Overview

The MultiNeRF training system orchestrates the end-to-end training process, from dataset loading to model optimization and periodic evaluation. It implements various loss functions and optimization techniques to ensure stable and efficient training of NeRF models.

```mermaid
flowchart TD
    A["train.py (Entry Point)"] --> B["setup_model"]
    B --> C["construct_model"]
    B --> D["create_optimizer"]
    B --> E["create_train_step"]
    B --> F["create_render_fn"]
    
    A -->|"Training Loop"| G["Dataset Iteration"]
    G --> H["Compute Train Step"]
    H --> I["Update Model"]
    I --> J["Log Metrics"]
    I -->|"Periodically"| K["Evaluate on Test Set"]
    I -->|"Periodically"| L["Save Checkpoint"]
    
    E --> M["Loss Computation"]
    M --> N["Data Loss"]
    M --> O["Interlevel Loss"]
    M --> P["Distortion Loss"]
    M --> Q["Orientation Loss"]
    M --> R["Predicted Normal Loss"]
```

Sources: [train.py:15-288](), [internal/train_utils.py:15-221]()

## Training System Components

The training system consists of several key components that work together to train NeRF models effectively:

```mermaid
classDiagram
    class TrainEntry {
        +main()
        +load_config()
        +load_dataset()
        +training_loop()
    }
    
    class TrainUtils {
        +setup_model()
        +create_optimizer()
        +create_train_step()
        +create_render_fn()
        +compute_data_loss()
        +interlevel_loss()
        +distortion_loss()
        +orientation_loss()
        +predicted_normal_loss()
        +clip_gradients()
    }
    
    class TrainState {
        +params
        +apply_gradients()
        +optimizer
    }
    
    class Optimizer {
        +learning_rate_fn
        +adam_params
    }
    
    TrainEntry --> TrainUtils: uses
    TrainUtils --> TrainState: creates
    TrainUtils --> Optimizer: creates
    TrainState --> Optimizer: contains
```

Sources: [internal/train_utils.py:221-419](), [train.py:44-137]()

### Model and Optimizer Setup

The training system begins by setting up the model and optimizer using the `setup_model` function, which creates five key components:

1. The NeRF model
2. The training state (containing parameters and optimizer)
3. The evaluation rendering function
4. The train step function
5. The learning rate function

```mermaid
flowchart LR
    A["setup_model"] --> B["model"]
    A --> C["state (TrainState)"]
    A --> D["render_eval_pfn"]
    A --> E["train_pstep"]
    A --> F["lr_fn"]
    
    G["construct_model"] --> B
    H["create_optimizer"] --> C
    H --> F
    I["create_render_fn"] --> D
    J["create_train_step"] --> E
```

Sources: [internal/train_utils.py:399-419](), [train.py:66-68]()

#### Optimizer Configuration

The optimizer is created with the `create_optimizer` function, which configures an Adam optimizer with a learning rate schedule:

| Parameter | Description |
|-----------|-------------|
| `adam_beta1` | First moment decay parameter for Adam |
| `adam_beta2` | Second moment decay parameter for Adam |
| `adam_eps` | Small constant for numerical stability |
| `lr_init` | Initial learning rate |
| `lr_final` | Final learning rate after decay |
| `lr_delay_steps` | Number of steps for the learning rate delay phase |
| `lr_delay_mult` | Multiplier for the learning rate during delay phase |
| `max_steps` | Total number of training steps |

Sources: [internal/train_utils.py:349-374]()

### Training Step

The training step is created with `create_train_step` and forms the core of the training process. It defines how each optimization step is performed:

```mermaid
flowchart TD
    A["train_step"] --> B["forward_pass"]
    B --> C["renderings, ray_history"]
    C --> D["compute_losses"]
    
    D --> E["data_loss"]
    D --> F["interlevel_loss"]
    D --> G["distortion_loss"]
    D --> H["orientation_loss"]
    D --> I["predicted_normal_loss"]
    D --> J["weight_decay"]
    
    K["loss_grad_fn"] --> L["compute_gradients"]
    L --> M["pmean (sync across devices)"]
    M --> N["clip_gradients"]
    N --> O["apply_gradients"]
    
    D --> K
```

Sources: [internal/train_utils.py:221-346](), [train.py:119-127]()

The training step function:
1. Takes the current model state, batch of data, and training parameters
2. Performs a forward pass through the model
3. Computes various losses
4. Calculates gradients with respect to model parameters
5. Clips gradients to prevent explosive updates
6. Applies gradients to update model parameters
7. Returns the updated state and statistics

### Loss Functions

The training system implements several loss functions that guide the optimization of the NeRF model:

#### Data Loss

The data loss measures the difference between rendered and ground truth RGB values, with support for different loss types:

| Loss Type | Description |
|-----------|-------------|
| `mse` | Mean squared error (L2) loss |
| `charb` | Charbonnier loss, a smooth approximation of L1 |
| `rawnerf` | Loss designed for raw image data with tonemapping gradients |
| `robustnerf` | Loss with masking for handling outliers |

Sources: [internal/train_utils.py:72-136]()

#### Geometric Regularization Losses

Several additional losses enforce desirable geometric properties in the NeRF model:

1. **Interlevel Loss**: Ensures consistency between different sampling levels of the hierarchical model.
   
   ```python
   def interlevel_loss(ray_history, config):
     # Stop the gradient from the interlevel loss onto the NeRF MLP.
     last_ray_results = ray_history[-1]
     c = jax.lax.stop_gradient(last_ray_results['sdist'])
     w = jax.lax.stop_gradient(last_ray_results['weights'])
     loss_interlevel = 0.
     for ray_results in ray_history[:-1]:
       cp = ray_results['sdist']
       wp = ray_results['weights']
       loss_interlevel += jnp.mean(stepfun.lossfun_outer(c, w, cp, wp))
     return config.interlevel_loss_mult * loss_interlevel
   ```

2. **Distortion Loss**: Regularizes the distribution of samples along rays to avoid clustering.

3. **Orientation Loss**: Ensures surface normals are oriented correctly with respect to view directions.

4. **Predicted Normal Loss**: Supervises predicted normals to match analytical normals derived from density gradients.

Sources: [internal/train_utils.py:139-197]()

### Gradient Handling

The `clip_gradients` function prevents unstable training by:
1. Clipping gradient values to a maximum absolute value
2. Scaling gradients if their norm exceeds a threshold

This helps maintain stable training across a variety of scenes and configuration settings.

Sources: [internal/train_utils.py:200-218]()

## Training Loop

The main training loop in `train.py` orchestrates the entire training process:

```mermaid
flowchart TD
    A["main()"] --> B["load_config()"]
    B --> C["load_dataset()"]
    C --> D["setup_model()"]
    
    D --> E["Training Loop"]
    E --> F["Get Batch"]
    F --> G["Calculate Learning Rate"]
    G --> H["Execute train_pstep"]
    H --> I["Update Statistics"]
    
    I -->|"print_every steps"| J["Log Statistics"]
    I -->|"checkpoint_every steps"| K["Save Checkpoint"]
    I -->|"train_render_every steps"| L["Evaluate on Test Set"]
    
    L --> M["Render Test Image"]
    M --> N["Compute Metrics"]
    N --> O["Visualize Results"]
    
    E --> P["Next Batch/Step"]
```

Sources: [train.py:44-288]()

Key aspects of the training loop:
1. Loads configuration and dataset
2. Sets up model, optimizer, and training functions
3. Restores from checkpoint if available
4. For each training step:
   - Computes the current learning rate
   - Executes the training step
   - Collects and logs statistics
   - Periodically saves checkpoints
   - Periodically evaluates on test data

### Evaluation During Training

The training system periodically evaluates the model on test data to monitor progress:

1. Renders a full image from the test set
2. Computes quality metrics (PSNR, SSIM, LPIPS)
3. Creates visualizations for qualitative assessment
4. Logs metrics and visualizations to TensorBoard

This evaluation process provides insights into how well the model generalizes to unseen viewpoints.

Sources: [train.py:226-282]()

## Statistics and Monitoring

The training system collects and logs comprehensive statistics during training:

| Statistic Type | Description |
|----------------|-------------|
| Loss values | Individual and total loss values |
| PSNR | Peak Signal-to-Noise Ratio of rendered images |
| Gradient norms | L2 norms of gradients for each model component |
| Gradient maxes | Maximum absolute values of gradients |
| Parameter update norms | L2 norms of parameter updates |
| Learning rate | Current learning rate value |
| Training speed | Steps per second and rays per second |

These statistics are logged to TensorBoard and printed to the console, allowing for monitoring of training progress and early detection of potential issues.

Sources: [train.py:142-214](), [internal/train_utils.py:323-338]()

## Parallelization Strategy

The training system uses JAX's parallel processing capabilities to distribute computation across devices:

```mermaid
flowchart LR
    A["train_pstep (Non-parallelized)"] --> B["jax.pmap"]
    B --> C["Device 0: train_step"]
    B --> D["Device 1: train_step"]
    B --> E["Device 2: train_step"]
    B --> F["..."]
    
    G["Batch"] --> H["Split across devices"]
    H --> C
    H --> D
    H --> E
    H --> F
    
    C --> I["Gradient 0"]
    D --> J["Gradient 1"]
    E --> K["Gradient 2"]
    F --> L["..."]
    
    I --> M["pmean (All-reduce)"]
    J --> M
    K --> M
    L --> M
    
    M --> N["Apply gradients"]
```

Sources: [internal/train_utils.py:341-346](), [train.py:87-101]()

Key parallelization features:
1. `jax.pmap` to parallelize the training step across devices
2. Batch data is split across devices
3. Gradients are synchronized with `pmean` (all-reduce)
4. Checkpoints are replicated and unreplicated as needed

This parallelization strategy enables efficient scaling to multiple GPUs or TPUs.

## Checkpointing and Restoration

The training system provides robust checkpointing capabilities:

1. Checkpoints are saved periodically during training (controlled by `checkpoint_every`)
2. Training can be resumed from the last checkpoint
3. Multiple checkpoints are kept (up to 100)

This allows for interruption and resumption of long training runs without losing progress.

Sources: [train.py:219-224](), [train.py:84-86]()

## Summary

The MultiNeRF training system provides a comprehensive framework for efficiently training NeRF models. It combines:

1. A flexible loss function system supporting various rendering objectives
2. Gradient handling for stable optimization
3. Efficient parallelization across multiple devices
4. Comprehensive logging and visualization
5. Robust checkpointing

These components work together to enable training of high-quality NeRF models for novel view synthesis.

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/train_utils.py](internal/train_utils.py)
- [train.py](train.py)

</details>



The Training Loop is the core system responsible for optimizing the NeRF model parameters in MultiNeRF. This page explains how the training process is implemented, including the training step function, loss computation, gradient handling, and parallel execution across devices. For information about the specific loss functions used, see [Loss Functions](#3.3.2).

## Overview

The training loop in MultiNeRF iteratively updates the model parameters to minimize the discrepancy between rendered and ground truth images. It processes batches of rays, computes losses, calculates gradients, and applies these gradients to update model parameters.

```mermaid
flowchart TD
    A["train.py:main"] --> B["Load Dataset & Setup Model"]
    B --> C["Initialize Training State"]
    C --> D["Training Loop"]
    D --> E["Get Batch of Rays"]
    E --> F["Compute Learning Rate & Training Progress"]
    F --> G["Execute Training Step (train_pstep)"]
    G --> H["Log Statistics & Visualizations"]
    H --> I["Save Checkpoint?"]
    I -- "Yes" --> J["Save Model Checkpoint"]
    I -- "No" --> K["Evaluate on Test Set?"]
    J --> K
    K -- "Yes" --> L["Render Test Image & Compute Metrics"]
    K -- "No" --> D
    L --> D
```

Sources: [train.py:44-288](), [internal/train_utils.py:221-246]()

## Training Step Function

The training step function (`train_step`) is the workhorse of the training process. It's created by `create_train_step` in `train_utils.py` and performs a single optimization step.

```mermaid
flowchart TD
    A["train_step"] --> B["Split RNG (Random Number Generator)"]
    B --> C["Define Loss Function"]
    C --> D["Compute Loss & Gradients"]
    D --> E["Parallel Mean (pmean) of Gradients"]
    E --> F["Track Gradient Statistics"]
    F --> G["Clip Gradients"]
    G --> H["Replace NaN Values"]
    H --> I["Apply Gradients to Update Parameters"]
    I --> J["Track Optimization Statistics"]
    J --> K["Return New State, Stats, RNG"]
```

Sources: [internal/train_utils.py:239-339]()

The training step function takes several inputs:
- `rng`: Random number generator
- `state`: Current training state (contains model parameters and optimizer state)
- `batch`: Mini-batch of training data
- `cameras`: Camera information
- `train_frac`: Training progress (between 0 and 1)
- `loss_threshold`: Threshold for outlier rejection (for RobustNeRF)

And returns:
- Updated training state
- Training statistics
- Updated random number generator

Sources: [internal/train_utils.py:239-246]()

## Loss Function

The loss function is defined within the training step and computes various loss terms based on the discrepancy between rendered and ground truth data.

```mermaid
flowchart TD
    A["loss_fn"] --> B["Prepare Rays"]
    B --> C["Apply Model to Rays"]
    C --> D["Compute Data Loss"]
    
    C --> E["Compute Additional Losses"]
    E --> E1["Interlevel Loss"]
    E --> E2["Distortion Loss"]
    E --> E3["Orientation Loss"]
    E --> E4["Predicted Normal Loss"]
    E --> E5["Weight Decay"]
    
    D --> F["Sum All Losses"]
    E1 --> F
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    
    F --> G["Return Total Loss & Statistics"]
```

Sources: [internal/train_utils.py:265-314]()

The key components of the loss function are:

1. **Data Loss**: Measures the discrepancy between rendered and ground truth RGB values using different metrics (MSE, Charbonnier, RawNeRF, or RobustNeRF)
2. **Interlevel Loss**: Encourages consistency between coarse and fine sampling levels
3. **Distortion Loss**: Penalizes highly varying sampling distributions to avoid artifacts
4. **Orientation Loss**: Encourages normal vectors to face toward the camera
5. **Predicted Normal Loss**: Ensures predicted normals align with gradients of the density field
6. **Weight Decay**: Regularizes model parameters to prevent overfitting

Sources: [internal/train_utils.py:72-136](), [internal/train_utils.py:139-197]()

## Gradient Handling

After computing the loss and gradients, the training step processes the gradients in several ways:

1. **Gradient Averaging**: Gradients are averaged across devices using `jax.lax.pmean`
2. **Gradient Statistics**: Statistics like norms and maximum values are computed
3. **Gradient Clipping**: Gradients are clipped based on value and norm to prevent training instability
4. **NaN Handling**: NaN values in gradients are replaced with zeros

```mermaid
flowchart LR
    A["Raw Gradients"] --> B["Average Across Devices"]
    B --> C["Compute Statistics"]
    C --> D["Clip by Value"]
    D --> E["Clip by Norm"]
    E --> F["Replace NaNs with Zeros"]
    F --> G["Apply to Parameters"]
```

Sources: [internal/train_utils.py:200-217](), [internal/train_utils.py:323-328]()

## Parallel Training

MultiNeRF leverages JAX's parallelization capabilities to efficiently distribute training across multiple devices:

```mermaid
flowchart TD
    A["create_train_step"] --> B["Define train_step Function"]
    B --> C["jax.pmap(train_step)"]
    C --> D["Parallelized Training Step"]
    
    E["train.py:main"] --> F["Replicate Initial State"]
    F --> G["Prefetch Data to Devices"]
    G --> H["Split RNG for Each Device"]
    H --> I["Execute Parallelized Train Step"]
```

Sources: [internal/train_utils.py:341-346](), [train.py:87-120]()

The `train_pstep` function is created by applying `jax.pmap` to the `train_step` function, which maps the computation across multiple devices. The input state, batch data, and random number generators are distributed across devices, and the results are gathered and aggregated.

## Logging and Checkpointing

The main training loop in `train.py` handles logging statistics and saving checkpoints:

1. **Statistics Tracking**: Training metrics are collected and periodically summarized
2. **TensorBoard Logging**: Statistics, histograms, and visualizations are logged to TensorBoard
3. **Progress Reporting**: Training progress is printed to the console
4. **Checkpointing**: Model state is periodically saved to disk
5. **Test Rendering**: The model is periodically evaluated on test images

Sources: [train.py:134-283]()

## Training Loop Entry Point

The entire training process starts from the `main` function in `train.py`. Here's how the training loop is initialized and executed:

```mermaid
flowchart TD
    A["train.py:main"] --> B["Load Configuration"]
    B --> C["Load Datasets"]
    C --> D["Setup Model Components"]
    D --> E["Restore Checkpoint (if available)"]
    E --> F["Replicate State Across Devices"]
    F --> G["Prefetch Dataset"]
    G --> H["Enter Training Loop"]
```

Sources: [train.py:44-110]()

## Key Functions and Their Relationships

| Function | Purpose | Location |
|----------|---------|----------|
| `setup_model` | Creates model, optimizer, and training functions | [internal/train_utils.py:399-419]() |
| `create_train_step` | Creates the parallelized training step function | [internal/train_utils.py:221-346]() |
| `create_optimizer` | Sets up the Adam optimizer with learning rate schedule | [internal/train_utils.py:349-374]() |
| `train_step` | Executes a single optimization step | [internal/train_utils.py:239-339]() |
| `compute_data_loss` | Computes loss between rendered and ground truth images | [internal/train_utils.py:72-136]() |
| `clip_gradients` | Clips gradients to prevent training instability | [internal/train_utils.py:200-217]() |

Sources: [internal/train_utils.py:15-419]()

## Training State Management

MultiNeRF uses Flax's `TrainState` to manage the model parameters and optimizer state. The training state is updated at each step and periodically saved to disk as checkpoints.

```mermaid
flowchart LR
    A["TrainState"] --> B["params (Model Parameters)"]
    A --> C["tx (Optimizer)"]
    A --> D["step (Current Step)"]
    A --> E["apply_gradients() Method"]
    
    F["Gradients"] --> E
    E --> G["Updated TrainState"]
```

Sources: [internal/train_utils.py:330-338](), [train.py:84-86](), [train.py:219-223]()

## Summary

The training loop in MultiNeRF is a sophisticated system that handles:

1. Efficient batch processing of rays
2. Computation of various loss terms
3. Gradient calculation, clipping, and application
4. Parallelization across multiple devices
5. Logging and visualization of training progress
6. Periodic model evaluation and checkpointing

This well-structured approach allows MultiNeRF to efficiently train high-quality neural radiance fields for novel view synthesis.

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/robustnerf.py](internal/robustnerf.py)
- [internal/train_utils.py](internal/train_utils.py)

</details>



This page documents the various loss functions used in the MultiNeRF training system. Loss functions are a critical component as they guide the optimization of the neural radiance field models by evaluating how closely the rendered outputs match the ground truth data. This document covers the primary loss functions, regularization terms, and their implementation within the codebase. For information about the overall training loop, see [Training Loop](#3.3.1).

## Overview of Loss Functions

MultiNeRF incorporates several loss functions to optimize different aspects of the neural radiance field. These include the primary data loss (comparing rendered versus ground truth images) and various regularizers that enforce specific properties on the model.

```mermaid
flowchart TD
    TL["Training Loss"] --> DL["Data Loss"]
    TL --> IL["Interlevel Loss"]
    TL --> DiL["Distortion Loss"]
    TL --> OL["Orientation Loss"]
    TL --> PNL["Predicted Normal Loss"]
    TL --> WD["Weight Decay"]
    
    DL --> MSE["MSE Loss"]
    DL --> Charb["Charbonnier Loss"]
    DL --> Raw["RawNeRF Loss"]
    DL --> Rob["RobustNeRF Loss"]
    
    Rob --> RobM["robustnerf_mask()"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:72-136](), [internal/train_utils.py:139-197](), [internal/train_utils.py:299-312]()

## Primary Data Loss

The data loss compares rendered pixel values with ground truth images. It is the primary objective function that drives the optimization process to produce realistic renderings.

```mermaid
flowchart LR
    R["Renderings"] --> |"rendering['rgb']"| SQE["Squared Error"]
    B["Batch Data"] --> |"batch.rgb"| SQE
    
    SQE --> |"config.data_loss_type"| LT["Loss Type Selection"]
    LT --> MSE["MSE Loss"]
    LT --> Charb["Charbonnier Loss"]
    LT --> Raw["RawNeRF Loss"]
    LT --> Rob["RobustNeRF Loss"]
    
    MSE --> |"weights"| FL["Final Loss"]
    Charb --> |"weights"| FL
    Raw --> |"weights"| FL
    Rob --> |"weights"| FL
    
    LM["lossmult"] --> |"pixel weighting"| FL
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:72-136]()

The `compute_data_loss` function supports four different types of data loss:

1. **Mean Squared Error (MSE)** - Standard L2 loss:
   ```
   data_loss = (rendering['rgb'] - batch.rgb[..., :3])**2
   ```

2. **Charbonnier Loss** - A differentiable approximation of L1 loss:
   ```
   data_loss = jnp.sqrt(resid_sq + config.charb_padding**2)
   ```

3. **RawNeRF Loss** - Specialized for raw image data that handles sensor overexposure:
   ```
   # Clip raw values against 1 to match sensor overexposure behavior
   rgb_render_clip = jnp.minimum(1., rendering['rgb'])
   resid_sq_clip = (rgb_render_clip - batch.rgb[..., :3])**2
   # Scale by gradient of log tonemapping curve
   scaling_grad = 1. / (1e-3 + jax.lax.stop_gradient(rgb_render_clip))
   # Reweighted L2 loss
   data_loss = resid_sq_clip * scaling_grad**2
   ```

4. **RobustNeRF Loss** - Uses a masking mechanism to handle outliers:
   ```
   mask, robust_stats = robustnerf.robustnerf_mask(resid_sq, loss_threshold, config)
   data_loss = resid_sq * mask
   ```

The final loss is computed as a weighted sum of losses from coarse and fine sampling levels:
```
loss = (
    config.data_coarse_loss_mult * jnp.sum(data_losses[:-1]) +
    config.data_loss_mult * data_losses[-1])
```

Sources: [internal/train_utils.py:85-111]()

### RobustNeRF Masking

The RobustNeRF loss uses a masking mechanism to identify and downweight outliers in the training data.

```mermaid
flowchart TB
    E["errors (squared)"] --> EPP["error_per_pixel"]
    T["loss_threshold"] --> |"threshold"| II["is_inlier_pixel"]
    EPP --> II
    
    II --> |"box filter"| IN["has_inlier_neighbors"]
    II --> IP["is_inlier_pixel"]
    
    IP --> |"mean"| IPa["is_inlier_patch"]
    IPM["inner_patch_mask"] --> IPa
    
    IN --> |"OR"| M["mask"]
    IP --> |"OR"| M
    IPa --> |"OR"| M
    
    M --> |"* errors"| FL["final_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/robustnerf.py:8-86]()

The `robustnerf_mask` function:

1. Computes mean error per pixel
2. Identifies inlier pixels based on threshold
3. Smooths the inlier mask with a box filter
4. Creates an inner patch mask
5. Combines these masks to identify reliable regions for training

The result is a binary mask that downweights outliers in the loss calculation, making training more robust to inconsistencies in the input data.

## Regularization Losses

MultiNeRF uses several regularization losses to encourage specific properties in the learned neural representation.

### Interlevel Loss

The interlevel loss ensures consistency between different sampling levels in the hierarchical model.

```mermaid
flowchart LR
    RH["ray_history"] --> |"last_ray_results"| LRR["sdist, weights"]
    RH --> |"previous levels"| PLR["sdist, weights"]
    
    LRR --> |"stop_gradient"| SG["jax.lax.stop_gradient"]
    SG --> |"c, w"| LFO["stepfun.lossfun_outer"]
    PLR --> |"cp, wp"| LFO
    
    LFO --> |"mean"| IL["interlevel_loss"]
    
    IL --> |"*config.interlevel_loss_mult"| FIL["final_interlevel_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:139-150]()

The interlevel loss encourages the coarse sampling levels to be consistent with the fine sampling levels, using the `stepfun.lossfun_outer` function to compare the sample distributions.

### Distortion Loss

The distortion loss regularizes the sampling weight distribution to reduce "floaters" (isolated density regions) in the scene.

```mermaid
flowchart LR
    RH["ray_history[-1]"] --> |"sdist"| C["c"]
    RH --> |"weights"| W["w"]
    
    C --> LD["stepfun.lossfun_distortion"]
    W --> LD
    
    LD --> |"mean"| DL["distortion_loss"]
    
    DL --> |"*config.distortion_loss_mult"| FDL["final_distortion_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:153-159]()

The distortion loss penalizes weight distributions that would lead to high-variance depth samples, which can cause floating artifacts in the rendered scene.

### Orientation Loss

The orientation loss encourages surface normals to face toward the camera, which helps create more realistic surfaces.

```mermaid
flowchart LR
    RH["ray_history"] --> |"weights"| W["w"]
    RH --> |"config.orientation_loss_target"| N["normals"]
    RYS["rays.viewdirs"] --> |"-1 *"| V["view_direction"]
    
    N --> DOT["n_dot_v"]
    V --> DOT
    
    DOT --> |"min(0, n_dot_v)^2"| PEN["penalty"]
    W --> |"weights"| WP["weighted_penalty"]
    PEN --> WP
    
    WP --> |"mean"| OL["orientation_loss"]
    OL --> |"*config.orientation_loss_mult"| FOL["final_orientation_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:162-178]()

The orientation loss penalizes normals that point away from the viewing direction, as these typically correspond to back-facing surfaces that should not be visible.

### Predicted Normal Loss

The predicted normal loss enforces consistency between predicted normals and those derived from density gradients.

```mermaid
flowchart LR
    RH["ray_history"] --> |"weights"| W["w"]
    RH --> |"normals"| N["gradient_normals"]
    RH --> |"normals_pred"| NP["predicted_normals"]
    
    N --> |"dot product"| DOT["n · n_pred"]
    NP --> DOT
    
    DOT --> |"1 - dot"| DIFF["difference"]
    W --> |"weights"| WD["weighted_difference"]
    DIFF --> WD
    
    WD --> |"mean"| PNL["predicted_normal_loss"]
    PNL --> |"*config.predicted_normal_loss_mult"| FPNL["final_predicted_normal_loss"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:181-197]()

This loss is used in ref-NeRF to encourage the predicted normals (from an MLP) to align with the normals derived from density gradients, resulting in more accurate surface normals.

### Weight Decay

Weight decay (L2 regularization) is applied to the model parameters to prevent overfitting.

```
if config.weight_decay_mults:
  it = config.weight_decay_mults.items
  losses['weight'] = jnp.sum(
      jnp.array([m * stats['weight_l2s'][k] for k, m in it()]))
```

Sources: [internal/train_utils.py:306-309]()

## Loss Combination and Training

All losses are combined in the training step's loss function:

```mermaid
flowchart LR
    DL["data_loss"] --> TL["total_loss"]
    IL["interlevel_loss"] --> TL
    DiL["distortion_loss"] --> TL
    OL["orientation_loss"] --> TL
    PNL["predicted_normal_loss"] --> TL
    WD["weight_decay"] --> TL
    
    TL --> |"jax.value_and_grad"| G["gradients"]
    G --> |"clip_gradients"| CG["clipped_gradients"]
    CG --> |"state.apply_gradients"| NS["new_state"]
    
    classDef default font-size:14px;
```

Sources: [internal/train_utils.py:265-332]()

The training system:

1. Computes each loss component
2. Sums them to get the total loss
3. Computes gradients with respect to model parameters
4. Clips gradients to prevent unstable updates
5. Applies gradients to update the model state

Each loss component can be individually weighted via configuration parameters:
- `data_loss_mult` and `data_coarse_loss_mult` for data loss
- `interlevel_loss_mult` for interlevel loss
- `distortion_loss_mult` for distortion loss
- `orientation_loss_mult` and `orientation_coarse_loss_mult` for orientation loss
- `predicted_normal_loss_mult` and `predicted_normal_coarse_loss_mult` for predicted normal loss
- `weight_decay_mults` for weight decay on specific model components

The loss computation is performed in the `train_step` function through the `loss_fn` closure, which is passed to JAX's automatic differentiation system to compute gradients.

## Configuration Parameters

Key configuration parameters that control the loss functions:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_loss_type` | Type of data loss (`mse`, `charb`, `rawnerf`, `robustnerf`) | `mse` |
| `data_loss_mult` | Weight for data loss (fine level) | 1.0 |
| `data_coarse_loss_mult` | Weight for data loss (coarse levels) | 0.1 |
| `interlevel_loss_mult` | Weight for interlevel loss | 0.0 |
| `distortion_loss_mult` | Weight for distortion loss | 0.01 |
| `orientation_loss_mult` | Weight for orientation loss (fine level) | 0.0 |
| `orientation_coarse_loss_mult` | Weight for orientation loss (coarse levels) | 0.0 |
| `predicted_normal_loss_mult` | Weight for predicted normal loss (fine level) | 0.0 |
| `predicted_normal_coarse_loss_mult` | Weight for predicted normal loss (coarse levels) | 0.0 |
| `charb_padding` | Padding value for Charbonnier loss | 0.001 |
| `enable_robustnerf_loss` | Whether to use RobustNeRF masking | False |
| `robustnerf_inlier_quantile` | Quantile threshold for inlier detection | 0.95 |

Sources: [internal/train_utils.py:72-312](), [internal/robustnerf.py:8-86]()

---

# Page: RobustNeRF Masking

# RobustNeRF Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/360_robustnerf.gin](configs/360_robustnerf.gin)
- [internal/robustnerf.py](internal/robustnerf.py)

</details>



## Purpose and Scope

This document explains the RobustNeRF masking technique implemented in the MultiNeRF system. RobustNeRF masking is a method for automatically identifying and filtering out outlier pixels during NeRF training, improving the robustness and quality of the resulting models when training data contains inconsistencies or outliers. This page covers the masking algorithm implementation, its key components, parameters, and how it integrates with the broader training system. For information about the overall training loop, see [Training Loop](#3.3.1), and for information about other loss functions, see [Loss Functions](#3.3.2).

Sources: [internal/robustnerf.py:1-2]()

## Core Concept

RobustNeRF masking addresses a fundamental problem in NeRF training: real-world datasets often contain outliers such as moving objects, lighting changes, reflections, or registration errors that can degrade model quality. The masking technique automatically identifies these problematic regions and prevents them from contributing to the model optimization, allowing training to focus on consistent parts of the scene.

Sources: [internal/robustnerf.py:8-22]()

## RobustNeRF Masking Algorithm

The algorithm creates a binary mask for each training patch that identifies which pixels should contribute to the loss function and which should be ignored as potential outliers.

```mermaid
flowchart TD
    A["Input: per-pixel errors"] --> B["Compute error per pixel"]
    B --> C["Determine loss threshold"]
    C --> D["Create initial inlier mask"]
    D --> E["Apply smoothing with box filter"]
    E --> F["Check for inlier neighbors"]
    F --> G["Construct inner patch mask"]
    G --> H["Combine criteria for final mask"]
    H --> I["Output: binary mask & statistics"]

    classDef default stroke-width:2px;
```

Sources: [internal/robustnerf.py:8-86]()

## Implementation Details

The RobustNeRF masking system is implemented in the `robustnerf_mask` function in [internal/robustnerf.py]().

### Key Steps in the Masking Process

1. **Error Quantification**: Calculate mean error per pixel from per-subpixel errors.
2. **Inlier Determination**: Classify pixels as inliers or outliers based on a threshold.
3. **Spatial Smoothing**: Apply a box filter to consider neighboring pixels.
4. **Inner Patch Masking**: Create a special mask for the inner region of each patch.
5. **Mask Combination**: Combine individual criteria into a final binary mask.

```mermaid
graph TD
    A["robustnerf_mask()"] --> B["Compute mean error per pixel"]
    B --> C["Determine next_loss_threshold using quantile"]
    C --> D["Create initial all-ones mask"]
    
    subgraph "Only if enable_robustnerf_loss=True"
        E["Create is_inlier_pixel mask\n(error < threshold)"]
        F["Apply box filter for smoothing"]
        G["Binarize neighboring pixels"]
        H["Combine inlier and neighbor masks"]
        I["Create inner_patch_mask"]
        J["Calculate is_inlier_patch"]
        K["Combine patch and pixel masks for final result"]
    end
    
    D --> |"If enabled"| E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    
    D --> |"If disabled"| L["Return all-ones mask"]
    K --> L
    
    classDef default stroke-width:2px;
```

Sources: [internal/robustnerf.py:8-86]()

### Inner Patch Masking

The inner patch masking is a key component that treats a central region of each patch as a single entity—either all pixels in the inner patch are considered inliers or all are considered outliers. This helps maintain spatial coherence in the masking.

```mermaid
flowchart TD
    A["_robustnerf_inner_patch_mask()"] --> B["Calculate padding sizes"]
    B --> C["Create ones matrix for inner patch"]
    C --> D["Pad with zeros to reach outer patch size"]
    D --> E["Return binary mask"]

    classDef default stroke-width:2px;
```

Sources: [internal/robustnerf.py:89-115]()

## Key Parameters

RobustNeRF masking is controlled by several configuration parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|----------------|
| `enable_robustnerf_loss` | Master switch to enable/disable RobustNeRF masking | `True` |
| `robustnerf_inlier_quantile` | Percentage of pixels to consider as inliers | `0.8` |
| `robustnerf_smoothed_filter_size` | Size of box filter for smoothing | Usually `3` |
| `robustnerf_smoothed_inlier_quantile` | Threshold for considering a pixel to have inlier neighbors | `0.5` |
| `robustnerf_inner_patch_size` | Size of inner patch region | Must be ≤ `patch_size` |
| `robustnerf_inner_patch_inlier_quantile` | Percentage of patch that must be inliers for the patch to be an inlier | Default depends on configuration |
| `patch_size` | Size of training patches | `16` in example config |

Sources: [configs/360_robustnerf.gin:6-9](), [internal/robustnerf.py:33-36](), [internal/robustnerf.py:42-43](), [internal/robustnerf.py:51-55](), [internal/robustnerf.py:62-67](), [internal/robustnerf.py:72-75]()

## Integration with Training System

The RobustNeRF masking technique integrates with the MultiNeRF training system as follows:

```mermaid
flowchart LR
    A["Training Loop"] --> B["Compute errors between\nrenderings and ground truth"]
    B --> C["Call robustnerf_mask()"]
    C --> D["Apply resulting mask\nto loss computation"]
    D --> E["Only backpropagate through\npixels marked as inliers"]
    E --> F["Update model weights"]
    F --> A

    classDef default stroke-width:2px;
```

The masking mechanism provides several statistics during training:

1. `loss_threshold`: The computed threshold for the next iteration
2. `is_inlier_loss`: Percentage of pixels considered inliers
3. `has_inlier_neighbors`: Percentage of pixels with inlier neighbors
4. `is_inlier_patch`: Percentage of patches considered inliers
5. `mask`: Average value of the final mask (percentage of pixels used for training)

These statistics can be monitored during training to understand how aggressively the masking is filtering the data.

Sources: [internal/robustnerf.py:30-32](), [internal/robustnerf.py:40](), [internal/robustnerf.py:56](), [internal/robustnerf.py:77](), [internal/robustnerf.py:85]()

## Example Configuration

To enable RobustNeRF masking in your training, you need to set the appropriate configuration parameters. Here's an example from the provided configuration file:

```gin
Config.patch_size = 16
Config.data_loss_type = 'robustnerf'
Config.robustnerf_inlier_quantile = 0.8
Config.enable_robustnerf_loss = True
```

Sources: [configs/360_robustnerf.gin:6-9]()

## Practical Considerations

- RobustNeRF masking is particularly useful for real-world captures where there might be inconsistencies between views (e.g., outdoor scenes with varying lighting, scenes with moving objects).
- The masking algorithm automatically adapts during training, with the inlier threshold dynamically computed from the current distribution of errors.
- The inner patch mechanism helps maintain spatial coherence in the training signal, avoiding situations where individual pixels might be inconsistently masked.
- The box filter smoothing helps propagate inlier/outlier status to neighboring pixels, producing more coherent masks.

Sources: [internal/robustnerf.py:8-86](), [internal/robustnerf.py:89-115]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/geopoly_test.py](tests/geopoly_test.py)
- [tests/render_test.py](tests/render_test.py)

</details>



This page documents the rendering system in MultiNeRF, which is responsible for converting neural network outputs into final rendered images. The rendering system implements various sophisticated volumetric rendering techniques, with particular focus on the specialized Gaussian-based rendering used in Mip-NeRF 360. For information about the overall model architecture, see [Model Architecture](#3.2), and for ray sampling details, see [Ray Sampling and Volume Rendering](#3.2.2).

## Overview

The MultiNeRF rendering system takes the output from neural networks (density and color predictions) and performs volumetric integration to produce rendered pixels. It handles various geometric representations and provides methods for efficient and stable rendering of neural radiance fields.

```mermaid
flowchart TD
    A["Ray Batch"] --> B["Sample Points"]
    B --> C["NerfMLP Evaluation"]
    C --> D["Density Fields (σ)"] 
    C --> E["Color Values (RGB)"]
    D --> F["Volume Rendering"]
    E --> F
    F --> G["Rendered RGB Image"]
    F --> H["Rendered Depth"]
    F --> I["Rendered Acc (Opacity)"]
    
    subgraph "Rendering System"
        B
        F
        J["Geometric Representations"]
        K["Alpha Compositing"]
    end
    
    J --> B
    K --> F
```

Sources: [tests/render_test.py:17-39]()

## Key Components

The rendering system consists of several key components:

1. **Geometric Primitives**: Mathematical representations of rays as conical frustums or cylinders
2. **Gaussian Conversion**: Methods to convert geometric primitives to Gaussian distributions
3. **Volume Integration**: Techniques for integrating density and color along rays
4. **Alpha Compositing**: Implementation of volume rendering equations using alpha compositing

```mermaid
graph TD
    subgraph "internal/render.py"
        A["conical_frustum_to_gaussian"] --> B["Volume Integration"]
        C["cylinder_to_gaussian"] --> B
        D["compute_alpha_weights"] --> E["Alpha Compositing"]
        F["lift_gaussian"] --> B
    end
    
    G["Models (internal/models.py)"] --> A
    G --> C
    G --> D
    
    B --> E
    E --> H["Rendered Outputs"]
```

Sources: [tests/render_test.py:167-195](), [tests/geopoly_test.py:15-32]()

## Geometric Primitives

The rendering system models rays as geometric primitives:

1. **Conical Frustums**: Ray segments with varying radius
2. **Cylinders**: Ray segments with constant radius

These primitives are converted to 3D Gaussian distributions for rendering, which is a key innovation in mip-NeRF 360 that enables anti-aliasing.

```mermaid
graph TD
    A["Ray"] --> B["Sampling"]
    B --> C["Conical Frustum"]
    B --> D["Cylinder"]
    
    C --> E["conical_frustum_to_gaussian()"]
    D --> F["cylinder_to_gaussian()"]
    
    E --> G["3D Gaussian Distribution"]
    F --> G
    
    G --> H["Query Points for NeRF MLP"]
```

Sources: [tests/render_test.py:52-64](), [tests/render_test.py:147-181]()

### Conical Frustum to Gaussian

The `conical_frustum_to_gaussian` function converts a conical frustum (a segment of a ray with a varying radius) into a 3D Gaussian distribution with mean and covariance. This is critical for anti-aliasing in mip-NeRF 360, as it properly accounts for the fact that rays sample a cone of the scene rather than an infinitesimal ray.

The function takes:
- Ray direction vector
- Near and far bounds (t0, t1)
- Ray radius at those bounds
- Options for diagonal covariance and numerical stability

```mermaid
graph TB
    A["Ray Direction (d)"] --> E["conical_frustum_to_gaussian()"]
    B["Near Bound (t0)"] --> E
    C["Far Bound (t1)"] --> E
    D["Radius (r)"] --> E
    
    E --> F["Mean (μ)"]
    E --> G["Covariance (Σ)"]
    
    H["Diag Parameter"] --> E
    I["Stable Parameter"] --> E
```

Sources: [tests/render_test.py:235-258](), [tests/render_test.py:280-302]()

### Cylinder to Gaussian

Similar to conical frustums, the `cylinder_to_gaussian` function converts a cylinder (a segment of a ray with constant radius) into a 3D Gaussian distribution.

Sources: [tests/render_test.py:200-227](), [tests/render_test.py:333-352]()

## Volume Rendering Process

Volume rendering in MultiNeRF follows these steps:

1. **Sample Points**: Generate sample points along each ray
2. **Evaluate Network**: Query the NeRF MLP to obtain density and color at each sample point
3. **Compute Alpha Weights**: Convert density values to alpha transparency values
4. **Alpha Compositing**: Perform front-to-back compositing to obtain final rendered values

```mermaid
sequenceDiagram
    participant Ray
    participant Sampler
    participant Network as "NeRF MLP"
    participant Renderer as "Volume Renderer"
    
    Ray->>Sampler: Generate sample points
    Sampler->>Network: Query samples
    Network->>Renderer: Density (σ)
    Network->>Renderer: Color (RGB)
    Renderer->>Renderer: compute_alpha_weights()
    Renderer->>Ray: Rendered RGB
    Renderer->>Ray: Rendered depth
    Renderer->>Ray: Rendered opacity
```

Sources: [tests/render_test.py:426-441](), [tests/render_test.py:443-463]()

### Alpha Weight Computation

The `compute_alpha_weights` function converts density values to alpha weights for volume rendering. It:

1. Computes transmittance through each segment
2. Calculates alpha opacity values
3. Produces weights for each sample point used in final integration

The function is carefully designed to handle numerical edge cases, ensuring stable rendering even with extreme density values or sampling intervals.

Sources: [tests/render_test.py:426-441](), [tests/render_test.py:443-463]()

## Numerical Stability Techniques

The rendering system implements several techniques to ensure numerical stability:

1. **Stable Gaussian Computation**: Optional stability flags in Gaussian conversion functions
2. **Safe Alpha Weight Computation**: Calculations that avoid numerical instabilities with large or small density values
3. **Finite Output and Gradient Checks**: Tests ensure all operations produce finite outputs and gradients

```mermaid
graph TD
    A["Extreme Density Values"] --> B["Safe Alpha Weight Computation"]
    C["Near-Zero Intervals"] --> B
    D["Very Large Intervals"] --> B
    
    E["Large Ray Directions"] --> F["Stable Gaussian Computation"]
    G["Tiny Sample Distances"] --> F
    
    B --> H["Stable Rendering"]
    F --> H
```

Sources: [tests/render_test.py:184-196](), [tests/render_test.py:320-332](), [tests/render_test.py:483-507]()

## Integration with Other Components

The rendering system integrates with other MultiNeRF components:

1. **Models**: The model system calls rendering functions to produce final outputs
2. **Training**: The training system uses rendered outputs to compute losses
3. **Evaluation**: The evaluation system uses the renderer to produce novel views

```mermaid
graph TD
    A["Ray Generation\n(camera_utils.py)"] --> B["NeRF Model\n(models.py)"]
    
    subgraph "Model Components"
        B --> C["PropMLP"]
        B --> D["NerfMLP"]
        C --> E["Sample Locations"]
        D --> F["Density (σ)"]
        D --> G["Color (RGB)"]
    end
    
    E --> H["Rendering System\n(render.py)"]
    F --> H
    G --> H
    
    H --> I["Rendered Outputs"]
    
    I --> J["Training Loss\n(train.py)"]
    I --> K["Novel View Synthesis\n(render.py script)"]
```

Sources: [README.md:78-91]()

## Implementation Details

### Geometric Calculations

The rendering system relies on several geometric utility functions:

1. **compute_sq_dist**: Calculates squared distances between points
2. **compute_tesselation_weights**: Computes weights for tesselation
3. **generate_basis**: Generates basis vectors for various geometric primitives

These functions support the core rendering operations by enabling efficient geometric calculations.

Sources: [tests/geopoly_test.py:25-31](), [tests/geopoly_test.py:76-136]()

### Control Points Representation

The rendering system uses control points to represent and manipulate Gaussian distributions. This approach:

1. Converts a mean and covariance to a set of representative points
2. Enables easy transformation of Gaussians through operations on these points
3. Supports testing of the Gaussian conversion functions

Sources: [tests/render_test.py:29-49](), [tests/render_test.py:260-277]()

## Rendering API

While the actual API implementation is not directly visible in the provided files, we can infer the main entry points to the rendering system based on the tests:

1. **Volume Rendering**: Functions to perform volume integration of densities and colors
2. **Gaussian Conversion**: Functions to convert geometric primitives to Gaussians
3. **Alpha Weight Computation**: Functions to calculate weights for alpha compositing

The rendering system is designed to be efficient and differentiable, enabling end-to-end training of the NeRF models.

Sources: [tests/render_test.py:198-510]()

## Table of Key Rendering Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `conical_frustum_to_gaussian` | Converts conical frustum to 3D Gaussian | Ray direction, t0, t1, radius, diag flag, stable flag |
| `cylinder_to_gaussian` | Converts cylinder to 3D Gaussian | Ray direction, t0, t1, radius, diag flag |
| `compute_alpha_weights` | Calculates weights for volume rendering | Density values, sample positions, ray directions |
| `lift_gaussian` | Transforms 1D Gaussian to 3D Gaussian | Ray direction, z mean, z variance, xy variance, diag flag |

Sources: [tests/render_test.py:198-510]()

## Usage in Novel View Synthesis

When rendering novel views, the rendering system takes:
1. A trained NeRF model
2. Camera parameters for novel viewpoints
3. Rendering configuration parameters

It produces final rendered images by:
1. Generating rays for each pixel in the novel view
2. Processing these rays through the model
3. Using volume rendering to produce the final pixels

```mermaid
graph TD
    A["render.py Script"] --> B["Camera Parameters"]
    A --> C["Trained Model Checkpoint"]
    A --> D["Rendering Configuration"]
    
    B --> E["Ray Generation"]
    C --> F["Model Evaluation"]
    D --> G["Rendering Settings"]
    
    E --> H["Rays"]
    H --> F
    F --> I["Density & Color"]
    I --> J["Volume Rendering"]
    G --> J
    
    J --> K["Rendered Images"]
    J --> L["Rendered Depth"]
    
    K --> M["Output Video"]
```

Sources: [README.md:80-91]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/configs.py](internal/configs.py)

</details>



This document details the configuration management system used in MultiNeRF. It explains how configuration parameters are defined, loaded, and used throughout the codebase. For information about specific configuration parameters, see [Config Parameters](#4.1).

## Overview

MultiNeRF uses [Gin](https://github.com/google/gin-config) for configuration management, providing a flexible way to define and override parameters at runtime. The configuration system serves several critical functions:

1. Defining default values for all parameters
2. Loading configuration from files
3. Overriding parameters via command-line arguments
4. Saving configurations for reproducibility

The configuration system enables users to customize training, evaluation, and rendering without modifying the source code.

Sources: [internal/configs.py:15-193](), [README.md:46-51]()

## Configuration System Architecture

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        A["Config Files (.gin)"]
        B["Command-line Arguments"]
    end

    subgraph "Processing"
        C["gin.parse_config_files_and_bindings()"]
        D["load_config()"]
    end

    subgraph "Configuration Object"
        E["Config Class"]
        E1["Training Parameters"]
        E2["Model Parameters"]
        E3["Dataset Parameters"]
        E4["Rendering Parameters"]
        E -->|"contains"| E1
        E -->|"contains"| E2
        E -->|"contains"| E3
        E -->|"contains"| E4
    end

    subgraph "Consumers"
        F["train.py"]
        G["render.py"]
        H["eval.py"]
    end

    A -->|"loaded by"| C
    B -->|"parsed by"| C
    C --> D
    D -->|"produces"| E
    E -->|"used by"| F
    E -->|"used by"| G
    E -->|"used by"| H
```

The configuration system reads parameters from Gin configuration files and command-line arguments, processes them through Gin's parser, and creates a Config object that is used throughout the codebase.

Sources: [internal/configs.py:183-192](), [README.md:46-51]()

## Gin Configuration Framework

MultiNeRF uses Gin-Config, a lightweight configuration framework from Google. Gin allows for dependency injection and configuration of Python functions/classes through:

1. Config files (`.gin` extension)
2. Command-line bindings

### Configurables

The system registers various JAX functions as "configurables" to enable their use in Gin files:

```mermaid
flowchart LR
    A["configurables dictionary"] -->|"registers"| B["JAX Functions"]
    B -->|"including"| C["jnp.log, jnp.exp, jax.nn.relu, etc."]
    D["gin.external_configurable()"] -->|"makes available in"| E["Gin files"]
    A -->|"processed by"| D
```

This registration happens through a dictionary of configurables that maps module names to lists of functions, which are then registered using `gin.external_configurable()`.

Sources: [internal/configs.py:29-42]()

## Config Class

The central component of the configuration system is the `Config` class:

```mermaid
classDiagram
    class Config {
        <<dataclass>>
        <<gin.configurable>>
        +str dataset_loader
        +str batching
        +int batch_size
        +str data_dir
        +str checkpoint_dir
        +str render_dir
        +float lr_init
        +float lr_final
        +int max_steps
        +bool randomized
        +float near
        +float far
        +...()
    }
```

The `Config` class is a Gin-configurable dataclass that defines default values for all parameters used in MultiNeRF. It is organized into logical sections:

1. **Dataset parameters**: Controls dataset loading and processing
2. **Training parameters**: Defines training behavior and optimization
3. **Rendering parameters**: Controls rendering settings
4. **Model parameters**: Configures model architecture and behavior

When loaded, all parameters are accessible as properties of the Config instance.

Sources: [internal/configs.py:45-172]()

## Configuration Parameters

The `Config` class contains over 70 parameters with default values covering all aspects of MultiNeRF functionality. Some key parameter categories include:

| Category | Parameters | Purpose |
|----------|------------|---------|
| Dataset | `dataset_loader`, `batching`, `data_dir` | Control dataset source and loading |
| Training | `max_steps`, `lr_init`, `lr_final` | Define training process and optimization |
| Rendering | `render_dir`, `render_video_fps` | Control rendering output and behavior |
| Model | `near`, `far`, `randomized` | Configure model architecture and behavior |
| Loss | `data_loss_type`, `distortion_loss_mult` | Define loss functions and weights |

These parameters allow fine-grained control over all aspects of the system.

Sources: [internal/configs.py:45-172]()

## Loading Configuration

Configuration loading is handled by the `load_config()` function:

```mermaid
flowchart TD
    A["load_config()"] -->|"calls"| B["gin.parse_config_files_and_bindings()"]
    B -->|"parses"| C["Config files (.gin)"]
    B -->|"parses"| D["Command-line bindings"]
    B -->|"creates"| E["Config object"]
    A -->|"optionally saves"| F["config.gin file"]
    F -->|"stored in"| G["checkpoint_dir"]
```

The function:
1. Parses Gin config files and command-line bindings
2. Creates a Config object with the parsed parameters
3. Optionally saves the configuration to `checkpoint_dir/config.gin` for reproducibility

This allows users to reproduce experiments by reusing the saved configuration.

Sources: [internal/configs.py:183-192]()

## Command-Line Integration

The configuration system integrates with command-line arguments through the `define_common_flags()` function, which defines flags used by both training and evaluation scripts:

```python
--gin_configs=configs/360.gin  # Path to config file
--gin_bindings="Config.data_dir = 'path/to/data'"  # Override parameters
```

The defined flags include:
- `gin_configs`: List of Gin configuration files to load
- `gin_bindings`: List of parameter overrides in Gin syntax

This allows users to customize configurations without modifying the original config files.

Sources: [internal/configs.py:175-180](), [README.md:71-77](), [README.md:81-89]()

## Using Configurations in Practice

Here's how the configuration system is typically used in practice:

```mermaid
flowchart LR
    subgraph "Training Example"
        A["python -m train"] -->|"loads"| B["--gin_configs=configs/360.gin"]
        A -->|"overrides"| C["--gin_bindings='Config.data_dir=my_dataset_dir'"]
        A -->|"overrides"| D["--gin_bindings='Config.checkpoint_dir=my_checkpoints'"]
    end

    subgraph "Rendering Example"
        E["python -m render"] -->|"loads"| F["--gin_configs=configs/360.gin"]
        E -->|"overrides"| G["--gin_bindings='Config.render_path=True'"]
        E -->|"overrides"| H["--gin_bindings='Config.render_path_frames=480'"]
    end
```

This approach allows for consistent configuration between training and rendering stages while enabling customization for specific tasks.

Sources: [README.md:71-77](), [README.md:81-89]()

## Available Configurations

MultiNeRF includes several pre-defined configuration files in the `configs/` directory:

| Config File | Purpose |
|-------------|---------|
| `360.gin` | Settings for 360° scenes (Mip-NeRF 360) |
| `blender.gin` | Settings for synthetic Blender scenes |
| `llff.gin` | Settings for forward-facing scenes |
| `rawnerf.gin` | Settings for raw image processing (RawNeRF) |

These files provide optimized settings for different types of scenes and can be used as starting points for custom configurations.

Sources: [README.md:47-50]()

## Configuration Checkpointing

For reproducibility, the configuration system automatically saves the complete configuration to a file when training starts:

```mermaid
flowchart LR
    A["load_config()"] -->|"on host_id() == 0"| B["utils.makedirs(config.checkpoint_dir)"]
    B --> C["open_file(checkpoint_dir/config.gin)"]
    C -->|"writes"| D["gin.config_str()"]
    D -->|"contains"| E["Complete configuration\nwith all parameters"]
```

This ensures that all parameters are recorded, including default values that weren't explicitly specified, making it easier to reproduce results later.

Sources: [internal/configs.py:183-192]()

## Best Practices for Configuration

When working with MultiNeRF configurations:

1. Start with an existing configuration file that matches your scene type
2. Override only the parameters needed for your specific case
3. Use command-line bindings for experiment-specific parameters
4. Create custom configuration files for reusable parameter sets
5. Save and version your configurations for reproducibility

Following these practices helps maintain reproducibility while allowing for experimentation.

Sources: [README.md:71-77](), [README.md:81-89]()

---

# Page: Config Parameters

# Config Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/configs.py](internal/configs.py)

</details>



This page documents the comprehensive set of configuration parameters used in the MultiNeRF codebase. These parameters control all aspects of the system, from dataset loading to model training, evaluation, and rendering. For information about pre-defined configurations and how to use them, see [Available Configurations](#4.2). For creating your own custom configurations, see [Creating Custom Configurations](#4.3).

## Configuration System Overview

MultiNeRF uses the Gin configuration framework for dependency injection and parameter management. All configuration parameters are defined in a central `Config` dataclass, which is made configurable through Gin.

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        A["Gin Config Files (.gin)"]
        B["Command Line Bindings"]
    end

    subgraph "Config Loading System"
        C["load_config()"]
        D["gin.parse_config_files_and_bindings()"]
    end

    subgraph "Config Usage"
        E["Config Object"]
        F["Train System"]
        G["Render System"]
        H["Evaluation System"]
    end

    A --> D
    B --> D
    D --> C
    C --> E
    E --> F
    E --> G
    E --> H
```

Sources: [internal/configs.py:183-192]()

## Configuration Parameters

The configuration parameters are organized into several categories based on their usage:

### General Parameters

These parameters control general aspects of the system, such as dataset loading, batching, and paths.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_loader` | str | 'llff' | The type of dataset loader to use |
| `batching` | str | 'all_images' | Batch composition, ['single_image', 'all_images'] |
| `batch_size` | int | 16384 | The number of rays/pixels in each batch |
| `patch_size` | int | 1 | Resolution of patches sampled for training batches |
| `factor` | int | 0 | The downsample factor of images, 0 for no downsampling |
| `load_alphabetical` | bool | True | Load images in COLMAP vs alphabetical ordering |
| `forward_facing` | bool | False | Set to True for forward-facing LLFF captures |
| `render_path` | bool | False | If True, render a path. Used only by LLFF |
| `llffhold` | int | 8 | Use every Nth image for the test set. Used only by LLFF |
| `llff_use_all_images_for_training` | bool | False | If true, use all input images for training |
| `use_tiffs` | bool | False | If True, use 32-bit TIFFs. Used only by Blender |
| `compute_disp_metrics` | bool | False | If True, load and compute disparity MSE |
| `compute_normal_metrics` | bool | False | If True, load and compute normal MAE |
| `gc_every` | int | 10000 | The number of steps between garbage collections |
| `disable_multiscale_loss` | bool | False | If True, disable multiscale loss |
| `randomized` | bool | True | Use randomized stratified sampling |
| `near` | float | 2.0 | Near plane distance |
| `far` | float | 6.0 | Far plane distance |
| `checkpoint_dir` | Optional[str] | None | Where to log checkpoints |
| `render_dir` | Optional[str] | None | Output rendering directory |
| `data_dir` | Optional[str] | None | Input data directory |
| `vocab_tree_path` | Optional[str] | None | Path to vocab tree for COLMAP |
| `render_chunk_size` | int | 16384 | Chunk size for whole-image renderings |
| `num_showcase_images` | int | 5 | The number of test-set images to showcase |
| `deterministic_showcase` | bool | True | If True, showcase the same images |
| `vis_num_rays` | int | 16 | The number of rays to visualize |
| `vis_decimate` | int | 0 | Decimate images for tensorboard to conserve memory usage |

Sources: [internal/configs.py:49-78]()

### Training Parameters

These parameters are used specifically for model training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_steps` | int | 250000 | The number of optimization steps |
| `early_exit_steps` | Optional[int] | None | Early stopping, for debugging |
| `checkpoint_every` | int | 25000 | The number of steps to save a checkpoint |
| `print_every` | int | 100 | The number of steps between reports to tensorboard |
| `train_render_every` | int | 5000 | Steps between test set renders when training |
| `cast_rays_in_train_step` | bool | False | If True, compute rays in train step |
| `data_loss_type` | str | 'charb' | What kind of loss to use ('mse' or 'charb') |
| `charb_padding` | float | 0.001 | The padding used for Charbonnier loss |
| `data_loss_mult` | float | 1.0 | Multiplier for the finest data term in the loss |
| `data_coarse_loss_mult` | float | 0.0 | Multiplier for the coarser data terms |
| `interlevel_loss_mult` | float | 1.0 | Multiplier for the loss on the proposal MLP |
| `orientation_loss_mult` | float | 0.0 | Multiplier on the orientation loss |
| `orientation_coarse_loss_mult` | float | 0.0 | Coarser orientation loss weights |
| `orientation_loss_target` | str | 'normals_pred' | What loss is imposed on ('normals' or 'normals_pred') |
| `predicted_normal_loss_mult` | float | 0.0 | Multiplier on the predicted normal loss |
| `predicted_normal_coarse_loss_mult` | float | 0.0 | Multiplier on the coarser predicted normal loss |

Sources: [internal/configs.py:80-125]()

### RobustNeRF Parameters

These parameters control the RobustNeRF loss mechanism, which helps handle outliers in the training data.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `robustnerf_inlier_quantile` | float | 0.5 | Quantile threshold for considering pixels as inliers |
| `enable_robustnerf_loss` | bool | False | Whether to enable the RobustNeRF loss |
| `robustnerf_inner_patch_size` | int | 8 | Size of inner patch for RobustNeRF |
| `robustnerf_smoothed_filter_size` | int | 3 | Filter size for smoothing in RobustNeRF |
| `robustnerf_smoothed_inlier_quantile` | float | 0.5 | Inlier quantile for smoothed values |
| `robustnerf_inner_patch_inlier_quantile` | float | 0.5 | Inlier quantile for inner patch |

Sources: [internal/configs.py:94-100]()

### Optimization Parameters

These parameters control the optimization process during training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lr_init` | float | 0.002 | The initial learning rate |
| `lr_final` | float | 0.00002 | The final learning rate |
| `lr_delay_steps` | int | 512 | The number of "warmup" learning steps |
| `lr_delay_mult` | float | 0.01 | How much sever the "warmup" should be |
| `adam_beta1` | float | 0.9 | Adam's beta1 hyperparameter |
| `adam_beta2` | float | 0.999 | Adam's beta2 hyperparameter |
| `adam_eps` | float | 1e-6 | Adam's epsilon hyperparameter |
| `grad_max_norm` | float | 0.001 | Gradient clipping magnitude, disabled if == 0 |
| `grad_max_val` | float | 0.0 | Gradient clipping value, disabled if == 0 |
| `distortion_loss_mult` | float | 0.01 | Multiplier on the distortion loss |
| `weight_decay_mults` | FrozenDict | {} | Weight decay multipliers for regularization |

Sources: [internal/configs.py:115-124]()

### Evaluation Parameters

These parameters are used specifically during model evaluation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `eval_only_once` | bool | True | If True evaluate the model only once, otherwise loop |
| `eval_save_output` | bool | True | If True save predicted images to disk |
| `eval_save_ray_data` | bool | False | If True save individual ray traces |
| `eval_render_interval` | int | 1 | The interval between images saved to disk |
| `eval_dataset_limit` | int | MAX_INT32 | Number of test images to evaluate |
| `eval_quantize_metrics` | bool | True | If True, run metrics on 8-bit images |
| `eval_crop_borders` | int | 0 | Ignore border pixels in evaluation |

Sources: [internal/configs.py:126-133]()

### Rendering Parameters

These parameters control the rendering of novel views.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `render_video_fps` | int | 60 | Framerate in frames-per-second |
| `render_video_crf` | int | 18 | Constant rate factor for ffmpeg video quality |
| `render_path_frames` | int | 120 | Number of frames in render path |
| `z_variation` | float | 0.0 | How much height variation in render path |
| `z_phase` | float | 0.0 | Phase offset for height variation in render path |
| `render_dist_percentile` | float | 0.5 | How much to trim from near/far planes |
| `render_dist_curve_fn` | Callable | jnp.log | How depth is curved |
| `render_path_file` | Optional[str] | None | Numpy render pose file to load |
| `render_job_id` | int | 0 | Render job id |
| `render_num_jobs` | int | 1 | Total number of render jobs |
| `render_resolution` | Optional[Tuple[int, int]] | None | Render resolution (width, height) |
| `render_focal` | Optional[float] | None | Render focal length |
| `render_camtype` | Optional[str] | None | Camera type ('perspective', 'fisheye', or 'pano') |
| `render_spherical` | bool | False | Render spherical 360 panoramas |
| `render_save_async` | bool | True | Save to CNS using a separate thread |

Sources: [internal/configs.py:135-152]()

### Render Spline Parameters

These parameters control spline-based camera path interpolation for rendering.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `render_spline_keyframes` | Optional[str] | None | Text file or directory with keyframe images |
| `render_spline_n_interp` | int | 30 | Number of frames to interpolate per keyframe |
| `render_spline_degree` | int | 5 | Polynomial degree of B-spline interpolation |
| `render_spline_smoothness` | float | 0.03 | B-spline smoothing factor |
| `render_spline_interpolate_exposure` | bool | False | Interpolate per-frame exposure value |

Sources: [internal/configs.py:153-162]()

### Raw Dataset Parameters

These parameters are specific to working with raw image datasets, as used in RawNeRF.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rawnerf_mode` | bool | False | Load raw images and train in raw color space |
| `exposure_percentile` | float | 97.0 | Image percentile to expose as white |
| `num_border_pixels_to_mask` | int | 0 | During training, discard N-pixel border around input images |
| `apply_bayer_mask` | bool | False | During training, apply Bayer mosaic mask |
| `autoexpose_renders` | bool | False | During rendering, autoexpose each image |
| `eval_raw_affine_cc` | bool | False | For raw test scenes, use affine raw-space color correction |

Sources: [internal/configs.py:164-172]()

## Configuration Loading Process

The configuration parameters are loaded using the `load_config()` function, which parses Gin configuration files and command-line bindings:

```mermaid
sequenceDiagram
    participant Main as "Main Script (train.py/render.py)"
    participant Flags as "Command Line Flags"
    participant ConfigLoader as "load_config()"
    participant Gin as "gin.parse_config_files_and_bindings()"
    participant ConfigClass as "Config Class"
    
    Main->>Flags: Parse command line flags
    Flags->>Main: Return gin_configs and gin_bindings
    Main->>ConfigLoader: Call load_config()
    ConfigLoader->>Gin: Call parse_config_files_and_bindings()
    Gin->>ConfigClass: Configure Config class with parameters
    ConfigClass->>ConfigLoader: Return configured Config object
    ConfigLoader->>Main: Return Config object
    
    opt If save_config is True and host_id == 0
        ConfigLoader->>ConfigLoader: Save config to checkpoint_dir/config.gin
    end
```

Sources: [internal/configs.py:183-192]()

## Parameter Usage by Module

The following diagram illustrates how different modules in the MultiNeRF system utilize various configuration parameters:

```mermaid
flowchart TD
    subgraph "Config Parameters"
        A["General Parameters"]
        B["Training Parameters"]
        C["Evaluation Parameters"]
        D["Rendering Parameters"]
        E["Raw Dataset Parameters"]
    end

    subgraph "System Modules"
        F["Dataset System"]
        G["Model System"]
        H["Training Loop"]
        I["Evaluation System"]
        J["Rendering System"]
        K["RawNeRF System"]
    end

    A -->|"dataset_loader, batching, batch_size, etc."| F
    A -->|"near, far, randomized, etc."| G
    B -->|"max_steps, lr_init, loss parameters, etc."| H
    C -->|"eval_only_once, eval_save_output, etc."| I
    D -->|"render_video_fps, render_path_frames, etc."| J
    E -->|"rawnerf_mode, exposure_percentile, etc."| K
    F --> H
    G --> H
    G --> I
    G --> J
    K --> F
    K --> G
```

Sources: [internal/configs.py:49-172]()

## Gin Configurables

In addition to the main `Config` class parameters, MultiNeRF also makes various JAX functions configurable through Gin:

| Module | Configurables |
|--------|---------------|
| `jnp` | `reciprocal`, `log`, `log1p`, `exp`, `sqrt`, `square` |
| `jax.nn` | `relu`, `softplus`, `silu` |
| `jax.nn.initializers` | `he_normal()`, `he_uniform()`, `glorot_normal()`, `glorot_uniform()` |

These configurables allow you to specify different activation functions, initializers, and mathematical operations in your Gin configuration files.

Sources: [internal/configs.py:29-42]()

## Configuration File Example

Here's a typical structure of a Gin configuration file used in MultiNeRF:

```
# Basic configuration parameters
Config.dataset_loader = 'llff'
Config.batching = 'all_images'
Config.batch_size = 16384

# Training parameters
Config.max_steps = 250000
Config.lr_init = 0.002
Config.lr_final = 0.00002

# Model-specific parameters
PropMLP.net_depth = 4
PropMLP.net_width = 256
NerfMLP.net_depth = 8
NerfMLP.net_width = 256

# Activation functions
PropMLP.activation = @jax.nn.relu
NerfMLP.activation = @jax.nn.relu
```

This example shows how both the main `Config` parameters and other model-specific parameters can be configured through Gin.

---

# Page: Available Configurations

# Available Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/360.gin](configs/360.gin)
- [configs/360_glo4.gin](configs/360_glo4.gin)
- [configs/360_robustnerf.gin](configs/360_robustnerf.gin)
- [configs/blender_256.gin](configs/blender_256.gin)
- [configs/blender_512.gin](configs/blender_512.gin)
- [configs/blender_refnerf.gin](configs/blender_refnerf.gin)
- [configs/debug.gin](configs/debug.gin)
- [configs/llff_256.gin](configs/llff_256.gin)
- [configs/llff_512.gin](configs/llff_512.gin)
- [configs/llff_raw.gin](configs/llff_raw.gin)

</details>



This document provides a comprehensive overview of the pre-defined configurations available in the MultiNeRF repository. These configurations serve as starting points for training various types of neural radiance field models on different datasets. For information about customizing configurations for specific use cases, see [Creating Custom Configurations](#4.3).

## Configuration System Overview

MultiNeRF uses the Gin configuration framework to define parameters for different scenarios. The repository includes several pre-defined configuration files in the `configs/` directory, organized by dataset type and specific NeRF variants.

```mermaid
flowchart TD
    subgraph "Configuration Categories"
        A["Blender Configs<br>(Synthetic Scenes)"]
        B["LLFF Configs<br>(Forward-Facing Scenes)"]
        C["360° Configs<br>(Inward-Facing Scenes)"]
        D["Special Configs<br>(RawNeRF, RobustNeRF)"]
        E["Debug Config"]
    end

    A --> A1["blender_256.gin"]
    A --> A2["blender_512.gin"]
    A --> A3["blender_refnerf.gin"]
    
    B --> B1["llff_256.gin"]
    B --> B2["llff_512.gin"]
    B --> B3["llff_raw.gin"]
    
    C --> C1["360.gin"]
    C --> C2["360_glo4.gin"]
    C --> C3["360_robustnerf.gin"]
    
    D --> B3
    D --> C3
    
    E --> E1["debug.gin"]
```

Sources: [configs/blender_256.gin](), [configs/blender_512.gin](), [configs/blender_refnerf.gin](), [configs/llff_256.gin](), [configs/llff_512.gin](), [configs/llff_raw.gin](), [configs/360.gin](), [configs/360_glo4.gin](), [configs/360_robustnerf.gin](), [configs/debug.gin]()

## Configuration Mapping to Dataset Types

Each configuration is optimized for specific dataset characteristics and capture setups:

```mermaid
flowchart LR
    subgraph "Dataset Types"
        DT1["Synthetic<br>Datasets"]
        DT2["Real Forward-<br>Facing Scenes"]
        DT3["Real 360°<br>Captures"]
        DT4["Special<br>Cases"]
    end

    subgraph "Configs"
        C1["blender_*.gin"]
        C2["llff_*.gin"]
        C3["360*.gin"]
        C4["*_raw.gin<br>*_robustnerf.gin"]
    end

    DT1 --> C1
    DT2 --> C2
    DT3 --> C3
    DT4 --> C4
```

Sources: [configs/blender_256.gin](), [configs/llff_256.gin](), [configs/360.gin](), [configs/llff_raw.gin](), [configs/360_robustnerf.gin]()

## Blender Configurations

The Blender configurations are designed for synthetic datasets, particularly those rendered with Blender (such as the NeRF synthetic dataset).

### Common Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `Config.dataset_loader` | 'blender' | Specifies the dataset type |
| `Config.batching` | 'single_image' | Batching strategy |
| `Config.near` | 2 | Near plane distance |
| `Config.far` | 6 | Far plane distance |
| `Config.data_loss_type` | 'mse' | Loss function for RGB reconstruction |
| `Model.num_levels` | 2 | Number of sampling levels |
| `Model.num_prop_samples` | 128 | Samples in proposal network |
| `Model.num_nerf_samples` | 32 | Samples in fine network |

### Variants

1. **blender_256.gin** - Base configuration with 256-width MLPs
   - `NerfMLP.net_width = 256`
   - Suitable for most synthetic scenes with moderate complexity

2. **blender_512.gin** - Higher capacity model with 512-width MLPs
   - `NerfMLP.net_width = 512`
   - Better for complex synthetic scenes with detailed geometry

3. **blender_refnerf.gin** - Specialized for reflective surface reconstruction
   - Enables normal prediction: `NerfMLP.enable_pred_normals = True`
   - Adds orientation loss: `Config.orientation_loss_mult = 0.1`
   - Incorporates reflections: `NerfMLP.use_reflections = True`
   - Implements roughness prediction: `NerfMLP.enable_pred_roughness = True`
   - Uses a single MLP for both levels: `Model.single_mlp = True`

Sources: [configs/blender_256.gin](), [configs/blender_512.gin](), [configs/blender_refnerf.gin]()

## LLFF Configurations

LLFF configurations are optimized for forward-facing captures of real scenes, such as those in the LLFF dataset.

### Common Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `Config.dataset_loader` | 'llff' | Specifies the dataset type |
| `Config.near` | 0 | Near plane distance |
| `Config.far` | 1 | Far plane distance |
| `Config.forward_facing` | True | Indicates forward-facing camera setup |
| `Model.ray_shape` | 'cylinder' | Ray parametrization for forward-facing scenes |
| `Model.opaque_background` | True | Assumes opaque background for forward-facing scenes |

### Variants

1. **llff_256.gin** - Base configuration with 256-width MLPs
   - `NerfMLP.net_width = 256`
   - Good for typical forward-facing captures

2. **llff_512.gin** - Higher capacity model with 512-width MLPs
   - `NerfMLP.net_width = 512`
   - Better for detailed forward-facing captures

3. **llff_raw.gin** - Specialized for raw image inputs (RawNeRF)
   - Enables raw mode: `Config.rawnerf_mode = True`
   - Uses raw-specific loss: `Config.data_loss_type = 'rawnerf'`
   - Applies Bayer mask: `Config.apply_bayer_mask = True`
   - Uses learned exposure scaling: `Model.learned_exposure_scaling = True`
   - Uses exponential RGB activation: `NerfMLP.rgb_activation = @math.safe_exp`

Sources: [configs/llff_256.gin](), [configs/llff_512.gin](), [configs/llff_raw.gin]()

## 360-Degree Configurations

360-degree configurations are designed for inward-facing captures that surround an object or scene.

### Common Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `Config.dataset_loader` | 'llff' | Uses LLFF loader but for 360° captures |
| `Config.near` | 0.2 | Near plane distance |
| `Config.far` | 1e6 | Far plane distance (effectively infinite) |
| `Model.raydist_fn` | '@jnp.reciprocal' | Uses reciprocal distance for better sampling |
| `Model.opaque_background` | True | Assumes opaque background |
| `PropMLP.warp_fn` | '@coord.contract' | Uses coordinate contraction for unbounded scenes |
| `NerfMLP.warp_fn` | '@coord.contract' | Uses coordinate contraction for unbounded scenes |

### Variants

1. **360.gin** - Base configuration for 360° captures
   - Standard parameters for inward-looking captures

2. **360_glo4.gin** - Adds generalized latent optimization
   - `Model.num_glo_features = 4` 
   - Helps handle appearance variations across images

3. **360_robustnerf.gin** - Adds robustness to outliers
   - Uses robust loss: `Config.data_loss_type = 'robustnerf'`
   - Defines inlier threshold: `Config.robustnerf_inlier_quantile = 0.8`
   - Enables robustnerf loss: `Config.enable_robustnerf_loss = True`
   - Useful for datasets with inconsistencies or outliers

Sources: [configs/360.gin](), [configs/360_glo4.gin](), [configs/360_robustnerf.gin]()

## Special Purpose Configurations

### RawNeRF (llff_raw.gin)

RawNeRF is designed for training on raw linear images instead of processed sRGB images, allowing for photorealistic novel view synthesis with post-capture control over exposure, tone mapping, and denoising.

Key features:
- Linear color space: `NerfMLP.rgb_activation = @math.safe_exp`, `NerfMLP.rgb_bias = -5.`
- Density noise for regularization: `NerfMLP.density_noise = 1.`
- Single MLP architecture: `Model.single_mlp = True`
- High sample counts for noise stability: `Model.num_nerf_samples = 128`

### RobustNeRF (360_robustnerf.gin)

RobustNeRF adds robustness against outliers in the training data, such as transient objects, lighting changes, or registration errors.

Key features:
- Robust loss function: `Config.data_loss_type = 'robustnerf'`
- Adaptive inlier threshold: `Config.robustnerf_inlier_quantile = 0.8`
- Works well with 360° captures with potential inconsistencies

Sources: [configs/llff_raw.gin](), [configs/360_robustnerf.gin]()

## Debug Configuration

The debug configuration provides a streamlined setup for quick tests and debugging.

Key features:
- Reduced model complexity: `PropMLP.net_depth = 2`, `PropMLP.net_width = 64`, `NerfMLP.net_depth = 4`, `NerfMLP.net_width = 128`
- Shorter training schedule: `Config.early_exit_steps = 3000`
- Frequent checkpoints and logging: `Config.checkpoint_every = 1000`, `Config.print_every = 100`
- Fast learning rate schedule: `Config.lr_delay_steps = 500`

This configuration is not meant for final quality results but allows for rapid iteration during development or debugging.

Source: [configs/debug.gin]()

## Configuration Parameter Reference

The table below summarizes key parameters across different configurations:

| Parameter | Blender | LLFF | 360° | RawNeRF | RobustNeRF | Debug |
|-----------|---------|------|------|---------|------------|-------|
| Network Width | 256/512 | 256/512 | 1024 | 256 | 1024 | 128 |
| Near Plane | 2 | 0 | 0.2 | 0 | 0.2 | Varies |
| Far Plane | 6 | 1 | 1e6 | 1 | 1e6 | Varies |
| Ray Shape | Default | Cylinder | Default | Cylinder | Default | Default |
| Coordinate Warp | None | None | Contract | None | Contract | None |
| Samples (Prop/NeRF) | 128/32 | 128/32 | 128/32 | 128/128 | 128/32 | 128/32 |
| Loss Type | MSE | MSE | MSE | RawNeRF | RobustNeRF | MSE |

Sources: [configs/blender_256.gin](), [configs/llff_256.gin](), [configs/360.gin](), [configs/llff_raw.gin](), [configs/360_robustnerf.gin](), [configs/debug.gin]()

## Selecting the Appropriate Configuration

When choosing a configuration for your project:

1. **Consider your dataset type**:
   - Synthetic scenes → Blender configurations
   - Forward-facing real captures → LLFF configurations
   - 360° captures → 360 configurations

2. **Consider special requirements**:
   - For raw image inputs → llff_raw.gin
   - For datasets with inconsistencies → 360_robustnerf.gin
   - For reflective surfaces → blender_refnerf.gin
   - For appearance variations → 360_glo4.gin

3. **For quick tests or debugging**:
   - Use debug.gin to iterate rapidly

For custom modifications to these configurations, see [Creating Custom Configurations](#4.3).

---

# Page: Creating Custom Configurations

# Creating Custom Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/debug.gin](configs/debug.gin)
- [internal/configs.py](internal/configs.py)

</details>



This page explains how to create and customize configurations in MultiNeRF to adapt the system to your specific needs and hardware capabilities. You'll learn how the configuration system works, what parameters can be adjusted, and techniques for creating effective custom configurations.

For information about pre-defined configurations included in the repository, see [Available Configurations](#4.2).

## Configuration System Overview

MultiNeRF uses the Gin configuration framework for parameter management and dependency injection. This system allows you to specify parameters through configuration files, command-line arguments, or a combination of both.

```mermaid
flowchart TD
    A["Command-Line Arguments<br>--gin_configs, --gin_bindings"] --> B["configs.load_config()"]
    C["Config Files (*.gin)"] --> B
    B --> D["Config Object"]
    D --> E["Training System<br>(train.py)"]
    D --> F["Rendering System<br>(render.py)"]
    D --> G["Dataset Loading<br>(datasets.py)"]
    D --> H["Model Construction<br>(models.py)"]
```

Sources: [internal/configs.py:183-192](), [README.md:46-53]()

The main configuration class `Config` is defined in `internal/configs.py` and contains numerous parameters that control all aspects of MultiNeRF's behavior.

## Configuration Parameters and Code Mapping

The `Config` class defines parameters for datasets, training, rendering, and models. Each parameter directly corresponds to specific functionality in the codebase.

```mermaid
flowchart TD
    A["Config Class<br>(internal/configs.py)"] --> B["Dataset Parameters"]
    A --> C["Training Parameters"]
    A --> D["Rendering Parameters"]
    A --> E["Model Parameters"]
    
    B --> B1["dataset_loader: str = 'llff'<br>batching: str = 'all_images'<br>batch_size: int = 16384<br>factor: int = 0"]
    C --> C1["max_steps: int = 250000<br>lr_init: float = 0.002<br>lr_final: float = 0.00002<br>checkpoint_every: int = 25000"]
    D --> D1["render_path: bool = False<br>render_dir: Optional[str] = None<br>render_video_fps: int = 60<br>render_path_frames: int = 120"]
    E --> E1["Via gin bindings:<br>PropMLP.net_depth<br>NerfMLP.net_width<br>etc."]
```

Sources: [internal/configs.py:45-163]()

### Key Configuration Parameters

| Category | Parameter | Description | Default Value |
|----------|-----------|-------------|---------------|
| Dataset | dataset_loader | Type of dataset loader | 'llff' |
| Dataset | batch_size | Number of rays/pixels per batch | 16384 |
| Dataset | factor | Image downsample factor (0=no downsampling) | 0 |
| Training | max_steps | Total optimization steps | 250000 |
| Training | lr_init | Initial learning rate | 0.002 |
| Training | lr_final | Final learning rate | 0.00002 |
| Training | checkpoint_every | Steps between saving checkpoints | 25000 |
| Rendering | render_path | Whether to render a camera path | False |
| Rendering | render_video_fps | Video framerate | 60 |
| Rendering | render_path_frames | Number of frames in render path | 120 |

Sources: [internal/configs.py:49-161]()

## Methods for Creating Custom Configurations

There are three primary ways to create custom configurations in MultiNeRF:

### 1. Creating a New .gin File

You can create a new `.gin` file in the `configs/` directory with your custom parameters:

```
# my_custom_config.gin
Config.batch_size = 8192
Config.render_chunk_size = 8192
Config.factor = 0  # No downsampling
Config.lr_init = 1e-3
Config.lr_final = 1e-5

PropMLP.net_depth = 4
PropMLP.net_width = 256

NerfMLP.net_depth = 8
NerfMLP.net_width = 512
```

Sources: [configs/debug.gin:1-18](), [README.md:46-53]()

### 2. Modifying Configurations via Command Line

You can override specific parameters using the `--gin_bindings` flag:

```bash
python -m train \
  --gin_configs=configs/360.gin \
  --gin_bindings="Config.batch_size = 4096" \
  --gin_bindings="Config.max_steps = 500000" \
  --gin_bindings="Config.lr_init = 0.001" \
  --logtostderr
```

Sources: [README.md:73-78](), [internal/configs.py:176-180]()

### 3. Combining Multiple Configuration Files

You can combine multiple configuration files by listing them all in the `--gin_configs` flag:

```bash
python -m train \
  --gin_configs=configs/360.gin,configs/debug.gin \
  --logtostderr
```

Parameters in later files override those in earlier files if conflicts exist.

Sources: [internal/configs.py:185-186]()

## Common Configuration Examples

### Low-Memory Configuration

For systems with limited GPU memory:

```
# Low-memory configuration
Config.batch_size = 2048
Config.render_chunk_size = 2048
Config.factor = 4  # Downsample images by 4x

PropMLP.net_depth = 2
PropMLP.net_width = 64

NerfMLP.net_depth = 4
NerfMLP.net_width = 128
```

Sources: [configs/debug.gin:1-18](), [README.md:55-60]()

### High-Quality Rendering Configuration

For final high-quality renderings:

```
# High-quality configuration
Config.batch_size = 16384
Config.render_chunk_size = 16384
Config.factor = 0  # No downsampling

PropMLP.net_depth = 4
PropMLP.net_width = 256

NerfMLP.net_depth = 8
NerfMLP.net_width = 512

Config.render_video_fps = 60
Config.render_video_crf = 10  # Lower CRF means higher quality
Config.render_path_frames = 240  # More frames for smoother video
```

Sources: [internal/configs.py:136-140]()

### RawNeRF Mode Configuration

For raw image processing:

```
# RawNeRF configuration
Config.rawnerf_mode = True
Config.exposure_percentile = 97.0
Config.apply_bayer_mask = True
Config.autoexpose_renders = True
```

Sources: [internal/configs.py:164-172]()

## Advanced Configuration Techniques

### Weight Decay Regularization

You can apply weight decay regularization to specific layers of the model using the `weight_decay_mults` parameter:

```python
Config.weight_decay_mults = {
    'NerfMLP_0': 0.00001,  # Apply weight decay to all NerfMLP parameters
    'PropMLP_0/Dense_0': 0.001,  # Apply weight decay to first layer of PropMLP
}
```

Sources: [internal/configs.py:106-113]()

### Custom Learning Rate Schedule

You can customize the learning rate schedule with these parameters:

```python
Config.lr_init = 0.002       # Initial learning rate
Config.lr_final = 0.00002    # Final learning rate
Config.lr_delay_steps = 512  # Number of "warmup" steps
Config.lr_delay_mult = 0.01  # Reduction during warmup
```

The learning rate follows a schedule that starts at `lr_init * lr_delay_mult`, increases to `lr_init`, and then decays to `lr_final` over the course of training.

Sources: [internal/configs.py:115-118]()

## Configuration Loading and Saving Process

The configuration system loads and saves configurations through the `load_config()` function:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant LC as "configs.load_config()"
    participant Gin as "gin.parse_config_files_and_bindings()"
    participant Config as "Config Object"
    participant System as "Training/Rendering System"
    
    CLI->>LC: Pass --gin_configs, --gin_bindings
    LC->>Gin: Parse configuration files and bindings
    Gin->>Config: Apply parameter values
    LC->>LC: Save config.gin to checkpoint_dir
    LC->>System: Return Config object
```

The current configuration is automatically saved to `config.gin` in the checkpoint directory when training starts, which allows you to reproduce experiments exactly.

Sources: [internal/configs.py:183-192]()

## Conclusion

Creating custom configurations in MultiNeRF allows you to tailor the system to your specific needs, whether you're optimizing for memory usage, rendering quality, or training speed. By understanding the available parameters and how to override them, you can maximize the performance of MultiNeRF for your hardware and use case.

When creating custom configurations, remember to consider the trade-offs between quality, memory usage, and training time. For instance, a higher batch size can lead to more stable training but requires more memory, while a higher factor value reduces memory usage but may decrease final quality.

---

# Page: Preprocessing Tools

# Preprocessing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/local_colmap_and_resize.sh](scripts/local_colmap_and_resize.sh)

</details>



This page documents the preprocessing tools available in the MultiNeRF repository that help prepare raw image data for training NeRF models. These tools focus on two main preprocessing tasks: camera pose estimation using COLMAP and image preparation (resizing). For information about actually using these preprocessed datasets during training, see [Using Custom Datasets](#2.3).

## Overview

Before training a Neural Radiance Field (NeRF) on a set of captured images, two critical preprocessing steps must be performed:

1. **Camera pose estimation**: Calculate the position and orientation of the camera for each input image
2. **Image resizing**: Create multiple resolution versions of the input images to support multi-resolution training

The MultiNeRF repository provides tools that automate these preprocessing steps, primarily through the `local_colmap_and_resize.sh` script.

```mermaid
flowchart TD
    A["Raw Images"] --> B["local_colmap_and_resize.sh"]
    B --> C["Camera Poses (COLMAP)"]
    B --> D["Multi-resolution Images"]
    
    C --> E["Dataset Ready for Training"]
    D --> E
    
    E --> F["MultiNeRF Training"]
```

Sources: [README.md:62-91](), [scripts/local_colmap_and_resize.sh:1-93]()

## COLMAP Integration

The preprocessing tools integrate [COLMAP](https://colmap.github.io/), an open-source Structure-from-Motion (SfM) pipeline, to reconstruct camera poses from input images.

### COLMAP Workflow

The COLMAP integration follows these steps:

```mermaid
flowchart TD
    A["Input Images"] --> B["Feature Extraction"]
    B --> C["Feature Matching"]
    C --> D["Bundle Adjustment"]
    D --> E["Sparse Reconstruction"]
    
    subgraph "COLMAP Pipeline"
        B
        C
        D
    end
    
    F["colmap feature_extractor"] --> B
    G["colmap exhaustive_matcher"] --> C
    H["colmap mapper"] --> D
```

1. **Feature extraction**: Extract SIFT features from all images
2. **Feature matching**: Match features between image pairs
3. **Bundle adjustment**: Solve for camera parameters and sparse 3D points

This process results in camera parameters (intrinsics and extrinsics) stored in the COLMAP sparse reconstruction format.

Sources: [scripts/local_colmap_and_resize.sh:29-62]()

### Camera Models

The preprocessing script supports different camera models through COLMAP:

| Camera Model | Description | Use Case |
| --- | --- | --- |
| OPENCV | Perspective pinhole camera with radial and tangential distortion | Default, works for most standard cameras |
| OPENCV_FISHEYE | Fisheye camera model | Better for wide-angle/fisheye lenses |

You can specify the camera model when running the preprocessing script:

```
bash scripts/local_colmap_and_resize.sh my_dataset_dir OPENCV_FISHEYE
```

Sources: [README.md:101-106](), [scripts/local_colmap_and_resize.sh:22]()

### Large Dataset Handling

For datasets with more than ~500 images, the script includes a commented-out alternative to the exhaustive matcher - the vocabulary tree matcher. This is more efficient for large datasets but requires downloading an external vocabulary tree file.

Sources: [scripts/local_colmap_and_resize.sh:43-50]()

## Image Preparation

After calculating camera poses, the preprocessing script creates multiple downsampled versions of the original images:

```mermaid
flowchart LR
    A["Original Images\n(images/)"] --> B["2× Downsampled\n(images_2/)"]
    A --> C["4× Downsampled\n(images_4/)"]
    A --> D["8× Downsampled\n(images_8/)"]
    
    B -- "mogrify -resize 50%" --> B
    C -- "mogrify -resize 25%" --> C
    D -- "mogrify -resize 12.5%" --> D
```

These downsampled versions serve several purposes:
- Allow training at lower resolutions for faster iteration
- Enable progressive training from coarse to fine detail
- Support multi-resolution techniques in mip-NeRF 360

The resizing is performed using the `mogrify` command (part of ImageMagick) with parallel processing to speed up the operation.

Sources: [README.md:100-101](), [scripts/local_colmap_and_resize.sh:75-93]()

## File Structure

The preprocessing tools expect and produce a specific file structure:

```mermaid
flowchart TD
    A["my_dataset_dir/"] --> B["images/"]
    A --> C["images_2/"]
    A --> D["images_4/"]
    A --> E["images_8/"]
    A --> F["sparse/0/"]
    A --> G["database.db"]
    
    B --> B1["image1.jpg"]
    B --> B2["image2.jpg"]
    B --> B3["..."]
    
    F --> F1["cameras.bin"]
    F --> F2["images.bin"]
    F --> F3["points3D.bin"]
    
    subgraph "Input (Required)"
        B
    end
    
    subgraph "Output (Generated)"
        C
        D
        E
        F
        G
    end
```

**Required input**:
- `my_dataset_dir/images/` - Directory containing all original input images

**Generated output**:
- `my_dataset_dir/sparse/0/` - COLMAP sparse reconstruction (camera parameters)
- `my_dataset_dir/images_2/` - 2× downsampled images
- `my_dataset_dir/images_4/` - 4× downsampled images
- `my_dataset_dir/images_8/` - 8× downsampled images
- `my_dataset_dir/database.db` - COLMAP database file

Sources: [README.md:110-114](), [scripts/local_colmap_and_resize.sh:30-93]()

## Using the Preprocessing Tools

### Prerequisites

Before using the preprocessing tools, ensure you have:
1. COLMAP installed and accessible in your PATH
2. ImageMagick installed (for the `mogrify` command)
3. A collection of images of a scene from different viewpoints

Sources: [README.md:94-96]()

### Running the Preprocessing Script

1. Create a directory for your dataset:
   ```
   mkdir -p my_dataset_dir/images
   ```

2. Copy your images to the images directory:
   ```
   cp /path/to/your/images/* my_dataset_dir/images/
   ```

3. Run the preprocessing script:
   ```
   bash scripts/local_colmap_and_resize.sh my_dataset_dir
   ```

4. Optionally specify a different camera model:
   ```
   bash scripts/local_colmap_and_resize.sh my_dataset_dir OPENCV_FISHEYE
   ```

Sources: [README.md:65-70](), [scripts/local_colmap_and_resize.sh:17-22]()

### GPU Acceleration

By default, the script uses GPU acceleration for COLMAP processing. If you don't have a GPU or experience issues, you can disable GPU acceleration by setting `USE_GPU=0` in the script.

Sources: [scripts/local_colmap_and_resize.sh:18]()

## Integration with Training Pipeline

After preprocessing, the dataset is ready to be used for training a NeRF model. The LLFF dataset loader in MultiNeRF automatically recognizes and loads datasets in this format.

```mermaid
flowchart LR
    A["Preprocessing\nlocal_colmap_and_resize.sh"] --> B["Preprocessed Dataset"]
    
    B --> C["Dataset Loader\n(internal/datasets.py)"]
    C --> D["LLFF Loader"]
    
    D --> E["Camera Poses\ncamtoworlds"]
    D --> F["Camera Intrinsics\npixtocams"]
    D --> G["Multi-resolution Images\nimages"]
    
    E --> H["Training Loop\n(train.py)"]
    F --> H
    G --> H
```

The main components that interact with the preprocessed data:

1. **LLFF Dataset Loader**: Loads COLMAP-processed datasets
2. **Camera Utils**: Converts between different camera conventions and formats
3. **Training System**: Uses the preprocessed data to generate rays for NeRF training

Sources: [README.md:146-148](), [README.md:71-91]()

## Customization Options

### Alternative Camera Models

Different camera models can be specified as the second argument to the preprocessing script:
```
bash scripts/local_colmap_and_resize.sh my_dataset_dir CAMERA_MODEL
```

Where `CAMERA_MODEL` can be any model supported by COLMAP, such as:
- `OPENCV` (default)
- `OPENCV_FISHEYE`
- `PINHOLE`
- `SIMPLE_PINHOLE`

Sources: [README.md:101-106](), [scripts/local_colmap_and_resize.sh:22]()

### Image Undistortion

The script includes a commented-out section for image undistortion, which can be used to undistort images into ideal pinhole camera images. This is not enabled by default but can be uncommented if needed.

Sources: [scripts/local_colmap_and_resize.sh:67-73]()

### Alternative Matching Methods

For large datasets (>500 images), the exhaustive matcher may be too slow. The script includes a commented-out alternative using the vocabulary tree matcher:

```
VOCABTREE_PATH=/path/to/vocab_tree_flickr100K_words32K.bin
colmap vocab_tree_matcher \
    --database_path "$DATASET_PATH"/database.db \
    --VocabTreeMatching.vocab_tree_path $VOCABTREE_PATH \
    --SiftMatching.use_gpu "$USE_GPU"
```

You need to download the vocabulary tree file separately and update the path.

Sources: [README.md:108-109](), [scripts/local_colmap_and_resize.sh:43-50]()

## Troubleshooting

### Common Issues

1. **COLMAP fails to reconstruct camera poses**:
   - Ensure images have sufficient overlap
   - Try using a different camera model
   - For texture-poor scenes, consider adding more textured objects temporarily

2. **Image resizing fails**:
   - Verify that ImageMagick is installed
   - Check that you have write permissions to the dataset directory

3. **Not enough images**:
   - NeRF typically works best with at least 20-30 images of a scene
   - For sparse captures, consider using the configurations designed for sparse inputs

Sources: [README.md:94-109]()

---

# Page: COLMAP Integration

# COLMAP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/datasets.py](internal/datasets.py)
- [scripts/local_colmap_and_resize.sh](scripts/local_colmap_and_resize.sh)

</details>



## Purpose and Scope

This document explains how the MultiNeRF repository integrates with COLMAP, an open-source Structure-from-Motion (SfM) software that estimates camera poses from input images. COLMAP serves as a critical preprocessing step for NeRF training, providing accurate camera position and orientation information required for ray generation. This page covers the preprocessing pipeline that uses COLMAP, the integration of COLMAP data into the dataset loading system, and how camera parameters are extracted and converted to the format needed by NeRF.

For information on general image preparation beyond COLMAP, see [Image Preparation](#5.2).

## COLMAP Processing Pipeline

COLMAP processes a collection of images to reconstruct camera poses and scene geometry. The repository provides a script that automates this pipeline:

```mermaid
flowchart LR
    subgraph "COLMAP Pipeline"
        A["Input Images"] --> B["Feature Extraction"]
        B --> C["Feature Matching"]
        C --> D["Bundle Adjustment"]
        D --> E["Camera Poses & Sparse Point Cloud"]
    end
    
    E --> F["NeRFSceneManager"]
    F --> G["NeRF Dataset Loader"]
    
    A --> H["Image Resizing"]
    H --> I["Multi-resolution Image Sets"]
    I --> G
```

The `local_colmap_and_resize.sh` script handles both the COLMAP processing and image resizing:

1. **Feature Extraction**: Extracts SIFT features from all images
2. **Feature Matching**: Performs exhaustive matching between features
3. **Bundle Adjustment**: Optimizes camera parameters and 3D points
4. **Image Resizing**: Creates multiple resolution versions of the images for multi-scale training

Sources: [scripts/local_colmap_and_resize.sh:27-63](), [scripts/local_colmap_and_resize.sh:75-93]()

## Running COLMAP with the Script

The repository includes a script that automates the COLMAP pipeline and image resizing:

```bash
./scripts/local_colmap_and_resize.sh /path/to/dataset OPENCV
```

The first parameter is the path to the dataset with images in a subdirectory called `images/`. The second parameter specifies the camera model (typically `OPENCV` for perspective cameras or `OPENCV_FISHEYE` for fisheye cameras).

The script:
1. Creates a COLMAP database and extracts features
2. Performs exhaustive feature matching
3. Runs the COLMAP mapper to estimate camera poses
4. Creates resized versions of the images (50%, 25%, and 12.5% of original size)

Sources: [scripts/local_colmap_and_resize.sh:29-62](), [scripts/local_colmap_and_resize.sh:77-93]()

## NeRFSceneManager: Processing COLMAP Data

COLMAP's output needs to be converted into a format usable by NeRF. The `NeRFSceneManager` class extends `pycolmap.SceneManager` to handle this conversion:

```mermaid
classDiagram
    class SceneManager {
        +load_cameras()
        +load_images()
        +load_points3D()
    }
    
    class NeRFSceneManager {
        +process() Tuple[names, poses, pixtocam, params, camtype]
    }
    
    SceneManager <|-- NeRFSceneManager
    
    note for NeRFSceneManager "Converts COLMAP coordinate system\nto NeRF coordinate system"
```

The `process` method in `NeRFSceneManager` performs several critical conversions:

1. Loads cameras and images from COLMAP output
2. Extracts camera intrinsic parameters (focal lengths, principal point)
3. Computes pixel-to-camera transformation matrices
4. Extracts extrinsic matrices in world-to-camera format
5. Converts these to camera-to-world matrices required by NeRF
6. Transforms coordinates from COLMAP's system (right, down, forward) to NeRF's system (right, up, backward)
7. Extracts appropriate distortion parameters based on the camera model

Sources: [internal/datasets.py:55-149]()

## Camera Models and Distortion Parameters

COLMAP supports multiple camera models with different distortion parameters. The `NeRFSceneManager` extracts and processes these parameters based on the camera type:

| COLMAP Camera Type | Description | Distortion Parameters |
|--------------------|-------------|----------------------|
| SIMPLE_PINHOLE | Basic pinhole model | None |
| PINHOLE | Pinhole with different fx, fy | None |
| SIMPLE_RADIAL | Radial distortion (one parameter) | k1 |
| RADIAL | Radial distortion (two parameters) | k1, k2 |
| OPENCV | OpenCV's camera model | k1, k2, p1, p2 |
| OPENCV_FISHEYE | OpenCV's fisheye model | k1, k2, k3, k4 |

The camera type determines the projection type (perspective or fisheye) and distortion parameters that will be used during ray casting.

Sources: [internal/datasets.py:111-147]()

## Integration with Dataset Loading

The COLMAP data is integrated into the dataset loading pipeline, primarily in the `LLFF` dataset class:

```mermaid
flowchart TD
    A["Dataset Directory"] --> B{"Check for COLMAP data"}
    B -->|"COLMAP data found"| C["NeRFSceneManager.process()"]
    B -->|"No COLMAP data"| D["Try to load Blender/NGP format"]
    
    C --> E["Extract Image Names"]
    C --> F["Extract Camera Poses"]
    C --> G["Extract Intrinsic Matrices"]
    C --> H["Extract Distortion Parameters"]
    
    E --> I["Dataset Creation"]
    F --> I
    G --> I
    H --> I
    D --> I
    
    I --> J["Ray Generation for Training"]
```

The `LLFF` dataset class checks for COLMAP data in the `sparse/0/` directory and processes it using `NeRFSceneManager.process()`. If COLMAP data isn't found, it attempts to load poses from a Blender/NGP format file.

Sources: [internal/datasets.py:563-717]()

## Coordinate System Conversion

A critical aspect of the COLMAP integration is converting between coordinate systems:

```mermaid
graph TD
    subgraph "COLMAP Coordinate System"
        A["X: Right"]
        B["Y: Down"]
        C["Z: Forward"]
    end
    
    subgraph "NeRF Coordinate System"
        D["X: Right"]
        E["Y: Up"]
        F["Z: Backward"]
    end
    
    G["Transformation Matrix: diag([1, -1, -1, 1])"]
    
    A --> D
    B --> E
    C --> F
    G --> |"Applies coordinate conversion"| H["poses = poses @ np.diag([1, -1, -1, 1])"]
```

COLMAP uses a right-handed coordinate system with Z pointing forward, while NeRF uses a coordinate system with Y pointing up and Z pointing backward. The conversion is done by flipping the Y and Z axes.

Sources: [internal/datasets.py:108-109]()

## Usage in Dataset Loading

When loading a dataset, the `load_dataset` function dynamically selects the appropriate dataset class based on the configuration:

```python
def load_dataset(split, train_dir, config):
  dataset_dict = {
      'blender': Blender,
      'llff': LLFF,
      'tat_nerfpp': TanksAndTemplesNerfPP,
      'tat_fvs': TanksAndTemplesFVS,
      'dtu': DTU,
  }
  return dataset_dict[config.dataset_loader](split, train_dir, config)
```

For datasets formatted like LLFF (Local Light Field Fusion), the COLMAP integration is used to load camera poses and intrinsics.

Sources: [internal/datasets.py:43-52]()

## Troubleshooting COLMAP Integration

Common issues with COLMAP integration include:

1. **Failed Reconstruction**: If COLMAP fails to reconstruct camera poses, ensure you have enough overlapping images from different viewpoints.

2. **Camera Model Selection**: Different camera types require different COLMAP models:
   - Regular lenses: Use `OPENCV` camera model
   - Fisheye lenses: Use `OPENCV_FISHEYE` model

3. **Scale Ambiguity**: COLMAP reconstructions have arbitrary scale. For forward-facing scenes, the code rescales according to a default depth factor.

4. **Missing COLMAP Data**: If COLMAP data is missing, the code attempts to fall back to Blender/NGP format pose data.

Sources: [internal/datasets.py:582-587](), [scripts/local_colmap_and_resize.sh:22]()

## Summary

COLMAP integration provides essential camera pose information for NeRF training. The process involves:

1. Running COLMAP to extract camera poses from input images
2. Processing COLMAP output to convert to NeRF's coordinate system
3. Extracting camera intrinsics and distortion parameters
4. Creating multi-resolution image pyramids for training
5. Integrating this information into the dataset loading pipeline

This integration allows MultiNeRF to work with real-world captured images by automatically estimating the camera parameters needed for accurate scene reconstruction.

Sources: [internal/datasets.py:55-149](), [scripts/local_colmap_and_resize.sh:27-93]()

---

# Page: Image Preparation

# Image Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/local_colmap_and_resize.sh](scripts/local_colmap_and_resize.sh)

</details>



This page documents the image preparation process used to preprocess images for training MultiNeRF models. It covers image resizing operations and how they integrate with the COLMAP-based pose estimation workflow. For details on COLMAP integration itself, see [COLMAP Integration](#5.1).

## Purpose and Workflow

Before training a MultiNeRF model, input images must be prepared appropriately. This preparation process includes:

1. Running COLMAP to estimate camera poses (covered in [COLMAP Integration](#5.1))
2. Creating multiple resolution versions of the original images for multi-scale training

The image preparation workflow is an essential preprocessing step that enables MultiNeRF to efficiently train on images of varying resolutions.

```mermaid
flowchart TD
    A["Raw Images"] --> B["COLMAP Processing"]
    B --> C["Camera Poses (.bin/.txt)"]
    A --> D["Image Resizing"]
    D --> E["Multi-resolution Images"]
    C --> F["Training Pipeline"]
    E --> F
    F --> G["Trained NeRF Model"]

    subgraph "Image Preparation"
        B
        D
    end
```

**Diagram: Image Preparation Workflow in MultiNeRF**

Sources: [README.md:94-109](), [scripts/local_colmap_and_resize.sh:75-93]()

## Multi-Resolution Image Creation

MultiNeRF creates multiple resolution versions of the input images to enable efficient training at different scales. The standard process generates three additional resolution sets:

- `images_2`: 50% of original resolution (0.5× scale)
- `images_4`: 25% of original resolution (0.25× scale)
- `images_8`: 12.5% of original resolution (0.125× scale)

This multi-resolution approach provides several benefits:
1. Allows for progressive training from low to high resolution
2. Enables the MipNeRF approach to handle multi-scale features
3. Improves memory efficiency during training by using appropriate resolution levels

```mermaid
flowchart LR
    subgraph "Original Images"
        A["images/
        (100% resolution)"]
    end

    subgraph "Resized Versions"
        B["images_2/
        (50% resolution)"]
        C["images_4/
        (25% resolution)"]
        D["images_8/
        (12.5% resolution)"]
    end

    A --> B
    A --> C
    A --> D
```

**Diagram: Multi-Resolution Image Directory Structure**

Sources: [scripts/local_colmap_and_resize.sh:75-93]()

## Resizing Implementation

The image resizing is implemented in the `local_colmap_and_resize.sh` script using the `mogrify` command from ImageMagick. The script:

1. Creates copies of the original `images` directory
2. Applies different resize percentages to each copy
3. Processes images in parallel for efficiency

The actual resizing uses this pattern:
```
ls | xargs -P 8 -I {} mogrify -resize XX% {}
```

Where `-P 8` enables parallel processing with 8 simultaneous jobs, and `XX%` is the resize percentage (50%, 25%, or 12.5%).

Sources: [scripts/local_colmap_and_resize.sh:77-93]()

## Directory Structure

When running the image preparation script, you should have the following directory structure before starting:

```mermaid
flowchart TD
    A["dataset_directory/"] --> B["images/"]
    B --> C["image1.jpg, image2.jpg, etc."]
```

After running the complete preparation script, the directory structure will be:

```mermaid
flowchart TD
    A["dataset_directory/"] --> B["images/"]
    A --> C["images_2/"]
    A --> D["images_4/"]
    A --> E["images_8/"]
    A --> F["sparse/0/"]
    A --> G["database.db"]
    
    B --> H["original images
    (100% resolution)"]
    C --> I["resized images
    (50% resolution)"]
    D --> J["resized images
    (25% resolution)"]
    E --> K["resized images
    (12.5% resolution)"]
    F --> L["cameras.bin
    images.bin
    points3D.bin"]
```

**Diagram: Directory Structure Before and After Image Preparation**

Sources: [README.md:109-116](), [scripts/local_colmap_and_resize.sh:1-93]()

## Using the Provided Script

MultiNeRF provides the `scripts/local_colmap_and_resize.sh` script that combines COLMAP processing and image resizing in one operation.

### Usage

```
bash scripts/local_colmap_and_resize.sh DATA_DIR [CAMERA_MODEL]
```

Parameters:
- `DATA_DIR`: Path to your dataset directory containing an `images/` folder
- `CAMERA_MODEL`: (Optional) COLMAP camera model to use (defaults to `OPENCV`)

### Camera Models

The script supports different camera models:
- `OPENCV`: Standard perspective camera (default)
- `OPENCV_FISHEYE`: For fisheye lenses

Example:
```
bash scripts/local_colmap_and_resize.sh my_dataset_dir OPENCV_FISHEYE
```

Sources: [README.md:96-102](), [scripts/local_colmap_and_resize.sh:17-22]()

## Integration with Dataset Loading

After image preparation, the MultiNeRF dataset system (`internal/datasets.py`) can use the multi-resolution images by setting the `Config.factor` parameter during training:

- `factor=1`: Uses original resolution images from `images/`
- `factor=2`: Uses half-resolution images from `images_2/`
- `factor=4`: Uses quarter-resolution images from `images_4/`
- `factor=8`: Uses 1/8-resolution images from `images_8/`

The LLFF dataset loader (used for COLMAP-processed data) will automatically choose the appropriate image directory based on the factor value.

```mermaid
graph TD
    A["Config.factor"] --> B{"Select Images Directory"}
    B -->|"factor=1"| C["images/"]
    B -->|"factor=2"| D["images_2/"]
    B -->|"factor=4"| E["images_4/"]
    B -->|"factor=8"| F["images_8/"]
    
    C --> G["Dataset.images"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Dataset._make_ray_batch()"]
    H --> I["Training loop"]
```

**Diagram: Image Resolution Selection in Dataset Loading**

Sources: [README.md:101-102](), [README.md:146-148]()

## Memory Considerations

For scenes with high-resolution images, using lower resolution versions can significantly reduce memory usage during training. The README mentions that you may need to adjust batch sizes to avoid out-of-memory errors, and using a higher `factor` value (i.e., lower resolution images) can help with this issue.

When reducing resolution, you may want to:
1. Increase the number of training iterations
2. Decrease the learning rate proportionally

This helps maintain training quality while using less memory.

Sources: [README.md:55-60]()

## Manual Image Preparation

If you want to prepare images manually instead of using the provided script, you can:

1. Create the directory structure as shown above
2. Use any image resizing tool to create the multiple resolution versions
3. Run COLMAP separately to generate the camera poses

What's crucial is maintaining the exact directory structure expected by the dataset loader:
- `dataset_dir/images/` (original images)
- `dataset_dir/images_2/`, `dataset_dir/images_4/`, `dataset_dir/images_8/` (resized versions)
- `dataset_dir/sparse/0/` (COLMAP output)

This will ensure compatibility with the MultiNeRF dataset loading system.

Sources: [README.md:109-116]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/robustnerf.py](internal/robustnerf.py)

</details>



This document provides a technical overview of advanced features implemented in the MultiNeRF repository. These techniques enhance the basic NeRF implementation with sophisticated algorithms that improve rendering quality, training robustness, and specialized capabilities. For information about dataset preparation or basic training procedures, see [Getting Started](#2).

## RobustNeRF Masking

RobustNeRF masking is a technique for handling outliers in training data by identifying and excluding pixels that have high reconstruction error. This feature is particularly useful when dealing with real-world datasets that may contain artifacts, occlusions, or moving objects.

```mermaid
flowchart TD
    A["Input Errors"] --> B["Compute Error Per Pixel"]
    B --> C["Identify Inlier Pixels"]
    C --> D["Apply Smoothing Filter"]
    D --> E["Identify Inlier Patches"]
    E --> F["Combine Criteria"]
    F --> G["Output Mask"]
```

### Implementation Details

The RobustNeRF masking system is implemented in `robustnerf_mask()` function in `internal/robustnerf.py`. The procedure works as follows:

1. **Error Computation**: Calculate mean error per pixel from the per-subpixel errors
2. **Inlier Detection**: Identify inlier pixels where error is below a threshold
3. **Neighborhood Smoothing**: Apply a box filter to detect pixels with inlier neighbors
4. **Inner Patch Analysis**: Determine if the inner patch of pixels is mostly inliers
5. **Mask Generation**: Combine the inlier criteria to create a binary mask for training

Key configuration parameters include:
- `robustnerf_inlier_quantile`: Sets threshold for identifying inlier pixels
- `robustnerf_smoothed_filter_size`: Size of the smoothing filter (default: 3x3)
- `robustnerf_inner_patch_size`: Size of the inner patch to evaluate
- `robustnerf_inner_patch_inlier_quantile`: Percentage of patch required to be inliers

The mask excludes outlier pixels from contributing to the loss during training, making the model more robust to inconsistencies in the data.

Sources: [internal/robustnerf.py:8-116]()

## Geometric Primitives and Gaussian Rendering

The MultiNeRF codebase implements advanced geometric primitives and Gaussian rendering techniques that enhance the representation and rendering capabilities of the system.

```mermaid
flowchart LR
    A["Ray Input"] --> B["GeoPoly Module"]
    B --> C["Geometric Primitive\nRepresentation"]
    C --> D["Gaussian\nApproximation"]
    D --> E["Enhanced Volume\nRendering"]
    
    subgraph "Code Implementation"
        B1["internal/geopoly.py"]
        C1["Geometric Primitive\nClasses"]
        D1["Rendering Functions"]
    end
    
    B --> B1
    C --> C1
    D --> D1
```

### Geometric Primitives

Geometric primitives provide an efficient representation for certain scene elements, particularly for shapes that can be well approximated with simple geometry. The `internal/geopoly.py` module implements these primitives, which are used by the main NeRF model during rendering.

These primitives help the model to better represent sharp geometric features in the scene, which traditional neural representations might struggle with. They can also improve rendering efficiency for portions of the scene that don't require the full expressive power of a neural field.

### Gaussian Rendering

Gaussian rendering techniques use Gaussian approximations to implement efficient and high-quality rendering. This approach is particularly useful for:

1. Anti-aliasing through scale-aware rendering
2. Efficiently representing volumetric effects
3. Improving rendering quality for scenes with complex lighting

The integration between geometric primitives and Gaussian rendering enables the MultiNeRF system to achieve high-quality results for a wide variety of scenes.

Sources: Based on section 6.1 in the documentation schema and references in the system architecture diagram

## Step Functions for NeRF

Step functions are a critical component in the MultiNeRF implementation that enable the system to model discontinuities and sharp features in density and appearance.

```mermaid
flowchart TD
    A["Ray Sampling"] --> B["Position Encoding"]
    B --> C["NerfMLP"]
    C --> D["Raw Density Values"]
    D --> E["Step Function\nProcessing"]
    E --> F["Final Density Values"]
    F --> G["Volume Rendering"]
    
    subgraph "StepFun Module Implementation"
        E1["internal/stepfun.py"]
        E2["Density Integration"]
        E3["Piecewise Constant\nRepresentation"]
    end
    
    E --> E1
    E --> E2
    E --> E3
```

### Implementation Details

The step function module (`internal/stepfun.py`) provides utilities for processing piecewise constant functions that represent density along rays. These functions are critical for:

1. **Handling Discontinuities**: Properly representing sharp boundaries between objects
2. **Density Integration**: Efficiently integrating density values for volume rendering
3. **Sampling Strategies**: Supporting advanced importance sampling techniques

Step functions allow the model to efficiently represent complex scenes with sharp features, which is particularly important for architectural scenes and objects with well-defined boundaries.

The integration of step functions with the main NeRF model architecture happens in the volume rendering process, where density values along rays are processed to produce the final rendered image.

Sources: Based on section 6.2 in the documentation schema and references in the system architecture diagram

## Integration of Advanced Features

These advanced features work together to enhance the capabilities of the MultiNeRF system:

```mermaid
flowchart TD
    A["Input Data"] --> B["Dataset System"]
    B --> C["Ray Generation"]
    C --> D["NeRF Model Pipeline"]
    
    subgraph "NeRF Model Pipeline"
        D1["PropMLP"]
        D2["Sampling"]
        D3["NerfMLP"]
        D4["Rendering"]
    end
    
    D --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    
    E["RobustNeRF\n(robustnerf.py)"] --> F["Training Process"]
    F --> D
    
    G["Geometric Primitives\n(geopoly.py)"] --> D3
    G --> D4
    
    H["Step Functions\n(stepfun.py)"] --> D2
    H --> D4
    
    D4 --> I["Final Output"]
```

### Feature Applications

The following table summarizes when and how to use these advanced features:

| Feature | When to Use | Configuration Parameter | Default Setting |
|---------|-------------|-------------------------|----------------|
| RobustNeRF Masking | Datasets with outliers, occlusions, or moving objects | `enable_robustnerf_loss` | `False` |
| Geometric Primitives | Scenes with sharp geometric features | Used internally | Always enabled |
| Step Functions | All scenes (core component) | Used internally | Always enabled |

These advanced features represent some of the key innovations that make MultiNeRF a powerful system for novel view synthesis across a wide range of scenarios.

Sources: [internal/robustnerf.py:8-116](), System architecture diagrams

---

# Page: Geometric Primitives and Gaussian Rendering

# Geometric Primitives and Gaussian Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/geopoly_test.py](tests/geopoly_test.py)
- [tests/render_test.py](tests/render_test.py)

</details>



## Purpose and Scope

This document details the geometric primitives and Gaussian rendering techniques used in the MultiNeRF codebase. It explains how 3D volumes along rays are approximated using Gaussian distributions to enable efficient rendering. These techniques are foundational to the Mip-NeRF 360 approach, helping to address aliasing issues present in traditional NeRF methods by modeling rays as volumetric cones rather than infinitesimally thin lines.

For information about the step functions used alongside these techniques, see [Step Functions for NeRF](#6.2).

## Overview of Geometric Primitives

MultiNeRF uses geometric primitives to represent the volumes sampled along rays during rendering. These primitives are then converted to Gaussian distributions to enable efficient integration during the rendering process.

```mermaid
flowchart LR
    A["Ray"] --> B["Sampling Points"]
    B --> C["Geometric Primitives"]
    C --> D["Gaussian Representations"]
    D --> E["Volume Rendering"]
    
    subgraph "Ray Representation"
        A
        B
    end
    
    subgraph "Volume Approximation"
        C
        D
    end
```

**Diagram: Ray volumes to Gaussian process flow**

Sources: [tests/render_test.py:66-93](), [tests/render_test.py:148-182]()

### Key Primitives

Two primary geometric primitives are used in the codebase:

1. **Conical Frustums**: Truncated cones that represent the volume of a ray as it extends from the camera. They account for the fact that rays spread out as they travel farther from their origin.

2. **Cylinders**: Cylindrical volumes used as an alternative representation for ray segments, with a constant radius throughout the segment.

```mermaid
flowchart TD
    subgraph "Conical Frustum Parameters"
        d["Direction Vector (d)"]
        t0["Near Distance (t0)"]
        t1["Far Distance (t1)"]
        r["Base Radius (r)"]
    end
    
    subgraph "Cylinder Parameters"
        dc["Direction Vector (d)"]
        t0c["Near Distance (t0)"]
        t1c["Far Distance (t1)"]
        rc["Radius (r)"]
    end
```

**Diagram: Parameters defining geometric primitives**

Sources: [tests/render_test.py:122-145](), [tests/render_test.py:96-119]()

## Conversion to Gaussian Distributions

A key innovation in Mip-NeRF is the conversion of geometric primitives to Gaussian distributions. This enables efficient integration over the volumes during rendering.

### Mathematical Approach

When a ray is sampled, the volume between adjacent samples is represented by a geometric primitive (conical frustum or cylinder). These primitives are then converted to 3D Gaussian distributions characterized by:

1. **Mean vector (μ)**: The center point of the Gaussian in 3D space
2. **Covariance matrix (Σ)**: Defines the shape and orientation of the Gaussian

```mermaid
flowchart LR
    subgraph "Conical Frustum"
        d1["Direction Vector"]
        t01["Near Distance"]
        t11["Far Distance"]
        r1["Radius"]
    end
    
    subgraph "3D Gaussian"
        m["Mean (μ)"]
        c["Covariance (Σ)"]
    end
    
    subgraph "Approximation"
        g["conical_frustum_to_gaussian()"]
    end
    
    d1 --> g
    t01 --> g
    t11 --> g
    r1 --> g
    g --> m
    g --> c
```

**Diagram: Conversion process from geometric primitive to Gaussian**

Sources: [tests/render_test.py:176-181](), [tests/render_test.py:235-250]()

### Implementation Details

The codebase implements two main conversion functions:

1. **`conical_frustum_to_gaussian`**: Converts a conical frustum to a Gaussian distribution
2. **`cylinder_to_gaussian`**: Converts a cylinder to a Gaussian distribution

Both functions take similar parameters:
- `d`: Direction vector of the ray
- `t0`: Near distance of the segment
- `t1`: Far distance of the segment
- `radius`: Radius parameter (constant for cylinders, base radius for frustums)
- `diag`: Boolean flag to determine if a diagonal covariance matrix should be returned

```mermaid
flowchart TB
    subgraph "Input Parameters"
        d["Direction Vector (d)"]
        t0["Near Distance (t0)"]
        t1["Far Distance (t1)"]
        r["Radius (r)"]
        diag["Diagonal Flag (diag)"]
        stable["Stable Computation Flag"]
    end
    
    subgraph "Computation"
        dir["Normalize Direction"]
        mean["Compute Mean Vector"]
        rotmat["Calculate Rotation Matrix"]
        cov["Compute Covariance Matrix"]
    end
    
    subgraph "Output"
        outmean["Mean Vector (μ)"]
        outcov["Covariance Matrix (Σ)"]
    end
    
    d --> dir
    dir --> mean
    t0 --> mean
    t1 --> mean
    
    dir --> rotmat
    rotmat --> cov
    t0 --> cov
    t1 --> cov
    r --> cov
    stable --> cov
    diag --> outcov
    
    mean --> outmean
    cov --> outcov
```

**Diagram: Gaussian conversion computation flow**

Sources: [tests/render_test.py:242-252](), [tests/render_test.py:295-302]()

## Gaussian Rendering Process

Once the geometric primitives have been converted to Gaussian distributions, they are used in the rendering process to compute the color and opacity of each point in space.

### Alpha Weights Computation

The `compute_alpha_weights` function converts raw density values to alpha compositing weights, which are used to blend colors during the rendering process.

```mermaid
flowchart LR
    subgraph "Input"
        density["Point Densities"]
        tvals["Sample Distances"]
        dirs["Ray Directions"]
    end
    
    compute["compute_alpha_weights()"]
    
    subgraph "Output"
        weights["Compositing Weights"]
        alpha["Alpha Values"]
        trans["Transmittance Values"]
    end
    
    density --> compute
    tvals --> compute
    dirs --> compute
    
    compute --> weights
    compute --> alpha
    compute --> trans
```

**Diagram: Alpha weight computation process**

Sources: [tests/render_test.py:443-463](), [tests/render_test.py:425-441]()

### Robustness and Numerical Stability

The code includes measures to ensure numerical stability in the conversion and rendering process:

1. **Stable Computation Mode**: The `conical_frustum_to_gaussian` function has a `stable` parameter to use more numerically stable computation methods when needed.

2. **Handling Edge Cases**: Special handling for cases where the radius approaches zero or when distances are very small.

3. **Finite Output and Gradient Checks**: Tests ensure that the output and gradients are finite across a wide range of inputs.

Sources: [tests/render_test.py:320-331](), [tests/render_test.py:483-507]()

## Geometric Basis Generation

The `geopoly` module provides utilities for generating geometric bases for various shapes used in the rendering process.

### Basis Generation

The `generate_basis` function creates basis vectors for different geometric shapes:

1. **Icosahedron**: A 20-faced polyhedron
2. **Octahedron**: An 8-faced polyhedron

These bases can be tesselated to create more refined geometric representations.

```mermaid
flowchart TD
    subgraph "generate_basis Function"
        type["Shape Type (e.g. 'icosahedron')"]
        tesselation["Tesselation Level"]
    end
    
    compute["Generate Initial Basis"]
    tesselate["Apply Tesselation"]
    
    subgraph "Output"
        basis["3D Basis Vectors"]
    end
    
    type --> compute
    compute --> tesselate
    tesselation --> tesselate
    tesselate --> basis
```

**Diagram: Basis generation process**

Sources: [tests/geopoly_test.py:76-100](), [tests/geopoly_test.py:102-136]()

### Tesselation Weights

The `compute_tesselation_weights` function generates weights for tesselating geometric shapes, allowing for more refined representations of complex shapes.

Sources: [tests/geopoly_test.py:67-74]()

## Integration with the Rendering Pipeline

The geometric primitives and Gaussian rendering techniques integrate into the broader MultiNeRF rendering pipeline as follows:

```mermaid
flowchart TD
    subgraph "Ray Generation"
        origins["Ray Origins"]
        directions["Ray Directions"]
    end
    
    subgraph "Sampling"
        coarse["Coarse Sampling"]
        fine["Fine Sampling"]
    end
    
    subgraph "Geometric Representation"
        prim["Create Geometric Primitives"]
        gauss["Convert to Gaussians"]
    end
    
    subgraph "Neural Network"
        query["Query MLP at Gaussian Means"]
        density["Predict Density"]
        color["Predict Color"]
    end
    
    subgraph "Volume Rendering"
        alpha["Compute Alpha Weights"]
        integrate["Integrate Colors and Densities"]
        output["Final Rendered Output"]
    end
    
    origins --> coarse
    directions --> coarse
    coarse --> fine
    fine --> prim
    
    prim --> gauss
    gauss --> query
    
    query --> density
    query --> color
    
    density --> alpha
    color --> integrate
    alpha --> integrate
    
    integrate --> output
```

**Diagram: Integration of geometric primitives in the rendering pipeline**

Sources: [tests/render_test.py:148-182](), [tests/render_test.py:443-463]()

## Mathematical Properties

The conversion from geometric primitives to Gaussians preserves several important mathematical properties:

### Scaling Properties

The system ensures that scaling operations on the primitives result in consistent scaling of the resulting Gaussian distributions:

1. **Scaling Direction Vector**: When the direction vector is scaled, the mean of the Gaussian scales proportionally, and the covariance matrix scales by the square of the direction scaling.

2. **Rotation Invariance**: The system preserves the properties of the Gaussian distribution under rotation, ensuring that rotating a primitive and then converting to a Gaussian is equivalent to converting to a Gaussian and then rotating.

Sources: [tests/render_test.py:200-228](), [tests/render_test.py:372-406]()

## Conclusion

The geometric primitives and Gaussian rendering techniques are core components of the MultiNeRF system, enabling efficient and high-quality rendering of complex scenes. By representing ray segments as volumetric primitives and approximating them with Gaussian distributions, the system can account for effects such as camera blur and aliasing, resulting in more accurate and visually pleasing renderings.

---

# Page: Step Functions for NeRF

# Step Functions for NeRF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/stepfun_test.py](tests/stepfun_test.py)

</details>



## Purpose and Scope

This document explains the step function system in MultiNeRF, which provides core primitives for representing and manipulating piecewise-constant functions. Step functions are fundamental to NeRF's volume rendering, used for sampling along rays, computing densities, and evaluating various training losses. This document focuses on the functionality provided by the step function system and how it's used within the broader MultiNeRF framework.

For information about the core model architecture, see [Model Architecture](#3.2).

## What are Step Functions?

In MultiNeRF, step functions are piecewise-constant functions represented by:
1. A set of sorted bin edges (`t`) defining intervals
2. Associated weights or values (`w`) for each interval

Step functions are used extensively in volume rendering, where they represent quantities like:
- Density distributions along rays
- Weight distributions for importance sampling
- PDF/CDF functions for sampling strategies

```mermaid
graph LR
    subgraph "Step Function Representation"
        A["Input: bin edges (t)"] --> C["Piecewise Constant Function"]
        B["Input: weights (w)"] --> C
    end
    
    C --> D["Used for ray sampling"]
    C --> E["Used for volume rendering"]
    C --> F["Used for loss computation"]
```

Sources: [tests/stepfun_test.py:27-50]()

## Core Functionality

The step function system provides several key operations:

### Querying and Sampling

```mermaid
flowchart TD
    A["Step Function (t, w)"] --> B["searchsorted()"]
    A --> C["query()"]
    A --> D["sample()"]
    A --> E["sample_intervals()"]
    
    B["searchsorted()\nFind bin indices for query points"] --> F["Ray Rendering System"]
    C["query()\nLookup values at query points"] --> F
    D["sample()\nDraw samples from distribution"] --> G["Importance Sampling"]
    E["sample_intervals()\nResample step function to new intervals"] --> G
    
    subgraph "Hierarchical NeRF Sampling"
        G --> H["Coarse Network Pass"]
        H --> I["Fine Network Pass"]
    end
```

Sources: [tests/stepfun_test.py:55-211](), [tests/stepfun_test.py:383-587]()

### Resampling and Integration

Step functions can be resampled to new intervals, which is crucial for multi-resolution processing:

| Function | Purpose |
|----------|---------|
| `resample` | Converts values from one set of bins to another |
| `integrate_weights` | Converts weights to cumulative form |
| `weighted_percentile` | Computes percentiles of weighted distributions |
| `max_dilate` | Expands/dilates a step function |

Sources: [tests/stepfun_test.py:792-927](), [tests/stepfun_test.py:201-225](), [tests/stepfun_test.py:739-791]()

### Loss Functions

The system provides specialized loss functions for training NeRF models:

```mermaid
flowchart LR
    A["Step Functions"] --> B["lossfun_distortion()"]
    A --> C["lossfun_outer()"]
    A --> D["interval_distortion()"]
    
    B["lossfun_distortion()\nPenalizes non-uniform distributions"] --> E["Training Loss"]
    C["lossfun_outer()\nCompares different step functions"] --> E
    D["interval_distortion()\nComputes distortion between intervals"] --> E
    
    E --> F["Model Optimization"]
```

Sources: [tests/stepfun_test.py:201-273](), [tests/stepfun_test.py:588-698]()

## Step Functions in Ray Sampling Process

One of the primary uses of step functions in NeRF is for hierarchical sampling along rays:

```mermaid
flowchart TD
    A["Ray Origin and Direction"] --> B["Initial Uniform Sampling"]
    B --> C["PropMLP Prediction"]
    C --> D["Create Step Function\nfrom Density Proposals"]
    D --> E["Importance Sampling\nusing step_fn.sample()"]
    E --> F["NerfMLP Prediction"]
    F --> G["Volume Rendering\nusing step_fn.query()"]
    G --> H["Final Rendered Color"]
    
    I["step_fn.lossfun_distortion()"] -.-> J["Regularize Sampling\nDistribution"]
    J -.-> E
```

Sources: [tests/stepfun_test.py:201-225](), [tests/stepfun_test.py:383-410]()

## Implementation Details

### Representing Piecewise-Constant Functions

A step function is represented by:
- `t`: A sorted array of bin edges (shape: `[..., n+1]`)
- `w`: Weights or values for each bin (shape: `[..., n]`)

This allows for efficient computation of integrals, sampling, and other operations.

### Weighted and Importance Sampling

The `sample` function supports both deterministic and randomized sampling strategies:

1. **Deterministic sampling**: Produces evenly spaced samples based on the cumulative distribution
2. **Randomized sampling**: Uses jittering to reduce bias in the sampling process
   - Supports single jitter (shared across all samples) or individual jittering

```mermaid
flowchart LR
    A["Step Function (t, w)"] --> B["Compute CDF\nintegrate_weights()"]
    B --> C{"Randomized?"}
    C -- "Yes" --> D["Add Jitter\n(uniform noise)"]
    C -- "No" --> E["Uniform Spacing"]
    D --> F["Inverse CDF\nLookup"]
    E --> F
    F --> G["Sorted Samples"]
```

Sources: [tests/stepfun_test.py:302-410](), [tests/stepfun_test.py:441-587]()

### Inner and Outer Measures

The system implements inner and outer measures for comparing step functions:

- **Inner measure**: Lower bound on the weight in each interval
- **Outer measure**: Upper bound on the weight in each interval

These measures are used in loss functions to compare different distributions.

Sources: [tests/stepfun_test.py:624-737]()

## Integration with NeRF Models

The step function system integrates with the MultiNeRF model architecture in several key ways:

```mermaid
flowchart TB
    A["Ray Generation\n(camera_utils.py)"] --> B["Sampling Strategy\n(models.py)"]
    B --> C["Step Function System\n(stepfun.py)"]
    C --> D["Generate Sample Points\nalong Rays"]
    D --> E["MLP Evaluation\n(PropMLP, NerfMLP)"]
    E --> F["Density & Color\nPredictions"]
    F --> G["Volume Rendering\n(render.py)"]
    G --> H["Final Image"]
    
    C --> I["Compute Losses\n(train_utils.py)"]
    I --> J["Distortion Loss"]
    I --> K["Interlevel Loss"]
```

The step function system enables:

1. **Efficient sampling**: For generating points along rays during rendering
2. **Regularization**: Through distortion loss to encourage well-behaved sampling distributions
3. **Volume integration**: For accumulating densities and colors in the rendering process

Sources: [tests/stepfun_test.py:201-225]()

## Common Use Cases

### 1. Hierarchical Sampling

```
1. Generate initial samples uniformly along rays
2. Evaluate coarse model to get density predictions
3. Create step function from these densities
4. Use step_fn.sample() to generate importance-weighted samples
5. Evaluate fine model at these new sample locations
```

### 2. Distortion Loss Computation

```
1. Convert density predictions to weights using step functions
2. Calculate distortion loss with lossfun_distortion()
3. This loss encourages samples to be distributed more uniformly
4. Helps prevent "clumping" of samples that can cause artifacts
```

### 3. Resampling Between Different Resolutions

```
1. Compute proposal distributions at one resolution
2. Use step_fn.resample() to transfer to a different resolution
3. Enables efficient multi-resolution processing
```

## Related Systems

The step function system interfaces with several other components in MultiNeRF:

| Related System | Relationship |
|----------------|--------------|
| Model Architecture | Provides sampling for model evaluation |
| Rendering System | Enables volume integration along rays |
| Training System | Supplies loss functions for optimization |
| Geometric Primitives | Complementary to step functions for representing scenes |

For more details on these related systems, see [Model Architecture](#3.2) and [Ray Sampling and Volume Rendering](#3.2.2).