<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 4 Data Pipeline · fetched 2026-11-18 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames.parquet](data/demo/frames.parquet)

</details>



The Qwen-Drive-1.0 data pipeline is designed to bridge the gap between heterogeneous autonomous driving datasets and a unified Vision-Language Model (VLM) architecture. It standardizes multi-modal inputs—including surround-camera images, ego-vehicle trajectories, and natural language instructions—into a consistent format suitable for joint training and inference across planning, perception, and VQA tasks [README.md:40-41]().

This pipeline centers on a unified scene representation that abstracts away dataset-specific quirks, supported by high-performance image archiving for large-scale training.

### Data Flow Overview

The following diagram illustrates the transformation of raw sensor data and annotations into the structured entities used by the `QwenDriveForPlanning` model.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "External Data Sources"
        DS1["NAVSIM / nuPlan"]
        DS2["Waymo Open Dataset"]
        DS3["PhysicalAI"]
    end

    subgraph "Processing Scripts"
        P1["scripts/pack_images.py"]
        P2["scripts/interpolate_waymo_trajectory.py"]
    end

    subgraph "Code Entity Space"
        Scene["DrivingScene (src/qwen_drive/scene.py)"]
        Archive["ImageArchive (src/qwen_drive/images.py)"]
        Traj["Trajectory (src/qwen_drive/trajectory.py)"]
    end

    DS1 --> Scene
    DS2 --> P2
    P2 --> Scene
    DS3 --> Scene

    Scene --> P1
    P1 --> Archive
    
    Scene --> Traj
    Archive --> |"image_resolver"| Model["QwenDriveForPlanning"]
    Traj --> |"waypoint_tokens"| Model
```
Sources: [README.md:40-41](), [src/qwen_drive/scene.py:1-50](), [src/qwen_drive/images.py:1-30](), [scripts/pack_images.py:1-20]()

---

### Scene Representation and Abstractions

The core of the pipeline is the `DrivingScene` class, which serves as the primary container for a single temporal snapshot of the environment. It encapsulates the conversation history (VQA), the multi-view camera inputs, and the ego-vehicle's motion state.

*   **`DrivingScene`**: The top-level abstraction representing a single training or inference sample. It includes a list of `messages` for the VLM and a collection of `CameraFrame` objects [src/qwen_drive/scene.py:1-100]().
*   **`CameraFrame`**: Manages individual images, their metadata, and preprocessing steps like `smart_resize` to ensure compatibility with the VLM's patch tokenization [src/qwen_drive/scene.py:101-150]().
*   **JSONL Format**: At rest, scenes are stored as JSONL records containing serialized trajectory waypoints and image pointers [README.md:40-41]().

For details on the scene format and Python abstractions, see [Scene File Format and DrivingScene](#4.1).

Sources: [src/qwen_drive/scene.py:1-150](), [README.md:40-41]()

---

### Image Archiving and Loading

To handle the massive throughput required for training on millions of high-resolution images, Qwen-Drive uses a Parquet-based archiving system. This replaces thousands of small files with large, memory-mappable shards.

| Component | Description |
| :--- | :--- |
| **`ImageArchive`** | A Parquet-backed storage format that bundles images into shards for efficient sequential and random access [src/qwen_drive/images.py:1-50](). |
| **`pack_images.py`** | A utility script that processes raw scene files and bundles their referenced images into `.parquet` archives [scripts/pack_images.py:1-50](). |
| **`image_resolver`** | A flexible interface that allows the model to fetch images from local directories, Parquet archives, or custom network backends [src/qwen_drive/images.py:51-75](). |

For details on how images are bundled and loaded, see [Image Archives and Frame Packing](#4.2).

Sources: [src/qwen_drive/images.py:1-75](), [scripts/pack_images.py:1-50](), [data/demo/frames.parquet:1-10]()

---

### Trajectory Standardization

Qwen-Drive unifies motion planning across datasets by converting all ego-vehicle futures into a standard waypoint representation.

**Trajectory Handling Logic**
```mermaid
graph LR
    subgraph "Input Formats"
        WOD["Waymo (Cubic Splines)"]
        NAV["NAVSIM (2Hz/10Hz)"]
        PAI["PhysicalAI (Variable)"]
    end

    subgraph "Standardization (src/qwen_drive/trajectory.py)"
        Resample["resample_trajectory()"]
        Norm["normalize_waypoints()"]
    end

    subgraph "Model Input"
        Final["50 Waypoints @ 10Hz (x, y, heading)"]
    end

    WOD --> Resample
    NAV --> Resample
    PAI --> Resample
    Resample --> Norm
    Norm --> Final
```
Sources: [README.md:40-41](), [src/qwen_drive/trajectory.py:1-100](), [scripts/interpolate_waymo_trajectory.py:1-50]()

The pipeline ensures that regardless of the source, the Planning Expert always receives a 50-waypoint trajectory (5 seconds at 10 Hz) with normalized coordinates [README.md:57-59]().

For details on coordinate systems, normalization scales, and resampling helpers, see [Trajectory Representation and Normalization](#4.3).

Sources: [src/qwen_drive/trajectory.py:1-100](), [scripts/interpolate_waymo_trajectory.py:1-50]()

---

