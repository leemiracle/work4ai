<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 1 VLA-Handbook Overview · fetched 2026-11-13 -->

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

