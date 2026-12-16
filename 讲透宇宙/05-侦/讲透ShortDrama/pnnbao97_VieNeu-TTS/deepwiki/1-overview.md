<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.vi.md
- README_PYPI.md
- src/vieneu/__init__.py
- src/vieneu/factory.py

</details>



VieNeu-TTS is an advanced on-device Vietnamese Text-to-Speech (TTS) system featuring **bilingual (Vietnamese-English) code-switching**, **instant zero-shot voice cloning**, and **emotion/non-verbal cues**. The system is designed for high-fidelity audio generation (up to 48 kHz) and supports a wide range of hardware, from CPU-only environments to high-performance GPU clusters.

The project is built around the `Vieneu` SDK factory, providing a unified interface for multiple model generations (v1, v2, and the latest v3 Turbo) and diverse inference backends including ONNX, PyTorch, LMDeploy, and GGUF.

**Sources:** [README.md:1-40](), [README_PYPI.md:1-15]()

---

## Key Capabilities

*   **Bilingual (En-Vi) Code-switching**: Powered by `sea-g2p` for high-fidelity pronunciation and seamless transitions between Vietnamese and English within a single sentence [README.md:34-35]().
*   **Zero-Shot Voice Cloning**: Clone any voice with just 3-5 seconds of reference audio across all model variants [README.md:30-31]().
*   **v3 Turbo (48 kHz)**: A brand-new architecture featuring high-fidelity 48 kHz audio, built-in stable voices via speaker tokens, and experimental emotion cues [README.md:15-24]().
*   **Emotion & Non-verbal Cues**: Support for experimental tags like `[cười]` (laugh), `[thở dài]` (sigh), and `[hắng giọng]` (throat clearing) directly in the text [README.md:19-20]().
*   **Multi-speaker Conversation**: A dedicated mode for podcast and dialogue generation with automatic character detection and batched processing [README.md:29-30]().
*   **Unified SDK**: A single `Vieneu()` factory function that handles backend selection, model loading, and inference logic [src/vieneu/factory.py:3-43]().

---

## Model Generations

VieNeu-TTS has evolved through three primary generations, each optimized for different performance and quality targets.

| Generation | Sample Rate | Core Features | Backend Targets |
| :--- | :--- | :--- | :--- |
| **v3 Turbo** | 48 kHz | Default voices, emotion cues, batched generation, torch-free CPU | ONNX (CPU), PyTorch (GPU) |
| **v2 (Standard)** | 24 kHz | 10,000+ hours data, Podcast mode, high bilingual naturalness | PyTorch, GGUF, LMDeploy |
| **v1 (Legacy)** | 24 kHz | Stable Vietnamese synthesis, baseline cloning | PyTorch |

**Sources:** [README.md:15-32](), [README_PYPI.md:70-77]()

---

## The Vieneu SDK Factory

The system utilizes a factory pattern via the `Vieneu()` function to instantiate the appropriate engine based on the desired `mode`. This allows users to switch between local CPU inference, GPU-optimized paths, and remote API calls with a single line of code.

### SDK Implementation Map

```mermaid
graph TD
    User["User Code"] -- "Vieneu(mode='...')" --> Factory["Vieneu Factory<br/>(src/vieneu/factory.py)"]
    
    subgraph "Engine Implementations"
        Factory -- "mode='v3turbo'" --> V3T["V3TurboVieNeuTTS<br/>(src/vieneu/v3turbo.py)"]
        Factory -- "mode='standard'" --> STD["VieNeuTTS<br/>(src/vieneu/standard.py)"]
        Factory -- "mode='fast'" --> FST["FastVieNeuTTS<br/>(src/vieneu/fast.py)"]
        Factory -- "mode='turbo'" --> TRB["TurboVieNeuTTS<br/>(src/vieneu/turbo.py)"]
        Factory -- "mode='remote'" --> RMT["RemoteVieNeuTTS<br/>(src/vieneu/remote.py)"]
        Factory -- "mode='xpu'" --> XPU["XPUVieNeuTTS<br/>(src/vieneu/core_xpu.py)"]
    end

    subgraph "Backends"
        V3T --> ONNX["ONNX Runtime (CPU)"]
        V3T --> PT["PyTorch (GPU)"]
        STD --> GGUF["llama-cpp-python"]
        FST --> LMD["LMDeploy (TurboMind)"]
    end
```

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/__init__.py:1-4]()

---

## Data Flow: Text to Speech

The VieNeu-TTS pipeline follows a "Speech-as-Tokens" architecture. The unified `BaseVieneuTTS` abstraction manages the flow from raw text to normalized phonemes, then to discrete speech tokens, and finally to a waveform via a neural codec.

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Text Processing"
        T1["Raw Text"] --> P1["sea-g2p / PuncNormalizer"]
        P1 --> P2["Phoneme Sequence"]
    end

    subgraph "Inference Backbone"
        P2 --> LLM["LLM Backbone<br/>(Qwen/Custom)"]
        REF["Reference Voice<br/>(3-5s Audio)"] --> ENC["Speaker Encoder / Codec"]
        ENC --> LLM
        LLM --> TOK["Speech Tokens"]
    end

    subgraph "Audio Synthesis"
        TOK --> DEC["Neural Codec Decoder<br/>(NeuCodec / MOSS-Audio)"]
        DEC --> WAVE["48kHz/24kHz Waveform"]
    end

    style T1 fill:none
    style WAVE fill:none
```

**Sources:** [README.md:15-24](), [README_PYPI.md:8-14](), [src/vieneu/factory.py:3-12]()

---

## Next Steps

To dive deeper into specific areas of the VieNeu-TTS ecosystem, refer to the following pages:

*   **Getting Started**: Installation via `uv`, platform-specific setup (eSpeak NG), and first steps with the Gradio UI or SDK.
*   **Core Architecture**: Deep dive into the `BaseVieneuTTS` class, the text processing pipeline, and the neural codec layer.
*   **Backend Engines**: Detailed technical specifications for the v3 Turbo, Fast (LMDeploy), and Standard (GGUF) engines.
*   **Deployment**: Instructions for Docker-based production deployments and environment configuration.
*   **Voice Cloning and Preset Voices**: How to use the zero-shot cloning system and manage the preset voice library.

---

