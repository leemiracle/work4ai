<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page Supported Dataset Formats · fetched 2026-11-24 -->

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

