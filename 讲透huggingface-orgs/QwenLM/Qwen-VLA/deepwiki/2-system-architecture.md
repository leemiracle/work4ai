<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VLA · page 2 System Architecture · fetched 2026-11-18 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



Qwen-VLA is designed as a unified generalist model capable of handling diverse embodied AI tasks—including manipulation, navigation, and trajectory prediction—across various robot platforms. The architecture follows a dual-component design: a high-capacity vision-language backbone for perception and reasoning, and a flow-matching action decoder for precise, continuous control.

### Core Architectural Components

The system bridges the gap between discrete multimodal understanding and continuous physical action through two primary modules:

1.  **Vision-Language Backbone (Qwen3.5-4B):** Responsible for processing RGB image observations and natural language instructions. It serves as the "brain" of the system, performing multimodal feature extraction and high-level reasoning.
2.  **Action Decoder (1.15B DiT):** A Diffusion Transformer (DiT) that utilizes flow-matching to generate continuous action trajectories. It is conditioned on the latent representations provided by the backbone.

### System Data Flow and Entity Mapping

The following diagram illustrates how the system transitions from "Natural Language/Vision Space" to the "Action Space," mapping high-level concepts to the underlying code entities and data structures.

**Qwen-VLA High-Level Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Instruction["Natural Language Instruction"]
        RGB["RGB Observation (Image)"]
    end

    subgraph "Vision-Language Backbone (Qwen3.5-4B)"
        Encoder["Vision Encoder Pipeline"]
        Projector["Multimodal Projector"]
        LLM["Qwen3.5-4B LLM Core"]
    end

    subgraph "Action Decoder (1.15B DiT)"
        FlowMatch["Flow-Matching Head"]
        DiT["Diffusion Transformer (1.15B)"]
    end

    Instruction --> LLM
    RGB --> Encoder
    Encoder --> Projector
    Projector --> LLM
    LLM -- "Latent Conditioning" --> DiT
    DiT -- "Flow-Matching" --> FlowMatch
    FlowMatch -- "Continuous Trajectory" --> Action["Robot Action"]

    style LLM stroke-width:2px
    style DiT stroke-width:2px
```
**Sources:** [README.md:41-43]()

---

### Architectural Subsystems

The architecture is divided into four functional areas, each detailed in its respective child page.

#### [Vision-Language Backbone (Qwen3.5-4B)](#2.1)
The backbone is built upon **Qwen3.5-4B**, which integrates vision and language processing. It encodes visual observations and text prompts into a unified latent space. This module is responsible for understanding the environment and the task requirements before passing context to the action head.
*   **Role:** Perception, instruction following, and reasoning.
*   **Key Detail:** Processes heterogeneous data to provide a "world state" for the decoder.
*   **Details:** See [Vision-Language Backbone (Qwen3.5-4B)](#2.1).

#### [Flow-Matching Action Decoder (1.15B DiT)](#2.2)
Unlike traditional VLMs that might use discrete tokenization for actions, Qwen-VLA employs a **1.15B Diffusion Transformer (DiT)**. This decoder uses **flow-matching** to predict continuous action trajectories, allowing for smoother and more precise robot movements compared to categorical outputs.
*   **Role:** Precise action generation.
*   **Key Detail:** Bridges discrete vision-language tokens with continuous action spaces.
*   **Details:** See [Flow-Matching Action Decoder (1.15B DiT)](#2.2).

#### [Embodiment-Aware Prompt Conditioning](#2.3)
Qwen-VLA uses a single set of weights to control multiple robot platforms (e.g., ALOHA, WidowX, GR1). This is achieved via **Embodiment-Aware Prompt Conditioning**, where the robot's identity is included in the text prompt, instructing the model on which action space and kinematics to utilize.
*   **Role:** Cross-platform compatibility.
*   **Key Detail:** No per-platform output heads are required.
*   **Details:** See [Embodiment-Aware Prompt Conditioning](#2.3).

#### [Unified Action-and-Trajectory Framework](#2.4)
The model treats manipulation (e.g., "pick up the cup") and navigation (e.g., "go to the kitchen") as part of the same mathematical problem. By casting both into a **shared action-and-trajectory prediction space**, the model learns from a wider variety of datasets, improving generalization.
*   **Role:** Task unification.
*   **Key Detail:** Enables learning from heterogeneous data across different environments.
*   **Details:** See [Unified Action-and-Trajectory Framework](#2.4).

---

### Component Interaction Overview

The interaction between the backbone and the decoder is summarized in the table below:

| Feature | Vision-Language Backbone | Action Decoder |
| :--- | :--- | :--- |
| **Model Type** | Qwen3.5-4B (VLM) | 1.15B DiT |
| **Input** | RGB Images + Text Prompts | Latent Backbone Features |
| **Output** | Contextual Latent Embeddings | Continuous Action Trajectories |
| **Mechanism** | Transformer-based Reasoning | Flow-matching / Diffusion |
| **Function** | Decides *what* to do | Decides *how* to move |

**Sources:** [README.md:41-43](), [README.md:49-53]()

**Architectural Hierarchy and File Entities**
```mermaid
graph LR
    Root["Qwen-VLA System"]
    Backbone["Qwen3.5-4B Backbone"]
    Decoder["1.15B Action Decoder"]
    Prompting["Embodiment Prompting"]
    Framework["Unified Action Space"]

    Root --> Backbone
    Root --> Decoder
    Root --> Prompting
    Root --> Framework

    subgraph "Code Entity Space"
        V_Enc["Vision Encoder"]
        MM_Proj["Multimodal Projector"]
        Flow_Head["Flow-Matching Head"]
        DiT_Block["DiT Transformer Blocks"]
    end

    Backbone -.-> V_Enc
    Backbone -.-> MM_Proj
    Decoder -.-> Flow_Head
    Decoder -.-> DiT_Block
```
**Sources:** [README.md:41-55]()

---

