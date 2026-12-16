<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 3 BEV Perception Module · fetched 2026-11-18 -->

# BEV Perception Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/perception.png](assets/perception.png)

</details>



The `qwen_drive_perception` package provides a Bird's-Eye-View (BEV) perception stack that performs multi-task scene understanding from a surround-camera ring. It is integrated into the unified Qwen-Drive architecture as a task-specific head that shares visual representations with the VLM backbone [README.md:27-35]().

The module processes multi-view image inputs to generate three primary outputs:
1.  **3D Object Detection**: Localizing and classifying agents (cars, pedestrians, etc.) in 3D space.
2.  **Semantic Occupancy Prediction**: Voxel-based 3D grid representing the presence and semantic class of objects/terrain.
3.  **BEV Map Segmentation**: 2D top-down segmentation of road elements like lanes, crosswalks, and boundaries.

### System Overview

The perception module functions as a "probe" of the 3D information accessible from the shared VLM representations [README.md:32-35](). While the Planning Expert and VLM handle high-level reasoning, the BEV Perception Head provides an explicit, inspectable interface to the 3D scene structure.

#### Perception Data Flow
The following diagram illustrates how raw sensor data is transformed into BEV representations within the codebase.

**Diagram: Sensor to BEV Transformation**
```mermaid
graph TD
    subgraph InputSpace ["Input Space"]
        IMG["Surround Images (6 views)"]
        CALIB["Calibration (K, R, T)"]
    end

    subgraph FeatureExtraction ["Feature Extraction"]
        VLM["Qwen3.5 VLM Backbone"]
        FPN["SimpleFPN (fpn.py)"]
    end

    subgraph ViewTransformation ["View Transformation"]
        DEPTH["DepthNet (view_transform.py)"]
        VOXEL["UVTR Voxel Pooling"]
    end

    subgraph TaskHeads ["Perception Heads"]
        DET["3D Detection Head (heads.py)"]
        OCC["Occupancy Refiner (occ_refiner.py)"]
        MAP["Map Segmentation (map_seg.py)"]
    end

    IMG --> VLM
    VLM --> FPN
    FPN --> DEPTH
    DEPTH --> VOXEL
    CALIB --> VOXEL
    VOXEL --> DET
    VOXEL --> OCC
    VOXEL --> MAP
```
**Sources:** [README.md:27-35](), [src/qwen_drive_perception/ (package structure)]()

---

### Key Components

The perception head is loaded as a specialized module alongside the shared VLM backbone [README.md:120-127]().

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Main Wrapper** | `QwenDrivePerception` | Orchestrates the full perception pipeline from image input to multi-task output. |
| **BEV Backbone** | `BEVFormerModelV2` | Extracts multi-scale features and transforms them into a unified BEV representation. |
| **View Transformer** | `DepthNet` / `UVTR` | Maps 2D perspective features into 3D voxels using predicted depth and camera extrinsics. |
| **Detection Head** | `BEVFormerHead` | Predicts 3D bounding boxes and class scores using a transformer-based decoder. |
| **Occupancy Head** | `OccRefiner` | Refines coarse voxel features into high-resolution semantic occupancy grids. |
| **Map Head** | `MapSegHead` | Projects features to a 2D BEV plane for road element segmentation. |

**Sources:** [README.md:120-127](), [src/qwen_drive_perception/ (module names)]()

---

### Perception Architecture Details

The architecture leverages **BEVFormer v2** principles, utilizing deformable attention and temporal fusion to maintain a consistent spatial representation. It uses `SimpleFPN` to adapt the VLM's high-level features for dense perception tasks. The system is designed to be "natively multimodal," ensuring that the spatial features used for perception are consistent with those used by the Planning Expert [README.md:29-37]().

For a deep dive into the layers, attention mechanisms, and CUDA-accelerated operations, see **[Perception Architecture](#3.1)**.

---

### Inference and Visualization

The perception module can be run independently using the `scripts/run_perception.py` utility. It supports standard driving datasets and custom frames that follow the `frame.json` and `calib.npz` conventions.

**Diagram: Inference Execution Flow**
```mermaid
graph LR
    DATA["data/demo/perception/"] --> RUN["scripts/run_perception.py"]
    RUN --> MODEL["QwenDrivePerception"]
    MODEL --> OUT["NPZ Results (boxes, occ, map)"]
    OUT --> VIS["scripts/visualize_perception.py"]
    VIS --> PNG["assets/perception.png"]
```

#### Visual Outputs
The visualization script produces a multi-panel montage (similar to the example in `assets/perception.png`) showing:
*   The 6-camera surround ring.
*   3D detections projected onto the image planes.
*   A top-down BEV view containing the predicted map and bounding boxes.
*   The 3D semantic occupancy grid.

For details on data formats, coordinate systems, and how to run the visualization tools, see **[Perception Inference and Visualization](#3.2)**.

**Sources:** [README.md:47-49](), [assets/perception.png]()

---

