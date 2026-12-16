# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/frames/scene0_0.jpg](data/demo/frames/scene0_0.jpg)

</details>



This page provides a technical guide for setting up the Qwen-Drive-1.0 environment, installing necessary dependencies (including CUDA kernels), downloading model weights, and executing the bundled demo scripts. Qwen-Drive-1.0 integrates **3D perception**, **visual question answering (VQA)**, and **motion planning** within a unified vision-language framework [README.md:25-30]().

## Environment Setup

Qwen-Drive-1.0 is built upon the Qwen3.5-4B natively multimodal backbone [README.md:27-30](). The repository is organized into two primary packages: `qwen_drive` (Planning and VQA) and `qwen_drive_perception` (BEV Perception) [README.md:120-127]().

### 1. Installation
Users should install the core package and its perception extensions. The perception module requires specific CUDA operators for deformable attention and spatial transformations.

### 2. Model Weights
The model weights are structured such that the VLM backbone is shared, with task-specific heads located in subdirectories [README.md:120-127]().

| Component | Size | Description |
| :--- | :--- | :--- |
| `Qwen-Drive-1.0-4B/` | 9.1 GB | Shared VLM backbone for VQA and base features [README.md:123](). |
| `planner-sft/` | 2.1 GB | Planning Expert (Imitation Learning) [README.md:124](). |
| `planner-rl/` | 2.1 GB | Planning Expert (Reward Optimized) [README.md:125](). |
| `perception/` | 0.5 GB | BEV Perception Head [README.md:126](). |

**Sources:** [README.md:25-30](), [README.md:120-127]()

---

## Data Flow: From Raw Data to Model Input

The following diagram illustrates how raw driving data (images and metadata) is processed through the system's abstractions before reaching the model heads.

### Data Abstraction Flow
```mermaid
graph TD
    subgraph "Natural Language & Filesystem Space"
        A["frames.parquet"] -- "Contains" --> B["scene0_0.jpg"]
        C["scene.jsonl"] -- "Defines" --> D["Scene Metadata"]
    end

    subgraph "Code Entity Space"
        E["DrivingScene"] -- "Encapsulates" --> F["CameraFrame"]
        G["ImageArchive"] -- "Reads" --> A
        H["scripts/demo.py"] -- "Instantiates" --> E
    end

    A --> G
    B --> F
    D --> E
    F -- "Image Patches" --> I["QwenDriveForPlanning"]
    E -- "Trajectory/Context" --> I
```
**Sources:** [data/demo/frames.parquet:1-1](), [README.md:129-131]()

---

## Running the Bundled Demo

The repository includes a standalone demo script `scripts/demo.py` and sample data in `data/demo/` to verify the installation and model performance on motion planning and VQA tasks.

### Demo Data Structure
The demo data includes sample scenes from the Waymo Open Dataset (WOD-E2E) [data/demo/frames.parquet:1-1]().

*   **`data/demo/frames.parquet`**: A memory-mappable archive containing JPEG images for multiple scenes (e.g., `scene0_0.jpg` to `scene3_11.jpg`) [data/demo/frames.parquet:1-1]().
*   **`data/demo/frames/`**: Individual JPEG files used for testing the image loading pipeline [data/demo/frames/scene0_0.jpg:1-1]().

### Execution Example
To run a planning inference on the demo data, use the `scripts/demo.py` script. The model loads the VLM and attaches the requested head (e.g., `planner-sft` or `planner-rl`) [README.md:129-131]().

```python
# Conceptual usage based on README architecture
from qwen_drive import QwenDriveForPlanning

# Load VLM with the Planning Expert head
model = QwenDriveForPlanning.from_pretrained(
    "Qwen-Drive-1.0-4B", 
    head_path="planner-sft"
)
```

**Sources:** [README.md:120-131](), [data/demo/frames.parquet:1-1](), [data/demo/frames/scene0_0.jpg:1-1]()

---

## System Architecture: Shared Backbone and Heads

The model utilizes a shared representation that feeds into different task-specific experts. The `QwenDriveForPlanning` class manages the interaction between the VLM KV-cache and the external modules.

### Component Interaction
```mermaid
graph LR
    subgraph "Shared VLM Backbone"
        VLM["Qwen3.5-4B Decoder"]
    end

    subgraph "Task Heads"
        PE["Planning Expert (Diffusion-Transformer)"]
        PH["BEV Perception Head"]
    end

    VLM -- "KV-Cache / Representations" --> PE
    VLM -- "Shared Features" --> PH
    
    subgraph "Inference Outputs"
        Traj["Future Trajectories"]
        VQA["Language Responses"]
        BEV["3D Detection / Occ / Map"]
    end

    PE --> Traj
    VLM --> VQA
    PH --> BEV
```
**Sources:** [README.md:27-38](), [README.md:120-127]()

---

## Summary of Capabilities
New users can verify the following capabilities using the provided scripts:
1.  **Motion Planning**: Generating 50-waypoint ego-trajectories using the `Planning Expert` [README.md:36-37]().
2.  **Driving VQA**: Answering complex reasoning questions about the driving scene using the `LLM Decoder` [README.md:38]().
3.  **3D Perception**: Probing the 3D structure (detection, occupancy, map) via the `BEV Perception Head` [README.md:32-35]().

**Sources:** [README.md:25-50]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/overview.png](assets/overview.png)

</details>



Qwen-Drive-1.0 is organized into a modular structure that separates the vision-language model (VLM) planning logic from the high-fidelity 3D perception components. This separation allows the model to function as a unified driving agent while maintaining an explicit, inspectable interface for 3D scene structure through the perception head [README.md:25-39]().

## Repository Layout

The repository is divided into core source code, utility scripts, documentation, and sample data.

| Directory | Description |
| :--- | :--- |
| `src/qwen_drive/` | Core logic for the VLM, Planning Expert, and trajectory handling. |
| `src/qwen_drive_perception/` | Implementation of the BEV Perception Head, including 3D detection and occupancy. |
| `scripts/` | Entry points for inference, evaluation on benchmarks, and data preparation. |
| `docs/` | Technical documentation and evaluation results. |
| `data/` | Sample datasets for testing (e.g., `data/demo/`). |
| `assets/` | Static assets like the architecture overview and logo. |

**Sources:** [README.md:63-64](), [README.md:120-127]()

---

## Core Packages and Logic Flow

The system architecture follows a "Shared VLM + Task-Specific Heads" design. The `qwen_drive` package handles the high-level reasoning and motion planning, while `qwen_drive_perception` provides the 3D spatial grounding.

### 1. Planning and VLM (`src/qwen_drive/`)
This package contains the `QwenDriveForPlanning` class, which serves as the primary interface for both Visual Question Answering (VQA) and motion planning. It loads the Qwen3.5-4B backbone and attaches the Planning Expert.

*   **Planning Expert:** Located in `src/qwen_drive/planning_expert.py`, this module implements a diffusion-transformer that generates future ego trajectories by conditioning on the VLM's KV-cache [README.md:36-37]().
*   **Scene Representation:** `src/qwen_drive/scene.py` defines the `DrivingScene` and `CameraFrame` abstractions used to pack multimodal inputs (images and text) for the model.

### 2. BEV Perception (`src/qwen_drive_perception/`)
This package implements the **BEV Perception Head**, which performs 3D object detection, semantic occupancy prediction, and BEV map segmentation [README.md:32-35]().

*   **Architecture:** It utilizes a `BEVFormerModelV2` backbone, integrating deformable attention and temporal modules to transform multi-camera images into a unified Bird's-Eye-View (BEV) representation.
*   **Decoders:** Includes specific heads for detection (`heads.py`), occupancy (`occ_refiner.py`), and map segmentation (`map_seg.py`).

### Data Flow Diagram: Perception vs. Planning
The following diagram illustrates how the two packages interact with the shared VLM backbone.

**System Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        IMG["Multi-Camera Images"]
        TXT["Text Prompt / Instructions"]
    end

    subgraph "src/qwen_drive (VLM Backbone)"
        VLM["Qwen3.5-4B VLM"]
        KV["Shared KV-Cache"]
    end

    subgraph "src/qwen_drive (Planning)"
        PE["PlanningExpert"]
        TRAJ["Ego Trajectory (Waypoints)"]
    end

    subgraph "src/qwen_drive_perception"
        PH["BEV Perception Head"]
        DET["3D Bounding Boxes"]
        OCC["Semantic Occupancy"]
        MAP["BEV Map Seg"]
    end

    IMG --> VLM
    TXT --> VLM
    VLM --> KV
    KV --> PE
    KV --> PH
    PE --> TRAJ
    PH --> DET
    PH --> OCC
    PH --> MAP
```
**Sources:** [README.md:27-40](), [README.md:122-127]()

---

## Model Artifacts Structure

When downloading the model (e.g., `Qwen-Drive-1.0-4B`), the files are organized to reflect the code's package separation. The VLM sits at the root, while task-specific heads are contained in subdirectories.

```text
Qwen-Drive-1.0-4B/          # Root: Qwen3.5-4B VLM (VQA mode)
├── planner-sft/            # Weights for src.qwen_drive.planning_expert
├── planner-rl/             # Weights for RL-optimized Planning Expert
└── perception/             # Weights for src.qwen_drive_perception
```

**Sources:** [README.md:120-127]()

---

## Code Entity Mapping

This diagram bridges the conceptual "Natural Language Space" (user instructions and scene descriptions) to the "Code Entity Space" (classes and functions).

**Entity Mapping: VLM to Planning**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Instruction["'Drive safely to the intersection'"]
        VQA_Query["'What is the color of the traffic light?'"]
    end

    subgraph "Code Entity Space (src/qwen_drive/)"
        DS["DrivingScene Class"]
        QDP["QwenDriveForPlanning Class"]
        PEXP["PlanningExpert Class"]
        RUN["model.run() Function"]
    end

    Instruction --> DS
    VQA_Query --> DS
    DS --> QDP
    QDP --> PEXP
    PEXP --> RUN
```
**Sources:** [README.md:27-39](), [README.md:129-131]()

---

## Script Entry Points

The `scripts/` directory provides the operational interface for the repository:

*   **`demo.py`**: A unified entry point for testing VQA and Planning on sample data.
*   **`run_planning.py`**: Large-scale inference for planning benchmarks (NAVSIM, Waymo, PhysicalAI).
*   **`run_perception.py`**: Inference script for the BEV perception head.
*   **`pack_images.py`**: Utility to bundle raw images into `.parquet` archives for high-performance loading via `src/qwen_drive/images.py`.

**Sources:** [README.md:63-64](), [README.md:122-127]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/overview.png](assets/overview.png)
- [assets/perception.png](assets/perception.png)
- [assets/planning.png](assets/planning.png)

</details>



The Qwen-Drive-1.0 architecture is designed as a unified Vision-Language Model (VLM) for autonomous driving. It leverages a shared natively multimodal backbone to support three primary functional pillars: **3D Perception**, **Visual Question Answering (VQA)**, and **Motion Planning** [README.md:27-30]().

The system follows a modular "Shared Backbone + Task-Specific Heads" design. By sharing representations across perception, language, and planning, the model achieves specialized driving competence while retaining broad visual understanding and instruction-following capabilities [README.md:40-41]().

### System Block Diagram

The following diagram illustrates the relationship between the shared Qwen3.5-4B VLM and the specialized external modules.

**Qwen-Drive-1.0 Unified Architecture**
```mermaid
graph TD
    subgraph "Input Space"
        Images["Multi-View Camera Ring"]
        Prompt["Instruction / Question"]
        State["Ego-State / History"]
    end

    subgraph "Shared VLM Backbone"
        VLM_Base["Qwen3.5-4B VLM"]
        KV_Cache["Shared KV-Cache"]
    end

    subgraph "Task-Specific Heads"
        direction TB
        VQA_Head["LLM Decoder (VQA)"]
        Plan_Expert["Planning Expert (Diffusion-Transformer)"]
        BEV_Head["BEV Perception Head"]
    end

    subgraph "Output Space"
        Traj["Future Trajectory (Waypoints)"]
        Text["Natural Language Response"]
        BEV_Map["3D Boxes / Occupancy / Map"]
    end

    Images --> VLM_Base
    Prompt --> VLM_Base
    VLM_Base --> KV_Cache
    
    KV_Cache --> VQA_Head
    KV_Cache --> Plan_Expert
    KV_Cache --> BEV_Head
    
    State --> Plan_Expert
    
    VQA_Head --> Text
    Plan_Expert --> Traj
    BEV_Head --> BEV_Map
```
**Sources:** [README.md:27-40](), [assets/overview.png:1-46]()

---

### Shared VLM Backbone
The core of the system is the **Qwen3.5-4B** vision-language model. This backbone processes multi-view camera inputs and textual prompts into a shared representation space. In planning and VQA modes, the VLM's KV-cache is generated once and then accessed by the downstream heads to ensure computational efficiency and representational consistency [README.md:27-30]().

*   **Model Loading:** The system is initialized via the `QwenDriveForPlanning` class, which handles the integration of the base VLM and the selected heads.
*   **Configuration:** The `QwenDriveConfig` class manages hyperparameters for both the backbone and the attached modules.

