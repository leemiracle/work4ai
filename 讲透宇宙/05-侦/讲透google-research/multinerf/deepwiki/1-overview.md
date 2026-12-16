<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · page 1 Overview · fetched 2026-11-24 -->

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

