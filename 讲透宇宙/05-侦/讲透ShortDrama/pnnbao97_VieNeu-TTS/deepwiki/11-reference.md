<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 11 Reference · fetched 2026-11-12 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- pyproject.toml
- src/vieneu/base.py

</details>



This section provides comprehensive technical reference documentation for developers working with VieNeu-TTS. It serves as a detailed specification of the system's APIs, configuration schemas, text processing rules, and dependencies.

**Purpose:** This page introduces the reference documentation structure and high-level relationships between components. For detailed API specifications, see [API Reference](#11.1). For configuration file formats, see [Configuration Schema](#11.2). For dependency specifications, see [Dependencies](#11.3).

## Overview

The VieNeu-TTS reference documentation covers three primary areas:

| Reference Area | Code Location | Purpose |
|----------------|---------------|---------|
| **API Reference** | [src/vieneu/factory.py](), [src/vieneu/base.py]() | Class interfaces, methods, parameters, and return types. |
| **Configuration Schema** | [src/vieneu/assets/voices.json](), [pyproject.toml]() | Voice presets, speaker tokens, and dependency groups. |
| **Dependencies** | [pyproject.toml](), [uv.lock]() | External libraries, platform-specific wheels, and optional extras. |

## Reference Documentation Structure

The following diagram shows how reference documentation maps to code entities in the repository:

```mermaid
graph TB
    subgraph "API Reference [11.1]"
        VieneuFactory["Vieneu() factory<br/>src/vieneu/factory.py"]
        BaseVieneu["BaseVieneuTTS class<br/>src/vieneu/base.py"]
        V3TurboAPI["V3TurboVieNeuTTS class<br/>src/vieneu/_v3_turbo_engine/"]
        StandardAPI["VieNeuTTS class<br/>src/vieneu/standard.py"]
        FastAPI["FastVieNeuTTS class<br/>src/vieneu/fast.py"]
    end
    
    subgraph "Configuration Schema [11.2]"
        VoicesJSON["voices.json / voices_v3_turbo.json"]
        EnvVar[".env.example"]
        LoraConfig["lora_config.py"]
    end
    
    subgraph "Dependencies [11.3]"
        PyProject["pyproject.toml"]
        UVLock["uv.lock"]
        CoreDeps["sea-g2p, onnxruntime, soxr"]
        GPUDeps["torch, torchaudio, lmdeploy"]
        Watermark["perth (optional)"]
    end
    
    VieneuFactory --> BaseVieneu
    BaseVieneu --> V3TurboAPI
    BaseVieneu --> StandardAPI
    
    VoicesJSON --> V3TurboAPI
    VoicesJSON --> StandardAPI
    
    PyProject --> CoreDeps
    PyProject --> GPUDeps
    PyProject --> UVLock
```

**Sources:** [src/vieneu/factory.py:1-10](), [src/vieneu/base.py:36-40](), [pyproject.toml:69-104](), [src/vieneu/assets/voices.json]()

## Core Classes and Methods

The primary public API is accessed via the `Vieneu()` factory, which returns a specialized engine based on the `mode` parameter. All engines inherit from `BaseVieneuTTS`.

```mermaid
graph TB
    subgraph "Factory Pattern"
        Vieneu["Vieneu(mode, **kwargs)"]
    end
    
    subgraph "Engine Implementations"
        V3Turbo["V3TurboVieNeuTTS<br/>(Default / ONNX)"]
        Standard["VieNeuTTS<br/>(GGUF / PyTorch)"]
        Fast["FastVieNeuTTS<br/>(LMDeploy GPU)"]
        Remote["RemoteVieNeuTTS<br/>(API Client)"]
    end
    
    subgraph "Common Methods (BaseVieneuTTS)"
        BInit["_load_codec()"]
        BResolve["_resolve_ref_voice()"]
        BWatermark["_init_watermarker()"]
        BVoices["_load_voices()"]
    end
    
    Vieneu --> V3Turbo
    Vieneu --> Standard
    Vieneu --> Fast
    Vieneu --> Remote
    
    V3Turbo -- inherits --> BInit
    Standard -- inherits --> BInit
```

**Sources:** [src/vieneu/factory.py:15-80](), [src/vieneu/base.py:36-126]()

### Engine Selection Matrix

The following table maps use cases to the appropriate engine mode. For details, see [API Reference](#11.1).

| Mode | Engine Class | Target Hardware | Notes |
|------|--------------|-----------------|-------|
| `v3turbo` | `V3TurboVieNeuTTS` | CPU (ONNX) / GPU | Default. Best speed/quality balance. 48kHz. |
| `standard` | `VieNeuTTS` | CPU (GGUF) / GPU | Legacy v2 support. Supports LoRA. |
| `fast` | `FastVieNeuTTS` | NVIDIA GPU | LMDeploy optimized. Best for high throughput. |
| `remote` | `RemoteVieNeuTTS` | Any | Connects to a `vieneu-serve` instance. |
| `xpu` | `XPUVieNeuTTS` | Intel Arc GPU | Specifically for Intel hardware via `torch.xpu`. |

**Sources:** [src/vieneu/factory.py:28-76](), [pyproject.toml:66-80]()

## Configuration Reference Structure

VieNeu-TTS uses a multi-layered configuration system. For details, see [Configuration Schema](#11.2).

*   **Voice Presets:** `voices.json` (Standard) and `voices_v3_turbo.json` (V3) define available voices, their regional accents, and speaker tokens [src/vieneu/base.py:127-146]().
*   **Runtime Environment:** `.env` manages sensitive paths like `PHONEMIZER_ESPEAK_LIBRARY` and `HF_HOME`.
*   **Dependency Groups:** `pyproject.toml` defines `core` (torch-free ONNX), `[gpu]` (PyTorch/LMDeploy), and `dev` groups [pyproject.toml:90-116]().

## Dependency Management

The project uses `uv` for deterministic dependency resolution. The core installation is deliberately "torch-free" to support lightweight CPU inference via ONNX Runtime.

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **Core (Minimal)** | `sea-g2p`, `onnxruntime`, `soxr`, `tokenizers` | Text normalization, CPU inference, resampling. |
| **GPU Extra** | `torch`, `torchaudio`, `lmdeploy`, `triton` | GPU acceleration and high-performance backends. |
| **Watermarking** | `perth` | Optional implicit audio watermarking. |
| **Platform Specific** | `llama-cpp-metal` (macOS), `triton-windows` | Optimized kernels for specific OS/Hardware. |

For a complete breakdown of version requirements and platform wheels, see [Dependencies](#11.3).

**Sources:** [pyproject.toml:69-104](), [src/vieneu/base.py:15-34](), [src/vieneu/base.py:118-126]()

## Quick Reference: Finding Specific Information

| Question | Reference Section | Code Location |
|----------|-------------------|---------------|
| How do I initialize the SDK? | [API Reference](#11.1) | [src/vieneu/factory.py]() |
| Where are speaker tokens defined? | [Configuration Schema](#11.2) | [src/vieneu/assets/voices_v3_turbo.json]() |
| How do I install GPU support? | [Dependencies](#11.3) | [pyproject.toml:93-104]() |
| What are the streaming constants? | [API Reference](#11.1) | [src/vieneu/base.py:43-52]() |
| How does the codec load? | [API Reference](#11.1) | [src/vieneu/base.py:67-115]() |

**Sources:** [src/vieneu/factory.py](), [src/vieneu/base.py](), [pyproject.toml]()

---