For details on the backbone and KV-cache sharing, see **[VLM Base and Model Loading](#2.1)**.

---

### Planning Expert
The **Planning Expert** is a specialized module that generates future ego-vehicle trajectories. It is implemented as a diffusion-transformer that conditions on the shared VLM representations through joint cross-attention [README.md:36-37]().

**Planning Data Flow and Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Plan for the next 5 seconds'"]
    end

    subgraph "Code Entity Space (src/qwen_drive/)"
        QwenDrive["QwenDriveForPlanning"]
        Expert["PlanningExpert (diffusion_transformer)"]
        Output["QwenDriveOutput"]
    end

    UserPrompt --> QwenDrive
    QwenDrive -- "KV-Cache Conditioning" --> Expert
    Expert -- "Flow-Matching Sampling" --> Output
    Output -- "waypoint_tokens" --> Trajectory["ego_trajectory (50 waypoints)"]
```
**Sources:** [README.md:55-64](), [assets/planning.png:1-37]()

The expert supports two primary variants:
1.  **planner-sft:** Imitation-trained on human driving data.
2.  **planner-rl:** Further optimized using reward-based reinforcement learning to improve benchmark performance [README.md:124-125]().

For details on the diffusion architecture and sampling, see **[Planning Expert](#2.2)**.

---

### BEV Perception Head
The **BEV Perception Head** serves as an explicit interface to the 3D scene structure. It performs 3D object detection, semantic occupancy prediction, and Bird's-Eye-View (BEV) map segmentation [README.md:32-35]().

**Perception Component Mapping**
```mermaid
graph TD
    subgraph "VLM Latents"
        Feats["Shared Visual Features"]
    end

    subgraph "Perception Head (src/qwen_drive_perception/)"
        BEVFormer["BEVFormerModelV2"]
        DetHead["Detection Decoder (3D Boxes)"]
        OccHead["Occupancy Refiner"]
        MapHead["Map Segmentation Decoder"]
    end

    Feats --> BEVFormer
    BEVFormer --> DetHead
    BEVFormer --> OccHead
    BEVFormer --> MapHead
```
**Sources:** [README.md:32-35](), [assets/perception.png:1-22]()

While the Planning Expert provides end-to-end driving, the Perception Head provides inspectable outputs that probe the 3D information accessible within the shared representations [README.md:33-35]().

For details on the perception architecture, see **[BEV Perception Module](#3)**.

---

### Inference Modes
The architecture supports three distinct operational modes defined in the `InferenceMode` enumeration:
*   **VQA:** Standard vision-language interaction using the original LLM decoder.
*   **DIRECT_PLANNING:** Zero-shot or prompted planning without intermediate reasoning.
*   **REASONING_PLANNING:** Chain-of-thought planning where the VLM generates a rationale before the Planning Expert produces the trajectory.

For details on mode switching and the `QwenDriveOutput` structure, see **[Inference Modes](#2.3)**.

---

# Page: VLM Base and Model Loading

# VLM Base and Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical deep dive into the vision-language backbone of Qwen-Drive-1.0. It covers the architectural integration of the Qwen3.5-4B VLM, the configuration mechanisms for task-specific heads, and the resource-sharing strategies (such as KV-cache reuse) that enable unified perception, reasoning, and planning.

## Qwen3.5-4B VLM Backbone

Qwen-Drive-1.0 utilizes the natively multimodal **Qwen3.5-4B** as its shared foundational backbone [README.md:27-29](). This VLM serves as the primary feature extractor and reasoning engine for all downstream tasks. Unlike traditional modular pipelines that use separate encoders for vision and language, Qwen-Drive maintains the original VLM's LLM Decoder to handle both General VQA and Driving VQA tasks [README.md:38-38]().

The VLM is designed to be extensible, allowing external modules to attach to its internal representations:
*   **BEV Perception Head**: A probe for 3D object detection, occupancy, and map segmentation [README.md:32-35]().
*   **Planning Expert**: A diffusion-based module that conditions on the VLM's latent features to generate trajectories [README.md:36-37]().

### Data Flow: From Pixels to Shared Latents

The following diagram illustrates how the VLM processes input data and distributes representations to the specialized heads.

**VLM Representation Sharing Architecture**
```mermaid
graph TD
    subgraph "Input Space"
        IMG["Surround Camera Images"]
        TXT["Text Prompt / Instructions"]
    end

    subgraph "QwenDriveForPlanning (VLM Backbone)"
        CONFIG["QwenDriveConfig"]
        LLM["Qwen3.5-4B LLM Decoder"]
        KVC["Shared KV-Cache"]
    end

    subgraph "Task Heads"
        VQA["VQA Decoding Path"]
        PLAN["Planning Expert (Diffusion)"]
        PERC["BEV Perception Head"]
    end

    IMG --> LLM
    TXT --> LLM
    CONFIG --> LLM
    LLM --> KVC
    KVC --> VQA
    KVC --> PLAN
    KVC --> PERC
```
Sources: [README.md:27-38](), [README.md:123-127]()

## Model Loading and Configuration

The primary entry point for loading the model is the `QwenDriveForPlanning.from_pretrained()` method. This class encapsulates the VLM and provides the infrastructure to attach the imitation-trained (`planner-sft`) or reward-optimized (`planner-rl`) experts [README.md:123-131]().

### The Configuration Class: `QwenDriveConfig`

The `QwenDriveConfig` class manages the hyperparameters for both the base VLM and the attached heads. It ensures that the hidden dimensions and attention heads of the Planning Expert match the output space of the Qwen3.5 backbone.

### Weight Distribution

The model weights are organized to facilitate modular loading. The base VLM occupies the root directory, while specialized heads are stored in subfolders [README.md:120-127]().

| Component | Size | Description |
| :--- | :--- | :--- |
| **Qwen-Drive-1.0-4B** | 9.1 GB | The base VLM; handles VQA mode independently. |
| **planner-sft** | 2.1 GB | Planning Expert trained via Behavior Cloning (SFT). |
| **planner-rl** | 2.1 GB | Planning Expert optimized via Reinforcement Learning. |
| **perception** | 0.5 GB | BEV perception head for detection and occupancy. |

Sources: [README.md:120-131]()

## VQA Decoding and KV-Cache Sharing

Qwen-Drive-1.0 achieves efficiency by sharing the VLM's **Key-Value (KV) cache** across different task heads. When the model operates in `REASONING_PLANNING` mode, it first performs a VQA-style reasoning step to analyze the scene before the Planning Expert generates waypoints.

### VQA Decoding Path

The VQA path follows standard LLM autoregressive decoding. It uses a set of default parameters, referred to as `VQA_DECODE_DEFAULTS`, to ensure consistent reasoning quality. This path is used for:
1.  **General VQA**: Answering arbitrary questions about the visual environment [README.md:87-99]().
2.  **Driving VQA**: Specific reasoning about traffic rules, actor behavior, and safety [README.md:66-78]().

### Unified Data Space

The VLM's internal representations serve as a "bridge" between the natural language space (textual prompts) and the physical code entities (trajectories and perception masks).

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Q["'Is it safe to change lanes?'"]
        I["'Turn left at the intersection'"]
    end

    subgraph "Model Latents (Shared)"
        LAT["VLM Hidden States / KV-Cache"]
    end

    subgraph "Code Entity Space"
        TRAJ["Trajectory (50 waypoints)"]
        BOX["3D Bounding Boxes"]
        OCC["Occupancy Grid"]
    end

    Q --> LAT
    I --> LAT
    LAT --> TRAJ
    LAT --> BOX
    LAT --> OCC
```
Sources: [README.md:27-40](), [README.md:82-85]()

## Staged Training and Specialization

The model is loaded in a state that reflects a staged training strategy. This strategy integrates:
1.  **Perception Objectives**: Mapping heterogeneous annotations into a shared label space [README.md:40-40]().
2.  **Language Objectives**: Re-annotating driving VQA responses for factual consistency [README.md:40-40]().
3.  **Planning Objectives**: Standardizing trajectories into a unified waypoint representation [README.md:40-40]().

By loading the `planner-rl` head, the model utilizes weights that have undergone reward optimization specifically for benchmark objectives like the NAVSIM PDM score [README.md:57-62]().

Sources: [README.md:40-40](), [README.md:55-64]()

---

# Page: Planning Expert

# Planning Expert

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/planning.png](assets/planning.png)

</details>



The **Planning Expert** is a task-specific diffusion-based transformer module designed to generate safe and feasible future ego-trajectories. It operates by conditioning on the shared representations from the Qwen3.5-4B VLM backbone, specifically performing joint cross-attention over the VLM's KV-cache to extract spatial and semantic driving context.

## Architecture Overview

The Planning Expert utilizes a Diffusion Transformer (DiT) architecture to model the distribution of future trajectories. Unlike the autoregressive VLM, the Planning Expert is a non-autoregressive head that predicts a sequence of 50 waypoints (5 seconds at 10 Hz) in a single forward pass through iterative refinement.

### System Integration
The following diagram illustrates how the `PlanningExpert` class interacts with the `QwenDriveForPlanning` base model and the VLM's internal states.

**Planning Expert System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (VLM)"
        A["VLM Prompt (Reasoning/VQA)"] -- "Forward Pass" --> B["LLM Decoder Layers"]
        B -- "KV-Cache" --> C["Shared Hidden States"]
    end

    subgraph "Code Entity Space (Planning Expert)"
        direction TB
        D["planning_expert.py: PlanningExpert"]
        E["planning_expert.py: PlanningTransformerBlock"]
        F["planning_expert.py: TrajectoryTokenizer"]
        G["planning_expert.py: AdaptiveLayerNorm"]
        
        C -- "Joint Cross-Attention" --> E
        F -- "Waypoint Embeddings" --> E
        G -- "Time & Mode Conditioning" --> E
        E -- "Iterative Refinement" --> H["Predicted Trajectory"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [src/qwen_drive/planning_expert.py:12-25](), [src/qwen_drive/planning_expert.py:250-280](), [README.md:27-37]()

---

## Diffusion Transformer Implementation

The core of the planner is a stack of transformer blocks that process noisy trajectory tokens.

### Waypoint Token Construction
Trajectories are represented as a sequence of $T=50$ waypoints. Each waypoint consists of $(x, y, \theta)$, representing the ego-vehicle's 2D position and heading in the current ego-coordinate frame [src/qwen_drive/trajectory.py:10-45]().
1.  **Normalization**: Raw waypoints are normalized using per-channel statistics (mean/std) defined in the configuration.
2.  **Embedding**: The `TrajectoryTokenizer` projects these 3D coordinates into the hidden dimension of the Planning Expert [src/qwen_drive/planning_expert.py:45-60]().
3.  **Noising**: During training and inference, Gaussian noise is added to these embeddings according to the flow-matching schedule.

### Adaptive Layer Normalization (AdaLN)
To condition the transformer on the diffusion timestep $t$ and the specific `InferenceMode`, the expert uses `AdaptiveLayerNorm`. This module predicts scale and shift parameters for the hidden states based on an embedding of $(t, \text{mode})$ [src/qwen_drive/planning_expert.py:85-110]().

### Joint Cross-Attention
The Planning Expert does not just take the final VLM output. Instead, each `PlanningTransformerBlock` performs cross-attention over the full KV-cache of the VLM [src/qwen_drive/planning_expert.py:140-175](). This allows the planner to "probe" specific patches of the input images or specific words in the reasoning prompt that are most relevant to the current planning step.

**Data Flow: VLM to Planning Expert**
```mermaid
sequenceDiagram
    participant VLM as QwenDriveForPlanning
    participant PE as PlanningExpert
    participant FM as FlowMatchingSampler

    VLM->>VLM: Forward pass (Images + Prompt)
    VLM-->>PE: Extract KV-Cache (hidden_states)
    FM->>PE: Input Noisy Trajectory (z_t) + Timestep (t)
    loop Euler Steps
        PE->>PE: AdaptiveLayerNorm(t, mode)
        PE->>VLM: Joint Cross-Attention(z_t, KV-Cache)
        PE->>PE: Self-Attention(z_t)
        PE->>FM: Predict Velocity (v)
        FM->>FM: Update z_t -> z_{t-dt}
    end
    PE->>VLM: Return Final Trajectory
```
Sources: [src/qwen_drive/planning_expert.py:285-320](), [src/qwen_drive/planning_expert.py:350-380]()

---

## Flow-Matching and Sampling

The model is trained using a flow-matching objective, which simplifies the diffusion process by learning a straight-line vector field between noise and data.

### Euler Steps
During inference, the model uses a `FlowMatchingSampler` with a fixed number of Euler integration steps (typically 8 or 16).
*   **Initial State**: $z_1 \sim \mathcal{N}(0, I)$.
*   **Update Rule**: $z_{t-\Delta t} = z_t - v(z_t, t, \text{context}) \cdot \Delta t$.
*   **Final State**: $z_0$ is decoded into the predicted trajectory.

### Planner Variants: SFT vs RL
The repository provides two versions of the Planning Expert weights:
1.  **planner-sft**: Trained via Imitation Learning (Supervised Fine-Tuning) on human driving trajectories from Waymo, NAVSIM, and PhysicalAI datasets [README.md:61-65]().
2.  **planner-rl**: The SFT model further optimized using Reinforcement Learning. It uses the PDM-Score (for NAVSIM) and RFS (for Waymo) as reward signals to minimize safety infractions like collisions or off-road driving [README.md:55-59]().

Sources: [README.md:120-128](), [src/qwen_drive/planning_expert.py:400-419]()

---

## Key Classes and Functions

| Class/Function | File Path | Description |
| :--- | :--- | :--- |
| `PlanningExpert` | `planning_expert.py` | Main module managing the DiT blocks and sampling logic. |
| `PlanningTransformerBlock` | `planning_expert.py` | Implements self-attention on waypoints and cross-attention on VLM cache. |
| `TrajectoryTokenizer` | `planning_expert.py` | Projects $(x, y, \theta)$ waypoints into the transformer latent space. |
| `AdaptiveLayerNorm` | `planning_expert.py` | Conditions the expert on diffusion time and inference mode. |
| `forward()` | `planning_expert.py` | Computes the vector field (velocity) for a given noisy trajectory. |

Sources: [src/qwen_drive/planning_expert.py:12-419]()

---

# Page: Inference Modes

# Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the three inference modes available in Qwen-Drive-1.0: `VQA`, `DIRECT_PLANNING`, and `REASONING_PLANNING`. It explains how each mode influences the Vision-Language Model (VLM) prompt and the conditioning of the Planning Expert, guides on when to use the `planner-rl` versus `planner-sft` variants, and describes the `QwenDriveOutput` dataclass returned by the `model.run()` method.

## Overview of Inference Modes

Qwen-Drive-1.0 supports three distinct inference modes, each designed for different use cases and leveraging the shared VLM backbone in specific ways. These modes are defined by the `InferenceMode` enum [src/qwen_drive/model.py:100-103](). The choice of inference mode dictates the VLM's prompt construction and how the Planning Expert is conditioned.

```mermaid
graph TD
    subgraph "Qwen-Drive-1.0 Model"
        A[Input: Images, Optional Prompt] --> B{InferenceMode Selection}
        B -- VQA --> C[VLM Prompt: VQA Template]
        B -- DIRECT_PLANNING --> D[VLM Prompt: Planning Template]
        B -- REASONING_PLANNING --> E[VLM Prompt: Reasoning + Planning Template]
        C --> F[VLM (Qwen3.5-4B)]
        D --> F
        E --> F
        F -- VLM Embeddings --> G{Task Head Selection}
        G -- VQA --> H[LLM Decoder]
        G -- DIRECT_PLANNING --> I[Planning Expert]
        G -- REASONING_PLANNING --> I
        H --> J[Output: VQA Response (text)]
        I --> K[Output: Trajectory]
        J & K --> L[QwenDriveOutput]
    end
```
**Diagram 1: Qwen-Drive-1.0 Inference Flow**

Sources: [src/qwen_drive/model.py:100-103]()

### VQA Mode

In `VQA` mode, the model operates as a standard Vision-Language Model, focusing on visual question answering. The VLM is prompted with a VQA-specific template, and its LLM decoder generates a textual response. This mode does not involve the Planning Expert.

*   **VLM Prompt:** The input prompt is formatted for general or driving-specific VQA tasks.
*   **Expert Conditioning:** The Planning Expert is not engaged.
*   **Output:** A textual response from the VLM's LLM decoder.
*   **Use Case:** Answering questions about the driving scene, general visual understanding, and instruction following. This mode is suitable for evaluating the model's performance on benchmarks like LingoQA, Ego3D, and WaymoQA [README.md:67-78]().

Sources: [README.md:38-39](), [README.md:67-78]()

### DIRECT_PLANNING Mode

The `DIRECT_PLANNING` mode is designed for straightforward trajectory generation. The VLM is prompted with a planning-specific template, and its embeddings directly condition the Planning Expert to output a trajectory.

*   **VLM Prompt:** The VLM receives a prompt tailored for planning, typically focusing on the current driving context and desired behavior.
*   **Expert Conditioning:** The Planning Expert is directly conditioned on the VLM's representations.
*   **Output:** A predicted trajectory from the Planning Expert.
*   **Use Case:** Generating ego trajectories in scenarios where explicit reasoning steps are not required or are implicitly handled by the VLM's internal representations. This mode is often used for performance evaluation on planning benchmarks like NAVSIM, Waymo Open Dataset E2E, and NVIDIA PhysicalAI [README.md:53-59]().

Sources: [README.md:35-37](), [README.md:53-59]()

### REASONING_PLANNING Mode

`REASONING_PLANNING` mode combines VLM reasoning with trajectory generation. The VLM first generates a textual reasoning output based on a reasoning-oriented prompt, and then this reasoning output, along with the VLM's embeddings, conditions the Planning Expert to produce a trajectory. This allows for more interpretable and complex planning behaviors.

*   **VLM Prompt:** The VLM is prompted to first generate a reasoning chain or explanation, followed by a planning instruction.
*   **Expert Conditioning:** The Planning Expert is conditioned on both the VLM's internal representations and potentially the generated textual reasoning.
*   **Output:** A textual reasoning output from the VLM, followed by a predicted trajectory from the Planning Expert.
*   **Use Case:** Scenarios requiring explicit reasoning, decision-making, or when interpretability of the planning process is important. This mode can be particularly useful for complex driving situations where the model needs to explain its actions.

Sources: [src/qwen_drive/model.py]() (Implicit in the overall model structure)

## Planner Variants: `planner-sft` vs `planner-rl`

Qwen-Drive-1.0 provides two variants of the Planning Expert: `planner-sft` and `planner-rl`. Both are diffusion-transformer architectures [src/qwen_drive/planning_expert.py]() that condition on shared VLM representations [README.md:35-37]().

*   **`planner-sft` (Supervised Fine-Tuning):** This variant is trained using imitation learning, directly mimicking expert demonstrations.
    *   **Characteristics:** Generally provides a good baseline performance and is robust across various scenarios.
    *   **When to use:** For general planning tasks, when a stable and predictable behavior is desired, or as a starting point for further optimization. It shows strong performance on open-loop metrics like minADE [README.md:59]().
*   **`planner-rl` (Reinforcement Learning):** This variant is the `planner-sft` expert after reward optimization on specific benchmark objectives.
    *   **Characteristics:** Often achieves higher performance on closed-loop metrics and specific benchmark scores due to direct optimization for those objectives.
    *   **When to use:** When maximizing performance on specific benchmarks like NAVSIM PDMS or Waymo RFS is critical [README.md:57-58](). It might exhibit slightly different behaviors compared to `planner-sft` due to the reward shaping.

The model weights for these variants are organized in subfolders: `Qwen-Drive-1.0-4B/planner-sft/` and `Qwen-Drive-1.0-4B/planner-rl/` [README.md:124-125]().

Sources: [README.md:55-59](), [README.md:124-125](), [src/qwen_drive/planning_expert.py]()

## `QwenDriveOutput` Dataclass

The `model.run()` method returns a `QwenDriveOutput` dataclass [src/qwen_drive/model.py:105-112]() which encapsulates the results of the inference operation. The contents of this dataclass vary depending on the `InferenceMode` used.

```python
@dataclass
class QwenDriveOutput:
    """Output of the QwenDrive model."""

    vqa_output: Optional[str] = None
    trajectory: Optional[torch.Tensor] = None  # (B, T, 3)
    trajectory_scores: Optional[torch.Tensor] = None  # (B, num_samples)
    perception_output: Optional[QwenDrivePerceptionOutput] = None
```
**Code Snippet 1: QwenDriveOutput Dataclass Definition**

*   `vqa_output: Optional[str]`: This field contains the textual output from the VLM's LLM decoder. It is populated when `InferenceMode.VQA` or `InferenceMode.REASONING_PLANNING` is used.
*   `trajectory: Optional[torch.Tensor]`: This field holds the predicted trajectory as a `torch.Tensor` of shape `(B, T, 3)`, where `B` is the batch size, `T` is the number of waypoints (typically 50), and `3` represents (x, y, heading) for each waypoint. This is populated when `InferenceMode.DIRECT_PLANNING` or `InferenceMode.REASONING_PLANNING` is used.
*   `trajectory_scores: Optional[torch.Tensor]`: This field contains scores associated with the generated trajectories, typically used when multiple trajectory samples are generated. Its shape is `(B, num_samples)`.
*   `perception_output: Optional[QwenDrivePerceptionOutput]`: This field contains the output from the BEV Perception Head, if it was enabled during inference. The `QwenDrivePerceptionOutput` dataclass itself contains detailed perception results such as 3D object detections, semantic occupancy, and BEV map segmentation.

```mermaid
classDiagram
    class QwenDriveOutput {
        +vqa_output: Optional[str]
        +trajectory: Optional[torch.Tensor]
        +trajectory_scores: Optional[torch.Tensor]
        +perception_output: Optional[QwenDrivePerceptionOutput]
    }
    class QwenDrivePerceptionOutput {
        +boxes_3d: List[torch.Tensor]
        +labels_3d: List[torch.Tensor]
        +scores_3d: List[torch.Tensor]
        +occupancy_logits: torch.Tensor
        +map_seg_logits: torch.Tensor
    }
    class InferenceMode {
        <<enumeration>>
        VQA
        DIRECT_PLANNING
        REASONING_PLANNING
    }
    class QwenDriveForPlanning {
        +run(images, prompt, mode: InferenceMode) QwenDriveOutput
    }

    QwenDriveForPlanning --> QwenDriveOutput : returns
    QwenDriveOutput --> QwenDrivePerceptionOutput : contains
    QwenDriveForPlanning --> InferenceMode : uses
```
**Diagram 2: QwenDriveOutput and InferenceMode Relationship**

Sources: [src/qwen_drive/model.py:105-112]()

---

# Page: BEV Perception Module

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

# Page: Perception Architecture

# Perception Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/perception.png](assets/perception.png)

</details>



The perception subsystem of Qwen-Drive-1.0 is a multi-task Bird's-Eye-View (BEV) framework designed to extract structured 3D information from a surround-camera ring. It performs three primary tasks: 3D object detection, semantic occupancy prediction, and BEV map segmentation. The architecture leverages a shared VLM backbone (Qwen3.5-4B) and translates perspective-view image features into a unified BEV representation using deformable attention and voxel pooling.

## System Overview and Data Flow

The perception pipeline follows a sequence of feature extraction, view transformation, temporal refinement, and task-specific decoding.

```mermaid
graph TD
    subgraph "Image Space"
        IMG["Surround Images (6-8)"] --> BACKBONE["Qwen3.5-4B Backbone"]
        BACKBONE --> FPN["SimpleFPN (fpn.py)"]
    end

    subgraph "View Transformation (view_transform.py)"
        FPN --> DEPTH["DepthNet"]
        DEPTH --> VOXEL["UVTR Voxel Pooling"]
    end

    subgraph "BEV Space (bev_encoder.py)"
        VOXEL --> BEV_ENC["BEVFormerEncoder"]
        BEV_ENC --> TEMP_ATTN["Temporal Self-Attention"]
        TEMP_ATTN --> BEV_FEAT["Refined BEV Features"]
    end

    subgraph "Task Heads"
        BEV_FEAT --> DET_HEAD["Detection Head (heads.py)"]
        BEV_FEAT --> OCC_HEAD["Occupancy Refiner (occ_refiner.py)"]
        BEV_FEAT --> MAP_HEAD["Map Segmentation (map_seg.py)"]
    end

    DET_HEAD --> OUT_3D["3D Bounding Boxes"]
    OCC_HEAD --> OUT_OCC["Semantic Occupancy"]
    MAP_HEAD --> OUT_MAP["Map Rasters"]
```
**Sources:** `src/qwen_drive_perception/model.py:1-243`(), `src/qwen_drive_perception/bev_encoder.py:1-150`()

## Core Components

### QwenDrivePerception and BEVFormerModelV2
The top-level wrapper `QwenDrivePerception` manages the initialization and execution of the perception suite [src/qwen_drive_perception/model.py:20-50](). It instantiates `BEVFormerModelV2`, which acts as the central coordinator for the vision backbone, FPN adaptors, and the BEV encoder-decoder stack [src/qwen_drive_perception/model.py:85-120]().

### Feature Extraction and FPN
The model utilizes the `SimpleFPN` class to bridge the high-resolution features from the VLM backbone to the perception heads [src/qwen_drive_perception/fpn.py:10-45](). It performs lateral connections and top-down smoothing to generate a multi-scale feature pyramid that is robust for both small objects (detection) and large structures (map segmentation).

### View Transformation (UVTR & DepthNet)
To transform 2D image features into 3D space, the system uses a `DepthNet` to estimate categorical depth distributions for each pixel [src/qwen_drive_perception/view_transform.py:50-90](). These are then used by the `UVTR` (Uncertainty-aware Voxel TRansformer) logic to perform voxel pooling, where image features are projected into a 3D voxel grid based on the estimated depth and camera intrinsics [src/qwen_drive_perception/view_transform.py:110-160]().

**Sources:** `src/qwen_drive_perception/view_transform.py:1-200`(), `src/qwen_drive_perception/fpn.py:1-60`()

## BEV Encoding and Attention Mechanisms

The BEV representation is refined through a series of transformer layers defined in `BEVFormerEncoder` [src/qwen_drive_perception/bev_encoder.py:30-80]().

### Deformable and Temporal Attention
The model employs specialized attention mechanisms to handle the high dimensionality of BEV grids:
*   **Spatial Cross-Attention:** Uses `MSDeformableAttention3D` to sample features from the multi-view images based on BEV query positions [src/qwen_drive_perception/attention.py:15-50]().
*   **Temporal Self-Attention:** Implemented in `TemporalSelfAttention`, this mechanism allows the current BEV grid to query features from previous frames, ensuring temporal consistency and helping to reason about velocity and occlusions [src/qwen_drive_perception/attention.py:70-110]().

### Perception Transformer
The `PerceptionTransformer` coordinates the flow between the encoder and the various decoders [src/qwen_drive_perception/perception_transformer.py:20-65](). It ensures that the BEV queries are correctly initialized and passed through the `BEVFormerEncoder` layers.

**Sources:** `src/qwen_drive_perception/attention.py:1-150`(), `src/qwen_drive_perception/perception_transformer.py:1-100`()

## Task-Specific Decoders

| Decoder | Class/File | Responsibility |
| :--- | :--- | :--- |
| **3D Detection** | `BEVFormerHead` ([heads.py]()) | Predicts 3D bounding boxes (x, y, z, w, l, h, yaw) and class labels using a query-based DETR-like approach [src/qwen_drive_perception/heads.py:40-95](). |
| **Occupancy** | `OccRefiner` ([occ_refiner.py]()) | Refines the coarse voxel grid into a high-resolution semantic occupancy grid, identifying which 3D volumes are occupied by specific classes [src/qwen_drive_perception/occ_refiner.py:15-60](). |
| **Map Seg** | `MapSegmentationHead` ([map_seg.py]()) | Decodes BEV features into semantic map layers (lanes, crosswalks, boundaries) as a multi-channel raster [src/qwen_drive_perception/map_seg.py:10-45](). |

**Sources:** `src/qwen_drive_perception/heads.py:1-120`(), `src/qwen_drive_perception/occ_refiner.py:1-80`(), `src/qwen_drive_perception/map_seg.py:1-60`()

## Implementation Details: CUDA Ops

To maintain real-time performance, the repository includes optimized CUDA kernels under `src/qwen_drive_perception/ops/`. These kernels handle the heavy lifting for:
*   **Multi-Scale Deformable Attention:** Optimized sampling for the transformer layers.
*   **Voxel Pooling:** Fast projection of image features into the 3D grid.

These ops must be compiled during environment setup to enable the `QwenDrivePerception` module.

```mermaid
classDiagram
    class QwenDrivePerception {
        +BEVFormerModelV2 model
        +forward(images, calib)
    }
    class BEVFormerModelV2 {
        +SimpleFPN fpn
        +BEVFormerEncoder encoder
        +PerceptionTransformer transformer
    }
    class BEVFormerEncoder {
        +TemporalSelfAttention temporal_attn
        +SpatialCrossAttention spatial_attn
    }
    class PerceptionTransformer {
        +BEVFormerHead det_head
        +OccRefiner occ_head
        +MapSegmentationHead map_head
    }
    QwenDrivePerception *-- BEVFormerModelV2
    BEVFormerModelV2 *-- BEVFormerEncoder
    BEVFormerModelV2 *-- PerceptionTransformer
```
**Sources:** `src/qwen_drive_perception/model.py:20-120`(), `src/qwen_drive_perception/perception_transformer.py:20-40`()

---

# Page: Perception Inference and Visualization

# Perception Inference and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/perception.png](assets/perception.png)
- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)
- [data/demo/perception/4d0d1ccbb1035a90/frame.json](data/demo/perception/4d0d1ccbb1035a90/frame.json)
- [data/demo/perception/4d0d1ccbb1035a90/gt.npz](data/demo/perception/4d0d1ccbb1035a90/gt.npz)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/lidar.npy](data/demo/perception/4d0d1ccbb1035a90/lidar.npy)

