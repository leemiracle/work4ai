<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VLA · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/demo_95m.mp4](assets/demo_95m.mp4)
- [assets/qwen-logo.png](assets/qwen-logo.png)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the Qwen-VLA codebase and documentation. Qwen-VLA is a generalist embodied agent that unifies vision, language, and robotic actions into a single model.

## 1. Core Architectural Components

The system follows a dual-component design: a multimodal backbone for perception and reasoning, and a specialized head for high-precision action generation.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Qwen3.5-4B** | The Vision-Language Model (VLM) backbone. It processes RGB observations and text instructions to produce latent representations. | [README.md:41-41]() |
| **Action Decoder** | A 1.15B parameter Diffusion Transformer (DiT) that generates continuous action trajectories. | [README.md:41-41]() |
| **Flow-Matching** | The mathematical framework used by the Action Decoder to generate trajectories by learning a vector field that transforms noise into action samples. | [README.md:41-41]() |
| **Multimodal Projector** | The interface layer (often a MLP or Resampler) that aligns visual features from the vision encoder with the LLM's input space. | [README.md:41-41]() |

### System Data Flow
The following diagram illustrates how natural language instructions and visual observations are processed through the code entities to produce robotic actions.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["'Instruction: Pick up the red bowl'"]
        RobotPrompt["'Prompt: [ALOHA]'"]
    end

    subgraph "Code Entity Space (Backbone)"
        Qwen35["Qwen3.5-4B (VLM Backbone)"]
        VisionEncoder["Vision Encoder (RGB Input)"]
        LatentRep["Latent Representations"]
    end

    subgraph "Code Entity Space (Action Head)"
        DiT["1.15B DiT (Action Decoder)"]
        FlowMatch["Flow-Matching Logic"]
        Trajectory["Action Trajectory (Continuous)"]
    end

    Instruction --> Qwen35
    RobotPrompt --> Qwen35
    VisionEncoder --> Qwen35
    Qwen35 --> LatentRep
    LatentRep --> DiT
    DiT --> FlowMatch
    FlowMatch --> Trajectory
```
Sources: [README.md:41-53]()

---

## 2. Training and Framework Terms

Qwen-VLA utilizes a progressive training strategy to bridge the gap between discrete text tokens and continuous robotic control.

| Term | Definition |
| :--- | :--- |
| **Action Pretraining** | Large-scale training on massive robotic datasets to learn fundamental motor skills. [README.md:53-53]() |
| **Multimodal Continued Pretraining** | Integration of vision, language, and action data to ensure the model can reason about its environment. [README.md:53-53]() |
| **SFT (Supervised Fine-Tuning)** | Fine-tuning on task-specific demonstrations to specialize the model for particular behaviors. [README.md:53-53]() |
| **RL (Reinforcement Learning)** | The final stage of training used to optimize task success rates and robustness. [README.md:53-53]() |
| **Unified Action-and-Trajectory Framework** | A shared prediction space where manipulation, navigation, and egocentric actions are treated as the same data type. [README.md:49-49]() |

---

## 3. Robot Embodiments and Platforms

Qwen-VLA is "embodiment-aware," meaning it uses text prompts to switch its internal logic for different physical hardware.

**Diagram: Embodiment-Aware Prompting Flow**
```mermaid
graph LR
    subgraph "Input Interface"
        P1["'Prompt: [ALOHA]'"]
        P2["'Prompt: [WidowX]'"]
        P3["'Prompt: [GR1]'"]
    end

    subgraph "Unified Model"
        Weights["Shared Model Weights (Qwen-VLA)"]
    end

    subgraph "Output Action Spaces"
        A1["ALOHA Bimanual Control"]
        A2["WidowX Arm Control"]
        A3["GR1 Humanoid Control"]
    end

    P1 --> Weights
    P2 --> Weights
    P3 --> Weights
    Weights --> A1
    Weights --> A2
    Weights --> A3
```
Sources: [README.md:41-43](), [README.md:51-51]()

### Supported Platforms
*   **ALOHA**: A bimanual (two-armed) robot platform used for real-world fine-grained manipulation tasks. [README.md:81-82]()
*   **WidowX**: A robotic arm used in the **Simpler-WidowX** simulation benchmark. [README.md:63-65]()
*   **GR1**: A humanoid robot platform evaluated in the **RoboCasa-GR1** benchmark. [README.md:63-65]()
*   **LIBERO**: A benchmark for lifelong robotic learning and task generalization. [README.md:63-65]()

---

## 4. Evaluation Metrics

The following metrics are used to quantify the performance of the model across different domains.

| Abbreviation | Full Term | Definition |
| :--- | :--- | :--- |
| **SR** | Success Rate | The percentage of trials where the robot successfully completed the instructed task. [README.md:63-65]() |
| **OS** | Oracle Success | A navigation metric (specifically for R2R) indicating success if the agent stopped at the goal at any point. [README.md:63-65]() |
| **OOD** | Out-of-Distribution | Scenarios involving unseen objects, backgrounds, or instructions not present in the training set. [README.md:69-71]() |
| **MS** | Movement Success | A metric used in the **DOMINO** benchmark to track object displacement. [README.md:71-71]() |

### Evaluation Benchmarks
*   **SimplerEnv-OOD**: Evaluation on unseen spatial and visual tasks after training on simple pick-and-place. [README.md:76-76]()
*   **DOMINO**: Zero-shot evaluation on dynamic manipulation (moving objects) without dynamic training data. [README.md:77-77]()
*   **R2R / RxR**: Vision-Language Navigation (VLN) benchmarks (Room-to-Room and Room-Across-Room). [README.md:63-65]()

Sources: [README.md:57-100]()