<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 2 VLA Theory: Core Architecture and Research · fetched 2026-11-13 -->

# VLA Theory: Core Architecture and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [theory/README.md](theory/README.md)
- [theory/deployment/README.md](theory/deployment/README.md)
- [theory/diffusion-flow/README.md](theory/diffusion-flow/README.md)
- [theory/foundation/README.md](theory/foundation/README.md)
- [theory/frontier/README.md](theory/frontier/README.md)
- [theory/perception/README.md](theory/perception/README.md)
- [theory/planning/README.md](theory/planning/README.md)
- [theory/rl/README.md](theory/rl/README.md)
- [theory/vla-core/README.md](theory/vla-core/README.md)
- [theory/vla-core/vla_research_mainline.md](theory/vla-core/vla_research_mainline.md)
- [theory/world-model/README.md](theory/world-model/README.md)

</details>



This section serves as the **World Map** for the `theory/` directory, the largest knowledge repository in the VLA-Handbook. It encompasses 356 files organized into 10 specialized sub-domains that cover the entire lifecycle of a Vision-Language-Action model—from mathematical foundations and neural architectures to cognitive planning and multi-sensory perception [theory/README.md:1-25]().

The core philosophy of VLA is to augment a Vision-Language Model (VLM) with an "Action Head" to enable physical interaction [theory/vla-core/README.md:3](). This page provides a high-level overview of these domains and links to detailed child pages for deep technical dives.

### The VLA Theory World Map

The following diagram illustrates the recommended learning path and the interdependencies between the ten theoretical regions.

**VLA Theory Domain Interconnections**
```mermaid
graph TD
    START["⚔️ START HERE"] --> CORE["🏛️ Central Keep<br/>VLA Core Architecture"]
    
    CORE --> FLOW["🌊 Flow River<br/>Diffusion & Flow Matching"]
    CORE --> WORLD["🌍 World Realm<br/>World Models & Sim"]
    CORE --> RL["🎮 Training Arena<br/>Reinforcement Learning"]
    
    FLOW --> PLAN["🧠 Strategy Hall<br/>Reasoning & Planning"]
    WORLD --> PLAN
    RL --> PLAN
    
    PLAN --> TOUCH["🤚 Touch Cavern<br/>Tactile Sensing"]
    PLAN --> EYE["👁️ Vision Tower<br/>3D & Perception"]
    
    TOUCH --> DEPLOY["🔧 Workshop<br/>Deployment & Hardware"]
    EYE --> DEPLOY
    
    DEPLOY --> FRONTIER["🔬 Frontier Wilds<br/>Cross-domain & Neuro"]
    
    FOUND["🏗️ Foundation Mines<br/>Math & Data Theory"] -.->|Consultation| CORE
    FOUND -.-> FLOW
    FOUND -.-> RL

    click CORE "#2.1"
    click FLOW "#2.2"
    click WORLD "#2.3"
    click RL "#2.4"
    click PLAN "#2.5"
    click TOUCH "#2.6"
    click EYE "#2.7"
    click DEPLOY "#2.8"
    click FOUND "#2.8"
```
**Sources:** [theory/README.md:27-62](), [theory/vla-core/vla_research_mainline.md:45-88]()

---

### 2.1 VLA Core Architectures (Central Keep)
The "dissection room" for VLA models. It focuses on how to encode multi-frame visual inputs and map them to high-frequency action outputs. Key research focuses on the transition from the first generation (Token-based) to the third generation (Flow Matching) [theory/vla-core/vla_research_mainline.md:102-117]().

*   **Key Models:** π0 series, GR00T (N1.5/N1.6/N1.7), RT series, ACT, OpenVLA, and RDT [theory/vla-core/README.md:24-40]().
*   **Architecture Trend:** Moving from single end-to-end models to "Dual Systems" (Brain-Cerebellum split) to handle the 100Hz control requirement [theory/vla-core/vla_research_mainline.md:31-39]().