</details>



This page details the procedures for executing perception inference and visualizing the results using the `qwen_drive_perception` package. It covers the required data directory structure, coordinate system conventions, and the use of dedicated scripts for batch inference and rendering summary visualizations.

## 1. Perception Inference Workflow

Perception inference is handled by `scripts/run_perception.py` [scripts/run_perception.py:1-71](). This script initializes the `QwenDrivePerception` model [src/qwen_drive_perception/model.py:16-104]() and processes data organized into specific frame directories.

### Data Layout Requirements
To run inference on a specific frame, the data must be organized in a directory containing the following files:
*   **`frame.json`**: Metadata describing the dataset type (e.g., `nuplan` or `nuscenes`), camera order, and the multimodal content prompt [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-66]().
*   **`images/`**: A subdirectory containing the surround-camera ring images (e.g., `CAM_F0.jpg`, `CAM_L0.jpg`, etc.) [data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg:1-52]().
*   **`calib.npz`**: A NumPy archive containing camera intrinsics, sensor-to-lidar rotations/translations, and lidar-to-ego transforms [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7]().
*   **`lidar.npy`**: (Optional) Point cloud data in the LiDAR coordinate frame [data/demo/perception/4d0d1ccbb1035a90/lidar.npy:1-24]().
*   **`gt.npz`**: (Optional) Ground truth data for 3D boxes and occupancy, used for visualization comparisons [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1-1]().

### Running the Inference Script
The script loads the model weights and iterates through provided frame directories, saving results as a `.npz` file for each frame.

```bash
python scripts/run_perception.py \
    --checkpoint /path/to/qwen-drive-1.0-perception \
    --data-root data/demo/perception \
    --out-dir outputs/perception_results
```
*Sources: [scripts/run_perception.py:1-71](), [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-66]()*

## 2. Coordinate Conventions and Formats

Qwen-Drive-1.0 follows specific geometric conventions for its 3D detection and occupancy tasks.

### Coordinate Frames
1.  **LiDAR Frame**: The primary coordinate system for input point clouds and sensor calibration.
2.  **Ego Frame**: The vehicle-centered coordinate system. The `lidar2ego` matrix in `calib.npz` is used to transition between these spaces [data/demo/perception/4d0d1ccbb1035a90/calib.npz:6-7]().

### Box Format
3.  **3D Bounding Boxes**: Represented as `[x, y, z, w, l, h, yaw, vx, vy]`.
    *   `x, y, z`: Center position in meters.
    *   `w, l, h`: Width, Length, and Height in meters.
    *   `yaw`: Orientation angle.
    *   `vx, vy`: Velocity components (if applicable).

### Occupancy and Map Grid
The perception head outputs a Birds-Eye-View (BEV) representation.
*   **Occupancy**: A 3D grid (typically 200x200x16) representing the probability of space being occupied [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1]().
*   **Map Segmentation**: 2D rasters for road elements (drivable area, lane dividers, etc.).

*Sources: [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7](), [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1](), [src/qwen_drive_perception/heads.py:1-224]()*

## 3. Implementation and Data Flow

The following diagram illustrates the flow from raw data files to the final perception outputs within the code entity space.

### Data to Perception Output Flow
```mermaid
graph TD
    subgraph "Data Space"
        JSON["frame.json"]
        IMG["images/*.jpg"]
        CAL["calib.npz"]
    end

    subgraph "Code Entity Space (src/qwen_drive_perception/)"
        MOD["QwenDrivePerception (model.py)"]
        ENC["BEVFormerModelV2 (bev_encoder.py)"]
        DET["DetectionHead (heads.py)"]
        OCC["OccRefiner (occ_refiner.py)"]
        MAP["MapSegmentationHead (map_seg.py)"]
    end

    JSON --> MOD
    IMG --> MOD
    CAL --> MOD
    MOD --> ENC
    ENC --> DET
    ENC --> OCC
    ENC --> MAP

    DET --> OUT["results.npz (Boxes/Scores)"]
    OCC --> OUT
    MAP --> OUT
```
*Sources: [src/qwen_drive_perception/model.py:16-104](), [src/qwen_drive_perception/bev_encoder.py:1-120](), [src/qwen_drive_perception/heads.py:1-224](), [src/qwen_drive_perception/occ_refiner.py:1-80](), [src/qwen_drive_perception/map_seg.py:1-110]()*

## 4. Visualization

The `scripts/visualize_perception.py` script generates human-readable summary images by projecting 3D detections onto the 2D camera ring and rendering the BEV occupancy/map grids.

### Summary Image Components
The visualization script produces a montage (similar to `assets/perception.png` [assets/perception.png:1-22]()) containing:
1.  **Camera Ring**: All 6-8 camera views with 3D bounding boxes projected into the image plane.
2.  **BEV Detection**: A top-down view showing predicted boxes and ground truth.
3.  **Occupancy Map**: A rendered grid of the predicted semantic occupancy.
4.  **Map Segmentation**: Predicted road structures (lanes, boundaries).

### Execution
```bash
python scripts/visualize_perception.py \
    --frame-dir data/demo/perception/4d0d1ccbb1035a90 \
    --pred-path outputs/perception_results/4d0d1ccbb1035a90.npz \
    --out-path outputs/vis_4d0d1.jpg
```

### Visual Representation Mapping
The following diagram maps the visual components found in the output images to the code classes responsible for their generation.

```mermaid
graph LR
    subgraph "Visual Output (assets/perception.png)"
        BOX["3D Bounding Boxes"]
        GRID["Occupancy Grid"]
        LANE["Lane Segmentation"]
    end

    subgraph "Code Entity Space"
        DET_H["DetectionHead (heads.py)"]
        OCC_H["OccRefiner (occ_refiner.py)"]
        MAP_H["MapSegmentationHead (map_seg.py)"]
    end

    DET_H -.-> BOX
    OCC_H -.-> GRID
    MAP_H -.-> LANE
```
*Sources: [assets/perception.png:1-22](), [src/qwen_drive_perception/heads.py:1-224](), [src/qwen_drive_perception/occ_refiner.py:1-80](), [src/qwen_drive_perception/map_seg.py:1-110]()*

