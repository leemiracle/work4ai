<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 4 Mano-Action Training Methodology · fetched 2026-11-16 -->

# Mano-Action Training Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/mano-action.jpeg](pics/mano-action.jpeg)

</details>



This page provides an overview of the **Mano-Action** bidirectional self-reinforcement learning framework and the systematic three-stage training pipeline used to develop Mano-P. These methodologies enable the model to achieve high-precision GUI understanding and autonomous execution capabilities on edge devices.

## Bidirectional Self-Reinforcement Learning

Mano-Action is built upon a bidirectional cycle learning principle that bridges the gap between **Natural Language Space** and **Code/Action Entity Space**. This framework ensures consistency between what the model "describes" and what it "does" within a GUI environment.

### The Text↔Action Cycle
The framework utilizes two primary learning directions:
1.  **Text → Action (Grounding)**: Translating natural language instructions into precise UI coordinates and executable actions.
2.  **Action → Text (Description)**: Generating semantic descriptions of GUI states and the rationale behind specific actions.

### Three-Stage Progressive Pipeline
Mano-P is trained through a structured progression that moves from basic imitation to autonomous optimization:

| Stage | Name | Objective |
| :--- | :--- | :--- |
| **Stage I** | **SFT** | Supervised Fine-Tuning on high-quality demonstration data to establish basic GUI perception and instruction following [README.md:54-54](). |
| **Stage II** | **Offline RL** | Reinforcement Learning using static datasets to refine decision-making and reduce compounding errors [README.md:54-54](). |
| **Stage III** | **Online RL** | Exploration in live environments with a "Think-Act-Verify" loop to maximize task success rates [README.md:54-54](). |

For a deep dive into the reasoning loops and closed-loop data generation, see **[Bidirectional Cycle Learning and Training Pipeline](#4.1)**.

Sources: [README.md:53-54](), [README_CN.md:53-53]()

---

## GSPruning: Visual Token Optimization

To enable large-scale Vision-Language-Action (VLA) models to run on edge hardware (like the Apple M4 chip), Mano-P employs **Global Spatial Pruning (GSPruning)**. This technique significantly reduces the computational overhead of processing high-resolution screenshots.

### Key Mechanism: Semantic Outlier Identification
Unlike random or uniform pruning, GSPruning identifies "semantic outliers"—pixels or patches that represent critical UI elements like buttons, input fields, or icons. It preserves these as spatial anchor points while discarding redundant background tokens.

### Performance Impact
*   **Efficiency**: Achieves **75% to 87.5% reduction** in visual tokens [README.md:54-54]().
*   **Speed**: Delivers a **2–3× throughput speedup** during inference [README.md:54-54]().
*   **Resource Footprint**: Enables the 4B quantized model to maintain a peak memory of only **4.3GB** on M4 Pro [README.md:61-61]().

For detailed benchmarks and a comparison against methods like TextGuide or FlashVLM, see **[GSPruning: Visual Token Pruning](#4.2)**.

Sources: [README.md:53-54](), [README.md:60-61](), [README_CN.md:53-54]()

---

## Mapping: Language to Action Space

The following diagram illustrates how the training methodology connects high-level natural language requirements to specific code entities and UI actions within the Mano-P ecosystem.

### Training Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User Instruction (Task Description)"]
        Rationale["Think-Act-Verify Reasoning"]
    end

    subgraph "Mano-Action Training Pipeline"
        SFT["Stage I: SFT (Supervised Fine-Tuning)"]
        OfflineRL["Stage II: Offline RL"]
        OnlineRL["Stage III: Online RL"]
    end

    subgraph "Code & Execution Space (Action Entity)"
        ManoCUA["mano-cua (CLI Tool)"]
        ManoSDK["Mano-SDK (Inference)"]
        GSPrune["GSPruning Algorithm"]
        Action["Action Execution (Click/Type/Scroll)"]
    end

    UserTask --> SFT
    SFT --> OfflineRL
    OfflineRL --> OnlineRL
    
    OnlineRL --> Rationale
    Rationale --> ManoSDK
    ManoSDK --> GSPrune
    GSPrune --> Action
    ManoCUA --> Action
```
Sources: [README.md:40-41](), [README.md:53-54](), [README_CN.md:40-41]()

### Data Flow and Optimization Mapping
This diagram shows how the visual input is processed and optimized through the methodologies described above before reaching the execution layer.

```mermaid
graph LR
    Screenshot["GUI Screenshot (High-Res)"] -- "Visual Input" --> GSPruning["GSPruning (Token Reduction)"]
    GSPruning -- "Sparse Tokens" --> VLA_Model["Mano-P VLA Model (w4a16)"]
    
    subgraph "Training Optimization"
        VLA_Model -- "Loss Feedback" --> Bidirectional["Bidirectional Cycle Learning"]
    end

    VLA_Model -- "Inference Result" --> Executor["Mano-CUA / mano-client"]
    Executor -- "UI Interaction" --> OS["Operating System (macOS)"]
```
Sources: [README.md:53-54](), [README.md:60-61](), [README_CN.md:53-54]()

---

