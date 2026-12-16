# Page: Qwen-VLA Overview

# Qwen-VLA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



This page provides a high-level introduction to **Qwen-VLA**, a unified generalist model designed for embodied AI. Qwen-VLA is engineered to bridge the gap between vision-language reasoning and continuous robotic control, enabling a single model to perform diverse tasks—from bimanual manipulation to indoor navigation—across various robot platforms.

## What is Qwen-VLA?

Qwen-VLA is a Vision-Language-Action (VLA) model built by the Qwen Team. Unlike traditional robotic policies that are trained as "specialists" for specific tasks or hardware, Qwen-VLA is a **generalist**. It unifies multiple embodied domains into a single framework, allowing it to learn from heterogeneous data sources and generalize to unseen environments.

### Core Architecture Concepts
The system consists of two primary components:
1.  **Vision-Language Backbone:** Based on `Qwen3.5-4B`, this component processes RGB observations and natural language instructions [README.md:41-42]().
2.  **Action Decoder:** A `1.15B Diffusion Transformer (DiT)` that utilizes flow-matching to generate continuous action trajectories rather than discrete tokens [README.md:41-42]().

### Unified Framework
Qwen-VLA maps different modalities—manipulation, navigation, and egocentric modeling—into a **shared action-and-trajectory prediction space** [README.md:41-43](). This unification allows the model to benefit from cross-domain data during training.

### Entity Relationship Diagram
The following diagram illustrates how the natural language instructions and visual inputs are processed by the core code entities to produce robotic actions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["'Natural Language Instruction'"]
        RobotPrompt["'Embodiment-Aware Prompt'"]
    end

    subgraph "Vision Space"
        Observation["'RGB Observation'"]
    end

    subgraph "Code Entity Space (Qwen-VLA)"
        VLM_Backbone["Qwen3.5-4B Backbone"]
        LatentRep["Latent Representations"]
        Action_Decoder["1.15B DiT Action Decoder"]
    end

    subgraph "Action Space"
        Trajectory["'Continuous Trajectory'"]
        Robot_ALOHA["ALOHA Bimanual Action"]
        Robot_GR1["GR1 Navigation/Manip"]
    end

    Instruction --> VLM_Backbone
    RobotPrompt --> VLM_Backbone
    Observation --> VLM_Backbone
    VLM_Backbone --> LatentRep
    LatentRep --> Action_Decoder
    Action_Decoder --> Trajectory
    Trajectory --> Robot_ALOHA
    Trajectory --> Robot_GR1
```
**Sources:** [README.md:41-43](), [README.md:49-51]()

---

## Why Qwen-VLA?

The project was motivated by the limitations of "skill specialists." Most existing models require independent fine-tuning for every new robot or task. Qwen-VLA introduces four key innovations to move toward "generalist actors":

*   **One Generalist Beats Specialists:** A single model matches or exceeds the performance of per-benchmark specialists [README.md:47-48]().
*   **Unified Action-and-Trajectory Framework:** Consolidates diverse robotic outputs into one prediction space [README.md:49-50]().
*   **Embodiment-Aware Prompt Conditioning:** Uses text prompts (e.g., "[Prompt: Robot X]") to switch between different robot platforms without changing the model architecture or output heads [README.md:51-52]().
*   **Progressive Training Recipe:** A four-stage pipeline that transitions the model from general vision-language understanding to precise action execution [README.md:53-54]().

For a deeper dive into these motivations and headline innovations, see **[Project Background and Key Highlights](#1.1)**.

---

## System Workflow

The workflow of Qwen-VLA involves transforming high-level semantic instructions into low-level motor commands through a series of stages.

```mermaid
graph LR
    A["'User Instruction'"] --> B["'Embodiment-Aware Prompting'"]
    B --> C["'Qwen3.5-4B VLM'"]
    D["'Camera Feed'"] --> C
    C --> E["'Action Tokens/Latents'"]
    E --> F["'Flow-Matching DiT'"]
    F --> G["'Continuous Control Signal'"]

    subgraph "Model Components"
        C
        F
    end
```
**Sources:** [README.md:41-43](), [README.md:51-52]()

---

## Performance Summary

Qwen-VLA has been evaluated across a wide range of simulation and real-world benchmarks, demonstrating superior Out-of-Distribution (OOD) generalization compared to baselines like GR00T N1.6 and π0.5 [README.md:81-91]().

| Category | Benchmark | Qwen-VLA-Instruct Result |
| :--- | :--- | :---: |
| Manipulation | LIBERO | 97.9 |
| Manipulation | RoboTwin-Hard | 87.2 |
| Navigation | R2R Success Rate (SR) | 57.5 |
| Real-World | ALOHA Avg (w/ pretrain) | 83.6 |

**Sources:** [README.md:63-66](), [README.md:83-90]()

For a detailed breakdown of evaluation metrics and comparison tables, see **[Benchmarks and Evaluation](#4)**.

---

## Documentation Roadmap

This repository serves as a technical documentation hub. Please note that while it contains architecture and training details, it does not currently host runnable source code [README.md:22]().

*   **[Project Background and Key Highlights](#1.1)**: Motivation and the four pillars of Qwen-VLA.
*   **[Repository Structure and Assets](#1.2)**: Guide to the files and media in this repository.
*   **[System Architecture](#2)**: Details on the `Qwen3.5-4B` backbone and `1.15B DiT` decoder.
*   **[Training Pipeline](#3)**: The four-stage progressive training recipe.
*   **[Supported Robot Platforms and Tasks](#5)**: Details on ALOHA, WidowX, GR1, and more.

**Sources:** [README.md:1-22](), [README.md:103-117]()

---

# Page: Project Background and Key Highlights

# Project Background and Key Highlights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Qwen-VLA** project represents a shift in embodied AI from task-specific "skill specialists" to "generalist actors." While traditional robotic learning often relies on fine-tuning independent models for specific benchmarks or robot platforms, Qwen-VLA introduces a unified framework capable of handling manipulation, navigation, and trajectory prediction across diverse environments and embodiments within a single set of model weights [README.md:41-43]().

## Purpose and Scope

The primary goal of Qwen-VLA is to unify Vision-Language-Action (VLA) modeling. It achieves this by bridging the gap between discrete vision-language tokens and continuous action trajectories. The system is designed to learn from heterogeneous embodied data, enabling it to perform tasks on multiple robot platforms (e.g., ALOHA, WidowX, GR1) without requiring per-platform output heads or task-specific architectural modifications [README.md:41-43]().

## Key Highlights and Innovations

The project is defined by four headline innovations that enable its generalist capabilities.

### 1. One Generalist Beats Specialists
Qwen-VLA demonstrates that a single unified model can match or outperform specialists that have been fine-tuned independently for specific benchmarks. This is evidenced by its performance across simulation environments like LIBERO and RoboCasa, as well as real-world platforms like ALOHA [README.md:47-48]().

### 2. Unified Action-and-Trajectory Framework
The model casts disparate tasks—including robotic manipulation, vision-language navigation (VLN), and egocentric trajectory prediction—into a shared action-and-trajectory prediction space. This allows the model to leverage diverse datasets that were previously siloed by task type [README.md:49-50]().

### 3. Embodiment-Aware Prompt Conditioning
To control different robots with the same weights, Qwen-VLA uses text-based prompt conditioning. By specifying the embodiment in the prompt (e.g., `[Prompt: Robot X]`), the model maps the observation to the specific action space of that platform [README.md:51-52]().

### 4. Progressive Training Recipe
The model follows a four-stage training pipeline designed to align multimodal understanding with precise motor control:
1.  **Large-Scale Action Pretraining:** Focuses on robotic data to build foundational action knowledge.
2.  **Multimodal Continued Pretraining:** Integrates vision, language, and action data.
3.  **Supervised Fine-Tuning (SFT):** Refines performance on specific task demonstrations.
4.  **Reinforcement Learning (RL):** Optimizes for task success and robustness [README.md:53-54]().

---

## System Data Flow and Logic

The following diagram illustrates how the system transitions from the "Natural Language Space" (instructions and embodiment prompts) to the "Code Entity Space" (the model components that process this data).

### Data Flow: From Prompt to Action
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["'Pick up the red bowl'"]
        EmbodimentPrompt["'Robot: ALOHA'"]
    end

    subgraph "Vision Space"
        RGB_Obs["RGB Observation (Camera Feed)"]
    end

    subgraph "Code Entity Space (Qwen-VLA Components)"
        VLB_Backbone["Qwen3.5-4B Backbone"]
        FM_Decoder["1.15B DiT Flow-Matching Action Decoder"]
    end

    Instruction --> VLB_Backbone
    EmbodimentPrompt --> VLB_Backbone
    RGB_Obs --> VLB_Backbone

    VLB_Backbone -- "Latent Representations" --> FM_Decoder
    FM_Decoder -- "Continuous Trajectory" --> Robot_Hardware["Robot Control Loop"]

    style VLB_Backbone stroke-dasharray: 5 5
    style FM_Decoder stroke-dasharray: 5 5
```
**Sources:** [README.md:41-43](), [README.md:49-52]()

---

## Generalist vs. Specialist Performance

Qwen-VLA's generalist approach is validated through extensive benchmarking. Unlike specialist models like $\pi_{0.5}$ or GR00T N1.6, which are often fine-tuned for specific tasks, a single Qwen-VLA model (the "Instruct" version) handles all tasks simultaneously.

### Comparison Table: Real-World ALOHA Platform
| Model | Type | In-Domain Success (Avg) | OOD Success (Avg) |
| :--- | :--- | :---: | :---: |
| GR00T N1.6 | Per-task Specialist | 28.6% | 25.4% |
| $\pi_{0.5}$ | Per-task Specialist | 71.6% | 41.5% |
| **Qwen-VLA-aloha (w/ pretrain)** | **Unified Generalist** | **83.6%** | **76.9%** |

**Sources:** [README.md:81-100]()

---

## Architectural Association

This diagram bridges the conceptual "Action-and-Trajectory Framework" to the specific code-level components responsible for processing these inputs.

### Architecture: Component Interaction
```mermaid
graph LR
    subgraph "Input Processing"
        Text_Tokens["Text Tokens"]
        Vision_Encoder["Vision Encoder (Qwen3.5-4B)"]
    end

    subgraph "Qwen-VLA Core"
        LLM_Reasoning["Qwen3.5-4B LLM Core"]
        DiT_Head["1.15B Diffusion Transformer (Action Head)"]
    end

    subgraph "Output Space"
        Manip_Traj["Manipulation Trajectory"]
        Nav_Traj["Navigation Trajectory"]
    end

    Text_Tokens --> LLM_Reasoning
    Vision_Encoder --> LLM_Reasoning
    LLM_Reasoning --> DiT_Head
    DiT_Head --> Manip_Traj
    DiT_Head --> Nav_Traj
```
**Sources:** [README.md:41-43](), [README.md:49-52](), [README.md:63-66]()

