<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 5 Moshi Inference System · fetched 2026-11-26 -->

# Moshi Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/__init__.py](src/liquid_audio/moshi/__init__.py)
- [src/liquid_audio/moshi/models/__init__.py](src/liquid_audio/moshi/models/__init__.py)
- [src/liquid_audio/moshi/modules/__init__.py](src/liquid_audio/moshi/modules/__init__.py)

</details>



The Moshi Inference System provides the core infrastructure for running Kyutai audio generation models in a client-server architecture. This system handles real-time audio streaming, WebSocket communication, conditioning mechanisms, and model serving capabilities. The codebase is adapted from Audiocraft and specialized for speech-to-speech interaction scenarios.

This page covers the foundational Moshi inference components and architecture. For specific client implementations, see [Moshi Client Architecture](#5.1). For utility functions and terminal interfaces, see [Client Utilities and Terminal Output](#5.2). For advanced conditioning capabilities, see [Conditioning Framework](#5.3).

## System Overview

The Moshi inference system operates as a modular framework built around several key architectural components:

**Moshi Package Structure**
```mermaid
graph TB
    subgraph "moshi Package Structure"
        INIT["__init__.py"]
        COND["conditioners/"]
        MODELS["models/"]
        MODULES["modules/"]
        QUANT["quantization/"]
        UTILS["utils/"]
    end
    
    subgraph "Core Components"
        INIT --> COND
        INIT --> MODELS  
        INIT --> MODULES
        INIT --> QUANT
        INIT --> UTILS
    end
    
    subgraph "moshi.models Entities"
        MIMI["MimiModel"]
        LM["LMModel"]
        LOADERS["loaders.py"]
    end

    MODELS --> MIMI
    MODELS --> LM
    MODELS --> LOADERS

    subgraph "moshi.modules Entities"
        CONV["StreamingConv1d"]
        SEANET["SEANetEncoder/Decoder"]
        TRANS["StreamingTransformer"]
    end

    MODULES --> CONV
    MODULES --> SEANET
    MODULES --> TRANS
```

Sources: [src/liquid_audio/moshi/__init__.py:1-20](), [src/liquid_audio/moshi/models/__init__.py:1-15](), [src/liquid_audio/moshi/modules/__init__.py:1-24]()

## Core Architecture Components

The Moshi system implements a real-time audio processing pipeline. The high-level architecture is divided into the compression system (Mimi) and the language modeling system (Moshi LM).

### Compression and Quantization
Moshi utilizes the `MimiModel` for audio compression, which relies on a SEANet-based architecture. This system converts raw audio into discrete tokens using Residual Vector Quantization (RVQ).
- For details on the compression architecture, see [Moshi Models and Quantization](#5.4).
- For details on the underlying SEANet and streaming convolution layers, see [Moshi Neural Modules](#5.5).

### Language Modeling and Generation
The `LMModel` and `LMGen` classes manage the autoregressive generation of audio and text tokens. These models are typically initialized using the loader utilities in `moshi.models.loaders`.
- For details on the LM architecture and generation logic, see [Moshi Models and Quantization](#5.4).

### Conditioning Framework
The system includes a sophisticated conditioning framework to guide the generation process based on various inputs (e.g., text, metadata).
- For details on the conditioning implementation, see [Conditioning Framework](#5.3).

## Neural Building Blocks

The `moshi.modules` package contains the fundamental layers used to build the Moshi architecture, designed specifically for streaming inference.

| Module Class | File Path | Purpose |
|--------------|-----------|---------|
| `StreamingConv1d` | [src/liquid_audio/moshi/modules/conv.py:16]() | 1D Convolution with state management for causal streaming |
| `SEANetEncoder` | [src/liquid_audio/moshi/modules/seanet.py:22]() | Multi-scale encoder for audio compression |
| `StreamingTransformer` | [src/liquid_audio/moshi/modules/transformer.py:23]() | Transformer architecture optimized for step-by-step token generation |

**Moshi Neural Component Relationship**
```mermaid
graph TD
    subgraph "moshi.modules Architecture"
        SC["StreamingConv1d"]
        SCT["StreamingConvTranspose1d"]
        ST["StreamingTransformer"]
    end

    subgraph "moshi.models Composition"
        MIMI_MODEL["MimiModel"]
        LM_MODEL["LMModel"]
    end

    SC --> MIMI_MODEL
    SCT --> MIMI_MODEL
    ST --> LM_MODEL

    subgraph "Data Flow"
        AUDIO["Raw Audio"]
        TOKENS["Discrete Tokens"]
        GEN["Generated Audio"]
    end

    AUDIO --> MIMI_MODEL
    MIMI_MODEL --> TOKENS
    TOKENS --> LM_MODEL
    LM_MODEL --> GEN
```

Sources: [src/liquid_audio/moshi/modules/__init__.py:13-24](), [src/liquid_audio/moshi/models/__init__.py:9-15]()

## Child Pages Documentation

The Moshi system is further detailed in the following sub-pages:

*   **[Moshi Client Architecture](#5.1)**: Documents the WebSocket client implementations for connecting to Moshi servers, including CLI and Gradio variants.
*   **[Client Utilities and Terminal Output](#5.2)**: Explains the utility functions for terminal output, logging, and client-side operations.
*   **[Conditioning Framework](#5.3)**: Advanced documentation of the conditioning system for managing and applying conditions during generation.
*   **[Moshi Models and Quantization](#5.4)**: Documents the Moshi compression models (`MimiModel`), language models, TTS models, and the residual vector quantization system used for audio tokenization.
*   **[Moshi Neural Modules](#5.5)**: Documents the low-level neural building blocks used in Moshi: SEANet encoder/decoder, streaming convolutions, RoPE, LoRA, gating, and resampling modules.

Sources: [src/liquid_audio/moshi/__init__.py:1-20]()

---