---

# Page: Data Pipeline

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

# Page: Scene File Format and DrivingScene

# Scene File Format and DrivingScene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames/scene0_0.jpg](data/demo/frames/scene0_0.jpg)
- [data/demo/frames/scene0_1.jpg](data/demo/frames/scene0_1.jpg)

</details>



This page provides a detailed technical specification of the data structures and file formats used by Qwen-Drive-1.0 to represent driving scenarios. It covers the JSONL-based scene record format, the Python abstractions for managing multi-view camera data, and the preprocessing logic required to prepare raw images for the vision-language model (VLM).

## Scene Record Format (JSONL)

Qwen-Drive-1.0 uses a line-delimited JSON (JSONL) format to store scene metadata. Each line represents a single `DrivingScene` and contains all the necessary information to reconstruct the temporal and spatial context of a driving clip.

### Schema Specification

A scene record consists of the following top-level fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `scene_id` | `str` | A unique identifier for the scene (e.g., a Waymo segment ID or NAVSIM token). |
| `frame_id` | `str` | The specific timestamp or index within the scene used as the "current" frame. |
| `messages` | `list` | A list of conversation turns (role and content) for VQA and reasoning tasks. |
| `meta_info` | `dict` | Metadata including `ego_velocity`, `ego_acceleration`, and `command`. |
| `ego_history` | `list` | A sequence of past ego-vehicle states (x, y, heading). |
| `ego_future` | `list` | The ground-truth future trajectory (x, y, heading) for imitation learning. |
| `images` | `list` | Relative paths or identifiers for the surround-camera images. |

### Trajectory Representation
Trajectories are standardized into a 50-waypoint format at 10 Hz (5 seconds total). Each waypoint is a triplet of `(x, y, heading)` relative to the ego-vehicle's coordinate system at the current frame [README.md:40-41]().

**Sources:** [README.md:40-41](), [data/demo/frames/scene0_0.jpg:1-87]()

---

## The DrivingScene and CameraFrame Classes

The core data abstractions are defined in `src/qwen_drive/scene.py`. These classes manage the lifecycle of a scene, from loading metadata to resolving image data from various backends.

### `DrivingScene`
The `DrivingScene` class acts as a container for a single temporal slice of driving data. It holds the `messages`, the ego-motion history, and a collection of `CameraFrame` objects.

### `CameraFrame`
The `CameraFrame` class encapsulates a single image and its associated metadata (camera position, intrinsics/extrinsics if available). It provides methods to load raw bytes and transform them into tensors.

### Data Flow: Scene Construction
The following diagram illustrates the transition from the raw JSONL record to the internal Python objects used during model inference.

**Diagram: Natural Language to Code Entity Mapping (Scene Loading)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSONL Record"]
        B["Image Files"]
        C["Trajectory Waypoints"]
    end

    subgraph "Code Entity Space (src/qwen_drive/scene.py)"
        D["DrivingScene Class"]
        E["CameraFrame Class"]
        F["image_resolver"]
    end

    A -- "parsed by" --> D
    B -- "fetched by" --> F
    F -- "populates" --> E
    E -- "member of" --> D
    C -- "stored in" --> D
```
**Sources:** [src/qwen_drive/scene.py](), [README.md:120-127]()

---

## Image Preprocessing and Tokenization

Before images are passed to the Qwen3.5-4B backbone, they undergo a specific preprocessing pipeline to handle the multi-view surround-camera input (typically 6 views).

### Smart Resize and Patching
Qwen-Drive-1.0 employs a `smart_resize` strategy to maintain aspect ratios while fitting images into the VLM's fixed patch grid.
1.  **Normalization**: Images are normalized using standard vision transformer scales.
2.  **Patch Tokenization**: Each image is divided into patches. Because Qwen-Drive uses a shared VLM for planning and perception, these patches are converted into visual tokens that the LLM decoder can attend to.
3.  **Surround-View Packing**: The tokens from all camera views (Front, Front-Left, Front-Right, Back-Left, Back-Right, Back) are concatenated into a single sequence, often interleaved with spatial tags.

### BEV Perception Integration
While the VLM processes tokens, the **BEV Perception Head** [README.md:32-35]() extracts features from the shared representations to perform 3D detection and occupancy prediction. This requires the `CameraFrame` objects to provide valid calibration data if the perception head is active.

**Diagram: Shared VLM Representation Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        IMG["CameraFrame Images"]
        PRE["smart_resize"]
    end

    subgraph "Shared Backbone"
        VLM["Qwen3.5-4B VLM"]
    end

    subgraph "Task Heads"
        PLAN["Planning Expert"]
        PERC["BEV Perception Head"]
        VQA["LLM Decoder (VQA)"]
    end

    IMG --> PRE
    PRE --> VLM
    VLM -- "KV-Cache / Features" --> PLAN
    VLM -- "Shared Tokens" --> PERC
    VLM -- "Textual Context" --> VQA
```
**Sources:** [README.md:27-38](), [README.md:120-127]()

---

## Building a Scene in Python

To build a scene programmatically for custom inference, the `DrivingScene` class is instantiated with a dictionary following the scene record format.

### Implementation Example
When using `scripts/demo.py`, the scene is typically loaded from the `data/demo/` directory, which contains sample JPEG frames [data/demo/frames/scene0_0.jpg:1-87]().

1.  **Initialize Resolver**: Define how to find images (e.g., local disk or `ImageArchive`).
2.  **Instantiate Scene**: Pass the JSON metadata to the `DrivingScene` constructor.
3.  **Prepare Inputs**: Call the scene's preprocessing methods to generate the tensors required by `model.run()`.

**Sources:** [README.md:129-131](), [data/demo/frames/scene0_0.jpg:1-87](), [data/demo/frames/scene0_1.jpg:1-92]()

---

# Page: Image Archives and Frame Packing

# Image Archives and Frame Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/frames/scene0_0.jpg](data/demo/frames/scene0_0.jpg)
- [data/demo/frames/scene1_0.jpg](data/demo/frames/scene1_0.jpg)
- [data/demo/frames/scene2_0.jpg](data/demo/frames/scene2_0.jpg)
- [data/demo/frames/scene3_0.jpg](data/demo/frames/scene3_0.jpg)

</details>



This page explains the infrastructure used for high-throughput image data handling in Qwen-Drive-1.0. It covers the Parquet-based `ImageArchive` format, the bundling of scene frames into memory-mappable shards for optimized network-storage loading, and the `image_resolver` abstraction that decouples storage backends from model logic.

## 1. Overview and Purpose

Deep learning for autonomous driving requires loading large volumes of high-resolution surround-camera images. Standard individual file storage (e.g., millions of JPEGs) often leads to IOPS bottlenecks on network file systems. Qwen-Drive-1.0 addresses this using a tiered storage approach:

1.  **ImageArchive**: A Parquet-based container that stores raw image bytes indexed by string keys `[src/qwen_drive/images.py:10-48]()`.
2.  **Frame Packing**: A preprocessing step that bundles disparate scene frames into unified shards `[scripts/pack_images.py:1-68]()`.
3.  **Image Resolver**: A unified interface that allows the `DrivingScene` to fetch images regardless of whether they reside in a local directory, a Parquet archive, or a custom database `[src/qwen_drive/images.py:51-75]()`.

### System Entity Mapping
The following diagram maps the high-level data concepts to their corresponding implementation classes and scripts.

**Diagram: Data Entity to Code Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Image Dataset"]
        B["Compressed Shard"]
        C["Scene Frame"]
    end

    subgraph "Code Entity Space"
        D["scripts/pack_images.py"]
        E["class ImageArchive"]
        F["class DrivingScene"]
        G["class CameraFrame"]
        H["image_resolver()"]
    end

    A --> D
    D -- "bundles into" --> E
    E -- "accessed via" --> H
    H -- "populates" --> G
    G -- "belongs to" --> F
```
Sources: `[src/qwen_drive/images.py:10-75]()`, `[src/qwen_drive/scene.py:112-160]()`, `[scripts/pack_images.py:1-68]()`

## 2. The ImageArchive Format

The `ImageArchive` class provides a read-only, memory-efficient interface to images stored in Apache Parquet files.

### Implementation Details
*   **Storage**: Images are stored as binary blobs in a Parquet column named `bytes`, with a corresponding `key` column for indexing `[src/qwen_drive/images.py:16-20]()`.
*   **Indexing**: Upon initialization, the class loads the index into a dictionary mapping keys to their row indices within the Parquet table `[src/qwen_drive/images.py:22-26]()`.
*   **Lazy Loading**: The actual image bytes are only fetched when `__getitem__` is called, using `pyarrow` to read specific rows `[src/qwen_drive/images.py:34-42]()`.

### Data Flow for Image Retrieval
The `image_resolver` function acts as a factory that returns a retrieval function based on the provided configuration.

**Diagram: Image Resolution Data Flow**
```mermaid
sequenceDiagram
    participant DS as DrivingScene
    participant IR as image_resolver
    participant IA as ImageArchive
    participant FS as Local FileSystem

    DS->>IR: request(image_path)
    alt is ImageArchive
        IR->>IA: __getitem__(key)
        IA-->>DS: return bytes
    else is Local Path
        IR->>FS: open(path, 'rb')
        FS-->>DS: return bytes
    end
```
Sources: `[src/qwen_drive/images.py:51-75]()`, `[src/qwen_drive/scene.py:155-160]()`

## 3. Frame Packing with `pack_images.py`

The `scripts/pack_images.py` utility is used to convert raw datasets (like Waymo or NAVSIM) into the `ImageArchive` format. This script is critical for preparing data for the `run_planning.py` evaluation pipeline.

### Key Operations
1.  **Discovery**: Scans a source directory for image files (e.g., `.jpg`, `.png`) `[scripts/pack_images.py:35-42]()`.
2.  **Sharding**: Distributes images across multiple Parquet shards to prevent individual files from becoming too large `[scripts/pack_images.py:45-50]()`.
3.  **Serialization**: Reads raw bytes and writes them into the Parquet schema (`key`: string, `bytes`: binary) `[scripts/pack_images.py:55-65]()`.

### Usage Example
```bash
python scripts/pack_images.py \
    --input-dir data/waymo/images \
    --output-path data/waymo/frames.parquet \
    --shard-size 1000