## Summary of Out-of-Distribution (OOD) Capabilities
The "Progressive Training Recipe" [README.md:53-54]() is the primary driver behind the model's robust OOD generalization. Large-scale pretraining allows the model to handle unseen conditions, such as:
*   **Color/Instance variations:** Different object appearances [README.md:92-99]().
*   **Dynamic Manipulation (DOMINO):** Moving objects without dynamic training data [README.md:71-78]().
*   **Unseen Environments (SimplerEnv-OOD):** Spatial and visual tasks not present in fine-tuning [README.md:71-78]().

**Sources:** [README.md:33-56](), [README.md:69-78](), [README.md:92-100]()

---

# Page: Repository Structure and Assets

# Repository Structure and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demo_95m.mp4](assets/demo_95m.mp4)
- [assets/qwen-logo.png](assets/qwen-logo.png)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



This page provides a technical overview of the `Qwen-VLA` repository's organization and the specific roles of its static assets. It is important to note that this repository serves as a **documentation and announcement hub**; it does not contain runnable source code, model weights, or training scripts [README.md:1-74]().

## Repository Organization

The repository is structured to provide high-level conceptual information and visual demonstrations of the Qwen-VLA model's capabilities across various robotic platforms.

| File / Directory | Description |
| :--- | :--- |
| `assets/` | Contains visual media including diagrams, logos, and demonstration videos [assets/:1-29](). |
| `README.md` | The primary entry point containing the technical report summary, benchmark results, and project links [README.md:1-74](). |

**Sources:** [README.md:1-74](), [assets/:1-29]()

## Asset Definitions and Roles

The `assets/` directory contains three primary files that support the documentation of the Qwen-VLA framework.

### 1. `qwen-logo.png`
The official branding asset for the Qwen series models [assets/qwen-logo.png:1-16]().

### 2. `qwenvla_overview.png`
A technical diagram illustrating the high-level system architecture and data flow. This asset visualizes how the **Vision-Language Backbone** (Qwen3.5-4B) processes multimodal inputs and interfaces with the **Flow-Matching Action Decoder** (1.15B DiT) [assets/qwenvla_overview.png:1-13]().

### 3. `demo_95m.mp4`
A comprehensive video demonstration (approx. 95MB) showcasing the model's performance. It highlights:
*   **Generalization:** Successful execution of tasks across different embodiments (ALOHA, WidowX, etc.).
*   **Task Diversity:** Examples of manipulation (pick-and-place, stacking) and navigation.
*   **Out-of-Distribution (OOD) Robustness:** Performance in unseen environments or with distracting objects [assets/demo_95m.mp4:1-29]().

**Sources:** [assets/qwen-logo.png:1-16](), [assets/qwenvla_overview.png:1-13](), [assets/demo_95m.mp4:1-29]()

## Conceptual System Flow

The following diagram maps the conceptual components described in the repository's documentation to the high-level data flow visualized in the project's assets.

### System Data Flow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction / Task Prompt"] --> B["Embodiment-Aware Conditioning"]
    end

    subgraph "Vision Space"
        C["RGB Observation (Image)"] --> D["Vision Encoder"]
    end

    subgraph "Code Entity Space (Conceptual)"
        B --> E["Qwen3.5-4B Backbone"]
        D --> E
        E --> F["Latent Representations"]
        F --> G["Flow-Matching Action Decoder (1.15B DiT)"]
    end

    subgraph "Action Space"
        G --> H["Continuous Trajectories"]
        H --> I["Robot Hardware (ALOHA/WidowX/GR1)"]
    end
```
**Sources:** [README.md:1-20](), [assets/qwenvla_overview.png:1-13]()

## Technical Limitations Note

Users should be aware that this repository is an **information-only** resource. The actual implementation details, such as the `Qwen3.5-4B` backbone logic or the `1.15B DiT` decoder implementation, are not present in the file tree.

### Repository Content Mapping
```mermaid
graph LR
    subgraph "Documentation Repository (Current)"
        R["README.md"] -- "Cites" --> B["Benchmarks"]
        R -- "Describes" --> Arch["Architecture Overview"]
        A["assets/"] -- "Visualizes" --> Arch
    end

    subgraph "External Resources (Not in Repo)"
        W["Model Weights"]
        S["Training Scripts"]
        C["Inference Code"]
    end

    R -. "Links to" .-> W
    R -. "Refers to" .-> S
```
**Sources:** [README.md:1-74](), [assets/:1-29]()

---

# Page: System Architecture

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

# Page: Vision-Language Backbone (Qwen3.5-4B)

# Vision-Language Backbone (Qwen3.5-4B)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



The Vision-Language Backbone is the core reasoning and perception engine of Qwen-VLA. It is responsible for processing multimodal inputs—RGB camera observations and natural-language instructions—and transforming them into a high-dimensional latent space that the action decoder can interpret. By utilizing **Qwen3.5-4B**, the system leverages a pre-trained LLM's capacity for complex reasoning, spatial understanding, and instruction following to drive robotic actions.

## Architecture Overview

The backbone consists of three primary components: a high-resolution Vision Encoder, a Multimodal Projector for feature alignment, and the Qwen3.5-4B Large Language Model (LLM).

### Data Flow Pipeline

The flow of information through the backbone follows a sequential path from raw pixels to action-conditioned embeddings:

1.  **Observation Encoding**: RGB images (typically from robot head or wrist cameras) are processed by the Vision Encoder.
2.  **Tokenization**: Natural language instructions and embodiment prompts (e.g., `[Prompt: Robot ALOHA]`) are tokenized.
3.  **Feature Alignment**: The Multimodal Projector maps the high-dimensional visual features into the LLM's input embedding space.
4.  **Multimodal Reasoning**: The LLM processes the combined sequence of visual tokens and text tokens.
5.  **Latent Representation**: The hidden states from the LLM are passed to the 1.15B DiT Action Decoder.

**Backbone Data Flow and Code Mapping**

```mermaid
graph TD
    subgraph "Input Space"
        IMG["RGB Observations (Image)"]
        TXT["Natural Language Instruction"]
        EP["Embodiment Prompt"]
    end

    subgraph "Vision-Language Backbone (Qwen3.5-4B)"
        VE["Vision Encoder (SigLIP/ViT)"]
        MP["Multimodal Projector (MLP/Resampler)"]
        LLM["Qwen3.5-4B LLM Core"]
    end

    subgraph "Action Space"
        AD["1.15B DiT Action Decoder"]
        ACT["Continuous Trajectory"]
    end

    IMG --> VE
    VE --> MP
    TXT --> LLM
    EP --> LLM
    MP --> LLM
    LLM -- "Hidden States / Latents" --> AD
    AD --> ACT

    %% Code Entity Mapping
    style LLM stroke-width:2px
    style VE stroke-width:2px
    style MP stroke-width:2px
    
    note1["LLM Core: Qwen3.5-4B"]
    note2["Backbone: Unified Generalist"]
    
    LLM -.-> note1
    VE -.-> note2
```

**Sources:** [README.md:41-43](), [README.md:49-53]()

---

## Vision Encoder & Projector

The vision component is designed to handle the high-frequency visual feedback required for robotic manipulation and navigation.

### Vision Encoder
The backbone uses a pre-trained vision transformer (ViT) to extract spatial features from input frames. This encoder is capable of processing egocentric views from the robot's perspective, which is critical for tasks like "Table Cleaning" or "Bowl Stacking" [README.md:85-90]().

### Multimodal Projector
The projector serves as the bridge between the vision encoder and the LLM. It aligns the visual features with the language embeddings, ensuring that the LLM perceives image regions in a way that correlates with the textual instructions provided in the prompt.

| Component | Function | Implementation Detail |
| :--- | :--- | :--- |
| **Vision Encoder** | Feature Extraction | High-resolution ViT / SigLIP |
| **Projector** | Dimensionality Alignment | MLP or Perceiver Resampler |
| **Input Modality** | RGB Observation | Static frames or video snippets |

**Sources:** [README.md:41-43](), [README.md:49-51]()

---

## LLM Reasoning Core (Qwen3.5-4B)

The heart of the backbone is the **Qwen3.5-4B** model. Unlike traditional robotic controllers that use small, task-specific MLPs, Qwen-VLA uses a full-scale LLM to interpret the environment.

### Embodiment-Aware Prompting
A key innovation of the Qwen3.5 backbone is its ability to handle multiple robot platforms using a single set of weights. This is achieved through **Embodiment-Aware Prompt Conditioning**. By prepending a specific text prompt (e.g., identifying the robot as "ALOHA" or "WidowX"), the LLM shifts its internal representations to match the specific kinematics and action space of that robot [README.md:51-52]().

### Unified Representation Space
The backbone does not produce raw motor commands (joint velocities/torques). Instead, it produces **latent representations** (hidden states). This allows the model to unify heterogeneous data:
*   **Manipulation**: Hand-eye coordination tasks [README.md:59-67]().
*   **Navigation**: Vision-Language Navigation (VLN) tasks like R2R and RxR [README.md:63-66]().
*   **Trajectory Prediction**: Forecasting future states [README.md:49-50]().

**Backbone-to-Decoder Interface**

```mermaid
graph LR
    subgraph "Qwen3.5-4B Backbone"
        direction TB
        L1["Layer 1"]
        L2["Layer 2"]
        LN["Layer N (Final)"]
        L1 --> L2 --> LN
    end

    subgraph "Conditioning Logic"
        direction TB
        HS["Hidden States"]
        EP["Embodiment Prompt"]
    end

    subgraph "Action Decoder"
        DIT["1.15B DiT"]
    end

    LN --> HS
    EP -.-> L1
    HS -- "Contextual Latents" --> DIT
