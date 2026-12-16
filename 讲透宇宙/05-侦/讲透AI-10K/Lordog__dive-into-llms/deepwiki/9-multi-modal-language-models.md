<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 9 Multi-modal Language Models · fetched 2026-11-19 -->

# Multi-modal Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documents/chapter8/README.md](documents/chapter8/README.md)
- [documents/chapter8/mllms.ipynb](documents/chapter8/mllms.ipynb)

</details>



This document provides an overview of multi-modal language models (MLLMs), focusing on their architectures, capabilities, and implementation. It covers the NExT-GPT system, a unified framework that enables any-to-any modality conversions across text, images, videos, and audio.

## Purpose and Scope

MLLMs extend the capabilities of text-only large language models by incorporating additional modalities such as images, videos, and audio. This document covers:

1. Types and architectures of multi-modal language models.
2. Technical frameworks used in implementing MLLMs.
3. The NExT-GPT system implementation, training, and inference.
4. Practical aspects of building and deploying MLLMs.

For detailed technical breakdowns, see the child pages:
- [NExT-GPT Architecture](#9.1) — Details on the Encoder-LLM-Decoder framework and specific model components.
- [Three-Stage Training Process](#9.2) — Documentation of alignment stages and configuration files.

## Types of Multi-modal Language Models

MLLMs are built upon the foundation of text-based LLMs, using them as central processing units while adding external modules for non-textual modalities [documents/chapter8/README.md:25-27](). This design choice stems from the consensus that language serves as the hub for multi-modal intelligence, with current LLMs demonstrating strong semantic understanding through scaling laws and emergent phenomena [documents/chapter8/README.md:25-26]().

### Classification of MLLMs

MLLMs can be categorized based on their supported modalities and functional capabilities:

| Category | Examples | Characteristics |
|----------|----------|-----------------|
| Vision-Language Models | GPT-4V, LLaVA, Gemini | Support text and image modalities |
| Audio-Language Models | AudioGPT, Qwen-Audio | Support text and audio processing |
| Video-Language Models | VideoChat, Video-LLaMA | Support text and video understanding |
| Unified MLLMs | NExT-GPT, Emu | Support multiple modalities with unified interfaces |

Sources: [documents/chapter8/README.md:22-29]()

## MLLM Architectures

There are two primary architecture patterns for building multi-modal language models:

### Architecture 1: LLM as Task Scheduler

In this architecture, the LLM acts as a discrete scheduler or controller that receives text signals and issues text commands to downstream modules [documents/chapter8/README.md:46-47](). All message passing happens through pure text commands output by the LLM, with no direct interaction between different functional modules.

```mermaid
flowchart TD
    subgraph "LLM_as_Task_Scheduler"
        A["User Input (Multi-modal)"] --> B["Perception Modules"]
        B --> C["Text Description"]
        C --> D["LLM Controller"]
        D --> E["Text Commands"]
        E --> F["Generation Modules"]
        F --> G["Multi-modal Output"]
    end
```

Sources: [documents/chapter8/README.md:43-49]()

### Architecture 2: LLM as Joint Part of System (Encoder-LLM-Decoder)

This architecture uses an encoder-LLM-decoder framework where the LLM directly perceives multi-modal information and makes responses within an integrated system [documents/chapter8/README.md:53-54](). The LLM serves as a critical joint part of the system, receiving multi-modal information directly and delegating instructions to decoders/generators more seamlessly [documents/chapter8/README.md:54-55]().

```mermaid
flowchart LR
    subgraph "Encoder-LLM-Decoder_Framework"
        A["Multi-modal Input"] --> B["Encoder Modules"]
        B --> C["Projected Representations"]
        C --> D["LLM Core"]
        D --> E["Projection Layers"]
        E --> F["Decoder Modules"]
        F --> G["Multi-modal Output"]
    end
```

Sources: [documents/chapter8/README.md:51-57]()

## NExT-GPT: A Unified "Any-to-Any Modality" MLLM

NExT-GPT is a pioneering implementation of a generalist multi-modal language model that supports any-to-any modality conversions [documents/chapter8/README.md:67-69](). It follows the encoder-LLM-decoder architecture and integrates multiple pretrained components to handle different modalities.

### System Architecture Overview

NExT-GPT unifies various specialized models through a central LLM. For a deep dive into the specific layers and signal tokens, see [NExT-GPT Architecture](#9.1).

```mermaid
flowchart TD
    subgraph "NExT-GPT_System_Components"
        Input["Input (T/I/V/A)"] --> IB["ImageBind Encoder"]
        IB --> LLM["Vicuna LLM (modeling_llama.py)"]
        LLM --> OutProj["Output Projection (layers.py)"]
        OutProj --> SD["custom_sd.py (Image)"]
        OutProj --> AD["custom_ad.py (Audio)"]
        OutProj --> VD["custom_vd.py (Video)"]
    end
```

Sources: [documents/chapter8/README.md:125-133](), [documents/chapter8/README.md:192-205]()

### Code Entity Mapping

The following diagram bridges the high-level system components to the specific files in the codebase.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Main["anyToImageVideoAudio.py"]
        Data["datast/concat_dataset.py"]
        Train["train.py"]
        Config["config/base.yaml"]
    end

    subgraph "Natural_Language_Space"
        Logic["Model Orchestration"]
        Loader["Multi-modal Data Loading"]
        Process["Training Pipeline"]
        Hparams["Hyperparameters"]
    end

    Main --- Logic
    Data --- Loader
    Train --- Process
    Config --- Hparams
```

Sources: [documents/chapter8/README.md:106-143]()

### Three-Stage Training Process Overview

NExT-GPT employs a novel three-stage training approach to align different modalities. For detailed configuration parameters and script usage, see [Three-Stage Training Process](#9.2).

1.  **Stage 1: Encoder-side Alignment** - Focuses on `stage_1.yaml` and `stage_1.json` to align input modalities to the LLM [documents/chapter8/README.md:108,112]().
2.  **Stage 2: Decoder-side Alignment** - Uses `stage_2.yaml` to align LLM output to diffusion generators [documents/chapter8/README.md:109,113]().
3.  **Stage 3: Instruction Tuning** - Final end-to-end tuning using `stage_3.yaml` and instruction datasets [documents/chapter8/README.md:110,114]().

### Data and Inference

The system requires diverse datasets including `T-X_pair_data` (text-modality pairs) and `IT_data` (instruction tuning data) [documents/chapter8/README.md:89-104](). Inference is facilitated via `inference.py` and a Gradio-based demonstration in `demo_app.py` [documents/chapter8/README.md:141-142]().

Sources: [documents/chapter8/README.md:86-143]()

---