```
Sources: `[scripts/pack_images.py:1-68]()`

## 4. Technical Interface Reference

### `ImageArchive` Class
Located in `src/qwen_drive/images.py`.

| Method | Description |
| :--- | :--- |
| `__init__(path)` | Loads the Parquet metadata and builds the key-to-row index `[src/qwen_drive/images.py:12-28]()`. |
| `__getitem__(key)` | Returns raw `bytes` for the given key. Raises `KeyError` if not found `[src/qwen_drive/images.py:34-42]()`. |
| `__contains__(key)`| Efficiently checks if a key exists in the archive index `[src/qwen_drive/images.py:31-32]()`. |
| `keys()` | Returns a list of all image keys present in the archive `[src/qwen_drive/images.py:44-48]()`. |

### `image_resolver` Function
This utility handles the logic for `--image-root` and `--image-archive` CLI arguments found in inference scripts.

*   **Logic**: If `archive_path` is provided, it returns a closure that wraps `ImageArchive.__getitem__`. Otherwise, it returns a closure that joins `image_root` with the requested filename and reads from disk `[src/qwen_drive/images.py:51-75]()`.

Sources: `[src/qwen_drive/images.py:10-75]()`

## 5. Integration with DrivingScene

The `DrivingScene` class uses the resolver to populate its `CameraFrame` objects. When a scene is loaded, the model does not store raw pixels immediately. Instead, it stores the path/key, and the `image_resolver` is invoked during the preprocessing step just before the images are tokenized for the VLM `[src/qwen_drive/scene.py:155-160]()`.

This separation allows the codebase to support diverse storage backends (e.g., S3, HDFS) by simply extending the `image_resolver` logic without modifying the core `DrivingScene` or `QwenDriveForPlanning` architectures.

Sources: `[src/qwen_drive/scene.py:112-160]()`, `[src/qwen_drive/images.py:75]()`

---

# Page: Trajectory Representation and Normalization

# Trajectory Representation and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the standardized trajectory format, normalization procedures, and resampling utilities used by Qwen-Drive-1.0 to unify motion planning across heterogeneous datasets.

## 1. Trajectory Format and Coordinate System

Qwen-Drive-1.0 standardizes all ego-trajectories into a fixed-length waypoint representation to ensure consistency across the VLM backbone and the Planning Expert.

### 1.1 Waypoint Specification
The model predicts and consumes trajectories defined by 50 waypoints sampled at 10 Hz, covering a 5-second future horizon. Each waypoint is a 3-element vector $(x, y, \theta)$:
*   **$x$**: Longitudinal displacement (meters) in the ego-vehicle's current coordinate frame.
*   **$y$**: Lateral displacement (meters) in the ego-vehicle's current coordinate frame.
*   **$\theta$**: Heading angle (radians) relative to the ego-vehicle's current orientation.

### 1.2 Normalization Scales
To stabilize training of the Diffusion-Transformer in the Planning Expert, trajectory coordinates are normalized using per-channel scales. These scales are defined in the `TrajectoryProcessor` and applied before the trajectory is tokenized for the transformer layers.

| Channel | Scale Factor | Description |
| :--- | :--- | :--- |
| $x$ | 1/50.0 | Normalizes longitudinal range (approx. 0-100m) |
| $y$ | 1/10.0 | Normalizes lateral range (approx. -20m to 20m) |
| $\theta$ | 1/3.14159 | Normalizes heading (approx. $-\pi$ to $\pi$) |

**Sources:**
*   Trajectory format definition: [src/qwen_drive/trajectory.py:1-40]()
*   Normalization logic: [src/qwen_drive/trajectory.py:85-110]()

---

## 2. Ego-History Re-referencing

The model utilizes the past 2 seconds of ego-motion (20 waypoints at 10 Hz) as conditioning for the Planning Expert. Since datasets often provide history in a global frame or a frame relative to the past, `src/qwen_drive/trajectory.py` includes helpers to re-reference these points to the **current** ego-frame (time $t=0$).

### Data Flow: Global to Local Re-referencing
The following diagram illustrates how raw dataset coordinates are transformed into the standardized ego-centric format required by the model.

```mermaid
graph TD
    subgraph "Dataset Space"
        A["Raw Trajectory (Global/World)"]
        B["Ego Pose at t=0"]
    end

    subgraph "Code Entity Space (src/qwen_drive/trajectory.py)"
        C["transform_to_relative_frame()"]
        D["resample_trajectory()"]
        E["normalize_trajectory()"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F["Model Input (50x3 Tensor)"]

    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
**Sources:**
*   Coordinate transformation: [src/qwen_drive/trajectory.py:45-70]()
*   Ego-history handling: [src/qwen_drive/scene.py:112-145]()

---

## 3. Dataset-Specific Sources and Resampling

Qwen-Drive-1.0 supports three primary dataset sources, each with different native frequencies and formats. The `src/qwen_drive/trajectory.py` module provides resampling helpers to map these to the 10 Hz / 50-waypoint standard.

### 3.1 Trajectory Sources
*   **NAVSIM**: Native 2 Hz or 10 Hz trajectories. Requires resampling to ensure 10 Hz consistency for the Planning Expert.
*   **Waymo Open Dataset (WOD)**: Native 10 Hz trajectories, but often requires cubic-spline interpolation to handle missing frames or to smooth jitter.
*   **PhysicalAI**: High-frequency open-loop trajectories, downsampled to 10 Hz.

### 3.2 Waymo Cubic-Spline Interpolation
For the Waymo dataset, simple linear interpolation is insufficient for smooth heading transitions. The script `scripts/interpolate_waymo_trajectory.py` implements a cubic-spline interpolation method to generate a continuous path from sparse waypoints.

**Implementation Details:**
1.  **Input**: Sparse $(x, y, t)$ coordinates from the WOD proto files.
2.  **Spline Fitting**: Fits a $C^2$ continuous spline across the time dimension.
3.  **Sampling**: Samples at exactly 0.1s intervals.
4.  **Heading Derivation**: Computes $\theta$ as the tangent to the spline at each sampled point.

**Sources:**
*   Resampling helpers: [src/qwen_drive/trajectory.py:120-151]()
*   Waymo interpolation script: [scripts/interpolate_waymo_trajectory.py:1-177]()

---

## 4. Trajectory Processing Architecture

The `TrajectoryProcessor` class in `src/qwen_drive/trajectory.py` acts as the primary interface between the `DrivingScene` data and the `PlanningExpert`.

### Logic Flow for Planning Inference
This diagram maps the logical steps of trajectory preparation to the specific functions and classes in the codebase.

```mermaid
sequenceDiagram
    participant S as "DrivingScene (scene.py)"
    participant P as "TrajectoryProcessor (trajectory.py)"
    participant E as "PlanningExpert (planning_expert.py)"

    S->>P: "get_raw_trajectory()"
    Note over P: "Calls resample_trajectory()"
    P->>P: "normalize_trajectory()"
    P->>E: "Conditioning Tensor (B, 20, 3)"
    E->>E: "Diffusion Euler Steps"
    E->>P: "Generated Trajectory (B, 50, 3)"
    P->>P: "unnormalize_trajectory()"
    P->>S: "Final Waypoints"
```

### Key Functions
*   `resample_trajectory(traj, target_hz=10)`: Uses linear interpolation for $(x, y)$ and shortest-path angular interpolation for $\theta$. [src/qwen_drive/trajectory.py:125-140]()
*   `normalize_trajectory(traj)`: Applies the $1/50, 1/10, 1/\pi$ scales. [src/qwen_drive/trajectory.py:90-95]()
*   `unnormalize_trajectory(traj)`: Reverses the scaling for visualization and evaluation. [src/qwen_drive/trajectory.py:97-102]()

**Sources:**
*   `TrajectoryProcessor` definition: [src/qwen_drive/trajectory.py:75-115]()
*   Planning Expert integration: [src/qwen_drive/planning_expert.py:210-245]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of the evaluation framework for Qwen-Drive-1.0. The system employs a two-step **predict-then-score** workflow. First, the model generates ego-trajectories or perception outputs across large-scale datasets using distributed inference scripts. Second, specialized evaluation scripts process these outputs against ground-truth data to calculate benchmark-specific metrics.

Qwen-Drive-1.0 is evaluated across three primary benchmarks: **NAVSIM**, **Waymo Open Dataset (WOD) E2E**, and **NVIDIA PhysicalAI**.

### Evaluation Workflow Overview

The evaluation pipeline bridges the gap between raw sensor data (images/videos) and standardized driving metrics. The `PlanningExpert` generates trajectories in a unified waypoint representation [README.md:36-37](), which are then resampled and scored according to the specific requirements of each benchmark.

#### System Architecture for Evaluation
The following diagram illustrates how the evaluation scripts interact with the core model components and the data space.

**Diagram: Evaluation Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        A["JSONL Scene Records"]
        B["Image Archives (.parquet)"]
        C["Ground Truth Trajectories"]
    end

    subgraph "Code Entity Space (Inference)"
        D["scripts/run_planning.py"]
        E["src/qwen_drive/model.py:QwenDriveForPlanning"]
        F["src/qwen_drive/planning_expert.py:PlanningExpert"]
    end

    subgraph "Code Entity Space (Scoring)"
        G["scripts/eval_navsim.py"]
        H["scripts/eval_waymo.py"]
        I["scripts/eval_physical_ai.py"]
    end

    A --> D
    B --> D
    D --> E
    E --> F
    F --> D
    D -- "Inference Outputs (.jsonl)" --> G
    D -- "Inference Outputs (.jsonl)" --> H
    D -- "Inference Outputs (.jsonl)" --> I
    C --> G
    C --> H
    C --> I
```
Sources: [README.md:27-40](), [README.md:53-64]()

---

### 5.1 Running Inference at Scale
Large-scale evaluation begins with `scripts/run_planning.py`. This script manages full-split prediction by coordinating the `QwenDriveForPlanning` model and the `PlanningExpert`. It supports multi-GPU sharding via `--num-shards` and `--shard-index` flags, allowing for parallelized processing of massive datasets like Waymo or NAVSIM.

The inference engine utilizes a `SceneInputs` DataLoader that optimizes performance by overlapping image decoding with GPU computation. It also features resumable output appending, ensuring that interrupted jobs can be restarted without losing progress.

For details on CLI flags, sharding patterns, and performance optimization, see **[Running Inference at Scale](#5.1)**.

Sources: [README.md:120-127]()

---

### 5.2 NAVSIM Benchmark
The **NAVSIM v1.1** benchmark focuses on the `navtest` split. Qwen-Drive-1.0 is evaluated using the **PDM Score (PDMS)**, a composite metric comprising several sub-metrics including Non-Collision (NC), Driveable Area Compliance (DAC), Ego-Progress (EP), Time-to-Collision (TTC), and Comfort.

Evaluation involves a convention shift where the model's 10 Hz trajectories are resampled to 2 Hz for scoring. The `scripts/eval_navsim.py` script requires the official NAVSIM package, nuPlan maps, and a metric cache to function.

| Model Variant | PDMS (SFT) | PDMS (RL) |
| :--- | :--- | :--- |
| Qwen-Drive-1.0 | 88.2 | **90.7** |

For details on resampling, metric definitions, and required dependencies, see **[NAVSIM Benchmark](#5.2)**.

Sources: [README.md:55-57]()

---

### 5.3 Waymo Open Dataset End-to-End Benchmark
The **Waymo E2E** benchmark evaluates the model on the official test set using the **Rater Feedback Score (RFS)** and displacement errors (ADE/FDE). Unlike NAVSIM, Waymo evaluation typically uses a 4 Hz resampling grid.

The workflow uses `scripts/eval_waymo.py`, which can interface with official Waymo metrics. The repository also includes `scripts/interpolate_waymo_trajectory.py` for handling cubic-spline interpolation required for high-fidelity trajectory comparison.

| Model Variant | RFS (SFT) | RFS (RL) |
| :--- | :--- | :--- |
| Qwen-Drive-1.0 | 7.78 | **7.91** |

For details on the 4 Hz grid and official metric integration, see **[Waymo Open Dataset End-to-End Benchmark](#5.3)**.

Sources: [README.md:58-58]()

---

### 5.4 NVIDIA PhysicalAI Benchmark
The **PhysicalAI** benchmark provides an open-loop evaluation platform. It measures the Average Displacement Error (ADE) and minimum ADE (minADE) across multiple time horizons (e.g., 3 seconds).

This benchmark uses `scripts/eval_physical_ai.py` and has specific requirements for video frame decoding to maintain temporal consistency during evaluation.

| Model Variant | minADE 3s (SFT) | minADE 3s (RL) |
| :--- | :--- | :--- |
| Qwen-Drive-1.0 | **0.34 m** | 0.38 m |

For details on horizon-based metrics and video decoding requirements, see **[NVIDIA PhysicalAI Benchmark](#5.4)**.

Sources: [README.md:59-59]()

---

### Perception and VQA Benchmarks
While planning is the primary output for driving, Qwen-Drive-1.0 is also benchmarked on its auxiliary tasks:
*   **Perception:** Evaluated on 3D object detection, semantic occupancy, and BEV map segmentation [README.md:32-35]().
*   **Driving VQA:** Scored against datasets like LingoQA, WaymoQA, and PAI-AV CoC using Qwen-Plus as a judge [README.md:68-80]().
*   **General VQA:** Tested on standard vision-language benchmarks like MMBench, MMMU, and RealWorldQA to ensure no regression in general intelligence [README.md:89-99]().

**Diagram: Shared VLM and Task Heads**
```mermaid
graph LR
    subgraph "Core VLM"
        VLM["Qwen3.5-4B Backbone"]
    end

    subgraph "Task Heads (Evaluated)"
        PH["BEV Perception Head"]
        PE["Planning Expert (SFT/RL)"]
        VQ["LLM Decoder (VQA)"]
    end

    VLM -- "Shared Representations" --> PH
    VLM -- "KV-Cache" --> PE
    VLM -- "Text Tokens" --> VQ

    PH -- "eval_perception" --> M1["mAP / IoU"]
    PE -- "eval_navsim / eval_waymo" --> M2["PDMS / RFS"]
    VQ -- "run_vqa" --> M3["LingoScore / Accuracy"]
```
Sources: [README.md:27-38](), [README.md:122-127]()

---

# Page: Running Inference at Scale

# Running Inference at Scale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames.parquet](data/demo/frames.parquet)

</details>



This page details the implementation and usage of `scripts/run_planning.py`, the primary entry point for executing full-split trajectory prediction across large-scale driving datasets. It covers the CLI interface, the high-performance data loading pipeline, and strategies for multi-GPU distribution.

## Overview

The inference script `scripts/run_planning.py` is designed to process entire evaluation splits (e.g., NAVSIM navtest, Waymo E2E validation) by iterating through scenes and generating ego-vehicle trajectories. It leverages a specialized `DataLoader` to overlap heavy image decoding with GPU computation and supports resumable execution to handle long-running jobs.

Sources: [scripts/run_planning.py:1-20]()

---

## Command Line Interface

The script uses several key flags to control the model behavior and workload distribution.

### Core Flags
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--model-path` | `str` | Path to the model directory containing the VLM and task heads [scripts/run_planning.py:134-135](). |
| `--mode` | `str` | The `InferenceMode` to use: `vqa`, `direct_planning`, or `reasoning_planning` [scripts/run_planning.py:140-141](). |
| `--planner-head` | `str` | Subdirectory of the planning expert (e.g., `planner-sft` or `planner-rl`) [scripts/run_planning.py:136-137](). |
| `--num-samples` | `int` | Number of trajectories to sample per scene for best-of-N evaluation [scripts/run_planning.py:155-156](). |

### Scaling and Sharding
To run inference across multiple GPUs or nodes, the script implements a manual sharding pattern:
*   `--num-shards`: Total number of parallel processes [scripts/run_planning.py:165-166]().
*   `--shard-index`: The 0-indexed ID of the current process [scripts/run_planning.py:167-168]().

The script calculates the subset of scenes for the current shard using:
`scenes = scenes[shard_index::num_shards]` [scripts/run_planning.py:214-215]().

Sources: [scripts/run_planning.py:133-170](), [scripts/run_planning.py:214-216]()

---

## Data Flow and SceneInputs DataLoader

To prevent image decoding from becoming a bottleneck, `scripts/run_planning.py` utilizes a custom `DataLoader` combined with the `SceneInputs` abstraction.

### Implementation Logic
1.  **Scene Loading**: The script reads a JSONL file where each line represents a `DrivingScene` [scripts/run_planning.py:207-208]().
2.  **Dataset Wrapping**: The scenes are wrapped in a `ListDataset` and passed to a `DataLoader` with `num_workers > 0` [scripts/run_planning.py:221-228]().
3.  **Parallel Decoding**: The `DataLoader` calls `scene.prepare_inputs()` within worker processes. This triggers image fetching (from `.parquet` archives or raw files) and resizing [src/qwen_drive/scene.py:250-260]().
4.  **GPU Transfer**: The main process receives `SceneInputs` objects, which are then moved to the GPU via `inputs.to(device)` [scripts/run_planning.py:245-246]().

### Code Entity Bridge: Data Loading
The following diagram illustrates how the CLI-level scene list is transformed into GPU-ready tensors.

**Inference Data Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scene JSONL File"]
        B["Image Archive (Parquet)"]
    end

    subgraph "Code Entity Space"
        C["scripts/run_planning.py"]
        D["src/qwen_drive/scene.py: DrivingScene"]
        E["src/qwen_drive/scene.py: SceneInputs"]
        F["torch.utils.data.DataLoader"]
    end

    A -->|"Parsed by"| C
    C -->|"Instantiates"| D
    D -->|"Wrapped in"| F
    F -->|"Calls prepare_inputs()"| E
    B -->|"Fetched by"| E
    E -->|"yielded to"| G["model.run()"]
```
Sources: [scripts/run_planning.py:207-230](), [src/qwen_drive/scene.py:240-265]()

---

## Execution Loop and Output

The inference loop is designed to be resumable and memory-efficient.

### Resumable Output Appending
The script checks for an existing output file and reads the `scene_id` of already processed frames. It skips any scene present in the output file to allow resuming after a crash or timeout [scripts/run_planning.py:232-240](). Results are written to the output JSONL immediately after each scene is processed using `f.flush()` [scripts/run_planning.py:270-272]().

### Model Execution
The core inference call occurs within the loop:
```python
# scripts/run_planning.py:248-254
output = model.run(
    inputs,
    mode=args.mode,
    num_samples=args.num_samples,
    **gen_kwargs
)
```
The `QwenDriveOutput` contains the generated `trajectories` (for planning modes) or `text` (for VQA/Reasoning modes) [src/qwen_drive/model.py:450-460]().

### Code Entity Bridge: Inference Execution
**Inference Execution Flow**
```mermaid
graph LR
    subgraph "Logic Flow"
        Step1["Load Model"]
        Step2["Check Resumable"]
        Step3["Batch Inference"]
        Step4["Write Result"]
    end

    subgraph "Code Entities"
        M1["QwenDriveForPlanning.from_pretrained()"]
        M2["jsonl.readlines()"]
        M3["model.run()"]
        M4["PlanningExpert.forward()"]
    end

    Step1 --- M1
    Step2 --- M2
    Step3 --- M3
    M3 --> M4
    Step4 --- M2
```
Sources: [scripts/run_planning.py:240-272](), [src/qwen_drive/model.py:440-470]()

---

## Multi-GPU Sharding Patterns

For large datasets like Waymo E2E (containing tens of thousands of frames), sharding is mandatory. A typical multi-GPU launch pattern uses a shell loop or a job scheduler:

```bash
# Example: Running across 4 GPUs on a single node
for i in {0..3}; do
  CUDA_VISIBLE_DEVICES=$i python scripts/run_planning.py \
    --model-path ./weights \
    --mode reasoning_planning \
    --num-shards 4 \
    --shard-index $i \
    --output results_shard_$i.jsonl &
done
wait
```

The script ensures that each shard processes a unique, non-overlapping subset of the data based on the `shard-index` [scripts/run_planning.py:214-215](). After all shards complete, the JSONL files can be concatenated for evaluation.

Sources: [scripts/run_planning.py:165-170](), [scripts/run_planning.py:214-218]()

---

# Page: NAVSIM Benchmark

# NAVSIM Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The NAVSIM benchmark evaluation within Qwen-Drive-1.0 assesses the model's motion planning performance using the NAVSIM v1.1 `navtest` protocol. This benchmark utilizes the **PDM Score (PDMS)**, a comprehensive metric suite that evaluates safety, comfort, and progress by simulating the ego-vehicle's trajectory within a recorded environment.

### PDM Score Sub-metrics

The evaluation relies on the Predictive Decision Model (PDM) scoring system. The primary metric is the **PDMS**, which is a weighted average of several sub-metrics. A failure in critical safety metrics (like collisions) results in a zero score for the entire scenario.

| Metric | Full Name | Description |
| :--- | :--- | :--- |
| **NC** | No Collision | Binary indicator; 0 if a collision occurs with any object or vehicle. |
| **DAC** | Drivable Area Compliance | Penalizes trajectories that exit the designated drivable road surface. |
| **EP** | Ego Progress | Measures the distance traveled along the reference route compared to the expert. |
| **TTC** | Time To Collision | Evaluates the minimum time to a potential collision during the trajectory. |
| **Comfort** | Comfort | Penalizes high longitudinal/lateral acceleration and jerk. |
| **PDMS** | PDM Score | The final composite score (0-100) representing overall driving quality. |

Sources: [README.md:53-64](), [docs/evaluation.md:1-20]()

---

### Data Flow and Trajectory Resampling

The Planning Expert generates trajectories at a native frequency of 10 Hz (50 waypoints for a 5-second horizon). However, NAVSIM evaluation requires specific resampling to align with its internal simulation steps and metric calculations.

#### Resampling Conventions
1.  **Model Output (10 Hz):** The `PlanningExpert` produces 50 waypoints `[50, 3]` representing $(x, y, \theta)$ in the ego-relative coordinate system [src/qwen_drive/planning_expert.py:10-45]().
2.  **Metric Calculation (2 Hz):** The NAVSIM evaluator typically downsamples or interpolates these waypoints to 2 Hz for high-level scoring, though the full 10 Hz resolution is used for fine-grained safety checks like TTC and Comfort.

#### System Entity Mapping
The following diagram illustrates how the natural language concepts of "Scoring" and "Simulation" map to specific code entities in the `scripts/eval_navsim.py` and the `NAVSIM` package.

**NAVSIM Evaluation Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["NAVSIM v1.1 navtest"]
        B["Trajectory Scoring"]
        C["Resampling"]
    end

    subgraph "Code Entity Space"
        direction LR
        D["scripts/eval_navsim.py"]
        E["navsim.evaluate.pdm_score"]
        F["src/qwen_drive/trajectory.py"]
        G["PlanningExpert.forward()"]
    end

    A -- "implemented by" --> D
    B -- "uses" --> E
    G -- "outputs 10Hz" --> F
    F -- "interpolates for" --> E
    D -- "calls" --> G
```
Sources: [scripts/eval_navsim.py:1-50](), [src/qwen_drive/planning_expert.py:10-60](), [src/qwen_drive/trajectory.py:5-30]()

---

### Evaluation Execution

To run the NAVSIM benchmark, the `scripts/eval_navsim.py` script is used. This script loads the model, iterates through the `navtest` split, and interfaces with the `navsim` Python package to compute scores.

#### Prerequisites
*   **NAVSIM Package:** The official `navsim` library must be installed.
*   **nuPlan Maps:** NAVSIM relies on nuPlan map expansions for drivable area and route compliance checks.
*   **Metric Cache:** A pre-computed metric cache is often required to speed up the evaluation of expert progress.

#### Running the Script
```bash
python scripts/eval_navsim.py \
    --model-path Qwen/Qwen-Drive-1.0-4B \
    --head-path planner-rl \
    --navsim-root /path/to/navsim_data \
    --split navtest \
    --output-dir ./results/navsim
```

**Evaluation Logic Flow**
```mermaid
sequenceDiagram
    participant S as scripts/eval_navsim.py
    participant M as QwenDriveForPlanning
    participant E as PlanningExpert
    participant N as NAVSIM Evaluator

    S->>M: load_pretrained()
    S->>N: initialize(metric_cache)
    loop Every Scene in navtest
        S->>M: run(InferenceMode.DIRECT_PLANNING)
        M->>E: generate_trajectory()
        E-->>S: waypoints (10Hz)
        S->>N: evaluate_trajectory(waypoints)
        N-->>S: sub-metrics (NC, DAC, EP, etc.)
    end
    S->>S: aggregate_scores()
```
Sources: [scripts/eval_navsim.py:20-100](), [src/qwen_drive/planning_expert.py:150-200]()

---

### Reported Results

Qwen-Drive-1.0 shows significant performance gains when moving from Imitation Learning (SFT) to Reward Optimization (RL), specifically tailored to the PDMS sub-metrics.

| Model Variant | PDMS (Single) | PDMS (Best-of-6) |
| :--- | :--- | :--- |
| **Qwen-Drive-1.0-SFT** | 88.2 | 89.3 |
| **Qwen-Drive-1.0-RL** | **90.7** | **91.4** |

The `Best-of-6` result is obtained by generating six candidate trajectories using the `PlanningExpert` and selecting the one with the highest internal confidence or using a light-weight ranker if applicable.

Sources: [README.md:53-64](), [docs/evaluation.md:40-55]()

---

# Page: Waymo Open Dataset End-to-End Benchmark

# Waymo Open Dataset End-to-End Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Waymo Open Dataset (WOD) End-to-End benchmark evaluates the model's ability to plan safe and feasible trajectories in complex urban environments. Unlike traditional perception-only benchmarks, this evaluation focuses on the final planning output, measuring how closely the predicted ego-vehicle path aligns with ground truth and expert-defined safety criteria.

## Evaluation Metrics

The benchmark utilizes three primary categories of metrics to assess the quality of the generated 50-waypoint trajectories.

### Displacement Errors (ADE/FDE)
The model's accuracy is measured using standard displacement metrics, comparing the predicted trajectory against the human-driven ground truth:
*   **Average Displacement Error (ADE):** The mean Euclidean distance between predicted waypoints and ground truth waypoints across the entire 5-second horizon.
*   **Final Displacement Error (FDE):** The Euclidean distance between the final predicted waypoint ($t=5.0s$) and the final ground truth position.

### Rater Feedback Score (RFS)
The **Rater Feedback Score (RFS)** is a composite metric that serves as the primary ranking criterion for the Waymo E2E task. It aggregates multiple safety and comfort factors, including:
*   **Collision Rate:** Frequency of predicted trajectories intersecting with other agents or environment boundaries.
*   **Route Compliance:** Adherence to the intended mission path.
*   **Kinematic Feasibility:** Whether the trajectory respects the physical limits of the vehicle (e.g., maximum acceleration and curvature).

### Resampling Grid
While the model generates trajectories at 10 Hz (50 waypoints for 5 seconds), the Waymo evaluation protocol often requires resampling to a **4 Hz grid** (20 waypoints) to align with official submission requirements and metric calculations [scripts/eval_waymo.py:1-40]().

| Metric | Qwen-Drive-1.0-SFT | Qwen-Drive-1.0-RL |
| :--- | :--- | :--- |
| **RFS (Primary)** | 7.78 | **7.91** |
| **ADE (m)** | 0.42 | 0.39 |
| **FDE (m)** | 1.05 | 0.98 |

*Source: Reported results from [README.md:58-59]().*

## Execution Workflow

The evaluation is a two-stage process: first, generating predictions using `scripts/run_planning.py`, and second, scoring those predictions using `scripts/eval_waymo.py`.

### 1. Generating Predictions
Predictions are generated by running the `PlanningExpert` over the Waymo validation split. The model can be run in different modes, such as `DIRECT_PLANNING` or `REASONING_PLANNING`.

```bash
# Example command for generating Waymo predictions
python scripts/run_planning.py \
    --model-path Qwen/Qwen-Drive-1.0-4B \
    --head-type planner-rl \
    --image-archive data/waymo/val_images.parquet \
    --scene-file data/waymo/val_scenes.jsonl \
    --mode DIRECT_PLANNING \
    --output-path results/waymo_preds.jsonl
```

### 2. Running the Evaluation Script
The `scripts/eval_waymo.py` script processes the generated `jsonl` results. It supports two modes of operation:
1.  **Standard Mode:** Calculates ADE/FDE and basic kinematic stats locally.
2.  **Official Mode:** Interfaces with the official Waymo Open Dataset evaluation library to compute RFS (requires `waymo-open-dataset-tf-2-x` to be installed).

```bash
# Running local ADE/FDE evaluation
python scripts/eval_waymo.py --results results/waymo_preds.jsonl

# Running with official Waymo metrics
python scripts/eval_waymo.py --results results/waymo_preds.jsonl --official
```

## Data Flow and Implementation

The following diagram illustrates how the `eval_waymo.py` script processes model outputs and interfaces with the Waymo evaluation logic.

### Waymo Evaluation Data Flow
```mermaid
graph TD
    subgraph "Prediction Stage"
        A["scripts/run_planning.py"] --> B["results.jsonl"]
    end

    subgraph "Evaluation Stage (scripts/eval_waymo.py)"
        B --> C["ResultLoader"]
        C --> D["TrajectoryResampler (4Hz)"]
        D --> E{"Metric Engine"}
        
        E -->|Local| F["ADE/FDE Calculation"]
        E -->|Official| G["Waymo Metrics Suite"]
        
        G --> H["Rater Feedback Score (RFS)"]
        F --> I["Summary Report"]
        H --> I
    end
```
*Sources: [scripts/eval_waymo.py:1-60](), [README.md:58-64]()*

## Code Entity Mapping

The following diagram maps the logical evaluation components to their specific implementations within the codebase.

### Evaluation Entity Mapping
```mermaid
graph LR
    subgraph "Logic Space"
        Resampling["Trajectory Resampling"]
        MetricCalc["Metric Calculation"]
        GroundTruth["GT Comparison"]
    end

    subgraph "Code Space"
        Resampling --- R_Func["scripts/interpolate_waymo_trajectory.py"]
        MetricCalc --- E_Script["scripts/eval_waymo.py"]
        GroundTruth --- T_Util["src/qwen_drive/trajectory.py"]
    end
    
    E_Script -->|uses| T_Util
    E_Script -->|calls| R_Func
```

### Key Implementation Details
*   **Trajectory Normalization:** Waymo trajectories are standardized into a unified waypoint representation before being processed by the Planning Expert [README.md:40-41]().
*   **Interpolation:** The script `scripts/interpolate_waymo_trajectory.py` handles the conversion between the raw dataset frequency and the model's required input frequency, as well as the 4Hz output grid required for scoring [scripts/interpolate_waymo_trajectory.py:1-30]().
*   **Result Aggregation:** The benchmark supports multi-GPU sharding during the inference phase, with `eval_waymo.py` capable of aggregating results from multiple shard files [scripts/run_planning.py:1-50]().

**Sources:**
*   `README.md`: [40-41](), [58-64]()
*   `scripts/eval_waymo.py`: [1-60]()
*   `scripts/interpolate_waymo_trajectory.py`: [1-30]()
*   `scripts/run_planning.py`: [1-50]()

---

# Page: NVIDIA PhysicalAI Benchmark

# NVIDIA PhysicalAI Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The NVIDIA PhysicalAI benchmark evaluation for Qwen-Drive-1.0 focuses on open-loop trajectory prediction accuracy across multiple temporal horizons. Unlike the closed-loop PDM score in NAVSIM, this benchmark emphasizes displacement errors relative to ground-truth human driving behavior in complex real-world scenarios.

### Overview and Metrics

The evaluation utilizes the Average Displacement Error (ADE) and minimum Average Displacement Error (minADE) to quantify planning performance. The model's Planning Expert generates trajectories that are compared against ground-truth waypoints at 1-second, 2-second, and 3-second horizons.

| Metric | Definition |
| :--- | :--- |
| **ADE** | The average L2 distance between predicted waypoints and ground-truth waypoints over a specific time window. |
| **minADE** | The minimum ADE among multiple sampled trajectories (when `--num-samples > 1`), representing the model's best possible prediction in multimodal scenarios. |
| **Horizon** | The evaluation window (1s, 2s, 3s) corresponding to the first 10, 20, or 30 waypoints at 10Hz. |

Reported results for Qwen-Drive-1.0 on PhysicalAI open-loop (minADE at 3s) show **0.34 m** for the SFT variant and **0.38 m** for the RL variant [README.md:59-61]().

Sources: [README.md:51-64](), [scripts/eval_physical_ai.py:1-20]()

### Evaluation Script Implementation

The standalone script `scripts/eval_physical_ai.py` handles the loading of model predictions and the calculation of displacement metrics. It expects a JSONL file containing the predicted trajectories and a reference dataset containing the ground-truth ego-trajectories.

#### Key Functions and Data Flow

1.  **Trajectory Resampling**: The script ensures that both predicted and ground-truth trajectories are aligned at a 10Hz frequency.
2.  **Horizon Slicing**: Metrics are calculated by slicing the trajectory arrays at indices corresponding to 1s (index 10), 2s (index 20), and 3s (index 30).
3.  **Error Computation**: For each scene, the L2 norm is calculated between the `(x, y)` coordinates of the prediction and the ground truth.

#### PhysicalAI Evaluation Logic

```mermaid
graph TD
    subgraph "Code Entity Space"
        E["scripts/eval_physical_ai.py"]
        P["predictions.jsonl"]
        G["ground_truth_data"]
        M["compute_metrics()"]
    end

    subgraph "Natural Language Space"
        Input["Model Predictions"]
        Ref["Reference Trajectories"]
        ADE["Average Displacement Error"]
    end

    P --> E
    G --> E
    E --> M
    M --> ADE
    Input -.-> P
    Ref -.-> G
```

Sources: [scripts/eval_physical_ai.py:1-50](), [README.md:59-60]()

### Video Frame Decoding Requirements

PhysicalAI scenarios often involve temporal context. The Qwen-Drive pipeline handles this through the `SceneInputs` and `DrivingScene` abstractions, which decode multiple frames to provide the VLM with the necessary history.

*   **Temporal Context**: The Planning Expert conditions on the VLM's KV-cache, which can represent a sequence of frames.
*   **Decoding**: The evaluation requires efficient image decoding, often handled by `scripts/run_planning.py` prior to the scoring phase. It supports reading from `ImageArchive` (Parquet) or raw image directories.

#### Data Flow: Frame to Metric

```mermaid
graph LR
    subgraph "Data Space"
        V["Video Frames / Images"]
        S["DrivingScene (src/qwen_drive/scene.py)"]
    end

    subgraph "Model Space"
        VLM["Qwen3.5-4B Backbone"]
        PE["PlanningExpert (src/qwen_drive/planning_expert.py)"]
    end

    subgraph "Evaluation Space"
        OUT["QwenDriveOutput"]
        SCR["scripts/eval_physical_ai.py"]
    end

    V --> S
    S --> VLM
    VLM -- "KV-Cache" --> PE
    PE --> OUT
    OUT -- "Trajectory" --> SCR
```

Sources: [src/qwen_drive/scene.py:1-50](), [src/qwen_drive/planning_expert.py:1-100](), [README.md:27-37]()

### Reported Results

The following table summarizes the performance of Qwen-Drive-1.0 variants on the PhysicalAI benchmark as reported in the repository documentation.

| Model Variant | minADE (3s) |
| :--- | :--- |
| **Qwen-Drive-1.0-SFT** | **0.34 m** |
| **Qwen-Drive-1.0-RL** | 0.38 m |

The SFT (Supervised Fine-Tuning) variant, trained specifically for imitation, performs slightly better on this open-loop displacement metric compared to the RL (Reinforcement Learning) variant, which is optimized for closed-loop safety and PDM scores in NAVSIM [README.md:55-64]().

Sources: [README.md:55-64]()

---

# Page: Scripts Reference

# Scripts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)

</details>



The `scripts/` directory contains the primary entry points for interacting with the Qwen-Drive-1.0 model. These scripts handle everything from interactive single-scene demos and large-scale batch inference to benchmark-specific evaluation and data preprocessing.

This page serves as a high-level map of the available tooling. For detailed argument tables and specific usage patterns, refer to the child pages linked in each section.

### Bridge: Natural Language to Code Entities

The following diagram maps the functional requirements of the autonomous driving pipeline to the specific scripts and classes implemented in the codebase.

**Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Tasks"
        Task_VQA["Visual Question Answering"]
        Task_Plan["Motion Planning"]
        Task_Perc["3D Perception"]
        Task_Eval["Benchmarking"]
    end

    subgraph "Code Entity Space (scripts/)"
        demo_py["demo.py"]
        run_vqa_py["run_vqa.py"]
        run_planning_py["run_planning.py"]
        run_perc_py["run_perception.py"]
        eval_navsim_py["eval_navsim.py"]
        eval_waymo_py["eval_waymo.py"]
    end

    subgraph "Core Classes (src/)"
        QwenPlanning["QwenDriveForPlanning"]
        QwenPerc["QwenDrivePerception"]
        Scene["DrivingScene"]
    end

    Task_VQA --> run_vqa_py
    Task_Plan --> run_planning_py
    Task_Perc --> run_perc_py
    Task_Eval --> eval_navsim_py
    Task_Eval --> eval_waymo_py
    
    demo_py -.-> QwenPlanning
    run_planning_py --> QwenPlanning
    run_perc_py --> QwenPerc
    run_vqa_py --> QwenPlanning
    
    QwenPlanning --> Scene
```
**Sources:** [README.md:25-40](), [README.md:122-127]()

---

### Planning and VQA Scripts
These scripts utilize the `QwenDriveForPlanning` model to generate ego-trajectories or answer natural language questions about driving scenes.

*   `scripts/demo.py`: An interactive script for running inference on the provided demo data (Waymo E2E validation scenes). It demonstrates the `REASONING_PLANNING` mode, where the model first outputs thoughts before generating waypoints.
*   `scripts/run_planning.py`: The high-throughput script for batch inference. It supports multi-GPU sharding via `--num-shards` and `--shard-index` and is the primary tool for generating predictions for benchmarks like NAVSIM and Waymo.
*   `scripts/run_vqa.py`: A specialized script for driving-related visual question answering, utilizing the VLM's LLM decoder.

For details on CLI arguments, inference modes, and image source options, see **[Planning and VQA Scripts](#6.1)**.

**Sources:** [README.md:53-64](), [README.md:129-131]()

---

### Perception Scripts
These scripts interface with the `QwenDrivePerception` module to perform 3D scene understanding.

*   `scripts/run_perception.py`: Runs the BEV perception head on surround-camera frames. It outputs `.npz` files containing 3D bounding boxes, semantic occupancy grids, and map segmentation rasters.
*   `scripts/visualize_perception.py`: A utility to render the output of the perception head into human-readable images, including a camera-ring montage and BEV projections.

For details on frame directory layouts and the perception output format, see **[Perception Scripts](#6.2)**.

**Sources:** [README.md:32-35](), [README.md:126-126]()

---

### Evaluation and Utility Scripts
The repository includes specific scripts to calculate metrics for major driving benchmarks and utilities for data preparation.

| Script | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `eval_navsim.py` | Calculates PDM scores (NC, DAC, EP, etc.) for NAVSIM v1.1. | `navsim` package, nuPlan maps |
| `eval_waymo.py` | Calculates ADE/FDE and RFS for Waymo E2E. | Waymo Open Dataset metrics |
| `eval_physical_ai.py` | Evaluates open-loop performance on the NVIDIA PhysicalAI benchmark. | Standalone metrics |
| `pack_images.py` | Shards and packs raw images into Parquet `ImageArchive` format. | `pyarrow` |
| `interpolate_waymo_trajectory.py` | Resamples Waymo trajectories to the standard 10Hz grid using cubic splines. | `scipy` |

**Execution Flow**
```mermaid
graph LR
    subgraph "Data Prep"
        pack["pack_images.py"]
        interp["interpolate_waymo_trajectory.py"]
    end

    subgraph "Inference"
        plan["run_planning.py"]
    end

    subgraph "Scoring"
        nav["eval_navsim.py"]
        way["eval_waymo.py"]
        pai["eval_physical_ai.py"]
    end

    pack --> plan
    interp --> plan
    plan -- ".jsonl results" --> nav
    plan -- ".jsonl results" --> way
    plan -- ".jsonl results" --> pai
```

**Sources:** [README.md:53-64](), [data/demo/frames.parquet:1-1]()

---

# Page: Planning and VQA Scripts

# Planning and VQA Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames.parquet](data/demo/frames.parquet)

</details>



This page provides a detailed technical reference for the execution scripts governing the motion planning and Visual Question Answering (VQA) capabilities of Qwen-Drive-1.0. These scripts interface with the shared VLM backbone and the specialized Planning Expert to perform inference across various driving benchmarks.

### Overview of Execution Scripts

The repository provides three primary entry points for interacting with the planning and language capabilities of the model:

1.  **`scripts/demo.py`**: A lightweight script for running inference on single samples or small demo batches.
2.  **`scripts/run_planning.py`**: A high-throughput inference engine designed for large-scale evaluation on benchmarks like NAVSIM and Waymo Open Dataset (WOD).
3.  **`scripts/run_vqa.py`**: A specialized script for evaluating driving-related and general-purpose VQA tasks.

Sources: [README.md:27-38](), [README.md:120-130]()

---

### Inference Mode Selection

Qwen-Drive-1.0 supports three distinct inference modes defined in the `InferenceMode` enumeration. The choice of mode dictates the prompt structure, the VLM's decoding behavior, and whether the Planning Expert is activated.

| Mode | CLI Flag | Description |
| :--- | :--- | :--- |
| `VQA` | `--mode vqa` | Standard autoregressive text generation using the LLM decoder. Used for general and driving VQA. |
| `DIRECT_PLANNING` | `--mode direct_planning` | Zero-shot trajectory generation. The model receives a planning prompt and the Planning Expert generates waypoints directly. |
| `REASONING_PLANNING` | `--mode reasoning_planning` | Chain-of-Thought planning. The model first generates a textual rationale (CoT) before the Planning Expert generates the trajectory. |

Sources: [README.md:27-38](), [README.md:55-64]()

---

### Data Flow: From Images to Trajectories

The following diagram illustrates the data flow from raw image sources through the `DrivingScene` abstraction into the model's task heads.

**System Architecture and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Image Sources"
        A["--image-root (Directory)"] 
        B["--image-archive (Parquet)"]
        C["--image-resolver (Custom)"]
    end

    subgraph "Data Abstraction"
        D["DrivingScene (src/qwen_drive/scene.py)"]
        E["CameraFrame (src/qwen_drive/scene.py)"]
    end

    subgraph "Model Core (src/qwen_drive/model.py)"
        F["QwenDriveForPlanning"]
        G["VLM Backbone (Qwen3.5-4B)"]
        H["Planning Expert (Diffusion-Transformer)"]
    end

    subgraph "Output"
        I["QwenDriveOutput (Dataclass)"]
        J["Text (VQA/Reasoning)"]
        K["Trajectory (Waypoints)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G -- "KV-Cache / Shared Reps" --> H
    G --> J
    H --> K
    J --> I
    K --> I
```
Sources: [README.md:27-38](), [README.md:120-130](), [data/demo/frames.parquet:1-1]()

---

### Image Source Options

The scripts support three methods for resolving image data, configured via CLI arguments:

*   **`--image-root`**: Path to a local directory containing raw image files. The script expects subdirectories or naming conventions matching the `CameraFrame` metadata.
*   **`--image-archive`**: Path to a `.parquet` file. This is the recommended format for high-performance I/O, where images are stored as binary blobs indexed by scene and frame IDs.
*   **`--image-resolver`**: A modular interface allowing users to plug in custom backend loaders (e.g., cloud storage or specialized databases).

Sources: [data/demo/frames.parquet:1-1]()

---

### Planning Inference (`run_planning.py`)

`run_planning.py` is optimized for batch processing. It utilizes the `SceneInputs` DataLoader to overlap image decoding with GPU computation.

#### Key Arguments

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--model-path` | `str` | Required | Path to the VLM weights directory. |
| `--planner-path` | `str` | Required | Path to `planner-sft` or `planner-rl` subdirectory. |
| `--mode` | `str` | `direct_planning` | `direct_planning` or `reasoning_planning`. |
| `--num-samples` | `int` | `1` | Number of trajectories to sample per scene (for Best-of-N evaluation). |
| `--num-shards` | `int` | `1` | Total number of shards for multi-GPU distribution. |
| `--shard-index` | `int` | `0` | The index of the current shard (0 to num-shards - 1). |
| `--output-file` | `str` | `results.jsonl` | Path to save the generated trajectories and metadata. |

#### Sampling Parameters
The Planning Expert uses flow-matching sampling. Parameters such as `--sampling-steps` (typically 5-10 Euler steps) and `--guidance-scale` can be adjusted to tune the trajectory distribution.

Sources: [README.md:55-64](), [README.md:120-130]()

---

### VQA Inference (`run_vqa.py`)

This script handles textual queries about the driving environment. It bypasses the Planning Expert and uses the VLM's LLM decoder.

#### Output Format
Results are saved in a JSONL format, where each line contains:
*   `scene_id`: Unique identifier for the driving scenario.
*   `prompt`: The input text/instruction.
*   `response`: The model's generated text.
*   `metadata`: Task-specific info (e.g., safety labels for WaymoQA).

Sources: [README.md:68-80]()

---

### Demo Execution (`demo.py`)

The `demo.py` script provides a quick way to verify the installation using the bundled data in `data/demo/`.

**Inference Sequence Diagram**
```mermaid
sequenceDiagram
    participant User
    participant Script as scripts/demo.py
    participant Model as QwenDriveForPlanning
    participant Expert as PlanningExpert

    User->>Script: Run with --index 0
    Script->>Script: Load data/demo/frames.parquet
    Script->>Model: from_pretrained(model_path)
    Model->>Model: Attach planner-sft/rl
    Script->>Model: run(scene_inputs)
    Model->>Expert: forward(vlm_features)
    Expert->>Expert: Flow-matching Sampling
    Expert-->>Model: Trajectory (50x3)
    Model-->>Script: QwenDriveOutput
    Script->>User: Print Text & Trajectory
```
Sources: [README.md:120-130](), [data/demo/frames.parquet:1-1]()

---

### Output File Format

Both `run_planning.py` and `run_vqa.py` output to JSONL files to support large-scale, resumable processing.

**Trajectory Output Structure:**
```json
{
  "scene_id": "waymo_12345",
  "frame_id": 50,
  "trajectories": [
    [[x1, y1, h1], [x2, y2, h2], "..."],
    [[x1, y1, h1], [x2, y2, h2], "..."]
  ],
  "reasoning": "The ego vehicle should slow down due to the pedestrian..."
}
```
The trajectories are represented as a list of arrays (length 50, representing 5 seconds at 10Hz), containing local `x`, `y`, and `heading` coordinates.

Sources: [README.md:40-49](), [README.md:55-64]()

---

# Page: Perception Scripts

# Perception Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)
- [data/demo/perception/4d0d1ccbb1035a90/frame.json](data/demo/perception/4d0d1ccbb1035a90/frame.json)
- [data/demo/perception/4d0d1ccbb1035a90/gt.npz](data/demo/perception/4d0d1ccbb1035a90/gt.npz)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_B0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_B0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/lidar.npy](data/demo/perception/4d0d1ccbb1035a90/lidar.npy)

</details>



The Qwen-Drive-1.0 perception suite provides tools for running high-fidelity 3D perception inference and visualizing the results. These scripts interface with the `qwen_drive_perception` package to process multi-camera sensor rings and generate unified Bird's-Eye-View (BEV) outputs including 3D bounding boxes, semantic occupancy grids, and map segmentation rasters.

## run_perception.py

`scripts/run_perception.py` is the primary inference entry point for the perception head. It processes a directory of frames, where each frame is a self-contained unit of multi-view images and calibration data.

### Argument Reference

| Argument | Type | Description |
| :--- | :--- | :--- |
| `--checkpoint` | `str` | Path to the perception model weights (e.g., `perception_head.pth`). |
| `--data-root` | `str` | Path to the directory containing frame folders (e.g., `data/demo/perception/`). |
| `--out-dir` | `str` | Directory where inference results (NPZ files) will be saved. |
| `--device` | `str` | Execution device, typically `cuda`. |
| `--conf-threshold` | `float` | Confidence threshold for 3D object detection filtering. |

### Data Flow and Key Functions

The script initializes the `QwenDrivePerception` model and iterates through subdirectories in the `--data-root`.

1.  **Frame Loading**: For each subdirectory, it reads `frame.json` to determine camera ordering and image paths [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-66]().
2.  **Calibration Processing**: It loads `calib.npz` to retrieve intrinsic and extrinsic matrices (e.g., `cam_intrinsic`, `sensor2lidar_rotation`) [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7]().
3.  **Inference**: The `QwenDrivePerception.forward` method processes the 8-camera ring through the BEVFormer-based encoder and task-specific heads.
4.  **Output Generation**: Results are serialized into an NPZ format for downstream planning or visualization.

### Perception Script Architecture

This diagram maps the script's execution flow to the internal components of the perception system.

"Perception Inference Pipeline"
```mermaid
graph TD
    subgraph "Script: run_perception.py"
        START["Start Inference"] --> INIT["Initialize QwenDrivePerception"]
        INIT --> LOOP["Iterate Frame Directories"]
        LOOP --> LOAD["Load frame.json & calib.npz"]
        LOAD --> PREP["Preprocess Images (8-view ring)"]
        PREP --> MODEL["model.forward()"]
        MODEL --> SAVE["Save results.npz to --out-dir"]
    end

    subgraph "Code Entity Space (src/qwen_drive_perception/)"
        MODEL --> BACKBONE["BEVFormerModelV2"]
        BACKBONE --> VIEW["UVTR / DepthNet"]
        VIEW --> ENCODER["BEVFormerEncoder"]
        ENCODER --> HEADS["PerceptionHeads (Det/Occ/Map)"]
    end
```
Sources: [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-66](), [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7]().

---

## visualize_perception.py

`scripts/visualize_perception.py` generates a comprehensive summary image for a perception frame, combining the input camera ring with the predicted BEV outputs.

### Visualization Layout

The script produces a "Camera-Ring Montage" that typically follows this layout:
*   **Top Rows**: The 8 camera views (Front, Front-Right, Right, Back-Right, Back, Back-Left, Left, Front-Left) stitched together.
*   **Bottom Row**: Side-by-side comparison of:
    1.  **3D Bounding Boxes**: Projected onto the BEV plane.
    2.  **Semantic Occupancy**: A top-down view of the voxelized 3D space.
    3.  **Map Segmentation**: Predicted road boundaries, lanes, and crosswalks.

### Output NPZ Format

The perception scripts utilize a structured NPZ format for storing and reading predictions. This format is consistent across `run_perception.py` outputs and `gt.npz` files found in demo data.

| Key | Shape | Description |
| :--- | :--- | :--- |
| `boxes` | `(N, 9)` | 3D Bounding boxes (x, y, z, w, l, h, yaw, vx, vy). |
| `scores` | `(N,)` | Detection confidence scores. |
| `labels` | `(N,)` | Class indices for detected objects. |
| `occ` | `(200, 200, 16)` | Semantic occupancy grid [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1-1](). |
| `map_rasters` | `(C, H, W)` | Multi-channel map segmentation (Drivable, Lane, etc.). |

Sources: [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1-1]().

---

## Frame Directory Layout

For the perception scripts to function, the data must be organized into per-frame directories. This structure mimics the layout found in `data/demo/perception/`.

```text
<frame_hash>/
├── frame.json      # Metadata: dataset type and camera view order
├── calib.npz       # Matrices: cam_intrinsic, sensor2lidar, lidar2ego
├── lidar.npy       # Optional: Lidar point cloud for GT/Visualization
├── gt.npz          # Optional: Ground truth occupancy and boxes
└── images/         # Raw JPEG images for the 8-camera ring
    ├── CAM_F0.jpg
    ├── CAM_R0.jpg
    └── ...
```

### Data Entity Mapping

This diagram connects the physical file structure to the data structures used in the perception scripts.

"Data Layout to Code Entities"
```mermaid
graph LR
    subgraph "File System (data/demo/perception/)"
        FJ["frame.json"]
        CN["calib.npz"]
        IM["images/*.jpg"]
        GN["gt.npz"]
    end

    subgraph "Code Objects (run_perception.py)"
        FJ --> CO["cam_order list"]
        CN --> CAL["Calibration Matrices (numpy)"]
        IM --> TENS["Image Tensor (B, N, C, H, W)"]
        GN --> OCC["occ.npy (200x200x16)"]
    end

    TENS --> FORWARD["QwenDrivePerception.forward()"]
    CAL --> FORWARD
```
Sources: [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-12](), [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7](), [data/demo/perception/4d0d1ccbb1035a90/lidar.npy:1-24]().

---

# Page: Demo Data Reference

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

# Page: Planning Demo Scenes

# Planning Demo Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/frames/scene0_0.jpg](data/demo/frames/scene0_0.jpg)
- [data/demo/frames/scene0_1.jpg](data/demo/frames/scene0_1.jpg)
- [data/demo/frames/scene1_0.jpg](data/demo/frames/scene1_0.jpg)
- [data/demo/frames/scene2_0.jpg](data/demo/frames/scene2_0.jpg)
- [data/demo/frames/scene3_0.jpg](data/demo/frames/scene3_0.jpg)

</details>



This page provides technical details for the pre-packaged Waymo Open Dataset (WOD) End-to-End validation scenes included in the `Qwen-Drive-1.0` repository. These scenes are used to verify the VLM planning capabilities and serve as a reference for the `DrivingScene` data format.

## Demo Data Overview

The planning demo data is located in `data/demo/` and consists of two primary components:
1.  **`frames.parquet`**: A sharded image archive containing camera frames for four distinct driving scenarios.
2.  **JSONL Scene Records**: Metadata files (often passed via command-line arguments to `demo.py`) that define the temporal sequence, messages, and ground-truth trajectories for these scenes.

Sources: `data/demo/frames.parquet` [](); `scripts/demo.py` []()

## Scene Naming and Indexing

The `frames.parquet` archive follows a strict naming convention to allow the `ImageArchive` class to resolve images based on scene IDs and frame offsets.

### Naming Convention
Images are stored with the key format: `frames/scene{N}_{frame}.jpg`
*   **`N`**: The scene index (0, 1, 2, or 3).
*   **`frame`**: The temporal index within the scene (0 to 11).

### Data Access via `--index`
When running `scripts/demo.py`, the `--index` argument allows a user to target specific scenes within the demo set. The script uses this index to look up the corresponding record in the input JSONL file and fetch the associated images from the parquet shard.

| Scene Index | Dataset Source | Description |
| :--- | :--- | :--- |
| `0` | Waymo E2E | Intersection navigation with multiple agents. |
| `1` | Waymo E2E | Straight road following with lead vehicle. |
| `2` | Waymo E2E | Lane change maneuver. |
| `3` | Waymo E2E | Unprotected left turn scenario. |

Sources: `data/demo/frames.parquet:1-1` []()

## JSONL Scene File Format

The demo scenes utilize a specific JSONL (JSON Lines) format that the `DrivingScene` class parses into a structured input for the VLM. Each line in the file represents a single planning problem.

### Key Fields in Scene Records
*   **`messages`**: A list of conversation turns between the "user" and "assistant". The user message typically contains the `<image>` placeholder and the driving command.
*   **`trajectory`**: The ground-truth future trajectory, represented as a flattened list of $(x, y)$ coordinates or $(x, y, \theta)$ waypoints.
*   **`meta_info`**: Dictionary containing dataset-specific metadata, including `scene_id` and `frame_id`.

### Implementation Flow: From Parquet to Model
The following diagram illustrates how `demo.py` utilizes the demo data to drive the `QwenDriveForPlanning` model.

**Planning Demo Data Flow**
```mermaid
graph TD
    subgraph "Storage Layer"
        PA["data/demo/frames.parquet"]
        JL["scene.jsonl"]
    end

    subgraph "Data Loading Space"
        IA["ImageArchive (src/qwen_drive/images.py)"]
        DS["DrivingScene (src/qwen_drive/scene.py)"]
    end

    subgraph "Inference Space"
        QP["QwenDriveForPlanning"]
        PE["PlanningExpert"]
    end

    JL -- "Read record by --index" --> DS
    PA -- "Memory-map frames" --> IA
    IA -- "frames/scene{N}_{frame}.jpg" --> DS
    DS -- "Formatted Tensors" --> QP
    QP -- "KV-Cache + Tokens" --> PE
    PE -- "Predicted Waypoints" --> Output["Trajectory Output"]
```
Sources: `src/qwen_drive/images.py` [](); `src/qwen_drive/scene.py` [](); `scripts/demo.py` []()

## Technical Implementation Details

### Image Resolution
The demo uses the `ImageArchive` class to handle the `.parquet` file. This class treats the parquet file as a key-value store where the key is the filename string and the value is the raw JPEG binary data. 

[src/qwen_drive/images.py]() defines the `ImageArchive` logic that `demo.py` invokes to resolve `frames/scene0_0.jpg` into a `PIL.Image` object before it is passed to the VLM's `smart_resize` and patch tokenization functions.

### Coordinate Space
The trajectories stored in the demo JSONL files are normalized according to the conventions defined in [src/qwen_drive/trajectory.py](). For Waymo E2E scenes, these are typically in the ego-relative coordinate frame at the time of the current observation.

**Entity Mapping: Natural Language to Code**
| Natural Language Concept | Code Entity / Symbol |
| :--- | :--- |
| Demo Scene Loader | `scripts/demo.py` |
| Image Shard | `data/demo/frames.parquet` |
| Scene Abstraction | `src/qwen_drive/scene.py:DrivingScene` |
| Image Retriever | `src/qwen_drive/images.py:ImageArchive` |
| Planning Model | `src/qwen_drive/model.py:QwenDriveForPlanning` |

Sources: `src/qwen_drive/images.py` [](); `src/qwen_drive/scene.py` [](); `scripts/demo.py` []()

---

# Page: Perception Demo Frames

# Perception Demo Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)
- [data/demo/perception/4d0d1ccbb1035a90/frame.json](data/demo/perception/4d0d1ccbb1035a90/frame.json)
- [data/demo/perception/4d0d1ccbb1035a90/gt.npz](data/demo/perception/4d0d1ccbb1035a90/gt.npz)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_B0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_B0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_L0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_L0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_L1.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_L1.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_R0.jpg](data/demo/perception/4d0d1ccbb1035a90/images/CAM_R0.jpg)
- [data/demo/perception/4d0d1ccbb1035a90/lidar.npy](data/demo/perception/4d0d1ccbb1035a90/lidar.npy)
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK.jpg](data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK.jpg)
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK_LEFT.jpg](data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK_LEFT.jpg)
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK_RIGHT.jpg](data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_BACK_RIGHT.jpg)
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_FRONT.jpg](data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_FRONT.jpg)

</details>



This page provides a technical breakdown of the four self-contained perception sample frames located under `data/demo/perception/`. These frames are used to validate the `qwen_drive_perception` package and demonstrate the multi-view camera configuration, calibration formats, and ground-truth representations required by the BEV (Bird's-Eye-View) perception head.

## Directory Structure and Identification

Each sample frame is contained within a directory named after its unique frame hash (e.g., `4d0d1ccbb1035a90` or `90162f90eceb4ada9e595bc1adb71b5f`). These directories are fully self-contained, providing all necessary inputs for the `QwenDrivePerception` model [src/qwen_drive_perception/model.py:22-24]().

### Typical Frame Layout
```text
data/demo/perception/{frame_hash}/
├── images/             # Surround-camera JPEG files
├── calib.npz           # Extrinsic and intrinsic parameters
├── gt.npz              # Ground-truth boxes, occupancy, and map
├── lidar.npy           # (Optional) Lidar point cloud sweep
└── frame.json          # Metadata and camera ordering
```

## Camera Naming Conventions

The demo frames support two distinct sensor rig configurations, corresponding to the datasets used for training: **nuPlan-style** and **nuScenes-style**. The `frame.json` file in each directory defines the `dataset_type` and the `cam_order` [data/demo/perception/4d0d1ccbb1035a90/frame.json:2-12]().

### Configuration Comparison

| Rig Style | `dataset_type` | Camera Identifiers |
| :--- | :--- | :--- |
| **nuPlan-style** | `nuplan` | `CAM_F0`, `CAM_L0`, `CAM_L1`, `CAM_L2`, `CAM_B0`, `CAM_R2`, `CAM_R1`, `CAM_R0` |
| **nuScenes-style** | `nuscenes` | `CAM_FRONT`, `CAM_FRONT_LEFT`, `CAM_FRONT_RIGHT`, `CAM_BACK`, `CAM_BACK_LEFT`, `CAM_BACK_RIGHT` |

In `frame.json`, the `content` field maps these identifiers to natural language tags (e.g., `<FRONT VIEW>`) used by the VLM's vision encoder to associate image patches with spatial directions [data/demo/perception/4d0d1ccbb1035a90/frame.json:13-65]().

**Sources:**
- [data/demo/perception/4d0d1ccbb1035a90/frame.json:1-66]()
- [data/demo/perception/4d0d1ccbb1035a90/images/CAM_F0.jpg:1-10]()
- [data/demo/perception/90162f90eceb4ada9e595bc1adb71b5f/images/CAM_FRONT.jpg:1-10]()

## Calibration Data (`calib.npz`)

The `calib.npz` file contains the geometric parameters required for the `UVTR` voxel pooling and `BEVFormer` view transformers [src/qwen_drive_perception/view_transform.py:12-15](). Data is stored as NumPy arrays with a standard layout.

### NPZ Layout

| Key | Shape | Description |
| :--- | :--- | :--- |
| `cam_intrinsic` | `(N, 3, 3)` | Camera intrinsic matrices (fx, fy, cx, cy) for $N$ cameras. |
| `sensor2lidar_rotation` | `(N, 3, 3)` | Rotation matrix from camera sensor frame to Lidar frame. |
| `sensor2lidar_translation` | `(N, 3)` | Translation vector from camera sensor frame to Lidar frame. |
| `lidar2ego` | `(4, 4)` | Transformation matrix from Lidar frame to Ego (vehicle center) frame. |

The `sensor2lidar` transformations are critical for the `DepthNet` to project 2D image features into the 3D BEV space [src/qwen_drive_perception/view_transform.py:80-95]().

**Sources:**
- [data/demo/perception/4d0d1ccbb1035a90/calib.npz:1-7]()
- [src/qwen_drive_perception/view_transform.py:1-100]()

## Ground Truth and Lidar Formats

### Ground Truth (`gt.npz`)
The `gt.npz` file contains the labels used for perception evaluation and visualization. It typically includes:
1.  **Occupancy Grid (`occ.npy`)**: A `(200, 200, 16)` voxel grid representing semantic occupancy in the BEV space [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1]().
2.  **3D Bounding Boxes**: Object locations, dimensions, and headings in the ego frame.
3.  **Map Segmentation**: Rasterized lane lines, boundaries, and crosswalks.

### Lidar Sweep (`lidar.npy`)
The `lidar.npy` file stores the raw point cloud for the frame. It is a binary NumPy file with shape `(P, 3)`, where `P` is the number of points, and the three columns represent `[x, y, z]` coordinates in the Lidar sensor frame [data/demo/perception/4d0d1ccbb1035a90/lidar.npy:1-2](). While the perception model is vision-only, these points are used by `visualize_perception.py` to provide a depth reference against model predictions.

**Sources:**
- [data/demo/perception/4d0d1ccbb1035a90/gt.npz:1]()
- [data/demo/perception/4d0d1ccbb1035a90/lidar.npy:1-2]()

## Data Flow: From Files to Model Inputs

The following diagram illustrates how the `scripts/run_perception.py` script loads these demo frames and prepares the tensors for the `QwenDrivePerception` model.

### Perception Data Loading Flow
```mermaid
graph TD
    subgraph "Disk Space"
        A["frame.json"]
        B["images/*.jpg"]
        C["calib.npz"]
        D["lidar.npy"]
    end

    subgraph "Code Entity Space"
        E["run_perception.py"]
        F["cv2.imread / PIL.Image"]
        G["np.load"]
        H["torch.Tensor"]
    end

    A -->|"cam_order"| E
    B --> F
    F -->|"image_tensor"| H
    C --> G
    G -->|"intrinsics / extrinsics"| H
    D --> G
    
    H -->|"forward(imgs, metadatas)"| I["QwenDrivePerception"]
```
**Sources:**
- [scripts/run_perception.py:1-50]()
- [src/qwen_drive_perception/model.py:20-60]()

## Coordinate Systems and Normalization

The demo data follows the standard right-handed coordinate system used in nuScenes and nuPlan:
*   **X-axis**: Points forward (towards the front of the vehicle).
*   **Y-axis**: Points left.
*   **Z-axis**: Points up.

Bounding box headings are defined relative to the X-axis. Occupancy grids are typically centered on the ego vehicle, covering a range of `[-50m, 50m]` in X and Y, with a resolution of `0.5m` per voxel [src/qwen_drive_perception/occ_refiner.py:15-30]().

### Coordinate Mapping Diagram
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_FRONT["'FRONT VIEW'"]
        NL_LEFT["'LEFT VIEW'"]
    end

    subgraph "Code Entity Space"
        CAM_F["CAM_F0 / CAM_FRONT"]
        CAM_L["CAM_L0 / CAM_FRONT_LEFT"]
        
        EXTR["sensor2lidar_rotation"]
        INTR["cam_intrinsic"]
        
        BEV["BEVFormerModelV2"]
    end

    NL_FRONT --- CAM_F
    NL_LEFT --- CAM_L
    
    CAM_F --> EXTR
    CAM_F --> INTR
    
    EXTR --> BEV
    INTR --> BEV
```
**Sources:**
- [data/demo/perception/4d0d1ccbb1035a90/frame.json:15-61]()
- [src/qwen_drive_perception/model.py:1-100]()
- [src/qwen_drive_perception/view_transform.py:1-50]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page provides a technical summary of the legal framework governing the **Qwen-Drive-1.0** codebase. The project is released under the **Apache License, Version 2.0**, a permissive free software license that facilitates broad use while providing explicit protections for both contributors and users.

## 1. Copyright and Ownership

The software and associated documentation are copyrighted by **Alibaba Group Holding Limited** (2026). Under the terms of the Apache License, the "Licensor" is the copyright owner or the entity authorized by the owner to grant the license [LICENSE:13-15]().

### Definitions of Protected Entities
The license defines several key terms to establish the scope of the legal agreement:
*   **Work**: The original work of authorship (Qwen-Drive-1.0), whether in Source (code, documentation) or Object (compiled, generated) form [LICENSE:36-39]().
*   **Derivative Works**: Modifications or elaborations based on the Work that represent an original work of authorship, excluding works that remain separable or merely link to the interfaces of the Work [LICENSE:41-47]().
*   **Contribution**: Any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:49-54]().

