<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 9 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/perception.png](assets/perception.png)
- [assets/planning.png](assets/planning.png)
- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)
- [data/demo/perception/4d0d1ccbb1035a90/frame.json](data/demo/perception/4d0d1ccbb1035a90/frame.json)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components within the Qwen-Drive-1.0 repository. It serves as a technical reference for onboarding engineers to understand the mapping between high-level autonomous driving concepts and their specific implementations in the code.

## Core Architectural Terms

### VLM Backbone (Qwen3.5-4B)
The foundational vision-language model used for all tasks. It provides a shared representation space that is leveraged by specialized heads. The backbone is loaded and managed via the `QwenDriveForPlanning` class [README.md:129-131]().

### Planning Expert
A specialized module that attaches to the VLM backbone to generate ego-vehicle trajectories. It uses a diffusion-transformer architecture and conditions its output on the VLM's hidden states and KV-cache [README.md:36-37](). It exists in two variants:
*   **Planner-SFT**: Imitation-trained on human driving data [README.md:61-61]().
*   **Planner-RL**: Optimized using Reinforcement Learning on benchmark-specific objectives [README.md:61-61]().

### BEV Perception Head
An external module that performs 3D object detection, semantic occupancy prediction, and Bird's-Eye View (BEV) map segmentation. It acts as a "probe" to extract 3D spatial information from the shared VLM representations [README.md:32-35]().

### Task-Specific Heads
Modular components stored in subdirectories beside the VLM root (e.g., `planner-sft/`, `planner-rl/`, `perception/`) that are dynamically attached to the base model during loading [README.md:120-127]().

### System Architecture Overview
The following diagram illustrates the relationship between the natural language driving instructions and the code entities that process them.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["'Analyze the driving scene'"]
        Prompt["<FRONT_VIEW>...<image>..."]
    end

    subgraph "Code Entity Space"
        Scene["DrivingScene (src/qwen_drive/scene.py)"]
        Model["QwenDriveForPlanning (README.md:129)"]
        Backbone["Qwen3.5-4B Base"]
        Expert["PlanningExpert (src/qwen_drive/planning_expert.py)"]
        Perception["QwenDrivePerception (README.md:126)"]
    end

    InputText --> Scene
    Prompt --> Scene
    Scene -- "run()" --> Model
    Model --> Backbone
    Backbone -- "KV-Cache/Hidden States" --> Expert
    Backbone -- "Shared Reps" --> Perception
```
**Sources:** [README.md:27-40](), [README.md:122-131]().

---

## Data and Perception Concepts

### BEV (Bird's-Eye View)
A top-down representation of the environment. The perception head transforms perspective-view images into this shared 3D space for detection and segmentation [README.md:32-35]().

### Waypoint
A single (x, y, heading) coordinate in the ego-vehicle's future path. The model standardizes trajectories into a unified representation, typically 50 waypoints at 10 Hz [README.md:40-40]().

### Image Archive (Parquet)
A high-performance storage format for driving images. The system uses `frames.parquet` to bundle scene frames into memory-mappable shards, allowing for fast random access during inference [data/demo/frames.parquet:1-1]().

### Frame Directory Layout
For perception tasks, data is organized into frame-specific directories containing:
*   `frame.json`: Metadata and camera order [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-12]().
*   `calib.npz`: Calibration matrices (intrinsics, sensor-to-lidar, lidar-to-ego) [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7]().
*   `images/`: Raw camera ring images.

### Perception Data Flow
The following diagram bridges the physical sensor data (images/calib) to the perception code entities.

**Diagram: Perception Data to Code Entity Space**
```mermaid
graph LR
    subgraph "Natural Space (Sensors)"
        CAM_F0["Front Camera"]
        CAM_B0["Back Camera"]
        Lidar["Lidar Point Cloud"]
    end

    subgraph "Code Entity Space"
        Calib["calib.npz (data/demo/perception/...)"]
        FrameJSON["frame.json (data/demo/perception/...)"]
        PercepHead["QwenDrivePerception (README.md:126)"]
        OutputNPZ["Perception Output (NPZ)"]
    end

    CAM_F0 --> PercepHead
    CAM_B0 --> PercepHead
    Lidar -. "Reference Frame" .-> Calib
    Calib --> PercepHead
    FrameJSON --> PercepHead
    PercepHead -- "Detect/Occ/Map" --> OutputNPZ
```
**Sources:** [README.md:32-35](), [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-66](), [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7]().

---

## Evaluation Metrics

| Term | Definition | Context |
| :--- | :--- | :--- |
| **PDMS** | PDM Score; the primary metric for NAVSIM v1.1 navtest [README.md:57-57](). | Planning (NAVSIM) |
| **RFS** | Rater Feedback Score; the primary metric for Waymo Open Dataset E2E [README.md:58-58](). | Planning (Waymo) |
| **minADE** | Minimum Average Displacement Error; measures the distance between predicted and ground truth waypoints [README.md:59-59](). | Planning (PhysicalAI) |
| **LingoScore** | A metric for driving VQA, typically scored by a judge model (e.g., Qwen-Plus) [README.md:80-80](). | Driving VQA |
| **CoC** | Chain-of-Causation; measures causal reasoning accuracy in driving decisions [README.md:84-85](). | Reasoning |

**Sources:** [README.md:53-85]().

---

## Inference and Training Modes

### SFT (Supervised Fine-Tuning)
The imitation learning stage where the model is trained to predict human-like trajectories and responses [README.md:61-61]().

### RL (Reinforcement Learning)
The reward optimization stage where the `planner-sft` model is further refined to maximize benchmark-specific scores like PDMS or RFS [README.md:61-61]().

### VQA (Visual Question Answering)
The mode where the LLM Decoder generates text responses to queries about the visual scene, such as "Analyze the current driving scene" [data/demo/perception/4d0d1ccbb1035a90/frame.json:63-63]().

**Sources:** [README.md:27-40](), [README.md:61-61]().