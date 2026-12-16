<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · page 3 Core Systems · fetched 2026-11-24 -->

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