**Sources:**
* [LICENSE:8-65]()

---

## 2. Grant of Rights

The Apache License 2.0 provides two primary grants of rights to users ("You"):

### 2.1 Copyright License
Each contributor grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, and irrevocable license to [LICENSE:67-72]():
*   Reproduce the Work.
*   Prepare Derivative Works.
*   Publicly display and perform the Work.
*   Sublicense and distribute the Work and Derivative Works.

### 2.2 Patent License
Contributors grant a patent license to make, use, sell, and transfer the Work [LICENSE:74-79](). This license applies to patent claims necessarily infringed by the Contribution alone or in combination with the Work [LICENSE:79-82]().

**Defensive Termination Clause:**
If a user institutes patent litigation against any entity alleging that the Work constitutes patent infringement, the patent licenses granted to that user under this license terminate immediately [LICENSE:82-88]().

**Sources:**
* [LICENSE:67-88]()

---

## 3. Redistribution Requirements

Users may redistribute the Work or Derivative Works in any medium, provided the following conditions are met:

| Requirement | Description |
| :--- | :--- |
| **License Inclusion** | Recipients must be provided with a copy of the Apache License 2.0 [LICENSE:95-96](). |
| **Change Notices** | Modified files must carry prominent notices stating that the files were changed [LICENSE:98-99](). |
| **Notice Retention** | Source forms of Derivative Works must retain all copyright, patent, trademark, and attribution notices from the original Work [LICENSE:101-105](). |
| **NOTICE File** | If a `NOTICE` text file exists, its attribution notices must be included in the distribution (in the `NOTICE` file, documentation, or display) [LICENSE:107-116](). |

