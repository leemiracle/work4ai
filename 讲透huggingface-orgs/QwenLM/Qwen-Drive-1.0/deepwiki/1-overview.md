<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/intro.png](assets/intro.png)
- [assets/logo.png](assets/logo.png)
- [assets/overview.png](assets/overview.png)

</details>



Qwen-Drive-1.0 is a vision-language foundation model designed for autonomous driving. It integrates **3D perception**, **visual question answering (VQA)**, and **motion planning** into a single framework based on the Qwen3.5-4B multimodal backbone [README.md:25-30](). 

The system utilizes a shared representation space where task-specific "heads" are attached to a central Vision-Language Model (VLM). This architecture allows the model to retain general-purpose reasoning and instruction-following capabilities while achieving specialized performance in driving tasks [README.md:38-40]().

### Key Capabilities

*   **Motion Planning**: A "Planning Expert" generates future ego-trajectories (50 waypoints at 10Hz) by conditioning on the VLM's shared representations [README.md:36-37]().
*   **3D Perception**: A "BEV Perception Head" performs 3D object detection, semantic occupancy prediction, and Bird's-Eye-View (BEV) map segmentation [README.md:32-35]().
*   **Driving VQA**: The core LLM decoder handles complex reasoning tasks, such as explaining driving scenes or answering safety-critical questions [README.md:38-38]().

### System Architecture

The model follows a "Shared VLM + Task-Head" design. The VLM acts as the primary encoder for multi-camera driving scenes, while the task heads (Planner and Perception) probe these representations to produce structured outputs.

**Architecture and Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language & Visual Space"
        UserPrompt["User Prompt / Instruction"]
        MultiCamImages["Multi-Camera Ring Images"]
    end

    subgraph "Code Entity Space (src/qwen_drive/)"
        VLM["QwenDriveForPlanning"]
        Config["QwenDriveConfig"]
        PlanExpert["PlanningExpert"]
    end

    subgraph "Code Entity Space (src/qwen_drive_perception/)"
        PerceptionHead["QwenDrivePerception"]
        BEVFormer["BEVFormerModelV2"]
    end

    UserPrompt --> VLM
    MultiCamImages --> VLM
    VLM -- "KV-Cache / Latents" --> PlanExpert
    VLM -- "Shared Reps" --> PerceptionHead
    PerceptionHead --> BEVFormer
    
    PlanExpert --> Trajectory["Ego Trajectory (Waypoints)"]
    VLM --> VQA["Textual Reasoning / VQA"]
    BEVFormer --> BEV["3D Boxes / Occupancy / Map"]
```
Sources: [README.md:27-38](), [README.md:120-127]()

### Repository Organization

The codebase is split into two primary packages to separate the planning/VLM logic from the heavy perception machinery.

*   **`src/qwen_drive/`**: Contains the core VLM logic, the `PlanningExpert` [README.md:124-125](), and the data pipeline for trajectory handling.
*   **`src/qwen_drive_perception/`**: Contains the `QwenDrivePerception` module, including the `BEVFormerModelV2` and CUDA-accelerated operations for 3D spatial reasoning [README.md:126-126]().
*   **`scripts/`**: Entry points for execution, including `demo.py` for planning/VQA and `run_perception.py` for 3D tasks.
*   **`data/demo/`**: Bundled sample data for quick validation of the installation.

**Repository Structure and Component Interaction**

```mermaid
graph LR
    subgraph "Scripts (scripts/)"
        DEMO["demo.py"]
        PLAN["run_planning.py"]
        PERC["run_perception.py"]
    end

    subgraph "Planning Package (src/qwen_drive/)"
        MODEL["modeling_qwen_drive.py"]
        EXPERT["planning_expert.py"]
        SCENE["scene.py"]
    end

    subgraph "Perception Package (src/qwen_drive_perception/)"
        P_MODEL["modeling_perception.py"]
        TRANS["perception_transformer.py"]
    end

    DEMO --> MODEL
    PLAN --> MODEL
    MODEL --> EXPERT
    PERC --> P_MODEL
    P_MODEL --> TRANS
    SCENE -. "Prepares Data" .-> MODEL
```
Sources: [README.md:120-131]()

### Documentation Sections

For detailed technical information, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Environment setup, dependency installation (including CUDA kernels), and running the initial planning/VQA demo using `scripts/demo.py`.
*   **[Repository Structure](#1.2)**: A detailed map of the directory layout and the functional roles of specific files within `src/`, `scripts/`, and `data/`.

For information on the underlying model architecture, inference modes, and perception modules, see the **Core Architecture** and **BEV Perception Module** sections in the main wiki sidebar.

---

