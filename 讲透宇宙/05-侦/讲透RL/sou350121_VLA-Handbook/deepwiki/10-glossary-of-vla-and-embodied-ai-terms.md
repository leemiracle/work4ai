<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 10 Glossary of VLA and Embodied AI Terms · fetched 2026-11-13 -->

# Glossary of VLA and Embodied AI Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [book/BOOK.md](book/BOOK.md)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [collected_urls.json](collected_urls.json)
- [companies/README.md](companies/README.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [companies/startups.md](companies/startups.md)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_english.md](deployment/community_field_notes_english.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/dexterous_hand_wuji.md](deployment/dexterous_hand_wuji.md)
- [deployment/optimus_hand_v2.md](deployment/optimus_hand_v2.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [deployment/robot_hardware_selection_pricing.md](deployment/robot_hardware_selection_pricing.md)
- [product/README.md](product/README.md)
- [product/grippers.md](product/grippers.md)
- [product/hands.md](product/hands.md)
- [product/sensors.md](product/sensors.md)
- [question-bank/README.md](question-bank/README.md)
- [question-bank/questions.md](question-bank/questions.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [theory/README.md](theory/README.md)
- [theory/deployment/blada_bridging_language_to_functional_dexterous_actions_with_dissection.md](theory/deployment/blada_bridging_language_to_functional_dexterous_actions_with_dissection.md)
- [theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md](theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)
- [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion.md](theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion.md)
- [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md](theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md)
- [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md](theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md)
- [theory/vla-core/vla_arch.md](theory/vla-core/vla_arch.md)

</details>



This page provides a comprehensive reference for technical terms, jargon, and domain-specific concepts used throughout the **VLA-Handbook**. It is designed to bridge the gap between high-level research papers and the practical engineering implementation found in the codebase.

The glossary covers core architectures, action representation paradigms, hardware-specific communication protocols, and evaluation metrics.

---

## 1. Core Architecture & Policy Terms

### Action Chunking
A technique where the model predicts a sequence (chunk) of future actions at once rather than a single step. This mitigates the compounding error of auto-regressive prediction and handles multi-modal action distributions.
*   **Implementation**: In the `ACT` (Action Chunking Transformer) model, the `chunk_size` is a critical hyperparameter, often set to 50 for stable performance [deployment/community_field_notes_xiaohongshu.md:79-88]().
*   **Code Reference**: `theory/vla-core/vla_arch.md` describes the evolution from single-step to chunked output [theory/README.md:97-98]().

### Temporal Ensemble
An inference-time technique that averages overlapping action chunks predicted at different time steps to produce a smoother trajectory.
*   **Engineering Note**: While it improves smoothness, it can introduce latency and "mask" underlying model issues. Practitioners often suggest online interpolation as a more responsive alternative [deployment/community_field_notes_xiaohongshu.md:26-26]().

### Flow Matching (FM)
A generative modeling paradigm used in models like **π0**. It learns a vector field that "pushes" noise toward the data distribution along straight-line paths (ODEs), making it faster and more stable than traditional Diffusion.
*   **Key Advantage**: 5-20 inference steps can achieve 50Hz control rates [README.md:105-106]().
*   **Math**: Uses the CFM (Conditional Flow Matching) loss and Euler integration [cheat-sheet/formulas.md]().

### VAM (Video-Action Model)
An emerging architectural trend where the model is trained primarily as a video generator (World Model) that predicts future frames, with actions derived as a byproduct or "latent" signal within the video generation process.
*   **Performance**: Community benchmarks suggest VAMs can achieve high success rates with 10% of the data required by pure VLA models [deployment/community_field_notes_xiaohongshu.md:41-41]().

---

## 2. Hardware & Perception Concepts

### Dexterous Hand Taxonomy
The codebase categorizes hands by their actuation mechanism, which dictates the control complexity.
*   **Integrated/Direct-Drive**: Motors are embedded in the joints (e.g., **Wuji/舞肌**). Offers high transparency and low latency [deployment/robot_hardware_selection_pricing.md:15-21]().
*   **Tendon-Driven**: Motors in the palm/forearm pull cables (e.g., **LEAP**, **Shadow**). Allows for slender fingers but introduces non-linear friction (hysteresis) [deployment/robot_hardware_selection_pricing.md:24-32]().

### Visuo-Tactile Sensing
Sensors that use an internal camera to capture the deformation of a soft gel surface (e.g., **GelSight**, **DIGIT**, **Daimon DM-Tac**).
*   **Data Density**: High-end sensors like **XENSE-G1** provide 50,000 points/cm², which is ~800x the density of human fingertips [product/sensors.md:9-13]().
*   **Code Pointer**: `product/sensors.md` provides a technical comparison of ITPU vs. Optical routes [product/sensors.md:175-189]().

### 6D Pose Estimation
The task of detecting an object's 3D position (x, y, z) and orientation (roll, pitch, yaw).
*   **Workflow**: Typically involves detection/segmentation followed by PnP (Perspective-n-Point) for initial pose and ICP (Iterative Closest Point) for refinement [question-bank/README.md:25-27]().

---

## 3. Data & Training Jargon

### Sim2Real Gap
The discrepancy between a robot's performance in simulation versus the real world, caused by unmodeled physics like friction, latency, or visual noise.
*   **Diagnosis**: Community notes suggest 80% of Sim2Real failures are due to uncalibrated physical parameters rather than algorithmic flaws [deployment/community_field_notes_xiaohongshu.md:28-28]().

### DAgger (Dataset Aggregation)
An iterative data collection algorithm where a human "corrects" the robot's mistakes in real-time.
*   **PI 0.6 Context**: The π*0.6 model uses a form of "coaching" which is essentially an industrial-scale implementation of DAgger to improve recovery from errors [deployment/community_field_notes_english.md:37-37]().

### RLDS (Reinforcement Learning Datasets)
A standardized data format used for sharing large-scale robotics datasets (like Open X-Embodiment).
*   **Conversion**: The pipeline often involves converting raw HDF5 teleoperation data into RLDS/TFRecord formats for training [deployment/community_field_notes_xiaohongshu.md:48-48]().

---

## 4. System & Implementation Diagrams

### VLA System Data Flow
The following diagram maps the logical data flow from sensors to the physical robot, identifying the key code entities involved in the **OpenPI (π0)** deployment stack.

**Title: OpenPI Deployment Data Flow**
```mermaid
graph LR
    subgraph "Perception Layer"
        CAM["Camera Stream (RGB)"]
        SNS["Sensors (State/Joints)"]
    end

    subgraph "Brain (Server - RTX 4090)"
        direction TB
        SERV["openpi.serving.server"]
        MODEL["VLA Model (Gemma + Action Head)"]
        FLOW["Flow Matching Inference"]
        SERV --> MODEL
        MODEL --> FLOW
    end

    subgraph "Cerebellum (Client - Jetson Orin)"
        direction TB
        CLI["openpi.serving.client"]
        INTERP["Online Interpolation (robotoy)"]
        HW_IF["Hardware Interface (ROS2/CAN)"]
        CLI --> INTERP
        INTERP --> HW_IF
    end

    CAM -->|WebSocket/gRPC| SERV
    SNS -->|State Update| SERV
    FLOW -->|Action Chunk| CLI
    HW_IF -->|PWM/Torque| ROBOT["Physical Robot Arm/Hand"]

```
*Sources: [deployment/pi0_deployment.md](), [deployment/vla_model_edge_deployment.md](), [deployment/community_field_notes_xiaohongshu.md:26-26]()*

### VLA Model Architecture Mapping
This diagram bridges the conceptual "Vision-Language-Action" components to specific model classes and data shapes discussed in the theory sections.

**Title: VLA Internal Architecture & Data Shapes**
```mermaid
graph TD
    subgraph "Input Space"
        IMG["Image Tensor [B, C, H, W]"]
        TXT["Instruction Tokens [B, L]"]
    end

    subgraph "Backbone (VLM)"
        ENC["Vision Encoder (SigLIP/DINO)"]
        LLM["Language Model (Qwen/Gemma)"]
        PROJ["Fusion Layer (Cross-Attention/FiLM)"]
    end

    subgraph "Action Head (Action Expert)"
        direction TB
        DIT["Diffusion/Flow Transformer"]
        CHUNK["Action Chunk [B, T, D]"]
    end

    IMG --> ENC
    TXT --> LLM
    ENC --> PROJ
    LLM --> PROJ
    PROJ -->|Latent Embeddings| DIT
    DIT --> CHUNK
    
    style ENC stroke-dasharray: 5 5
    style LLM stroke-dasharray: 5 5
```
*Sources: [theory/vla-core/vla_arch.md](), [theory/vla-core/unifolm_vla_0_unitree_2026.md](), [deployment/community_field_notes_english.md:30-30]()*

---

## 5. Technical Terms Summary Table

| Term | Definition | Code/File Context |
| :--- | :--- | :--- |
| **LoRA** | Low-Rank Adaptation for parameter-efficient fine-tuning. | `theory/vla-core/vla_arch.md`, `deployment/community_field_notes_xiaohongshu.md:115-116` |
| **RTC** | Real-Time Chunking; a strategy to minimize inference lag. | `deployment/community_field_notes_english.md:30-30` |
| **FAST** | A tokenization method for action sequences (DCT + BPE). | `theory/vla-core/vla_research_mainline.md`, `deployment/community_field_notes_english.md:30-30` |
| **ITPU** | Integrated Tactile Processing Unit (e.g., PaXini). | `product/sensors.md:175-189` |
| **CoT** | Chain-of-Thought; robot reasoning steps before action. | `theory/planning/chain_of_thought.md`, `theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md:92-97` |
| **Gram-Schmidt** | Used for continuous 6D rotation representation. | `cheat-sheet/formulas.md` |
| **F1-F6** | Taxonomy of 6 major VLA failure modes (e.g., Spurious Correlation). | `cheat-sheet/benchmarks.md` |

*Sources: [theory/README.md](), [README.md](), [deployment/README.md](), [product/sensors.md](), [cheat-sheet/formulas.md]()*