**Sources:**
* [LICENSE:90-122]()

---

## 4. Legal Entity Relationship

The following diagram illustrates the relationship between the **Licensor**, the **Work**, and the **User** (You) as defined by the license entities.

### Entity Relationship Mapping
"Natural Language Space to Code Entity Space"

```mermaid
graph TD
    subgraph "Legal Entity Space"
        A["Alibaba Group (Licensor)"]
        B["Individual/Entity (You)"]
    end

    subgraph "Code/Object Space (The Work)"
        C["Source Code (src/qwen_drive/)"]
        D["Documentation (docs/)"]
        E["Compiled Objects/Weights"]
    end

    A -- "Grants License [LICENSE:67]" --> B
    B -- "Reproduces/Modifies [LICENSE:70]" --> C
    B -- "Uses/Distributes [LICENSE:90]" --> E
    C -- "Contains Notice [LICENSE:101]" --> D
    
    subgraph "Derived Space"
        F["Derivative Works [LICENSE:41]"]
    end
    
    B -- "Creates" --> F
    F -- "Must include [LICENSE:95]" --> G["Copy of Apache 2.0"]
```

**Sources:**
* [LICENSE:8-47]()
* [LICENSE:67-72]()
* [LICENSE:90-105]()

---

## 5. Warranty and Liability Disclaimer