For details, see [VLA Core Architectures (Central Keep)](#2.1).
**Sources:** [theory/vla-core/README.md:1-13](), [theory/vla-core/vla_research_mainline.md:1-40]()

---

### 2.2 Diffusion Policies and Flow Matching (Flow River)
This domain treats robot actions as a generative process rather than simple regression. It addresses the "multimodality" of actions (multiple valid paths for one task) using denoising processes [theory/README.md:100-115]().

*   **Core Tech:** DDPM/DDIM for Diffusion Policy, and the faster, more stable Flow Matching used in π0 [theory/README.md:104-110]().
*   **Innovation:** FAST tokenization (DCT + BPE) and SnapFlow distillation for one-step action generation [theory/vla-core/vla_research_mainline.md:113-115]().

For details, see [Diffusion Policies and Flow Matching (Flow River)](#2.2).
**Sources:** [theory/README.md:100-115](), [theory/vla-core/vla_research_mainline.md:102-124]()

---

### 2.3 World Models and Simulation (World Realm)
World Models allow robots to "imagine" the consequences of their actions through video prediction [theory/README.md:120-137]().

*   **World-Action Models (WAM):** Models like DreamZero prove that a pure world model can act as a zero-shot policy [theory/world-model/README.md:23-33]().
*   **Simulation:** EgoSim and Lyra2 provide closed-loop egocentric simulation environments to bridge the reality gap [theory/world-model/README.md:38-44]().

For details, see [World Models and Simulation (World Realm)](#2.3).
**Sources:** [theory/world-model/README.md:1-18](), [theory/world-model/world_model_mainline.md:1-128]()

---

### 2.4 Reinforcement Learning for VLA (Training Arena)
While Behavioral Cloning (BC) sets the baseline, RL allows VLA models to surpass human demonstrations and improve recovery skills [theory/rl/README.md:1-18]().

*   **Strategies:** PPO, Advantage Conditioned Policy (ACP), and the π*0.6 "Recap" pipeline which treats RL as supervised learning [theory/rl/README.md:34-38]().
*   **Practicality:** Focuses on offline-to-online RL (U2O) to minimize hardware damage during training [theory/rl/README.md:24-27]().

For details, see [Reinforcement Learning for VLA (Training Arena)](#2.4).
**Sources:** [theory/rl/README.md:1-18](), [theory/vla-core/vla_research_mainline.md:127-148]()

---

### 2.5 Planning, Reasoning, and Safety (Strategy Hall)
Focuses on long-horizon tasks and the "Reasoning" aspect of VLA, ensuring the robot can decompose complex instructions and act safely [theory/planning/README.md:1-14]().

*   **Reasoning:** Chain-of-Thought (CoT) for robots and Retrieval-Augmented Manipulation (RAM) [theory/planning/README.md:30-48]().
*   **Safety:** Benchmarks like HazardArena and IS-Bench evaluate semantic and behavioral risks [theory/planning/README.md:51-61]().

For details, see [Planning, Reasoning, and Safety (Strategy Hall)](#2.5).
**Sources:** [theory/planning/README.md:1-18](), [theory/planning/vla_challenges.md:1-11]()

---

### 2.6 Tactile Sensing Theory (Touch Cavern)
Tactile sensing is considered the "last mile" for contact-rich tasks like threading a needle or handling fragile objects [theory/README.md:163-177]().

*   **Key Concepts:** Visuo-tactile pretraining, force-visual alignment (FAVLA), and the UniVTac simulation platform [theory/tactile/README.md:1-175]().
*   **Bottleneck:** Solving the hardware heterogeneity and data scale issues for touch sensors [theory/vla-core/vla_research_mainline.md:165-179]().

For details, see [Tactile Sensing Theory (Touch Cavern)](#2.6).
**Sources:** [theory/README.md:163-177](), [theory/vla-core/vla_research_mainline.md:165-179]()

---

### 2.7 Perception and 3D Representation (Vision Tower)
Robot vision must move beyond 2D classification to understand 3D space, depth, and motion [theory/perception/README.md:1-13]().

*   **3D Representations:** Point cloud SLAM, 3D Gaussian Splatting (Spark 2.0), and Vision-Geometry-Action (VGA) models [theory/perception/README.md:26-31]().
*   **Robustness:** View-invariant manipulation and spatiotemporal grounding [theory/perception/README.md:33-35]().

For details, see [Perception and 3D Representation (Vision Tower)](#2.7).
**Sources:** [theory/perception/README.md:1-17](), [theory/perception/perception_techniques.md:1-24]()

---

### 2.8 Foundation Theory and Data Engineering
Covers the "Mines" of the repository: the math, scaling laws, and data pipelines that power the models [theory/README.md:47-50]().

*   **Data Engineering:** RLDS/HDF5 format conversion, data cleaning, and the F1-F6 failure mode taxonomy [README.md:36-38]().
*   **Scaling:** EgoScale scaling laws and cross-embodiment foundation models [theory/vla-core/vla_research_mainline.md:21-30]().

For details, see [Foundation Theory and Data Engineering](#2.8).
**Sources:** [theory/README.md:47-61](), [README.md:25-39]()

---

### Architecture-to-Code Mapping

The following diagrams map the high-level theoretical concepts to the actual software entities within the repository.

**System Entity Mapping: VLA Inference Lifecycle**
```mermaid
graph LR
    subgraph Brain_Server ["🧠 Brain (Server: RTX 4090)"]
        ServerCode["openpi.serving.server"]
        ModelWeights["checkpoints/pi0"]
        Policy["Policy.predict()"]
    end

    subgraph Cerebellum_Client ["小脑 (Client: Orin/NUC)"]
        ClientCode["openpi.serving.client"]
        CameraIO["robot.get_camera_image()"]
        MotorControl["robot.execute(action)"]
    end

    CameraIO -->|WebSocket Images| ServerCode
    ServerCode --> ModelWeights
    ModelWeights --> Policy
    Policy -->|Action Chunk| ClientCode
    ClientCode --> MotorControl
```
**Sources:** [deployment/pi0_deployment.md:105-154](), [deployment/README.md:30-35]()

**Method Family Implementation Mapping**
```mermaid
graph TD
    subgraph Action_Representations ["Action Generation"]
        DP["Diffusion Policy"] --- DP_File["theory/diffusion-flow/diffusion_policy.md"]
        FM["Flow Matching"] --- FM_File["theory/diffusion-flow/pi0_flow_matching.md"]
        Chunking["Action Chunking"] --- ACT_File["theory/vla-core/act.md"]
    end

    subgraph Data_Pipeline ["Data & Formats"]
        RLDS["RLDS / TFRecord"] --- RLDS_File["deployment/pi0_deployment.md:160-170"]
        HDF5["HDF5 / lzf"] --- HDF5_File["deployment/community_field_notes_xiaohongshu.md:48-49"]
    end

    subgraph Real_World_Control ["Robot Control"]
        ROS2["ROS2 Zero-Copy"] --- ROS_File["deployment/ros_and_optimization.md"]
        Interpolation["Online Interpolation"] --- Interp_File["deployment/community_field_notes_xiaohongshu.md:26"]
    end
```
**Sources:** [theory/diffusion-flow/action_representations.md:100-110](), [deployment/pi0_deployment.md:160-170](), [deployment/community_field_notes_xiaohongshu.md:1-50]()

---

