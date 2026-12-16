<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 4 Backend Engines · fetched 2026-11-12 -->

# Backend Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/base.py
- src/vieneu/factory.py

</details>



VieNeu-TTS implements a multi-backend architecture to support a wide range of hardware targets—from high-end NVIDIA GPUs to resource-constrained CPUs and Intel Arc accelerators. The system uses a factory pattern via the `Vieneu()` function to instantiate the appropriate engine based on performance requirements and available hardware.

For implementation details of specific engines, see the child pages: [v3 Turbo Engine (Default)](#4.1), [Standard Engine (v2, GGUF/PyTorch)](#4.2), [Fast Engine (LMDeploy GPU)](#4.3), [Turbo Engine (v2 Turbo, GGUF/LMDeploy)](#4.4), [Remote Engine and Server](#4.5), and [XPU Engine (Intel Arc GPU)](#4.6).

## Engine Selection Matrix

The following table summarizes the five primary backend implementations and their intended use cases:

| Mode | Class | Hardware | Primary Optimization | Output |
| :--- | :--- | :--- | :--- | :--- |
| `v3turbo` | `V3TurboVieNeuTTS` | CPU / GPU | ONNX Runtime / CUDA Graphs | 48 kHz |
| `standard`| `VieNeuTTS` | CPU / GPU | GGUF / `torch.compile` | 24 kHz |
| `fast` | `FastVieNeuTTS` | NVIDIA GPU | LMDeploy / TurboMind | 24 kHz |
| `turbo` | `TurboVieNeuTTS` | CPU / GPU | v2 Turbo + llama.cpp | 24 kHz |
| `xpu` | `XPUVieNeuTTS` | Intel GPU | `torch.xpu` / IPEX | 24 kHz |
| `remote` | `RemoteVieNeuTTS` | Network | OpenAI-compatible API | Varies |

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/base.py:42-45]()

## Backend Architecture Overview

The backend system is built upon the `BaseVieneuTTS` abstract base class, which provides unified logic for voice management, codec loading, and text normalization.

```mermaid
graph TD
    subgraph "Factory Layer"
        Factory["Vieneu(mode, **kwargs)"]
    end

    subgraph "Inference Engines"
        V3T["V3TurboVieNeuTTS<br/>(v3turbo)"]
        Std["VieNeuTTS<br/>(standard)"]
        Fast["FastVieNeuTTS<br/>(fast)"]
        Remote["RemoteVieNeuTTS<br/>(remote)"]
        XPU["XPUVieNeuTTS<br/>(xpu)"]
    end

    subgraph "Shared Components"
        Base["BaseVieneuTTS<br/>src/vieneu/base.py"]
        Normalizer["PuncNormalizer<br/>vieneu_utils/phonemize_text.py"]
        CodecLoader["_load_codec()<br/>Universal Loader"]
    end

    Factory -->|"match mode"| V3T
    Factory -->|"match mode"| Std
    Factory -->|"match mode"| Fast
    Factory -->|"match mode"| Remote
    Factory -->|"match mode"| XPU

    V3T --|> Base
    Std --|> Base
    Fast --|> Base
    Remote --|> Base
    XPU --|> Base

    Base --> Normalizer
    Base --> CodecLoader
```

**Sources:** [src/vieneu/factory.py:18-42](), [src/vieneu/base.py:36-67]()

## Core Backend Logic

### The Vieneu Factory
The `Vieneu` function acts as the primary entry point for the SDK. It dynamically imports and returns the requested engine implementation. The default mode is `v3turbo`, which provides the best balance of quality (48 kHz) and compatibility (torch-free CPU support).

**Sources:** [src/vieneu/factory.py:3-17]()

### Codec Loading Strategy
All engines (except `v3turbo` which uses its own 48 kHz codec) utilize the universal `_load_codec` method in `BaseVieneuTTS`. This method handles:
- **ONNX Fallback**: Automatically selects `NeuCodecOnnx` for CPU-only environments.
- **PyTorch/GPU**: Loads `NeuCodec` or `DistillNeuCodec` for accelerated decoding.
- **Device Management**: Ensures the codec is moved to the correct hardware (CUDA, MPS, or XPU).

**Sources:** [src/vieneu/base.py:67-115]()

### Inference Pipeline
The backend engines translate high-level requests into audio through a structured pipeline:
1. **Text Normalization**: Cleaning and chunking text via `sea-g2p`.
2. **Voice Resolution**: Loading preset speaker codes or encoding custom reference audio.
3. **LLM Backbone Inference**: Generating speech tokens (GGUF, PyTorch, or LMDeploy).
4. **Codec Decoding**: Converting tokens into a raw waveform.
5. **Post-processing**: Optional watermarking via `PerthImplicitWatermarker`.

```mermaid
graph LR
    subgraph "Data Space"
        InputText["Raw Text"]
        RefAudio["Reference Audio"]
    end

    subgraph "Logic Space (Code Entities)"
        Norm["PuncNormalizer<br/>_format_prompt()"]
        Enc["_load_ref_mono()<br/>encode_reference()"]
        LLM["backbone.infer()<br/>(llama-cpp / turbomind)"]
        Dec["codec.decode()<br/>(NeuCodec / ONNX)"]
    end

    subgraph "Output Space"
        Wave["WAV Waveform"]
    end

    InputText --> Norm
    RefAudio --> Enc
    Norm --> LLM
    Enc --> LLM
    LLM --> Dec
    Dec --> Wave
```

**Sources:** [src/vieneu/base.py:57-62](), [src/vieneu/base.py:15-34](), [src/vieneu/base.py:118-126]()

## Engine Summaries

### v3 Turbo (Default)
The flagship engine for VieNeu-TTS v3. It supports 48 kHz audio and features a dual-path implementation: `OnnxV3LiteEngine` for torch-free CPU usage and `VieNeuTTSv3Turbo` for high-performance GPU inference.
For details, see [v3 Turbo Engine (Default)](#4.1).

### Standard Engine
The v2 implementation using GGUF for CPU quantization or standard PyTorch weights. It supports LoRA adapters via PEFT and is the primary choice for users running on Apple Silicon (MPS) or standard Linux/Windows CPU setups.
For details, see [Standard Engine (v2, GGUF/PyTorch)](#4.2).

### Fast Engine (LMDeploy)
The highest performance GPU backend. It utilizes the LMDeploy `TurbomindEngine` for extreme throughput, supporting features like prefix caching, KV quantization, and Triton-accelerated codec kernels.
For details, see [Fast Engine (LMDeploy GPU)](#4.3).

### Remote Engine
A lightweight client that connects to a `vieneu-serve` instance. It follows the OpenAI Chat Completions API format, allowing for distributed TTS where the heavy lifting is done on a remote server.
For details, see [Remote Engine and Server](#4.5).

### XPU Engine
Specialized backend for Intel Arc and Data Center GPUs. It utilizes the `intel_extension_for_pytorch` to enable bfloat16 inference on Intel hardware.
For details, see [XPU Engine (Intel Arc GPU)](#4.6).

**Sources:** [src/vieneu/factory.py:18-42](), [src/vieneu/base.py:42-53]()

---