```

**Sources:** [README.md:41-43](), [README.md:51-53](), [README.md:81-82]()

---

## Performance and Generalization

The Qwen3.5-4B backbone provides the "common sense" and "spatial reasoning" that enables strong Out-of-Distribution (OOD) generalization.

*   **OOD Generalization**: Because the backbone is pre-trained on massive multimodal datasets, it can handle unseen objects, colors, and instructions [README.md:55-56]().
*   **Base vs. Instruct**: The backbone comes in two variants. The `Qwen-VLA-Instruct` model, which undergoes Supervised Fine-Tuning (SFT), significantly outperforms the `Base` model on complex benchmarks like **RoboTwin-Hard** (87.2% vs 66.4%) [README.md:63-66]().
*   **Pre-training Impact**: Evaluation on the ALOHA platform shows that the backbone's pre-training is vital. `Qwen-VLA-aloha (w/ pretrain)` achieves an average success rate of **83.6%**, compared to only **48.5%** for the version without pre-training [README.md:85-90]().

**Sources:** [README.md:53-56](), [README.md:63-66](), [README.md:85-90]()

---

# Page: Flow-Matching Action Decoder (1.15B DiT)

# Flow-Matching Action Decoder (1.15B DiT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



The **Flow-Matching Action Decoder** is a specialized 1.15B parameter Diffusion Transformer (DiT) integrated into Qwen-VLA to translate multimodal latents into precise, continuous action trajectories [README.md:41-43](). Unlike traditional robotics models that rely on discrete tokenization or direct regression, Qwen-VLA utilizes flow-matching to model the complex, multimodal distributions of robot actions across diverse embodiments [README.md:49-51]().

## Architectural Overview

The action decoder operates as a head on top of the **Qwen3.5-4B** vision-language backbone. It receives visual and textual features and generates a sequence of future actions (trajectories) rather than a single next-step action [README.md:41-42]().

### Why Flow-Matching?
Qwen-VLA adopts flow-matching for the action decoder for several technical reasons:
*   **Multimodality:** Robot trajectories often have multiple valid solutions for the same instruction. Flow-matching captures these multimodal distributions better than Mean Squared Error (MSE) regression [README.md:53-55]().
*   **Precision:** By operating in continuous space, the model avoids the quantization errors inherent in discrete tokenization [README.md:53-55]().
*   **Efficiency:** Flow-matching provides a more stable and faster-converging training objective compared to standard diffusion probabilistic models [README.md:53-55]().

## Implementation and Data Flow

The decoder is a **1.15B Diffusion Transformer (DiT)**. It processes latent representations from the LLM and refines a noise distribution into a concrete action trajectory through a series of ODE-based steps [README.md:41-42]().

### Conditioning Mechanism
The DiT is conditioned on two primary sources of information:
1.  **Visual-Language Latents:** Features from the Qwen3.5-4B backbone, which include the RGB observation and the task instruction [README.md:41-42]().
2.  **Embodiment Prompts:** Specific text tokens (e.g., "[Robot: ALOHA]") that allow the shared 1.15B weights to adapt their output range and dynamics to the specific robot being controlled [README.md:51-52]().

### System Data Flow Diagram
The following diagram illustrates how the system transitions from the "Natural Language Space" (instructions) and "Vision Space" (observations) into the "Action Space" via the DiT decoder.

**Trajectory Generation Flow**
```mermaid
graph TD
    subgraph "Vision-Language Space (Qwen3.5-4B)"
        A["Observation (RGB)"] --> B["Vision Encoder"]
        C["Instruction + Embodiment Prompt"] --> D["LLM Core"]
        B --> D
        D --> E["Latent Representations"]
    end

    subgraph "Action Decoder Space (1.15B DiT)"
        F["Gaussian Noise (Trajectory Shape)"] --> G["Flow-Matching Transformer"]
        E -- "Conditioning" --> G
        G -- "ODE Integration" --> H["Refined Trajectory"]
    end

    subgraph "Robot Execution"
        H --> I["Continuous Action Sequence"]
        I --> J["Robot Controller (ALOHA/WidowX/GR1)"]
    end
```
**Sources:** [README.md:41-43](), [README.md:49-55]()

## Technical Specifications

| Component | Specification |
| :--- | :--- |
| **Model Type** | Diffusion Transformer (DiT) |
| **Parameters** | 1.15 Billion |
| **Objective** | Flow-Matching |
| **Output Space** | Continuous Action Trajectories |
| **Backbone** | Qwen3.5-4B |
| **Conditioning** | Cross-attention / Adaptive LayerNorm on LLM latents |

### Code Entity Mapping
This diagram bridges the conceptual "Flow-Matching" architecture with the system components described in the repository.

**System Architecture Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        VLB["Qwen3.5-4B Backbone"]
        AD["1.15B DiT Action Decoder"]
        FM["Flow-Matching Objective"]
    end

    subgraph "Functionality"
        VLB -- "Generates" --> Latents["Conditioning Features"]
        Latents -- "Injected into" --> AD
        AD -- "Optimized via" --> FM
        FM -- "Produces" --> Traj["Continuous Trajectories"]
    end

    subgraph "Task Domains"
        Traj --> Manipulation["Manipulation (ALOHA/WidowX)"]
        Traj --> Navigation["Navigation (R2R/RxR)"]
    end
```
**Sources:** [README.md:41-43](), [README.md:63-66]()

## Trajectory and Action Space
The decoder does not just predict the next joint angle; it predicts a **unified action-and-trajectory space**. This allows the same 1.15B DiT to handle:
*   **Manipulation:** 7-DOF or 14-DOF arm movements [README.md:85-90]().
*   **Navigation:** Waypoint sequences for mobile bases [README.md:63-66]().
*   **Egocentric Prediction:** Anticipating future movements in video data [README.md:49-50]().

By casting these different tasks into a single continuous prediction space, the model benefits from cross-domain transfer, where navigation data helps the model understand spatial relationships that improve manipulation performance [README.md:49-51]().

## Performance Impact
The 1.15B DiT decoder, when pre-trained on large-scale embodied data, shows significant gains over models trained from scratch. On the ALOHA platform, the "w/ pretrain" version of the action decoder achieved an average success rate of **83.6%**, compared to only **48.5%** for the version without pre-training [README.md:85-90](). This highlights the importance of the DiT's capacity to absorb knowledge from diverse datasets during the flow-matching pre-training phase.

**Sources:** [README.md:45-55](), [README.md:85-90]()

---

# Page: Embodiment-Aware Prompt Conditioning

# Embodiment-Aware Prompt Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Embodiment-Aware Prompt Conditioning is the mechanism that enables Qwen-VLA to function as a unified generalist actor across heterogeneous robotic platforms. By leveraging natural language as a conditioning interface, the model maps a specific robot identity and a task instruction to a corresponding action space using a single set of shared weights [README.md:41-43](). This approach eliminates the need for platform-specific output heads or architectural branching, allowing the model to generalize across diverse embodiments like ALOHA, WidowX, and GR1 [README.md:51-52]().

## Core Mechanism

The model treats the robot embodiment as a textual context variable. When the vision-language backbone processes an observation, it is conditioned on a prompt that specifies the target platform. This conditioning allows the 1.15B DiT flow-matching action decoder to interpret the backbone's latent representations according to the specific degrees of freedom (DoF) and control constraints of that robot [README.md:41-41]().

### Prompt Structure and Data Flow

The conditioning flow follows a sequence where the embodiment identity is prepended to the task instruction. This combined string, along with the visual observation, is processed by the **Qwen3.5-4B** backbone to generate embodiment-specific latent features.

**Data Flow for Multi-Robot Control:**

| Component | Entity / Role | Input | Output |
| :--- | :--- | :--- | :--- |
| **Input Prompt** | Natural Language | `[Robot Identity] + [Instruction]` | Text Tokens |
| **Vision Encoder** | `Qwen3.5-4B` Vision Pipeline | RGB Images | Visual Embeddings |
| **VLM Backbone** | `Qwen3.5-4B` LLM Core | Text Tokens + Visual Embeddings | Conditioned Latents |
| **Action Decoder** | `1.15B DiT` Flow-Matching | Conditioned Latents | Continuous Trajectories |

**Sources:** [README.md:41-41](), [README.md:51-52]()

## Bridging Language to Action Space

The following diagram illustrates how the natural language prompt acts as the "switch" that redirects the model's internal reasoning to the correct physical action space within the unified code and weight structure.

**Embodiment Switching Logic:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Prompt: 'Robot: ALOHA, Task: Pick up the apple'"]
        P2["Prompt: 'Robot: WidowX, Task: Put spoon in bowl'"]
        P3["Prompt: 'Robot: GR1, Task: Walk to the door'"]
    end

    subgraph "Unified Model Weights (Qwen-VLA)"
        VLM["Qwen3.5-4B Backbone"]
        DiT["1.15B DiT Action Decoder"]
    end

    subgraph "Physical Action Spaces"
        A1["ALOHA: 14-DoF Bimanual Control"]
        A2["WidowX: 6-DoF Arm Control"]
        A3["GR1: Humanoid Navigation/Locomotion"]
    end

    P1 --> VLM
    P2 --> VLM
    P3 --> VLM
    
    VLM --> DiT
    
    DiT -->|"Conditioned on ALOHA prompt"| A1
    DiT -->|"Conditioned on WidowX prompt"| A2
    DiT -->|"Conditioned on GR1 prompt"| A3
```

**Sources:** [README.md:41-43](), [README.md:49-52](), [README.md:61-62]()

## Implementation via Unified Prediction Space

Instead of regressing to different vector sizes for different robots, Qwen-VLA utilizes a **Unified Action-and-Trajectory Framework** [README.md:49-49](). Manipulation (joint velocities/positions) and navigation (trajectories/waypoints) are cast into a shared prediction space [README.md:41-41]().

The model learns the mapping between the text token for an embodiment (e.g., "ALOHA") and the specific dimensions of the output tensor that correspond to that robot's actuators. This is achieved through the **Progressive Training Recipe**, where the model is exposed to diverse datasets (e.g., LIBERO, RoboCasa, R2R) while being explicitly told which robot it is "operating" via the prompt [README.md:53-54]().

### Supported Platforms and Tasks

By varying the embodiment-aware prompt, a single instance of `Qwen-VLA-Instruct` can handle the following benchmarks:

| Benchmark Category | Platform / Embodiment | Key Task Types |
| :--- | :--- | :--- |
| **Manipulation** | ALOHA (Bimanual) | Pick & Place, Towel Folding, Bowl Stacking |
| **Manipulation** | WidowX | Simple Pick and Place (Simpler-WidowX) |
| **Manipulation** | GR1 (Humanoid) | Kitchen tasks (RoboCasa-GR1) |
| **Navigation** | General Mobile Agent | Room-to-Room (R2R), Room-Across-Room (RxR) |

**Sources:** [README.md:63-66](), [README.md:81-83](), [README.md:90-90]()

## Conditioning Workflow in Code

The following diagram maps the conceptual conditioning to the high-level system components described in the repository.

**System Entity Mapping:**

```mermaid
sequenceDiagram
    participant U as User/Controller
    participant LLM as Qwen3.5-4B (VLM Backbone)
    participant DiT as 1.15B DiT (Action Decoder)
    participant Env as Robot Environment

    U->>LLM: Send "Robot: [ID]" + "Task: [Text]"
    Env->>LLM: Provide RGB Observation
    Note over LLM: Process multimodal tokens<br/>via cross-attention
    LLM->>DiT: Pass embodiment-conditioned latents
    Note over DiT: Generate trajectory via<br/>Flow-Matching (Unified Space)
    DiT->>Env: Execute Action Trajectory