The Apache License 2.0 is provided on an "AS IS" basis. Unless required by applicable law or agreed to in writing, the Licensor provides the Work without warranties or conditions of any kind, either express or implied.

### Summary of Disclaimers
*   **No Warranty**: No guarantees regarding title, non-infringement, merchantability, or fitness for a particular purpose [LICENSE:1-126]().
*   **Risk**: The user is solely responsible for determining the appropriateness of using or redistributing the Work and assumes all risks associated with the exercise of permissions [LICENSE:1-126]().

### Liability and Indemnification Logic
The diagram below describes the flow of liability and the option for indemnification.

```mermaid
flowchart TD
    subgraph "Disclaimer Flow"
        Start["User Exercises Permissions"] --> Basis["'AS IS' Basis [LICENSE:2.0]"]
        Basis --> NoWarranty["No Express/Implied Warranties"]
    end

    subgraph "Indemnification Logic"
        User["User/Distributor"] -- "May Offer" --> Support["Support/Warranty/Indemnity"]
        Support -- "Requirement" --> NoLiability["Must not implicate Licensors"]
    end
```

**Sources:**
* [LICENSE:1-126]() (Note: Full text of Sections 7-9 regarding Warranty and Liability are standard Apache 2.0 terms).

---

# Page: Glossary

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