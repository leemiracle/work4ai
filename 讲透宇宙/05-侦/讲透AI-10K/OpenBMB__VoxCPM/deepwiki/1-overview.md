<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [src/voxcpm/__init__.py](src/voxcpm/__init__.py)

</details>



VoxCPM is a **tokenizer-free** Text-to-Speech (TTS) system that directly generates continuous speech representations via an end-to-end **diffusion autoregressive architecture**. By bypassing discrete tokenization, it achieves highly natural, expressive synthesis and studio-quality output. [README.md:37-39]()

The latest iteration, **VoxCPM2**, scales the architecture to **2 billion parameters**, trained on over 2 million hours of multilingual data. It introduces advanced features like natural language **Voice Design**, **Controllable Voice Cloning**, and native **48kHz** audio output. [README.md:39-40]()

## Key Features

*   🌍 **30-Language Support**: Direct synthesis for 30 global languages and 9 Chinese dialects without requiring explicit language tags. [README.md:43-43](), [README.md:52-56]()
*   🎨 **Voice Design**: Create novel voices using natural language descriptions (e.g., gender, age, tone) directly in the text prompt. [README.md:44-44](), [README.md:143-155]()
*   🎛️ **Controllable Cloning**: Clone a voice from a short reference clip while adjusting emotion, pace, or style via text instructions. [README.md:45-45](), [README.md:157-176]()
*   🎙️ **Ultimate Cloning**: Seamlessly continue a reference audio clip, preserving every vocal nuance, timbre, and rhythm. [README.md:46-46](), [README.md:178-190]()
*   🔊 **48kHz High-Fidelity**: Native studio-quality output via an asymmetric `AudioVAEV2` design that includes built-in super-resolution. [README.md:47-47]()
*   ⚡ **High Performance**: Real-time streaming with an RTF as low as ~0.3 on consumer GPUs (RTX 4090), and ~0.13 when using optimized serving backends. [README.md:49-49]()

**Sources**: [README.md:37-56]()

## System Architecture

VoxCPM2 utilizes a sophisticated four-stage pipeline that bridges the gap between natural language processing and high-fidelity audio synthesis.

### High-Level Component Interaction

This diagram illustrates how user-facing classes interact with the underlying neural network entities defined in the codebase.

```mermaid
graph TB
    subgraph "Interface Layer"
        VoxCPM["VoxCPM Class<br/>src/voxcpm/core.py"]
    end

    subgraph "Orchestration Layer"
        VoxCPM2Model["VoxCPM2Model<br/>src/voxcpm/model/voxcpm2.py"]
        VoxCPMModel["VoxCPMModel (v1/1.5)<br/>src/voxcpm/model/voxcpm.py"]
    end

    subgraph "Neural Backbone (Code Entities)"
        MiniCPM["MiniCPMModel<br/>src/voxcpm/modules/minicpm.py"]
        AudioVAE["AudioVAEV2<br/>src/voxcpm/model/audio_vae.py"]
        LocDiT["VoxCPMLocDiTV2<br/>src/voxcpm/modules/locdit.py"]
        LocEnc["VoxCPMLocEnc<br/>src/voxcpm/modules/locenc.py"]
    end

    subgraph "Support Utilities"
        Normalizer["TextNormalizer<br/>src/voxcpm/utils/text_normalize.py"]
        Denoiser["ZipEnhancer<br/>src/voxcpm/zipenhancer.py"]
    end

    VoxCPM -->|Init/Load| VoxCPM2Model
    VoxCPM -->|normalize| Normalizer
    VoxCPM -->|denoise| Denoiser
    
    VoxCPM2Model -->|base_lm| MiniCPM
    VoxCPM2Model -->|diffusion_model| LocDiT
    VoxCPM2Model -->|local_encoder| LocEnc
    VoxCPM2Model -->|vae| AudioVAE
```

**Sources**: [src/voxcpm/core.py:100-130](), [src/voxcpm/__init__.py:1-5](), [README.md:99-116]()

### Data Flow Pipeline (Text to 48kHz Audio)

The flow of data through the system involves transforming text and optional reference audio into high-resolution waveforms.

```mermaid
flowchart LR
    subgraph "Input"
        T["Input Text<br/>(with style tags)"]
        R["Ref Audio<br/>(16kHz)"]
    end

    subgraph "Encoding"
        TN["TextNormalizer.normalize"]
        VAE_E["AudioVAEV2.encode"]
        LE["VoxCPMLocEnc"]
    end

    subgraph "Inference Engine"
        LM["MiniCPMModel<br/>(base_lm)"]
        DIT["VoxCPMLocDiTV2<br/>(diffusion_model)"]
    end

    subgraph "Synthesis"
        VAE_D["AudioVAEV2.decode<br/>(Super-resolution)"]
        OUT["48kHz Audio"]
    end

    T --> TN --> LM
    R --> VAE_E --> LE --> LM
    LM --> DIT
    DIT --> VAE_D --> OUT
```

**Sources**: [README.md:37-49](), [README.md:180-190](), [src/voxcpm/core.py:199-205]()

## Core Components

### 1. Language Model Backbone
VoxCPM uses a **MiniCPM-4** architecture as its foundation. In `VoxCPM2Model`, this acts as the `base_lm` that processes text and prompt audio features to generate a latent semantic representation. It utilizes Grouped-Query Attention (GQA) and LongRoPE for extended context handling. [README.md:39-39]()

### 2. Audio VAE (V2)
The `AudioVAEV2` class implements an asymmetric encoder-decoder. While the encoder processes 16kHz audio (typically for reference prompts), the decoder is designed to output 48kHz audio directly. This eliminates the need for a separate vocoder or upsampler. [README.md:47-47]()

### 3. Local Diffusion Transformer (LocDiT)
The `VoxCPMLocDiTV2` module performs Conditional Flow Matching (CFM) to generate continuous audio latents. It is "local" because it operates on patches of the audio representation, allowing for efficient, high-quality generation controlled by the LM's hidden states. [README.md:37-37]()

### 4. Text Processing & Enhancement
*   **`TextNormalizer`**: Handles multilingual text cleaning and Chinese dialect normalization. [README.md:43-43]()
*   **`ZipEnhancer`**: An optional denoiser integrated via the `VoxCPM` class (when `load_denoiser=True`) to clean noisy reference audio before cloning. [README.md:105-105]()

## Comparison of Model Versions

| Feature | VoxCPM-0.5B | VoxCPM1.5 | VoxCPM2 (Latest) |
| :--- | :--- | :--- | :--- |
| **Parameters** | 0.5B | 0.5B | 2.0B |
| **Sample Rate** | 16kHz | 16kHz | 48kHz |
| **Languages** | 2 (ZH, EN) | 2 (ZH, EN) | 30 |
| **Voice Design** | No | No | Yes |
| **Cloning** | Ultimate | Ultimate | Controllable + Ultimate |
| **Architecture** | v1 | v1.5 (SFT/LoRA) | v2 (Tokenizer-free) |

**Sources**: [README.md:39-40](), [README.md:59-62]()

## Getting Started
To begin using VoxCPM, refer to the following pages:
*   [Installation](Installation) — Environment setup and dependencies.
*   [Quick Start Guide](Quick-Start-Guide) — Basic synthesis and cloning examples.
*   [Python API](Python-API) — Detailed documentation of the `VoxCPM` class and its methods.

---

