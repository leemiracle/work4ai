<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VLA · page 5 Supported Robot Platforms and Tasks · fetched 2026-11-18 -->

# Supported Robot Platforms and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Qwen-VLA is designed as a unified generalist model capable of controlling diverse robot embodiments across both manipulation and navigation domains. Unlike traditional approaches that require per-platform output heads or task-specific fine-tuning, Qwen-VLA uses **Embodiment-Aware Prompt Conditioning** to map natural language instructions and visual observations to the specific action space of a target robot [README.md:41-43]().

## Unified Multi-Platform Support

The model serves multiple platforms using a single set of weights [README.md:51-52](). By casting manipulation, navigation, and trajectory prediction into a shared **Action-and-Trajectory Prediction Space**, Qwen-VLA can learn from heterogeneous data sources simultaneously [README.md:49-50]().

### Embodiment-Aware Mapping
The following diagram illustrates how the system bridges high-level natural language prompts to specific robot entities within the unified framework.

**Embodiment Selection Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Instruction: 'Pick up the red bowl'"]
        RobotID["Embodiment Prompt: [ALOHA] or [WidowX]"]
    end

    subgraph "Qwen-VLA Reasoning Core"
        VLB["Qwen3.5-4B Backbone"]
        AD["1.15B DiT Action Decoder"]
    end

    subgraph "Code Entity Space (Action Spaces)"
        ALOHA_Action["ALOHA: Bimanual (14-DoF)"]
        WidowX_Action["WidowX: Single Arm (7-DoF)"]
        GR1_Action["GR1: Humanoid (Joint Trajectories)"]
        Nav_Action["Navigation: Waypoint/Velocity"]
    end

    UserPrompt --> VLB
    RobotID --> VLB
    VLB --> AD
    AD -- "Conditioned Output" --> ALOHA_Action
    AD -- "Conditioned Output" --> WidowX_Action
    AD -- "Conditioned Output" --> GR1_Action
    AD -- "Conditioned Output" --> Nav_Action
```
Sources: [README.md:41-43](), [README.md:51-52]()

---

## Manipulation Platforms

Qwen-VLA supports a wide range of manipulation tasks, from simple pick-and-place to complex bimanual coordination. The model is evaluated across both simulation benchmarks and real-world hardware.

*   **ALOHA:** A bimanual platform used for high-precision real-world tasks like bowl stacking and towel folding [README.md:83-90]().
*   **WidowX:** Supported via the `Simpler-WidowX` benchmark, focusing on robotic arm manipulation in diverse environments [README.md:63-66]().
*   **GR1:** A humanoid embodiment integrated through the `RoboCasa-GR1` simulation environment [README.md:63-66]().
*   **RoboTwin:** A simulation environment providing both "Easy" and "Hard" task tiers to test the limits of generalist policies [README.md:63-66]().

For detailed information on configuration and specific task performance for these robots, see [Manipulation Platforms](#5.1).

**Manipulation Task Hierarchy**
```mermaid
graph LR
    subgraph "Manipulation Domains"
        SIM["Simulation Benchmarks"]
        REAL["Real-World Deployment"]
    end

    SIM --> LIBERO["LIBERO (Multi-task)"]
    SIM --> RoboCasa["RoboCasa-GR1"]
    SIM --> Simpler["Simpler-WidowX"]
    SIM --> RoboTwin["RoboTwin (Easy/Hard)"]

    REAL --> ALOHA["ALOHA Bimanual Platform"]

    subgraph "Evaluation Metrics"
        SR["Success Rate (SR)"]
        OOD["Out-of-Distribution (OOD) Generalization"]
    end

    ALOHA --> SR
    ALOHA --> OOD
```
Sources: [README.md:63-74](), [README.md:83-100]()

---

## Navigation Tasks

In addition to manipulation, Qwen-VLA treats Vision-Language Navigation (VLN) as a trajectory prediction problem within the same framework [README.md:41-43](). It supports major navigation benchmarks:

*   **R2R (Room-to-Room):** Navigating through indoor environments based on natural language instructions [README.md:63-66]().
*   **RxR (Room-Across-Room):** A multilingual, larger-scale version of R2R requiring complex path following [README.md:63-66]().

Performance in these tasks is measured using **Oracle Success (OS)** and **Success Rate (SR)**, demonstrating the model's ability to transition from stationary manipulation to mobile navigation without architectural changes [README.md:63-66]().

For details on navigation action spaces and evaluation results, see [Navigation Tasks](#5.2).

Sources: [README.md:41-43](), [README.md:63-66]()

---

