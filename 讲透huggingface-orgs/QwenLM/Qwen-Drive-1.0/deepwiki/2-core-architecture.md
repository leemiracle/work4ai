<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 2 Core Architecture · fetched 2026-11-18 -->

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