```

**Sources:** [README.md:41-41](), [README.md:49-49](), [README.md:51-52]()

---

# Page: Unified Action-and-Trajectory Framework

# Unified Action-and-Trajectory Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/qwenvla_overview.png](assets/qwenvla_overview.png)

</details>



The **Unified Action-and-Trajectory Framework** is a core architectural innovation of Qwen-VLA that enables the model to function as a generalist across diverse robotic tasks. By casting manipulation, navigation, and trajectory prediction into a single shared prediction space, the model can learn from heterogeneous embodied data sources without requiring task-specific output heads or specialized architectural branches [README.md:41-44]().

### Concept and Shared Prediction Space

Traditional Embodied AI models often treat manipulation (end-effector control) and navigation (waypoint following) as distinct problems requiring different output modalities. Qwen-VLA unifies these by representing all physical outputs as continuous trajectories generated by a flow-matching action decoder [README.md:41-42]().

This framework allows the model to ingest data from:
*   **Manipulation:** Bimanual or single-arm control (e.g., ALOHA, WidowX) [README.md:81-82]().
*   **Navigation:** Vision-Language Navigation (VLN) in 3D environments (e.g., R2R, RxR) [README.md:63-66]().
*   **Egocentric Modeling:** Predicting future states or actions based on first-person observations [README.md:49-50]().

### System Data Flow

The framework bridges discrete multimodal tokens from the vision-language backbone with the continuous space required for physical control. The following diagram illustrates how diverse tasks are funneled through the unified framework.

**Unified Task-to-Action Pipeline**

```mermaid
graph TD
    subgraph "Input Space (Discrete)"
        A["Instruction: 'Pick up the apple'"] --> BC["Qwen3.5-4B Backbone"]
        B["Instruction: 'Go to the kitchen'"] --> BC
        C["RGB Observation (Image)"] --> BC
    end

    subgraph "Unified Latent Space"
        BC -- "Multimodal Embeddings" --> AD["1.15B DiT Action Decoder"]
    end

    subgraph "Shared Prediction Space (Continuous)"
        AD -- "Flow-Matching Trajectory" --> M["Manipulation: [dx, dy, dz, roll, pitch, yaw, grasp]"]
        AD -- "Flow-Matching Trajectory" --> N["Navigation: [x, y, theta] Waypoints"]
    end

    style BC stroke-width:2px
    style AD stroke-width:2px
```
Sources: [README.md:41-44](), [README.md:49-54]()

### Implementation of Heterogeneous Learning

The unification is achieved through two primary mechanisms:

1.  **Shared Representation:** All robot embodiments and tasks share the same underlying **1.15B Diffusion Transformer (DiT)** [README.md:41-42](). This decoder does not distinguish between a "navigation step" and a "gripper movement" at a structural level; it treats both as points in a continuous trajectory space.
2.  **Embodiment-Aware Conditioning:** To distinguish between different action spaces (e.g., the 14-DOF of an ALOHA robot vs. the 3-DOF of a mobile base), the model uses **Embodiment-Aware Prompt Conditioning** [README.md:51-52](). The text prompt specifies the robot platform, which conditions the DiT to produce trajectories valid for that specific embodiment.

**Code Entity Relationship: Backbone to Decoder**

The following diagram maps the conceptual framework to the system components described in the architecture.

```mermaid
graph LR
    subgraph "Vision-Language Backbone"
        Q["Qwen3.5-4B"]
    end

    subgraph "Action Generation"
        D["1.15B DiT Action Decoder"]
    end

    Q -- "Conditions" --> D
    
    subgraph "Unified Outputs"
        D --> T1["ALOHA Trajectory"]
        D --> T2["WidowX Trajectory"]
        D --> T3["GR1 Trajectory"]
        D --> T4["Navigation Waypoints"]
    end

    note right of Q: "Processes text + vision"
    note right of D: "Generates continuous flow"
```
Sources: [README.md:41-44](), [README.md:51-52]()

### Performance Across Tasks

By unifying these domains, Qwen-VLA-Instruct demonstrates the ability to outperform specialists in both manipulation and navigation benchmarks using a single set of weights [README.md:63-67]().

| Task Category | Benchmark | Qwen-VLA-Instruct Performance |
| :--- | :--- | :--- |
| **Manipulation** | LIBERO | 97.9 (Success Rate) |
| **Manipulation** | RoboTwin-Hard | 87.2 (Success Rate) |
| **Navigation** | R2R | 69.0 (Oracle Success) |
| **Navigation** | RxR | 59.6 (Success Rate) |

Sources: [README.md:63-67]()

### Progressive Integration

The framework is populated with knowledge through a **Progressive Training Recipe** [README.md:53-54]():
1.  **Large-Scale Action Pretraining:** Establishes the shared action-and-trajectory space across massive datasets.
2.  **Multimodal Continued Pretraining:** Integrates vision, language, and action, ensuring the backbone can effectively condition the decoder.
3.  **Supervised Fine-Tuning (SFT):** Refines trajectories for specific high-level instructions.
4.  **Reinforcement Learning (RL):** Optimizes for task success and robustness within the unified space.

Sources: [README.md:53-54](), [README.md:89-90]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The training of Qwen-VLA follows a **Progressive Training Recipe** designed to bridge the gap between discrete vision-language tokens and continuous action trajectories. This four-stage approach transitions the model from a general-purpose vision-language observer to a high-precision embodied actor capable of controlling multiple robot platforms through a unified action-and-trajectory space [README.md:53-54]().

By progressively introducing complexity—starting with massive robotic datasets and culminating in task-specific optimization—the pipeline ensures that the model develops robust Out-of-Distribution (OOD) generalization while maintaining high success rates in complex manipulation and navigation tasks [README.md:41-43]().

### Training Flow Overview

The following diagram illustrates how data flows through the progressive stages, transforming the base **Qwen3.5-4B** and **1.15B DiT** components into the final **Qwen-VLA-Instruct** generalist.

**Training Progression and Entity Mapping**
```mermaid
graph TD
    subgraph "Stage 1 & 2: Pretraining"
        A["Large-Scale Action Pretraining"] --> B["Multimodal Continued Pretraining"]
    end

    subgraph "Stage 3 & 4: Fine-Tuning"
        B --> C["Supervised Fine-Tuning (SFT)"]
        C --> D["Reinforcement Learning (RL)"]
    end

    subgraph "Code Entity Space"
        E["Qwen3.5-4B (VLM Backbone)"]
        F["1.15B DiT (Action Decoder)"]
        G["Unified Action Space"]
    end

    A -.->|Initializes| G
    B -.->|Aligns| E
    C -.->|Specializes| F
    D -.->|Optimizes| F

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [README.md:41-43](), [README.md:53-54]()

---

### [Stage 1 & 2 — Large-Scale Pretraining](#3.1)

The first two stages focus on foundational knowledge acquisition. **Stage 1 (Large-Scale Action Pretraining)** utilizes massive, heterogeneous robotic datasets to teach the model basic physical dynamics and action-trajectory mappings. This is followed by **Stage 2 (Multimodal Continued Pretraining)**, which integrates vision, language, and action data to ensure the **Qwen3.5-4B** backbone can effectively condition the **1.15B DiT** action decoder based on textual instructions and visual observations [README.md:41-43]().

This pretraining phase is the primary driver of the model's ability to handle unseen environments and embodiments. For example, the "w/ pretrain" version of the model achieves an average OOD success rate of 76.9% on the ALOHA platform, compared to only 36.2% for the version trained without these stages [README.md:92-99]().

