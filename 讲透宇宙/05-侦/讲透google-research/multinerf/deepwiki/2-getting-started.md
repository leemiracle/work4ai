<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · page 2 Getting Started · fetched 2026-11-24 -->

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

