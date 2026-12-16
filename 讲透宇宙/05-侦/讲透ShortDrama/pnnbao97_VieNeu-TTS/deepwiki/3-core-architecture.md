<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/__init__.py
- src/vieneu/base.py
- src/vieneu/factory.py

</details>



This page describes the internal architecture of VieNeu-TTS, centered around the `Vieneu` factory pattern and the `BaseVieneuTTS` abstraction. It details the speech-as-tokens pipeline and how multiple backends (v3 Turbo, Standard, Fast, Remote, XPU) integrate into a unified interface.

---

## Overview

VieNeu-TTS implements a **two-stage neural TTS architecture** that treats speech as a sequence of discrete tokens, similar to how Large Language Models (LLMs) treat text. The system follows a modular design where a high-level factory function instantiates specialized engine classes based on the desired performance profile and hardware target.

### Unified Factory Pattern
The entry point for the SDK is the `Vieneu()` factory function [src/vieneu/factory.py:3-43](). It routes requests to specific implementations based on the `mode` parameter:
*   **v3turbo** (Default): High-fidelity 48 kHz generation with ONNX/PyTorch support.
*   **standard**: GGUF-based CPU inference or standard PyTorch v2.
*   **fast**: GPU-optimized inference via LMDeploy.
*   **remote**: Client-side interface for API-based generation.
*   **xpu**: Specialized backend for Intel Arc GPUs.

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/__init__.py:1-4]()

---

## The Speech-as-Tokens Pipeline

The system converts natural language into audio through a multi-stage pipeline where text and audio are unified into a single token space.

### Pipeline Data Flow

```mermaid
graph LR
    subgraph "Text Space"
        RawText["Raw Text"]
        Norm["PuncNormalizer<br/>sea-g2p"]
        Phonemes["Phonemes<br/>eSpeak / Dict"]
    end
    
    subgraph "Voice Space"
        RefAudio["Ref Audio"]
        Encoder["Codec Encoder<br/>NeuCodec / MOSS"]
        RefCodes["Ref Speech Tokens"]
    end
    
    subgraph "LLM Backbone"
        Prompt["_format_prompt()"]
        Backbone["LLM Engine<br/>Qwen / Llama / ONNX"]
        GenTokens["Generated Speech Tokens"]
    end
    
    subgraph "Audio Space"
        Decoder["Codec Decoder<br/>NeuCodecOnnx / DistillNeuCodec"]
        Waveform["Waveform<br/>24kHz / 48kHz"]
    end
    
    RawText --> Norm
    Norm --> Phonemes
    RefAudio --> Encoder
    Encoder --> RefCodes
    
    Phonemes --> Prompt
    RefCodes --> Prompt
    Prompt --> Backbone
    Backbone --> GenTokens
    GenTokens --> Decoder
    Decoder --> Waveform
```

**Figure 1: Conceptual Pipeline from Text to Waveform**

1.  **Text Processing**: Raw text is normalized and converted to phonemes using `PuncNormalizer` and `sea-g2p` [src/vieneu/base.py:9-57](). For details, see [Text Processing Pipeline](#3.2).
2.  **Voice Conditioning**: Reference audio is converted into "Ref Speech Tokens" (also called `ref_codes`) using a neural codec encoder.
3.  **Backbone Inference**: An LLM backbone (the "Backbone Model") predicts the next sequence of speech tokens conditioned on the phonemes and reference codes.
4.  **Audio Synthesis**: A neural codec decoder (e.g., `NeuCodecOnnx`) converts the discrete tokens back into a continuous audio waveform [src/vieneu/base.py:67-115](). For details, see [Audio Codecs](#3.4).

**Sources:** [src/vieneu/base.py:36-65](), [src/vieneu/base.py:67-115]()

---

## Core Abstractions

The architecture relies on `BaseVieneuTTS` to provide a consistent interface across vastly different backends, from local ONNX runtimes to remote API servers.

### Class Hierarchy and Code Entities

```mermaid
classDiagram
    class BaseVieneuTTS {
        <<abstract>>
        +sample_rate: int
        +hop_length: int
        +_load_codec(repo, device)
        +_resolve_ref_voice(voice, ref_audio)
        +_format_prompt(phonemes, ref_codes)
        +infer(text, voice)*
        +infer_stream(text, voice)*
    }

    class V3TurboVieNeuTTS {
        +OnnxV3LiteEngine engine
        +_v3_turbo_engine
    }

    class VieNeuTTS {
        +Llama gguf_model
        +AutoModel torch_model
    }

    class FastVieNeuTTS {
        +TurbomindEngine engine
        +_warmup_model()
    }

    BaseVieneuTTS <|-- V3TurboVieNeuTTS
    BaseVieneuTTS <|-- VieNeuTTS
    BaseVieneuTTS <|-- FastVieNeuTTS
    BaseVieneuTTS <|-- RemoteVieNeuTTS
    BaseVieneuTTS <|-- XPUVieNeuTTS

    BaseVieneuTTS ..> NeuCodecOnnx : uses
    BaseVieneuTTS ..> PuncNormalizer : uses
    BaseVieneuTTS ..> PerthImplicitWatermarker : optional
```

**Figure 2: Association of System Names with Code Entities**

### Key Base Features
*   **Codec Loading Strategy**: `BaseVieneuTTS` implements a universal `_load_codec` method that automatically selects between `NeuCodecOnnx` (for CPU/lightweight) and PyTorch-based `NeuCodec` or `DistillNeuCodec` [src/vieneu/base.py:67-115]().
*   **Streaming Configuration**: The base class defines constants like `streaming_frames_per_chunk` and `hop_length` that govern how audio is yielded in real-time scenarios [src/vieneu/base.py:45-52]().
*   **Watermarking**: Built-in support for `PerthImplicitWatermarker` allows for invisible audio watermarking during the synthesis process [src/vieneu/base.py:61-62](), [src/vieneu/base.py:118-126]().
*   **Voice Management**: A unified `_load_voices` method handles voice discovery from local `voices.json` files or remote HuggingFace repositories [src/vieneu/base.py:127-157]().

**Sources:** [src/vieneu/base.py:36-157]()

---

## Sub-System Navigation

The architecture is further detailed in the following child pages:

*   **[BaseVieneuTTS and the Inference Pipeline](#3.1)**: Deep dive into the abstract base class, prompt construction, voice resolution, and the logic behind streaming chunks.
*   **[Text Processing Pipeline](#3.2)**: Detailed breakdown of Vietnamese normalization, phonemization via `sea-g2p`, and emotion token preservation.
*   **[Model Variants and the Factory](#3.3)**: Comprehensive matrix of available models (v2 vs v3 Turbo), quantization levels (GGUF Q4/Q8), and backend selection logic.
*   **[Audio Codecs](#3.4)**: Documentation of the neural codec layer, including ONNX int8 decoders, Triton JIT acceleration, and 48 kHz MOSS-Audio support.

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/base.py:36-157]()

---