For details on the datasets and alignment strategies used in these stages, see [Stage 1 & 2 — Large-Scale Pretraining](#3.1).

**Sources:** [README.md:53-55](), [README.md:89-99]()

---

### [Stage 3 & 4 — Fine-Tuning and Reinforcement Learning](#3.2)

After pretraining, the model undergoes refinement to achieve high-precision performance. **Stage 3 (Supervised Fine-Tuning)** involves training on high-quality, task-specific demonstrations across various platforms like ALOHA, WidowX, and GR1 [README.md:53-54](). This stage utilizes **Embodiment-Aware Prompt Conditioning**, allowing the model to distinguish between different robot configurations using only text prompts [README.md:51-52]().

The final stage, **Stage 4 (Reinforcement Learning)**, optimizes the model for task success and robustness. This stage addresses the "compounding error" problem often found in imitation learning, leading to the **Qwen-VLA-Instruct** variant which significantly outperforms the base model in complex benchmarks like RoboTwin-Hard and navigation tasks [README.md:63-66]().

For details on the SFT data mixture and RL optimization techniques, see [Stage 3 & 4 — Fine-Tuning and Reinforcement Learning](#3.2).

**Sources:** [README.md:45-54](), [README.md:63-66]()

---

### Comparison of Training Impact

The efficacy of the progressive pipeline is most evident when comparing the **Qwen-VLA-Base** (pretrained) and **Qwen-VLA-Instruct** (fine-tuned/RL) versions across different modalities.

| Stage Maturity | LIBERO (Manip.) | R2R SR (Nav.) | ALOHA OOD Avg |
| :--- | :---: | :---: | :---: |
| **Base (Pretrained)** | 90.8 | 53.8 | 36.2* |
| **Instruct (SFT + RL)** | **97.9** | **57.5** | **76.9** |

*\*Note: ALOHA OOD results compare the impact of pretraining on the final fine-tuned model.*

**Sources:** [README.md:63-66](), [README.md:92-99]()

---

# Page: Stage 1 & 2 — Large-Scale Pretraining

# Stage 1 & 2 — Large-Scale Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Qwen-VLA** training pipeline utilizes a four-stage progressive recipe designed to bridge the gap between discrete vision-language tokens and continuous robotic action trajectories [README.md:53-54](). The first two stages—**Large-Scale Action Pretraining** and **Multimodal Continued Pretraining**—serve as the foundational phases that enable the model to generalize across diverse robot embodiments and out-of-distribution (OOD) environments.

Pretraining is identified as the primary driver of OOD generalization; empirical results on the ALOHA platform show that the model with pretraining achieves an average OOD success rate of **76.9%**, compared to only **36.2%** for the same architecture trained without pretraining [README.md:92-99]().

## Stage 1: Large-Scale Action Pretraining

Stage 1 focuses on training the **1.15B DiT flow-matching action decoder** and the **Qwen3.5-4B** backbone on massive, heterogeneous robotic datasets [README.md:41-41](). The goal is to establish a robust mapping between visual observations and continuous action spaces across various platforms.

### Data Flow and Implementation
In this stage, the model consumes large-scale embodied data including manipulation and navigation trajectories. The system uses **Embodiment-Aware Prompt Conditioning** to handle multiple robot platforms (e.g., ALOHA, WidowX, GR1) within a single set of weights [README.md:51-52](). Instead of platform-specific output heads, the model is conditioned on a text prompt specifying the robot type [README.md:41-42]().

### Action Prediction Logic
Qwen-VLA casts all embodied tasks into a **Unified Action-and-Trajectory Framework** [README.md:49-50]().
1.  **Vision-Language Backbone (`Qwen3.5-4B`)**: Processes RGB observations and the embodiment prompt (e.g., `[Prompt: Robot ALOHA]`) to produce latent multimodal representations [README.md:41-42]().
2.  **Action Decoder (`1.15B DiT`)**: A Diffusion Transformer (DiT) utilizing **flow-matching** to generate continuous action trajectories rather than discrete tokens [README.md:41-41]().

**Stage 1 Data Processing Flow**

```mermaid
graph TD
    subgraph "Input_Space"
        A["RGB Observation"] 
        B["Embodiment Prompt [e.g. 'Robot: ALOHA']"]
    end

    subgraph "Qwen3.5-4B_Backbone"
        C["Vision Encoder"]
        D["Multimodal Projector"]
        E["LLM Reasoning Core"]
    end

    subgraph "Action_Generation"
        F["1.15B DiT Action Decoder"]
        G["Flow-Matching Objective"]
    end

    A --> C
    B --> E
    C --> D
    D --> E
    E -- "Latent Features" --> F
    F -- "Trajectory Prediction" --> G
    G -- "Continuous Actions" --> H["Robot Execution"]

    style A fill:none
    style B fill:none
    style H fill:none
```
**Sources:** [README.md:41-43](), [README.md:49-54]()

---

## Stage 2: Multimodal Continued Pretraining

Stage 2 integrates vision, language, and action data more deeply. While Stage 1 builds the fundamental action capabilities, Stage 2 ensures the model can reason about complex instructions and egocentric visual data while maintaining its action-generation proficiency.

### Key Objectives
*   **Vision-Language-Action Integration**: Refining the alignment between natural language instructions and the generated trajectories [README.md:41-42]().
*   **Task Unification**: Training on manipulation, navigation, and egocentric action modeling within the same shared prediction space [README.md:49-50]().
*   **OOD Robustness**: Exposing the model to a wider variety of environments to ensure that the "One Generalist" approach can eventually outperform "Specialist" models [README.md:47-48]().

### Performance Impact of Pretraining
The efficacy of these stages is demonstrated through ablation studies on the ALOHA bimanual platform. The "w/ pretrain" version of the model significantly outperforms the "w/o pretrain" version across all categories, particularly in fine-grained and OOD tasks.

| Metric (Success Rate %) | w/o Pretrain (Stage 3/4 only) | w/ Pretrain (Stage 1-4) |
| :--- | :---: | :---: |
| **In-Domain Avg** | 48.5 | **83.6** |
| **OOD Avg** | 36.2 | **76.9** |
| **OOD: Color** | 42.3 | **88.5** |
| **OOD: Instruction** | 42.3 | **84.6** |

**Sources:** [README.md:83-99]()

---

## The Unified Generalist Architecture

The pretraining stages are designed to support the "One Generalist Beats Specialists" philosophy. By training on all embodiments jointly, the model learns a generalized representation of physical interaction.

**Architecture-Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        P1["'Robot: ALOHA'"]
        P2["'Pick up the red block'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        VLB["Qwen3.5-4B Backbone"]
        AD["1.15B DiT Decoder"]
        FM["Flow-Matching Logic"]
        UAT["Unified Action-Trajectory Space"]
    end

    P1 --> VLB
    P2 --> VLB
    VLB -- "Conditioning" --> AD
    AD -- "Optimization" --> FM
    FM --> UAT

    style P1 fill:none
    style P2 fill:none
    style VLB stroke-dasharray: 5 5
```
**Sources:** [README.md:41-43](), [README.md:49-52]()

### Pretraining Datasets and Scope
The pretraining stages leverage heterogeneous data sources:
*   **Manipulation**: Data from platforms like ALOHA, WidowX, and RoboTwin [README.md:63-66]().
*   **Navigation**: Vision-language navigation tasks such as R2R (Room-to-Room) and RxR (Room-Across-Room) [README.md:63-66]().
*   **Trajectory Prediction**: Learning to predict future paths in egocentric views to enhance spatial reasoning [README.md:49-50]().

**Sources:** [README.md:49-50](), [README.md:63-66]()

---

# Page: Stage 3 & 4 — Fine-Tuning and Reinforcement Learning

# Stage 3 & 4 — Fine-Tuning and Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The final stages of the Qwen-VLA training pipeline focus on transitioning the model from a broad generalist to a high-precision actor capable of mastering specific task distributions. While Stage 1 and 2 establish the foundational cross-embodiment and multimodal capabilities, Stage 3 (Supervised Fine-Tuning) and Stage 4 (Reinforcement Learning) refine the model's policy for peak performance and robustness in complex, high-degree-of-freedom environments like bimanual manipulation [README.md:53-55]().

## Stage 3: Supervised Fine-Tuning (SFT)

Supervised Fine-Tuning (SFT) serves as the bridge between the pretrained generalist weights and task-specific excellence. In this stage, the model is trained on high-quality, task-specific demonstrations. For the **Qwen-VLA-Instruct** variant, this involves joint training across all supported benchmarks (LIBERO, RoboCasa, Simpler-WidowX, etc.) using the unified action-and-trajectory space [README.md:61-66]().

### Data Flow and Conditioning
The SFT process utilizes **Embodiment-Aware Prompt Conditioning**. The model receives a text prompt identifying the robot platform and the specific task, alongside visual observations. The flow-matching action decoder is then supervised to reconstruct the continuous action trajectories from the expert demonstrations [README.md:41-43]().

### SFT Implementation Logic
The training objective during SFT minimizes the flow-matching loss between the predicted velocity fields and the ground-truth expert trajectories.

| Component | Role in SFT |
| :--- | :--- |
| **Qwen3.5-4B Backbone** | Processes `[Prompt: Robot X]` + `[Observation]` to create a conditioned latent space. |
| **1.15B DiT Decoder** | Learns to map the latent space to specific joint velocities or end-effector poses. |
| **Unified Space** | Ensures that SFT on one robot (e.g., ALOHA) can benefit from features learned on another (e.g., GR1). |

**Sources:** [README.md:41-43](), [README.md:49-51]()

---

## Stage 4: Reinforcement Learning (RL)

The final stage of the pipeline is Reinforcement Learning (RL), designed to optimize task success rates and robustness beyond what is achievable through imitation alone. RL allows the model to explore the environment and learn from "near-miss" scenarios, which is critical for handling the compounding errors often found in continuous action generation.

### Performance Impact on ALOHA
The impact of the progressive training recipe, culminating in RL and SFT, is most evident in the ALOHA bimanual platform results. The repository highlights a critical ablation: **w/ pretrain vs. w/o pretrain**.

| Metric | Qwen-VLA-aloha (w/o pretrain) | Qwen-VLA-aloha (w/ pretrain) |
| :--- | :---: | :---: |
| **In-Domain Avg Success** | 48.5% | **83.6%** |
| **OOD Avg Success** | 36.2% | **76.9%** |

The "w/ pretrain" version (which has undergone the full Stage 1-4 pipeline) demonstrates that large-scale pretraining followed by SFT/RL is the primary driver for Out-of-Distribution (OOD) generalization [README.md:89-99]().

**Sources:** [README.md:55-57](), [README.md:89-99]()

---

## Technical Architecture: From Language to Action

The following diagrams illustrate how the system bridges the "Natural Language Space" (instructions/embodiment prompts) to the "Code Entity Space" (the model components and action outputs).

### Training Stage Data Integration
This diagram shows how different data types are ingested by the `Qwen3.5-4B` backbone and processed by the `1.15B-DiT-Decoder`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Instruction: 'Pick the red bowl'"]
        B["Embodiment Prompt: '[Robot: ALOHA]'"]
    end

    subgraph "Code Entity Space"
        C["Visual_Encoder (RGB Observation)"]
        D["Qwen3.5-4B_Backbone"]
        E["Multimodal_Projector"]
        F["1.15B_DiT_Action_Decoder"]
    end

    subgraph "Action Space"
        G["Continuous Trajectory (Flow-Matching)"]
        H["Robot Execution (Joint/EEF Control)"]
    end

    A & B --> D
    C --> E --> D
    D --> F
    F --> G --> H
```
**Sources:** [README.md:41-43](), [README.md:49-51]()

### Progressive Training Flow (Stages 3 & 4)
This diagram maps the transition from SFT to RL within the unified framework.

```mermaid
graph LR
    subgraph "Stage 3: SFT"
        SFT_Data["Expert Demonstrations"]
        SFT_Loss["Flow-Matching MSE Loss"]
    end

    subgraph "Stage 4: RL"
        RL_Env["Simulation/Real Environment"]
        RL_Reward["Task Success Reward"]
    end

    subgraph "Model Entities"
        Backbone["Qwen3.5-4B"]
        Decoder["1.15B DiT"]
    end

    SFT_Data --> Backbone
    Backbone --> Decoder
    Decoder --> SFT_Loss
    
    Decoder -- "Actions" --> RL_Env
    RL_Env -- "Reward Signal" --> Decoder
    RL_Env -- "New Observation" --> Backbone
```
**Sources:** [README.md:53-55](), [README.md:61-66]()

---

## Key Performance Observations

### One Generalist vs. Specialists
A defining result of the Stage 3 & 4 fine-tuning is that the **Qwen-VLA-Instruct** (the generalist) outperforms per-task specialists. On the ALOHA platform, Qwen-VLA (83.6% avg) significantly outperforms the **&pi;0.5** specialist (71.6% avg) and **GR00T N1.6** (28.6% avg) [README.md:85-90]().

### OOD Generalization
The final model exhibits strong robustness across several OOD axes:
*   **Color/Instance:** Handling objects of unseen colors or types.
*   **Position/Background:** Operating in new spatial configurations or environments.
*   **Instruction:** Responding to varied linguistic phrasings of the same task.

In the DOMINO benchmark, which evaluates dynamic manipulation with moving objects (data not seen during training), Qwen-VLA-Instruct achieves a **26.6% Success Rate**, demonstrating the emergent robustness from the progressive training stages [README.md:71-77]().

**Sources:** [README.md:71-77](), [README.md:92-99]()

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The evaluation strategy for **Qwen-VLA** focuses on validating its capabilities as a **unified generalist model**. Unlike traditional approaches that require per-task or per-platform fine-tuning, Qwen-VLA is trained once on a heterogeneous mix of embodied data and evaluated across diverse simulation and real-world environments without per-benchmark adaptation [README.md:57-61]().

The evaluation covers two primary domains:
1.  **Simulation Benchmarks:** Focused on manipulation (LIBERO, RoboCasa, Simpler-WidowX, RoboTwin) and vision-language navigation (R2R, RxR) [README.md:63-66]().
2.  **Real-World Evaluation:** Conducted on the ALOHA bimanual platform, testing both in-domain proficiency and out-of-distribution (OOD) robustness against specialized baselines [README.md:79-82]().

### Unified Evaluation Framework

Qwen-VLA utilizes **Embodiment-Aware Prompt Conditioning** to switch between different evaluation suites. By simply modifying the text prompt (e.g., specifying the robot embodiment), the same set of weights can generate appropriate action trajectories for different hardware configurations and task requirements [README.md:51-53]().

The following diagram illustrates the relationship between the unified model and the various evaluation platforms:

**Qwen-VLA Unified Evaluation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["'Embodiment-Aware Prompt'"]
        Instr["'Task Instruction'"]
    end

    subgraph "Code Entity Space: Unified Model"
        QwenVLA["Qwen-VLA Generalist"]
        Backbone["Qwen3.5-4B Backbone"]
        Decoder["1.15B DiT Action Decoder"]
    end

    subgraph "Evaluation Platforms"
        ALOHA["'ALOHA Bimanual'"]
        WidowX["'Simpler-WidowX'"]
        GR1["'RoboCasa-GR1'"]
        VLN["'R2R / RxR Navigation'"]
    end

    Prompt --> QwenVLA
    Instr --> QwenVLA
    QwenVLA --> Backbone
    Backbone --> Decoder
    Decoder -- "Unified Action Space" --> ALOHA
    Decoder -- "Unified Action Space" --> WidowX
    Decoder -- "Unified Action Space" --> GR1
    Decoder -- "Trajectory Prediction" --> VLN
```
Sources: [README.md:41-43](), [README.md:49-51]()

---

### Simulation Benchmarks

Simulation evaluation spans a wide variety of tasks, from kitchen manipulation to indoor navigation. A key finding is that the **Qwen-VLA-Instruct** version significantly outperforms the **Qwen-VLA-Base** across all metrics, particularly in complex manipulation tasks like RoboTwin-Hard [README.md:63-66]().

| Benchmark | Domain | Primary Metric | Qwen-VLA-Instruct Result |
| :--- | :--- | :--- | :--- |
| **LIBERO** | Manipulation | Success Rate | 97.9 |
| **RoboCasa-GR1** | Kitchen Tasks | Success Rate | 56.7 |
| **Simpler-WidowX** | Pick & Place | Success Rate | 73.7 |
| **RoboTwin-Hard** | Complex Bimanual | Success Rate | 87.2 |
| **R2R** | Navigation | Oracle Success (OS) | 69.0 |

For a detailed breakdown of simulation results, including OOD generalization on `SimplerEnv-OOD` and `DOMINO`, see **[Simulation Benchmarks](#4.1)**.

Sources: [README.md:63-66](), [README.md:71-74]()

---

### Real-World Evaluation (ALOHA Platform)

The real-world evaluation focuses on the **ALOHA bimanual platform**. Qwen-VLA is compared against task-specific specialists like **GR00T N1.6** and **π₀.₅**. 

The results demonstrate the critical role of the **Progressive Training Recipe**. Specifically, the version of Qwen-VLA with pretraining (`w/ pretrain`) shows a massive performance jump compared to the version trained only on task-specific data (`w/o pretrain`), particularly in OOD scenarios such as changes in background or object instances [README.md:89-90](), [README.md:98-99]().

**Comparison of Specialist vs. Generalist Performance**
```mermaid
graph LR
    subgraph "Specialist Models (Per-Task)"
        GR00T["GR00T N1.6"]
        PI05["pi_0.5"]
    end

    subgraph "Generalist Model (All-in-One)"
        QVLA["Qwen-VLA-aloha (w/ pretrain)"]
    end

    subgraph "Evaluation Metrics"
        ID["'In-Domain Avg: 83.6%'"]
        OOD["'OOD Avg: 76.9%'"]
    end

    QVLA --> ID
    QVLA --> OOD
    GR00T -.-> ID
    PI05 -.-> ID
```
Sources: [README.md:81-82](), [README.md:90-100]()

For detailed real-world success rates across specific axes like `Color`, `Instance`, and `Instruction`, see **[Real-World Evaluation (ALOHA Platform)](#4.2)**.

Sources: [README.md:85-90](), [README.md:94-99]()

---

# Page: Simulation Benchmarks

# Simulation Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Qwen-VLA evaluation strategy emphasizes the capabilities of a **unified generalist policy** [README.md:61-62](). Unlike traditional approaches that utilize per-benchmark specialist models, Qwen-VLA is trained once on all embodiments jointly and evaluated across diverse simulation environments without any per-platform adaptation [README.md:61-62]().

This page details the performance of two model variants:
*   **Qwen-VLA-Base**: The model after large-scale action and multimodal pretraining [README.md:65,73]().
*   **Qwen-VLA-Instruct**: The model after Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) stages [README.md:66,74]().

## Manipulation Benchmarks

Qwen-VLA is evaluated across five major simulation suites for manipulation, ranging from kitchen environments to industrial pick-and-place tasks.

### Performance Summary
The following table compares the success rates across manipulation benchmarks:

| Model | LIBERO | RoboCasa-GR1 | Simpler-WidowX | RoboTwin-Easy | RoboTwin-Hard |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Qwen-VLA-Base** | 90.8 | 40.4 | 64.3 | 64.3 | 66.4 |
| **Qwen-VLA-Instruct** | **97.9** | **56.7** | **73.7** | **86.1** | **87.2** |

*Sources: [README.md:63-66]()*

### Benchmark Descriptions
*   **LIBERO**: Focuses on lifelong learning and knowledge transfer across diverse manipulation tasks.
*   **RoboCasa-GR1**: Large-scale simulation for kitchen tasks using the Fourier GR1 humanoid embodiment [README.md:41,63]().
*   **Simpler-WidowX**: Evaluates policies on the WidowX platform, bridging the gap between simulation and real-world deployment.
*   **RoboTwin (Easy/Hard)**: Dual-arm and single-arm manipulation tasks designed to test precision and coordination.

## Navigation Benchmarks

Qwen-VLA casts navigation into the same shared action-and-trajectory prediction framework as manipulation [README.md:49](). It is evaluated on Vision-Language Navigation (VLN) tasks where the model must follow natural language instructions to reach a goal.

### Performance Summary
Evaluation metrics include **OS** (Oracle Success) and **SR** (Success Rate).

| Model | R2R OS | R2R SR | RxR SR |
| :--- | :---: | :---: | :---: |
| **Qwen-VLA-Base** | 61.7 | 53.8 | 55.1 |
| **Qwen-VLA-Instruct** | **69.0** | **57.5** | **59.6** |

*Sources: [README.md:63-66]()*

### Benchmark Descriptions
*   **R2R (Room-to-Room)**: Short-range navigation instructions in indoor environments.
*   **RxR (Room-Across-Room)**: Longer, more complex multilingual instructions requiring finer-grained temporal alignment between vision and language.

## Out-of-Distribution (OOD) Generalization

A core highlight of Qwen-VLA is its ability to generalize to unseen conditions, driven by large-scale embodied pretraining [README.md:55-56]().

### OOD Results

| Model | SimplerEnv-OOD SR (%) | DOMINO SR (%) | DOMINO MS (%) |
| :--- | :---: | :---: | :---: |
| **Qwen-VLA-Base** | 25.3 | 21.1 | 37.4 |
| **Qwen-VLA-Instruct** | **32.0** | **26.6** | **39.5** |

*Sources: [README.md:71-74]()*

### Evaluation Protocols
*   **SimplerEnv-OOD**: The model is fine-tuned solely on simple pick-and-place tasks but evaluated on completely unseen spatial and visual tasks to test zero-shot transfer [README.md:76]().
*   **DOMINO**: Zero-shot evaluation on dynamic manipulation involving moving objects. Crucially, the model is trained on no dynamic training data, testing its ability to adapt its trajectory predictions in real-time [README.md:77]().

## Data Flow and Architecture Integration

The simulation benchmarks validate the efficacy of the **Unified Action-and-Trajectory Framework** [README.md:49](). The data flow from environment observation to action generation is consistent across all simulation platforms.

### Simulation Data Flow Diagram
This diagram illustrates how the simulation environment interacts with the `Qwen3.5-4B` backbone and the `1.15B DiT` action decoder.

```mermaid
graph TD
    subgraph "Simulation Environment"
        ENV["Environment State (RGB + Text)"]
    end

    subgraph "Qwen-VLA Architecture"
        PROMPT["Embodiment-Aware Prompt"]
        VLB["Qwen3.5-4B Vision-Language Backbone"]
        DIT["1.15B DiT Flow-Matching Decoder"]
    end

    ENV -- "RGB Observation" --> VLB
    ENV -- "Task Instruction" --> VLB
    PROMPT -- "[Robot: GR1/WidowX/etc.]" --> VLB
    
    VLB -- "Latent Representations" --> DIT
    DIT -- "Continuous Trajectory" --> ENV
```
*Sources: [README.md:41,49,51]()*

### System Entity Mapping
The following diagram bridges the high-level benchmark concepts to the underlying model components described in the technical report.

```mermaid
graph LR
    subgraph "Natural Language Space"
        INSTR["'Pick up the apple'"]
        ROBOT_TYPE["'Robot: WidowX'"]
    end

    subgraph "Code Entity Space"
        BACKBONE["Qwen3.5-4B (Vision-Language-Backbone)"]
        DECODER["1.15B-DiT (Action-Decoder)"]
        TRAJ_SPACE["Unified-Action-and-Trajectory-Framework"]
    end

    INSTR --> BACKBONE
    ROBOT_TYPE --> BACKBONE
    BACKBONE --> DECODER
    DECODER --> TRAJ_SPACE
    
    TRAJ_SPACE -- "Simpler-WidowX" --> EVAL1["Success Rate (%)"]
    TRAJ_SPACE -- "R2R / RxR" --> EVAL2["OS / SR"]
```
*Sources: [README.md:41,49,63]()*

---

# Page: Real-World Evaluation (ALOHA Platform)

# Real-World Evaluation (ALOHA Platform)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The real-world evaluation of Qwen-VLA focuses on the **ALOHA bimanual platform**, a complex robotic setup requiring high-precision coordination and robustness to environmental shifts. Unlike specialist baselines that are fine-tuned independently for each task, Qwen-VLA is evaluated as a **unified generalist** that handles all tasks, embodiments, and modalities within a single model [README.md:81-82]().

## System Implementation and Data Flow

The ALOHA evaluation utilizes the full Qwen-VLA stack, integrating the **Qwen3.5-4B** vision-language backbone with the **1.15B DiT flow-matching action decoder** [README.md:41-42](). The system processes high-resolution RGB observations and natural language instructions to generate continuous bimanual action trajectories.

### Robot-to-Model Interface
The following diagram illustrates how the physical ALOHA platform interacts with the Qwen-VLA code entities to execute tasks.

**ALOHA Control Loop: From Observation to Bimanual Action**

```mermaid
graph TD
    subgraph "Physical_Environment"
        "ALOHA_Robot"["ALOHA Bimanual Robot"]
        "RGB_Cameras"["RGB Camera Stream"]
    end

    subgraph "Qwen-VLA_Software_Stack"
        "Observation_Input"["RGB Observation"]
        "Instruction_Input"["Natural Language Instruction"]
        "Prompt_Processor"["Embodiment-Aware Prompt Conditioning"]
        "Backbone"["Qwen3.5-4B (VLM Backbone)"]
        "Action_Head"["1.15B DiT Action Decoder"]
    end

    "ALOHA_Robot" --> "RGB_Cameras"
    "RGB_Cameras" --> "Observation_Input"
    "Instruction_Input" --> "Prompt_Processor"
    "Observation_Input" --> "Prompt_Processor"
    
    "Prompt_Processor" -- "Robot: ALOHA" --> "Backbone"
    "Backbone" -- "Latent Features" --> "Action_Head"
    "Action_Head" -- "Continuous Trajectory" --> "ALOHA_Robot"
```
**Sources:** [README.md:41-43](), [README.md:49-51]()

## In-Domain Performance

Qwen-VLA was evaluated across six complex bimanual tasks on the ALOHA platform. A critical finding is the impact of **large-scale action pretraining**. The `Qwen-VLA-aloha (w/ pretrain)` variant significantly outperforms the version trained only on task-specific demonstrations (`w/o pretrain`), demonstrating that pretraining is the primary driver of high-precision manipulation [README.md:89-90]().

| Task | GR00T N1.6 | $\pi_{0.5}$ | Qwen-VLA (w/o pretrain) | **Qwen-VLA (w/ pretrain)** |
| :--- | :---: | :---: | :---: | :---: |
| **Pick & Place** | 30.8 | 73.1 | 30.8 | **96.2** |
| **Table Cleaning** | 38.5 | 84.6 | 53.8 | **92.3** |
| **Bowl Stacking** | 53.8 | 88.5 | 61.5 | **98.7** |
| **Bowl Pick & Place** | 19.2 | 69.2 | 64.1 | **87.2** |
| **Towel Folding** | 19.2 | **80.8** | 50.0 | 65.4 |
| **Fine-grained** | 10.3 | 33.3 | 30.8 | **61.5** |
| **Average** | 28.6 | 71.6 | 48.5 | **83.6** |

**Sources:** [README.md:83-90]()

## Out-of-Distribution (OOD) Generalization

The robustness of Qwen-VLA was tested across five OOD axes to evaluate its ability to handle unseen conditions. The model's unified architecture and pretraining on heterogeneous data allow it to maintain high success rates even when environmental parameters change significantly [README.md:55-56]().

### OOD Evaluation Axes
*   **Color:** Variations in object or tool colors.
*   **Instance:** Different object instances within the same category.
*   **Position:** Unseen starting positions or target locations.
*   **Background:** Changes in the table surface or room environment.
*   **Instruction:** Paraphrased or novel natural language commands.

**OOD Success Rate Comparison**

```mermaid
graph LR
    subgraph "OOD_Axes"
        "C"["Color"]
        "I"["Instance"]
        "P"["Position"]
        "B"["Background"]
        "L"["Instruction"]
    end

    subgraph "Models"
        "GR00T"["GR00T N1.6 (Specialist)"]
        "PI"["π0.5 (Specialist)"]
        "Qwen"["Qwen-VLA (Generalist)"]
    end

    "GR00T" -- "Avg 25.4%" --> "OOD_Axes"
    "PI" -- "Avg 41.5%" --> "OOD_Axes"
    "Qwen" -- "Avg 76.9%" --> "OOD_Axes"
```

| Model | Color | Instance | Position | Background | Instruction | **Avg** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| GR00T N1.6 | 46.2 | 38.5 | 3.8 | 19.2 | 19.2 | 25.4 |
| $\pi_{0.5}$ | 57.7 | 61.5 | 19.2 | 26.9 | 42.3 | 41.5 |
| **Qwen-VLA (w/ pretrain)** | **88.5** | **76.9** | **53.8** | **80.8** | **84.6** | **76.9** |

**Sources:** [README.md:92-99]()

## Comparative Analysis: Generalist vs. Specialist

The ALOHA results highlight the superiority of the **Unified Action-and-Trajectory Framework** [README.md:49-50](). While the baselines (GR00T N1.6 and $\pi_{0.5}$) are per-task specialists, Qwen-VLA's **Embodiment-Aware Prompt Conditioning** allows it to leverage knowledge from other platforms and tasks (e.g., navigation data, WidowX manipulation) to improve performance on ALOHA [README.md:51-52]().

1.  **Synergy from Heterogeneous Data:** Pretraining on diverse robot embodiments provides a "common sense" of physics and spatial reasoning that specialists lack.
2.  **Zero-Shot Adaptation:** The model shows a significantly higher success rate in the "Instruction" OOD axis (84.6%), indicating that the vision-language backbone effectively maps novel linguistic prompts to known physical actions [README.md:99]().
3.  **Stability in Dynamic Environments:** The flow-matching action decoder enables smoother and more precise trajectories compared to discrete tokenization methods, particularly visible in the "Fine-grained" task success [README.md:41-43](), [README.md:90]().

**Sources:** [README.md:41-56](), [README.md:81-100]()

---

# Page: Supported Robot Platforms and Tasks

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

# Page: Manipulation Platforms

# Manipulation Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Qwen-VLA is a unified generalist model capable of controlling diverse robotic hardware and simulation agents [README.md:41-43](). This page details the manipulation-focused platforms supported by the model: **ALOHA**, **WidowX**, **GR1**, and the **RoboTwin** simulation environment. 

A core innovation of Qwen-VLA is **Embodiment-Aware Prompt Conditioning**, which allows a single set of model weights to interface with these distinct platforms by simply varying the text prompt [README.md:51-52]().

## Platform Overview and Task Types

Qwen-VLA handles manipulation tasks ranging from bimanual real-world coordination to single-arm simulation benchmarks.

| Platform | Type | Configuration | Key Tasks |
| :--- | :--- | :--- | :--- |
| **ALOHA** | Real-World | Bimanual | Pick & Place, Table Cleaning, Bowl Stacking, Towel Folding [README.md:85-90]() |
| **WidowX** | Sim/Real | Single-arm | Simpler-WidowX benchmark, Pick-and-Place OOD [README.md:63-76]() |
| **GR1** | Simulation | Humanoid/Arm | RoboCasa-GR1 benchmark tasks [README.md:63-66]() |
| **RoboTwin** | Simulation | Various | RoboTwin-Easy/Hard manipulation scenarios [README.md:63-66]() |

**Sources:** [README.md:41-43](), [README.md:51-52](), [README.md:63-90]()

## Embodiment-Aware Prompting Structure

The model does not use per-platform output heads. Instead, the "Natural Language Space" (the prompt) dictates the "Action Space" expected from the "Code Entity Space" (the model's action decoder).

### Logic Flow: Language to Action Space
The following diagram illustrates how the embodiment prompt bridges the instruction to the specific robot embodiment.

**Embodiment Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserInstruction["User Instruction: 'Stack the bowls'"]
        RobotPrompt["Embodiment Prompt: '[Prompt: Robot ALOHA]'"]
    end

    subgraph "Vision-Language Backbone (Qwen3.5-4B)"
        MultimodalProjector["Multimodal Projector"]
        LLMReasoning["LLM Reasoning Core"]
    end

    subgraph "Action Space (Output)"
        DiTDecoder["1.15B DiT Action Decoder"]
        ContinuousTrajectory["Continuous Action Trajectory"]
    end

    UserInstruction --> MultimodalProjector
    RobotPrompt --> LLMReasoning
    MultimodalProjector --> LLMReasoning
    LLMReasoning -- "Conditioning Latents" --> DiTDecoder
    DiTDecoder --> ContinuousTrajectory
```
**Sources:** [README.md:41-43](), [README.md:51-53]()

## Detailed Platform Specifications

### 1. ALOHA (Bimanual Real-World)
The ALOHA platform is used for high-precision bimanual tasks. Qwen-VLA is evaluated on both in-domain performance and Out-of-Distribution (OOD) robustness.
*   **Task Examples:** Fine-grained manipulation, bowl stacking, and towel folding [README.md:85-90]().
*   **Performance:** Large-scale pretraining allows Qwen-VLA to achieve an average success rate of 83.6% in-domain, significantly outperforming specialists like GR00T N1.6 (28.6%) [README.md:85-90]().

### 2. WidowX (Simpler-WidowX)
Used primarily via the Simpler-WidowX benchmark to test generalization.
*   **OOD Evaluation:** The model is evaluated on `SimplerEnv-OOD` (fine-tuned on simple tasks, tested on unseen visual/spatial tasks) and `DOMINO` (dynamic manipulation) [README.md:69-77]().
*   **Data Flow:** Observations are processed as RGB images, and the model outputs continuous control for the WidowX arm [README.md:41-42]().

### 3. GR1 (RoboCasa-GR1)
This platform focuses on humanoid-based manipulation within the RoboCasa simulation environment.
*   **Metrics:** Qwen-VLA-Instruct achieves a score of 56.7 on this benchmark [README.md:65-66]().

### 4. RoboTwin Simulation
A simulation environment for evaluating generalist capabilities across "Easy" and "Hard" task sets.
*   **Capability:** Qwen-VLA-Instruct reaches 87.2% success on RoboTwin-Hard, demonstrating the effectiveness of the unified action-and-trajectory framework [README.md:63-66]().

## System Implementation Flow

The following diagram maps the technical components involved in generating actions for a specific manipulation platform.

**Data Flow from Observation to Manipulation Action**
```mermaid
sequenceDiagram
    participant Env as Robot Environment (ALOHA/WidowX)
    participant Backbone as Qwen3.5-4B (VLM)
    participant Decoder as 1.15B DiT (Flow-Matching)
    
    Env->>Backbone: RGB Observation + "Robot [X]" Prompt
    Note over Backbone: Process via Multimodal Projector
    Backbone->>Decoder: Embodiment-Conditioned Latents
    Note over Decoder: Flow-Matching Inference
    Decoder->>Env: Continuous Action Trajectory
    Note over Env: Execute Manipulator Movement
```
**Sources:** [README.md:41-43](), [README.md:49-53]()

---

# Page: Navigation Tasks

# Navigation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Qwen-VLA extends its unified modeling capabilities beyond stationary manipulation to include complex **Vision-Language Navigation (VLN)**. By casting navigation into the same action-and-trajectory prediction space as manipulation, the model can navigate through 3D environments using natural language instructions. This page details the implementation of navigation tasks within the Qwen-VLA framework, focusing on the R2R (Room-to-Room) and RxR (Room-Across-Room) benchmarks.

## Unified Navigation Framework

In Qwen-VLA, navigation is not treated as a separate discrete pathfinding problem. Instead, it is integrated into the **Unified Action-and-Trajectory Framework** [README.md:49-51](). This allows the model to utilize the same 1.15B DiT flow-matching action decoder for both moving a robotic arm and moving a mobile agent through a house.

### Action Space Mapping
Navigation tasks are mapped into the continuous prediction space of the DiT decoder. The model processes the visual observation (RGB) and the linguistic instruction (e.g., "Walk past the kitchen and stop at the dining table") to generate a trajectory of waypoints or velocity commands [README.md:41-43]().

### Embodiment-Aware Prompting for VLN
To switch the model's reasoning from manipulation (e.g., ALOHA) to navigation (e.g., a mobile agent), the system uses **Embodiment-Aware Prompt Conditioning** [README.md:51-52](). By changing the text prompt to specify a navigation-capable embodiment, the model reinterprets its output trajectory as spatial movement rather than end-effector coordinates.

## Navigation Benchmarks

Qwen-VLA is evaluated on two primary navigation benchmarks that test its ability to follow fine-grained linguistic instructions in indoor environments.

| Benchmark | Full Name | Description |
| :--- | :--- | :--- |
| **R2R** | Room-to-Room | Standard VLN benchmark requiring the agent to follow instructions to reach a target location. |
| **RxR** | Room-Across-Room | A more complex, multilingual, and longer-path version of R2R with more detailed instructions. |

### Evaluation Metrics
The performance on these benchmarks is measured using two key metrics [README.md:63-66]():
*   **SR (Success Rate):** The percentage of episodes where the agent stops within a threshold distance (typically 3 meters) of the target location.
*   **OS (Oracle Success):** The success rate if the agent were to stop at the point along its entire trajectory that was closest to the goal. This measures the model's ability to find the correct path, even if its stopping logic is imperfect.

**Sources:**
* [README.md:41-43]()
* [README.md:49-52]()
* [README.md:63-66]()

## Implementation Logic

The following diagram illustrates how the Qwen-VLA system processes a navigation task, bridging the natural language instruction to the generated trajectory.

### Navigation Data Flow
"Instruction and Observation to Trajectory"

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction: 'Walk past the couch...'"]
        B["Embodiment Prompt: '[Robot: MobileAgent]'"]
    end

    subgraph "Vision-Language Backbone (Qwen3.5-4B)"
        C["Vision Encoder"]
        D["Multimodal Projector"]
        E["LLM Reasoning Core"]
    end

    subgraph "Action Decoder (1.15B DiT)"
        F["Flow-Matching Decoder"]
        G["Trajectory Prediction"]
    end

    A --> E
    B --> E
    IMAGE["Visual Observation (RGB)"] --> C
    C --> D
    D --> E
    E -- "Latent Features" --> F
    F --> G
    G -- "Waypoints" --> ENV["Environment (R2R/RxR)"]
```

**Sources:**
* [README.md:41-43]()
* [README.md:49-52]()

## Performance Results

Qwen-VLA demonstrates superior performance as a unified generalist compared to models that require per-benchmark adaptation.

### Comparison of Model Variants
The `Qwen-VLA-Instruct` model, which undergoes the full **Progressive Training Recipe** (including SFT and RL), significantly outperforms the `Qwen-VLA-Base` model across all navigation metrics [README.md:53-54, 63-66]().

| Model | R2R OS (%) | R2R SR (%) | RxR SR (%) |
| :--- | :---: | :---: | :---: |
| **Qwen-VLA-Base** | 61.7 | 53.8 | 55.1 |
| **Qwen-VLA-Instruct** | **69.0** | **57.5** | **59.6** |

### Key Findings
1.  **Generalization:** Training on both manipulation and navigation data simultaneously improves the robustness of the navigation agent [README.md:61-62]().
2.  **Instruction Following:** The higher SR on RxR for the Instruct version highlights the model's improved ability to parse long-form, detailed spatial instructions [README.md:66-67]().

**Sources:**
* [README.md:53-54]()
* [README.md:61-67]()

## System Entity Mapping

This diagram maps the conceptual navigation task components to the specific architectural entities defined in the Qwen-VLA repository.

### Entity Mapping: Navigation Task to Code Structure

```mermaid
graph LR
    subgraph "Input Entities"
        INST["Natural Language Instruction"]
        OBS["RGB Observation"]
        PROMPT["Embodiment-Aware Prompt"]
    end

    subgraph "Qwen-VLA Architecture"
        VLB["Qwen3.5-4B Backbone"]
        FMAD["1.15B DiT Action Decoder"]
    end

    subgraph "Task Outputs"
        TRAJ["Action-and-Trajectory Space"]
        METRIC["OS / SR Metrics"]
    end

    INST --> VLB
    OBS --> VLB
    PROMPT --> VLB
    VLB -- "Conditioning" --> FMAD
    FMAD --> TRAJ
    TRAJ --> METRIC
```

**Sources:**
* [README.md:41-43]()
* [README.md:49-51]()
* [README.md:63-66]()

---

# Page: References and Citation

# References and Citation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/demo_95m.mp4](assets/demo_95m.mp4)

</details>



This page provides the formal citation information, external links, and the full team credits for the **Qwen-VLA** project. Qwen-VLA is a unified vision-language-action generalist model designed to handle diverse robotic tasks and environments within a single architectural framework.

## Technical Report and BibTeX

The technical details of Qwen-VLA, including its progressive training recipe and unified action-and-trajectory framework, are documented in the official technical report.

### Citation Format
If you utilize Qwen-VLA in your research or find the codebase/model helpful, please cite the following work:

```bibtex
@misc{qwenvla,
      title={Qwen-VLA: Unifying Vision-Language-Action Modeling across Tasks, Environments, and Robot Embodiments}, 
      author={Qiuyue Wang and Mingsheng Li and Jian Guan and Jinhui Ye and Sicheng Xie and Yitao Liu and Junhao Chen and Zhixuan Liang and Jie Zhang and Xintong Hu and Xuhong Huang and Pei Lin and Junyang Lin and Dayiheng Liu and Shuai Bai and Jingren Zhou and Jiazhao Zhang and Haoqi Yuan and Gengze Zhou and Hang Yin and Ye Wang and Yiyang Huang and Zixing Lei and Wujian Peng and Delin Chen and Yingming Zheng and Jingyang Fan and Xianwei Zhuang and Xin Zhou and Haoyang Li and Anzhe Chen and Tong Zhang and Xuejing Liu and Yuchong Sun and Ruizhe Chen and Zhaohai Li and Chenxu Lü and Zhibo Yang and Tao Yu and Xionghui Chen},
      year={2026},
      eprint={2605.30280},
      archivePrefix={arXiv},
      primaryClass={cs.RO},
      url={https://arxiv.org/abs/2605.30280}, 
}
```
[README.md:107-117]()

**Sources:**
- [README.md:103-117]()

---

## External Resources

The following resources provide high-level summaries, visual demonstrations, and the formal scientific publication for Qwen-VLA.

| Resource | Description | Link |
| :--- | :--- | :--- |
| **Technical Report** | Full scientific paper hosted on arXiv. | [arXiv:2605.30280](https://arxiv.org/abs/2605.30280) |
| **Official Blog** | High-level overview and key insights from the Qwen Team. | [Qwen Blog](https://qwen.ai/blog?id=qwenvla) |
| **Demo Video** | Video demonstrations of Qwen-VLA across different tasks. | [Watch Demo](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen-VLA/demo.mp4) |

[README.md:14-16]()

**Sources:**
- [README.md:14-17]()
- [assets/demo_95m.mp4:1-29]()

---

## Project Context and Data Flow

The repository serves as a central hub for information regarding the Qwen-VLA model family, which includes `Qwen-VLA-Base` and `Qwen-VLA-Instruct` [README.md:65-66](). The model architecture bridges the gap between discrete natural language and continuous robotic actions.

### Data Flow: From Paper to Model
The following diagram illustrates the relationship between the technical concepts presented in the paper and the high-level system components described in the repository.

**Diagram: Conceptual Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["Natural Language Instruction"]
        RobotPrompt["Embodiment-Aware Prompt"]
    end

    subgraph "Code Entity Space"
        VLB["Qwen3.5-4B (Vision-Language Backbone)"]
        AD["1.15B DiT (Action Decoder)"]
        Framework["Unified Action-and-Trajectory Framework"]
    end

    Instruction --> VLB
    RobotPrompt --> VLB
    VLB --> Framework
    Framework --> AD
    AD --> Action["Continuous Action Trajectory"]

    style Instruction fill:none
    style RobotPrompt fill:none
    style VLB fill:none
    style AD fill:none
    style Framework fill:none
    style Action fill:none
```
[README.md:41-43]()

**Sources:**
- [README.md:41-55]()

---

## The Qwen Team

The development of Qwen-VLA is a collaborative effort by the **Qwen Team** [README.md:10]().

### Full Author List
The following individuals contributed to the research and development of the Qwen-VLA framework:

*   **Lead Authors:** Qiuyue Wang, Mingsheng Li, Jian Guan, Jinhui Ye, Sicheng Xie, Yitao Liu, Junhao Chen, Zhixuan Liang, Jie Zhang, Xintong Hu.
*   **Core Contributors:** Xuhong Huang, Pei Lin, Junyang Lin, Dayiheng Liu, Shuai Bai, Jingren Zhou, Jiazhao Zhang, Haoqi Yuan, Gengze Zhou, Hang Yin, Ye Wang, Yiyang Huang, Zixing Lei, Wujian Peng, Delin Chen, Yingming Zheng, Jingyang Fan, Xianwei Zhuang, Xin Zhou, Haoyang Li, Anzhe Chen, Tong Zhang, Xuejing Liu, Yuchong Sun, Ruizhe Chen, Zhaohai Li, Chenxu Lü, Zhibo Yang, Tao Yu, Xionghui Chen.

[README.md:110-110]()

### Institutional Relationship
The project integrates various benchmarks and platforms into a single evaluation suite, including:
*   **Manipulation:** LIBERO, RoboCasa-GR1, Simpler-WidowX, RoboTwin [README.md:63]().
*   **Navigation:** R2R (Room-to-Room), RxR (Room-Across-Room) [README.md:63]().

**Diagram: Unified Evaluation Mapping**
```mermaid
graph LR
    subgraph "Benchmarks"
        M1["LIBERO"]
        M2["RoboCasa-GR1"]
        N1["R2R/RxR"]
    end

    subgraph "Unified Model"
        QVLA["Qwen-VLA-Instruct"]
    end

    M1 --- QVLA
    M2 --- QVLA
    N1 --- QVLA

    style M1 fill:none
    style M2 fill:none
    style N1 fill:none
    style QVLA fill:none
```
[README.md:61-66]()

**Sources:**
- [README.md:10-11]()
- [README.md:63-66]()
- [README.md:110-110]()

---

# Page: Glossary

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