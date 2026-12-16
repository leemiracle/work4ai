<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 7 Demo Data Reference · fetched 2026-11-18 -->

# Demo Data Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/frames/scene0_0.jpg](data/demo/frames/scene0_0.jpg)
- [data/demo/frames/scene1_0.jpg](data/demo/frames/scene1_0.jpg)
- [data/demo/frames/scene2_0.jpg](data/demo/frames/scene2_0.jpg)
- [data/demo/frames/scene3_0.jpg](data/demo/frames/scene3_0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)
- [data/demo/perception/4d0d1ccbb1035a90/frame.json](data/demo/perception/4d0d1ccbb1035a90/frame.json)
- [data/demo/perception/4d0d1ccbb1035a90/gt.npz](data/demo/perception/4d0d1ccbb1035a90/gt.npz)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_B0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_B0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_L0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_L0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_R0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_R0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/lidar.npy](data/demo/perception/4d0d1ccbb1035a90/lidar.npy)
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK.jpg](data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK.jpg)
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_FRONT.jpg](data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_FRONT.jpg)

</details>



This page provides a technical reference for the bundled demo datasets located in `data/demo/`. These datasets are designed for rapid validation of both the planning and perception subsystems without requiring the full multi-terabyte driving datasets (Waymo, nuScenes, or nuPlan).

The demo data is split into two primary categories:
1.  **Planning Demo Scenes**: Sequential frames packed for end-to-end trajectory prediction.
2.  **Perception Demo Frames**: Self-contained multi-view camera rings with calibration for 3D detection and occupancy tasks.

## Planning Demo Scenes

The planning demo consists of four distinct driving scenes extracted from the Waymo Open Dataset (WOD) E2E validation set. These are stored in a high-performance Parquet format to simulate the production data pipeline.

### Data Layout and Access
The primary data file is `data/demo/frames.parquet` [[data/demo/frames.parquet:1-1]](). This file acts as an `ImageArchive` that stores JPEG-compressed images indexed by a scene-frame naming convention.

| Scene Index | Frame Range | Source |
| :--- | :--- | :--- |
| `scene0` | `scene0_0.jpg` to `scene0_11.jpg` | Waymo E2E [[data/demo/frames.parquet:1-1]]() |
| `scene1` | `scene1_0.jpg` to `scene1_11.jpg` | Waymo E2E [[data/demo/frames.parquet:1-1]]() |
| `scene2` | `scene2_0.jpg` to `scene2_11.jpg` | Waymo E2E [[data/demo/frames.parquet:1-1]]() |
| `scene3` | `scene3_0.jpg` to `scene3_11.jpg` | Waymo E2E [[data/demo/frames.parquet:1-1]]() |

### Usage in Validation
These scenes are typically invoked via `scripts/demo.py`. The script uses the `image_resolver` logic to extract frames from the Parquet shard and feed them into the `PlanningExpert`.

For details on the JSONL scene record format and indexing specific frames, see [Planning Demo Scenes](#7.1).

**Sources**: `data/demo/frames.parquet`, `data/demo/frames/scene0_0.jpg`, `data/demo/frames/scene1_0.jpg`, `data/demo/frames/scene2_0.jpg`, `data/demo/frames/scene3_0.jpg`.

---

## Perception Demo Frames

The perception demo contains four self-contained sample frames located under `data/demo/perception/`. Each frame is stored in a directory named by its unique hash (e.g., `4d0d1ccbb1035a90/`).

### Frame Structure
Each perception sample directory contains the following entities:
*   **`images/`**: A subdirectory containing the surround-camera ring.
*   **`frame.json`**: Metadata defining the `dataset_type` (e.g., "nuplan") and the `cam_order` [[data/demo/perception/4d0d1ccbb1035a90/frame.json:1-12]]().
*   **`calib.npz`**: Contains intrinsic and extrinsic matrices, including `sensor2lidar_rotation` and `lidar2ego` [[data/demo/perception/4d0d1ccbb1035a90/calib.npz:2-7]]().
*   **`gt.npz`**: Ground truth data for occupancy (`occ.npy`) and 3D boxes [[data/demo/perception/4d0d1ccbb1035a90/gt.npz:1-1]]().

### Camera Naming Conventions
The repository supports two distinct camera rig layouts, determined by the `dataset_type` field in `frame.json`:

1.  **nuPlan-style**: Uses indices (e.g., `CAM_F0`, `CAM_L0`, `CAM_R0`, `CAM_B0`) [[data/demo/perception/4d0d1ccbb1035a90/frame.json:4-11]]().
2.  **nuScenes-style**: Uses directional names (e.g., `CAM_FRONT`, `CAM_BACK`, `CAM_FRONT_LEFT`) [[data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_FRONT.jpg]]().

### Perception Data Flow Diagram

The following diagram illustrates how the `QwenDrivePerception` module consumes these demo files.

"Perception Data Loading Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Analyze the current driving scene.'"]
    end

    subgraph "Code Entity Space"
        FrameJSON["frame.json"] -->|defines| DatasetType["dataset_type"]
        ImagesDir["images/*.jpg"] -->|loaded by| ImageLoader["cv2.imread"]
        CalibNPZ["calib.npz"] -->|provides| Intrinsic["cam_intrinsic.npy"]
        CalibNPZ -->|provides| Extrinsic["sensor2lidar_rotation"]
        
        DatasetType --> QwenDrivePerception["QwenDrivePerception Class"]
        ImageLoader --> QwenDrivePerception
        Intrinsic --> QwenDrivePerception
        Extrinsic --> QwenDrivePerception
        
        QwenDrivePerception -->|executes| BEVFormer["BEVFormerModelV2"]
    end
    
    UserPrompt -.->|text field in| FrameJSON
```

For details on the calibration layout and ground-truth NPZ contents, see [Perception Demo Frames](#7.2).

**Sources**: `data/demo/perception/4d0d1ccbb1035a90/frame.json`, `data/demo/perception/4d0d1ccbb1035a90/calib.npz`, `data/demo/perception/4d0d1ccbb1035a90/gt.npz`.

---

## Data Integration and Validation

The demo datasets bridge the gap between raw image files and the model's internal tensor representations.

### Planning Pipeline Diagram
This diagram shows the relationship between the `frames.parquet` archive and the `PlanningExpert` inputs.

"Planning Demo Data Pipeline"
```mermaid
graph LR
    subgraph "Code Entity Space"
        PQ["frames.parquet"] -->|ImageArchive| Resolver["image_resolver"]
        Resolver -->|SceneIndex| DS["DrivingScene Object"]
        DS -->|CameraFrame| VLM["Qwen3.5-4B Backbone"]
        VLM -->|KV-Cache| PE["PlanningExpert"]
        PE -->|Waypoints| Traj["Trajectory Output"]
    end

    subgraph "Natural Language Space"
        SceneName["'scene0_0.jpg'"] --> PQ
    end
```

### Quick Validation Commands
To validate the installation using these demo files:

*   **Planning**: `python scripts/demo.py --image-archive data/demo/frames.parquet --index 0`
*   **Perception**: `python scripts/run_perception.py --data-path data/demo/perception/4d0d1ccbb1035a90/`

**Sources**: `data/demo/frames.parquet`, `data/demo/perception/4d0d1ccbb1035a90/frame.json`.

---

