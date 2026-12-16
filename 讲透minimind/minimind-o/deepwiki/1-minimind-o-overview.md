<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-o · page 1 MiniMind-O Overview · fetched 2026-11-26 -->

# MiniMind-O Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/architecture.jpg](images/architecture.jpg)
- [images/logo.png](images/logo.png)
- [images/omni_io_flow.png](images/omni_io_flow.png)

</details>



MiniMind-O is an end-to-end "Omni" multimodal model designed to listen, see, think, and speak within a single unified framework [README_en.md:53-55](). Unlike cascaded systems that chain separate ASR (Automatic Speech Recognition), LLM (Large Language Model), and TTS (Text-to-Speech) modules, MiniMind-O connects speech and text directly at the hidden-state level [README_en.md:57-59]().

The project emphasizes extreme efficiency and accessibility, featuring a core "Thinker" backbone of approximately 0.1B parameters [README_en.md:31-31](). This allows for training on consumer-grade GPUs (e.g., a single RTX 3090) and real-time inference on CPUs [README_en.md:31-33]().

## Key Capabilities

*   **Multimodal Input**: Jointly handles text, audio (via `SenseVoice-Small`), and images (via `SigLIP2`) [README_en.md:30-30](), [README_en.md:94-94]().
*   **Dual-Path Output**: Generates text and streaming speech (24 kHz) simultaneously using a Thinker-Talker architecture [README_en.md:92-93]().
*   **Real-Time Interaction**: Supports barge-in (interruption) and near-duplex communication via Voice Activity Detection (VAD) [README_en.md:33-33](), [README_en.md:59-59]().
*   **Voice Cloning**: Capable of zero-shot voice cloning from arbitrary reference audio using `CAMPPlus` speaker embeddings [README_en.md:72-73](), [README_en.md:137-138]().
*   **Efficient Training**: Provides a `mini` dataset that allows running the full training pipeline in approximately 2 hours on a single GPU [README_en.md:37-37]().

## High-Level System Architecture

The MiniMind-O architecture is divided into a "Thinker" path for reasoning and text generation, and a "Talker" path for speech synthesis. These paths are bridged by shared hidden states, ensuring that the generated speech is semantically aligned with the model's "thoughts."

### Logical Component Relationship
This diagram illustrates how external encoders feed into the MiniMind core and how the dual outputs are generated.

```mermaid
graph TD
    subgraph "Input Space"
        A["Audio Signal"] --> SV["SenseVoiceSmall (Encoder)"]
        I["Image Signal"] --> SL["SigLIP2 (Encoder)"]
        T["Text Tokens"]
    end

    subgraph "MiniMind-O Core"
        SV --> AP["MMAudioProjector"]
        SL --> VP["MMVisionProjector"]
        AP --> MM["Thinker (MiniMindModel)"]
        VP --> MM
        T --> MM
        
        MM --> BL["Bridge Layer"]
        BL --> TH["Thinker Head (Text)"]
        BL --> TK["Talker Path (Audio)"]
    end

    subgraph "Output Space"
        TH --> OT["Text Output"]
        TK --> TM["Mimi (Codec)"]
        TM --> OA["24kHz Streaming Audio"]
    end
```
**Sources:** [README_en.md:61-62](), [README_en.md:92-95]()

## Code Entity Map: From Signals to Objects

The following diagram maps the conceptual multimodal flow to the specific classes and modules defined in the codebase.

```mermaid
graph LR
    subgraph "Encoders & Projectors"
        SVE["SenseVoiceSmall"] -- "features" --> MAP["MMAudioProjector"]
        SLE["SigLIP2"] -- "features" --> MVP["MMVisionProjector"]
    end

    subgraph "Backbone (model_omni.py)"
        MAP & MVP --> MMO["MiniMindOmni"]
        MMO -- "hidden_states" --> BRL["Bridge Layer (Layer N-1)"]
    end

    subgraph "Heads"
        BRL -- "Causal LM" --> LMH["lm_head (Text)"]
        BRL -- "Talker Branch" --> TALK["TalkerModule"]
        TALK --> ATH["TalkerHead (MTP)"]
    end

    subgraph "Decoding"
        ATH -- "Mimi Codes" --> MIMI["Mimi Model"]
    end
```
**Sources:** [README_en.md:69-70](), [README_en.md:92-95]()

## Subsystem Overviews

### 1. Training Pipeline
MiniMind-O uses a Supervised Fine-Tuning (SFT) approach covering three main data types: Text-to-Audio (T2A), Image-to-Text (I2T), and Audio-to-Audio (A2A) [README_en.md:70-70](). The training is orchestrated via `train_sft_omni.py` and supports Distributed Data Parallel (DDP) [README_en.md:70-71]().
*   For details, see [Training Pipeline](#3).

### 2. Architecture & Models
The system is built upon the `MiniMind` language model, extending it with `MiniMindOmni` to handle multimodal projectors and the `TalkerModule` for speech [README_en.md:69-70](). It utilizes the `Mimi` codec for efficient audio representation via 8-layer codebooks [README_en.md:93-94]().
*   For details, see [Core Architecture](#2).

### 3. Inference & Tooling
Inference can be performed via a CLI evaluator (`eval_omni.py`) or interactive WebUIs [README_en.md:73-74](). The system includes a "Phone Mode" for natural voice interaction and supports real-time streaming [README_en.md:33-33]().
*   For details, see [Inference and Evaluation](#4).

## Getting Started & Conventions
To begin working with the repository, users must set up the environment using `requirements.txt` and download the necessary pre-trained encoders and weights into the `model/` and `out/` directories [README_en.md:118-158](). The project is licensed under the Apache-2.0 license [README_en.md:12-12]() and adheres to the Contributor Covenant Code of Conduct.

*   For environment setup, see [Getting Started](#1.1).
*   For directory layout and contribution rules, see [Project Structure and Conventions](#1.2).

---
**Sources:**
* [README_en.md:30-158]()
* [README.md:30-158]()

---

