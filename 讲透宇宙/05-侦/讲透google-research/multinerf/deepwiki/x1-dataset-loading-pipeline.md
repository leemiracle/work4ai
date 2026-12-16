<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page Dataset Loading Pipeline · fetched 2026-11-24 -->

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

