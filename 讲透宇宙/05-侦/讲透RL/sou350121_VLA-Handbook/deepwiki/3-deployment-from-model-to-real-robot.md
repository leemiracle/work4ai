<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 3 Deployment: From Model to Real Robot · fetched 2026-11-13 -->

# Deployment: From Model to Real Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [collected_urls.json](collected_urls.json)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_english.md](deployment/community_field_notes_english.md)
- [deployment/community_field_notes_github.md](deployment/community_field_notes_github.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/data_collection_solutions.md](deployment/data_collection_solutions.md)
- [deployment/embodied_data_collection_overview.md](deployment/embodied_data_collection_overview.md)
- [deployment/mediapipe_wujihand_project.md](deployment/mediapipe_wujihand_project.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [theory/README.md](theory/README.md)

</details>



This section provides a comprehensive overview of the engineering chain required to transition a trained Vision-Language-Action (VLA) model from a research environment to physical robot execution. It covers hardware selection, the "Brain-Cerebellum" split architecture, data collection pipelines, and real-world optimization strategies.

## System Architecture: The Brain-Cerebellum Split

Modern VLA deployment often utilizes a distributed architecture to handle the high computational demands of large models (e.g., 3B+ parameters) while maintaining the high-frequency control required for robotics (e.g., 50Hz for dexterous hands).

### Distributed Inference Pattern
The system is typically split into two primary components:
1.  **The Brain (Server/Workstation):** Runs the heavy VLA model (e.g., π0) on high-end GPUs like the RTX 4090 or A100 [deployment/pi0_deployment.md:33-36](). It processes multi-camera streams and generates action chunks.
2.  **The Cerebellum (Edge/Client):** An onboard computer (e.g., Jetson Orin AGX or Intel NUC) that handles low-latency I/O [deployment/pi0_deployment.md:38-45](). It manages camera frame capture and sends raw motor commands to the robot's controllers via CANFD or EtherCAT.

### Communication Flow
The connection between the Brain and Cerebellum is usually handled via Gigabit LAN to keep latency below 1ms [deployment/pi0_deployment.md:113-115]().

High-Level Architecture:
```mermaid
graph TD
    subgraph "The Brain (High-Power Server)"
        Server["openpi.serving.server"]
        Model["VLA Model (π0/GR00T)"]
        Server --> Model
    end

    subgraph "The Cerebellum (Robot Onboard)"
        Client["openpi.serving.client"]
        Sensors["4-Camera Setup (RealSense/Logitech)"]
        Actuators["Motor Controllers (CANFD/EtherCAT)"]
        Client --> Actuators
        Sensors --> Client
    end

    Client <== "WebSocket / Zero-Copy (ROS2)" ==> Server
```
**Sources:** [deployment/pi0_deployment.md:118-129](), [deployment/README.md:31-35]()

---

## Deployment Sub-Domains

The deployment process is categorized into four specialized areas, each covered in detail on their respective child pages.

### 1. π0 and Foundation Model Deployment
Focuses on the lifecycle of deploying large-scale models using the `openpi` architecture.
- **Key Features:** Server-client WebSocket streaming, 4-camera setup for DROID/ALOHA platforms, and multi-GPU fine-tuning using `torchrun` [deployment/pi0_deployment.md:19-27, 191-197]().
- **For details, see [π0 and Foundation Model Deployment](#3.1).**

### 2. Edge Deployment and Optimization
Covers the technical hurdles of running VLA models on embedded hardware like Jetson Thor or Orin.
- **Key Features:** Quantization (GPTQ/AWQ), TensorRT-LLM integration, and addressing memory bandwidth bottlenecks in action generation heads [deployment/vla_model_edge_deployment.md:33-35]().
- **For details, see [Edge Deployment and Model Optimization](#3.2).**

### 3. Data Collection and Teleoperation
Details the methods for generating high-quality "expert" data to train VLA models.
- **Key Features:** GELLO and VR teleoperation, POV data engines (EgoScale), and retargeting human hand landmarks to robot joints using MediaPipe [deployment/embodied_data_collection_overview.md:11-28, 80-88]().
- **For details, see [Data Collection and Teleoperation](#3.3).**

### 4. ROS2, Simulation, and Control
Explains the software middleware and simulation-to-real (Sim2Real) strategies.
- **Key Features:** ROS2 zero-copy communication, MuJoCo/Isaac Sim environments, and Domain Randomization (DR) to bridge the reality gap [deployment/embodied_data_collection_overview.md:47-54]().
- **For details, see [ROS2, Simulation, and Robot Control](#3.4).**

---

## Community Field Notes and Engineering Wisdom

The handbook synthesizes thousands of real-world experiences from the GitHub, Discord, and Chinese (Xiaohongshu) developer communities to identify common failure modes.

### Critical Engineering Checkpoints
| Category | Finding | Source |
| :--- | :--- | :--- |
| **Data** | Consistency > Quantity (75 clean demos > 81 mixed demos) | [deployment/community_field_notes_english.md:43]() |
| **Training** | Learning rate 5e-5 is critical; freezing vision backbone prevents "blindness" | [deployment/community_field_notes_xiaohongshu.md:25-29]() |
| **Hardware** | USB bandwidth overflow is the #1 cause of 4-camera setup failure | [deployment/pi0_deployment.md:218-226]() |
| **Action** | Predicting absolute values is more stable than delta values for π0 | [deployment/community_field_notes_xiaohongshu.md:121]() |

### The "Natural Language to Code" Bridge
The following diagram maps high-level deployment concepts to specific code entities and configurations within the repository.

```mermaid
graph LR
    subgraph "Deployment Strategy"
        Remote["Remote Inference"]
        Edge["Edge Quantization"]
    end

    subgraph "Code Entity Space"
        Srv["openpi.serving.server"]
        Cli["openpi.serving.client"]
        Cfg["configs/pi0_finetune.yaml"]
        TRT["TensorRT-LLM / GPTQ"]
    end

    Remote --> Srv
    Remote --> Cli
    Edge --> TRT
    Remote --> Cfg
```
**Sources:** [deployment/pi0_deployment.md:131-143](), [deployment/pi0_deployment.md:172-178](), [deployment/README.md:33]()

---

## Failure Mode Taxonomy (F1-F6)
Deploying VLAs involves navigating specific "silent killers" identified by the community:
- **F1: Spurious Correlation:** Model relies on background colors rather than object features.
- **F2: Temporal Misalignment:** Inconsistent timestamps between 1000Hz motors and 30Hz cameras [deployment/multimodal_data_synchronization.md:52]().
- **F3: The L-Problem:** Language instructions are ignored by the model (Language Decoupling) [deployment/community_field_notes_xiaohongshu.md:54]().
- **F4: Parkinson's Jitter:** High-frequency oscillations caused by improper action chunking [deployment/community_field_notes_english.md:41]().

**For a full synthesis of community-reported issues, see [Community Field Notes and Failure Modes](#3.5).**

---
**Sources:** [deployment/README.md:1-75](), [deployment/pi0_deployment.md:1-155](), [deployment/community_field_notes_xiaohongshu.md:18-74](), [deployment/community_field_notes_english.md:10-43](), [deployment/community_field_notes_github.md:11-38]().

---

