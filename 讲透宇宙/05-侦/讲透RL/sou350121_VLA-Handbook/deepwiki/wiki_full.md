# Page: VLA-Handbook Overview

# VLA-Handbook Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/method-family-trends.md](assets/method-family-trends.md)
- [book/BOOK.md](book/BOOK.md)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/data_collection_solutions.md](deployment/data_collection_solutions.md)
- [deployment/dexterous_hand_wuji.md](deployment/dexterous_hand_wuji.md)
- [deployment/embodied_data_collection_overview.md](deployment/embodied_data_collection_overview.md)
- [deployment/mediapipe_wujihand_project.md](deployment/mediapipe_wujihand_project.md)
- [deployment/optimus_hand_v2.md](deployment/optimus_hand_v2.md)
- [deployment/perception/README.md](deployment/perception/README.md)
- [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md](deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md)
- [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md](deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md)
- [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md](deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [deployment/robot_hardware_selection_pricing.md](deployment/robot_hardware_selection_pricing.md)
- [docs/SUBSCRIBE.md](docs/SUBSCRIBE.md)
- [product/figure_03_cost_generation_and_product_route.md](product/figure_03_cost_generation_and_product_route.md)
- [theory/README.md](theory/README.md)

</details>



The **VLA-Handbook** is a living, engineering-oriented knowledge base dedicated to **Vision-Language-Action (VLA)** robotics. Its primary mission is to bridge the gap between "understanding a paper" and "running the code" by distilling scattered engineering details from GitHub Issues, community discussions, and technical reports into a structured, searchable repository [README.md:25-30]().

The project is updated daily via the **Pulsar automated pipeline**, which scans for new research, scores papers (⚡/🔧/📖/❌), and ingests social intelligence from platforms like Xiaohongshu and Discord [README.md:38-48](). It serves as a comprehensive resource for ML researchers, LLM practitioners, and robotics engineers to navigate the rapidly evolving landscape of embodied AI.

### Core Philosophy: Bridging the Implementation Gap
Unlike static surveys, the VLA-Handbook focuses on "robotics' dirty work": multimodal synchronization, Sim2Real bottlenecks, action space alignment, and hardware-specific failure modes [README.md:36-39]().

## Repository Structure and Navigation Guide
The repository is organized into ten major thematic domains, visualized as a "World Map" to guide users based on their professional role (e.g., ML Researcher, Robotics Engineer, or Student) [theory/README.md:10-62]().

| Directory | Role / Content |
| :--- | :--- |
| `theory/` | 254+ deep dives into VLA architectures, diffusion policies, and world models [theory/README.md:1-4](). |
| `deployment/` | Real-world implementation guides, hardware communication, and community field notes [deployment/README.md:1-5](). |
| `product/` | Comprehensive encyclopedia of robots, hands, and sensors [deployment/robot_hardware_selection_pricing.md:4](). |
| `question-bank/` | 460+ technical interview questions and company-specific transcripts. |
| `reports/` | Biweekly technical intelligence and trend tracking [CHANGELOG.md:19-23](). |
| `scripts/` | The Pulsar automation engine and data processing pipeline [CHANGELOG.md:24-28](). |

For a detailed map of the layout and role-based reading paths, see **[Repository Structure and Navigation Guide](#1.1)**.

**Sources:** [theory/README.md:1-62](), [README.md:25-30](), [deployment/README.md:1-5]()

## Pulsar Automated Knowledge Pipeline
The handbook is maintained by the **Pulsar-KenVersion** automation engine. This system performs daily scans across 21 core repositories (e.g., `lerobot`, `openpi`, `genesis`) and scores new papers to filter noise [README.md:7-15](), [deployment/README.md:21-25]().

### Automated Pipeline Workflow
```mermaid
graph LR
    subgraph "Pulsar Pipeline [scripts/]"
        A["RSS/ArXiv Ingestion"] --> B["rate-vla-daily.py<br/>(⚡/🔧/📖/❌ Scoring)"]
        B --> C["vla-rss-collect.py"]
        C --> D["_vla_expert.py<br/>(Deep Dive Generation)"]
        D --> E["CHANGELOG & Wiki Update"]
    end
    
    subgraph "Social Intelligence"
        F["XHS/Discord Sensors"] --> G["community_field_notes.md"]
    end

    E -.-> H["PULSAR Web Portal"]
    G -.-> E
```
Sources: [README.md:15-21](), [CHANGELOG.md:24-36](), [deployment/README.md:21-25]()

For details on the 33 cron jobs and the paper scoring system, see **[Pulsar Automated Knowledge Pipeline](#1.2)**.

## VLA Theory: Core Architecture and Research
The `theory/` directory is the largest section of the handbook, containing 254+ analyses organized into ten sub-domains [theory/README.md:4]().

### VLA Architecture Evolution
VLA models have evolved through three distinct generations of action representation:
1.  **Discrete Tokens**: Fast but coarse (e.g., RT-1).
2.  **Diffusion Policies**: Precise but slow (e.g., Diffusion Policy).
3.  **Flow Matching**: Fast and precise, as seen in the **π0** series [README.md:100-106]().

### The "World Map" of VLA Theory
```mermaid
graph TD
    START["⚔️ START HERE"] --> CORE["🏛️ Central Keep<br/>(theory/vla-core/)"]
    CORE --> FLOW["🌊 Flow River<br/>(theory/diffusion-flow/)"]
    CORE --> WORLD["🌍 World Realm<br/>(theory/world-model/)"]
    CORE --> RL["🎮 Training Arena<br/>(theory/rl/)"]
    
    FLOW --> PLAN["🧠 Strategy Hall<br/>(theory/planning/)"]
    WORLD --> PLAN
    RL --> PLAN
    
    PLAN --> TOUCH["🤚 Touch Cavern<br/>(theory/tactile/)"]
    PLAN --> EYE["👁️ Vision Tower<br/>(theory/perception/)"]
    
    TOUCH --> DEPLOY["🔧 Workshop<br/>(deployment/)"]
    EYE --> DEPLOY
```
Sources: [theory/README.md:27-62]()

For deep dives into specific theoretical domains, see the child pages for **[VLA Theory: Core Architecture and Research](#2)**.

## Deployment: From Model to Real Robot
The `deployment/` section focuses on the engineering chain required to move from a trained model to physical execution [deployment/README.md:1-5](). It highlights the **Brain-Cerebellum split** (e.g., RTX 4090 server for the "Brain" and Jetson Orin for the "Cerebellum") used in high-frequency control [deployment/pi0_deployment.md]().

### Community Field Notes
A unique feature of the handbook is the distillation of "unspoken" engineering truths:
*   **ACT**: 50 episodes are often enough for single-task success [deployment/community_field_notes_xiaohongshu.md:81-88]().
*   **π0**: Requires at least 100 episodes for stable fine-tuning; predicting absolute values is superior to delta offsets [deployment/community_field_notes_xiaohongshu.md:111-124]().
*   **Hardware Traps**: "VLA Parkinson's" jitter and the importance of online interpolation [deployment/community_field_notes_xiaohongshu.md:26]().

For hardware selection, edge optimization, and teleoperation guides, see **[Deployment: From Model to Real Robot](#3)**.

## Hardware Ecosystem: Robots, Hands, and Sensors
The `product/` directory and `deployment/robot_hardware_selection_pricing.md` provide a technical taxonomy of the hardware stack [deployment/robot_hardware_selection_pricing.md:1-4]().

### Dexterous Hand Lineages
| Technology | Representative Products | Key VLA Benefit |
| :--- | :--- | :--- |
| **Direct-Drive** | **Wuji Hand**, Sharpa Wave | High transparency, no tendon hysteresis [deployment/robot_hardware_selection_pricing.md:15-21](). |
| **Tendon-Driven** | Shadow Hand, LEAP V2 | Passive compliance for "hard" collisions [deployment/robot_hardware_selection_pricing.md:24-32](). |
| **Hydraulic** | Sanctuary AI Phoenix | Extreme force (100N) for heavy duty [deployment/robot_hardware_selection_pricing.md:34-41](). |

For comparisons of humanoid platforms and tactile sensors, see **[Hardware Ecosystem: Robots, Hands, and Sensors](#4)**.

## Method Family Trends and Research Signals
The handbook tracks 15 distinct method families (e.g., Language Grounding, World Models, Flow Matching) using trend sparklines and "Daily Pulse" visualizations [README.md:12-17]().

### Research Intelligence
The **adversarial-research-analyst** skill uses a "Bull/Bear/Arbiter" debate framework to evaluate research directions, such as the ongoing debate between **VLA (Vision-Language-Action)** and **VAM (Video-Action Models)** architectures [deployment/community_field_notes_xiaohongshu.md:41](), [deployment/community_field_notes_xiaohongshu.md:63-64]().

For detailed trend analysis and research signals, see **[Method Family Trends and Research Signals](#1.3)**.

---

### Navigation Links
*   [Repository Structure and Navigation Guide](#1.1)
*   [Pulsar Automated Knowledge Pipeline](#1.2)
*   [Method Family Trends and Research Signals](#1.3)
*   [Glossary of VLA and Embodied AI Terms](#10)

---

# Page: Repository Structure and Navigation Guide

# Repository Structure and Navigation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book/BOOK.md](book/BOOK.md)
- [book/README.md](book/README.md)
- [book/build_book.py](book/build_book.py)
- [book/build_book_simple.py](book/build_book_simple.py)
- [book/convert_simple.py](book/convert_simple.py)
- [book/convert_to_pdf.py](book/convert_to_pdf.py)
- [book/output/VLA_Handbook.html](book/output/VLA_Handbook.html)
- [book/output/VLA_Handbook.md](book/output/VLA_Handbook.md)
- [book/output/VLA_Handbook_Full.md](book/output/VLA_Handbook_Full.md)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/dexterous_hand_wuji.md](deployment/dexterous_hand_wuji.md)
- [deployment/optimus_hand_v2.md](deployment/optimus_hand_v2.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [deployment/robot_hardware_selection_pricing.md](deployment/robot_hardware_selection_pricing.md)
- [theory/README.md](theory/README.md)

</details>



This page provides a detailed technical map of the **VLA-Handbook** repository. It outlines the directory layout, explains the purpose of each top-level component, and provides role-based navigation paths to help ML researchers, LLM practitioners, robotics engineers, and students efficiently access the knowledge base.

## 1. Directory Layout and Component Roles

The repository is organized into distinct functional areas that separate theoretical research, practical deployment, hardware specifications, and automated intelligence reports.

| Directory | Role | Key Content |
| :--- | :--- | :--- |
| `theory/` | Core Knowledge | 254+ deep dives into VLA architectures, diffusion policies, world models, and RL. |
| `deployment/` | Engineering | Real-world implementation guides, ROS2 integration, and edge optimization. |
| `product/` | Hardware | Comparisons of humanoids, arms, and dexterous hands (Wuji, Shadow, etc.). |
| `cheat-sheet/` | Reference | Mathematical formulas, benchmark standards, and model comparison matrices. |
| `question-bank/` | Interview Prep | 460+ technical questions and company-specific interview transcripts. |
| `reports/` | Intelligence | Biweekly technical reports and watchlist monitoring. |
| `memory/` | Archives | Social intelligence logs and community discussion archives (Xiaohongshu/Discord). |
| `system-design/` | Infrastructure | Macro-level patterns for data flywheels and large-scale training clusters. |
| `book/` | Handbook Index | The `BOOK.md` master index and scripts for PDF generation. |
| `scripts/` | Automation | The Pulsar-KenVersion pipeline for automated paper scoring and ingestion. |

**Sources:** [theory/README.md:1-62](), [README.md:25-49](), [deployment/README.md:28-66](), [book/BOOK.md:9-84]()

---

## 2. Navigation Flow: Theory to Execution

The repository follows a logical flow from theoretical architecture to physical execution. The `theory/` directory acts as the "Explorer's Map," while `deployment/` provides the "Workshop" for real-world application.

### VLA Knowledge Lifecycle Diagram
This diagram maps the conceptual flow of information through the repository's directory structure.

```mermaid
graph TD
    subgraph "Natural Language Space (Intelligence)"
        RSS["RSS Feeds / ArXiv"] -- "Pulsar Pipeline" --> SCRIPTS["scripts/vla-rss-collect"]
        SCRIPTS -- "Scoring" --> MEMORY["memory/blog/archives/"]
    end

    subgraph "Code & Theory Space (Knowledge Base)"
        MEMORY -- "Distillation" --> THEORY["theory/vla-core/"]
        THEORY -- "Architecture" --> FLOW["theory/diffusion-flow/"]
        THEORY -- "Real-world" --> DEPLOY["deployment/"]
        
        FLOW -- "Action Generation" --> PI0_DEPLOY["deployment/pi0_deployment.md"]
        DEPLOY -- "Hardware Control" --> PRODUCT["product/hands.md"]
    end

    subgraph "Physical Space (Execution)"
        PI0_DEPLOY -- "WebSocket/ROS2" --> ROBOT["Physical Robot (UR5/Wuji)"]
    end

    style RSS stroke-dasharray: 5 5
    style ROBOT stroke-width: 4px
```
**Sources:** [theory/README.md:27-62](), [README.md:32-39](), [deployment/README.md:30-66]()

---

## 3. The `BOOK.md` Handbook Index

The `book/BOOK.md` file serves as the master table of contents for the entire project, structured as a textbook. It organizes the scattered Markdown files into a cohesive learning path.

### Implementation of Book Generation
The repository includes a Python-based build system to compile these documents into a single portable handbook.

*   **Master Index**: [book/BOOK.md:9-84]() defines the 10-part structure.
*   **Build Script**: `book/build_book_simple.py` [book/build_book_simple.py:25-85]() iterates through the `CHAPTERS` list to merge files.
*   **PDF Conversion**: `book/convert_to_pdf.py` [book/convert_to_pdf.py:18-30]() utilizes `markdown` and `weasyprint` to generate the final PDF.

**Sources:** [book/BOOK.md:1-84](), [book/build_book_simple.py:25-85](), [book/convert_to_pdf.py:1-30]()

---

## 4. Role-Based Navigation Paths

To handle the 350+ files effectively, the repository suggests specific entry points based on professional background.

| Role | Starting Point | Rationale |
| :--- | :--- | :--- |
| **ML Researcher** | `theory/vla-core/vla_arch.md` | Focuses on model assembly and Transformer backbones. |
| **LLM Practitioner** | `theory/vla-core/vla_research_mainline.md` | Maps VLA as an extension of LLM Agent reasoning. |
| **Robotics Engineer** | `theory/rl/vla_rl_practical_guide.md` | Bridges control theory/ROS with VLA learning. |
| **Student** | `theory/foundation/math_for_vla.md` | Establishes mathematical foundations for action spaces. |

**Sources:** [theory/README.md:10-17](), [README.md:91-132]()

---

## 5. Hardware and Deployment Mapping

The `deployment/` and `product/` directories bridge the gap between model output and physical motor current.

### Hardware Control Entity Mapping
This diagram associates high-level hardware categories with specific code entities and documentation files.

```mermaid
graph LR
    subgraph "Robot Hardware"
        WUJI["Wuji Hand (20-DOF)"]
        UR5["UR5 Arm"]
        OPTIMUS["Optimus V2"]
    end

    subgraph "Code Entities & Docs"
        WUJI_DOC["deployment/dexterous_hand_wuji.md"]
        UR5_CTRL["deployment/ur5_control_guide.md"]
        OPT_DOC["deployment/optimus_hand_v2.md"]
        
        SDK_WUJI["wujihandros2 (SDK)"]
        RTDE["ur_rtde (Python Lib)"]
    end

    WUJI --- WUJI_DOC
    WUJI_DOC --- SDK_WUJI
    UR5 --- UR5_CTRL
    UR5_CTRL --- RTDE
    OPTIMUS --- OPT_DOC
```
**Sources:** [deployment/README.md:44-56](), [deployment/robot_hardware_selection_pricing.md:108-120](), [deployment/dexterous_hand_wuji.md:64-68]()

### Key Deployment Entities:
*   **Real-world Field Notes**: `deployment/community_field_notes_xiaohongshu.md` [deployment/community_field_notes_xiaohongshu.md:18-73]() contains a "Where are you stuck?" (速查：你现在卡在哪？) lookup table for debugging common hardware/training failures.
*   **Edge Optimization**: `deployment/vla_model_edge_deployment.md` [deployment/README.md:33-33]() covers TensorRT-LLM and quantization.
*   **Communication Protocols**: `deployment/dexterous_hand_communication_deployment.md` [deployment/README.md:51-51]() details CANFD and EtherCAT implementation.

**Sources:** [deployment/README.md:1-75](), [deployment/community_field_notes_xiaohongshu.md:1-73]()

---

# Page: Pulsar Automated Knowledge Pipeline

# Pulsar Automated Knowledge Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [deployment/data_collection_solutions.md](deployment/data_collection_solutions.md)
- [deployment/embodied_data_collection_overview.md](deployment/embodied_data_collection_overview.md)
- [deployment/mediapipe_wujihand_project.md](deployment/mediapipe_wujihand_project.md)
- [deployment/release_tracker.md](deployment/release_tracker.md)
- [docs/SUBSCRIBE.md](docs/SUBSCRIBE.md)
- [scripts/SCRIPTS.md](scripts/SCRIPTS.md)
- [scripts/_vla_theory_classifier.py](scripts/_vla_theory_classifier.py)
- [scripts/fix-theory-root-files.py](scripts/fix-theory-root-files.py)

</details>



The Pulsar Automated Knowledge Pipeline is the core automation engine of the VLA-Handbook. It is a multi-stage system designed to ingest, filter, rate, and synthesize vast amounts of robotics research and industry signals into structured knowledge. Operating on a 24-hour cycle, it maintains the repository's "living" status by updating theoretical dissections, industry reports, and the release tracker.

## System Architecture and Data Flow

The pipeline is structured into three primary phases: **Collection (Prep)**, **Processing (Run)**, and **Finalization (Post)**. This modularity allows the system to handle diverse data sources while maintaining a consistent quality standard via LLM-based expert curation.

### Knowledge Ingestion Pipeline
The pipeline monitors 21 repositories and multiple RSS feeds to capture the latest developments in Vision-Language-Action (VLA) models and Embodied AI.

Title: Pulsar Knowledge Ingestion Flow
```mermaid
graph TD
    subgraph "Ingestion_Sources"
        RSS["vla-rss-collect.py"]
        GHA["gh-contents-upload.py"]
        SOC["prep-vla-social.py"]
    end

    subgraph "Pulsar_Engine_Phase_1_and_2"
        COLLECT["vla-rss-YYYY-MM-DD.json"]
        RATE["rate-vla-daily.py"]
        TWO_PHASE["run-vla-daily-two-phase.py"]
    end

    subgraph "Knowledge_Space"
        THEORY["theory/ (356+ files)"]
        REPORTS["reports/biweekly/"]
        CHANGELOG["CHANGELOG.md"]
    end

    RSS --> COLLECT
    COLLECT --> RATE
    RATE --> TWO_PHASE
    TWO_PHASE --> THEORY
    TWO_PHASE --> REPORTS
    GHA --> CHANGELOG
    SOC --> REPORTS
```
Sources: [scripts/SCRIPTS.md:20-37](), [CHANGELOG.md:1-36]()

## The Scoring and Classification System

A critical component of the pipeline is the **Paper Scoring System**, which categorizes incoming research based on its immediate utility and technical depth. This allows the handbook to prioritize high-signal content.

### Scoring Rubric
*   ⚡ **High Impact**: Fundamental breakthroughs or SOTA models (e.g., $\pi_0$, GR00T).
*   🔧 **Engineering/Tool**: Practical implementation guides or deployment optimizations.
*   📖 **Educational/Review**: Surveys or theoretical foundations.
*   ❌ **Filtered**: Irrelevant or low-quality papers that are automatically pruned.

### Automated Classification
The `_vla_theory_classifier.py` script uses a two-pass strategy to organize new dissections into one of the 10 thematic directories.

1.  **Pass 1 (Specific Rules)**: Matches against named models (e.g., `pi0`, `act`, `openvla`) or exact paper titles [scripts/_vla_theory_classifier.py:108-173]().
2.  **Pass 2 (Method Families)**: Uses a domain-expert taxonomy covering 15 families such as `diffusion_policy`, `flow_matching`, and `tactile` [scripts/_vla_theory_classifier.py:21-104]().

Sources: [scripts/_vla_theory_classifier.py:6-15](), [docs/SUBSCRIBE.md:32-38]()

## Core Pipeline Components

The pipeline is orchestrated via 33 cron jobs that trigger specific Python scripts located in the `scripts/` directory.

### Phase 1: Preparation and Ingestion
*   `vla-rss-collect.py`: Aggregates data from arXiv and specialized robotics feeds [scripts/SCRIPTS.md:23]().
*   `rate-vla-daily.py`: Acts as Phase 1.5, performing initial LLM-based filtering before the heavy runner phase [scripts/SCRIPTS.md:104-106]().
*   `prep-vla-theory.py`: Prepares candidates for deep-dive dissection [scripts/SCRIPTS.md:27]().

### Phase 2: The Two-Phase Runner
The `run-vla-daily-two-phase.py` script utilizes the `_vla_expert.py` module to call high-performance LLMs (recently upgraded to `qwen3.5-plus`) for synthesis [CHANGELOG.md:31-32]().
*   **Phase 2.5 Timeout**: Increased to 600s to accommodate extensive arXiv queries for up to 28 papers simultaneously [CHANGELOG.md:32]().

### Phase 3: Post-Processing and Maintenance
*   `post-vla-theory.py`: Finalizes the markdown structure and updates the internal cross-references [scripts/SCRIPTS.md:27]().
*   `fix-theory-root-files.py`: A daily maintenance script (run at 17:30) that moves stray files into subdirectories and updates article counts in `theory/README.md` [scripts/fix-theory-root-files.py:5-11]().

Sources: [scripts/SCRIPTS.md:5-17](), [scripts/fix-theory-root-files.py:36-40]()

## Social Intelligence and Industry Sensors

Beyond academic papers, Pulsar monitors "Social Intelligence" to capture industry shifts and community sentiment.

*   **Social Sensors**: The `search_terms_social` logic was recently updated to focus on controversial or "viral" robotics opinions rather than just release announcements [CHANGELOG.md:33]().
*   **Release Tracker**: The `deployment/release_tracker.md` file is a deterministic output of the `vla-release` pipeline, tracking version updates for tools like `MuJoCo`, `Genesis`, and `LeRobot` [deployment/release_tracker.md:1-17]().

Title: Pipeline Execution Timeline (Shanghai Time)
```mermaid
gantt
    title Pulsar Daily Cron Schedule
    dateFormat  HH:mm
    axisFormat  %H:%M

    section Collection
    AI Social Sensor :7:45, 15m
    AI Daily Pick :8:00, 10m
    VLA RSS Collect :9:05, 15m

    section Processing
    VLA SOTA Scan :9:50, 20m
    VLA Daily Rating :10:00, 30m
    Theory Dissection :11:00, 120m

    section Maintenance
    Calibration Check :11:00, 15m
    Theory Root Fixer :17:30, 10m
    Memory Janitor :23:00, 15m
```
Sources: [CHANGELOG.md:34-35](), [scripts/fix-theory-root-files.py:11](), [scripts/SCRIPTS.md:58-76]()

## Maintenance and System Health

The pipeline includes a "Watchdog" system (`daily-watchdog.py`) that performs 15 distinct health checks [scripts/SCRIPTS.md:65]().

*   **Self-Healing**: Includes lockfile management to prevent OOM (Out of Memory) errors and Phase 3 orphan recovery [CHANGELOG.md:30]().
*   **Memory Management**: `memory-janitor.py` ages out old records from JSON stores, while `memory-snapshot.py` creates daily backups in `snapshots/` [scripts/SCRIPTS.md:73-79]().
*   **Article Synchronization**: The `fix-theory-root-files.py` script ensures that the `theory/README.md` article counts remain accurate across the 10 sub-domains [scripts/fix-theory-root-files.py:153-173]().

Sources: [scripts/SCRIPTS.md:62-71](), [CHANGELOG.md:24-36]()

---

# Page: Method Family Trends and Research Signals

# Method Family Trends and Research Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [assets/method-family-trends.md](assets/method-family-trends.md)
- [assets/method-family-trends.svg](assets/method-family-trends.svg)
- [deployment/perception/README.md](deployment/perception/README.md)
- [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md](deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md)
- [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md](deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md)
- [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md](deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md)
- [product/figure_03_cost_generation_and_product_route.md](product/figure_03_cost_generation_and_product_route.md)

</details>



This page covers the technical implementation and analytical frameworks used to track the evolution of Vision-Language-Action (VLA) robotics. It details the 15 tracked method families, the automated visualization pipeline, and the adversarial research analyst skill used to evaluate the "momentum" of specific research directions.

## 1. Method Family Tracking System

The VLA-Handbook tracks 681+ papers categorized into 15 distinct method families [assets/method-family-trends.md:3-3](). This taxonomy allows researchers to identify which architectural patterns (e.g., Flow Matching vs. Diffusion) are gaining dominance and which application domains (e.g., Tactile, Dexterous Hands) are seeing increased activity.

### The 15 Tracked Families
| Family | Focus Area |
| :--- | :--- |
| `language grounding` | Mapping natural language instructions to visual features/actions. |
| `world model` | Predictive models of environment dynamics and video generation. |
| `flow matching` | Continuous-time generative modeling for action heads. |
| `diffusion policy` | Score-based generative modeling for robot trajectories. |
| `rl finetuning` | Post-training via PPO, ACP, or other RL objectives. |
| `tactile` | Integration of touch, vibration, and multi-spectral skin data. |
| `dexterous hand` | High-DOF manipulation and multi-finger coordination. |
| `cross embodiment` | Training models across heterogeneous robot hardware. |
| `sim to real` | Domain randomization and adaptation strategies. |
| `long horizon` | Task planning and reasoning over extended sequences. |
| `multi task` | General-purpose policies across diverse environments. |
| `mobile manipulation`| Navigation-coupled manipulation tasks. |
| `3d representation` | Point clouds, Gaussian Splatting, and geometric priors. |
| `instruction tuning` | Fine-tuning VLMs for robotics-specific command following. |
| `human robot` | Interaction, safety, and collaborative execution. |

Sources: [assets/method-family-trends.md:13-29]()

## 2. Visualization Pipeline

The trends are visualized through `assets/method-family-trends.svg`, which is updated daily by the Pulsar pipeline.

### Data Flow and Generation
The generation process follows a three-stage pipeline:
1.  **Ingestion**: The `vla-rss-collect` script gathers papers from 21 repositories and RSS feeds [1.2. Pulsar Automated Knowledge Pipeline]().
2.  **Classification**: Papers are tagged with method families based on keyword density and model architecture signatures.
3.  **Export**: The `scripts/export-method-family-viz.py` script calculates 7d, 14d, and 30d rolling averages to generate sparklines and status indicators [assets/method-family-trends.md:46-46]().

### Trend Indicators
The system calculates momentum using the ratio of the current window to the previous window:
*   **Accelerating (🟢 ▲)**: Growth ratio > 1.25.
*   **Stable (· · ◆)**: Growth ratio between 0.80 and 1.25.
*   **Declining (🔴 ▼)**: Growth ratio < 0.80.

Sources: [assets/method-family-trends.md:33-38](), [assets/method-family-trends.svg:11-28]()

## 3. Adversarial Research Analyst Skill

To evaluate the quality of research signals beyond raw paper counts, the system employs an "Adversarial Research Analyst" skill. This agentic workflow uses a **Bull/Bear/Arbiter** debate format to assess the viability of a research direction.

### The Belief Graph and Debate Logic
Instead of a single summary, the system constructs a belief graph where nodes represent research claims and edges represent supporting or contradicting evidence.

**Research Signal Evaluation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Paper["Research Paper / Signal"]
        Bull["Bull Case: High Momentum/Impact"]
        Bear["Bear Case: Overhyped/Impractical"]
    end

    subgraph "Code Entity Space (scripts/)"
        Analyzer["AdversarialResearchAnalyst"]
        BeliefGraph["BeliefGraph (memory/blog/archives/)"]
        Arbiter["Arbiter Skill (scripts/eval_signal.py)"]
    end

    Paper --> Analyzer
    Analyzer --> Bull
    Analyzer --> Bear
    Bull --> Arbiter
    Bear --> Arbiter
    Arbiter -->|Updates| BeliefGraph
    BeliefGraph -->|Triggers| Report["reports/biweekly/"]
```
Sources: [9.2. Evaluation Systems and Agent Architecture Design](), [8.2. VLA Social Intelligence Archive]()

## 4. Hardware and Perception Signals

Research signals are often tied to hardware breakthroughs. For example, the emergence of the `tactile` family trend is driven by specific sensors like **SuperTac** and **AFM**.

### Sensor Signal Mapping
| Sensor | Signal Type | Code/Data Entity |
| :--- | :--- | :--- |
| **SuperTac** | Multi-spectral (UV/VIS/NIR/MIR) | `deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md` |
| **AFM** | Laser-written strain | `deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md` |
| **PVDF-TrFE** | Self-powered vibration | `deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md` |

### Perception Engineering Data Flow
The transition from a "Research Signal" (Paper) to "Deployment Code" follows a strict validation checklist.

**Perception Validation Pipeline**
```mermaid
sequenceDiagram
    participant P as Paper (e.g. SuperTac)
    participant C as Checklist (deployment/perception/README.md)
    participant D as Deployment Code (openpi.serving.server)
    
    P->>C: 1. Extract Numbers (Spatial Res, Latency)
    Note over C: Checklist 4.1: Sync & Jitter
    C->>C: 2. Verify Mode Switching (Touch vs Vision)
    C->>D: 3. Implement Mode Protocol (USB 3.1 Gen 1)
    D->>D: 4. Calibrate (stats.json)
```
Sources: [deployment/perception/README.md:40-49](), [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:43-50]()

## 5. Cost and Product Signals

Research signals are also evaluated for their "Product-Market Fit" (PMF) using the **Cost Generation** framework, which tracks the evolution from CNC-machined prototypes to DFM (Design for Manufacturing) mass production.

### Cost Generation Metrics
The system tracks the transition of hardware signals (e.g., Figure 3) using the formula:
$$C_{unit}=C_{var}+\frac{NRE}{V}$$
Where:
*   **$C_{var}$**: Variable cost (materials, assembly) [product/figure_03_cost_generation_and_product_route.md:86-86]().
*   **$NRE$**: Non-Recurring Engineering (molds, automation) [product/figure_03_cost_generation_and_product_route.md:87-87]().
*   **$V$**: Volume (Run rate) [product/figure_03_cost_generation_and_product_route.md:88-88]().

### Quantitative Benchmarks for Hardware Readiness
| Metric | Threshold for "量产" (Mass Production) | Source |
| :--- | :--- | :--- |
| **Charge Power** | ~2 kW (Wireless/Inductive) | [product/figure_03_cost_generation_and_product_route.md:106-106]() |
| **Battery Cap** | 2.0 - 2.3 kWh | [product/figure_03_cost_generation_and_product_route.md:106-106]() |
| **Cycle Stability**| 1000 cycles at 25% strain | [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md:33-33]() |
| **Latency** | < 30ms (Strain Response) | [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md:32-32]() |

Sources: [product/figure_03_cost_generation_and_product_route.md:14-22](), [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md:28-34]()

---

# Page: VLA Theory: Core Architecture and Research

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

# Page: VLA Core Architectures (Central Keep)

# VLA Core Architectures (Central Keep)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cheat-sheet/timeline.md](cheat-sheet/timeline.md)
- [reports/2026-04-17-daily-digest.md](reports/2026-04-17-daily-digest.md)
- [reports/2026-04-17-pi07-paper-verified-report.html](reports/2026-04-17-pi07-paper-verified-report.html)
- [theory/deployment/blada_bridging_language_to_functional_dexterous_actions_with_dissection.md](theory/deployment/blada_bridging_language_to_functional_dexterous_actions_with_dissection.md)
- [theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md](theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md)
- [theory/frontier/commanding_humanoid_by_free_form_language_a_large_language_a_dissection.md](theory/frontier/commanding_humanoid_by_free_form_language_a_large_language_a_dissection.md)
- [theory/frontier/dejavu_towards_experience_feedback_learning_for_embodied_int_dissection.md](theory/frontier/dejavu_towards_experience_feedback_learning_for_embodied_int_dissection.md)
- [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion.md](theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion.md)
- [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md](theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md)
- [theory/frontier/youve_got_a_golden_ticket_improving_generative_robot_policie_dissection.md](theory/frontier/youve_got_a_golden_ticket_improving_generative_robot_policie_dissection.md)
- [theory/vla-core/2d_or_3d_who_governs_salience_in_vla_models_tri_stage_token_dissection.md](theory/vla-core/2d_or_3d_who_governs_salience_in_vla_models_tri_stage_token_dissection.md)
- [theory/vla-core/lingbot_vla_pragmatic_foundation_model_2026.md](theory/vla-core/lingbot_vla_pragmatic_foundation_model_2026.md)
- [theory/vla-core/open_source_vla_guide.md](theory/vla-core/open_source_vla_guide.md)
- [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md](theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md)
- [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md](theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md)
- [theory/vla-core/vla_arch.md](theory/vla-core/vla_arch.md)
- [theory/vla-core/vla_research_mainline.md](theory/vla-core/vla_research_mainline.md)

</details>



This page provides a technical deep dive into the foundational architectures of Vision-Language-Action (VLA) models. It covers the evolution from first-generation token-based models to modern flow-matching systems, the emergence of cross-embodiment foundation models, and the architectural shifts required to bridge high-level reasoning with high-frequency motor control.

## 1. Universal VLA Template

Most modern VLA models follow a modular backbone architecture designed to fuse multimodal inputs into executable robot commands. The architecture typically consists of a Vision Encoder (VLM backbone), a Language Encoder, and an Action Head.

### 1.1 Architectural Components
*   **Vision Encoder**: Extracts spatial and semantic features from image streams. Common choices include ViT, SigLIP, and DINOv2 [theory/vla-core/vla_arch.md:22-22]().
*   **Language Encoder**: Processes natural language instructions using LLM backbones like Gemma or Qwen [theory/vla-core/vla_arch.md:23-23]().
*   **Multimodal Fusion**: Integrates features via cross-attention or interleaving within a Transformer backbone ranging from 1B to 55B parameters [theory/vla-core/vla_arch.md:26-30]().
*   **Action Head**: Maps latent representations to physical actions using discrete tokens, diffusion processes, or flow matching [theory/vla-core/vla_arch.md:32-37]().

### 1.2 The Evolution of Action Generation
The performance bottleneck of VLAs has shifted from the VLM backbone to the design of the Action Head [theory/vla-core/vla_research_mainline.md:104-104]().

| Generation | Method | Representation | Characteristics |
| :--- | :--- | :--- | :--- |
| **Gen 1** | Tokenization | 256 discrete bins | Simple, but lacks precision for subtle movements [theory/vla-core/vla_research_mainline.md:112-112](). |
| **Gen 2** | Diffusion | DDPM denoising | High expressivity; slow inference (10-100 steps) [theory/vla-core/vla_research_mainline.md:113-113](). |
| **Gen 3** | Flow Matching | ODE velocity field | Optimal balance; high-frequency control (1-5 steps) [theory/vla-core/vla_research_mainline.md:114-114](). |

**Sources:** [theory/vla-core/vla_arch.md:16-62](), [theory/vla-core/vla_research_mainline.md:102-124]()

---

## 2. The π (Pi) Series: Physical Intelligence

The π series by Physical Intelligence (PI) represents the state-of-the-art in flow-based VLA models, focusing on generalist capabilities and RL-based self-improvement.

### 2.1 π0 to π0.6: Foundations and RL
*   **π0**: Introduced Flow Matching for robot control, proving it superior to diffusion for high-frequency tasks [theory/vla-core/vla_arch.md:167-167]().
*   **π0.6 / π\*0.6**: Introduced **RECAP** (Advantage Conditioned Policy), an offline RL post-training strategy that allows the model to learn from successful and failed experiences, doubling throughput [theory/vla-core/vla_arch.md:170-170]().

### 2.2 π0.7: Compositional Generalization
Released in April 2026, π0.7 marks a shift toward **Compositional Generalization**, where the model recombines learned skills to solve novel tasks (e.g., using an air fryer without specific training data) [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:53-62]().

#### π0.7 System Architecture
The model utilizes a "Brain-Cerebellum" split with a world model bypass:
*   **5B Main Model**: 4B Gemma 3 VLM + 860M Flow Matching Action Expert [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:146-150]().
*   **14B BAGEL World Model**: Generates multi-view subgoal images to condition the VLM [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:135-137]().
*   **Knowledge Insulation (KI)**: Isolates gradients between the VLM and Action Expert to prevent catastrophic forgetting of semantic knowledge during action fine-tuning [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:156-156]().

**Sources:** [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:1-182](), [theory/vla-core/vla_arch.md:159-175]()

---

## 3. Key Model Families

### 3.1 RT Series (Robotics Transformer)
*   **RT-1**: Modeled control as a token generation problem using EfficientNet and TokenLearner [theory/vla-core/vla_arch.md:74-82]().
*   **RT-2**: Established the VLA paradigm by co-fine-tuning a 55B PaLI-X model on internet VQA and robot data, enabling emergent semantic reasoning in actions [theory/vla-core/vla_arch.md:86-93]().

### 3.2 Open-Source SOTA: OpenVLA, RDT, and LingBot
*   **OpenVLA**: A 7B model (Llama 2 + SigLIP) that became the community standard for open-source research [theory/vla-core/vla_arch.md:118-124]().
*   **RDT (Robotics Diffusion Transformer)**: A 1B parameter Diffusion Transformer designed for bimanual manipulation [theory/vla-core/vla_arch.md:127-134]().
*   **LingBot-VLA**: A pragmatic 4B model pre-trained on **20,000 hours of real robot teleoperation data**. It features **Depth Distillation**, allowing the model to learn spatial awareness from depth cameras during training while requiring only RGB during deployment [theory/vla-core/lingbot_vla_pragmatic_foundation_model_2026.md:19-83]().

### 3.3 NVIDIA GR00T and Figure Helix
These models focus on humanoid platforms using dual-system architectures:
*   **GR00T-N1.6**: Separates System 2 (Slow, 2Hz semantic planning) from System 1 (Fast, 100Hz Diffusion Transformer for motor control) [theory/vla-core/vla_arch.md:178-186]().
*   **Helix 02**: A three-layer system (S2: 1Hz Goals, S1: 200Hz Whole-body joints, S0: 1kHz Torque control) that solves loco-manipulation coupling [theory/vla-core/vla_arch.md:190-200]().

**Sources:** [theory/vla-core/vla_arch.md:66-213](), [theory/vla-core/lingbot_vla_pragmatic_foundation_model_2026.md:1-208]()

---

## 4. Implementation and Data Flow

### 4.1 System Entity Relationship Diagram
The following diagram maps the logical components of a VLA system to their implementation counterparts in the codebase.

Title: VLA System Entity Map
```mermaid
graph LR
    subgraph "Natural Language Space"
        INST["Instruction: 'Pick up the red block'"]
        TASK["Task Description"]
    end

    subgraph "Code Entity Space (Central Keep)"
        BACKBONE["VLM_Backbone<br/>(Gemma-3 / Qwen-2.5-VL)"]
        VISION["Vision_Encoder<br/>(DINOv2 / SigLIP)"]
        A_HEAD["Action_Head<br/>(Flow_Matching / Diffusion)"]
        
        subgraph "PI Implementation"
            KI["Knowledge_Insulation_Layer"]
            RECAP["Recap_Offline_RL_Module"]
            BAGEL["BAGEL_World_Model"]
        end
        
        subgraph "LingBot Implementation"
            DEPTH_D["Depth_Distillation_Query_Tokens"]
            MOT["Mixture_of_Transformers"]
        end
    end

    INST --> BACKBONE
    VISION --> BACKBONE
    BACKBONE --> KI
    KI --> A_HEAD
    BAGEL -.->|Subgoal Image| BACKBONE
    DEPTH_D --> MOT
    MOT --> A_HEAD
```
**Sources:** [theory/vla-core/vla_arch.md:20-52](), [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:107-140](), [theory/vla-core/lingbot_vla_pragmatic_foundation_model_2026.md:52-70]()

### 4.2 Data Processing Pipeline
The transition from raw sensor data to robot torque involves several specialized compression and transformation steps.

Title: VLA Data Flow Pipeline
```mermaid
graph TD
    subgraph "Input Processing"
        RGB["RGB Camera Stream"] --> DINO["DINOv2 Encoder"]
        DEPTH["Depth Map (Train only)"] --> DISTILL["Depth Distillation Query"]
    end

    subgraph "Core Reasoning"
        DINO --> COMPRESS["Transformer_Compressor<br/>(StaMo 2-token compression)"]
        COMPRESS --> VLM["Transformer_Backbone<br/>(7B - 55B)"]
        DISTILL --> VLM
    end

    subgraph "Action Generation"
        VLM --> FM["Flow_Matching_Sampler"]
        FM --> CHUNK["Action_Chunking_Buffer<br/>(Temporal Ensemble)"]
        CHUNK --> TORQUE["Robot Joint Commands"]
    end
```
**Sources:** [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md:63-88](), [theory/vla-core/vla_arch.md:20-52](), [theory/vla-core/lingbot_vla_pragmatic_foundation_model_2026.md:52-70]()

---

## 5. Research Frontiers and Bottlenecks

### 5.1 The Mid-Level Reasoning Bottleneck
Sergey Levine identifies that while low-level motor control and high-level common sense are improving, the **mid-level reasoning** (task decomposition, error recovery, and scene understanding) remains the primary bottleneck [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md:84-88](). PI addresses this by using **Semantic Annotation** and **Chain-of-Thought (CoT)** for robots, where the model generates internal dialogue before executing actions [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md:92-95]().

### 5.2 Token vs. Continuous Action Representations
The "Compression Gap" debate continues:
*   **Discrete Tokens**: Easy to integrate into LLMs but lose high-frequency precision [theory/vla-core/vla_research_mainline.md:112-112]().
*   **FAST (DCT + BPE)**: Compresses actions in the frequency domain, adopted by π0.5 for pre-training [theory/vla-core/vla_arch.md:138-146]().
*   **StaMo**: Challenges the need for video data by learning "Robot Motion" as a state-difference between two 1024-dimensional tokens, proving that static images contain latent dynamics [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md:13-22]().

**Sources:** [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md:74-98](), [theory/vla-core/vla_research_mainline.md:102-124](), [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md:1-59]()

---

# Page: Diffusion Policies and Flow Matching (Flow River)

# Diffusion Policies and Flow Matching (Flow River)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [theory/block_wise_adaptive_caching_for_accelerating_diffusion_polic_dissection.md](theory/block_wise_adaptive_caching_for_accelerating_diffusion_polic_dissection.md)
- [theory/dssp_diffusion_state_space_policy_with_full_history_encoding_dissection.md](theory/dssp_diffusion_state_space_policy_with_full_history_encoding_dissection.md)
- [theory/foundation/preserving_foundational_capabilities_in_flow_matching_vlas_t_dissection.md](theory/foundation/preserving_foundational_capabilities_in_flow_matching_vlas_t_dissection.md)
- [theory/noise_space_attribution_and_control_of_chunk_boundary_artifa_dissection.md](theory/noise_space_attribution_and_control_of_chunk_boundary_artifa_dissection.md)

</details>



The "Flow River" section covers the mathematical and architectural transition in Vision-Language-Action (VLA) models from discrete token prediction to continuous action generation using Diffusion and Flow Matching. This domain addresses the limitations of early VLA models—such as action jitter and precision ceilings—by modeling action distributions as continuous vector fields or denoising processes [cheat-sheet/model_comparison.md:56-65]().

## 1. Mathematical Foundations

The evolution of action generation has moved through three distinct mathematical frameworks: Diffusion (SDE), Flow Matching (ODE), and FAST (DCT-based tokens).

### 1.1 Diffusion Policy (DDPM/DDIM)
Diffusion policies model action generation as a reverse denoising process.
*   **Forward Process (Noise Injection):** Adds Gaussian noise to a clean action $x_0$ over $T$ steps [cheat-sheet/formulas.md:35-37]().
*   **Reverse Process (Denoising):** A neural network $\epsilon_\theta$ learns to predict the noise added at each step [cheat-sheet/formulas.md:39-45]().
*   **Characteristics:** Strong multi-modal modeling but slow inference due to iterative sampling (typically 50-100 steps) [cheat-sheet/formulas.md:74-79]().

### 1.2 Flow Matching (CFM)
Flow Matching, utilized in the **$\pi$ series** (e.g., $\pi_0$, $\pi_{0.5}$), learns a deterministic velocity field $v_t(x)$ that transforms noise $x_1$ into data $x_0$ [cheat-sheet/formulas.md:51-57]().
*   **Conditional Flow Matching (CFM) Loss:** The network is trained to predict the velocity vector $(x_1 - x_0)$ [cheat-sheet/formulas.md:59-65]().
*   **Euler Integration:** Inference is performed by integrating the velocity field, requiring significantly fewer steps (4-10) than Diffusion [cheat-sheet/formulas.md:66-70]().

### 1.3 Comparison of Action Generation Heads
| Feature | Diffusion (DDPM) | Flow Matching (ODE) | Discrete Tokens |
| :--- | :--- | :--- | :--- |
| **Math** | SDE (Stochastic) | ODE (Deterministic) | Classification |
| **Inference** | Slow (Multi-step) | Fast (4-10 steps) | Fast (Single-step) |
| **Precision** | High | High | Low (Binning artifacts) |
| **RL Difficulty** | Moderate (DPPO) | High (Distributional) | Easy (PPO) |

Sources: [cheat-sheet/formulas.md:33-80](), [cheat-sheet/model_comparison.md:56-65](), [cheat-sheet/model_comparison.md:120-128]()

## 2. System Architecture and Implementation

The transition from "Natural Language Space" (instructions) to "Code Entity Space" (action execution) involves several specialized modules for history encoding and denoising.

### 2.1 Action Generation Pipeline
The following diagram illustrates the flow from multi-modal input to high-frequency action execution.

**VLA Action Generation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Instruction["Language Instruction"]
        Obs["Multi-modal Observation (o_t)"]
    end

    subgraph "Core Architecture (Flow/Diffusion)"
        E_obs["E_obs (Observation Encoder)"]
        History["History Encoder (Mamba/SSM)"]
        De-noiser["Action Head (f_θ)"]
    end

    subgraph "Execution"
        ODE["Euler Integration / ODE Solver"]
        Chunk["Action Chunking [a_t...a_t+H]"]
        Robot["Robot Hardware"]
    end

    Instruction --> E_obs
    Obs --> E_obs
    E_obs --> History
    History -->|"c_t (Context Token)"| De-noiser
    De-noiser -->|"v_t (Velocity Field)"| ODE
    ODE --> Chunk
    Chunk --> Robot
```
Sources: [theory/dssp_diffusion_state_space_policy_with_full_history_encoding_dissection.md:68-105](), [theory/block_wise_adaptive_caching_for_accelerating_diffusion_polic_dissection.md:66-112]()

### 2.2 FAST Tokenization (DCT + BPE)
Models like **$\pi_0$-FAST** bridge the gap between continuous and discrete by using Frequency-domain Action Sequence Tokenization (FAST).
*   **DCT:** Discrete Cosine Transform compresses action sequences into frequency coefficients [cheat-sheet/model_comparison.md:64]().
*   **BPE:** Byte Pair Encoding is then applied to these coefficients to create discrete tokens that retain continuous structural information [question-bank/questions.md:Category A]().

## 3. Optimization and Deployment

### 3.1 Inference Acceleration: BAC and SnapFlow
Inference speed is the primary bottleneck for Diffusion-based policies.
*   **Block-wise Adaptive Caching (BAC):** A training-free mechanism that caches intermediate Transformer block features. It uses a **Bubbling Union Algorithm (BUA)** to prevent error propagation in Feed-Forward Networks (FFN) [theory/block_wise_adaptive_caching_for_accelerating_diffusion_polic_dissection.md:47-62]().
*   **SnapFlow:** A one-step distillation method that reduces Flow Matching inference to a single step, achieving up to 9.6× speedup [deployment/vla_model_edge_deployment.md:3.2]().

### 3.2 Conservative SFT (ConSFT)
When fine-tuning Flow Matching models, "catastrophic forgetting" of foundational capabilities is common. **ConSFT** mitigates this by weighting the SFT loss with a confidence signal $\omega = \exp(-L_{SFT}/\tau)$ [theory/foundation/preserving_foundational_capabilities_in_flow_matching_vlas_t_dissection.md:112-126]().

**ConSFT Optimization Logic**
```mermaid
graph LR
    subgraph "Training Step"
        Data["(s, a) Samples"]
        Model["v_θ (VLA Model)"]
        LossCalc["L_SFT (Loss Calculation)"]
        Weight["ω = exp(-L_SFT/τ)"]
        Backprop["∇_θ Modulated Loss"]
    end

    Data --> Model
    Model --> LossCalc
    LossCalc --> Weight
    Weight -->|"Confidence Weighting"| Backprop
    Backprop -->|"Update θ"| Model
```
Sources: [theory/foundation/preserving_foundational_capabilities_in_flow_matching_vlas_t_dissection.md:68-105](), [theory/foundation/preserving_foundational_capabilities_in_flow_matching_vlas_t_dissection.md:112-116]()

## 4. Key Implementation Details

### 4.1 Action Representation and Normalization
*   **6D Continuous Rotation:** VLA models prefer 6D rotation representations (Gram-Schmidt) over Quaternions or Euler angles to avoid discontinuities and gimbal lock [cheat-sheet/formulas.md:101-106]().
*   **Percentile Normalization:** Models like the $\pi$ series use 1st/99th percentile normalization rather than Min-Max to handle outlier trajectories [cheat-sheet/formulas.md:162-169]().

### 4.2 Chunk-Boundary Artifacts
Continuous generation often suffers from "jitter" at the boundaries of action chunks.
*   **Noise-Space Attribution:** Research shows that boundary artifacts are not random but are mechanism variables in the noise space $z$ [theory/noise_space_attribution_and_control_of_chunk_boundary_artifa_dissection.md:13-20]().
*   **Control:** By steering the latent noise $z$ along specific directions, practitioners can modulate the intensity of boundary jerks [theory/noise_space_attribution_and_control_of_chunk_boundary_artifa_dissection.md:94-96]().

### 4.3 History Encoding with Mamba (DSSP)
To solve "visual confusion" in long-horizon tasks (where current observations look identical but represent different stages), models like **DSSP** use Mamba (SSM) to encode full history into a compact context token $c_t$ [theory/dssp_diffusion_state_space_policy_with_full_history_encoding_dissection.md:21-38]().

Sources: [cheat-sheet/formulas.md:101-118](), [theory/noise_space_attribution_and_control_of_chunk_boundary_artifa_dissection.md:78-83](), [theory/dssp_diffusion_state_space_policy_with_full_history_encoding_dissection.md:116-119]()

---

# Page: World Models and Simulation (World Realm)

# World Models and Simulation (World Realm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md](theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md)
- [theory/sweet_sparse_world_modeling_with_image_editing_for_embodied_dissection.md](theory/sweet_sparse_world_modeling_with_image_editing_for_embodied_dissection.md)
- [theory/world-model/goal_vla_image_generative_vlms_as_object_centric_world_model_dissection.md](theory/world-model/goal_vla_image_generative_vlms_as_object_centric_world_model_dissection.md)
- [theory/world-model/lda_1b_dissection.md](theory/world-model/lda_1b_dissection.md)
- [theory/world-model/lyra2_dissection.md](theory/world-model/lyra2_dissection.md)
- [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md](theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md)

</details>



The **World Realm** focuses on the development of predictive models that simulate environment dynamics, future states, and physical interactions. Unlike standard VLA policies that map observations directly to actions, World Models (WM) internalize "how the world works," enabling robots to imagine future outcomes, perform long-horizon planning, and learn from diverse, unlabeled data.

## 1. World Model Architectures and Latent Spaces

Modern world models have transitioned from pixel-level prediction to latent-space dynamics. A critical architectural shift is the use of semantic latent spaces (like DINO) over reconstruction-heavy spaces (like VAE) to focus on task-relevant dynamics rather than background noise.

### 1.1 LDA-1B: Scaling via Universal Data Ingestion
The **LDA-1B** model unifies policy, forward dynamics, inverse dynamics, and visual forecasting within the **DINO latent space** [theory/world-model/lda_1b_dissection.md:6-8](). By using semantic features rather than pixels, the model avoids wasting capacity on lighting and textures, achieving a 55.4% success rate on RoboCasa compared to 20% for VAE-based models [theory/world-model/lda_1b_dissection.md:6-11]().

### 1.2 CoWorld-VLA: Multi-Expert Latent CoT
**CoWorld-VLA** decomposes world knowledge into four specialized "expert tokens": **Semantic Interaction** (via JEPA), **Geometric Structure** (via VGGT), **Dynamic Evolution** (via Wan video models), and **Ego-Trajectory** [theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md:55-59](). These tokens serve as a "Latent Chain-of-Thought" (CoT) that conditions a diffusion planner for autonomous driving [theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md:21-22]().

### 1.3 World-Action Model (WAM) Data Flow
The following diagram illustrates the unification of heterogeneous data sources into a single World-Action Model (WAM) using the **MM-DiT** backbone and task-specific registers.

**Figure 1: LDA-1B Multi-Task Information Flow**
```mermaid
graph TD
    subgraph Data_Ingestion ["Universal Data Ingestion"]
        A["Real Robot Demos"] --> D["Unified Action Space"]
        B["Human Videos (MANO)"] --> D
        C["Simulation Data"] --> D
    end

    subgraph Feature_Extraction ["Latent Space Mapping"]
        IMG["Multi-view RGB"] -- "DINO (Frozen)" --> V_TOK["Visual Tokens"]
        TXT["Instruction"] -- "Qwen3-VL (Frozen)" --> L_TOK["Language Tokens"]
    end

    subgraph Backbone ["MM-DiT (1B Params)"]
        D -- "Action Encoder" --> A_TOK["Action Tokens"]
        V_TOK --> MM_DIT["Multi-Modal Diffusion Transformer"]
        A_TOK --> MM_DIT
        L_TOK -- "Cross-Attention" --> MM_DIT
    end

    subgraph Task_Heads ["Task-Specific Output (AdaLN)"]
        MM_DIT -- "task_embed: policy" --> P_OUT["Action Prediction"]
        MM_DIT -- "task_embed: forward_dyn" --> F_OUT["Next State Latent"]
        MM_DIT -- "task_embed: inverse_dyn" --> I_OUT["Action from States"]
        MM_DIT -- "task_embed: forecasting" --> V_OUT["Future Video Latent"]
    end
```
**Sources:** [theory/world-model/lda_1b_dissection.md:73-111](), [theory/world-model/lda_1b_dissection.md:144-152]()

---

## 2. Video Generation and Image Editing for Robotics

Generative models are increasingly used as "Visual Planners" to generate subgoals or future video trajectories that a low-level policy then executes.

### 2.1 Lyra 2.0: Explorable 3D Worlds
**Lyra 2.0** addresses "spatial forgetting" and "temporal drifting" in long-trajectory video generation by maintaining a **3D Cache** of depth maps and camera poses [theory/world-model/lyra2_dissection.md:6-11](). Instead of relying on model memory, it uses **geometric routing** to warp historical frames back into the current view, allowing robots to "revisit" generated rooms consistently [theory/world-model/lyra2_dissection.md:64-69]().

### 2.2 SWEET: Sparse World Modeling
**SWEET** argues that dense video generation is often unnecessary and inefficient. It uses an image editing model (**FLUX-Kontext**) to predict sparse keyframes (e.g., "approach," "grasp," "lift") [theory/sweet_sparse_world_modeling_with_image_editing_for_embodied_dissection.md:20-21](). This approach is **40x faster** than video generation (10s vs 400s) and provides higher visual fidelity for action conditioning [theory/sweet_sparse_world_modeling_with_image_editing_for_embodied_dissection.md:49-52]().

### 2.3 Goal-VLA: Object-Centric World Models
**Goal-VLA** uses image-generative VLMs to visualize the "task-complete" state. It extracts 3D object poses (Rotation $R$, Translation $t$) from the generated image to guide a motion planner [theory/world-model/goal_vla_image_generative_vlms_as_object_centric_world_model_dissection.md:29-31](). This decouples high-level semantic reasoning from low-level execution, enabling zero-shot manipulation [theory/world-model/goal_vla_image_generative_vlms_as_object_centric_world_model_dissection.md:71-77]().

---

## 3. Efficient Inference and Memory Management

As world models generate long video sequences, managing the **KV Cache** becomes a primary engineering bottleneck.

### 3.1 WorldKV: Retrieval and Compression
**WorldKV** introduces a training-free framework to handle massive KV Caches in video world models [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:7-8](). It employs two main strategies:
1.  **World Retrieval**: Stores evicted chunks on CPU/GPU and retrieves the top-k most relevant chunks based on camera/action similarity [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:53-57]().
2.  **World Compression**: Prunes redundant tokens by calculating **Key-Key Cosine Similarity** against an anchor frame, achieving a 2x storage efficiency [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:60-63]().

**Figure 2: WorldKV Inference Architecture**
```mermaid
graph LR
    subgraph Generation ["Autoregressive Generation"]
        BACK["DiT Backbone"] --> KV_GEN["KV Cache Generation"]
    end

    subgraph Management ["WorldKV Cache Management"]
        KV_GEN -- "New Chunk" --> COMP["World Compression (Key-Key Similarity)"]
        COMP -- "Compressed KV" --> POOL["Storage Pool (GPU/CPU)"]
        
        POSE["Current Camera Pose"] --> RET["World Retrieval (Top-K)"]
        POOL --> RET
    end

    subgraph Attention ["Sliding Window Attention"]
        RET -- "Historical Chunks" --> WIN["Attention Window"]
        SINK["Sink Frames"] --> WIN
        RECENT["Recent Frames"] --> WIN
    end
```
**Sources:** [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:69-101](), [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:107-110]()

---

## 4. Key Implementation Details

### Mathematical Objectives
| Model | Core Objective | Key Formula |
| :--- | :--- | :--- |
| **LDA-1B** | Flow Matching | $L = \|v_\theta - (\epsilon - x)\|^2$ [theory/world-model/lda_1b_dissection.md:129-132]() |
| **CoWorld** | Diffusion Fusion | $A = \sum \alpha_e \cdot \hat{A}_e$ (Softmax expert fusion) [theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md:140-142]() |
| **Goal-VLA** | Spatial Grounding | $s_2 \cdot P' = R \cdot P + t$ (Umeyama Alignment) [theory/world-model/goal_vla_image_generative_vlms_as_object_centric_world_model_dissection.md:171-172]() |
| **WorldKV** | Cache Pruning | $s_j = \frac{1}{T} \sum k_j \cdot k_{anchor}$ [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:108-109]() |

### Evaluation and Benchmarks
The efficacy of world models is measured through long-horizon consistency and grounding accuracy:
*   **MIND / WorldEval**: General benchmarks for world model reasoning and physical common sense [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:7-8]().
*   **NAVSIM v1**: Used by CoWorld-VLA to evaluate open-loop driving trajectories (PDMS score) [theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md:13]().
*   **RoboCasa-GR1**: Benchmark for household manipulation tasks [theory/world-model/lda_1b_dissection.md:6]().

**Sources:** [theory/world-model/lda_1b_dissection.md:6-12](), [theory/coworld_vla_thinking_in_a_multi_expert_world_model_for_auton_dissection.md:13-142](), [theory/worldkv_efficient_world_memory_with_world_retrieval_and_comp_dissection.md:7-110](), [theory/sweet_sparse_world_modeling_with_image_editing_for_embodied_dissection.md:49-133]()

---

# Page: Reinforcement Learning for VLA (Training Arena)

# Reinforcement Learning for VLA (Training Arena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [theory/d_vla_a_high_concurrency_distributed_asynchronous_reinforcem_dissection.md](theory/d_vla_a_high_concurrency_distributed_asynchronous_reinforcem_dissection.md)
- [theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md](theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md)
- [theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md](theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md)
- [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md](theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md)
- [theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md](theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md)

</details>



The **Training Arena** (`theory/rl/`) focuses on the transition of Vision-Language-Action (VLA) models from supervised fine-tuning (SFT) to autonomous improvement via Reinforcement Learning (RL). This section covers post-training strategies, distributed asynchronous frameworks for high-concurrency training, and methods for leveraging foundation model priors to solve the reward engineering and sample efficiency bottlenecks.

## 1. RL with Foundation Priors (RLFP)

The core challenge in VLA RL is the sparsity of rewards and the high cost of exploration. The **Reinforcement Learning with Foundation Priors (RLFP)** framework addresses this by decomposing "common sense" from foundation models into three distinct signals: policy priors, value priors, and success rewards.

### 1.1 Foundation-Guided Actor-Critic (FAC)
Instead of treating foundation models as black-box policies, FAC injects them into the Actor-Critic loop as structured priors [theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md:45-51]().

| Component | Role | Source Example |
| :--- | :--- | :--- |
| **Policy Prior ($M_\pi$)** | Provides a "warm start" distribution to guide exploration. | Code-as-Policy / UniPi |
| **Value Prior ($M_V$)** | Used for reward shaping to provide dense signals. | VIP (Vision-Language Pre-training) |
| **Success Reward ($M_R$)** | Provides binary (0/1) feedback for the success buffer. | GPT-4V / Rule-based detectors |

### 1.2 Mathematical Formulation
The total loss for the Actor $\pi_\phi$ is a combination of standard policy gradients and regularization against the foundation priors [theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md:91-106]():

$$L_{total}(\phi) = L_{PG}(\phi) + \alpha \cdot KL(\pi_\phi || \mathcal{N}(M_\pi, \sigma^2)) + \beta \cdot KL(\pi_\phi || \mathcal{N}(a_{succ}, \sigma^2))$$

Where:
*   **$L_{PG}$**: Policy gradient using the shaped reward $r_t = M_R + \gamma M_V(s_{t+1}) - M_V(s_t)$ [theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md:118-120]().
*   **$KL(\pi_\phi || \mathcal{N}(M_\pi))$**: Regularization to prevent the policy from deviating too far from the prior.
*   **$KL(\pi_\phi || \mathcal{N}(a_{succ}))$**: Imitation loss from a "success buffer" populated by trajectories where $M_R=1$.

**Sources:**
* [theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md:43-122]()

---

## 2. Cross-Paradigm Post-Training (CrossVLA)

VLA models typically fall into two architectural camps: **Discrete Autoregressive (AR)** (e.g., OpenVLA) and **Continuous Flow Matching** (e.g., $\pi_0$). **CrossVLA** provides a unified interface for post-training these disparate architectures using Direct Preference Optimization (DPO).

### 2.1 Unified VLA Interface
The framework defines a `VLABase` protocol that abstracts architecture-specific logic into common methods [theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md:53-62]().

### 2.2 Surrogate Log-Probability for Flow Matching
Since Flow Matching models do not have a closed-form log-probability (requiring expensive ODE integration), CrossVLA uses the **MSE of the predicted velocity field** as a surrogate [theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md:66-67]():

$$\tilde{\log p}_\theta(x_1 | obs) = -\frac{1}{T_{eval}} \sum_{t \in \{0.125, ...\}} \|v_\theta(x_t, t, obs) - v_{target}\|^2$$

This allows standard DPO losses to be applied to continuous action-space models by treating lower MSE as higher likelihood [theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md:133-134]().

**Sources:**
* [theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md:42-146]()

---

## 3. Distributed Infrastructure (D-VLA)

Scaling VLA RL requires overcoming the resource contention between physical simulation (e.g., ManiSkill/PhysX) and deep learning gradients. **D-VLA** introduces a "Plane Decoupling" architecture to maximize GPU throughput.

### 3.1 Plane Decoupling and Async Pipeline
D-VLA separates high-frequency data collection from low-frequency control signals [theory/d_vla_a_high_concurrency_distributed_asynchronous_reinforcem_dissection.md:51-54]().

**VLA Training Plane Architecture**
```mermaid
graph TD
    subgraph "Data Plane (High Frequency - NCCL)"
        direction LR
        Env["PhysX Simulation"] -- "Zero-Copy" --> Rollout["Rollout Worker"]
        Rollout -- "Trajectory Data" --> Actor["Actor (Training)"]
    end

    subgraph "Control Plane (Low Frequency - Gloo)"
        direction TB
        Actor -- "New Weights" --> WeightDist["Weight Distribution"]
        WeightDist -- "Broadcast" --> Rollout
    end

    subgraph "Actor Internals"
        Grad["GRPO Gradient Calc"] --> FSDP["FSDP Weight Update"]
    end

    Actor --> Grad
```

### 3.2 Four-Thread Swimlane
D-VLA utilizes four asynchronous threads to overlap computation and communication [theory/d_vla_a_high_concurrency_distributed_asynchronous_reinforcem_dissection.md:57-63]():
1.  **Sampling Thread**: Collects trajectories from the environment.
2.  **Weight Reception Thread**: Asynchronously pulls updated weights from the Control Plane.
3.  **Gradient Training Thread**: Executes GRPO (Group Relative Policy Optimization) on the Actor GPU.
4.  **Weight Distribution Thread**: Broadcasts updated weights back to Rollout workers.

**Sources:**
* [theory/d_vla_a_high_concurrency_distributed_asynchronous_reinforcem_dissection.md:44-91]()

---

## 4. Training Efficiency: Probabilistic Chunk Masking (PCM)

In GRPO-based VLA RL, gradient computation can consume up to 78% of wall-clock time [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md:7](). **Probabilistic Chunk Masking (PCM)** optimizes this by only calculating gradients for the "divergent" parts of a trajectory.

### 4.1 The Divergence Principle
PCM identifies "phases" in a trajectory (e.g., pre-grasp, active-grip) using gripper state $g_f$ [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md:49](). It calculates a surrogate signal $C_c$ representing the variance between successful and failed actions in that phase:

$$C_c = \|E[a|success, phase=c] - E[a|failure, phase=c]\|$$

### 4.2 Resource Allocation
By allocating a fixed budget (e.g., $B=12$ chunks) based on $C_c$, the system focuses gradient updates on the segments where the policy is actually learning to distinguish success from failure [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md:98-101](). This results in a **2.38x wall-clock speedup** and **60% reduction in activation memory** [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md:13]().

**Sources:**
* [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md:45-138]()

---

## 5. Offline Semantic Guidance (VLA-AD)

For efficient deployment, large VLA teachers (7B+) can be distilled into lightweight students (158M). **VLA-AD** uses a VLM (e.g., Qwen2.5-VL) as an offline "Semantic Tutor" [theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md:7]().

### 5.1 Dual-Path Training
The student is trained using two simultaneous paths to ensure it doesn't become overly dependent on text descriptions [theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md:55-60]():

1.  **Full Path ($L_{full}$)**: Input = (Image + Instruction + VLM Semantic Description).
2.  **Image Path ($L_{img}$)**: Input = (Image + Instruction).

$$L_{total} = L_{full} + \alpha \cdot L_{img}$$

### 5.2 Phase Anchoring
A rule-based **Phase Classifier** categorizes frames into 9 semantic categories (e.g., `approaching`, `placing`, `regrasping`) [theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md:63-65](). These labels anchor the VLM's descriptions, providing a stable semantic target for the student model to internalize.

**Sources:**
* [theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md:40-145]()

---

## 6. Summary of RL Components and Code Entities

The following diagram bridges the theoretical RL strategies to the specific system entities and functions described in the documentation.

**RL System Entity Mapping**
```mermaid
graph TD
    subgraph "Training Arena Logic"
        RLFP["RLFP Framework"] -- "uses" --> FAC["Foundation-guided Actor-Critic"]
        PCM["PCM Optimizer"] -- "applies" --> Neyman["Neyman Allocation (b_c*)"]
        VLA_AD["VLA-AD Distiller"] -- "implements" --> DualPath["Dual-Path Loss (L_total)"]
    end

    subgraph "Code & Implementation Entities"
        FAC -- "calls" --> M_V["Value Prior (VIP Model)"]
        FAC -- "calls" --> M_R["Success Reward (GPT-4V)"]
        PCM -- "monitors" --> G_F["Gripper Fraction (gf)"]
        CrossVLA -- "defines" --> VLABase["VLABase Protocol"]
        CrossVLA -- "uses" --> Surrogate["Surrogate MSE Log-Prob"]
        DVLA["D-VLA Framework"] -- "manages" --> Swimlane["Four-Thread Swimlane"]
    end

    subgraph "Distributed Backend"
        Swimlane -- "Transport" --> NCCL["NCCL (Data Plane)"]
        Swimlane -- "Transport" --> Gloo["Gloo (Control Plane)"]
    end
```

**Sources:**
* [theory/foundation/reinforcement_learning_with_foundation_priors_let_the_embodi_dissection.md:45-62]()
* [theory/foundation/crossvla_cross_paradigm_post_training_and_inference_optimiza_dissection.md:53-62]()
* [theory/d_vla_a_high_concurrency_distributed_asynchronous_reinforcem_dissection.md:57-63]()
* [theory/learn_where_outcomes_diverge_efficient_vla_rl_via_probabilis_dissection.md:49-52]()
* [theory/offline_semantic_guidance_for_efficient_vision_language_acti_dissection.md:122-130]()

---

# Page: Planning, Reasoning, and Safety (Strategy Hall)

# Planning, Reasoning, and Safety (Strategy Hall)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [theory/behavioral_mode_discovery_for_fine_tuning_multimodal_generat_dissection.md](theory/behavioral_mode_discovery_for_fine_tuning_multimodal_generat_dissection.md)
- [theory/clare_continual_learning_for_vision_language_action_models_v_dissection.md](theory/clare_continual_learning_for_vision_language_action_models_v_dissection.md)
- [theory/from_imagined_futures_to_executable_actions_mixture_of_laten_dissection.md](theory/from_imagined_futures_to_executable_actions_mixture_of_laten_dissection.md)
- [theory/planning/ram_dissection.md](theory/planning/ram_dissection.md)
- [theory/priorvla_prior_preserving_adaptation_for_vision_language_act_dissection.md](theory/priorvla_prior_preserving_adaptation_for_vision_language_act_dissection.md)
- [theory/towards_long_lived_robots_continual_learning_vla_models_via_dissection.md](theory/towards_long_lived_robots_continual_learning_vla_models_via_dissection.md)

</details>



The **Strategy Hall** covers the high-level cognitive layer of Vision-Language-Action (VLA) models. This domain encompasses how robots decompose complex instructions into executable plans, reason about spatial relationships using external knowledge, maintain safety in hazardous environments, and continuously learn new skills without forgetting old ones.

## 1. Retrieval-Augmented Manipulation (RAM)

RAM addresses the "semantic-spatial gap" in VLMs—where a model can explain a task in text but lacks the precise 3D knowledge of object parts (e.g., handle locations, functional planes). Instead of fine-tuning the VLM on 3D data, RAM uses a **Retrieval-Augmented** approach by maintaining an external library of category-level 3D templates.

### 1.1 Architecture Components
As detailed in `theory/planning/ram_dissection.md`, the system is divided into three primary modules:

| Module | Name | Input | Output | Training Status |
| :--- | :--- | :--- | :--- | :--- |
| **M1** | Knowledge Engine | 11+ Category Templates | Standard Poses, Grasp Points, Functional Planes | Manual Annotation |
| **M2** | 3D Visual Grounding | RGB-D + Point Cloud | Template-to-Instance alignment | Synthetic Training |
| **M3** | RA Task Planner | Grounding Info + Instruction | Fine-grained Action Constraints | Frozen VLM (GPT/Gemini) |

### 1.2 Data Flow and Implementation
The implementation follows a 4-step pipeline bridging high-level reasoning with physical execution [theory/planning/ram_dissection.md:123-131]().

**RAM System Implementation Map**
```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["step1_grounding.py"]
        S2["step2_ram.py"]
        S3["step3_planning.py"]
        S4["step4_conducting.py"]
    end

    subgraph "Natural Language / Theory Space"
        D1["Object Detection (GroundingDINO/SAM2)"]
        D2["3D Pose & Grasp Estimation (RAM Core)"]
        D3["VLM Reasoning (GPT-4o/Claude)"]
        D4["Trajectory Optimization & Execution"]
    end

    S1 --> D1
    S2 --> D2
    S3 --> D3
    S4 --> D4

    D1 --> S2
    D2 --> S3
    D3 --> S4
```
Sources: [theory/planning/ram_dissection.md:49-131]()

## 2. Continual Learning and Adaptation

A critical challenge for "long-lived" robots is learning new tasks without catastrophic forgetting. Two primary strategies are documented: **CLARE** (architectural expansion) and **LifeLong-RFT** (reinforcement fine-tuning).

### 2.1 CLARE: Autonomous Adapter Routing
CLARE uses a modular approach where the base VLA remains frozen, and task-specific **Adapters** are dynamically added [theory/clare_continual_learning_for_vision_language_action_models_v_dissection.md:35-41]().

*   **Discriminator ($D_j^l$):** An autoencoder that calculates reconstruction error $e_j^l(x^l)$. The adapter with the minimum error is activated [theory/clare_continual_learning_for_vision_language_action_models_v_dissection.md:105-106]().
*   **Routing Mechanism:** Enables zero-forgetting by ensuring that new tasks do not overwrite the weights used for old tasks.

### 2.2 LifeLong-RFT: Reinforcement Fine-Tuning
Unlike standard Supervised Fine-Tuning (SFT), LifeLong-RFT uses **Group Relative Policy Optimization (GRPO)** to improve VLA performance using expert demonstrations as "reference answers" without requiring environment interaction [theory/towards_long_lived_robots_continual_learning_vla_models_via_dissection.md:19-21]().

**Reward Composition for RFT:**
The total reward $r$ is a weighted sum of three components [theory/towards_long_lived_robots_continual_learning_vla_models_via_dissection.md:59-63]():
1.  **QACR (Quantized Action Consistency):** Token-level matching with ground truth.
2.  **CTAR (Continuous Trajectory Alignment):** L1 distance decay between predicted and expert poses.
3.  **FCR (Format Compliance):** Binary check for tokenizer-specific output formats.

Sources: [theory/clare_continual_learning_for_vision_language_action_models_v_dissection.md:31-106](), [theory/towards_long_lived_robots_continual_learning_vla_models_via_dissection.md:47-63]()

## 3. World Models and Imagined Futures

Reasoning in VLA is increasingly moving toward "imagining" the outcome before acting. **MoLA** (Mixture of Latent Actions) bridges the gap between video generation (imagination) and executable control.

### 3.1 MoLA: Bridging Imagination and Action
MoLA employs a **Mixture of Inverse Dynamics Models (MoIDM)** to translate predicted future video frames into latent action tokens [theory/from_imagined_futures_to_executable_actions_mixture_of_laten_dissection.md:7-14]().

**MoLA Architecture Flow**
```mermaid
graph TD
    Input["Current Observation + Instruction"] --> SVD["SVD (Frozen Video Gen)"]
    SVD --> FutureFrames["Predicted Future Frames"]
    
    subgraph "MoIDM (Inverse Dynamics)"
        FutureFrames --> SemIDM["Semantic IDM (SAM2)"]
        FutureFrames --> DepthIDM["Depth IDM (DepthV2)"]
        FutureFrames --> FlowIDM["Flow IDM (CoT3)"]
    end
    
    SemIDM --> Z["Latent Action Tokens (z)"]
    DepthIDM --> Z
    FlowIDM --> Z
    
    Z --> DiT["Diffusion Transformer (Action Head)"]
    DiT --> Action["Continuous Action Sequence"]
```
Sources: [theory/from_imagined_futures_to_executable_actions_mixture_of_laten_dissection.md:36-93]()

## 4. Safety and Robustness

Ensuring safety requires the model to reason about hazards and maintain behavioral diversity during reinforcement learning.

### 4.1 Behavioral Mode Discovery (BMD)
When fine-tuning generative policies (like Diffusion or Flow-based VLA), models often suffer from "mode collapse," where they only learn one "optimal" way to perform a task. BMD prevents this by discovering latent behavior modes $z$ and using **Mutual Information $I(Z;S)$** as an intrinsic reward [theory/behavioral_mode_discovery_for_fine_tuning_multimodal_generat_dissection.md:7-14]().

### 4.2 PriorVLA: Preserving Pre-trained Priors
PriorVLA prevents catastrophic forgetting during downstream adaptation by freezing a **Prior Expert (PE)** and training a parallel **Adaptation Expert (AE)** [theory/priorvla_prior_preserving_adaptation_for_vision_language_act_dissection.md:52-57](). 

The interaction is governed by three query types [theory/priorvla_prior_preserving_adaptation_for_vision_language_act_dissection.md:59-66]():
*   **Scene Queries (SQ):** Extract task-relevant scene priors from the VLM.
*   **Motor Queries (MQ):** Extract motion priors from the frozen Prior Expert.
*   **Action Queries (AQ):** Integrate SQ and MQ to guide the Adaptation Expert's action generation.

Sources: [theory/behavioral_mode_discovery_for_fine_tuning_multimodal_generat_dissection.md:47-59](), [theory/priorvla_prior_preserving_adaptation_for_vision_language_act_dissection.md:33-66]()

---

# Page: Tactile Sensing Theory (Touch Cavern)

# Tactile Sensing Theory (Touch Cavern)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [theory/foundation/unified_camera_positional_encoding_for_controlled_video_gene_dissection.md](theory/foundation/unified_camera_positional_encoding_for_controlled_video_gene_dissection.md)
- [theory/frontier/claude_code_memory_architecture_applied_to_vla_2026.md](theory/frontier/claude_code_memory_architecture_applied_to_vla_2026.md)
- [theory/hand_in_the_loop_improving_vla_policies_for_dexterous_manipu_dissection.md](theory/hand_in_the_loop_improving_vla_policies_for_dexterous_manipu_dissection.md)
- [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md](theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md)
- [theory/tactile/README.md](theory/tactile/README.md)
- [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md](theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md)
- [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md](theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md)
- [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md](theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md)
- [theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md](theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md)
- [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md](theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md)

</details>



The "Touch Cavern" section covers the theoretical foundations of tactile sensing within the VLA (Vision-Language-Action) framework. Tactile sensing is often described as the "last mile" of robotic manipulation, providing critical feedback for contact-rich tasks where vision is limited by occlusion or precision constraints [theory/tactile/README.md:11-12](). This domain spans visuo-tactile world modeling, multi-modal policy consensus, and unified simulation platforms designed to bridge the gap between sparse tactile signals and high-dimensional visual inputs.

## 1. Multi-Modal Policy Consensus (MMPC)

Traditional multi-modal fusion often relies on feature concatenation, which frequently leads to "modality dominance" where statistically dense signals (vision) overwhelm sparse but critical signals (tactile) [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:7-8](). The Multi-Modal Policy Consensus (MMPC) framework addresses this by moving fusion from the feature level to the policy level [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:62-63]().

### 1.1 Architectural Logic
Instead of a single backbone, MMPC employs modality-specific diffusion experts. A **Router Network** $R_\psi$ dynamically outputs consensus weights $w_i$ based on the current latent embeddings [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:55-56]().

**MMPC Information Flow**
```mermaid
graph TD
    subgraph ["Input Modalities"]
        RGB["m_rgb (Visual)"]
        TAC["m_tac (Tactile)"]
    end

    RGB --> RGB_ENC["RGB Encoder"]
    TAC --> TAC_ENC["Tactile Encoder"]

    RGB_ENC --> E_RGB["e_rgb embed"]
    TAC_ENC --> E_TAC["e_tac embed"]

    E_RGB --> ROUTER["Router Network R_psi"]
    E_TAC --> ROUTER

    subgraph ["Diffusion Experts"]
        EXP_RGB["ε_theta_rgb (Visual Expert)"]
        EXP_TAC["ε_theta_tac (Tactile Expert)"]
    end

    E_RGB --> EXP_RGB
    E_TAC --> EXP_TAC

    ROUTER --> WEIGHTS["Weights: w_rgb, w_tac"]
    
    EXP_RGB --> COMP["Score Composition: ε_comp = Σ w_i * ε_i"]
    EXP_TAC --> COMP
    WEIGHTS --> COMP

    COMP --> ACTION["DDPM Sampling -> Action a_t"]

    Sources: [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:66-112]()
```

### 1.2 Mathematical Formulation
The consensus is achieved by combining the score functions (diffusion gradients) of independent experts [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:133-135]():
$$\epsilon_{comp}(a^k, s_t, k) = \sum_{i=1}^{N} w_i(s_t) \cdot \epsilon_{i,comp}(a^k, m_{i,t}, k)$$
where $w_i$ are weights from a softmax output of the router, ensuring $\sum w_i = 1$ [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:149-150]().

*   **Sources:** [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:38-63](), [theory/tactile/multi_modal_manipulation_via_multi_modal_policy_consensus_dissection.md:114-152]()

---

## 2. Self-Supervised Multisensory Pretraining (MSDP)

The MSDP framework focuses on learning robust representations for contact-rich Reinforcement Learning (RL) through masked autoencoding [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:7-8](). By masking 70% of sensor tokens (Vision, Force-Torque, Proprioception), the model is forced to learn cross-modal correlations, such as predicting contact forces from joint angles [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:45-46]().

### 2.1 Asymmetric Actor-Critic Bridging
MSDP utilizes an asymmetric architecture to handle the distinct needs of the Actor and Critic during RL [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:33-40]():
*   **Critic:** Uses a **Cross-Attention Layer** with learnable queries to extract task-specific features from the multisensory embeddings [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:38-39]().
*   **Actor:** Uses a **Mean Pooling Layer** to maintain a stable representation, reducing training oscillations [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:46-47]().

**MSDP Pretraining and RL Pipeline**
```mermaid
graph LR
    subgraph ["MSDP Pretraining (Self-Supervised)"]
        V["Vision (CNN)"] --> MASK["70% Token Masking"]
        FT["Force-Torque"] --> MASK
        P["Proprioception"] --> MASK
        MASK --> TRANS["Transformer Encoder (2-layer)"]
        TRANS --> DECODER["Decoder (Reconstruction)"]
    end

    subgraph ["Downstream RL (Frozen Encoder)"]
        TRANS -.-> EMB["Multisensory Embeddings"]
        EMB --> CRITIC["Critic: Cross-Attention"]
        EMB --> ACTOR["Actor: Mean Pool"]
        CRITIC --> Q["Q(s,a)"]
        ACTOR --> PI["Policy π(a|s)"]
    end

    Sources: [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:53-87]()
```

*   **Sources:** [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:31-51](), [theory/tactile/self_supervised_multisensory_pretraining_for_contact_rich_ro_dissection.md:89-124]()

---

## 3. Unified Visuo-Tactile Simulation (UniVTAC)

UniVTAC provides a standardized infrastructure for data generation and benchmarking in visuo-tactile manipulation [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:6-7](). It addresses the fragmentation of tactile research by supporting heterogeneous sensors (GelSight Mini, ViTai GF225, Xense WS) within a single framework [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:13-14]().

### 3.1 Reactive Grasp Control
A key technical contribution of UniVTAC is the **Tactile Reactive Closed-loop Grasping** [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:14-15](). It adjusts gripper velocity $\dot{q}$ based on tactile depth feedback $d_{min}$ to prevent non-physical penetration [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:58-62]():
*   If $d_{min} = d_{max}$ (no contact): $\dot{q} = v_{fast}$
*   If $d_{min} < d_{max}$ (contact): $\dot{q} = \min(|d_{min} - \delta_{th}|, v_{slow})$

### 3.2 UniVTAC Encoder
The platform includes a multi-task encoder pretrained on three objectives [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:67-70]():
1.  **Shape Reconstruction ($L_{shape}$):** MSE of marked and pure tactile images.
2.  **Contact Loss ($L_{contact}$):** MSE of depth maps and marker projections.
3.  **Pose Loss ($L_{pose}$):** MSE of relative translation and quaternions.

*   **Sources:** [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:12-18](), [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:35-50](), [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:56-72]()

---

## 4. Active Tactile Exploration for Pose and Shape

Active exploration frameworks utilize tactile feedback to estimate the pose and geometry of unknown rigid bodies that may be displaced upon contact [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:5-6]().

### 4.1 Violation-Implicit Loss
To handle the numerical stiffness of rigid contact, the framework employs a **Violation-Implicit Loss** [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:12-13](). It treats contact impulses $\lambda_t$ as inner optimization variables within a penalty-based framework [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:83-91]():
$$L_v(\theta, x_{0:T}, D_{obs}) = \sum_t \min_{\lambda_t \in \text{cone}} [ L_t + \|x_{t+1} - f_\theta(x_t, r_t, \lambda_t)\|^2 + g_\theta ]$$

### 4.2 Expected Information Gain (EIG)
The system selects the next probe action by maximizing the **Expected Information Gain (EIG)**, bypassing the need for explicit belief propagation [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:97-98]().
$$EIG \propto \log \det( F(D_{acq}) \cdot I(D_{obs})^{-1} + I )$$
where $I(D_{obs})$ is the observed information (Hessian of the loss) and $F(D_{acq})$ is the Fisher information of future data [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:103-107]().

*   **Sources:** [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:8-13](), [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md:76-111]()

---

## 5. Tactile Data Compression (TaCo Benchmark)

The TaCo benchmark establishes standards for compressing heterogeneous tactile data, critical for real-time VLA deployment [theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md:8-10]().

### 5.1 Heterogeneous Data Mapping
TaCo unifies visual-type sensors (GelSight) and force-array sensors (Paxini) into a common image-based representation [theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md:27-28]():
*   **Visual-type:** Direct RGB frame sequences.
*   **Force-array:** 3D force vectors mapped to RGB pixels and stacked temporally.

### 5.2 Codec Performance
| Codec | Type | Mechanism | Key Metric |
| :--- | :--- | :--- | :--- |
| **TaCo-LL** | Lossless | Autoregressive probability prediction $p(x_i \| x_{<i})$ | ~0.42 bpsp (bits per sub-pixel) |
| **TaCo-L** | Lossy | Latent mapping $y = f_a(x)$ with quantization | $L = R + \lambda D$ optimization |

*   **Sources:** [theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md:16-30](), [theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md:59-88](), [theory/tactile/taco_a_benchmark_for_lossless_and_lossy_codecs_of_heterogene_dissection.md:94-102]()

---

## 6. Proprioceptive Transformer (PT)

The Proprioceptive Transformer demonstrates that high-performance in-hand manipulation can be achieved using only joint encoders, without external vision or tactile skins [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md:7-8]().

### 6.1 Implicit State Estimation
The core insight is that tracking errors in joint commands encode object properties (size, mass, gravity) [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md:58-59](). The PT architecture uses a **Reconstruction Loss** to force the encoder to learn these implicit dynamics [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md:56-57]():
$$L = L_{BC} + \lambda_p \| \hat{p}_{obj} - p_{obj} \|^2 + \lambda_q \| \hat{q} - q \|^2 + \lambda_v \| \hat{\dot{q}} - \dot{q} \|^2$$

**Proprioceptive Transformer Entity Map**
```mermaid
graph TD
    subgraph ["Code Entities: PT Model"]
        IN_Q["Joint Positions (q)"]
        IN_V["Joint Velocities (q_dot)"]
        TRANS["Transformer Encoder (3 layers, 4 heads)"]
    end

    subgraph ["Heads / Outputs"]
        ACT_HEAD["Action Head: â_t"]
        RECON_P["Object Recon Head: p_obj_hat"]
        RECON_Q["Joint Recon Head: q_hat"]
    end

    IN_Q --> TRANS
    IN_V --> TRANS
    TRANS --> ACT_HEAD
    TRANS --> RECON_P
    TRANS --> RECON_Q

    subgraph ["Training Constraints"]
        L_BC["Behavior Cloning Loss"]
        L_RECON["Reconstruction Regularization"]
    end

    ACT_HEAD --- L_BC
    RECON_P --- L_RECON
    RECON_Q --- L_RECON

    Sources: [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md:76-108]()
```

*   **Sources:** [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md:38-59](), [theory/learning_robust_dexterous_in_hand_manipulation_from_joint_se_dissection.md:104-134]()

---

# Page: Perception and 3D Representation (Vision Tower)

# Perception and 3D Representation (Vision Tower)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md](theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md)
- [theory/perception/pointcloud_slam.md](theory/perception/pointcloud_slam.md)
- [theory/perception/vga_vision_geometry_action_over_language_video_2026.md](theory/perception/vga_vision_geometry_action_over_language_video_2026.md)
- [theory/unify_robot_actions_in_camera_frame_dissection.md](theory/unify_robot_actions_in_camera_frame_dissection.md)
- [theory/unijepa_enhancing_robot_policy_via_unified_continuous_and_di_dissection.md](theory/unijepa_enhancing_robot_policy_via_unified_continuous_and_di_dissection.md)
- [theory/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md](theory/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md)

</details>



This page details the architectural evolution and implementation of 3D perception within Vision-Language-Action (VLA) models. It covers the transition from 2D-centric Vision-Language Models (VLMs) to 3D-native representations, including Vision-Geometry-Action (VGA) backbones, 3D Gaussian Splatting (3DGS) for SLAM, and algebraic constraints for latent action spaces.

## 1. Perception Foundations: From 2D to 3D

Traditional VLA models (e.g., RT-2, OpenVLA) utilize 2D pre-trained backbones. However, robotic manipulation is fundamentally a 3D spatial task. Recent research identifies a **"3D→2D→3D bottleneck"** where spatial information is compressed into 2D semantic tokens before being re-expanded into 3D actions, leading to precision loss [theory/perception/vga_vision_geometry_action_over_language_video_2026.md:19-21]().

### 1.1 VGA: Vision-Geometry-Action
The VGA paradigm replaces VLM backbones with **Visual Geometry Grounded Transformers (VGGT)** [theory/perception/vga_vision_geometry_action_over_language_video_2026.md:117-118](). Unlike semantic backbones, VGGT is pre-trained on large-scale 3D datasets (Co3Dv2, BlendMVS) to predict depth maps, camera parameters, and point clouds [theory/perception/vga_vision_geometry_action_over_language_video_2026.md:119-133]().

### 1.2 Coordinate System Unification
To resolve heterogeneity across different robot platforms (e.g., Franka vs. ALOHA), actions are increasingly unified in the **Camera Frame** [theory/unify_robot_actions_in_camera_frame_dissection.md:58-60](). This aligns visual observation with the control reference frame [theory/unify_robot_actions_in_camera_frame_dissection.md:63-64]().

**Camera-Frame Action Transformation:**
`T_tcp^c = T_b^c * T_flange^b * T_tcp^flange * S_tcp` [theory/unify_robot_actions_in_camera_frame_dissection.md:99-100]().

| Component | Description | Source |
| :--- | :--- | :--- |
| `T_b^c` | Camera Extrinsics (Base to Camera) | CalibAll Pipeline |
| `T_flange^b` | Flange Pose in Base Frame | Forward Kinematics |
| `T_tcp^flange` | Tool Offset (Flange to TCP) | URDF |
| `S_tcp` | Standardized Local Frame | Manual Design |

**Sources:** [theory/perception/vga_vision_geometry_action_over_language_video_2026.md:1-133](), [theory/unify_robot_actions_in_camera_frame_dissection.md:1-117]().

---

## 2. Neural SLAM and 3D Representation

Modern VLA perception integrates SLAM (Simultaneous Localization and Mapping) to provide persistent spatial memory.

### 2.1 3D Gaussian Splatting (3DGS) in SLAM
3DGS has emerged as a preferred representation for VLA due to its **differentiable rendering** capabilities [theory/perception/pointcloud_slam.md:79-192]().
*   **SplaTAM / GS-SLAM:** Use 3D Gaussians for dense, high-quality reconstruction that is compatible with VLA 3D representations [theory/perception/pointcloud_slam.md:191-193]().
*   **OmniMap:** A framework integrating Optics, Geometry, and Semantics using a **3DGS-Voxel hybrid** representation [theory/perception/pointcloud_slam.md:199-212]().

### 2.2 Point Cloud Feature Extraction
For direct 3D policy learning (e.g., DP3), point clouds are processed via specialized backbones:
*   **PointNet++:** Hierarchical local feature aggregation [theory/perception/pointcloud_slam.md:86-86]().
*   **MinkowskiNet:** Sparse convolutions for large-scale point clouds [theory/perception/pointcloud_slam.md:90-90]().
*   **Point Transformer:** Self-attention mechanisms for point sets [theory/perception/pointcloud_slam.md:92-92]().

**System Data Flow: Visual Perception to Action**
This diagram bridges the gap between raw visual input and the code-level entities responsible for 3D grounding.

```mermaid
graph TD
    subgraph "Visual Input Space"
        RGB["RGB Frames"]
        DEPTH["Depth Data"]
    end

    subgraph "Code Entity Space (Perception Tower)"
        V_ENC["Visual Encoder (DINOv2/SigLIP)"]
        VGGT["VGGT Backbone (theory/perception/vga_...)"]
        PROJ["VEGA Projector (theory/perception/vega_...)"]
        CALIB["CalibAll (theory/unify_robot_actions_...)"]
    end

    subgraph "3D Representation Space"
        PC["Point Cloud / 3DGS"]
        T_BC["Camera Extrinsics (T_b^c)"]
        F_ALIGN["3D-Aware Features (F_FiT3D)"]
    end

    RGB --> V_ENC
    RGB --> VGGT
    V_ENC --> PROJ
    PROJ -- "L_align (Cosine Loss)" --> F_ALIGN
    DEPTH --> CALIB
    CALIB --> T_BC
    VGGT --> PC
```
**Sources:** [theory/perception/pointcloud_slam.md:1-212](), [theory/perception/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md:1-110](), [theory/unify_robot_actions_in_camera_frame_dissection.md:1-117]().

---

## 3. Representation Learning Strategies

### 3.1 VEGA: Visual Encoder Grounding Alignment
VEGA improves spatial awareness by aligning the VLA's visual encoder output (e.g., DINOv2 L-2) with a 3D-aware teacher model (FiT3D) using a lightweight MLP projector [theory/perception/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md:13-110]().
*   **Alignment Loss:** `L_align = (1/N) * Σ [1 - cosine(φ(F_DINO), F_FiT3D)]` [theory/perception/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md:110-112]().

### 3.2 ALAM: Algebraically Consistent Latent Actions
ALAM constrains the latent action space using **Time Algebra** (Additivity and Reversibility) to extract structured transitions from unlabeled videos [theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md:7-13]().
*   **Additivity:** `z_ac ≈ z_ab + z_bc` [theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md:60-60]().
*   **Reversibility:** `z_ba ≈ -z_ab` [theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md:61-61]().

### 3.3 UniJEPA: Unified Continuous and Discrete Representations
UniJEPA combines discrete language tokens with continuous future feature prediction (JEPA-style) within a **Mixture-of-Transformers (MoT)** architecture [theory/unijepa_enhancing_robot_policy_via_unified_continuous_and_di_dissection.md:8-58]().

**Unified Training Objectives:**
`L_total = L_continuous_prediction + L_language_understanding + L_flow_matching_action` [theory/unijepa_enhancing_robot_policy_via_unified_continuous_and_di_dissection.md:98-101]().

**Representation Space Comparison**
This diagram maps system-level concepts to their mathematical/code-entity representations.

```mermaid
graph TD
    subgraph "Representation Concepts"
        SEM["Semantic Understanding"]
        DYN["World Dynamics"]
        GEO["Geometric Consistency"]
    end

    subgraph "Code Implementation (Theory Entities)"
        VLM_EXP["VLM Expert (UniJEPA)"]
        GEN_EXP["Gen Expert (UniJEPA)"]
        ALAM_ENC["ALAM Encoder (ALAM)"]
        FLOW_HEAD["Flow Matching Head"]
    end

    SEM --> VLM_EXP
    DYN --> GEN_EXP
    GEO --> ALAM_ENC
    
    VLM_EXP -- "L_lang (Cross-Entropy)" --> FLOW_HEAD
    GEN_EXP -- "L_cont (MSE Prediction)" --> FLOW_HEAD
    ALAM_ENC -- "L_add / L_rev (Algebraic)" --> FLOW_HEAD
```

**Sources:** [theory/perception/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md:1-135](), [theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md:1-118](), [theory/unijepa_enhancing_robot_policy_via_unified_continuous_and_di_dissection.md:1-101]().

---

## 4. Summary Table: Perception Backbones

| Model | Backbone Type | 3D Source | Primary Advantage |
| :--- | :--- | :--- | :--- |
| **VGA** | VGGT (3D-Native) | Co3Dv2 / BlendMVS | Eliminates 3D→2D bottleneck [theory/perception/vga_...:18-21]() |
| **VEGA** | DINOv2 (Aligned) | FiT3D (3DGS Distilled) | Zero inference overhead [theory/perception/vega_...:103-103]() |
| **UniJEPA** | MoT (Hybrid) | SigLIP/DINOv3 Features | Continuous future prediction [theory/unijepa_...:56-58]() |
| **ALAM** | Relation Transformer | Video Algebra | Self-supervised structure [theory/alam_...:55-57]() |

**Sources:** [theory/perception/vga_vision_geometry_action_over_language_video_2026.md](), [theory/perception/vega_visual_encoder_grounding_alignment_for_spatially_aware_dissection.md](), [theory/unijepa_enhancing_robot_policy_via_unified_continuous_and_di_dissection.md](), [theory/alam_algebraically_consistent_latent_action_model_for_vision_dissection.md]().

---

# Page: Foundation Theory and Data Engineering

# Foundation Theory and Data Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [theory/deployment/README.md](theory/deployment/README.md)
- [theory/deployment/deployment_mainline.md](theory/deployment/deployment_mainline.md)
- [theory/diffusion-flow/README.md](theory/diffusion-flow/README.md)
- [theory/diffusion-flow/diffusion_flow_mainline.md](theory/diffusion-flow/diffusion_flow_mainline.md)
- [theory/foundation/README.md](theory/foundation/README.md)
- [theory/foundation/foundation_mainline.md](theory/foundation/foundation_mainline.md)
- [theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md](theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md)
- [theory/foundation/hy_embodied_05_embodied_foundation_models_for_real_world_age_dissection.md](theory/foundation/hy_embodied_05_embodied_foundation_models_for_real_world_age_dissection.md)
- [theory/foundation/robotic_manipulation_by_imitating_generated_videos_without_p_dissection.md](theory/foundation/robotic_manipulation_by_imitating_generated_videos_without_p_dissection.md)
- [theory/foundation/vla_data_engineering_guide.md](theory/foundation/vla_data_engineering_guide.md)
- [theory/frontier/frontier_mainline.md](theory/frontier/frontier_mainline.md)
- [theory/frontier/physics_of_ai_liuziming.md](theory/frontier/physics_of_ai_liuziming.md)
- [theory/frontier/pigeon_magnetoreception_vestibular_electrosense.md](theory/frontier/pigeon_magnetoreception_vestibular_electrosense.md)
- [theory/perception/perception_mainline.md](theory/perception/perception_mainline.md)
- [theory/rl/rl_mainline.md](theory/rl/rl_mainline.md)
- [theory/tactile/tactile_mainline.md](theory/tactile/tactile_mainline.md)

</details>



This section covers the theoretical underpinnings and data engineering methodologies essential for Vision-Language-Action (VLA) models. It encompasses the complete data lifecycle—from collection hardware and synchronization to quality taxonomies and scaling laws—alongside foundational architectures for cross-embodiment and iterative data generation.

## 1. VLA Data Engineering: Principles and Pipeline

VLA data differs fundamentally from NLP or CV data because it requires **precise multimodal temporal alignment** across high-frequency control signals and visual streams [theory/foundation/vla_data_engineering_guide.md:68-81](). The "First Principle" of VLA engineering is that data support (coverage × SNR × alignment) determines the model's generalization ceiling [theory/foundation/vla_data_engineering_guide.md:107-126]().

### 1.1 Data Collection Taxonomy
The handbook categorizes the data pipeline into collection, formatting, and quality control.

| Phase | Key Components | Engineering Requirements |
| :--- | :--- | :--- |
| **Hardware** | ALOHA, UMI, Gello, DROID [theory/foundation/vla_data_engineering_guide.md:153-160]() | High-frequency joint encoders (100Hz+), Wrist cameras [theory/foundation/vla_data_engineering_guide.md:164-170]() |
| **Sync** | PTP (IEEE 1588), Hardware Triggers [theory/foundation/vla_data_engineering_guide.md:178-179]() | Alignment error must be <10ms to avoid label-image mismatch [theory/foundation/vla_data_engineering_guide.md:80-81]() |
| **Formats** | RLDS, HDF5, TFRecord [theory/foundation/vla_data_engineering_guide.md:28-28]() | Optimized for sequential access and high-bandwidth video streams |

### 1.2 The F1-F6 Failure Mode Taxonomy
To diagnose why models fail despite high training accuracy, the handbook defines six core failure modes:
*   **F1: Spurious Correlation**: Learning background cues instead of task logic.
*   **F2: OOD (Out of Distribution)**: Deployment environment exceeds training support.
*   **F3: Temporal Misalignment**: Control signals and visual frames are out of sync.
*   **F4: Coordinate Drift**: Uncalibrated camera-to-base transforms.
*   **F5: Language Decoupling**: Ignoring instructions due to template bias.
*   **F6: Action Bias**: Overfitting to the average trajectory of multiple demonstrators.
Sources: [theory/foundation/vla_data_engineering_guide.md:30-30](), [theory/foundation/vla_data_engineering_guide.md:181-181]()

## 2. Scaling Laws and Data Generation

### 2.1 EgoScale and Scaling Laws
Scaling in VLA is constrained by "robot hours." The **EgoScale** approach leverages massive human video datasets to pre-train visual representations before fine-tuning on limited robot data [theory/foundation/vla_data_engineering_guide.md:34-34](). Scaling laws indicate that **environment/object diversity** yields higher marginal returns than increasing trajectory counts in static scenes [theory/foundation/vla_data_engineering_guide.md:140-140]().

### 2.2 Iterative Compositional Data Generation
To bypass the "robot hour" bottleneck, the pipeline utilizes **Iterative Compositional Data Generation**. This involves using Foundation Models to synthesize new task combinations and visual scenes, which are then verified by a VLM "judge" before being added to the training set [theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md:49-49]().

### 2.3 Video Imitation without Demonstrations (RIGVid)
The RIGVid framework demonstrates that VLA models can be driven by **AI-generated videos** (e.g., from Kling v1.6) without any physical robot demonstrations [theory/foundation/robotic_manipulation_by_imitating_generated_videos_without_p_dissection.md:7-7]().

**RIGVid Data Flow**
Title: RIGVid Video-to-Action Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD["Instruction: 'Pour water'"]
    end

    subgraph "Generative Space"
        KLING["Kling v1.6 Video Generator"]
        GPT4O["GPT-4o Filter/Judge"]
    end

    subgraph "Code Entity Space"
        DP["Depth Estimator (Ke et al.)"]
        FP["FoundationPose (6D Tracker)"]
        AG["AnyGrasp (Grasp Planner)"]
        RT["Motion Retargeting Logic"]
    end

    CMD --> KLING
    KLING -->|Candidate Video| GPT4O
    GPT4O -->|Verified Video| DP
    DP -->|Aligned Depth| FP
    FP -->|Object 6D Trajectory| RT
    AG -->|Grasp Matrix| RT
    RT -->|EE_trajectory| ROBOT["Physical Robot Execution"]

```
Sources: [theory/foundation/robotic_manipulation_by_imitating_generated_videos_without_p_dissection.md:63-113](), [theory/foundation/robotic_manipulation_by_imitating_generated_videos_without_p_dissection.md:126-141]()

## 3. Foundation Architectures and Cross-Embodiment

### 3.1 HY-Embodied-0.5 (MoT Architecture)
The **Mixture-of-Transformers (MoT)** architecture separates visual and language computation paths to prevent visual training from degrading language capabilities while maintaining high-frequency perception [theory/foundation/hy_embodied_05_embodied_foundation_models_for_real_world_age_dissection.md:7-7]().

**HY-Embodied Information Flow**
Title: MoT-2B Architecture and Loss Integration
```mermaid
graph LR
    subgraph "Input Processing"
        IMG["Input Image"] --> VIT["HY-ViT 2.0 Encoder"]
        TXT["Text Instruction"] --> TOK["Tokenizer"]
    end

    subgraph "Mixture-of-Transformers (MoT)"
        VIT -->|Visual Tokens| V_BR["Visual Branch (Bi-Dir Attn)"]
        TOK -->|Text Tokens| L_BR["Language Branch (Causal Attn)"]
        V_BR -->|Latent Token| FUSE["Multimodal Fusion"]
        L_BR --> FUSE
    end

    subgraph "Optimization Targets"
        V_BR -->|L_vision| NCP["Next-Code Prediction"]
        FUSE -->|L_llm| AR["Auto-Regressive Loss"]
        FUSE -->|L_global| LT["Latent Token Alignment"]
    end

    FUSE --> OUT["Action/Text Output"]
```
Sources: [theory/foundation/hy_embodied_05_embodied_foundation_models_for_real_world_age_dissection.md:64-92](), [theory/foundation/hy_embodied_05_embodied_foundation_models_for_real_world_age_dissection.md:107-125]()

### 3.2 HEX: Humanoid-Aligned Experts
HEX (Humanoid-Aligned Experts) addresses whole-body manipulation by using a **"Review+Forecast"** paradigm. It predicts future proprioceptive states (τ_p=50 steps) to guide action generation via a body-part-specific MoE [theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md:8-8]().

| Component | Function | Implementation |
| :--- | :--- | :--- |
| **UPP** | Proprioceptive Predictor | 4-layer MoE Transformer [theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md:46-46]() |
| **Action Expert** | Flow Matching Head | 16-layer DiT-B [theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md:47-47]() |
| **Residual Gating** | Feature Fusion | Sigmoid-based adaptive weighting [theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md:58-58]() |

## 4. Physics of AI and Frontier Perception

The "Physics of AI" methodology treats neural networks as physical systems, using observables like **Effective Rank** and **CKA Alignment** to diagnose training phases like "Grokking" (sudden emergence of generalization) [theory/frontier/physics_of_ai_liuziming.md:49-65]().

### 4.1 Bio-inspired Sensing
Frontier research into pigeon magnetoreception suggests that robots can achieve robust state estimation by treating external physical fields (gravity, magnetic) as stable **state channels** rather than raw visual features [theory/frontier/pigeon_magnetoreception_vestibular_electrosense.md:11-11](). This leads to the requirement of **Multimodal Data Synchronization** in the deployment pipeline, ensuring that IMU and magnetic sensors are aligned with visual frames at the hardware level [theory/frontier/pigeon_magnetoreception_vestibular_electrosense.md:154-159]().

Sources:
*   `theory/foundation/vla_data_engineering_guide.md`
*   `theory/foundation/hy_embodied_05_embodied_foundation_models_for_real_world_age_dissection.md`
*   `theory/foundation/hex_humanoid_aligned_experts_for_cross_embodiment_whole_body_dissection.md`
*   `theory/foundation/robotic_manipulation_by_imitating_generated_videos_without_p_dissection.md`
*   `theory/frontier/physics_of_ai_liuziming.md`
*   `theory/frontier/pigeon_magnetoreception_vestibular_electrosense.md`
*   `theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md`

---

# Page: Deployment: From Model to Real Robot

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

# Page: π0 and Foundation Model Deployment

# π0 and Foundation Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [collected_urls.json](collected_urls.json)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_english.md](deployment/community_field_notes_english.md)
- [deployment/community_field_notes_github.md](deployment/community_field_notes_github.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [theory/README.md](theory/README.md)

</details>



This page details the deployment infrastructure for the π0 (Pi0) Vision-Language-Action (VLA) model, focusing on the **OpenPI** architecture, the **Brain-Cerebellum** split for high-frequency control, and real-world engineering constraints for foundation model integration.

## 1. System Architecture: Brain-Cerebellum Split

Deploying π0 (a 3B parameter VLM) poses a significant challenge: standard edge hardware like Jetson Orin lacks the compute to run inference at the 50Hz required for smooth robotic control [deployment/pi0_deployment.md:109-111](). To resolve this, the system employs a distributed **Server-Client** architecture, often referred to as the "Brain-Cerebellum" split [deployment/pi0_deployment.md:31-32]().

### Data Flow and Component Roles

The **Brain (Server)** handles high-level reasoning and heavy computation, while the **Cerebellum (Client)** manages high-frequency I/O and motor control [deployment/pi0_deployment.md:112-114]().

**Inference Architecture**
```mermaid
graph TD
    subgraph "Server (Brain - RTX 4090/A6000)"
        [openpi.serving.server] -- "Loads Weights" --> Pi0Model["π0 (3B VLM)"]
        Pi0Model -- "Action Chunk (50Hz)" --> WebSocketServer["WebSocket Server"]
    end

    subgraph "Client (Cerebellum - Orin/NUC)"
        [openpi.serving.client] -- "4x Image Stream" --> WebSocketClient["WebSocket Client"]
        WebSocketClient -- "Interpolated Actions" --> RobotController["Robot Execution"]
        Cameras["4-Camera Setup (640x480)"] --> [openpi.serving.client]
    end

    WebSocketServer <== "LAN (Gigabit Ethernet)" ==> WebSocketClient
```
*Sources: [deployment/pi0_deployment.md:31-45](), [deployment/pi0_deployment.md:118-129]()*

### Hardware Specifications
| Component | Brain (Server) | Cerebellum (Client) |
| :--- | :--- | :--- |
| **Compute** | RTX 4090 (24GB) or A6000 [deployment/pi0_deployment.md:34]() | Jetson Orin AGX (64GB) or Intel NUC 12/13 Pro [deployment/pi0_deployment.md:39]() |
| **Primary Task** | VLM Inference, Action Chunk Generation [deployment/pi0_deployment.md:35]() | Image encoding, WebSocket streaming, Motor I/O [deployment/pi0_deployment.md:44]() |
| **Connectivity** | Gigabit LAN (<1ms latency) [deployment/pi0_deployment.md:115]() | Thunderbolt 4 / USB 3.2 Gen 2 [deployment/pi0_deployment.md:43]() |

## 2. OpenPI Implementation Detail

The `openpi` repository provides the core communication layer for π0. It utilizes **WebSockets** for streaming multimodal data between the server and client [deployment/pi0_deployment.md:142]().

### Inference Lifecycle
1.  **Image Acquisition**: The client captures frames from a 4-camera setup (High, Low, and Left/Right Wrist cams) [deployment/pi0_deployment.md:21-26]().
2.  **Remote Inference**: The client sends images and text instructions (e.g., "Pick up the apple") to the server via `Pi0Client.predict()` [deployment/pi0_deployment.md:149]().
3.  **Action Chunking**: The server returns an **Action Chunk**—a sequence of future actions—to mask inference latency [deployment/pi0_deployment.md:127](), [deployment/pi0_deployment.md:210-211]().
4.  **Online Interpolation**: To prevent "Parkinson's jitter" and ensure smooth motion, the client executes actions with online interpolation (using tools like `robotoy`) rather than raw temporal ensembling [deployment/community_field_notes_xiaohongshu.md:26]().

**Software Entity Mapping**
```mermaid
graph TD
    subgraph "openpi.serving"
        [server.py] -- "instantiates" --> ModelRunner["openpi.models.pi0"]
        [client.py] -- "instantiates" --> [Pi0Client]
    end

    subgraph "Data Structures"
        [Pi0Client] -- "sends" --> Request["{image, instruction}"]
        ModelRunner -- "returns" --> ActionChunk["Array[ActionSteps, ActionDim]"]
    end

    subgraph "Execution Logic"
        ActionChunk -- "processed by" --> [OnlineInterpolation]
        [OnlineInterpolation] -- "commands" --> [MotorDriver]
    end
```
*Sources: [deployment/pi0_deployment.md:131-153](), [deployment/community_field_notes_xiaohongshu.md:26]()*

## 3. Training and Fine-Tuning

Fine-tuning π0 requires high-quality demonstration data in the **RLDS (Reinforcement Learning Datasets)** format [deployment/pi0_deployment.md:160]().

### Multi-GPU Training
Training is typically performed using `torchrun` for distributed execution [deployment/pi0_deployment.md:191-197]().
*   **Memory Footprint**: LoRA fine-tuning on a single 4090 requires ~20GB VRAM (bs=1), while full parameter fine-tuning requires ~70GB [deployment/community_field_notes_xiaohongshu.md:115-116]().
*   **Data Requirements**: While π0 is a foundation model, community evidence suggests at least **100 episodes** are required for successful single-task fine-tuning; fewer than 200 episodes often result in oscillatory behavior [deployment/community_field_notes_xiaohongshu.md:23](), [deployment/community_field_notes_xiaohongshu.md:118]().

### Key Training "Tricks" from the Field
*   **Absolute vs. Delta**: Predicting absolute joint positions is superior to predicting delta values, as delta offsets are harder for the model to recover from [deployment/community_field_notes_xiaohongshu.md:121]().
*   **State Normalization**: It is critical to pre-calculate the mean and variance of the entire dataset and apply them during the transform phase [deployment/community_field_notes_xiaohongshu.md:123]().
*   **Avoid Zero Std Dev**: If a dimension (like roll/pitch) is constant in the training data, the standard deviation becomes zero, leading to loss explosion. A small epsilon ($2e-5$) must be added [deployment/community_field_notes_github.md:53]().

*Sources: [deployment/pi0_deployment.md:160-197](), [deployment/community_field_notes_xiaohongshu.md:115-125](), [deployment/community_field_notes_github.md:51-53]()*

## 4. Perception and Hardware Engineering

A robust π0 deployment relies on a specific 4-camera setup to handle occlusions and provide global context [deployment/pi0_deployment.md:19-20]().

### 4-Camera Configuration
| Camera | Purpose |
| :--- | :--- |
| **High Cam** | Global planning and object localization [deployment/pi0_deployment.md:23]() |
| **Low Cam** | Observing object side details [deployment/pi0_deployment.md:24]() |
| **Wrist Cams** | Alignment and overcoming occlusion during grasping [deployment/pi0_deployment.md:25-26]() |

### USB Bandwidth Pitfalls
A common failure mode in real-world deployment is **USB Bandwidth Overflow**. Four RealSense cameras running at 640x480@30fps consume ~1.5Gbps [deployment/pi0_deployment.md:226](). 
*   **Solution**: Use PCIe USB expansion cards with **independent controllers** to isolate the data streams from the motherboard's shared root hub [deployment/pi0_deployment.md:231-233]().

*Sources: [deployment/pi0_deployment.md:19-28](), [deployment/pi0_deployment.md:216-233]()*

## 5. Deployment Checklist & Failure Modes

| Issue | Root Cause | Solution |
| :--- | :--- | :--- |
| **"Parkinson's" Jitter** | Temporal ensemble mismatches or high latency [deployment/community_field_notes_xiaohongshu.md:40]() | Use online interpolation; sync inference < execution time [deployment/community_field_notes_xiaohongshu.md:26](), [deployment/community_field_notes_english.md:29]() |
| **Model becomes "Blind"** | Catastrophic forgetting during vision encoder fine-tuning [deployment/community_field_notes_xiaohongshu.md:29]() | Freeze the vision backbone or use VRA constraints [deployment/community_field_notes_xiaohongshu.md:29]() |
| **Loss Jump (0.5 to 4.5)** | `transformers` version mismatch (key renaming) [deployment/community_field_notes_github.md:55]() | Ensure `transformers >= 4.52.0` and check PaliGemma key mappings [deployment/community_field_notes_github.md:55]() |
| **Low FPS on Orin** | 3B parameter VLM exceeds mobile GPU capacity [deployment/pi0_deployment.md:110]() | Enable **RTC (Real-Time Chunking)** or Server-Client remote inference [deployment/pi0_deployment.md:208]() |

*Sources: [deployment/pi0_deployment.md:207-212](), [deployment/community_field_notes_xiaohongshu.md:26-40](), [deployment/community_field_notes_github.md:55](), [deployment/community_field_notes_english.md:29]()*

---

# Page: Edge Deployment and Model Optimization

# Edge Deployment and Model Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collected_urls.json](collected_urls.json)
- [deployment/community_field_notes_english.md](deployment/community_field_notes_english.md)
- [deployment/community_field_notes_github.md](deployment/community_field_notes_github.md)
- [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md](theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md)

</details>



The deployment of Vision-Language-Action (VLA) models onto physical robotic hardware represents a significant shift from data-center training to latency-critical edge execution. This section details the optimization strategies required to bridge the gap between high-parameter foundation models and the real-time constraints of robotic control, specifically focusing on NVIDIA Jetson platforms (Orin and Thor), quantization techniques, and advanced KV cache management for multi-tasking.

## 1. Edge Hardware Ecosystem and Latency Analysis

Deployment on edge devices is primarily constrained by memory bandwidth and the architectural overhead of VLM backbones. The transition from the **Jetson AGX Orin** (64GB) to the **Jetson Thor** (Blackwell-based) marks a critical shift in VLA performance capabilities.

### 1.1 Hardware Compatibility Matrix
| Device | Pi0/Pi0.5 Support | GR00T Support | Inference Latency (Action) | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **Jetson AGX Orin 64GB** | ✅ Supported | ✅ Supported | ~1.1s (JAX), ~300-500ms (Optimized) | [deployment/community_field_notes_github.md:29-29]() |
| **Jetson Orin NX 16GB** | ❌ OOM | Not Tested | — | [deployment/community_field_notes_github.md:30-30]() |
| **Jetson AGX Thor** | ✅ Supported | ✅ Supported | ~300ms (Theoretical 4x speedup) | [deployment/community_field_notes_github.md:32-32]() |

### 1.2 The Memory Bandwidth Bottleneck
A critical engineering insight in VLA deployment is that **75% of latency** in action generation often resides in the action head's interaction with the VLM's latent space, rather than just the vision encoder [deployment/vla_model_edge_deployment.md:45-52](). For models like `SmolVLA` (450M), asynchronous inference provides a **30% throughput increase** compared to synchronous execution (9.7s vs 13.75s for task completion) [deployment/community_field_notes_english.md:27-27]().

**Sources:** [deployment/community_field_notes_github.md:25-38](), [deployment/community_field_notes_english.md:27-27]()

---

## 2. Model Optimization and Quantization

To fit large VLA models into edge memory (e.g., 24GB VRAM on RTX 4090 or shared memory on Jetson), several compression techniques are employed.

### 2.1 Quantization Techniques (NVFP4, GGUF, FP8)
*   **NVFP4/FP8 PTQ:** Post-Training Quantization of the MLP layers in the PaliGemma VLM backbone has been verified on benchmarks like LIBERO with **zero significant accuracy loss** across 2000 episodes [deployment/community_field_notes_github.md:125-125]().
*   **LiteVLA-Edge:** Integration with `llama.cpp` using GGUF allows running 7B+ backbones on consumer hardware, though quantization of the **action expert (flow matching head)** is known to cause severe precision degradation [deployment/community_field_notes_english.md:29-29]().

### 2.2 SnapFlow: One-Step Distillation
The **SnapFlow** technique provides a **9.6× speedup** by distilling the iterative diffusion/flow-matching process into a single-step denoising operation [deployment/community_field_notes_english.md:3-3](). This is essential for high-frequency control (e.g., 50Hz) where traditional 16-step denoising would exceed the control loop's time budget.

**Sources:** [deployment/community_field_notes_github.md:123-126](), [deployment/community_field_notes_english.md:29-29](), [deployment/community_field_notes_english.md:3-3]()

---

## 3. Unified KV Cache Management (OxyGen)

Modern robots often run multi-modal tasks (MoT) where they must perform an action while simultaneously generating language (e.g., explaining their progress). Standard inference systems isolate these tasks, leading to redundant visual encoding.

### 3.1 OxyGen Architecture
The `OxyGen` system (implemented atop `openpi`) treats the KV Cache as a **first-class shared resource** [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md:53-56]().

**OxyGen Data Flow and Logic:**
1.  **Cross-Task Sharing:** A single prefill of the observation $o_t$ generates a shared KV Cache $K_t$ for both the `Action Expert` and `Language Expert` [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md:57-61]().
2.  **Cross-Frame Continuous Batching:** Language decoding is decoupled from the action "hard deadline." It is batched across frames, allowing the robot to maintain a steady 50Hz control frequency while the language tokens are generated in the background [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md:62-68]().

### 3.2 System Performance Comparison
| Metric | Baseline (Isolated) | OxyGen (Unified) |
| :--- | :--- | :--- |
| **Action Frequency (RTX 4090)** | 19.1 Hz | **60+ Hz** |
| **Language Throughput** | ~55 tokens/s | **200+ tokens/s** |
| **Energy per Request** | 117.4 mJ | **25.8 mJ (-78%)** |

**Sources:** [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md:42-51](), [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md:73-99]()

---

## 4. Implementation Diagrams

### VLA Edge Inference Data Flow
This diagram bridges the natural language command space to the code entities responsible for edge execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Command["'Pick up the red block'"]
    end

    subgraph "Code Entity Space (Deployment)"
        Config["Pi0Config (openpi #672)"]
        Server["openpi.serving.server"]
        KV_Mgr["OxyGen Manager M (OxyGen)"]
        
        subgraph "Model Backbones"
            VLM["Θ_VLM (PaliGemma/Gemma 2)"]
            ActHead["Action Expert (Gemma 300M)"]
            LangHead["Language Expert"]
        end
    end

    Command --> Server
    Server --> Config
    Config --> VLM
    VLM -- "Prefill once" --> KV_Mgr
    KV_Mgr -- "K_t (Shared KV Cache)" --> ActHead
    KV_Mgr -- "K_t (Shared KV Cache)" --> LangHead
    ActHead -- "A_t (Action Chunk)" --> Robot["Robot Controller"]
    LangHead -- "y_t (Tokens)" --> Feedback["User Interface"]
```
**Sources:** [theory/oxygen_unified_kv_cache_management_for_vla_inference_under_m_dissection.md:73-99](), [deployment/community_field_notes_github.md:61-61]()

### Edge Optimization Pipeline
This diagram illustrates the transformation of a raw VLA model into an optimized edge artifact.

```mermaid
graph LR
    subgraph "Optimization Pipeline"
        RawModel["Raw VLA (PyTorch/JAX)"]
        
        subgraph "Quantization & Distillation"
            PTQ["NVFP4/FP8 PTQ (openpi #897)"]
            Distill["SnapFlow One-Step Distillation"]
        end
        
        subgraph "Runtime Engines"
            TRT["TensorRT-LLM (Jetson Thor)"]
            CPP["llama.cpp (LiteVLA-Edge)"]
        end
    end

    RawModel --> PTQ
    PTQ --> Distill
    Distill --> TRT
    Distill --> CPP
    TRT --> Execution["Real-time Control (50Hz)"]
```
**Sources:** [deployment/community_field_notes_github.md:125-125](), [deployment/community_field_notes_english.md:3-3](), [deployment/community_field_notes_english.md:29-29]()

---

## 5. Practical Deployment Lessons

### 5.1 Common Edge Failures
*   **Stats.json Mismatch:** A "silent killer" where the `denormalization` step uses statistics from a different dataset, causing the robot to lose control immediately [deployment/community_field_notes_english.md:32-32]().
*   **JAX Memory Preallocation:** On Jetson devices, JAX's default behavior of preallocating 90% of VRAM often leads to immediate OOM. Engineers must set `XLA_PYTHON_CLIENT_PREALLOCATE=false` [deployment/community_field_notes_github.md:35-35]().
*   **Action Chunking vs. Single Step:** While models output a chunk (e.g., 16 steps), executing only the first action (`action_chunk[0]`) is a common error that drops performance by ~10%. Full chunk execution with temporal ensembling is recommended [deployment/community_field_notes_github.md:107-109]().

### 5.2 Throughput vs. Latency Trade-offs
In edge deployment, **Asynchronous Inference** is mandatory if the inference time is less than the execution time of the action chunk. For `SmolVLA`, this resulted in a **2× increase in task throughput** [deployment/community_field_notes_english.md:27-27]().

**Sources:** [deployment/community_field_notes_english.md:32-32](), [deployment/community_field_notes_github.md:35-35](), [deployment/community_field_notes_github.md:107-109](), [deployment/community_field_notes_english.md:27-27]()

---

# Page: Data Collection and Teleoperation

# Data Collection and Teleoperation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [deployment/camera_calibration_eye_in_hand.md](deployment/camera_calibration_eye_in_hand.md)
- [deployment/data_collection_solutions.md](deployment/data_collection_solutions.md)
- [deployment/dexterous_hand_applications.md](deployment/dexterous_hand_applications.md)
- [deployment/dexterous_hand_communication_deployment.md](deployment/dexterous_hand_communication_deployment.md)
- [deployment/dexterous_hand_data_collection.md](deployment/dexterous_hand_data_collection.md)
- [deployment/embodied_data_collection_overview.md](deployment/embodied_data_collection_overview.md)
- [deployment/end_effector_control.md](deployment/end_effector_control.md)
- [deployment/gello_deployment.md](deployment/gello_deployment.md)
- [deployment/mediapipe_wujihand_project.md](deployment/mediapipe_wujihand_project.md)
- [deployment/multimodal_data_synchronization.md](deployment/multimodal_data_synchronization.md)
- [theory/foundation/vla_data_engineering_guide.md](theory/foundation/vla_data_engineering_guide.md)

</details>



The purpose of this page is to provide a comprehensive technical guide for collecting high-quality, synchronized data for Vision-Language-Action (VLA) models and deploying teleoperation systems. Data quality is the primary bottleneck in VLA performance, as the model's ability to generalize is bounded by the "support" (coverage, signal-to-noise ratio, and alignment) of the training data [theory/foundation/vla_data_engineering_guide.md:90-126]().

## 1. System Architecture and Data Flow

Data collection for VLA involves the precise synchronization of multimodal temporal signals. A typical pipeline integrates vision, proprioception, and action targets into a structured format like HDF5 or RLDS [theory/foundation/vla_data_engineering_guide.md:66-81]().

### Data Collection Pipeline: From Perception to Storage

This diagram maps the relationship between hardware sensors, software processing entities, and the final data storage format.

```mermaid
graph TD
    subgraph "Hardware Space"
        CAM_S["Static Camera (RGB-D)"]
        CAM_W["Wrist Camera (RGB-D)"]
        ARM["Robot Arm (Joint Encoders)"]
        HAND["Dexterous Hand (CAN/EtherCAT)"]
        TELE["Teleop Device (GELLO/VR/Gloves)"]
    end

    subgraph "Code Entity Space (Deployment/Scripts)"
        SYNC["multimodal_data_synchronization.py"]
        CALIB["camera_calibration_eye_in_hand.py"]
        RETARGET["retargeting_logic (IK/Geometric)"]
        COLL_SCRIPT["collect_data.py"]
    end

    subgraph "Data Space (Storage)"
        HDF5["HDF5 + LZF Compression"]
        EPISODE["Episode (ID, Task, Success Label)"]
        TIMESTEP["Timestep (Vision, Proprio, Action)"]
    end

    CAM_S & CAM_W --> SYNC
    ARM & HAND --> SYNC
    TELE --> RETARGET
    RETARGET --> COLL_SCRIPT
    SYNC --> COLL_SCRIPT
    CALIB -.-> SYNC
    COLL_SCRIPT --> HDF5
    HDF5 --> EPISODE
    EPISODE --> TIMESTEP
```
Sources: [theory/foundation/vla_data_engineering_guide.md:66-81](), [deployment/dexterous_hand_data_collection.md:9-22](), [deployment/multimodal_data_synchronization.md:1-13]()

## 2. Teleoperation and Retargeting

Teleoperation allows human experts to demonstrate tasks. For high-DOF systems like dexterous hands (e.g., Wuji Hand with 20-DOF), **Kinematic Retargeting** is required to map human hand landmarks to robot joint targets [deployment/dexterous_hand_data_collection.md:59-63]().

### 2.1 GELLO Deployment (UR5)
GELLO is a low-cost 3D-printed teleoperation arm that uses Dynamixel motors as potentiometers to drive a slave robot via joint mapping [deployment/gello_deployment.md:121-148]().

*   **Hardware Setup**: Uses Dynamixel XM430 and XL330 motors with a U2D2 adapter [deployment/gello_deployment.md:41-55]().
*   **Software Interface**: The `ur.py` driver facilitates communication with UR5/UR5e arms via RTDE [deployment/gello_deployment.md:18-24]().

### 2.2 MediaPipe Hand Retargeting
For vision-based teleoperation, MediaPipe Hands is used to extract 21 landmarks which are then processed through a retargeting pipeline [deployment/mediapipe_wujihand_project.md:8-26]().

| Optimization Technique | Description | Impact |
| :--- | :--- | :--- |
| **Non-blocking Writes** | Using `unchecked` mode for USB/CAN commands [deployment/dexterous_hand_applications.md:21]() | Reduced latency by 10-20ms |
| **Hardware Filtering** | Offloading 8Hz LowPass filtering to the SDK/firmware [deployment/dexterous_hand_applications.md:19]() | Smooth motion without software lag |
| **OneEuro Filter** | Adaptive software filtering for landmark jitter [deployment/mediapipe_wujihand_project.md:35]() | Improved stability at the cost of phase lag |

Sources: [deployment/gello_deployment.md:1-55](), [deployment/mediapipe_wujihand_project.md:8-52](), [deployment/dexterous_hand_applications.md:16-21]()

## 3. Multimodal Synchronization

VLA models require vision and action to be aligned within **<10ms** [theory/foundation/vla_data_engineering_guide.md:80](). Clock drift and exposure lag are "silent killers" that degrade model performance [deployment/multimodal_data_synchronization.md:43-49]().

### 3.1 Synchronization Strategies
1.  **Hardware Triggering**: Using TTL pulses from an FPGA/Arduino to trigger camera exposure and sensor sampling simultaneously [deployment/multimodal_data_synchronization.md:17-20]().
2.  **Unified Timebase (PTP)**: Using IEEE 1588 Precision Time Protocol for sub-millisecond network clock sync [theory/foundation/vla_data_engineering_guide.md:178]().
3.  **Software Alignment**: Using a `Ring Buffer` and Zero-Order Hold (ZOH) or Linear Interpolation to align 1000Hz proprioception with 30Hz vision [deployment/multimodal_data_synchronization.md:32-39]().

### 3.2 Eye-in-Hand Calibration
To ground visual observations in the robot's coordinate system, extrinsic calibration is performed to find the transformation matrix $T_{end\_effector}^{camera}$ [deployment/camera_calibration_eye_in_hand.md:19-23]().

*   **Method**: Solving the $AX=XB$ problem using `cv2.calibrateHandEye()` with collected pairs of robot poses and marker poses [deployment/camera_calibration_eye_in_hand.md:42-56]().

Sources: [theory/foundation/vla_data_engineering_guide.md:66-81](), [deployment/multimodal_data_synchronization.md:1-49](), [deployment/camera_calibration_eye_in_hand.md:1-56]()

## 4. Data Engineering and Quality Control

The "Data Pyramid" for dexterous manipulation prioritizes high-quality teleoperation for "contact-rich" windows (e.g., the moment of grasping), supplemented by simulation and human videos [deployment/dexterous_hand_data_collection.md:43-56]().

### 4.1 Storage and Formats
*   **HDF5 + LZF**: Preferred for high-frequency data due to its ability to handle chunked storage and efficient compression [theory/foundation/vla_data_engineering_guide.md:28]().
*   **RLDS / TFRecord**: Standard for large-scale datasets like Open X-Embodiment [theory/foundation/vla_data_engineering_guide.md:28]().

### 4.2 Failure Mode Taxonomy (F1-F6)
Data must be audited against these common failure modes:
*   **F1: Spurious Correlation**: Model learns background cues instead of task logic.
*   **F2: OOD (Out of Distribution)**: Deployment environment differs from training.
*   **F3: Temporal Misalignment**: Action labels lag or lead visual frames.
*   **F4: Coordinate Drift**: Uncalibrated camera or base shifts.
*   **F5: Language Decoupling**: Model ignores text instructions.
*   **F6: Action Bias**: Dataset contains too many "no-op" or repetitive actions.

### 4.3 Recovery Data (RM-in-loop)
Inspired by DYNA, high-quality data should include **Recovery Clips** ("failure → self-correction → success") rather than just perfect demonstrations [deployment/dexterous_hand_data_collection.md:70-77](). A Reward Model (RM) can be used to automatically label progress, quality, and recoverability [deployment/dexterous_hand_data_collection.md:88-120]().

### Data Quality Logic and Entities

This diagram illustrates the code-level logic for ensuring data quality, connecting specific failure modes to validation functions.

```mermaid
graph TD
    subgraph "Validation Logic (Code Entities)"
        REPLAY["replay_validation.py"]
        SYNC_CHECK["check_alignment_jitter()"]
        COORD_CHECK["verify_extrinsic_transform()"]
        RM_FILTER["RewardModel.predict_quality()"]
    end

    subgraph "Failure Modes (Concepts)"
        F3["F3: Temporal Misalignment"]
        F4["F4: Coordinate Drift"]
        F6["F6: Action Bias/Drift"]
        RECOVERY["Recovery Capability"]
    end

    SYNC_CHECK -- "Detects" --> F3
    COORD_CHECK -- "Detects" --> F4
    REPLAY -- "Validates" --> F6
    RM_FILTER -- "Scores" --> RECOVERY

    subgraph "Data Pipeline"
        RAW["Raw Stream"]
        CLEAN["Curated Dataset"]
    end

    RAW --> SYNC_CHECK & COORD_CHECK --> RM_FILTER --> CLEAN
```
Sources: [theory/foundation/vla_data_engineering_guide.md:30](), [deployment/dexterous_hand_data_collection.md:67-77](), [deployment/dexterous_hand_data_collection.md:112-120]()

## 5. Engineering Field Notes (Hardware & Communication)

Deploying these systems in the real world involves managing physical constraints that can invalidate data [deployment/dexterous_hand_communication_deployment.md:3-5]().

*   **Real-time Kernel (PREEMPT_RT)**: Mandatory for stable 500Hz+ control loops to avoid OS-level jitter [deployment/dexterous_hand_communication_deployment.md:8-16]().
*   **CAN Bus Stability**: Requires 120Ω terminal resistors and common ground (GND) to prevent "Bus Off" errors [deployment/dexterous_hand_communication_deployment.md:17-28]().
*   **Thermal Management**: Dexterous hands often overheat during continuous collection. Software must implement **Dynamic Torque Limits** based on $I^2R$ heat estimation [deployment/dexterous_hand_communication_deployment.md:54-58]().
*   **Latency Measurement**: Measured by filming an LED trigger and the robot movement at 240fps. End-to-end latency should be **<50ms** for dynamic tasks [deployment/dexterous_hand_communication_deployment.md:69-76]().

Sources: [deployment/dexterous_hand_communication_deployment.md:8-76](), [deployment/end_effector_control.md:101-109]()

---

# Page: ROS2, Simulation, and Robot Control

# ROS2, Simulation, and Robot Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deployment/community_field_notes_github.md](deployment/community_field_notes_github.md)
- [deployment/perception/README.md](deployment/perception/README.md)
- [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md](deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md)
- [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md](deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md)
- [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md](deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md)
- [deployment/ros_and_optimization.md](deployment/ros_and_optimization.md)
- [deployment/ur5_control_guide.md](deployment/ur5_control_guide.md)
- [product/figure_03_cost_generation_and_product_route.md](product/figure_03_cost_generation_and_product_route.md)

</details>



This page covers the integration of Vision-Language-Action (VLA) models with robotic middleware, simulation environments, and physical hardware control. It details the transition from high-level neural action generation to low-level motor commands, focusing on ROS2 optimization, UR5 robotic arm control, and advanced sensing integration for sim-to-real transfer.

## 1. ROS2 Integration and System Architecture

In modern robotics, ROS2 has become the de facto standard for R&D, providing a distributed architecture for algorithm verification [deployment/ros_and_optimization.md:11-14](). For VLA deployment, the primary challenge is maintaining real-time performance while handling high-bandwidth multimodal data.

### 1.1 Middleware Optimization (DDS & Zero-Copy)
ROS2 utilizes **DDS (Data Distribution Service)** as its middleware. To achieve the sub-millisecond latencies required for high-frequency control (500Hz+), several tuning strategies are employed:
*   **Quality of Service (QoS)**: `BEST_EFFORT` reliability is preferred to prioritize low latency over guaranteed delivery, with `KEEP_LAST(1)` history to ensure only the most recent observation or action is processed [deployment/ros_and_optimization.md:22-24]().
*   **Zero-Copy Transport**: High-resolution 1080p images are transferred via **Iceoryx (Shared Memory)** to avoid the overhead of serialization and multiple memory copies [deployment/ros_and_optimization.md:27-30]().
*   **Component Containers**: Nodes are compiled as shared libraries and loaded into a single process, allowing communication via pointer passing (In-process communication) [deployment/ros_and_optimization.md:32-34]().

### 1.2 Real-Time Execution
Standard ROS2 executors can introduce jitter. For deterministic control, VLA systems often use the `rclcpp::WaitSet` model to manually poll for messages and control the execution order of callbacks [deployment/ros_and_optimization.md:41-43]().

### 1.3 System Data Flow: VLA to Robot Control

The following diagram illustrates the flow from visual/tactile perception through the VLA model to the physical UR5 controller using the `ur_rtde` interface.

**VLA Control Pipeline Architecture**
```mermaid
graph TD
    subgraph "Perception Space"
        CAM["Camera (1080p)"]
        TAC["SuperTac (Multimodal)"]
        IMU["IMU/Proprioception"]
    end

    subgraph "VLA Brain (4090/Orin)"
        VLM["VLM Backbone (e.g. PaliGemma)"]
        DIFF["Diffusion/Flow Head"]
        CHUNKER["Action Chunker"]
    end

    subgraph "Cerebellum (Real-time Controller)"
        RTDE["ur_rtde Interface"]
        SERVO["servoJ() Loop (125-500Hz)"]
        SAFETY["Safety Decorator"]
    end

    CAM -->|"Zero-Copy (Iceoryx)"| VLM
    TAC -->|"DDS Unicast"| VLM
    IMU --> VLM
    VLM --> DIFF
    DIFF --> CHUNKER
    CHUNKER -->|"Action Chunk [16 steps]"| RTDE
    RTDE --> SERVO
    SERVO -->|"Joint Commands"| SAFETY
    SAFETY -->|"Safe Rads"| ROBOT["UR5 Arm"]

    style VLM stroke-width:2px
    style RTDE stroke-width:2px
```
Sources: [deployment/ros_and_optimization.md:27-35](), [deployment/ur5_control_guide.md:114-133](), [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:21-29]()

---

## 2. Robot Control: UR5 and Real-Time Interfaces

For Universal Robots (UR) platforms, the `ur_rtde` library is recommended over ROS drivers for VLA tasks due to its lower latency (~2ms) and direct access to the Real-Time Data Exchange (RTDE) protocol [deployment/ur5_control_guide.md:4-12, 123-128]().

### 2.1 Control Modes
*   **`moveJ`/`moveL`**: Used for coarse movements or resetting to a home position [deployment/ur5_control_guide.md:90-112]().
*   **`servoJ`**: The critical function for VLA deployment. It allows the robot to follow a target joint configuration within a specific time step (`dt`), typically 8ms to 20ms [deployment/ur5_control_guide.md:114-130]().
*   **`speedJ`**: Velocity-based control, used when the model outputs delta-velocities rather than absolute poses [deployment/ur5_control_guide.md:184-186]().

### 2.2 Safety and Robustness
To prevent hardware damage during VLA inference (which may produce "jittery" or out-of-bounds actions), a **Safety Decorator** pattern is implemented in Python to enforce joint limits and velocity caps [deployment/ros_and_optimization.md:195-215]().

**Implementation Entity Mapping**
| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `RTDEControlInterface` | [deployment/ur5_control_guide.md:75]() | Main control handle for UR hardware |
| `servoJ()` | [deployment/ur5_control_guide.md:128]() | Real-time position tracking function |
| `BaseRobot` (ABC) | [deployment/ros_and_optimization.md:146]() | Interface for sim-to-real abstraction |
| `enforce_safety_limits` | [deployment/ros_and_optimization.md:200]() | Decorator for clipping actions and velocities |

Sources: [deployment/ur5_control_guide.md:75-130](), [deployment/ros_and_optimization.md:141-215]()

---

## 3. Simulation and Sim-to-Real Strategies

Simulation environments like MuJoCo, Isaac Sim, and Genesis are used for data generation and policy validation.

### 3.1 Simulation Benchmarks
*   **LIBERO**: Frequently used for spatial and long-horizon task evaluation [deployment/community_field_notes_github.md:62, 111]().
*   **MuJoCo**: Version 3.3.2 is often specified to avoid color rendering discrepancies that affect visual encoders [deployment/community_field_notes_github.md:92]().

### 3.2 Key Transfer Strategies
*   **Action Normalization**: Mismatches in gripper normalization (e.g., LIBERO [-1, 1] vs. training [0, 1]) are common failure modes [deployment/community_field_notes_github.md:114-115]().
*   **Domain Randomization**: Adjusting lighting, textures, and camera angles in Isaac Sim to improve the robustness of vision encoders [deployment/community_field_notes_github.md:40-43]().
*   **Action Chunking**: Executing the full 16-step chunk from models like GR00T or Pi0, rather than just the first step, can improve performance on tasks like LIBERO-Spatial from 90% to 96% [deployment/community_field_notes_github.md:104-109]().

---

## 4. Advanced Sensing for VLA Engineering

VLA models are increasingly moving beyond pure vision to incorporate high-frequency tactile and vibration data.

### 4.1 Multimodal Tactile Integration
Systems like **SuperTac + DOVE** integrate UV/VIS/NIR/MIR imaging with triboelectric and IMU sensors into a 1mm skin [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:9, 32-34]().
*   **DOVE (8.5B)**: A tactile language model that translates raw sensor data into semantic descriptions, allowing the VLA brain to reason about "slippage" or "material texture" [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:60-65]().

### 4.2 High-Fidelity Vibration Detection
Hyperpacked piezocapacitive arrays provide 80–5,000 Hz frequency response for detecting contact events and slip phases [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md:8]().

**Sensing Implementation Checklist**
*   **Temporal Alignment**: Ensuring vision and tactile timestamps match within 1-2 frames to prevent "contact phase" drift [deployment/perception/README.md:44]().
*   **Mode Switching**: Designing protocols to toggle between "Touch mode" (internal LEDs on for texture) and "Vision mode" (LEDs off for external color) [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:43-47]().

Sources: [deployment/perception/README.md:40-48](), [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:9-65](), [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md:8-66]()

---

## 5. RVIZ for VLA Debugging

RVIZ serves as the primary visualization tool for debugging coordinate drifts and temporal misalignments.
*   **TF Trees**: Used to verify "Eye-in-Hand" vs "Eye-to-Hand" calibration [deployment/perception/README.md:24]().
*   **Action Visualization**: Plotting the predicted 16-step action chunk as a ghost trajectory in RVIZ allows engineers to detect "Parkinson's jitter" or incorrect delta-pose transforms before real-robot execution [deployment/community_field_notes_github.md:62, 106]().

Sources: [deployment/perception/README.md:22-24](), [deployment/community_field_notes_github.md:104-110]()

---

# Page: Community Field Notes and Failure Modes

# Community Field Notes and Failure Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [collected_urls.json](collected_urls.json)
- [deployment/README.md](deployment/README.md)
- [deployment/community_field_notes_english.md](deployment/community_field_notes_english.md)
- [deployment/community_field_notes_github.md](deployment/community_field_notes_github.md)
- [deployment/community_field_notes_xiaohongshu.md](deployment/community_field_notes_xiaohongshu.md)
- [deployment/pi0_deployment.md](deployment/pi0_deployment.md)
- [memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md](memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md)
- [memory/blog/archives/xiaohongshu-community/2026-04-24-auto-skipped.md](memory/blog/archives/xiaohongshu-community/2026-04-24-auto-skipped.md)
- [memory/blog/archives/xiaohongshu-community/2026-04-28-auto.md](memory/blog/archives/xiaohongshu-community/2026-04-28-auto.md)
- [memory/blog/archives/xiaohongshu-community/collected_urls.json](memory/blog/archives/xiaohongshu-community/collected_urls.json)
- [theory/README.md](theory/README.md)

</details>



This page synthesizes field intelligence from Chinese (Xiaohongshu), English (HuggingFace/Discord), and GitHub Issues communities. It provides a technical post-mortem of VLA deployment failures and successful training recipes that often deviate from published paper results.

## 1. Core Training Recipes and Hyperparameters

Community validation reveals that successful VLA fine-tuning requires specific hyperparameter ranges and data consistency rules that are frequently omitted in academic abstracts.

### 1.1 Validated Hyperparameter Sets
Based on cross-team verification, the following configurations are considered "stable" for small-to-medium scale deployments:

| Model | Min Data | Learning Rate | Batch Size | Key Tuning Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **ACT** | 50 episodes | 1e-5 to 5e-5 | 8-32 | Use `temporal_ensemble` for smoothing [deployment/community_field_notes_xiaohongshu.md:79-88]() |
| **SmolVLA** | 50-75 episodes | 4e-5 | 64 | Freeze backbone, train expert head [deployment/community_field_notes_xiaohongshu.md:95-107]() |
| **π0 (OpenPI)** | 100+ episodes | 1e-4 | 8+ | Predict **Absolute** values, not Delta [deployment/community_field_notes_xiaohongshu.md:111-124]() |

### 1.2 Data Consistency Rules
*   **75 Clean > 81 Mixed**: One of the most critical findings is that data consistency outweighs volume. Mixed strategies (e.g., adding "nudge" tricks to some trajectories but not others) introduce multi-modal noise that causes the model to vibrate between modes [deployment/community_field_notes_english.md:43-43]().
*   **Absolute vs. Delta**: While some simulators favor delta actions, community consensus for real-world π0 and ACT deployments strongly favors **absolute joint/EEF positions**. Delta-based models struggle to recover from compounding errors [deployment/community_field_notes_xiaohongshu.md:121-121]().

Sources: [deployment/community_field_notes_xiaohongshu.md:79-124](), [deployment/community_field_notes_english.md:27-43]()

---

## 2. Technical Failure Modes (The F-Taxonomy)

The following diagram maps common failure symptoms to their underlying code-level root causes.

### VLA Failure Root Cause Mapping
```mermaid
graph TD
    subgraph Symptoms ["Observed Failure Symptoms"]
        S1["'Parkinson's' Jitter (High-Freq Shaking)"]
        S2["The 'L-Problem' (Instruction Ignored)"]
        S3["Action Drift (Consistent Bias)"]
        S4["Model 'Blindness' (Visual Regression)"]
    end

    subgraph CodeEntities ["Code-Level Root Causes"]
        E1["stats.json Mismatch"]
        E2["Language Decoupling (LLM Forgetting)"]
        E3["Vision Encoder Unfreezing"]
        E4["Temporal Ensemble Latency"]
    end

    S1 --> E1
    S1 --> E4
    S2 --> E2
    S3 --> E1
    S4 --> E3

    E1 --- F1["denormalize() in policy.py"]
    E2 --- F2["language_model.model key mismatch"]
    E3 --- F3["backbone.train() vs backbone.eval()"]
    E4 --- F4["action_chunking logic"]
```
Sources: [deployment/community_field_notes_xiaohongshu.md:20-73](), [deployment/community_field_notes_github.md:51-57]()

### 2.1 The 'Stats.json' Silent Killer
A common failure in `lerobot` and `openpi` occurs when the `stats.json` (containing mean/std for action normalization) does not perfectly match the deployment environment's calibration. This leads to:
*   **Symptom**: The robot moves correctly in direction but stops short or overshoots significantly.
*   **Root Cause**: Using normalization statistics from a different dataset or failing to update stats after changing the gripper's physical range [deployment/community_field_notes_english.md:32-32]().

### 2.2 The 'L-Problem' (Language Decoupling)
Industrial testing of π0 and other VLAs indicates that the "Language" component often becomes decoupled from "Action" during fine-tuning.
*   **Observation**: Changing the text prompt (e.g., "Pick up red ball" vs. "Pick up blue cube") results in the exact same physical action [deployment/community_field_notes_xiaohongshu.md:165-167]().
*   **Cause**: High-capacity vision towers dominate the hidden state, and the action head learns to ignore the text tokens if the training data lacks enough linguistic variety (e.g., all training episodes use the same instruction) [deployment/community_field_notes_xiaohongshu.md:54-54]().

---

## 3. Hardware-Specific Implementation Notes

### 3.1 Brain-Cerebellum Split Architecture
To achieve 50Hz control with 3B+ parameter models (like π0), a split architecture is mandatory.

```mermaid
graph LR
    subgraph Brain ["'Brain' (High-Perf Server)"]
        Server["openpi.serving.server"]
        GPU["RTX 4090 / A100"]
        Model["VLA Model (3B+)"]
        Server --> Model
    end

    subgraph Cerebellum ["'Cerebellum' (Robot Client)"]
        Client["openpi.serving.client"]
        Cam["4-Camera Setup (RealSense)"]
        Motor["Motor Controller (ROS2/CAN)"]
        Client --> Motor
        Cam --> Client
    end

    Client <-->|WebSocket / LAN| Server
```
Sources: [deployment/pi0_deployment.md:118-129](), [deployment/pi0_deployment.md:131-153]()

### 3.2 Thermal and Mechanical Drift
*   **Thermal Drift**: VLA models trained on "cold" robots often fail after 10 minutes of operation as motors heat up and joint resistance changes.
*   **Fix**: Community recommendation is a 10-minute "warm-up" routine before critical evaluation to stabilize the hardware state [deployment/community_field_notes_xiaohongshu.md:27-27]().
*   **USB Bandwidth**: In 4-camera setups (Wrist L/R + High + Low), frame drops occur if all cameras share a single USB root hub. Independent PCIe USB controllers are required to maintain the sync needed for VLA inputs [deployment/pi0_deployment.md:231-233]().

---

## 4. Community Benchmarking vs. Paper Claims

There is a documented "Reality Gap" between published success rates and community reproductions.

| Benchmark | Paper Claim | Community Repro | Primary Reason for Drop |
| :--- | :--- | :--- | :--- |
| **OpenVLA (LIBERO)** | 85.7% | 62.6% | Evaluation code vs. Real-world physics [deployment/community_field_notes_xiaohongshu.md:31-31]() |
| **π0 (DROID)** | 90%+ | ~42.3% | PaliGemma semantic weakness in OOD tasks [deployment/community_field_notes_english.md:33-33]() |
| **LingBot-VLA** | SOTA | ~20-55% | Training instability and L1/L2 loss choice [deployment/community_field_notes_xiaohongshu.md:89-100]() |

Sources: [deployment/community_field_notes_xiaohongshu.md:31-31](), [deployment/community_field_notes_english.md:33-33](), [deployment/community_field_notes_github.md:71-73]()

---

# Page: Hardware Ecosystem: Robots, Hands, and Sensors

# Hardware Ecosystem: Robots, Hands, and Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/BOOK.md](book/BOOK.md)
- [deployment/dexterous_hand_wuji.md](deployment/dexterous_hand_wuji.md)
- [deployment/optimus_hand_v2.md](deployment/optimus_hand_v2.md)
- [deployment/robot_hardware_selection_pricing.md](deployment/robot_hardware_selection_pricing.md)
- [product/README.md](product/README.md)
- [product/arms.md](product/arms.md)
- [product/do_we_need_humanoid_robots.md](product/do_we_need_humanoid_robots.md)
- [product/grippers.md](product/grippers.md)
- [product/hands.md](product/hands.md)
- [product/humanoids.md](product/humanoids.md)
- [product/mobile_bases.md](product/mobile_bases.md)
- [product/pmf_for_embodied_robotics.md](product/pmf_for_embodied_robotics.md)
- [product/sensors.md](product/sensors.md)

</details>



This page provides a high-level technical overview of the hardware ecosystem supported by the VLA-Handbook. It covers the full physical stack—from humanoid bodies and mobile bases to the End-of-Arm Tooling (EOAT) including dexterous hands, parallel grippers, and multi-modal tactile sensors. 

The repository organizes hardware information within the `product/` directory (11 files) and specific deployment guides in `deployment/`. This section serves as the entry point for understanding how VLA models interface with the physical world.

## The Hardware Hierarchy and Code Mapping

The following diagram bridges the "Natural Language Space" of hardware components to the "Code Entity Space" within the repository, focusing on how different hardware classes are represented and controlled.

**Diagram 1: Hardware-to-Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        H1["Humanoid Platform"]
        DH["Dexterous Hand"]
        TS["Tactile Sensor"]
        MA["Manipulator Arm"]
    end

    subgraph "Code Entity Space (product/ & deployment/)"
        direction TB
        URDF["URDF/MJCF Models"]
        SDK["wujihandros2 / wujihandpy"]
        DRV["EtherCAT / CAN / TPDO Protocols"]
        SIM["Xense_Sim (Isaac Sim)"]
        
        subgraph "Hardware Controllers"
            PI0["openpi.serving.server"]
            AVP["wuji-retargeting (AVP)"]
        end
    end

    H1 -->|Represented by| URDF
    DH -->|Controlled via| SDK
    DH -->|Communication| DRV
    TS -->|Simulated in| SIM
    MA -->|Action Stream| PI0
    DH -->|Teleop| AVP
```
Sources: [product/README.md:1-24](), [deployment/dexterous_hand_wuji.md:63-73](), [product/sensors.md:42-47]()

---

## 1. Dexterous Hands: Wuji, Optimus V2, and Tendon-Driven Designs
Dexterous hands are the primary execution units for complex VLA tasks. The handbook categorizes hands by their actuation lineages: **Integrated Direct-Drive** (e.g., Wuji 20-DOF) and **Tendon-Driven** (e.g., Tesla Optimus V2, Shadow Hand).

*   **Wuji Hand (20-DOF):** Features a "fully independent drive" system using motors, planetary gearsets, and bevel gears embedded directly in the finger joints [deployment/dexterous_hand_wuji.md:31-50](). It supports 1000Hz real-time feedback via the TPDO protocol [deployment/dexterous_hand_wuji.md:70-73]().
*   **Optimus V2 (22-DOF):** Utilizes a tendon-driven, under-actuated design with 17 actuators located in the forearm [deployment/optimus_hand_v2.md:6-10](). It relies on passive extension via O-rings and active flexion via Dyneema cables [deployment/optimus_hand_v2.md:17-24]().
*   **Comparison:** Direct-drive systems offer higher linearity and lower latency for VLA models, while tendon-driven designs achieve higher bio-mimicry and impact resistance [deployment/robot_hardware_selection_pricing.md:15-33]().

For details, see [Dexterous Hands: Wuji, Optimus V2, Shadow, and More](#4.1).

**Sources:** [deployment/dexterous_hand_wuji.md:1-50](), [deployment/optimus_hand_v2.md:1-30](), [deployment/robot_hardware_selection_pricing.md:9-50]()

---

## 2. Tactile Sensors: Visuo-Tactile, Magnetic, and ITPU Arrays
Tactile sensing is critical for resolving "visual occlusion" and achieving "delicate manipulation" in VLA closed-loop control [deployment/robot_hardware_selection_pricing.md:51-53]().

*   **Visuo-Tactile (Optical):** Sensors like **GelSight Mini** and **Daimon DM-Tac** use internal cameras to capture gel deformation at micron-level resolution [product/sensors.md:50-61]().
*   **Magnetic/ITPU Arrays:** **Xela uSkin** (magnetic) and **Parsen/PaXini** (ITPU) provide flexible, thin skins capable of 3-axis force sensing with high response frequencies (~1000Hz) [product/sensors.md:141-151](), [product/sensors.md:191-194]().
*   **Multi-modal Platforms:** The **XENSE-G1** series offers high-density sensing (50,000 points/cm²) and Wedge Shape (WS) variants for narrow-space operations [product/sensors.md:9-29]().

For details, see [Tactile Sensors: GelSight, DIGIT, uSkin, and More](#4.2).

**Sources:** [product/sensors.md:1-195](), [deployment/robot_hardware_selection_pricing.md:51-71]()

---

## 3. Humanoid Platforms, Arms, Grippers, and Mobile Bases
This section covers the "body" of the robot and simpler end-effectors used in mobile manipulation.

*   **Humanoid Platforms:** Includes **Tesla Optimus**, **Figure 02/03**, and the highly competitive **Unitree G1** (99k RMB) [product/humanoids.md:13-46](). The handbook includes Product-Market Fit (PMF) analysis debating the ROI of humanoid vs. wheeled forms [product/do_we_need_humanoid_robots.md:1-41]().
*   **Robotic Arms:** Covers research standards like the **WidowX 250** (ALOHA setup) and **UR5e**, as well as force-control leaders like **Franka Emika Research 3** [product/arms.md:3-65]().
*   **Parallel Grippers:** Highlights the industrial standard **Robotiq 2F-85** and high-precision alternatives like the **Daimon DM-Tac G** visuo-tactile gripper [product/grippers.md:5-30]().
*   **Mobile Bases:** Features the **AgileX LIMO/Scout** and the **Unitree Go2** quadruped used as a high-mobility base [product/mobile_bases.md:5-16]().

For details, see [Humanoid Platforms, Arms, Grippers, and Mobile Bases](#4.3).

**Sources:** [product/humanoids.md:1-86](), [product/arms.md:1-100](), [product/grippers.md:1-30](), [product/mobile_bases.md:1-21]()

---

## EOAT and Hardware Integration Architecture

The interaction between the VLA policy and hardware is managed through a "Brain-Cerebellum" split, where the high-level policy (Brain) generates action chunks that the low-level controller (Cerebellum) executes on specific hardware drivers.

**Diagram 2: EOAT Integration Pipeline**

```mermaid
graph LR
    subgraph "Action Generation"
        VLA["VLA Policy (π0/RT-2)"]
        CHUNKS["Action Chunks (HDF5/RLDS)"]
    end

    subgraph "Cerebellum (Deployment Layer)"
        ROS["ROS2 Node / Controller"]
        CALIB["Calibration (Hand-Eye/Zero)"]
        INTERP["Linear Interpolation"]
    end

    subgraph "Physical Hardware (EOAT)"
        WUJI["Wuji (1000Hz TPDO)"]
        ROBOTIQ["Robotiq (Modbus/RTU)"]
        GELSIGHT["GelSight (OpenCV/PyTouch)"]
    end

    VLA --> CHUNKS
    CHUNKS --> ROS
    ROS --> CALIB
    CALIB --> INTERP
    INTERP --> WUJI
    INTERP --> ROBOTIQ
    GELSIGHT -->|Feedback| VLA
```
Sources: [deployment/dexterous_hand_wuji.md:70-73](), [product/grippers.md:5-13](), [product/sensors.md:132-135]()

### Hardware Selection Matrix
| Category | High Performance | High Cost-Effectiveness | Research Standard |
| :--- | :--- | :--- | :--- |
| **Dexterous Hand** | Shadow Hand [product/hands.md:5-11]() | Agibot OmniHand [product/hands.md:29-35]() | Wonik Allegro [product/hands.md:57-63]() |
| **Tactile Sensor** | Daimon DM-Tac [product/sensors.md:74-81]() | Meta DIGIT [product/sensors.md:124-135]() | GelSight Mini [product/sensors.md:54-61]() |
| **Robotic Arm** | Franka Research 3 [product/arms.md:57-64]() | UFACTORY xArm 6 [product/arms.md:49-55]() | WidowX 250 [product/arms.md:3-7]() |

**Sources:** [product/hands.md:1-86](), [product/sensors.md:1-195](), [product/arms.md:1-123]()

---

# Page: Dexterous Hands: Wuji, Optimus V2, Shadow, and More

# Dexterous Hands: Wuji, Optimus V2, Shadow, and More

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/BOOK.md](book/BOOK.md)
- [deployment/camera_calibration_eye_in_hand.md](deployment/camera_calibration_eye_in_hand.md)
- [deployment/dexterous_hand_applications.md](deployment/dexterous_hand_applications.md)
- [deployment/dexterous_hand_communication_deployment.md](deployment/dexterous_hand_communication_deployment.md)
- [deployment/dexterous_hand_data_collection.md](deployment/dexterous_hand_data_collection.md)
- [deployment/dexterous_hand_wuji.md](deployment/dexterous_hand_wuji.md)
- [deployment/end_effector_control.md](deployment/end_effector_control.md)
- [deployment/gello_deployment.md](deployment/gello_deployment.md)
- [deployment/multimodal_data_synchronization.md](deployment/multimodal_data_synchronization.md)
- [deployment/optimus_hand_v2.md](deployment/optimus_hand_v2.md)
- [deployment/robot_hardware_selection_pricing.md](deployment/robot_hardware_selection_pricing.md)
- [product/README.md](product/README.md)
- [product/grippers.md](product/grippers.md)
- [product/hands.md](product/hands.md)
- [product/sensors.md](product/sensors.md)

</details>



This page provides a technical deep dive into the hardware architecture, communication protocols, and deployment pipelines for multi-fingered dexterous hands. It covers the spectrum from integrated direct-drive systems like the Wuji hand to tendon-driven designs like Tesla's Optimus V2 and the Shadow Hand, emphasizing their integration into Vision-Language-Action (VLA) models.

## 1. Hardware Architecture and Actuation Lineages

In the context of VLA research, the choice of a dexterous hand dictates the complexity of the action space and the quality of demonstration data. Hardware designs are categorized by their power transmission methods.

### 1.1 Integrated Direct-Drive / Quasi-Direct-Drive
*   **Examples**: Wuji (舞肌), Sharpa Wave, Tesla Optimus Hand (V3 concepts), Agibot OmniHand [deployment/robot_hardware_selection_pricing.md:15-16]().
*   **Mechanism**: Motors are embedded directly into the phalanges or joints via planetary reducers or gears [deployment/robot_hardware_selection_pricing.md:17-17]().
*   **VLA Impact**: High transparency with minimal hysteresis makes these systems ideal for 1000Hz real-time closed-loop control [deployment/robot_hardware_selection_pricing.md:19-20]().

### 1.2 Tendon-Driven (Pull-Wire)
*   **Examples**: Shadow Hand, Optimus V2, LEAP Hand, Wonik Allegro [deployment/robot_hardware_selection_pricing.md:24-25]().
*   **Mechanism**: Motors are concentrated in the palm or forearm, pulling joints via high-strength fibers (Dyneema/Vectran) or steel cables [deployment/robot_hardware_selection_pricing.md:26-26](), [deployment/optimus_hand_v2:24-24]().
*   **VLA Impact**: Provides biomimetic form factors with passive compliance, but introduces non-linear friction and creep that complicates modeling [deployment/robot_hardware_selection_pricing.md:28-31]().

### 1.3 Under-actuated Designs (Optimus V2 Case Study)
The Tesla Optimus V2 hand utilizes a tendon-driven, under-actuated architecture to balance complexity and weight.
*   **DoF vs. Actuators**: 22 Degrees of Freedom (DoF) driven by only 17 linear actuators located in the forearm [deployment/optimus_hand_v2:7-9]().
*   **Passive Extension**: Fingers lack active extension tendons. Instead, they rely on **O-rings** or rubber elastic components for passive return [deployment/optimus_hand_v2:18-19]().
*   **Coupling**: Special anchor points allow multiple actuators to contribute to a single flexion torque, increasing grip strength [deployment/optimus_hand_v2:13-15]().

**Sources**: [deployment/robot_hardware_selection_pricing.md:11-50](), [deployment/optimus_hand_v2:1-30](), [deployment/dexterous_hand_wuji.md:10-12]()

---

## 2. Technical Deep Dive: Wuji Hand (20-DOF)

The Wuji Hand (无极手) represents the "Integrated Drive" lineage, featuring 20 independent degrees of freedom without tendons [deployment/dexterous_hand_wuji.md:1-10]().

### 2.1 Mechanical Components
The hand integrates four key mechanical pillars into the phalanges:
1.  **Four-bar Linkage**: Couples joint movement for adaptive grasping [deployment/dexterous_hand_wuji.md:39-41]().
2.  **Planetary Gear**: High power density in a small volume [deployment/dexterous_hand_wuji.md:42-44]().
3.  **Bevel Gear**: Changes transmission direction to fit longitudinal motors into transverse joints [deployment/dexterous_hand_wuji.md:45-47]().
4.  **Inner Runner BLDC + Encoder**: Provides low inertia and high-resolution feedback for 1000Hz loops [deployment/dexterous_hand_wuji.md:48-49]().

### 2.2 Control and Dynamics
The Wuji hand follows a biomimetic torque/velocity distribution:
*   **Proximal Joints**: High torque, low speed for load-bearing [deployment/dexterous_hand_wuji.md:27-27]().
*   **Distal Joints**: Low torque, high speed for fine adjustment [deployment/dexterous_hand_wuji.md:28-28]().

**Sources**: [deployment/dexterous_hand_wuji.md:1-58](), [deployment/dexterous_hand_applications.md:7-15]()

---

## 3. Communication Protocols and Deployment Pipeline

The "Brain-Cerebellum" architecture separates high-level VLA reasoning from low-level deterministic motor control.

### 3.1 Data Flow Diagram: VLA to Hardware
The following diagram maps the transition from Natural Language/Vision space to specific code entities and hardware protocols.

**VLA Control Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["'Pick up the bottle'"]
    end

    subgraph "Decision Layer (DecisionLayer)"
        VLA_Model["VLA Policy Model (scripts/launch_nodes.py)"]
        RT_Inference["gRPC Inference Server (4090/H100)"]
    end

    subgraph "Middleware Layer (MiddlewareLayer)"
        ROS2_Node["wujihandros2 (1000Hz Publisher)"]
        Sync["Multimodal Sync (multimodal_data_synchronization.md)"]
    end

    subgraph "Execution Layer (ExecutionLayer)"
        TPDO_Protocol["TPDO / EtherCAT (1ms Latency)"]
        Motor_Driver["MotorDriver (C/C++)"]
    end

    Instruction --> VLA_Model
    VLA_Model <--> RT_Inference
    VLA_Model --> ROS2_Node
    ROS2_Node --> Sync
    Sync --> TPDO_Protocol
    TPDO_Protocol --> Motor_Driver
```
**Sources**: [deployment/end_effector_control.md:11-54](), [deployment/end_effector_control.md:63-97](), [deployment/dexterous_hand_wuji.md:65-71]()

### 3.2 Key Software Entities
| Entity | Role | File Path |
| :--- | :--- | :--- |
| `wujihandros2` | ROS 2 driver supporting 1000Hz feedback | [deployment/dexterous_hand_wuji.md:65-66]() |
| `wujihandpy` | Python SDK for high-level control | [deployment/dexterous_hand_wuji.md:66-66]() |
| `AdaptiveOptimizerAnalytical` | Retargeting algorithm for AVP | [deployment/dexterous_hand_wuji.md:71-72]() |
| `ur_rtde` | Real-time Data Exchange for UR5/Hands | [deployment/gello_deployment.md:194-195]() |
| `TPDO Protocol` | 1ms latency state feedback protocol | [deployment/dexterous_hand_wuji.md:71-71]() |

---

## 4. Data Collection and Retargeting

High-quality data for dexterous hands requires mapping human hand movements (21+ DoF) to robot hand joints (e.g., 20-DoF Wuji or 16-DoF LEAP).

### 4.1 Acquisition Routes
1.  **Expert Teleoperation**: Using Apple Vision Pro (AVP) or Manus gloves with retargeting [deployment/dexterous_hand_data_collection.md:27-30]().
2.  **GELLO (Low-cost)**: A 3D-printed master arm with Dynamixel motors (XM430/XL330) for 1:1 joint mapping [deployment/gello_deployment.md:120-145]().
3.  **Bootstrap (Filtered Play)**: Using existing models like OpenVLA for exploration with human intervention [deployment/dexterous_hand_data_collection.md:37-40]().

### 4.2 Retargeting Implementation
The `wuji-retargeting` system uses the `AdaptiveOptimizerAnalytical` algorithm to handle specific modes:
*   **Pinch Mode**: Prioritizes fingertip distance for precision tasks [deployment/dexterous_hand_applications.md:32-32]().
*   **Grasp Mode**: Prioritizes palm envelope for stability [deployment/dexterous_hand_applications.md:32-32]().
*   **Velocity Regularization**: Adds a penalty term $\lambda ||q - q_{prev}||^2$ to ensure smooth, physical motions in the training data [deployment/dexterous_hand_applications.md:33-33]().

**Data-to-Hardware Pipeline**
```mermaid
graph LR
    subgraph "Expert Input"
        AVP["Apple Vision Pro (VisionOS)"]
        Glove["Manus Glove"]
    end

    subgraph "Retargeting (wuji-retargeting)"
        IK["Inverse Kinematics (IK)"]
        Mapping["AdaptiveOptimizerAnalytical"]
    end

    subgraph "Data Storage"
        HDF5["HDF5 / RLDS (Episode/Timestep)"]
    end

    subgraph "Hardware"
        Wuji["Wuji Hand (20-DOF)"]
    end

    AVP --> IK
    Glove --> Mapping
    IK --> Mapping
    Mapping --> HDF5
    HDF5 --> Wuji
```
**Sources**: [deployment/dexterous_hand_data_collection.md:59-62](), [deployment/dexterous_hand_applications.md:28-34](), [deployment/gello_deployment.md:123-148]()

---

## 5. Tactile Sensing and Closed-Loop Control

Tactile feedback is critical for resolving visual occlusion and ensuring grasp stability.

### 5.1 Sensing Lineages
| Lineage | Examples | Pros | Cons |
| :--- | :--- | :--- | :--- |
| **Visuo-tactile** | GelSight, DIGIT, Daimon | Micron-level resolution, topology mapping | Large volume, gel wear [deployment/robot_hardware_selection_pricing.md:55-59]() |
| **Electronic Array** | Xela uSkin, ITPU (Parsen) | Thin, kHz response, full-hand coverage | Lower resolution than vision [deployment/robot_hardware_selection_pricing.md:61-65]() |
| **ITPU (Hall Array)** | PaXini | Best balance of cost, size, and 6D force | - [product/sensors.md:192-192]() |

### 5.2 The "RM-in-loop" Strategy
Inspired by DYNA, the Reward Model (RM) acts as a quality filter for streaming deployment data [deployment/dexterous_hand_data_collection.md:88-90]().
*   **Progress Head**: Estimates task completion stage [deployment/dexterous_hand_data_collection.md:114-114]().
*   **Recoverability Head**: Determines if a "slip" or "jam" state can be corrected [deployment/dexterous_hand_data_collection.md:116-116]().
*   **Tactile Proxies**: In the absence of sensors, `motor_current` or `joint_effort` serve as proxies for contact detection [deployment/dexterous_hand_data_collection.md:104-105]().

**Sources**: [product/sensors.md:175-195](), [deployment/robot_hardware_selection_pricing.md:51-71](), [deployment/dexterous_hand_data_collection.md:88-151]()

---

# Page: Tactile Sensors: GelSight, DIGIT, uSkin, and More

# Tactile Sensors: GelSight, DIGIT, uSkin, and More

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deployment/perception/README.md](deployment/perception/README.md)
- [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md](deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md)
- [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md](deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md)
- [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md](deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md)
- [product/README.md](product/README.md)
- [product/figure_03_cost_generation_and_product_route.md](product/figure_03_cost_generation_and_product_route.md)
- [product/grippers.md](product/grippers.md)
- [product/hands.md](product/hands.md)
- [product/sensors.md](product/sensors.md)
- [theory/tactile/README.md](theory/tactile/README.md)
- [theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md](theory/tactile/active_tactile_exploration_rigid_body_pose_shape_eig_2026.md)
- [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md](theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md)

</details>



This page provides a technical deep dive into the tactile sensing ecosystem for VLA (Vision-Language-Action) systems. It covers the hardware specifications, transduction principles, and integration pipelines for visuo-tactile, magnetic, and piezocapacitive sensors, alongside simulation tools and mass-production trade-offs.

## 1. Visuo-Tactile Sensors: High-Resolution Surface Topology

Visuo-tactile sensors utilize internal cameras to capture the deformation of an elastomer (gel) in contact with objects, providing micron-level 3D surface reconstruction [product/sensors.md:52-53]().

### 1.1 GelSight and DIGIT Families
*   **GelSight Mini**: A compact (32mm x 28mm) plug-and-play research sensor providing micron-level resolution at >30Hz for 3D maps [product/sensors.md:54-61]().
*   **DIGIT**: An open-source, low-cost sensor designed by Meta AI, featuring the **PyTouch SDK** for machine learning integration [product/sensors.md:124-135](). The **Digit 360** version achieves up to 8.3 million taxels [product/sensors.md:130-130]().
*   **DM-Tac (Daimon)**: High-frequency (120Hz) optical tactile sensors. The **DM-Tac W** series provides >40,000 sensing units/cm² [product/sensors.md:74-79]().

### 1.2 Advanced Optical Architectures
*   **9DTact**: An ultra-compact design (22% the size of DTact) capable of estimating 6D force/torque (1D normal + 2D shear + 3D torque) using a neural network trained on 100k+ data pairs [product/sensors.md:98-106]().
*   **Tac3D**: Uses **Virtual Binocular Vision** via mirror reflection to solve depth perception challenges in traditional monocular tactile sensors [product/sensors.md:118-120]().
*   **SuperTac + DOVE**: A biomimetic 1mm skin that expands visuo-tactile sensing to **multispectral imaging** (UV/VIS/NIR/MIR) combined with triboelectric and IMU data [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:9-9](). It utilizes the **DOVE (8.5B)** tactile language model for semantic reasoning [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:61-61]().

**Visuo-Tactile Data Flow**
```mermaid
graph TD
    subgraph "Hardware_Space"
        A["Internal_LEDs"] -- "Illumination" --> B["Gel_Elastomer"]
        C["Object_Contact"] -- "Deformation" --> B
        B -- "Optical_Signal" --> D["CMOS_Camera"]
    end

    subgraph "Code_Entity_Space"
        D -- "Raw_Frames" --> E["PyTouch_SDK / DOVE_Inference"]
        E -- "Processing" --> F["Marker_Tracking / Depth_Reconstruction"]
        F -- "Tactile_State" --> G["VLA_Policy / Controller"]
    end
    
    style A stroke-dasharray: 5 5
```
Sources: [product/sensors.md:52-135](), [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md:21-29]()

---

## 2. Magnetic and Field-Effect Sensors

Non-optical sensors offer thinner profiles and higher frequency responses by measuring magnetic field changes or capacitive shifts.

*   **Xela uSkin**: A flexible magnetic sensor that measures 3-axis force per taxel with sensitivity <1gf [product/sensors.md:141-151]().
*   **Tashan (他山科技)**: Uses a hybrid analog-digital AI chip and **R-SpiNNaker** architecture. It supports **Proximity Sensing** (0-10cm) based on capacitive field effects [product/sensors.md:156-167]().
*   **Parsen (帕西尼)**: Utilizes **ITPU (Intelligent Tactile Processing Unit)** Hall arrays. The **DexH13** hand integrates hundreds of these units for in-hand manipulation [product/hands.md:45-49]().

---

## 3. High-Density Arrays and Flexible Electronics

Recent research has introduced hyper-packed arrays for vibration and strain detection, critical for slip detection and HMI (Human-Machine Interface).

*   **Hyperpacked Piezocapacitive Arrays**: A self-powered sensor using **PVDF-TrFE** piezoelectric diaphragms to provide a bias field for capacitive sensing [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md:8-8](). It features a **star-shaped support** for in-plane ventilation, achieving a flat frequency response from 80–5,000 Hz [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md:45-53]().
*   **AFM Laser Wearable Strain**: Employs **Laser Direct Writing (LDW)** to fabricate copper crack structures on PDMS/MWCNT substrates [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md:11-16](). It achieves a Gauge Factor of $10^6$ at 80% strain [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md:29-29]().

**Sensing Mechanism to Code Mapping**
```mermaid
graph LR
    subgraph "Sensing_Modality"
        S1["PVDF-TrFE_Diaphragm"]
        S2["Copper_Crack_Layer"]
        S3["ITPU_Hall_Array"]
    end

    subgraph "Software_Implementation"
        S1 -- "80-5000Hz_Signal" --> C1["DSP_Feature_Extraction_STFT"]
        S2 -- "Resistance_Delta" --> C2["HMI_Gesture_Recognition_Module"]
        S3 -- "Magnetic_Flux" --> C3["CoP_Area_Normal_Proxy_Algorithm"]
    end

    C1 --> V["VLA_Observation_Vector"]
    C2 --> V
    C3 --> V
```
Sources: [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md:18-24](), [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md:28-41](), [deployment/perception/README.md:17-17]()

---

## 4. Simulation and Software Ecosystem

To bridge the Sim-to-Real gap, unified platforms provide high-fidelity tactile rendering and benchmark tasks.

### 4.1 UniVTAC Platform
**UniVTAC** is a unified simulation platform built for visuo-tactile manipulation [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:1-6](). It features:
*   **Tactile-Reactive Closed-Loop Control**: Adjusts gripper speed `q_dot` based on minimum tactile depth `d_min` to prevent non-physical penetration [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:56-63]().
*   **UniVTAC Encoder**: A multi-task model trained on Shape Reconstruction (`L_shape`), Contact Loss (`L_contact`), and Pose Loss (`L_pose`) [theory/tactile/univtac_unified_visuo_tactile_simulation_platform_2026.md:65-72]().

### 4.2 Xense_Sim
Based on **NVIDIA Isaac Sim**, Xense_Sim provides high-fidelity simulation of shear (friction) and normal forces for the XENSE sensor series [product/sensors.md:42-47]().

---

## 5. Technology Comparison and Trade-offs

The following table summarizes the primary technology routes for mass production in humanoid robotics.

| Feature | **Visuo-Tactile** (GelSight/Daimon) | **ITPU / Hall Array** (Parsen/PaXini) | **Capacitive/Piezoresistive** | **6D F/T Sensor** |
| :--- | :--- | :--- | :--- | :--- |
| **Resolution** | Micron-level (Extremely High) | High (0.1mm) | Medium/Low | N/A (Single Point) |
| **Response Speed** | 30-120Hz (Camera limited) | ~1000Hz | High | ~1000Hz |
| **Compute Load** | Extremely High (Image Proc) | Low (Digital Out) | Medium | Low |
| **Durability** | Low (Gel wears out) | High (>10M cycles) | Medium | Extremely High |
| **Cost** | High (Camera + Compute) | Low/Medium | High (System integration) | Extremely High |

Sources: [product/sensors.md:171-190]()

---

## 6. Deployment Checklist (Minimal Acceptance)

When deploying tactile sensors in VLA systems, the following five points must be verified [deployment/perception/README.md:40-48]():
1.  **Time Alignment**: Ensure synchronization between vision, tactile, and proprioception to prevent contact phase drift.
2.  **Calibration Uniformity**: Standardize thresholds and units across multiple fingertips.
3.  **Event Replay**: Ability to reconstruct contact, slip, and jam events from logs.
4.  **Control Frequency**: Verify System 0 (reflex layer) jitter is within bounds.
5.  **Failure Dictionary**: Explicitly define and monitor modes such as slip, jam, and over-force.

Sources: [deployment/perception/README.md:40-48]()

---

# Page: Humanoid Platforms, Arms, Grippers, and Mobile Bases

# Humanoid Platforms, Arms, Grippers, and Mobile Bases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [deployment/perception/README.md](deployment/perception/README.md)
- [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md](deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md)
- [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md](deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md)
- [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md](deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md)
- [product/arms.md](product/arms.md)
- [product/do_we_need_humanoid_robots.md](product/do_we_need_humanoid_robots.md)
- [product/figure_03_cost_generation_and_product_route.md](product/figure_03_cost_generation_and_product_route.md)
- [product/humanoids.md](product/humanoids.md)
- [product/mobile_bases.md](product/mobile_bases.md)
- [product/pmf_for_embodied_robotics.md](product/pmf_for_embodied_robotics.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)

</details>



This page provides a technical overview of the physical embodiments supported and analyzed within the VLA-Handbook. It covers the transition from experimental humanoid platforms to mass-produced hardware, specialized robotic arms, end-effectors, and the strategic Product-Market Fit (PMF) analysis that governs their deployment in real-world scenarios.

## 1. Humanoid Platforms: Architecture and Product Routes

The handbook tracks the evolution of humanoid robots from "demonstration-only" prototypes to "Design for Manufacturing" (DFM) products. Key platforms include the Tesla Optimus, Figure series, and Unitree models.

### 1.1 Tesla Optimus Gen 2
*   **Specifications**: ~173cm height, ~57kg weight, and >40 Degrees of Freedom (DOF) [product/humanoids.md:17-18]().
*   **End-Effector**: 11 DOF dexterous hand featuring tactile sensors at the fingertips [product/humanoids.md:19]().
*   **Control Architecture**: End-to-End Neural Network leveraging the Tesla FSD (Full Self-Driving) vision-only stack [product/humanoids.md:20]().

### 1.2 Figure 02 and Figure 03 (Product Route)
The Figure series represents a shift toward GPT-integrated, autonomous workers.
*   **Figure 02**: Integrated with OpenAI GPT-4o for speech-to-speech interaction; 16 DOF hands; 2.25 kWh battery (>5h endurance) [product/humanoids.md:25-28]().
*   **Figure 03 (Cost Generation)**: Focuses on the transition from CNC-machined parts (Figure 1) to hard-tooling/stamping (Figure 3) to reduce unit costs [product/figure_03_cost_generation_and_product_route.md:70-74]().

### 1.3 Unitree G1 and H1
*   **G1 (Humanoid Agent)**: A lightweight (35kg) platform priced at 99,000 RMB, designed for high-torque tasks like backflips [product/humanoids.md:43-46]().
*   **H1 (Full-size)**: Focuses on locomotion speed (3.3 m/s) using pure electric drive [product/humanoids.md:49-51]().

**Humanoid System Data Flow**
The following diagram maps the high-level hardware-to-VLA data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Instruction (e.g., 'Pick up the apple')"]
    end

    subgraph "Code Entity Space"
        VLM["VLM Backbone (GPT-4o / OpenVLA)"]
        ActionHead["Action Generation Head (Diffusion/Flow)"]
        WBC["Whole Body Controller (S0/S1/S2 Hierarchy)"]
    end

    subgraph "Hardware Entity Space"
        Optimus["Optimus Gen 2 / Figure 03"]
        TactileSensors["Fingertip Tactile (SuperTac)"]
        Actuators["FSA / Harmonic Drive Actuators"]
    end

    Task --> VLM
    VLM --> ActionHead
    ActionHead --> WBC
    WBC --> Actuators
    TactileSensors -- "Haptic Feedback" --> ActionHead
    Actuators -- "Proprioception" --> WBC
```
*Sources: [product/humanoids.md:16-36](), [product/figure_03_cost_generation_and_product_route.md:154-161](), [reports/biweekly/README.md:16-17]()*

---

## 2. Robotic Arms and Grippers

Robotic arms are categorized by their application: entry-level research, lightweight mobile manipulation, and high-precision collaborative tasks.

### 2.1 Arm Classification Matrix
| Model | Manufacturer | DOF | Payload | Key Feature |
| :--- | :--- | :--- | :--- | :--- |
| **WidowX 250** | Trossen Robotics | 6 | - | Standard for ALOHA/Mobile ALOHA [product/arms.md:3-7]() |
| **Unitree Z1** | Unitree | 6 | 2-3kg | Designed for quadruped (Go2/B2) mounting [product/arms.md:26-34]() |
| **Franka Research 3**| Franka Emika | 7 | 3kg | Gold standard for Impedance Control [product/arms.md:57-64]() |
| **Flexiv Rizon 4** | Flexiv | 7 | 4kg | Adaptive Force Control (0.1N precision) [product/arms.md:74-80]() |
| **UR5e** | Universal Robots | 6 | 5kg | Most mature ROS2 ecosystem [product/arms.md:86-93]() |

### 2.2 End-of-Arm Tooling (EOAT)
The handbook highlights specialized grippers like the **Franka Hand** (integrated API) and **Agile Robots Adaptive Gripper** (flexible linkage for precision assembly) [product/arms.md:62,70](). 

---

## 3. Mobile Bases and Locomotion

Mobile bases provide the foundation for "Mobile Manipulation."

*   **AgileX Series**: Includes LIMO (multimodal education), Scout Mini (off-road), and Tracer (indoor AGV) [product/mobile_bases.md:5-9]().
*   **Unitree Go2**: A quadruped base used as a high-mobility mobile platform, featuring an "AIR" version with integrated LLM voice interaction [product/mobile_bases.md:10-15]().

---

## 4. Product-Market Fit (PMF) and Cost Analysis

The handbook provides a framework for evaluating the ROI of humanoid vs. wheeled robots.

### 4.1 The "Humanoid vs. Wheeled" Debate
*   **Humanoid Advantage**: Compatibility with human infrastructure (stairs, narrow doors, tool handles) [product/do_we_need_humanoid_robots.md:47-52]().
*   **Wheeled Advantage**: Significantly lower cost and higher reliability for 95% of industrial tasks where floors are flat [product/do_we_need_humanoid_robots.md:6-7,28-29]().

### 4.2 Cost Generation Modeling
For mass production (e.g., Figure 03), the unit cost ($C_{unit}$) is modeled as a function of Non-Recurring Engineering (NRE) and Volume ($V$):
$$C_{unit} = C_{var} + \frac{NRE}{V}$$
Where $C_{var}$ includes actuators ($C_{act}$), batteries ($C_{bat}$), and assembly ($C_{assembly}$) [product/figure_03_cost_generation_and_product_route.md:82-94]().

### 4.3 PMF Checklist for Embodied AI
A product achieves PMF when it meets these criteria:
1.  **Retention**: Continuous usage in real workflows (not just exhibition demos) [product/pmf_for_embodied_robotics.md:14-21]().
2.  **ROI**: Clear cost-benefit over manual labor or fixed automation [product/pmf_for_embodied_robotics.md:73-83]().
3.  **Reliability**: MTBF (Mean Time Between Failure) that supports full-shift operation [product/pmf_for_embodied_robotics.md:139-142]().

**PMF and Deployment System Mapping**
This diagram bridges the business requirements (PMF) to the technical implementation layers.

```mermaid
graph LR
    subgraph "Natural Language Space (Requirements)"
        ROI["ROI / Cost-Benefit"]
        Reliability["MTBF / Safety"]
        Task泛化["Generalization"]
    end

    subgraph "Code Entity Space (Implementation)"
        DFM_Check["DFM_DFT_Validation"]
        SOP_Code["Maintenance_SOP_Scripts"]
        Eval_Metrics["Success_Rate_P95_Latency"]
    end

    subgraph "Hardware Space (Embodiment)"
        Figure03["Figure 03 (Stamped Parts)"]
        UnitreeG1["Unitree G1 (Low Cost)"]
        Z1_Arm["Unitree Z1 (Mobile Arm)"]
    end

    ROI --> DFM_Check
    Reliability --> SOP_Code
    Task泛化 --> Eval_Metrics

    DFM_Check --> Figure03
    SOP_Code --> UnitreeG1
    Eval_Metrics --> Z1_Arm
```
*Sources: [product/pmf_for_embodied_robotics.md:131-150](), [product/figure_03_cost_generation_and_product_route.md:212-215](), [product/do_we_need_humanoid_robots.md:107-111]()*

---

## 5. Technical Pitfalls in Hardware Deployment

*   **Distal Mass**: Adding sensors or wireless charging coils to feet/hands increases distal mass, negatively impacting locomotion efficiency and control dynamics [product/figure_03_cost_generation_and_product_route.md:149-152]().
*   **The "L Problem"**: Language decoupling where the robot fails because the VLM understands the instruction but the hardware cannot execute the required force or precision [product/pmf_for_embodied_robotics.md:109-113]().
*   **Infrastructure Modification**: In overseas markets, the cost of modifying elevators or doorways for robots can exceed the cost of the robot itself [product/do_we_need_humanoid_robots.md:98-100]().

*Sources:*
*   `product/humanoids.md:1-108`
*   `product/arms.md:1-124`
*   `product/mobile_bases.md:1-43`
*   `product/figure_03_cost_generation_and_product_route.md:1-225`
*   `product/do_we_need_humanoid_robots.md:1-128`
*   `product/pmf_for_embodied_robotics.md:1-168`
*   `deployment/perception/README.md:1-70`

---

# Page: Reference Materials: Cheat Sheets, Benchmarks, and Formulas

# Reference Materials: Cheat Sheets, Benchmarks, and Formulas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/benchmarks.md](cheat-sheet/benchmarks.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [cheat-sheet/timeline.md](cheat-sheet/timeline.md)
- [reports/2026-04-17-daily-digest.md](reports/2026-04-17-daily-digest.md)
- [reports/2026-04-17-pi07-paper-verified-report.html](reports/2026-04-17-pi07-paper-verified-report.html)
- [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md](theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md)

</details>



This section provides a high-level overview of the `cheat-sheet/` directory, which serves as a centralized quick-reference system for Vision-Language-Action (VLA) practitioners. It covers the evolution of the field from 2021 to 2026, mathematical foundations of policy generation, and the rigorous evaluation standards required to distinguish true generalization from simple memorization.

## 5.1 Model Comparison Matrix and Timeline

The VLA landscape has evolved through three distinct generations: the initial **Tokenization** era (RT-1, RT-2, OpenVLA), the **Diffusion** explosion (Octo, RDT), and the current **Flow Matching** dominance led by the π series [cheat-sheet/timeline.md:103-108]().

### VLA Generation Evolution
- **Generation 1 (2022-2023):** Discrete tokenization (RT-1/2). Uses VLM backbones to output action bins [cheat-sheet/model_comparison.md:60]().
- **Generation 2 (2023-2024):** Diffusion-based continuous control (Octo, Diffusion Policy). High expressivity but slow inference [cheat-sheet/model_comparison.md:62]().
- **Generation 3 (2024-2026):** Flow Matching (π series). High-frequency control (10-50Hz) via ODE velocity fields [cheat-sheet/model_comparison.md:63]().

### The π0.7 Compositional Architecture
The current state-of-the-art, π0.7, utilizes a compositional approach:
- **Backbone:** 4B Gemma 3 VLM [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:146]().
- **Vision:** 400M MEM encoder for multi-camera history [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:147]().
- **Action:** 860M Flow Matching head [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:148]().
- **World Model:** 14B BAGEL mixture-of-transformers bypass for subgoal generation [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:149]().

For details, see [Model Comparison Matrix and Timeline](#5.1).

**Sources:** [cheat-sheet/timeline.md](), [cheat-sheet/model_comparison.md](), [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md]()

## 5.2 Mathematical Formulas and Action Generation

Effective VLA implementation relies on specific mathematical protocols for action representation and policy optimization.

### Core Mathematical Concepts
- **Flow Matching (CFM):** Defined by the ODE $\frac{dx}{dt} = v_t(x)$. Training utilizes the Conditional Flow Matching loss $\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E} \lVert v_\theta(x_t, t) - (x_1 - x_0) \rVert^2$ [cheat-sheet/formulas.md:53-61]().
- **6D Continuous Rotation:** Uses the first two columns of a rotation matrix $[b_1, b_2]$ to avoid gimbal lock and discontinuities associated with Euler angles [cheat-sheet/formulas.md:101-106]().
- **Action Chunking:** Predicting a sequence of future actions $[a_t, ..., a_{t+k-1}]$ to reduce cumulative error [cheat-sheet/formulas.md:122-130]().
- **Normalization:** Percentile-based normalization ($\tilde{x} = \frac{x - q_{1\%}}{q_{99\%} - q_{1\%}}$) is preferred over Min-Max to prevent outlier contamination [cheat-sheet/formulas.md:162-168]().

### Scaling Laws
The **EgoScale** law demonstrates a log-linear relationship between data scale (human video hours) and validation loss, with an empirical $R^2 = 0.9983$ [cheat-sheet/formulas.md:254-258]().

For details, see [Mathematical Formulas and Action Generation Reference](#5.2).

**Sources:** [cheat-sheet/formulas.md]()

## 5.3 Benchmarks and Evaluation Standards

The handbook identifies a critical "generalization gap" where models achieving 90%+ on standard benchmarks like LIBERO often drop to ~0% under slight perturbations [cheat-sheet/benchmarks.md:9-14]().

### The Six Failure Modes (F1-F6)
Practitioners use this taxonomy to debug real-world performance:
1. **F1: Spurious Correlation** (Visual shortcuts)
2. **F2: OOD** (Out-of-distribution environments)
3. **F3: Temporal Misalignment** (History processing errors)
4. **F4: Coordinate Drift** (Calibration errors)
5. **F5: Language Decoupling** (Ignoring text instructions)
6. **F6: Action Bias** (Stuck in training distribution)
[cheat-sheet/README.md:19]()

### Benchmark Map
- **General Manipulation:** LIBERO-PRO/Plus/X (Robustness), CALVIN (Long-horizon) [cheat-sheet/benchmarks.md:56-61]().
- **World Models:** MIND, WorldEval [cheat-sheet/benchmarks.md:139]().
- **Safety:** HazardArena [cheat-sheet/benchmarks.md:68]().

For details, see [Benchmarks and Evaluation Standards](#5.3).

**Sources:** [cheat-sheet/benchmarks.md](), [cheat-sheet/README.md]()

## VLA System Architecture: From Code to Physical Action

The following diagrams illustrate the relationship between high-level VLA concepts and the specific code entities or data structures used in the handbook.

### Diagram 1: Action Generation Pipeline
This diagram maps the mathematical flow matching process to the components defined in the π series architecture.

```mermaid
graph TD
    subgraph "Natural Language & Vision Space"
        Instruction["'Open the air fryer'"]
        VisualInput["RGB Camera Streams (448x448)"]
    end

    subgraph "Code Entity Space (VLA Backbone)"
        VLM["Gemma-3-4B-VLM"]
        MEM["MEM-Vision-Encoder-400M"]
        Expert["Flow-Matching-Action-Expert-860M"]
    end

    subgraph "Mathematical Execution"
        CFM["Conditional Flow Matching (CFM) Loss"]
        Euler["Euler Integration (4-10 steps)"]
        Chunk["Action-Chunk (k=50)"]
    end

    Instruction --> VLM
    VisualInput --> MEM
    MEM --> VLM
    VLM --> Expert
    Expert --> CFM
    CFM --> Euler
    Euler --> Chunk
```
**Sources:** [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:143-150](), [cheat-sheet/formulas.md:53-71]()

### Diagram 2: Evaluation and Failure Taxonomy
This diagram bridges the benchmark systems with the specific failure modes (F1-F6) used for debugging.

```mermaid
graph LR
    subgraph "Benchmarks (Code & Data)"
        LIBERO["LIBERO-PRO/Plus/X"]
        Hazard["HazardArena"]
        Simpler["SimplerEnv"]
    end

    subgraph "Failure Diagnosis (Taxonomy)"
        F1["F1: Spurious Correlation"]
        F2["F2: OOD (Out-of-Distribution)"]
        F5["F5: Language Decoupling"]
        F6["F6: Action Bias"]
    end

    subgraph "Metrics"
        SR["Success Rate (SR)"]
        Wilson["Wilson Confidence Interval"]
    end

    LIBERO -- "Detects" --> F1
    LIBERO -- "Detects" --> F2
    Hazard -- "Detects" --> F5
    Simpler -- "Validates" --> F6
    F1 & F2 & F5 & F6 --> SR
    SR --> Wilson
```
**Sources:** [cheat-sheet/benchmarks.md:9-31](), [cheat-sheet/README.md:19](), [cheat-sheet/formulas.md:243-246]()

---

# Page: Model Comparison Matrix and Timeline

# Model Comparison Matrix and Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [cheat-sheet/timeline.md](cheat-sheet/timeline.md)
- [reports/2026-04-17-daily-digest.md](reports/2026-04-17-daily-digest.md)
- [reports/2026-04-17-pi07-paper-verified-report.html](reports/2026-04-17-pi07-paper-verified-report.html)
- [theory/deployment/blada_bridging_language_to_functional_dexterous_actions_with_dissection.md](theory/deployment/blada_bridging_language_to_functional_dexterous_actions_with_dissection.md)
- [theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md](theory/deployment/iterative_compositional_data_generation_for_robot_control_dissection.md)
- [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion.md](theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion.md)
- [theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md](theory/frontier/stamo_unsupervised_learning_of_generalizable_robot_motion_fr_dissection.md)
- [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md](theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md)
- [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md](theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md)
- [theory/vla-core/vla_arch.md](theory/vla-core/vla_arch.md)

</details>



This page provides a technical reference for the evolution of Vision-Language-Action (VLA) models, ranging from the foundational RT-1 (2022) to the state-of-the-art $\pi0.7$ (2026). It details the architectural shifts from discrete tokenization to continuous flow matching and the emergence of compositional generalization.

## VLA Evolutionary Timeline (2021-2026)

The development of VLA models is characterized by three distinct generations: the **Specialized Period** (Discrete Tokens), the **Open-Source Wave** (Diffusion/Scaling), and the **Foundation Era** (Flow Matching/Compositional Generalization).

### Key Milestones Table
| Year | Model | Institution | Core Contribution | Action Head |
| :--- | :--- | :--- | :--- | :--- |
| 2022.12 | **RT-1** | Google | TokenLearner + Transformer backbone | Discrete Bins |
| 2023.03 | **ACT** | Stanford | Action Chunking + CVAE | Continuous MLP |
| 2023.07 | **RT-2** | Google | VLM-Action Co-fine-tuning (PaLI-X) | Text Tokens |
| 2024.06 | **OpenVLA** | Stanford | 7B Open-source SOTA (Llama 2 + SigLIP) | Discrete Tokens |
| 2024.10 | **$\pi0$** | PI | First VLA using Flow Matching | Flow Head |
| 2025.11 | **$\pi0.6$** | PI | 5B Backbone + Action Expert + RECAP RL | Flow Head |
| 2026.02 | **EgoScale** | NVIDIA | Human Video Scaling Law (R²=0.9983) | - |
| 2026.04 | **$\pi0.7$** | PI | Steerable + Compositional Generalization | Flow Head |

**Sources:** [cheat-sheet/timeline.md:1-74](), [theory/vla-core/vla_arch.md:66-174]()

---

## Model Comparison Matrix

The following matrix compares the architectural components and performance metrics of prominent VLA models.

### Architectural Matrix
| Model | Vision Encoder | LLM/VLM Backbone | Action Representation | Parameters |
| :--- | :--- | :--- | :--- | :--- |
| **RT-2** | ViT-22B | PaLM-E / PaLI-X | Discrete Tokens | 55B+ |
| **OpenVLA** | SigLIP (ViT-L) | Llama 2 (7B) | Discrete Tokens | 7B |
| **RDT** | ViT-L | - | Diffusion Transformer | 1B |
| **$\pi0$** | SigLIP | Gemma 2B | Flow Matching (ODE) | 3B |
| **$\pi0.7$** | 400M MEM | 4B Gemma 3 | Flow Matching + WM | 5B + 14B |
| **GR00T-N1.7** | Multi-modal | Eagle-1.5 | Diffusion (Multi-Embodiment) | 2B |

### Performance & Control Frequency
| Model | LIBERO Success | Control Freq | Real-world Status |
| :--- | :---: | :---: | :--- |
| **RT-2** | - | 1-3 Hz | Verified (Google) |
| **OpenVLA** | 76% | 5-10 Hz | Verified (Community) |
| **$\pi0.5$** | 96.9% | 10-50 Hz | 52-77% Success |
| **WVA** | 99.6% | - | 75.6% (Piper) |
| **$\pi0.7$** | - | 26 Hz (Inference) | Superior to $\pi0.6$ |

**Sources:** [cheat-sheet/model_comparison.md:7-50](), [theory/vla-core/vla_arch.md:163-174]()

---

## Technical Architecture: $\pi0.7$ Compositional System

The $\pi0.7$ model represents a shift toward **Compositional Generalization**, where the model recombines learned sub-skills (e.g., "opening a lid" and "placing an item") to solve novel tasks (e.g., "using an air fryer") without explicit training on the full sequence.

### Data Flow and Component Interaction
The system utilizes a split architecture between a high-speed **Action Expert** and a high-capacity **World Model (BAGEL)**.

```mermaid
graph TD
    subgraph Input_Space ["Input Space"]
        IMG["📷 Multi-Camera RGB (448x448)"]
        LANG["📝 Language Instruction"]
        STATE["🦾 Proprioception (q_t)"]
    end

    subgraph Core_Model ["5B Main Model (1x H100, 38ms)"]
        MEM["Vision Encoder (400M MEM)"]
        VLM["VLM Backbone (4B Gemma 3)"]
        ACT["Action Expert (860M Flow)"]
    end

    subgraph World_Model ["14B BAGEL (4x H100, 1.25s)"]
        WM["World Model (BAGEL)"]
        SUB["Subgoal Image Generation"]
    end

    IMG --> MEM
    LANG --> VLM
    STATE --> VLM
    MEM --> VLM
    VLM --> ACT
    ACT --> OUTPUT["🦾 50-step Action Chunk"]
    
    VLM -- "Request Plan" --> WM
    WM --> SUB
    SUB -- "Visual Condition" --> VLM

    style Core_Model stroke-width:2px
    style World_Model stroke-dasharray: 5 5
```

### Key Technical Implementation Details
1.  **Knowledge Insulation (KI):** Gradient isolation between the VLM and Action Expert to prevent "forgetting" semantic knowledge during action fine-tuning [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:156-157]().
2.  **FAST Tokenization:** Used during pre-training to provide semantic supervision, while Flow Matching is used for high-frequency continuous inference [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:158-159]().
3.  **RECAP Strategy-Metadata:** Distills offline RL gains into the generalist model using quality labels (e.g., `Quality: 5`, `Mistake: false`) [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:160-161]().
4.  **BAGEL World Model:** A 14B parameter Mixture-of-Transformers that generates multi-view subgoal images to guide the policy in complex long-horizon tasks [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:149-150]().

**Sources:** [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:105-182](), [theory/vla-core/physical_intelligence_sergey_levine_foundation_model_vision_2026.md:92-100]()

---

## Mathematical Foundations of Action Heads

The transition from Diffusion to Flow Matching is a critical engineering optimization for real-time robotics.

### Flow Matching (ODE) vs. Diffusion (SDE)
While Diffusion models predict noise ($\epsilon$) and require stochastic sampling, Flow Matching learns a **velocity field** ($v_t$) for deterministic ODE integration.

**Training Loss (Conditional Flow Matching):**
$$\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E}_{t, x_0, x_1} \left[ \lVert v_\theta(x_t, t) - (x_1 - x_0) \rVert^2 \right]$$
Where $x_t = (1-t)x_0 + t x_1$ represents the optimal transport path [cheat-sheet/formulas.md:59-64]().

**Inference (Euler Integration):**
$$x_{t+\Delta t} = x_t + v_\theta(x_t, t) \cdot \Delta t$$
This allows $\pi0$ series models to achieve 10-50 Hz control frequencies with only 4-10 Euler steps [cheat-sheet/formulas.md:66-70]().

### Action Representation Code Mapping
| System Concept | Code Entity / Class | Function |
| :--- | :--- | :--- |
| Action Chunking | `ActionChunker` / `TemporalEnsemble` | Overlapping prediction smoothing [cheat-sheet/formulas.md:122-138]() |
| 6D Rotation | `GramSchmidt` / `RotationTransformer` | Continuous SO(3) representation [cheat-sheet/formulas.md:101-106]() |
| Policy Conditioning | `FiLM` / `CrossAttention` | Injecting language into vision features [theory/vla-core/vla_arch.md:78-80]() |

```mermaid
graph LR
    subgraph Natural_Language ["Natural Language Space"]
        INST["'Pick up the drill'"]
        STEER["'Higher, move left'"]
    end

    subgraph Code_Entity ["Code Entity Space"]
        VLM_PROC["GemmaTokenizer.encode()"]
        ACTION_HEAD["FlowMatchingHead.forward()"]
        INTEGRATOR["EulerIntegrator.step()"]
        TRANSFORM["Rotation6D.to_matrix()"]
    end

    INST --> VLM_PROC
    STEER --> VLM_PROC
    VLM_PROC --> ACTION_HEAD
    ACTION_HEAD --> INTEGRATOR
    INTEGRATOR --> TRANSFORM
    TRANSFORM --> ROBOT["Robot Hardware API"]

    style Code_Entity stroke-width:2px
```

**Sources:** [cheat-sheet/formulas.md:51-119](), [theory/vla-core/vla_arch.md:32-52]()

---

# Page: Mathematical Formulas and Action Generation Reference

# Mathematical Formulas and Action Generation Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [question-bank/README.md](question-bank/README.md)
- [question-bank/questions.md](question-bank/questions.md)

</details>



This page provides a technical cheat-sheet for the mathematical foundations and action generation protocols used across the VLA-Handbook. It covers the transition from traditional attention mechanisms to modern generative policies like Diffusion and Flow Matching, as well as the geometric and reinforcement learning frameworks necessary for robot control.

## 1. Core Mathematical Foundations

### 1.1 Transformer Attention
The primary mechanism for multi-modal fusion in VLA models (e.g., RT-2, OpenVLA) is Scaled Dot-Product Attention.

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

*   **Complexity**: $O(N^2 d)$ time and $O(N^2)$ space, where $N$ is sequence length `[question-bank/questions.md:28-29]()`.
*   **Scaling**: The $\sqrt{d_k}$ factor prevents gradient vanishing by scaling the dot product `[cheat-sheet/formulas.md:16-16]()`.

### 1.2 Continuous Rotation (6D Representation)
To avoid the discontinuities of Euler angles and the "double-cover" problem of Quaternions ($q$ and $-q$ representing the same rotation), VLA models like π0 and Diffusion Policy utilize 6D continuous rotation representations `[cheat-sheet/formulas.md:89-106]()`.

**Gram-Schmidt Orthogonalization Process:**
Given two predicted 3D vectors $r_1, r_2 \in \mathbb{R}^3$:
1.  $x = \frac{r_1}{\|r_1\|}$
2.  $z = \frac{x \times r_2}{\|x \times r_2\|}$
3.  $y = z \times x$
4.  Assemble Rotation Matrix $R = [x, y, z]$ `[question-bank/questions.md:113-115]()`.

### 1.3 Normalization Protocols
Proper data normalization is critical for stable training. VLA-Handbook standardizes on **Percentile Normalization** over Min-Max to avoid outlier pollution `[cheat-sheet/formulas.md:162-168]()`.

$$\tilde{x} = \frac{x - q_{1\%}}{q_{99\%} - q_{1\%}}$$

**Sources:** `[cheat-sheet/formulas.md:11-30]()`, `[cheat-sheet/formulas.md:85-119]()`, `[question-bank/questions.md:105-121]()`.

---

## 2. Generative Action Policies

VLA models have evolved from discrete token classification (RT-2) to continuous generative processes.

### 2.1 Diffusion Policy (SDE-based)
Diffusion models learn to denoise a Gaussian signal into a coherent action sequence, effectively handling multi-modal action distributions (e.g., "left-around" vs "right-around" an obstacle) `[question-bank/questions.md:129-134]()`.

*   **Forward Process (Noise Injection)**: $q(x_t | x_{t-1}) = \mathcal{N}(x_t; \sqrt{1-\beta_t} x_{t-1}, \beta_t I)$ `[cheat-sheet/formulas.md:37-37]()`.
*   **Training Loss ($\epsilon$-prediction)**: $\mathcal{L}_{\text{simple}} = \mathbb{E}_{t, x_0, \epsilon} \left[ \lVert \epsilon - \epsilon_\theta(x_t, t) \rVert^2 \right]$ `[cheat-sheet/formulas.md:45-45]()`.

### 2.2 Flow Matching (ODE-based)
Used in the π series (π0, π0.5), Flow Matching learns a deterministic velocity field $v_\theta$, allowing for significantly faster inference (4-10 steps) compared to Diffusion (50+ steps) `[cheat-sheet/formulas.md:53-79]()`.

*   **CFM Loss**: $\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E}_{t, x_0, x_1} \left[ \lVert v_\theta(x_t, t) - (x_1 - x_0) \rVert^2 \right]$ `[cheat-sheet/formulas.md:61-61]()`.
*   **Inference (Euler Integration)**: $x_{t+\Delta t} = x_t + v_\theta(x_t, t) \cdot \Delta t$ `[cheat-sheet/formulas.md:68-68]()`.

### Action Generation Architecture Mapping
The following diagram bridges the mathematical concepts to specific model implementations and action heads.

**Action Generation: Math to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-modal Distribution"]
        B["Real-time Control"]
        C["Trajectory Smoothing"]
    end

    subgraph "Mathematical Framework"
        D["Score Matching / SDE"]
        E["Optimal Transport / ODE"]
        F["Discrete Binning"]
    end

    subgraph "Code Entity Space"
        G["DiffusionPolicy (Octo/RDT)"]
        H["FlowMatchingHead (π0/SmolVLA)"]
        I["DiscreteActionHead (RT-2/OpenVLA)"]
    end

    A --> D
    D --> G
    B --> E
    E --> H
    C --> F
    F --> I
    
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** `[cheat-sheet/formulas.md:33-80]()`, `[cheat-sheet/model_comparison.md:58-66]()`, `[question-bank/questions.md:127-164]()`.

---

## 3. Temporal Execution and RL Post-Training

### 3.1 Action Chunking and Temporal Ensemble
To reduce error accumulation, models like ACT predict a "chunk" of future actions rather than a single step `[question-bank/questions.md:41-47]()`.

**Temporal Ensemble Formula:**
The executed action $a_t^{\text{exec}}$ is a weighted average of overlapping predictions:
$$a_t^{\text{exec}} = \sum_{i=0}^{k-1} w_i \cdot a_t^{(i)}$$
Where $w_i = \exp(-m \cdot i)$ applies higher weight to newer predictions `[cheat-sheet/formulas.md:136-136]()`, `[question-bank/questions.md:71-71]()`.

### 3.2 RL Post-Training (ACP)
The Advantage Conditioned Policy (ACP) used in π*0.6 conditions the VLA on a normalized advantage signal $A \in [0, 1]$.

*   **Training**: $\pi(a | s, A^{\text{norm}})$ learns via supervised learning with advantage as a feature `[cheat-sheet/formulas.md:231-233]()`.
*   **Inference**: Set $A=1$ to sample the optimal (highest advantage) action `[cheat-sheet/formulas.md:237-237]()`.

### 3.3 EgoScale Scaling Law
Empirical research in the handbook identifies a log-linear relationship between validation loss and data volume $N$ (hours or episodes) `[cheat-sheet/formulas.md:254-258]()`.
$$\log(\text{validation loss}) = -\alpha \log N + C$$

**RL and Execution Pipeline Mapping**
```mermaid
graph LR
    subgraph "Strategy Layer"
        RL["RL Post-Training"]
        ACP["AdvantageConditionedPolicy"]
    end

    subgraph "Execution Layer"
        AC["ActionChunking"]
        TE["TemporalEnsemble"]
    end

    subgraph "VLA Implementation"
        PI["π*0.6 Pipeline"]
        ACT["ACT Class"]
    end

    RL --> ACP
    ACP --> PI
    AC --> TE
    TE --> ACT
    PI -.-> AC
```
**Sources:** `[cheat-sheet/formulas.md:122-145]()`, `[cheat-sheet/formulas.md:198-238]()`, `[question-bank/questions.md:39-79]()`.

---

## 4. Quick Reference: Action Representation Comparison

| Feature | Discrete (Token) | Diffusion (DDIM) | Flow Matching (ODE) |
| :--- | :--- | :--- | :--- |
| **Represented Models** | RT-2, OpenVLA | Octo, RDT | π series, SmolVLA |
| **Mathematical Basis** | Classification | SDE (Random) | ODE (Deterministic) |
| **Inference Speed** | 5-10 Hz | < 5 Hz | 10-50 Hz |
| **Key Advantage** | Architecture simplicity | Strong multi-modality | Fast, smooth trajectories |
| **Primary Loss** | Cross-Entropy | $\epsilon$-prediction MSE | Velocity field MSE |

**Sources:** `[cheat-sheet/model_comparison.md:58-66]()`, `[cheat-sheet/formulas.md:74-79]()`, `[question-bank/questions.md:212-231]()`.

---

# Page: Benchmarks and Evaluation Standards

# Benchmarks and Evaluation Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/benchmarks.md](cheat-sheet/benchmarks.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)

</details>



The evaluation of Vision-Language-Action (VLA) models has evolved from simple success rates in static environments to multi-dimensional assessments of robustness, reasoning, and real-to-sim alignment. This page provides a technical map of the benchmark ecosystem, mathematical standards for evaluation, and a taxonomy of common failure modes encountered during physical deployment.

## 1. VLA Benchmark Ecosystem

The benchmark landscape is categorized into general manipulation, real-to-sim validation, and specialized domains such as dexterous manipulation or safety.

### 1.1 General Manipulation Benchmarks (Simulation)
Simulation benchmarks serve as the primary development arena for VLA models. However, high scores on legacy benchmarks often mask generalization failures [cheat-sheet/benchmarks.md:7-13]().

| Benchmark | Tasks | Key Focus | Technical Status |
|-----------|:-----:|-----------|:----------------:|
| **LIBERO** | 40 | Lifelong learning and knowledge transfer | **Saturated**; high risk of memorization [cheat-sheet/benchmarks.md:56]() |
| **LIBERO-PRO** | Perturbed | Robustness against object/position changes | 2025 Standard for generalization [cheat-sheet/benchmarks.md:57]() |
| **CALVIN** | 34 | Long-horizon language-conditioned tasks | Active [cheat-sheet/benchmarks.md:61]() |
| **BEHAVIOR-1K** | 1000 | Open-world comprehensive tasks | NeurIPS'25 Challenge [cheat-sheet/benchmarks.md:66]() |
| **RoboCasa** | Kitchen | Mobile manipulation and household generalization | Active [cheat-sheet/benchmarks.md:65]() |

### 1.2 Real-to-Sim and Physical Evaluation
The gap between simulation and reality is addressed through automated real-world evaluation systems and "Real-to-Sim" validation, which checks if simulation rankings hold true in the physical world [cheat-sheet/benchmarks.md:82-83]().

| Tool/Benchmark | Method | Value |
|----------------|--------|-------|
| **SimplerEnv** | Visual Matching + Variant Aggregation | Proved Sim-Real correlation (MMRV + Pearson) [cheat-sheet/benchmarks.md:86]() |
| **AutoEval** | Continuous 24/7 real-world testing | Reduces human supervision by 99% [cheat-sheet/benchmarks.md:77]() |
| **RoboChallenge Table30** | 30 Standardized desktop tasks | First remote-submission real-robot benchmark [cheat-sheet/benchmarks.md:74]() |

### 1.3 Specialized Benchmarks: Dexterity, Safety, and Reasoning
Recent directions focus on "Embodied Reasoning"—evaluating if a robot can think and self-correct rather than just execute trajectories [cheat-sheet/benchmarks.md:141-142]().

*   **VTDexManip**: The first visual-tactile dexterous manipulation benchmark, providing 10 tasks across 182 objects with human demonstrations [reports/biweekly/2026-01-15_to_2026-01-28.md:99-102]().
*   **HazardArena**: Specialized for semantic safety evaluation [cheat-sheet/benchmarks.md:68]().
*   **ERIQ (Embodied Reasoning IQ)**: 6K+ QA pairs across 4 dimensions to decouple reasoning from execution [cheat-sheet/benchmarks.md:147]().

**Sources:** [cheat-sheet/benchmarks.md:1-155](), [reports/biweekly/2026-01-15_to_2026-01-28.md:99-112]()

---

## 2. Evaluation Red Flags and Credibility Warnings

Reporting a single success rate on standard benchmarks is considered a technical "Red Flag" [cheat-sheet/model_comparison.md:145-155]().

### 2.1 The Memorization Trap
Models scoring >90% on standard **LIBERO** often drop to **0.0%** when subjected to the **LIBERO-PRO** generalization setting [cheat-sheet/benchmarks.md:11-14](). This indicates that the model has memorized trajectories rather than learning generalizable skills.

### 2.2 Language Decoupling (The "L Problem")
Empirical studies in **LIBERO-Para** show that many VLA models ignore language instructions entirely.
*   **Vision-only**: 44.6% success rate.
*   **Language-conditioned**: 47.8% success rate (insignificant gain) [cheat-sheet/benchmarks.md:17-20]().

### 2.3 Perturbation Sensitivity
Models often collapse under minor environmental changes [cheat-sheet/benchmarks.md:25-31]():
*   **Object Swap**: 90%+ $\to$ <30%.
*   **Initial Position Change**: 90%+ $\to$ ~0%.
*   **Environment Change**: 90%+ $\to$ ~0%.

**Sources:** [cheat-sheet/benchmarks.md:7-49](), [cheat-sheet/model_comparison.md:52-53]()

---

## 3. Failure Mode Taxonomy (F1-F6)

To standardize debugging, the handbook defines six primary failure modes for VLA models.

### Data and Model Failure Flow
The following diagram maps the transition from high-level "Natural Language Space" (instructions) to the "Code Entity Space" (actions and transformations) and where failures occur.

**Title: VLA Evaluation and Failure Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Instruction_Prompt"] --> B["Language_Encoder"]
    end

    subgraph "Observation_Space"
        C["Visual_Input"] --> D["Vision_Encoder"]
        E["Tactile_Input"] --> F["Tactile_Encoder"]
    end

    subgraph "VLA_Policy_Engine"
        B --> G["Fusion_Layer"]
        D --> G
        F --> G
        G --> H["Action_Head"]
    end

    subgraph "Code_Entity_Space"
        H --> I["Action_Chunking"]
        I --> J["Temporal_Ensemble"]
        J --> K["Inverse_Kinematics_Solver"]
        K --> L["Joint_Commands"]
    end

    %% Failure Modes Mapping
    B -.->|F5: Language_Decoupling| G
    D -.->|F1: Spurious_Correlation| G
    C -.->|F2: OOD_Environment| D
    I -.->|F3: Temporal_Misalignment| J
    K -.->|F4: Coordinate_Drift| L
    H -.->|F6: Action_Bias| I
```

| Mode | Name | Description | Technical Root |
|------|------|-------------|----------------|
| **F1** | **Spurious Correlation** | Model relies on background/shortcuts | Overfitting to dataset visual bias [reports/biweekly/2026-01-15_to_2026-01-28.md:106]() |
| **F2** | **OOD (Out of Distribution)** | Performance drop in new environments | Lack of visual diversity in training [cheat-sheet/README.md:19]() |
| **F3** | **Temporal Misalignment** | Actions out of sync with observation | Latency in `Action_Chunking` or sensor lag [reports/biweekly/2026-01-15_to_2026-01-28.md:25]() |
| **F4** | **Coordinate Drift** | Drift in `6D_Pose` or joint mapping | Mechanical wear or calibration errors [reports/biweekly/2026-01-15_to_2026-01-28.md:71]() |
| **F5** | **Language Decoupling** | Ignoring `Instruction_Prompt` | Weak cross-modal attention in `Fusion_Layer` [cheat-sheet/benchmarks.md:17]() |
| **F6** | **Action Bias** | Systematic skew in generated actions | Unbalanced action distribution in training data [cheat-sheet/README.md:19]() |

**Sources:** [cheat-sheet/README.md:19](), [reports/biweekly/2026-01-15_to_2026-01-28.md:24-26](), [cheat-sheet/benchmarks.md:17-20]()

---

## 4. Mathematical Standards for Evaluation

### 4.1 Success Rate and Scaling Laws
Success Rate (SR) remains the primary metric, but it must be viewed through the lens of Scaling Laws. The **EgoScale** law (ICLR 2025) demonstrates a log-linear relationship between data volume ($N$) and validation loss [cheat-sheet/formulas.md:254-258]():

$$\log(\text{validation loss}) = -\alpha \log N + C$$

### 4.2 Action Generation Metrics
When evaluating continuous actions (e.g., from `Flow_Matching` or `Diffusion_Policy`), standard MSE is insufficient for rotation.

*   **Geodesic Loss**: Required for evaluating `6D_Continuous_Rotation` [cheat-sheet/formulas.md:114-118]():
    $$\mathcal{L}_{\text{geo}}(R_{\text{pred}}, R_{\text{true}}) = \arccos\left(\frac{\text{trace}(R_{\text{pred}}^T R_{\text{true}}) - 1}{2}\right)$$
*   **Temporal Ensemble Smoothing**: Evaluated by the variance across overlapping `Action_Chunks` at time $t$ [cheat-sheet/formulas.md:132-138]().

### 4.3 Control Frequency
Evaluation must report the inference frequency ($f$) [cheat-sheet/formulas.md:247-252]():
*   **High-level VLA**: 3-10 Hz (e.g., OpenVLA).
*   **Mid-level Flow Matching**: 10-50 Hz (e.g., π0.5).
*   **Low-level Joint Control**: 500-1000 Hz (handled by PD controllers).

**Sources:** [cheat-sheet/formulas.md:114-118](), [cheat-sheet/formulas.md:132-138](), [cheat-sheet/formulas.md:241-258]()

---

## 5. CI/CD Integration and Continuous Evaluation

Continuous evaluation is integrated into the VLA infrastructure to prevent regression during fine-tuning.

**Title: VLA Continuous Evaluation Pipeline**
```mermaid
graph LR
    subgraph "Training_Pipeline"
        M["Model_Checkpoint"] --> N["LoRA_Merge"]
    end

    subgraph "Eval_Infrastructure"
        N --> O["SimplerEnv_Validation"]
        O --> P["LIBERO_PRO_Test"]
        P --> Q["AutoEval_Real_Robot"]
    end

    subgraph "Metrics_Reporting"
        Q --> R["Wilson_Confidence_Interval"]
        R --> S["Leaderboard_Update"]
    end

    %% Code Entity References
    N -.->|Uses| T["peft.LoraModel"]
    O -.->|Calls| U["simpler_env.make"]
    R -.->|Calculates| V["stats.json"]
```

### Wilson Confidence Intervals
Success rates must be reported with Wilson Score Intervals rather than simple standard deviations to account for small sample sizes in real-robot testing [cheat-sheet/benchmarks.md:1-5]().

### Evaluation Pipeline Checklist
1.  **Zero-Shot Baseline**: Test on `LIBERO-PRO` to check for memorization [cheat-sheet/benchmarks.md:9]().
2.  **Language Ablation**: Mask the `Instruction_Prompt` to detect `Language_Decoupling` (F5) [cheat-sheet/benchmarks.md:152]().
3.  **Real-to-Sim Rank Check**: Ensure simulation improvements translate to real-world gains using `SimplerEnv` [cheat-sheet/benchmarks.md:86]().

**Sources:** [cheat-sheet/benchmarks.md:1-90](), [cheat-sheet/formulas.md:241-272](), [reports/biweekly/2026-01-15_to_2026-01-28.md:97-112]()

---

# Page: Interview Preparation and Question Bank

# Interview Preparation and Question Bank

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/asia.md](companies/asia.md)
- [question-bank/README.md](question-bank/README.md)
- [question-bank/anker_allin_embodied_ai_interview_2025.md](question-bank/anker_allin_embodied_ai_interview_2025.md)
- [question-bank/code_answers.md](question-bank/code_answers.md)
- [question-bank/code_questions.md](question-bank/code_questions.md)
- [question-bank/honor_embodied_ai_interview_2025.md](question-bank/honor_embodied_ai_interview_2025.md)
- [question-bank/leetcode_beginner_diary.md](question-bank/leetcode_beginner_diary.md)
- [question-bank/questions.md](question-bank/questions.md)
- [question-bank/sharp_robotics_round2_coding_2025.md](question-bank/sharp_robotics_round2_coding_2025.md)
- [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md](question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md)
- [question-bank/xinghaitu_interview_infra_llm_2026.md](question-bank/xinghaitu_interview_infra_llm_2026.md)
- [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md](question-bank/zhongqing_robotics_embodied_vla_interview_2025.md)

</details>



This section provides a structured technical evaluation framework for Vision-Language-Action (VLA) and Embodied AI roles. It consolidates real-world interview questions, coding challenges, and company-specific transcripts to help candidates and interviewers navigate the complex intersection of robotics and large models. The directory is organized by difficulty levels (Junior vs. Senior) and covers three core domains: theoretical foundations, coding proficiency, and industry-specific case studies.

## Directory Structure and Assessment Framework

The `question-bank/` directory contains 15 files designed to simulate the rigorous technical bars of leading robotics companies [question-bank/README.md:1-21](). The framework emphasizes **Engineering Intuition** over rote memorization, focusing on "why" specific architectural choices (e.g., Loss functions, model backbones) are made for physical hardware [question-bank/README.md:47-50]().

### Assessment Dimensions
*   **Junior Level**: Focuses on core Transformer mechanics, basic PyTorch proficiency, and fundamental spatial math [question-bank/README.md:11-14]().
*   **Senior Level**: Evaluates system design, distributed training infrastructure (DDP/ZeRO), and the ability to handle long-horizon reasoning and safety constraints [question-bank/README.md:21-24]().

## Theoretical Question Bank: Policy, Training, and Architecture

The theoretical bank contains over 460 questions categorized into three high-level pillars of VLA development [question-bank/questions.md:1-3]().

*   **Category A: Policy & Action**: Covers action representation techniques such as **Action Chunking** [question-bank/questions.md:39-42](), **Temporal Ensembling** [question-bank/questions.md:61-64](), and the mathematical advantages of **6D Rotation** over quaternions [question-bank/questions.md:103-111]().
*   **Category B: Training & Optimization**: Focuses on large-scale distributed training (DDP vs. ZeRO-1) [question-bank/xinghaitu_interview_infra_llm_2026.md:22-25](), parameter-efficient fine-tuning (LoRA) [question-bank/honor_embodied_ai_interview_2025.md:47-53](), and data strategies for co-training.
*   **Category C: Architecture & Reasoning**: Deep dives into multi-modal fusion, **Flow Matching** vs. **Diffusion Policy** [question-bank/questions.md:212-219](), and the integration of tactile feedback into VLA backbones.

For details, see [Theoretical Question Bank: Policy, Training, and Architecture](#6.1).

## Coding Challenges and 6D Pose Estimation

The coding section provides a curriculum of 50+ problems ranging from Python basics to specialized robotics algorithms [question-bank/README.md:15-17]().

### Coding Domains
| Domain | Key Topics |
| :--- | :--- |
| **Numerical Computing** | Matrix multiplication optimization, cache-friendly loops [question-bank/sharp_robotics_round2_coding_2025.md:10-23]() |
| **PyTorch Training** | Custom Datasets, AMP (Automatic Mixed Precision), DDP minimal examples [question-bank/code_questions.md:42-54]() |
| **SLAM & Control** | PnP位姿估计, RANSAC, PID (Anti-windup), Pure Pursuit [question-bank/code_questions.md:83-114]() |
| **Data Formats** | HDF5/RLDS conversion, time-series resampling, and sensor alignment [question-bank/code_questions.md:171-198]() |

This section also includes a dedicated playbook for **6D Pose Estimation**, covering workflows from initial detection (PnP) to refinement (ICP) and multi-view fusion [question-bank/README.md:25-28]().

For details, see [Coding Challenges and 6D Pose Estimation](#6.2).

## Company-Specific Interview Transcripts

The handbook archives real-world interview transcripts from 2025 and 2026, providing a "interviewer's perspective" on current industry trends.

### Key Transcripts
*   **Tencent Robotics X (Surgery)**: High-difficulty questions on VLM×Diffusion decoupling and Mamba for long-term memory in surgical contexts [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:1-12]().
*   **Zhongqing Robotics**: Deep dive into Transformer normalization (BN vs. LN) and attention formulas [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:1-6]().
*   **Anker (All-in Embodied)**: Focuses on Reinforcement Learning (Policy Gradient derivations) and MPC solvers (qpOASES/OSQP) [question-bank/anker_allin_embodied_ai_interview_2025.md:1-14]().
*   **Xinghaitu**: Evaluation of training infrastructure, CPU offloading, and resume data continuity [question-bank/xinghaitu_interview_infra_llm_2026.md:1-5]().

For details, see [Company-Specific Interview Transcripts](#6.3).

## Relationship Between Interview Components

The following diagram illustrates how the theoretical concepts map to specific coding entities and company evaluation frameworks within the handbook.

### Knowledge-to-Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Theoretical Concepts)"
        A["Action Chunking"]
        B["Flow Matching"]
        C["Distributed Training"]
    end

    subgraph "Code Entity Space (Implementation)"
        A_CODE["act.md: Temporal Ensemble"]
        B_CODE["pi0_flow_matching.md: ODE Solver"]
        C_CODE["DDP(model, device_ids=[rank])"]
    end

    subgraph "Evaluation (Company Transcripts)"
        TENCENT["Tencent: Chunk closed-loop"]
        XINGHAITU["Xinghaitu: ZeRO-1 Memory Savings"]
    end

    A --> A_CODE
    B --> B_CODE
    C --> C_CODE
    A_CODE -.-> TENCENT
    C_CODE -.-> XINGHAITU
```
Sources: [question-bank/questions.md:39-57](), [question-bank/questions.md:212-229](), [question-bank/code_questions.md:53-54](), [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:36-44](), [question-bank/xinghaitu_interview_infra_llm_2026.md:22-47]()

### Interview Pipeline Flow
```mermaid
sequenceDiagram
    participant Candidate
    participant "question-bank/code_questions.md" as Coding
    participant "question-bank/questions.md" as Theory
    participant "Company Transcripts" as RealWorld

    Candidate->>Coding: Practice Python/PyTorch (Q1-Q12)
    Candidate->>Theory: Study Policy & Action (Category A)
    Theory->>RealWorld: Map to Tencent/Anker Questions
    RealWorld->>Candidate: Engineering Intuition & Fallback Strategies
```
Sources: [question-bank/README.md:1-40](), [question-bank/code_questions.md:10-15](), [question-bank/questions.md:14-16]()

## Sources
- [question-bank/README.md:1-50]()
- [question-bank/questions.md:1-275]()
- [question-bank/code_questions.md:1-221]()
- [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:1-226]()
- [question-bank/xinghaitu_interview_infra_llm_2026.md:1-192]()
- [question-bank/anker_allin_embodied_ai_interview_2025.md:1-171]()
- [question-bank/honor_embodied_ai_interview_2025.md:1-142]()
- [question-bank/sharp_robotics_round2_coding_2025.md:1-235]()
- [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:1-147]()

---

# Page: Theoretical Question Bank: Policy, Training, and Architecture

# Theoretical Question Bank: Policy, Training, and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [question-bank/README.md](question-bank/README.md)
- [question-bank/questions.md](question-bank/questions.md)

</details>



This page serves as a comprehensive technical guide for the VLA (Vision-Language-Action) theoretical question bank. It covers the mathematical foundations, training strategies, and architectural decisions required for building and deploying state-of-the-art embodied AI models. The content is structured into three primary categories: **Policy & Action**, **Training & Optimization**, and **Architecture & Reasoning**.

## 1. Category A: Policy Generation and Action Representation

This category focuses on how VLA models transform high-level multimodal inputs into low-level robot commands. Key concepts include temporal modeling, rotation mathematics, and the transition from diffusion to flow matching.

### Action Chunking and Temporal Ensembles
Action Chunking addresses the error accumulation problem in per-step prediction by predicting a sequence of future actions $[a_t, a_{t+1}, ..., a_{t+k-1}]$ [cheat-sheet/formulas.md:122-130](). In models like ACT, this is paired with a **Temporal Ensemble** which uses an exponential weighting scheme to smooth the transitions between overlapping chunks [question-bank/questions.md:61-78]().

### Mathematical Representations
*   **6D Rotation**: Preferred over Quaternions ($q$ and $-q$ double-cover the same rotation) or Euler angles (Gimbal lock). 6D rotation uses the first two columns of a rotation matrix $[b_1, b_2]$ and reconstructs the third via Gram-Schmidt orthogonalization [cheat-sheet/formulas.md:101-106]().
*   **Delta Pose**: VLA models typically predict relative changes ($\Delta x, \Delta y, \Delta z, \Delta \text{roll}, \Delta \text{pitch}, \Delta \text{yaw}$) rather than absolute coordinates to improve generalization across different robot bases and camera calibrations [question-bank/questions.md:82-99]().
*   **Flow Matching (ODE)**: Unlike Diffusion (SDE), Flow Matching learns a deterministic velocity field $v_\theta(x_t, t)$. It utilizes a Conditional Flow Matching (CFM) loss: $\mathcal{L}_{\text{CFM}} = \|v_\theta(x_t, t) - (x_1 - x_0)\|^2$ [cheat-sheet/formulas.md:51-64]().

### Policy Space Logic Flow
The following diagram illustrates the transformation from raw data to executable robot actions.

**Action Representation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language & Vision Space"
        Input["Text Prompt + Camera RGB"]
    end

    subgraph "Policy Logic (question-bank/questions.md)"
        VLM["VLM Backbone (Gemma/Llama)"]
        Head["Action Head (Flow/Diffusion)"]
        Chunk["Action Chunking [A2]"]
    end

    subgraph "Code Entity Space (cheat-sheet/formulas.md)"
        FM["v_theta(x_t, t) [Formula 3.2]"]
        GS["Gram-Schmidt 6D Rotation [Formula 4.2]"]
        TE["Temporal Ensemble [Formula 5.3]"]
    end

    Input --> VLM
    VLM --> Head
    Head --> Chunk
    Chunk --> FM
    FM --> GS
    GS --> TE
    TE --> Output["Robot Controller (Delta Pose)"]
```
**Sources:** [question-bank/questions.md:14-123](), [cheat-sheet/formulas.md:51-71](), [cheat-sheet/formulas.md:101-144]()

---

## 2. Category B: Training and Optimization

This section covers the infrastructure and algorithmic techniques used to train VLA models at scale, focusing on efficiency and data strategies.

### Distributed Training Strategies
*   **DDP vs. ZeRO**: Distributed Data Parallel (DDP) replicates model weights across GPUs, while ZeRO-1 (used in infrastructure like Xinghaitu) partitions optimizer states to reduce memory overhead [question-bank/README.md:32-33]().
*   **LoRA (Low-Rank Adaptation)**: Essential for fine-tuning large VLMs (like Llama-2 7B in OpenVLA) for robotics. It injects trainable rank-decomposition matrices $W' = W + BA$, where $r \ll d$ [cheat-sheet/formulas.md:148-157]().

### Data Normalization and Scaling
*   **Percentile Normalization**: Standard VLA practice uses the 1st and 99th percentiles ($\tilde{x} = \frac{x - q_{1\%}}{q_{99\%} - q_{1\%}}$) to prevent outlier trajectories from corrupting the dataset, unlike standard Min-Max scaling [cheat-sheet/formulas.md:162-169]().
*   **EgoScale Scaling Law**: Real-world validation loss follows a log-linear relationship with data volume ($\log(\text{loss}) = -\alpha \log N + C$), with an empirical $R^2=0.9983$ [cheat-sheet/formulas.md:254-258]().

| Technique | Purpose | Key File/Reference |
| :--- | :--- | :--- |
| **BPE (Byte Pair Encoding)** | Compressing DCT action coefficients | [question-bank/questions.md:190-208]() |
| **Joint Unwrap** | Fixing $2\pi$ discontinuities in revolute joints | [cheat-sheet/formulas.md:170-173]() |
| **RMSNorm** | Stabilizing VLM training in GR00T/π series | [question-bank/README.md:33-33]() |

**Sources:** [question-bank/questions.md:275-280](), [cheat-sheet/formulas.md:148-173](), [cheat-sheet/model_comparison.md:7-27]()

---

## 3. Category C: Architecture and Reasoning

Architecture focuses on the "Brain-Cerebellum" split and the integration of diverse sensory modalities like tactile feedback.

### Multi-Modal Fusion
VLA models utilize **Mid-Fusion Cross-Attention** to allow language tokens to attend to visual patches. The complexity of this self-attention mechanism is $O(N^2 d)$, which is often optimized using **Flash Attention** (online softmax) to manage memory constraints $O(N)$ [question-bank/questions.md:18-35]().

### RL Post-Training and Reasoning
*   **ACP (Advantage Conditioned Policy)**: Used in $\pi^*0.6$, where the policy is conditioned on an advantage value $A^\pi(s, a) = Q^\pi(s, a) - V^\pi(s)$. During inference, $A=1$ is set to sample optimal actions [cheat-sheet/formulas.md:212-238]().
*   **CoT (Chain-of-Thought)**: Integration of explicit reasoning steps before action generation to handle long-horizon tasks [question-bank/README.md:11-14]().
*   **Tactile Integration**: Use of visuo-tactile pretraining to resolve contact phase ambiguities, often evaluated using benchmarks like TACO [question-bank/README.md:11-14]().

### System Architecture to Code Mapping
The following diagram maps high-level architectural components to specific implementation strategies found in the handbook.

**VLA Architecture Mapping**
```mermaid
graph LR
    subgraph "Architectural Component"
        Backbone["VLM Backbone"]
        Reasoning["Reasoning Engine"]
        ActionHead["Action Head"]
    end

    subgraph "Implementation Entity (cheat-sheet/model_comparison.md)"
        SigLIP["SigLIP / ViT-22B [Vision]"]
        Gemma["Gemma 2B / Llama 2 [Lang]"]
        RECAP["RECAP Distillation [π0.7]"]
        ACP["Advantage Conditioned Policy [π*0.6]"]
        DCT["FAST Tokenization (DCT) [π0-FAST]"]
    end

    Backbone --> SigLIP
    Backbone --> Gemma
    Reasoning --> RECAP
    Reasoning --> ACP
    ActionHead --> DCT
```

### Core Evaluation Metrics
*   **Success Rate (SR)**: Ratio of successful episodes to total episodes [cheat-sheet/formulas.md:243-246]().
*   **Control Frequency**: High-level VLA typically operates at 3-10 Hz, while low-level joint controllers (PD) run at 500-1000 Hz [cheat-sheet/formulas.md:247-252]().
*   **Geodesic Loss**: The correct way to measure rotation error, avoiding the geometric asymmetry of MSE on rotation matrices [cheat-sheet/formulas.md:114-119]().

**Sources:** [question-bank/questions.md:18-35](), [cheat-sheet/formulas.md:212-258](), [cheat-sheet/model_comparison.md:56-66]()

---

# Page: Coding Challenges and 6D Pose Estimation

# Coding Challenges and 6D Pose Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [question-bank/code_answers.md](question-bank/code_answers.md)
- [question-bank/code_questions.md](question-bank/code_questions.md)
- [question-bank/leetcode_beginner_diary.md](question-bank/leetcode_beginner_diary.md)
- [question-bank/sixd_pose_estimation_interview_playbook.md](question-bank/sixd_pose_estimation_interview_playbook.md)
- [question-bank/sixd_pose_estimation_practical_workflows.md](question-bank/sixd_pose_estimation_practical_workflows.md)

</details>



This section provides a comprehensive technical guide to the coding evaluation framework and 6D pose estimation workflows within the VLA-Handbook. It bridges fundamental software engineering skills with specialized computer vision pipelines required for embodied AI.

## 1. Coding Challenge Domains

The handbook organizes technical evaluation into eight core domains, ranging from general-purpose programming to robotics-specific control algorithms [question-bank/code_questions.md:11-20]().

### 1.1 Python and Numerical Computing
*   **Core Concepts**: Focuses on memory-efficient processing of large datasets (e.g., 1GB+ logs) using line iteration and `Counter.update` to maintain constant memory complexity [question-bank/code_questions.md:28-29]().
*   **Data Structures**: Implementation of `LRU Cache` using Hash Maps and Doubly Linked Lists for $O(1)$ access [question-bank/code_questions.md:25-26]().
*   **Numerical Stability**: Implementation of stable `softmax` and `log-sum-exp` by subtracting the maximum value to prevent overflow [question-bank/code_questions.md:160-162]().

### 1.2 Data Formats and Preprocessing
*   **Sensor Fusion**: Methods for aligning visual and tactile data using `merge_asof` for timestamp-based nearest-neighbor matching [question-bank/code_questions.md:191-193]().
*   **Schema Validation**: Use of `Pandera` or `Pydantic` to enforce data integrity before batch processing [question-bank/code_questions.md:194-196]().

### 1.3 Machine Learning Infrastructure (PyTorch)
*   **Distributed Training**: Minimum DDP (Distributed Data Parallel) implementation including `init_process_group`, `DistributedSampler`, and rank-0 logging [question-bank/code_questions.md:53-55]().
*   **Optimization**: Use of Automatic Mixed Precision (AMP) with `GradScaler`, gradient clipping, and parameter grouping to exclude `LayerNorm` from weight decay [question-bank/code_questions.md:47-49, 62-64]().

### 1.4 Robotics Algorithms (SLAM and Control)
*   **Perception**: Feature matching (ORB/SIFT) combined with RANSAC for Homography or Essential Matrix estimation [question-bank/code_questions.md:85-87]().
*   **Control**: Implementation of discrete PID controllers with anti-windup, Pure Pursuit for path tracking, and MPC (Model Predictive Control) using QP solvers like OSQP [question-bank/code_questions.md:110-112, 113-115, 122-124]().

**Sources**: [question-bank/code_questions.md:11-196](), [question-bank/code_answers.md:21-31]()

---

## 2. 6D Pose Estimation Pipeline

The 6D pose estimation workflow is a critical perception component for downstream VLA tasks such as grasping and motion planning [question-bank/sixd_pose_estimation_interview_playbook.md:61-64]().

### 2.1 Technical Workflow
The pipeline follows a hierarchical structure from coarse detection to fine-grained refinement.

**6D Pose Estimation Data Flow**
```mermaid
graph TD
    subgraph Inputs ["Inputs [question-bank/sixd_pose_estimation_interview_playbook.md:14-18]"]
        A["RGB Image"]
        B["Depth Map"]
        C["Camera Intrinsics (K)"]
    end

    subgraph Detection ["1. Detection [question-bank/sixd_pose_estimation_interview_playbook.md:21-23]"]
        D["Detect/Segment"]
        E["BBox / Mask"]
    end

    subgraph InitPose ["2. Initial Pose [question-bank/sixd_pose_estimation_interview_playbook.md:27-30]"]
        F["PnP + RANSAC"]
        G["Rough T_obj^C"]
    end

    subgraph Refinement ["3. Refinement [question-bank/sixd_pose_estimation_interview_playbook.md:34-38]"]
        H["ICP (Point Cloud)"]
        I["Render-and-Compare"]
        J["Refined T_obj^C"]
    end

    subgraph Tracking ["4. Tracking [question-bank/sixd_pose_estimation_interview_playbook.md:42-45]"]
        K["Temporal Smoothing"]
        L["Re-init on Fail"]
    end

    A & B & C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```
**Sources**: [question-bank/sixd_pose_estimation_interview_playbook.md:11-66](), [question-bank/sixd_pose_estimation_practical_workflows.md:11-66]()

### 2.2 Key Mathematical Foundations
*   **Perspective-n-Point (PnP)**: Solves for object pose $(R, t)$ given 2D pixel coordinates and corresponding 3D model points [question-bank/sixd_pose_estimation_interview_playbook.md:84-91]().
*   **Iterative Closest Point (ICP)**: Refines the pose by iteratively minimizing the distance between the model point cloud and the observed depth-projected point cloud [question-bank/sixd_pose_estimation_interview_playbook.md:101-108]().
*   **Coordinate Transformations**: Essential for "Eye-in-Hand" systems where the final pose must be transformed from the camera frame to the robot base frame: $T_{obj}^{B} = T_{C}^{B} \cdot T_{obj}^{C}$ [question-bank/sixd_pose_estimation_interview_playbook.md:148-152, 187-192]().

### 2.3 Practical Implementations (Code Entities)
The handbook references specific libraries and functions used in production-grade 6D pose estimation.

**Natural Language to Code Entity Mapping**
| System Component | Code Entity / Library | Function/Role |
| :--- | :--- | :--- |
| **Numerical Ops** | `numpy`, `scipy.spatial.transform.Rotation` | Matrix math and rotation representations [question-bank/sixd_pose_estimation_interview_playbook.md:156-157]() |
| **PnP Solver** | `cv2.solvePnPRansac` | Pose estimation with outlier rejection [question-bank/code_questions.md:88-89]() |
| **Point Cloud** | `open3d` | ICP refinement and voxel downsampling [question-bank/sixd_pose_estimation_interview_playbook.md:200]() |
| **Augmentation** | `albumentations` | Training robust detection/segmentation models [question-bank/sixd_pose_estimation_interview_playbook.md:197]() |
| **Evaluation** | `Reprojection Error` | Measuring px-level distance between 3D projection and 2D image [question-bank/sixd_pose_estimation_interview_playbook.md:139-144]() |

**Sources**: [question-bank/sixd_pose_estimation_interview_playbook.md:153-212](), [question-bank/code_questions.md:88-90]()

---

## 3. Engineering Challenges and Failure Modes

### 3.1 Common Bottlenecks
*   **Motion Blur & Rolling Shutter**: Fast robot movement causes geometric distortion, leading to jitter in PnP/RANSAC results [question-bank/sixd_pose_estimation_interview_playbook.md:181-186]().
*   **Symmetry & Occlusion**: Objects with rotational symmetry or partial occlusions lead to multiple valid pose solutions, requiring multi-view fusion or temporal filtering [question-bank/sixd_pose_estimation_interview_playbook.md:121-125]().

### 3.2 Robustness Strategies
*   **Re-initialization**: When tracking confidence (based on inlier count or residual error) drops below a threshold, the system triggers a full detection/segmentation cycle [question-bank/sixd_pose_estimation_interview_playbook.md:173-179]().
*   **ROI (Region of Interest)**: Cropping the image around the last known object position to accelerate inference and reduce background noise [question-bank/sixd_pose_estimation_interview_playbook.md:161-163]().

**Sources**: [question-bank/sixd_pose_estimation_interview_playbook.md:160-193](), [question-bank/sixd_pose_estimation_practical_workflows.md:170-197]()

---

# Page: Company-Specific Interview Transcripts

# Company-Specific Interview Transcripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/asia.md](companies/asia.md)
- [question-bank/README.md](question-bank/README.md)
- [question-bank/anker_allin_embodied_ai_interview_2025.md](question-bank/anker_allin_embodied_ai_interview_2025.md)
- [question-bank/honor_embodied_ai_interview_2025.md](question-bank/honor_embodied_ai_interview_2025.md)
- [question-bank/questions.md](question-bank/questions.md)
- [question-bank/sharp_robotics_round2_coding_2025.md](question-bank/sharp_robotics_round2_coding_2025.md)
- [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md](question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md)
- [question-bank/xinghaitu_interview_infra_llm_2026.md](question-bank/xinghaitu_interview_infra_llm_2026.md)
- [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md](question-bank/zhongqing_robotics_embodied_vla_interview_2025.md)

</details>



This page synthesizes real-world interview transcripts from leading Chinese robotics and Embodied AI companies (2025-2026). It covers technical evaluations for roles involving Vision-Language-Action (VLA) models, surgical robotics, infrastructure engineering, and reinforcement learning. The content focuses on architectural trade-offs (e.g., VLM vs. Diffusion), distributed training optimization (ZeRO-1, DDP), and numerical computing challenges.

## 1. Tencent Robotics X: Embodied Surgery (2026)

The interview for the high-precision surgical scenario focuses on safety, closed-loop control, and long-horizon memory management [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:1-5]().

### 1.1 VLM and Diffusion Decoupling
In surgical scenarios requiring sub-millimeter precision, end-to-end (E2E) models face bottlenecks in observability and latency [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:20-22](). The recommended architecture decouples the system into three layers:
*   **High-level VLM**: Handles semantic understanding, stage identification, and constraint generation (e.g., "avoid this artery") [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:27-28]().
*   **Mid-level Diffusion/Flow**: Responsible for short-term action distribution and multi-modal sampling [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:28-29]().
*   **Low-level High-frequency Control**: Executes visual servoing or impedance control to handle tissue deformation [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:29-30]().

### 1.2 Long-Horizon Memory: Mamba vs. Transformer
For surgeries lasting hours, standard KV Cache in Transformers leads to memory explosion [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:68-69]().
*   **Transformer**: Uses explicit global attention with $O(N^2)$ complexity [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:87-94]().
*   **Mamba (SSM)**: Uses recursive states to compress history into a hidden state with $O(N)$ linear complexity [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:88-95]().
*   **Hybrid Strategy**: Use Mamba for continuous control and short-term dependencies, while externalizing critical milestones (e.g., "bleeding stopped") into a structured, searchable memory log [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:74-80]().

### 1.3 Closed-Loop Action Chunking
To handle real-time tissue deformation while using Action Chunking, the system employs a **Receding Horizon** approach: executing only the first few steps of a chunk before re-sampling based on new visual/force observations [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:39-43]().

**Data Flow: Surgical VLA Control Loop**
```mermaid
graph TD
    subgraph "Surgical_Environment"
        "Tissue_Deformation" --> "Visual_Sensors"
        "Force_Feedback" --> "Tactile_Sensors"
    end

    subgraph "VLA_Architecture"
        "Visual_Sensors" --> "VLM_Planner[VLM_Stage_Planner]"
        "VLM_Planner" -- "Constraints/Goals" --> "Action_Head[Diffusion_Flow_Head]"
        "Action_Head" -- "Action_Chunk" --> "MPC_Controller[Receding_Horizon_MPC]"
    end

    subgraph "Execution_Layer"
        "MPC_Controller" -- "Micro-step" --> "Low_Level_Servo[High_Freq_Servo]"
        "Low_Level_Servo" --> "Robot_Manipulator"
        "Robot_Manipulator" --> "Tissue_Deformation"
    end
    
    "Tactile_Sensors" --> "Low_Level_Servo"
```
Sources: [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:11-44](), [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:87-95]()

---

## 2. Xinghaitu: Infrastructure and LLM Foundations (2026)

This transcript focuses on the systems engineering side of large-scale VLA training, specifically memory optimization and data continuity [question-bank/xinghaitu_interview_infra_llm_2026.md:1-5]().

### 2.1 ZeRO-1 vs. DDP Memory Scaling
ZeRO-1 optimizes memory by sharding the optimizer states across $N$ GPUs while replicating parameters and gradients [question-bank/xinghaitu_interview_infra_llm_2026.md:22-25]().
*   **DDP Consumption**: $\approx 12 \text{ bytes/param}$ (2 for $W$, 2 for $\nabla W$, 8 for Adam $m,v$) [question-bank/xinghaitu_interview_infra_llm_2026.md:33-36]().
*   **ZeRO-1 Consumption**: $4 + \frac{8}{N} \text{ bytes/param}$. For a 4-GPU setup, this reduces consumption to $\approx 6 \text{ bytes/param}$ [question-bank/xinghaitu_interview_infra_llm_2026.md:38-47]().

### 2.2 Resume Continuity
To ensure seamless training resumption without data repetition or loss, the system must recover:
1.  **Sampler State**: `sampler.set_epoch(epoch)` and the batch offset [question-bank/xinghaitu_interview_infra_llm_2026.md:85-87]().
2.  **RNG States**: Python, NumPy, and PyTorch CUDA seeds to maintain shuffle/augmentation consistency [question-bank/xinghaitu_interview_infra_llm_2026.md:88-89]().
3.  **Distributed Indices**: `DistributedSampler` generates non-overlapping indices using the formula `indices[rank : total_size : num_replicas]` [question-bank/xinghaitu_interview_infra_llm_2026.md:126-131]().

### 2.3 Numerical Formats and Norms
*   **BF16 vs. FP16**: BF16 is preferred for large-scale training because its exponent range matches FP32, making it more robust against gradient spikes without requiring aggressive loss scaling [question-bank/xinghaitu_interview_infra_llm_2026.md:68-71]().
*   **RMSNorm**: Unlike LayerNorm, RMSNorm does not subtract the mean, only scaling by the root mean square, which reduces computational overhead [question-bank/xinghaitu_interview_infra_llm_2026.md:150-152]().

Sources: [question-bank/xinghaitu_interview_infra_llm_2026.md:22-49](), [question-bank/xinghaitu_interview_infra_llm_2026.md:68-89](), [question-bank/xinghaitu_interview_infra_llm_2026.md:123-135](), [question-bank/xinghaitu_interview_infra_llm_2026.md:148-152]()

---

## 3. Anker & Zhongqing: RL and Transformer Implementation (2025)

These interviews emphasize the mathematical foundations of Reinforcement Learning (RL) and the implementation details of the Transformer architecture.

### 3.1 Policy Gradient and Variance Reduction
Anker's technical evaluation focuses on the stability of the Policy Gradient [question-bank/anker_allin_embodied_ai_interview_2025.md:20-21]().
*   **Baseline Unbiasedness**: A baseline $b(s)$ can reduce variance without introducing bias, provided it does not depend on the action $a$ [question-bank/anker_allin_embodied_ai_interview_2025.md:66-75]().
*   **Implementation**: For robotic grasping (sparse rewards), the standard is using **Generalized Advantage Estimation (GAE)** with a $V(s)$ critic [question-bank/anker_allin_embodied_ai_interview_2025.md:100-107]().

### 3.2 Transformer "Hand-coding" (Zhongqing)
Zhongqing requires candidates to implement a single Transformer layer forward pass [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:25-26](). Key components include:
1.  **Linear Projections**: $Q, K, V$.
2.  **Scaled Dot-Product Attention**: $\text{softmax}(QK^T / \sqrt{d_k})V$.
3.  **Residual Connections and Normalization**: Pre-LN is preferred for stability [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:59-74]().

**Entity Mapping: Transformer Block Implementation**
```mermaid
graph LR
    subgraph "Zhongqing_Transformer_Implementation"
        "Input_Embedding" --> "LayerNorm_1"
        "LayerNorm_1" --> "MHA[Multi_Head_Attention]"
        "MHA" --> "Residual_1[x + attn_output]"
        "Residual_1" --> "LayerNorm_2"
        "LayerNorm_2" --> "FFN[Feed_Forward_Network]"
        "FFN" --> "Output[Residual_2]"
    end

    subgraph "Code_Symbols"
        "MHA" --- "Wq/Wk/Wv_Projections"
        "FFN" --- "Two_Layer_MLP"
        "LayerNorm_1" --- "Pre-LN_Strategy"
    end
```
Sources: [question-bank/anker_allin_embodied_ai_interview_2025.md:22-50](), [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:30-74]()

---

## 4. Sharp Robotics: Coding and Optimization (2025)

Sharp Robotics focuses on low-level numerical optimization and standard algorithmic patterns [question-bank/sharp_robotics_round2_coding_2025.md:1-6]().

### 4.1 Matrix Multiplication Optimization
Standard triple-loop matrix multiplication is cache-unfriendly because it traverses the second matrix by column [question-bank/sharp_robotics_round2_coding_2025.md:21-24]().
*   **Optimization (i-p-j order)**: By swapping the inner loops, the access pattern for both matrices $B$ and $C$ becomes row-continuous, significantly improving cache line utilization [question-bank/sharp_robotics_round2_coding_2025.md:45-58]().
*   **Tiling (Blocking)**: For matrices exceeding L2 cache, data is processed in blocks ($Ti \times Tp \times Tj$) to ensure the working set fits in cache [question-bank/sharp_robotics_round2_coding_2025.md:77-90]().

### 4.2 Top-K Selection
*   **Small K (e.g., 10)**: A **Min-Heap** of size $K$ is the most efficient, with $O(N \log K)$ time and $O(K)$ space [question-bank/sharp_robotics_round2_coding_2025.md:125-135]().
*   **Large K**: **Quickselect** (implemented via `std::nth_element` in C++) provides expected $O(N)$ performance [question-bank/sharp_robotics_round2_coding_2025.md:174-186]().

Sources: [question-bank/sharp_robotics_round2_coding_2025.md:27-64](), [question-bank/sharp_robotics_round2_coding_2025.md:77-91](), [question-bank/sharp_robotics_round2_coding_2025.md:125-152](), [question-bank/sharp_robotics_round2_coding_2025.md:188-191]()

---

# Page: Industry Landscape: Companies and Market Intelligence

# Industry Landscape: Companies and Market Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/README.md](companies/README.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/embodied_ai.md](companies/embodied_ai.md)
- [companies/industry_reports/README.md](companies/industry_reports/README.md)
- [companies/industry_reports/guojin_force_control_torque_sensors_2026.md](companies/industry_reports/guojin_force_control_torque_sensors_2026.md)
- [companies/international.md](companies/international.md)
- [companies/limx_dynamics_series_b_200m_2026.md](companies/limx_dynamics_series_b_200m_2026.md)
- [companies/startups.md](companies/startups.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)

</details>



This page provides a high-level overview of the global robotics and embodied AI industry. It maps the ecosystem from hardware OEMs (Original Equipment Manufacturers) to "Software-First" foundation model players, covering regional clusters, valuation data, and strategic shifts in the market. The content is organized within the `companies/` directory, which serves as a living database for market intelligence and career planning.

## Market Overview and The "Lumos Index"

The industry is currently transitioning from specialized industrial automation to general-purpose embodied AI. A key metric used to evaluate this transition is the **Lumos Index**, proposed by the founders of Lumos Robot [companies/china.md:74-76]():

$$\text{Lumos Index} = \frac{\text{Scene Value}}{\text{Data Cost} \times \text{Hardware Cost}}$$

This formula highlights the industry's focus on driving down the denominator—specifically data and hardware costs—to unlock the value of diverse robotic applications.

### Global Ecosystem Mapping
The following diagram bridges the high-level industry segments to specific entities and files within the codebase:

**Diagram: Industry Segments to Code Entities**
```mermaid
graph TD
    subgraph "Industry_Landscape"
        A["Hardware OEMs"] --> B["Chinese Ecosystem"]
        A --> C["International Players"]
        D["Software & Platforms"] --> E["Foundation Models"]
        D --> F["Data Infrastructure"]
    end

    subgraph "Codebase_Entities"
        B --- G["companies/china.md"]
        C --- H["companies/international.md"]
        E --- I["companies/embodied_ai.md"]
        F --- J["Lumos Robot (FastUMI Pro)"]
        G --- K["Unitree (G1/H1)"]
        H --- L["Tesla (Optimus)"]
    end

    G --> M["#7.1 Chinese Robotics Ecosystem"]
    H --> N["#7.2 International Players"]
    I --> N
```
Sources: [companies/china.md:13-32](), [companies/international.md:9-16](), [companies/embodied_ai.md:9-15](), [companies/README.md:18-64]()

---

## 7.1 Chinese Robotics Ecosystem

The Chinese market is characterized by rapid iteration, a robust supply chain (centered in Shenzhen), and a strong push toward humanoid mass production. As of 2026, the top 10 Chinese humanoid companies have a combined valuation exceeding **170 billion RMB** [companies/china_humanoid_robot_valuation_top10_2026.md:11]().

### Regional Clusters and Strategic Leads
*   **Shenzhen (Supply Chain/Manufacturing)**: Home to 50% of the top-valued companies, including **UBTech** (the "first humanoid stock") and **Unitree** [companies/china_humanoid_robot_valuation_top10_2026.md:22-26]().
*   **Beijing (Brain/Platform)**: Focused on high-level reasoning and world models, featuring entities like **Galbot** (Galaxy General) and **Galaxea** (Star Sea Chart) [companies/china_humanoid_robot_valuation_top10_2026.md:23-28]().
*   **Shanghai/Hangzhou (Locomotion/WBC)**: Leaders in dynamic movement and Whole-Body Control (WBC), such as **Agibot** and **LimX Dynamics** [companies/china_humanoid_robot_valuation_top10_2026.md:24-27]().

### Key Market Signals
The ecosystem is seeing significant "IPO signals" through corporate restructuring (股改). For example, **Galbot** and **Galaxea** initiated restructuring in late 2025 and early 2026, respectively [companies/china.md:43-51]().

For details on regional clusters, top-10 valuations, and the "Super Data Factory" model (Lumos Robot), see **[Chinese Robotics Ecosystem](#7.1)**.

Sources: [companies/china.md:36-63](), [companies/china_humanoid_robot_valuation_top10_2026.md:35-45](), [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:8]()

---

## 7.2 International Players and Embodied AI Startups

The international landscape is dominated by "Software-First" pioneers and tech giants integrating robotics with massive data flywheels.

### One Brain, Many Forms (一脑多型)
A major architectural trend is the decoupling of the "Brain" (VLA foundation models) from the "Body" (diverse hardware forms). 
*   **Physical Intelligence (π0)** and **Covariant (RFM-1)** focus on universal models that can be deployed across different OEMs [companies/embodied_ai.md:10-12]().
*   **Tesla (Optimus)** leverages its FSD (Full Self-Driving) data pipeline to create a closed-loop vertically integrated system [companies/international.md:9]().

### Performance Metrics for Deployment
Companies like **DYNA Robotics** are shifting the focus from "success rate in labs" to "hours of autonomous operation" (e.g., 24-hour continuous operation with 99.4% success) [companies/international.md:36]().

**Diagram: Architectural Trends and Data Flywheels**
```mermaid
graph LR
    subgraph "Data_Flywheel"
        DF1["Human Videos"] --> DF2["VGM (Video Gen Model)"]
        DF2 --> DF3["Synthetic Data"]
        DF3 --> DF4["VLA Model"]
    end

    subgraph "Code_References"
        DF2 --- R1["LimX VGM"]
        DF4 --- R2["π0 (Physical Intelligence)"]
        R1 --- R3["companies/limx_dynamics_series_b_200m_2026.md"]
        R2 --- R4["companies/embodied_ai.md"]
    end

    DF4 --> Body1["Humanoid"]
    DF4 --> Body2["Dexterous Hand"]
    DF4 --> Body3["Wheeled Base"]
```
Sources: [companies/international.md:30-41](), [companies/embodied_ai.md:19-24](), [companies/limx_dynamics_series_b_200m_2026.md:39-59]()

For details on global leaders like Tesla, Figure AI, 1X Technologies, and the rise of the Agentic OS (LimX COSA), see **[International Players and Embodied AI Startups](#7.2)**.

Sources: [companies/international.md:10-13](), [companies/limx_dynamics_series_b_200m_2026.md:39-42]()

---

## Industry Reports and Market Intelligence

The `companies/industry_reports/` directory contains technical digests of market analyses, translating financial narratives into engineering requirements.

*   **Dexterous Hands**: Analysis of the 20-DOF+ hand market and the shift toward integrated direct-drive vs. tendon-driven designs [companies/industry_reports/README.md:7]().
*   **Force Control**: Why robots require 6-axis force/torque sensors for compliant interaction (e.g., polishing, assembly) and the supply chain bottlenecks for strain gauges [companies/industry_reports/guojin_force_control_torque_sensors_2026.md:11-24]().

### Summary Table: Market Entities and Tech Focus

| Entity Category | Key Players | Core Tech Focus | File Reference |
| :--- | :--- | :--- | :--- |
| **Full-Stack Humanoid** | UBTech, Tesla, Agibot | WBC + VLA + Hardware | [companies/china.md:13-16]() |
| **Foundation Models** | Physical Intelligence, Skild AI | π0, Skild Brain | [companies/embodied_ai.md:12-13]() |
| **Data Infrastructure** | Lumos Robot | FastUMI Pro, Data Sync | [companies/china.md:78-82]() |
| **Open Source Infra** | RoboParty, Hugging Face | Roboto_Origin, LeRobot | [companies/china.md:19]() |

Sources: [companies/china.md:11-32](), [companies/embodied_ai.md:7-17](), [companies/industry_reports/README.md:7-9]()

---

# Page: Chinese Robotics Ecosystem

# Chinese Robotics Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/README.md](companies/README.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/industry_reports/README.md](companies/industry_reports/README.md)
- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [companies/industry_reports/guojin_force_control_torque_sensors_2026.md](companies/industry_reports/guojin_force_control_torque_sensors_2026.md)
- [companies/limx_dynamics_series_b_200m_2026.md](companies/limx_dynamics_series_b_200m_2026.md)
- [companies/startups.md](companies/startups.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)

</details>



The Chinese robotics landscape is characterized by rapid iteration, regional specialization, and a massive push toward humanoid platforms and Vision-Language-Action (VLA) integration. This page details the market structure, regional clusters, key startups, and industrial signals (such as IPO preparations) as of early 2026.

Sources: [companies/china.md:1-4](), [companies/README.md:1-15]()

## 1. Market Overview and Valuation (2026)

As of 2026, the total valuation of the top 10 Chinese humanoid robot companies has exceeded **170 billion RMB** [companies/china_humanoid_robot_valuation_top10_2026.md:11-11](). The ecosystem is currently in a state of high differentiation with several competing strategic "schools":
*   **Full-Stack OEMs**: Companies like **UBTech** and **Agibot** that develop everything from core actuators to VLA "brains" [companies/china_humanoid_robot_valuation_top10_2026.md:59-61]().
*   **Simulation & Data First**: Entities like **Galbot** (Galaxy General) focusing on generating billions of synthetic data points to bootstrap real-world performance [companies/china_humanoid_robot_valuation_top10_2026.md:60-60]().
*   **Brain-First/World Models**: Startups like **Galaxea** (Star Sea Image) that prioritize the "Embodied Foundation Model" (EFM) over hardware [companies/china_humanoid_robot_valuation_top10_2026.md:65-65]().

### Top 10 Humanoid Valuations (Snapshot)

| Rank | Company | City | Valuation (Est.) | Key Strategy |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **UBTech** | Shenzhen | 60B+ RMB | Listed (HK.9880); industrial deployment with GAC/BYD [companies/china_humanoid_robot_valuation_top10_2026.md:22-22](). |
| 2 | **Galbot** | Beijing | 20B RMB | Simulation-driven; 7x24 autonomous retail focus [companies/china_humanoid_robot_valuation_top10_2026.md:23-23](). |
| 3 | **Agibot** | Shanghai | 15B RMB | High talent density; rapid hardware iteration (Expedition A2) [companies/china_humanoid_robot_valuation_top10_2026.md:24-24](). |
| 4 | **Dobot** | Shenzhen | 14B+ RMB | Leveraging collaborative arm expertise for humanoid precision [companies/china_humanoid_robot_valuation_top10_2026.md:25-25](). |
| 5 | **Unitree** | Hangzhou | 12B+ RMB | Quadruped market leader; cost-disruptor (G1/H1) [companies/china_humanoid_robot_valuation_top10_2026.md:26-26](). |

Sources: [companies/china_humanoid_robot_valuation_top10_2026.md:11-31]()

## 2. Regional Clusters and IPO Signals

The ecosystem is geographically clustered, with specific cities dominating different parts of the value chain:
*   **Shenzhen (Supply Chain & Manufacturing)**: Home to 50% of the top 10 companies by valuation. Focuses on commercialization speed and hardware integration [companies/china_humanoid_robot_valuation_top10_2026.md:39-44]().
*   **Beijing (Algorithms & Research)**: Centered around top universities (Tsinghua, PKU). Dominates the "Brain" and "Platform" narratives [companies/china_humanoid_robot_valuation_top10_2026.md:44-44]().
*   **Hangzhou (Locomotion & Inspection)**: Strong focus on quadruped and specialized industrial robotics [companies/china_humanoid_robot_valuation_top10_2026.md:44-44]().

### Beijing OEM IPO Signals (股改 Restructuring)
A significant trend in 2025-2026 is the formal "Joint-Stock Restructuring" (股改), a critical precursor to an IPO in China.

| Entity | Brand | Signal Date | Notes |
| :--- | :--- | :--- | :--- |
| **Galbot** | GALBOT | 2025-11-27 | Restructured into a joint-stock company [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:23-23](). |
| **Galaxea** | GALAXEA | 2026-01 | Renamed and restructured [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:24-24](). |

Sources: [companies/china.md:43-63](), [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:11-36]()

## 3. Key Entities and Technical Narratives

### ByteDance Seed (GR-3)
ByteDance's Seed team focuses on large-scale VLA models. Their **GR-3** (40B parameters) is among the world's largest VLA models, and their **GR-RL** system was the first to demonstrate a humanoid robot tying shoelaces on real hardware [companies/china.md:13-13]().

### Lumos Robot (鹿明机器人)
Lumos Robot operates as a "Super Data Factory" rather than a robot OEM. They focus on the **Lumos Index**, a metric defined as:
`Lumos Index = Scene Value / (Data Cost × Hardware Cost)` [companies/china.md:74-75]().
Their technical stack includes the **FastUMI Pro** system, which reduced data collection costs by 80% and achieved 60Hz multi-modal synchronization [companies/china.md:78-82]().

### Boundless Intelligence (智在无界)
Founded by Prof. Zongqing Lu (PKU), this startup focuses on bypassing the "data bottleneck" by using a scaleable learning framework for internet videos [companies/startups.md:5-15]().

### Multi-Agent and OS Trends
**LimX Dynamics** has introduced the **LimX COSA**, an "Agentic OS" that merges high-level reasoning with Whole-Body Control (WBC) [companies/limx_dynamics_series_b_200m_2026.md:39-43](). This reflects the "One Brain, Many Forms" (一脑多型) architectural trend [companies/china.md:51-51]().

## 4. System Architecture and Data Flow

The following diagrams illustrate the transition from high-level market intelligence to the technical implementation of data and control systems within these companies.

### 4.1 Data-to-Policy Pipeline (Lumos/UMI Pattern)
This diagram maps the data collection entities mentioned in the "Lumos Robot" profile to the VLA training pipeline.

Title: "Data Factory to VLA Training Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scene Value Definition"]
        B["Lumos Index Optimization"]
    end

    subgraph "Code Entity Space"
        C["FastUMI_Pro_Collector"] --> D["Multi_Modal_Sync_60Hz"]
        D --> E["Industrial_Data_Filter_8_Stage"]
        E --> F["VLA_Scaling_Law_Dataset"]
        F --> G["VLA_Model_Training"]
    end

    A -.-> B
    B -.-> C
```
Sources: [companies/china.md:74-88]()

### 4.2 Brain-Cerebellum Integration (LimX/Helix Pattern)
This diagram illustrates the hierarchical control structure (S2/S1/S0) used by leading Chinese humanoid teams to bridge semantic reasoning and hardware execution.

Title: "Hierarchical Embodied Control Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Task["'Pick up the red bottle'"]
    end

    subgraph "Code Entity Space (Agentic OS)"
        S2["S2_Semantic_Planner (VLM)"]
        S1["S1_Joint_Target_Generator (200Hz)"]
        S0["S0_WBC_Executor (1kHz)"]
        
        Task --> S2
        S2 --> S1
        S1 --> S0
        S0 --> Hardware["Joint_Actuators / PWM"]
    end
```
Sources: [reports/biweekly/2026-01-15_to_2026-01-28.md:81-88](), [companies/limx_dynamics_series_b_200m_2026.md:48-52]()

## 5. Industrial Components: Force Control

A critical bottleneck in the Chinese ecosystem is the production of **Six-Dimensional Force/Torque Sensors**.
*   **Active Compliance**: The industry is moving from passive mechanical springs to active compliance via sensors [companies/industry_reports/guojin_force_control_torque_sensors_2026.md:30-34]().
*   **Cost Barrier**: High-end sensors (e.g., ATI) cost between $4k–$8k, driving domestic companies like **Keli Sensing** and **Kunwei Technology** to focus on "Strain Gauge" (电阻应变式) localization [companies/industry_reports/guojin_force_control_torque_sensors_2026.md:51-79]().

Sources: [companies/industry_reports/guojin_force_control_torque_sensors_2026.md:11-79]()

---

# Page: International Players and Embodied AI Startups

# 7.2 International Players and Embodied AI Startups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/README.md](companies/README.md)
- [companies/asia.md](companies/asia.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/embodied_ai.md](companies/embodied_ai.md)
- [companies/international.md](companies/international.md)
- [companies/startups.md](companies/startups.md)
- [question-bank/anker_allin_embodied_ai_interview_2025.md](question-bank/anker_allin_embodied_ai_interview_2025.md)
- [question-bank/honor_embodied_ai_interview_2025.md](question-bank/honor_embodied_ai_interview_2025.md)
- [question-bank/sharp_robotics_round2_coding_2025.md](question-bank/sharp_robotics_round2_coding_2025.md)
- [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md](question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md)
- [question-bank/xinghaitu_interview_infra_llm_2026.md](question-bank/xinghaitu_interview_infra_llm_2026.md)
- [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md](question-bank/zhongqing_robotics_embodied_vla_interview_2025.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)

</details>



This page provides a technical overview of the global embodied AI landscape, covering international giants, emerging startups, and the Asian robotics ecosystem. It details the architectural shift toward "One Brain, Many Forms" (一脑多型), the engineering challenges of the Data Flywheel, and competitive benchmarks for commercial deployment.

## 1. Global Industry Landscape

The international robotics market is characterized by a split between "Hardware-First" legacy players transitioning to AI and "Software-First" startups building foundation models for physical interaction.

### 1.1 International Key Players
The following table summarizes the core technical focus and commercial status of leading international entities.

| Company | Core Product | Primary Domain | Technical Differentiator |
| :--- | :--- | :--- | :--- |
| **Tesla** | Optimus Gen 2 | Humanoid | Vertical integration of FSD data pipeline and mass-manufacturing. |
| **Figure AI** | Figure 01/02 | Humanoid | End-to-end VLA models with OpenAI/NVIDIA backing; deployed in BMW factories. |
| **Boston Dynamics** | Atlas (Electric) | Humanoid/Quadruped | Industry-leading Whole-Body Control (WBC) and dynamic locomotion. |
| **1X Technologies** | Eve / Neo | Humanoid | World Model approach (1X World Model) combining video prediction and IDM. |
| **Physical Intelligence** | π0 (Pi0) | VLA Foundation | Cross-embodiment foundation models for diverse robotic platforms. |
| **DYNA Robotics** | DYNA-1 | Commercial VLA | Reward Model (RM) driven continuous deployment for high-throughput tasks. |

**Sources**: [companies/international.md:7-16](), [companies/README.md:101-105]()

### 1.2 Asian Robotics Ecosystem (Excluding China)
The Asian market (SG/JP/KR/TW) leverages deep roots in precision manufacturing and collaborative robotics (Cobots).

*   **Japan**: Focuses on precision and healthcare (Toyota TRI, Kawasaki Kaleido, Cyberdyne HAL). [companies/asia.md:14-18]()
*   **South Korea**: Rapid advancement in humanoids and cobots, heavily supported by Samsung and KAIST (Rainbow Robotics HUBO, Doosan Robotics). [companies/asia.md:24-28]()
*   **Singapore**: Strong emphasis on service and high-precision manufacturing automation (LionsBot, Eureka Robotics). [companies/asia.md:9-13]()
*   **Taiwan, China**: Global leaders in cobots and hardware supply chains (Techman Robot, HIWIN). [companies/asia.md:19-22]()

**Sources**: [companies/asia.md:7-29]()

---

## 2. Technical Architecture Trends

### 2.1 One Brain, Many Forms (一脑多型)
A dominant trend in 2025-2026 is the decoupling of the "General Brain" (VLA Foundation Model) from the specific robotic "Body" (本体). This allows a single model to control wheel-based, bipedal, and quadrupedal forms by mapping high-level intentions to body-specific motion priors.

**Diagram: Cross-Embodiment Data Flow**
This diagram illustrates how a unified VLA backbone (The Brain) interfaces with heterogeneous hardware entities.

```mermaid
graph TD
    subgraph "Natural Language & Vision Space"
        User_Task["'Fold the laundry'"] -- "Tokenized Instruction" --> VLA_Backbone["VLA_Backbone (e.g., Pi0, OpenVLA)"]
        Vision_Stream["Camera_RGB (60Hz)"] -- "Visual Embeddings" --> VLA_Backbone
    end

    subgraph "Unified Action Space"
        VLA_Backbone -- "Delta_Pose / Action_Chunks" --> Action_Head["Action_Generation_Head (Diffusion/Flow)"]
    end

    subgraph "Code Entity Space (Embodiment Layer)"
        Action_Head -- "Normalized Action" --> Controller_Adapter["Controller_Adapter Class"]
        Controller_Adapter -- "WBC_Target" --> Unitree_G1["Unitree_G1_Entity"]
        Controller_Adapter -- "Joint_Torque" --> Figure_02["Figure_02_Entity"]
        Controller_Adapter -- "Velocity_CMD" --> Galbot_G1["Galbot_G1_Entity"]
    end

    style VLA_Backbone stroke-width:4px
    style Controller_Adapter stroke-dasharray: 5 5
```
**Sources**: [companies/china.md:51-54](), [companies/startups.md:22-25](), [companies/china_humanoid_robot_valuation_top10_2026.md:59-68]()

### 2.2 The Reward Model (RM) and Data Flywheel
Startups like DYNA Robotics emphasize the use of **Reward Models** to close the data loop. Instead of relying solely on successful demonstrations (Behavior Cloning), the RM evaluates autonomous trials to identify "Intentional Error Recovery" opportunities.

**Key Implementation Metrics for Commercial VLA**:
*   **Throughput**: Measuring tasks per hour (e.g., DYNA-1 achieves ~60% human speed in laundry folding). [companies/international.md:36-37]()
*   **Intervention-Free Duration**: Moving from 30-minute demos to 24-hour continuous operation. [companies/international.md:54-55]()
*   **Success Rate**: Targeting 99%+ for commercial viability. [companies/international.md:63-64]()

**Sources**: [companies/international.md:30-49]()

---

## 3. The Data Flywheel Cold-Start Challenge

The primary bottleneck for embodied AI is the cost and scarcity of high-quality physical data. Companies are adopting three main strategies to overcome this:

1.  **Simulation-to-Real (Sim2Real)**: Using "Real2Sim2Real" engines (e.g., Galaxea RSR) to generate billions of synthetic data points in physics-accurate environments. [companies/china_humanoid_robot_valuation_top10_2026.md:23-28]()
2.  **Internet Video Pre-training**: Frameworks like those used by Boundless Intelligence (智在无界) learn "Human-to-Robot" cross-modal transfer from large-scale YouTube/TikTok datasets. [companies/startups.md:18-21]()
3.  **Super Data Factories**: Entities like Lumos Robot (鹿明机器人) act as "Water Carriers," reducing data collection costs by 80% through specialized hardware (FastUMI Pro) and millisecond-level multimodal synchronization. [companies/china.md:71-82]()

**Diagram: Data Factory Pipeline**
Associating system components with data processing entities.

```mermaid
graph LR
    subgraph "Data Acquisition"
        UMI["FastUMI_Pro_System"] -- "60Hz Raw Stream" --> Sync_Module["Multimodal_Sync_Engine"]
    end

    subgraph "Quality Control (8-Stage Eval)"
        Sync_Module -- "Millisecond Aligned" --> Noise_Filter["Jitter_Drift_Detector"]
        Noise_Filter -- "Clean Data" --> Info_Density_Eval["Instruction_Meaning_Scorer"]
    end

    subgraph "Training Pipeline"
        Info_Density_Eval -- "95% Validity" --> HDF5_Store["Physical_Petroleum_Dataset (S3)"]
        HDF5_Store --> Training_Loop["VLA_SFT_Trainer"]
    end

    style UMI stroke-width:2px
    style HDF5_Store stroke-width:4px
```
**Sources**: [companies/china.md:78-91]()

---

## 4. Competitive Benchmarks and Valuations (2026)

As of early 2026, the Chinese humanoid market alone is valued at over **170 billion RMB**, with a high concentration in Shenzhen.

| Company | Valuation (Est.) | Strategic Focus | Signal |
| :--- | :--- | :--- | :--- |
| **UBTech** | 60B+ RMB | Full-stack Industrial | 1.3B+ RMB order for Walker series. |
| **Galbot** | 20B RMB | Simulation-First | 7x24 autonomous retail deployment. |
| **Agibot** | 15B RMB | High-speed Iteration | 39% market share in 2025 shipments. |
| **Unitree** | 12B+ RMB | Cost-Performance | R1 humanoid starting at 39.9k RMB. |
| **X Square** | 10B RMB | End-to-End VLA | 10B valuation reached in 18 months. |

**Sources**: [companies/china_humanoid_robot_valuation_top10_2026.md:11-31](), [companies/china.md:13-32]()

---

## 5. Engineering Interview Insights

Technical interviews at top-tier firms (Tencent Robotics X, Honor, Anker) focus on the following core domains:

*   **VLM-Diffusion Decoupling**: Why separate high-level reasoning (VLM) from low-level action generation (Diffusion)? (Answer: Safety, interpretability, and frequency alignment). [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:16-30]()
*   **Action Chunking vs. Real-time Feedback**: Handling dynamic environment changes (e.g., tissue deformation in surgery) during a pre-planned action chunk. [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:36-44]()
*   **Inference Infrastructure**: Optimizing KV Cache for long-horizon tasks and comparing Transformer vs. Mamba for linear scaling. [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:68-96]()
*   **Control Theory**: MPC (Model Predictive Control) principles vs. LQR/PID, and fallback strategies when solvers fail. [question-bank/anker_allin_embodied_ai_interview_2025.md:119-159]()

**Sources**: [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:1-180](), [question-bank/honor_embodied_ai_interview_2025.md:37-88](), [question-bank/anker_allin_embodied_ai_interview_2025.md:119-161]()

---

# Page: Research Reports and Intelligence Archives

# Research Reports and Intelligence Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [memory/blog/archives/vla-social-intel/README.md](memory/blog/archives/vla-social-intel/README.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)
- [reports/cross-domain/README.md](reports/cross-domain/README.md)

</details>



The `reports/` and `memory/` directories serve as the centralized intelligence hub of the VLA-Handbook. This section provides a structured overview of the biweekly technical analysis, daily social signals, and cross-domain strategic reports that track the convergence of Vision-Language-Action models and robotics hardware.

## Intelligence Architecture Overview

The reporting system is divided into high-frequency social monitoring and medium-frequency technical synthesis. This dual-track approach ensures that the handbook captures both immediate community trends and long-term research trajectories.

### Information Flow and Code Entity Mapping

The following diagram illustrates how raw signals from the community and research papers are processed into the structured report entities found in the codebase.

**Intelligence Pipeline: From Signal to Archive**

```mermaid
graph TD
    subgraph "Natural Language Space (Sources)"
        RSS["RSS Feeds"]
        XHS["Xiaohongshu Community"]
        GH["GitHub Issues/Commits"]
    end

    subgraph "Processing Logic (scripts/)"
        Pulsar["Pulsar-KenVersion Engine"]
        S1["vla-rss-collect"]
        S2["run-vla-daily-two-phase"]
    end

    subgraph "Code Entity Space (Storage)"
        D_Intel["memory/blog/archives/vla-social-intel/"]
        X_Intel["memory/blog/archives/xiaohongshu-community/"]
        B_Report["reports/biweekly/"]
        Ref["reflection_*.md"]
    end

    RSS --> S1
    XHS --> S2
    GH --> Pulsar
    S1 --> D_Intel
    S2 --> X_Intel
    Pulsar --> B_Report
    B_Report --> Ref
```

Sources: [reports/biweekly/README.md:14-15](), [memory/blog/archives/vla-social-intel/README.md:1-10]()

---

## Biweekly Technical Reports

The `reports/biweekly/` directory contains deep-dive technical syntheses published every 14 days [reports/biweekly/README.md:1-3](). These reports follow a standardized schema (Parts A-F) to ensure consistency across research domains.

### Standardized Report Schema
Each report is structured to cover the entire VLA stack:
*   **Part A — VLA Models / Training Paradigms**: Analysis of models like `LingBot-VLA` or world model surveys [reports/biweekly/2026-01-15_to_2026-01-28.md:15-31]().
*   **Part B — Dexterous / Tactile / In-Hand**: Hardware and sensing updates such as `DexRobot DexHand021` [reports/biweekly/2026-01-15_to_2026-01-28.md:47-64]().
*   **Part C — Humanoid WBC / System Architecture**: Whole-body control templates like the `S0/S1/S2` hierarchy used in `Figure Helix 02` [reports/biweekly/2026-01-15_to_2026-01-28.md:79-82]().
*   **Part D — Data / Benchmarks / Infrastructure**: New datasets like `VTDexManip` [reports/biweekly/2026-01-15_to_2026-01-28.md:97-100]().
*   **Part E — Failure Modes to Watch**: Identification of emerging risks like "Binary Tactile Threshold Drift" [reports/biweekly/2026-01-15_to_2026-01-28.md:114-118]().
*   **Part F — Future Watchlist**: Signals to track in the next cycle [reports/biweekly/2026-01-15_to_2026-01-28.md:122-128]().

### Prediction Verification System
A unique feature of these reports is the `reflection_*.md` document. This system uses a 3-tier verification status to track the accuracy of previous technical forecasts:
*   ✅ **Verified**: Prediction occurred as expected.
*   ❌ **Failed**: Technical direction diverged.
*   ⏳ **Pending**: Signal is still developing.

For details on the specific technical findings and the WBC hierarchy, see [Biweekly Technical Reports](#8.1).

Sources: [reports/biweekly/README.md:23](), [reports/biweekly/2026-01-15_to_2026-01-28.md:1-130]()

---

## VLA Social Intelligence Archive

The `memory/blog/archives/vla-social-intel/` directory serves as the high-frequency "sensor" of the repository, monitoring daily community activity and social signals [memory/blog/archives/vla-social-intel/README.md:1-10]().

### Manifest-Detail Pattern
The archive uses a structured `README.md` as a manifest (index) that links to date-stamped `.md` files [memory/blog/archives/vla-social-intel/README.md:3-82](). This allows for rapid scanning of the intelligence timeline.

### Binary Signal Classification
To maintain a high signal-to-noise ratio, reports are classified into two primary categories:
1.  **Positive Signal**: Contains specific community developments, product launches, or technical leaks.
2.  **Null Signal**: Marked as "无重大信号" (No significant signals) to indicate that monitoring was active but nothing noteworthy occurred [memory/blog/archives/vla-social-intel/README.md:5-6]().

### Data Entity Relationship

The following diagram shows how the social intelligence archives relate to the industrial monitoring reports.

**Social Intelligence to Industrial Context**

```mermaid
classDiagram
    class SocialIntelArchive {
        +String date
        +String summary
        +checkSignal()
    }
    class XiaohongshuCommunity {
        +URL collection
        +Pipeline pipeline
    }
    class IndustryReport {
        +String company_name
        +String ipo_signal
        +List listed_backers
    }
    
    SocialIntelArchive --> XiaohongshuCommunity : "feeds data"
    XiaohongshuCommunity --> IndustryReport : "identifies trends"
    IndustryReport ..> "companies/industry_reports/" : "stored in"
```

For details on the daily monitoring system and the Xiaohongshu pipeline, see [VLA Social Intelligence Archive](#8.2).

Sources: [memory/blog/archives/vla-social-intel/README.md:1-85](), [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:1-5]()

---

## Cross-Domain Strategic Reports

Located in `reports/cross-domain/`, these reports focus on technical convergence between the VLA/Robotics domain and the broader AI Application ecosystem [reports/cross-domain/README.md:1-3]().

These reports are triggered only when data density across both domains reaches a critical threshold to identify "Cross-Domain Technical Convergence Points" [reports/cross-domain/README.md:3-5](). They analyze how large-scale model infrastructure from the LLM world is being adapted for real-time physical control.

Sources: [reports/cross-domain/README.md:1-6]()

---

# Page: Biweekly Technical Reports

# Biweekly Technical Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/2026-03-11.md](reports/biweekly/2026-03-11.md)
- [reports/biweekly/2026-05-20.md](reports/biweekly/2026-05-20.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)
- [reports/biweekly/reflection_2026-02-26.md](reports/biweekly/reflection_2026-02-26.md)
- [reports/biweekly/reflection_2026-05-20.md](reports/biweekly/reflection_2026-05-20.md)

</details>



The Biweekly Technical Reports serve as the primary intelligence mechanism for the VLA-Handbook project, providing a standardized, high-cadence analysis of the Vision-Language-Action (VLA) research landscape and industrial progress [reports/biweekly/README.md:1-4](). These reports aggregate data from the Pulsar automated pipeline, commit history, and social intelligence sensors to identify method family trends, technical breakthroughs, and emerging failure modes [reports/biweekly/2026-03-11:1-5]().

## Report Schema and Structure

Each biweekly report follows a standardized schema (Parts A-F) to ensure consistency across the longitudinal archive [reports/biweekly/2026-01-15_to_2026-01-28:15-128]().

| Part | Title | Scope |
| :--- | :--- | :--- |
| **Part A** | VLA Models & Training | Architecture templates (e.g., LingBot-VLA), flow matching vs. diffusion, and world model surveys [reports/biweekly/2026-01-15_to_2026-01-28:15-43](). |
| **Part B** | Dexterous & Tactile | Visuo-tactile pretraining, binary tactile signals, and hardware like DexHand021 [reports/biweekly/2026-01-15_to_2026-01-28:47-75](). |
| **Part C** | Humanoid WBC | 3-tier control hierarchies (S2/S1/S0) and full-body autonomy systems like Figure Helix 02 [reports/biweekly/2026-01-15_to_2026-01-28:79-93](). |
| **Part D** | Data & Benchmarks | Standardization of visual-tactile datasets (VTDexManip) and saturation of LIBERO/CALVIN [reports/biweekly/2026-01-15_to_2026-01-28:97-110](). |
| **Part E** | Failure Modes | Watchlist for recurring issues like tactile threshold drift and Sim2Real contact breaks [reports/biweekly/2026-01-15_to_2026-01-28:114-118](). |
| **Part F** | Future Watchlist | Prediction signals for upcoming technical shifts or technical detail releases [reports/biweekly/2026-01-15_to_2026-01-28:122-128](). |

**Sources:** [reports/biweekly/README.md:1-23](), [reports/biweekly/2026-01-15_to_2026-01-28:1-130]()

## Method Family Trends (SURGE vs. Decay)

The reporting system tracks the "acceleration" of specific research directions. A "SURGE" signal is triggered when a method family (e.g., `rl_finetuning`) shows a significant increase in paper volume and commit frequency relative to its historical baseline [reports/biweekly/2026-03-11:7-15]().

### Convergence Signals
The reports identify "technical convergence," where the community settles on a specific architecture or training pipeline.
*   **Action Head Convergence**: Flow Matching (e.g., `CoLA-Flow`, `GeCO`) has largely superseded Diffusion Policy due to sampling efficiency and deterministic velocity fields [reports/biweekly/2026-05-20:11-19]().
*   **Post-Training Convergence**: RL Finetuning (e.g., `π-StepNFT`) has emerged as the dominant adaptation mechanism over Instruction Tuning, which has seen a sharp decline in research interest [reports/biweekly/2026-03-11:33-35]().

### Intelligence Flow Diagram
This diagram illustrates how raw research signals are processed into the Biweekly Technical Reports.

"Intelligence Generation Pipeline"
```mermaid
graph TD
    subgraph "Data_Ingestion"
        A["Pulsar_Commit_Log"] -->|50_Commits/14d| B["Intelligence_Aggregator"]
        C["ArXiv_RSS_Feeds"] -->|Method_Family_Tags| B
        D["Social_Intel_Sensors"] -->|Industrial_Signals| B
    end

    subgraph "Processing_Logic"
        B --> E["Trend_Analyzer"]
        E -->|SURGE_Detection| F["Method_Family_Trends"]
        E -->|SOTA_Saturation| G["Benchmark_Health_Scan"]
    end

    subgraph "Report_Output"
        F --> H["Part_A:_VLA_Models"]
        G --> I["Part_D:_Benchmarks"]
        J["Failure_Mode_Tracker"] --> K["Part_E:_Failure_Watchlist"]
    end

    H & I & K --> L["Biweekly_Technical_Report"]
    L --> M["Reflection_Document"]
```
**Sources:** [reports/biweekly/2026-03-11:1-15](), [reports/biweekly/2026-05-20:1-11](), [reports/biweekly/README.md:20-23]()

## Humanoid Control Hierarchies (S2/S1/S0)

A recurring technical theme in the reports is the 3-tier Whole-Body Control (WBC) hierarchy used in advanced humanoid platforms like Figure Helix 02 [reports/biweekly/2026-01-15_to_2026-01-28:81-83]().

| Layer | Frequency | Entity/Function | Description |
| :--- | :--- | :--- | :--- |
| **S2** | ~1-5 Hz | `Semantic_Planner` | Decomposes natural language instructions into high-level sub-tasks without manual gait planning [reports/biweekly/2026-01-15_to_2026-01-28:87](). |
| **S1** | 200 Hz | `Joint_Target_Policy` | Maps sensor inputs (cameras, tactile) to joint targets in a continuous closed loop [reports/biweekly/2026-01-15_to_2026-01-28:86](). |
| **S0** | 1 kHz | `Learned_Prior_Executor` | Replaces traditional C++ control stacks with a learned prior for high-frequency execution [reports/biweekly/2026-01-15_to_2026-01-28:85](). |

**Sources:** [reports/biweekly/2026-01-15_to_2026-01-28:81-93]()

## Tactile-Visual Fusion Pipeline

Reports emphasize the transition of tactile sensing from a research curiosity to a "standardized hardware module" [reports/biweekly/2026-05-20:23](). Key implementations tracked include `DreamTacVLA`, which uses a "future-sensing" mechanism to predict contact states before they occur, bypassing sensor latency [reports/biweekly/2026-05-20:15]().

### Tactile Code Entity Mapping
This diagram maps the theoretical concepts of tactile fusion to specific code and research entities cited in the reports.

"Tactile Intelligence Mapping"
```mermaid
graph LR
    subgraph "Tactile_Input_Space"
        T1["Binary_Tactile_Signals"] -->|20%_Gain| B1["VTDexManip_Benchmark"]
        T2["Event_Based_Tactile"] -->|Low_Latency| B2["TaCo_Evaluation_Framework"]
    end

    subgraph "Fusion_Architectures"
        B1 & B2 --> F1["DreamTacVLA_Predictive_Model"]
        F1 -->|Pre-planning| P1["Contact_Phase_Prediction"]
    end

    subgraph "Failure_Monitoring"
        P1 --> FM1["Binary_Threshold_Drift"]
        P1 --> FM2["Sim2Real_Friction_Mismatch"]
    end

    style F1 stroke-width:4px
```
**Sources:** [reports/biweekly/2026-01-15_to_2026-01-28:49-62](), [reports/biweekly/2026-05-20:15-23](), [reports/biweekly/reflection_2026-02-26:11-19]()

## Reflection and Prediction Verification

The reports are accompanied by `reflection_*.md` documents that enforce intellectual accountability by verifying previous predictions [reports/biweekly/README.md:23]().

### Verification Status Codes
*   ✅ **Verified**: The predicted signal (e.g., saturation of LIBERO) has materialized in the data [reports/biweekly/2026-03-11:65]().
*   ❌ **Failed**: The prediction did not occur within the forecasted window.
*   ⏳ **Pending**: The signal is emerging but requires more observation (e.g., Flow Matching becoming the default action head in `LeRobot`) [reports/biweekly/2026-03-11:66-67]().

### Industrial OEM Monitoring
The reports track the Beijing Humanoid OEM landscape (14 companies), monitoring "IPO Signals" such as corporate restructuring (股改) for entities like `GALBOT` (银河通用) and `GALAXEA` (星海图) [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:1-24](). This provides a commercial context to the technical shifts observed in the VLA research [reports/biweekly/2026-03-11:29-30]().

**Sources:** [reports/biweekly/README.md:23](), [reports/biweekly/2026-03-11:63-78](), [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:1-36]()

---

# Page: VLA Social Intelligence Archive

# VLA Social Intelligence Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memory/blog/archives/vla-social-intel/2026-05-24.md](memory/blog/archives/vla-social-intel/2026-05-24.md)
- [memory/blog/archives/vla-social-intel/2026-05-25.md](memory/blog/archives/vla-social-intel/2026-05-25.md)
- [memory/blog/archives/vla-social-intel/README.md](memory/blog/archives/vla-social-intel/README.md)
- [memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md](memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md)
- [memory/blog/archives/xiaohongshu-community/2026-04-24-auto-skipped.md](memory/blog/archives/xiaohongshu-community/2026-04-24-auto-skipped.md)
- [memory/blog/archives/xiaohongshu-community/2026-04-28-auto.md](memory/blog/archives/xiaohongshu-community/2026-04-28-auto.md)
- [memory/blog/archives/xiaohongshu-community/collected_urls.json](memory/blog/archives/xiaohongshu-community/collected_urls.json)

</details>



The VLA Social Intelligence Archive is a specialized repository for daily monitoring and qualitative analysis of the Vision-Language-Action (VLA) research and engineering landscape. It focuses on harvesting "social intelligence"—unstructured signals from developer communities, field notes from practitioners, and real-world failure reports—to complement formal academic literature. The system tracks 90+ daily reports and maintains a persistent pipeline for scraping and indexing the Xiaohongshu (Red) community, which serves as a high-density source for Chinese robotics engineering insights.

Sources: [memory/blog/archives/vla-social-intel/README.md:1-85](), [memory/blog/archives/xiaohongshu-community/collected_urls.json:1-145]()

## System Architecture and Data Flow

The social intelligence system operates on a **Manifest-Detail pattern**. A central `README.md` index acts as the manifest, providing a chronological view of signals, while date-stamped `.md` files contain the raw intelligence and automated summaries.

### Data Collection Pipeline
The intelligence is gathered via the `xiaohongshu-vla-collector` (a scheduled task). This collector utilizes a two-phase extraction process:
1.  **Phase 1 (Initialization):** Verification of the Chrome MCP session and login state for `xiaohongshu.com`.
2.  **Phase 2 (Extraction):** Execution of the `window.__INITIAL_STATE__` JS extractor to pull post metadata and content based on a rotating keyword matrix (e.g., "VLA 复现", "pi0 训练 踩坑", "sim2real 失败").

### Social Intelligence Flow Diagram
This diagram maps the flow from social media signals to the handbook's internal memory structures.

**Title: Social Intelligence Ingestion Flow**
```mermaid
graph TD
    subgraph "External_Sources"
        XHS["Xiaohongshu_Community"]
    end

    subgraph "Collection_Pipeline"
        Collector["xiaohongshu-vla-collector"]
        JS_Tool["window.__INITIAL_STATE__ extractor"]
        Chrome_MCP["mcp__Claude_in_Chrome__tabs_context_mcp"]
    end

    subgraph "Storage_Layer"
        URL_JSON["memory/blog/archives/xiaohongshu-community/collected_urls.json"]
        Daily_MD["memory/blog/archives/vla-social-intel/YYYY-MM-DD.md"]
        Field_Notes["deployment/community_field_notes_xiaohongshu.md"]
    end

    XHS -->|Search_Keywords| Collector
    Collector -->|Check_Session| Chrome_MCP
    Chrome_MCP -->|JS_Execution| JS_Tool
    JS_Tool -->|Raw_JSON| URL_JSON
    Collector -->|Generate_Report| Daily_MD
    Collector -->|Append_Insights| Field_Notes
```
Sources: [memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md:1-10](), [memory/blog/archives/xiaohongshu-community/2026-04-24-auto-skipped.md:1-17](), [memory/blog/archives/xiaohongshu-community/collected_urls.json:98-145]()

## Signal Classification and Reporting

Reports follow a binary classification system to manage information density:
*   **Positive Signal:** Contains "Three-Perspective Quick Comments" (🔴 Bull, 🔵 Bear, 🟢 Arbiter) analyzing specific engineering breakthroughs or failures.
*   **Null Signal ('无重大信号'):** A placeholder report indicating that the daily monitoring task was completed but no high-impact signals were detected.

### Report Structure
Each significant report (e.g., [memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md]()) includes:
1.  **Metadata:** Date, keywords used, and collection method.
2.  **Three-Perspective Analysis:** A debate-style synthesis of the day's signals.
3.  **Detailed Post Analysis:** Individual breakdowns of posts with "Score" metrics and impact on the "Belief Graph."

### Binary Signal Logic
**Title: Social Intelligence Signal Branching**
```mermaid
graph LR
    Start["Daily_Cron_Job"] --> Collector["vla-social-intel_Scanner"]
    Collector --> Filter{"Signal_Detected?"}
    
    Filter -- "No" --> NullReport["Generate_Null_Signal_MD"]
    NullReport -->|Update| README["memory/blog/archives/vla-social-intel/README.md"]
    
    Filter -- "Yes" --> IntelReport["Generate_Intelligence_Archive"]
    IntelReport -->|Classify| BullBear["🔴_Bull_/_🔵_Bear_/_🟢_Arbiter"]
    IntelReport -->|Update| README
    IntelReport -->|Impact| BeliefGraph["Update_Belief_Graph"]
```
Sources: [memory/blog/archives/vla-social-intel/README.md:1-85](), [memory/blog/archives/xiaohongshu-community/2026-04-17-auto.md:10-21](), [memory/blog/archives/vla-social-intel/2026-05-25.md:1-8]()

## Xiaohongshu Community Pipeline

The Xiaohongshu community archive ([memory/blog/archives/xiaohongshu-community/]()) is the primary source for the "Community Field Notes." It tracks specific failure modes and hardware-specific issues that are often omitted from official documentation.

### Key Data Structures
The pipeline maintains state in `collected_urls.json`, which tracks:
*   `collected_urls`: A list of unique post IDs already processed.
*   `runs`: A log of scheduled and manual triggers, including the keyword sets used and the number of new posts added.
*   `last_updated`: The timestamp of the most recent successful crawl.

### Implementation Details
The scraper handles specific anti-crawling challenges:
*   **Token-based Access:** Uses `xsec_token` redirection for search results because the platform restricts anonymous direct access to the `explore` endpoint.
*   **Async Inference Artifacts:** The pipeline specifically monitors for reports on "VLA Parkinson's jitter" and "inference lag" in models like π0.5 and SmolVLA.

### Collection Statistics (Example)
| Date | Status | New Posts | Key Findings |
| :--- | :--- | :--- | :--- |
| 2026-04-17 | Success | 16 | pi0.7 Episode Metadata; Lingbot-VLA replication failure. |
| 2026-04-24 | Skipped | 0 | Chrome MCP unreachable; session error. |
| 2026-04-28 | Success | 32 | Vision-guided vs Language-guided debate; Sunday robot hardware specs. |

Sources: [memory/blog/archives/xiaohongshu-community/collected_urls.json:1-145](), [memory/blog/archives/xiaohongshu-community/2026-04-28-auto.md:1-25](), [memory/blog/archives/xiaohongshu-community/2026-04-24-auto-skipped.md:10-17]()

---

# Page: System Design for VLA Infrastructure

# System Design for VLA Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/README.md](companies/README.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/startups.md](companies/startups.md)
- [system-design/README.md](system-design/README.md)
- [system-design/ai_coding_agent_design.md](system-design/ai_coding_agent_design.md)
- [system-design/cloud_infrastructure.md](system-design/cloud_infrastructure.md)
- [system-design/evaluation.md](system-design/evaluation.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [system-design/text_to_sql_reliable_architecture_palantir_aip.md](system-design/text_to_sql_reliable_architecture_palantir_aip.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)

</details>



This section provides a macro-level overview of the architectural patterns required to build, train, and deploy scalable Vision-Language-Action (VLA) systems. It covers the end-to-end lifecycle of a robotic foundation model, from the automated data flywheel and cloud-scale training clusters to rigorous evaluation frameworks and the design of autonomous agents.

## 1. High-Level Architecture Overview

The infrastructure for VLA models is designed to handle the transition from "passive" AI (like LLMs) to "active" physical agents. This requires a shift toward systems that prioritize low-latency execution, multi-modal data synchronization, and massive-scale distributed training.

### VLA Infrastructure Core Components
*   **Data Flywheel**: Automated pipelines for collection, VLM-based labeling, and active learning [system-design/README.md:7-11]().
*   **Distributed Training**: Leveraging FSDP, 3D parallelism, and mixed precision to train models ranging from 7B to 100B+ parameters [system-design/cloud_infrastructure.md:11-16]().
*   **Evaluation Funnel**: A multi-stage pipeline moving from training loss to simulation benchmarks (Isaac Sim) and finally real-world A/B testing [system-design/evaluation.md:9-17]().
*   **Agentic Frameworks**: Systems like **OpenClaw** that decouple the "Brain" (LLM) from the "Soul" (Identity/Values) and "Memory" to create persistent digital life [system-design/openclaw_digital_life_agent_architecture.md:12-13]().

---

## 2. Data Pipeline and Training Infrastructure

Building a VLA model requires an infrastructure capable of processing hundreds of terabytes of video and robotic state data. The design focuses on high-throughput I/O and sharded data parallelism.

### Distributed Training Strategy
For 7B parameter models, **FSDP (Fully Sharded Data Parallel)** is the primary recommendation, while larger models (>100B) utilize **3D Parallelism** (Data + Tensor + Pipeline) via Megatron-LM [system-design/cloud_infrastructure.md:13-14](). Training stability is maintained through **Gradient Checkpointing** and **Mixed Precision (BF16)** to optimize VRAM usage [system-design/cloud_infrastructure.md:50-51]().

### Data Storage and Throughput
To prevent "IOPS explosion" when reading millions of small image/video frames, the system uses:
*   **Sequential Formats**: Packaging data into **WebDataset** or **TFRecord** [system-design/cloud_infrastructure.md:21]().
*   **High-Performance FS**: Utilizing **FSx for Lustre** or GPFS for extreme throughput [system-design/cloud_infrastructure.md:22]().

For details on automated labeling and GPU cluster selection, see **[Data Pipeline and Training Infrastructure](#9.1)**.

**Sources**: [system-design/README.md:7-24](), [system-design/cloud_infrastructure.md:3-51]().

---

## 3. Evaluation Systems and Agent Architecture

The "Golden Standard" for VLA systems is real-world success rate, but scaling requires a hierarchical evaluation pyramid to filter models before they reach physical hardware.

### The Evaluation Pyramid
The system implements a funnel to ensure safety and performance:
1.  **Level 0**: Training/Validation Loss (Sanity Check) [system-design/evaluation.md:19-24]().
2.  **Level 1**: Simulation Benchmarks (e.g., Isaac Sim, ManiSkill) [system-design/evaluation.md:25-30]().
3.  **Level 2**: Real-world Proxy Metrics (Open-loop action prediction on "Golden Sets") [system-design/evaluation.md:35-41]().
4.  **Level 3**: Real-world A/B Testing (Canary deployment to 5% of the fleet) [system-design/evaluation.md:42-49]().

### Agent System Design: The OpenClaw Pattern
Modern agent architecture moves beyond simple prompt-response loops. The **OpenClaw** design emphasizes a persistent "Digital Life" approach:
*   **SOUL**: Local `SOUL.md` defining personality and long-term goals [system-design/openclaw_digital_life_agent_architecture.md:17-21]().
*   **MEMORY**: Hierarchical storage (Episodic, Semantic, Procedural) [system-design/openclaw_digital_life_agent_architecture.md:22-29]().
*   **Brain Adapter**: An abstraction layer that allows swapping LLMs (e.g., GPT-4 to Claude 3.5) without losing agent identity [system-design/openclaw_digital_life_agent_architecture.md:30-33]().

For details on simulation benchmarks, MCP protocols for coding agents, and the SOUL/MEMORY pattern, see **[Evaluation Systems and Agent Architecture Design](#9.2)**.

**Sources**: [system-design/evaluation.md:7-61](), [system-design/openclaw_digital_life_agent_architecture.md:1-103](), [system-design/ai_coding_agent_design.md:1-108]().

---

## 4. Industry Context: The "One Brain, Many Forms" Ecosystem

The infrastructure is built to support a rapidly diversifying hardware landscape. In the Chinese ecosystem, companies are specializing in different layers of this stack.

### System-Level Market Positioning
| Category | Representative Entities | Infrastructure Focus |
| :--- | :--- | :--- |
| **Data Factories** | **Lumos Robot** | FastUMI Pro for high-frequency (60Hz) data collection [companies/china.md:78-82](). |
| **VLA Research** | **ByteDance Seed** | Large-scale VLA (GR-3 40B) and GR-RL [companies/china.md:13](). |
| **World Models** | **Galaxea (星海图)** | Real2Sim2Real engines and EFM-1 world models [companies/china.md:51](), [companies/china_humanoid_robot_valuation_top10_2026.md:28](). |
| **Open Infrastructure** | **RoboParty** | Open-source training and control stacks (Roboto_Origin) [companies/china.md:19](). |

**Sources**: [companies/china.md:1-93](), [companies/china_humanoid_robot_valuation_top10_2026.md:1-85]().

---

## 5. Architectural Bridging: From Logic to Code

The following diagrams bridge the gap between high-level system design and the specific code entities or file structures defined in the VLA-Handbook.

### Diagram 1: VLA Training & Deployment Infrastructure
This diagram maps the conceptual training flow to specific file paths and deployment components.

```mermaid
graph TD
    subgraph "Cloud_Training_Space"
        A["Data_Source (S3/Lustre)"] --> B["WebDataset/TFRecord"]
        B --> C["FSDP_Trainer (torchrun)"]
        C --> D["Model_Registry (MLflow/W&B)"]
    end

    subgraph "Evaluation_Logic"
        D --> E["Evaluator_Service"]
        E --> F["Isaac_Sim_Job"]
        F --> G["Success_Rate_SR"]
    end

    subgraph "Edge_Deployment_Space"
        G -->|Threshold_Met| H["Canary_Deployment"]
        H --> I["Robot_Fleet (Jetson_Orin/Thor)"]
        I --> J["Shadow_Mode_Monitor"]
    end

    %% Code Entity Mapping
    C -.->|Ref| C1["system-design/cloud_infrastructure.md"]
    F -.->|Ref| F1["system-design/evaluation.md"]
    I -.->|Ref| I1["deployment/vla_model_edge_deployment.md"]
```
**Sources**: [system-design/cloud_infrastructure.md:13-39](), [system-design/evaluation.md:9-17](), [system-design/evaluation.md:65-72]().

### Diagram 2: Agent Architecture - The OpenClaw SOUL/MEMORY Pattern
This diagram illustrates the internal logic of an autonomous VLA agent, associating components with the proposed system design files.

```mermaid
graph LR
    subgraph "Agent_Runtime"
        direction TB
        S["SOUL.md (Identity)"]
        M["MEMORY.md (Knowledge)"]
        B["Brain_Adapter (LLM_Wrapper)"]
    end

    subgraph "Action_Execution"
        direction TB
        PG["Policy_Gate (Permissions)"]
        AL["Audit_Log (Traceability)"]
        T["Tools (Filesystem/IM/Shell)"]
    end

    subgraph "Event_Loop"
        direction TB
        Tick["Scheduler/Heartbeat"]
        Trig["Trigger (IM/File_Change)"]
    end

    Tick --> B
    Trig --> B
    B --> S
    B --> M
    B --> PG
    PG --> T
    T --> AL
    AL --> M

    %% Code Entity Mapping
    S -.->|Ref| S1["system-design/openclaw_digital_life_agent_architecture.md"]
    T -.->|Ref| T1["system-design/ai_coding_agent_design.md"]
```
**Sources**: [system-design/openclaw_digital_life_agent_architecture.md:17-45](), [system-design/openclaw_digital_life_agent_architecture.md:87-92](), [system-design/ai_coding_agent_design.md:26-33]().

---

# Page: Data Pipeline and Training Infrastructure

# Data Pipeline and Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-design/README.md](system-design/README.md)
- [system-design/ai_coding_agent_design.md](system-design/ai_coding_agent_design.md)
- [system-design/cloud_infrastructure.md](system-design/cloud_infrastructure.md)
- [system-design/evaluation.md](system-design/evaluation.md)
- [system-design/text_to_sql_reliable_architecture_palantir_aip.md](system-design/text_to_sql_reliable_architecture_palantir_aip.md)
- [theory/foundation/vla_data_engineering_guide.md](theory/foundation/vla_data_engineering_guide.md)

</details>



The Data Pipeline and Training Infrastructure for Vision-Language-Action (VLA) models represents the transition from theoretical architectures to scalable, real-world robotic systems. This page details the automated data flywheel, the distributed training strategies required for large-scale foundation models, and the cloud infrastructure that supports continuous integration and deployment (CI/CD) for embodied AI.

## 1. Automated Data Flywheel Design

VLA performance is primarily constrained by the "support" of the training data—its coverage, signal-to-noise ratio (SNR), and alignment [theory/foundation/vla_data_engineering_guide.md:99-105](). A robust data pipeline must automate the collection, labeling, and refinement of these multi-modal temporal signals.

### 1.1 Data Ingestion and Synchronization
Unlike NLP or CV, VLA data requires precise temporal alignment (<10ms) across heterogeneous streams (RGB, Depth, Joint Angles, End-effector Poses) [theory/foundation/vla_data_engineering_guide.md:68-81]().

| Feature | Requirement | Failure Mode |
| :--- | :--- | :--- |
| **RGB/Depth** | 30Hz | Software timestamp drift (>50ms) leads to misaligned action labels [theory/foundation/vla_data_engineering_guide.md:181-182](). |
| **Proprioception** | 100Hz - 1000Hz | Low-frequency state updates cause control jitter. |
| **Language** | Task-start or Dense | Template-based labeling causes "Language Decoupling" (model ignores instructions) [theory/foundation/vla_data_engineering_guide.md:143-144](). |

### 1.2 The Data Flywheel (Pulsar/Auto-labeling)
The "Data Flywheel" is a self-improving loop that leverages existing models to label new data and active learning to identify high-value samples.

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Data Collection"
        A["Teleop/Robot Fleet"] --> B["Raw Trajectories (HDF5/MCAP)"]
    end
    subgraph "Automated Labeling"
        B --> C["VLM Labeler (e.g., GPT-4o/Gemini)"]
        C --> D["Annotated Data (RLDS/TFRecord)"]
    end
    subgraph "Active Learning"
        D --> E["Training Pipeline"]
        E --> F["Model Checkpoint"]
        F --> G["Failure Analysis (F1-F6)"]
        G --> H["Targeted Collection"]
        H --> A
    end
    
    style C stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
*   **Auto-labeling**: Uses VLMs to generate semantic descriptions or sub-goal breakdowns for raw video [system-design/README.md:9-11]().
*   **F1-F6 Taxonomy**: Systematic classification of failures (e.g., Spurious Correlation, Coordinate Drift) to guide active learning [theory/foundation/vla_data_engineering_guide.md:30-30]().

**Sources:** [theory/foundation/vla_data_engineering_guide.md:68-144](), [system-design/README.md:7-12]()

---

## 2. Distributed Training Strategies

Training 7B+ parameter VLA models (e.g., OpenVLA, π0) requires sophisticated distributed computing strategies to manage memory and maximize throughput.

### 2.1 Parallelism Strategies
The choice of strategy depends on model size and hardware interconnects (InfiniBand/RoCEv2) [system-design/cloud_infrastructure.md:8-9]().

*   **FSDP (Fully Sharded Data Parallel)**: The primary choice for 7B-70B models. It shards parameters, gradients, and optimizer states across GPUs [system-design/cloud_infrastructure.md:13-14]().
*   **3D Parallelism**: Combines Data, Tensor, and Pipeline parallelism for models >100B.
*   **LoRA (Low-Rank Adaptation)**: Reduces VRAM requirements by 3-4x, enabling training on consumer-grade clusters [system-design/cloud_infrastructure.md:15-16]().

### 2.2 Optimization Techniques
*   **Mixed Precision**: Using `BFloat16` (BF16) halves memory usage while maintaining training stability compared to FP16 [system-design/cloud_infrastructure.md:50-51]().
*   **Gradient Checkpointing**: Trades computation for memory by recomputing activations during the backward pass.
*   **NVIDIA DALI**: Offloads image/video decoding to the GPU to prevent CPU bottlenecks in the `DataLoader` [system-design/cloud_infrastructure.md:44-45]().

**Training Infrastructure Entity Map**
```mermaid
graph TD
    subgraph "Compute Cluster"
        GPU["NVIDIA H100/A100"]
        Net["InfiniBand/RoCEv2"]
    end
    subgraph "Software Stack (Code Entities)"
        FSDP["torch.distributed.fsdp"]
        DDP["DistributedDataParallel"]
        DALI["nvidia.dali.pipeline"]
        W&B["Weights & Biases (Logger)"]
    end
    
    GPU --- Net
    Net --- FSDP
    FSDP --- DALI
    DALI --- W&B
```

**Sources:** [system-design/cloud_infrastructure.md:7-24](), [system-design/cloud_infrastructure.md:42-51]()

---

## 3. Storage and Data Engineering

VLA training involves massive amounts of video data (~100TB+), making I/O a frequent bottleneck [system-design/cloud_infrastructure.md:3-9]().

### 3.1 Storage Selection
*   **S3 (Object Storage)**: Cost-effective for long-term storage but suffers from high latency for small file random reads [system-design/cloud_infrastructure.md:18-20]().
*   **Lustre/GPFS**: High-performance file systems for active training workloads [system-design/cloud_infrastructure.md:22-23]().

### 3.2 Data Formatting
To avoid IOPS explosions from millions of small image files, data is sharded into large sequential blocks:
*   **WebDataset (.tar)**: Standard for PyTorch-based vision-language training [system-design/cloud_infrastructure.md:21-22]().
*   **TFRecord/RLDS**: Standard for JAX/TensorFlow-based robotics datasets (e.g., Open X-Embodiment) [theory/foundation/vla_data_engineering_guide.md:28-29]().

**Sources:** [system-design/cloud_infrastructure.md:17-24](), [theory/foundation/vla_data_engineering_guide.md:28-29]()

---

## 4. Continuous Evaluation and Deployment

VLA evaluation follows a "Pyramid" structure, filtering models from cheap simulation to expensive real-world testing [system-design/evaluation.md:7-17]().

### 4.1 Evaluation Pipeline
1.  **Level 0: Validation Loss**: Sanity check for convergence [system-design/evaluation.md:19-24]().
2.  **Level 1: Simulation (Isaac Sim/ManiSkill)**: Automated success rate (SR) testing across 100+ scenarios [system-design/evaluation.md:25-34]().
3.  **Level 2: Real-world Proxy**: Open-loop evaluation on "Golden Validation Sets" [system-design/evaluation.md:35-41]().
4.  **Level 3: A/B Testing**: Canary deployment to 5% of the robot fleet [system-design/evaluation.md:42-50]().

### 4.2 Fleet Management and OTA
Deployment uses Kubernetes/KubeEdge to manage the "Brain-Cerebellum" split, where the heavy VLA runs on a cloud/local server and actions are streamed to the robot [system-design/cloud_infrastructure.md:34-40]().

**System Evaluation and Deployment Flow**
```mermaid
sequenceDiagram
    participant MR as Model Registry (MLflow)
    participant ES as Evaluator Service (K8s)
    participant SIM as Simulation (Isaac Sim)
    participant Fleet as Robot Fleet (KubeEdge)

    MR->>ES: New Checkpoint Trigger
    ES->>SIM: Spin up 1000 Parallel Tests
    SIM-->>ES: Success Rate (SR) > Threshold?
    ES->>MR: Tag as 'candidate-release'
    MR->>Fleet: Canary Deploy (5% Robots)
    Fleet-->>MR: Real-world Metrics (MPI/Safety)
```

**Sources:** [system-design/evaluation.md:7-50](), [system-design/cloud_infrastructure.md:25-40]()

---

# Page: Evaluation Systems and Agent Architecture Design

# Evaluation Systems and Agent Architecture Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [companies/README.md](companies/README.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/startups.md](companies/startups.md)
- [deployment/perception/README.md](deployment/perception/README.md)
- [deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md](deployment/perception/afm_laser_direct_write_wearable_strain_hmi_2025.md)
- [deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md](deployment/perception/hyperpacked_piezocapacitive_vibration_sensor_array.md)
- [deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md](deployment/perception/supertac_dove_biomimetic_multimodal_tactile_sensing.md)
- [product/figure_03_cost_generation_and_product_route.md](product/figure_03_cost_generation_and_product_route.md)
- [system-design/README.md](system-design/README.md)
- [system-design/ai_coding_agent_design.md](system-design/ai_coding_agent_design.md)
- [system-design/cloud_infrastructure.md](system-design/cloud_infrastructure.md)
- [system-design/evaluation.md](system-design/evaluation.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [system-design/text_to_sql_reliable_architecture_palantir_aip.md](system-design/text_to_sql_reliable_architecture_palantir_aip.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)

</details>



This section covers the macro-level system design of evaluation frameworks, AI coding agents, and digital life architectures within the VLA (Vision-Language-Action) ecosystem. It bridges the gap between raw model capabilities and reliable, production-grade agentic systems.

## 1. Evaluation System Design

A robust evaluation system for VLA models must move beyond simple loss metrics to capture real-world performance and safety.

### 1.1 Multi-Tier Evaluation Framework
The evaluation pipeline is structured into three distinct layers to balance safety, cost, and fidelity:

1.  **Simulation Benchmarks**: High-throughput testing in environments like Isaac Sim or ManiSkill to evaluate basic task success rates [system-design/cloud_infrastructure.md:30-30]().
2.  **Real-world Proxy Metrics**: Monitoring `Action Prediction Loss` and success rates on held-out physical datasets. Engineers must be wary of **Goodhart's Law**, where optimizing for loss does not necessarily translate to higher physical success rates [system-design/cloud_infrastructure.md:31-31]().
3.  **Canary Deployment & A/B Testing**: Gradual rollout to a subset of the robot fleet (e.g., 5%) while monitoring critical safety metrics like emergency stop (E-stop) frequency [system-design/cloud_infrastructure.md:32-37]().

### 1.2 Perception Health Monitoring
For real-world deployment, the evaluation system must monitor the sensing pipeline. The "Tactile Landing Checklist" requires verifying [deployment/perception/README.md:40-48]():
*   **Temporal Alignment**: Ensuring <10ms jitter between vision, tactile, and proprioception.
*   **Contact Phase Reconstruction**: Ability to audit "when contact/slip/stuck occurred" from logs.
*   **Closed-loop Frequency**: Stability of System 0 (reflexive) control layers.

Sources: [system-design/cloud_infrastructure.md:25-40](), [deployment/perception/README.md:40-55]().

---

## 2. AI Coding Agent Architecture

The design of AI coding agents focuses on context isolation and tool discovery using the Model Context Protocol (MCP).

### 2.1 Component Architecture
Modern coding agents utilize a **SubAgent** pattern to prevent context pollution in large codebases.

**AI Coding Agent Data Flow**
```mermaid
graph TD
    User["User Query"] --> Router["Intent Router"]
    Router --> Preprocessor["Preprocessor (@path / Slash Commands)"]
    Preprocessor --> Coordinator["Coordinator Agent"]
    
    subgraph "Execution Layer"
        Coordinator --> SubAgent1["SubAgent (Refactoring)"]
        Coordinator --> SubAgent2["SubAgent (Testing)"]
        SubAgent1 --> MCP["MCP Protocol (Tool Discovery)"]
        SubAgent2 --> MCP
    end
    
    MCP --> FileSystem["File System Operations"]
    MCP --> Shell["Secure Shell Execution"]
    
    FileSystem --> Auditor["Audit Log / Spec-driven Check"]
    Auditor --> Coordinator
```

### 2.2 Key Implementation Patterns
*   **Spec-driven Development**: Using formal specifications to drive SubAgent execution [system-design/README.md:34-34]().
*   **MCP Protocol**: A standardized interface for agents to discover and invoke local tools (compilers, linters, file explorers) [system-design/README.md:32-32]().
*   **Slash Commands**: Implementing `@path` or `/command` triggers to provide explicit context hints to the LLM [system-design/README.md:31-31]().

Sources: [system-design/README.md:30-35](), [system-design/ai_coding_agent_design.md]().

---

## 3. OpenClaw: Digital Life Agent Architecture

OpenClaw represents a shift toward "active" runtimes for agents, moving away from passive request-response cycles.

### 3.1 SOUL/MEMORY/Brain-Adapter Pattern
The architecture decouples the agent's identity (SOUL) and history (MEMORY) from the underlying LLM (Brain).

**OpenClaw System Entity Map**
```mermaid
graph LR
    subgraph "Core Agent"
        SOUL["SOUL (Local Identity/Directives)"]
        MEMORY["MEMORY (Vector DB / Local Storage)"]
        Runtime["Active Runtime (Heartbeat/Trigger)"]
    end
    
    subgraph "Brain Adapters"
        LLM_Adapter["LLM_Adapter (OpenAI/DeepSeek/Local)"]
    end
    
    subgraph "Execution Skills"
        Skill_Repo["Skill_Repository (Python/Bash)"]
        Audit["Permission Auditor"]
    end
    
    Runtime --> SOUL
    Runtime --> MEMORY
    Runtime --> LLM_Adapter
    LLM_Adapter --> Skill_Repo
    Skill_Repo --> Audit
    Audit --> OS_Interface["OS / Digital Environment"]
```

### 3.2 Active Runtime Features
*   **Heartbeat/Trigger Driven**: The agent is not just reactive; it can initiate actions based on internal timers or external webhooks [system-design/README.md:42-42]().
*   **Skill Precipitation**: Successful execution traces are converted into reusable "skills" stored in a local repository [system-design/README.md:43-43]().
*   **Permission Auditing**: A dedicated layer that intercepts skill execution to ensure compliance with security policies [system-design/README.md:43-43]().

Sources: [system-design/README.md:40-44](), [system-design/openclaw_digital_life_agent_architecture.md]().

---

## 4. Reliable Text-to-SQL Architecture

Based on Palantir AIP principles, this architecture treats natural language querying as an orchestration problem rather than a generation problem.

### 4.1 The "Orchestrator-Executor" Model
The system enforces a strict separation between intent parsing and data execution.

| Layer | Responsibility | Code Entity Example |
| :--- | :--- | :--- |
| **Ontology** | Mapping business terms to physical tables | `SemanticLayer` / `MetricStore` |
| **Orchestrator** | Mapping user intent to tool calls | `IntentParser` (LLM-based) |
| **Executor** | Running deterministic code | `PythonSandbox` / `SQLRunner` |
| **Auditor** | Providing row-level traceability | `AuditTrail` / `DAGVisualizer` |

### 4.2 Reliability Mechanisms
*   **Ontology-First**: LLMs do not "recall" table schemas; they query an `Ontology` layer to find the correct "objects" (e.g., "Factory", "Order") [system-design/text_to_sql_reliable_architecture_palantir_aip.md:29-32]().
*   **Interactive Clarification**: If the LLM identifies low-confidence mappings (e.g., is "Best" defined by revenue or profit?), it must trigger a `ClarificationRequest` to the user [system-design/text_to_sql_reliable_architecture_palantir_aip.md:68-72]().
*   **Deterministic Execution**: Complex logic is offloaded to a `Python Sandbox` rather than raw SQL to allow for unit testing and easier debugging [system-design/text_to_sql_reliable_architecture_palantir_aip.md:73-77]().

Sources: [system-design/text_to_sql_reliable_architecture_palantir_aip.md:18-50](), [system-design/text_to_sql_reliable_architecture_palantir_aip.md:53-78]().

---

## 5. Adversarial Research Analyst Framework

This framework utilizes a multi-agent debate system to evaluate research directions and verify technical claims.

*   **Bull/Bear/Arbiter Debates**: Three agents take opposing views on a research trend (e.g., "Humanoid scaling is hitting a wall") to surface hidden risks and evidence [system-design/evaluation.md]().
*   **Belief Graph**: A structured representation of technical "truths" that are updated as new papers (e.g., Nature Sensors 2026 publications) are ingested by the Pulsar pipeline [deployment/perception/README.md:15-16]().

Sources: [system-design/evaluation.md](), [deployment/perception/README.md:1-18]().

---

# Page: Glossary of VLA and Embodied AI Terms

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