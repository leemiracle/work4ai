<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/models/base/modeling_acestep_v15_base.py](acestep/models/base/modeling_acestep_v15_base.py)
- [acestep/models/sft/modeling_acestep_v15_base.py](acestep/models/sft/modeling_acestep_v15_base.py)
- [acestep/models/turbo/modeling_acestep_v15_turbo.py](acestep/models/turbo/modeling_acestep_v15_turbo.py)
- [acestep/models/xl_base/modeling_acestep_v15_xl_base.py](acestep/models/xl_base/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py](acestep/models/xl_sft/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py](acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of ACE-Step 1.5's core architecture, explaining the main components, their relationships, and the design principles that govern the system. It covers the handler classes, model management, and orchestration flow at a structural level.

For detailed information about specific subsystems, see:
- Hybrid LM+DiT design and two-phase generation: [Hybrid LM+DiT Design](#3.1)
- AceStepHandler - DiT Operations: [AceStepHandler - DiT Operations](#3.2)
- LLMHandler - Language Model: [LLMHandler - Language Model](#3.3)
- Generation Pipeline: [Generation Pipeline](#3.4)
- Inference Backends: [Inference Backends](#3.5)
- Service Initialization: [Service Initialization](#3.6)

---

## System Overview

ACE-Step 1.5 implements a hybrid architecture that combines a Language Model (LM) and a Diffusion Transformer (DiT) for music generation. The system is organized into three primary layers:

1.  **Handler Layer**: Business logic orchestration (`AceStepHandler`, `LLMHandler`)
2.  **Inference Layer**: High-level generation APIs (`inference.py`)
3.  **Model Layer**: Neural network components (DiT, VAE, Text Encoder, LM)

### Component Relationship Diagram

The following diagram bridges the high-level system names with the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["cli.py / Gradio UI / api_server.py"]
    end
    
    subgraph "Inference Layer (acestep/inference.py)"
        InferenceAPI["generate_music()<br/>understand_music()<br/>create_sample()"]
    end
    
    subgraph "Handler Layer"
        AceStepHandler["AceStepHandler<br/>(acestep/handler.py)<br/>DiT Orchestration"]
        LLMHandler["LLMHandler<br/>(acestep/llm_inference.py)<br/>LM Operations"]
    end
    
    subgraph "Model Layer"
        DiT["DiT Decoder<br/>(acestep/models/base/modeling_acestep_v15_base.py)"]
        VAE["VAE Oobleck<br/>(acestep/audio_utils.py)"]
        TextEnc["Text Encoder<br/>(Qwen3-Embedding)"]
        LM["5Hz Language Model<br/>(CoT Reasoning)"]
    end
    
    subgraph "Initialization"
        InitService["initialize_service<br/>(acestep/core/generation/handler/init_service.py)"]
    end
    
    CLI --> InferenceAPI
    InferenceAPI --> AceStepHandler
    InferenceAPI --> LLMHandler
    
    AceStepHandler --> DiT
    AceStepHandler --> VAE
    AceStepHandler --> TextEnc
    
    LLMHandler --> LM
    
    InitService --> AceStepHandler
    InitService --> LLMHandler
```

**Architecture: Layered Component Structure**

Sources: [acestep/handler.py:1-176](), [acestep/llm_inference.py:48-155](), [acestep/inference.py:4-24](), [acestep/models/base/modeling_acestep_v15_base.py:1-56]()

---

## Core Components

### AceStepHandler

`AceStepHandler` is the central business logic handler for DiT-based music generation. It is implemented using a mixin architecture where each mixin provides a focused set of capabilities.

**Key Responsibilities:**
*   DiT model management and inference orchestration [acestep/handler.py:63-68]()
*   VAE encoding/decoding for audio ↔ latents [acestep/handler.py:93-96]()
*   Text conditioning and prompt preparation [acestep/handler.py:72-75]()
*   LoRA adapter management [acestep/handler.py:80]()
*   Memory and device management [acestep/handler.py:81]()
*   MLX acceleration support for macOS [acestep/handler.py:165-176]()

**Mixin Architecture Overview:**

The handler uses 38+ mixins to separate concerns. Major categories include:

| Category | Key Mixins | Purpose |
| :--- | :--- | :--- |
| **Generation** | `GenerateMusicMixin`, `ServiceGenerateMixin` | Orchestrate music generation workflow |
| **Diffusion** | `DiffusionMixin` | Implement diffusion sampling loop |
| **Conditioning** | `ConditioningTextMixin`, `ConditioningMaskMixin` | Prepare conditioning inputs |
| **VAE** | `VaeEncodeMixin`, `VaeDecodeMixin` | Audio ↔ latent conversion |
| **LoRA** | `LoraManagerMixin` | Adapter loading and management |
| **Acceleration** | `MlxDitInitMixin`, `MlxVaeInitMixin` | Apple Silicon (MPS) acceleration |

Sources: [acestep/handler.py:62-100](), [acestep/core/generation/handler/generate_music.py:51-56](), [acestep/core/generation/handler/service_generate_execute.py:10-11]()

---

### LLMHandler

`LLMHandler` manages the 5Hz Language Model for Chain-of-Thought (CoT) reasoning and audio code generation. It abstracts the underlying inference backend (vLLM, PyTorch, or MLX) from the rest of the system.

**Key Responsibilities:**
*   LM initialization and backend selection [acestep/llm_inference.py:56-89]()
*   Chain-of-Thought reasoning via `STOP_REASONING_TAG` [acestep/llm_inference.py:51]()
*   Constrained decoding with FSM validation [acestep/llm_inference.py:73-74]()
*   Memory management and accelerator cache clearing [acestep/llm_inference.py:91-123]()

**Backend Selection Logic:**

```mermaid
graph TB
    LLMHandler["LLMHandler<br/>(acestep/llm_inference.py)"]
    
    BackendSelection{Backend Selection<br/>resolve_lm_backend()}
    
    NanoVLLM["nano-vllm<br/>(KV cache + CUDA graphs)<br/>NVIDIA GPUs"]
    PyTorchBackend["PyTorch (pt)<br/>(AutoModelForCausalLM)<br/>Generic/Fallback"]
    MLXBackend["MLX Backend<br/>(mlx-lm)<br/>Apple Silicon"]
    
    LLMHandler --> BackendSelection
    BackendSelection -->|"CUDA + vLLM available"| NanoVLLM
    BackendSelection -->|"Generic Hardware"| PyTorchBackend
    BackendSelection -->|"macOS (MPS)"| MLXBackend
    
    ConstrainedProcessor["MetadataConstrainedLogitsProcessor<br/>(acestep/constrained_logits_processor.py)"]
    
    LLMHandler --> ConstrainedProcessor
```

Sources: [acestep/llm_inference.py:125-155](), [acestep/gpu_config.py:130-143](), [acestep/acestep_v15_pipeline.py:130-141]()

---

### Inference API

The `inference.py` module provides the primary high-level API for music generation, designed for third-party integration. It defines the `GenerationParams` dataclass which encapsulates all user-controllable settings.

**API Components:**

*   **`GenerationParams`**: Dataclass for all inputs including task types (`text2music`, `cover`, `repaint`, etc.), metadata (BPM, keyscale), and diffusion settings [acestep/inference.py:55-153]().
*   **`generate_music()`**: The main entry point that coordinates the LM and DiT phases, handling task resolution and batch orchestration [acestep/inference.py:317-634]().
*   **`AudioSaver`**: Utility class for saving audio results with metadata and normalization [acestep/audio_utils.py:23]().

Sources: [acestep/inference.py:55-153](), [acestep/inference.py:317-634]()

---

## Component Interaction

The two handler classes interact through a delegation pattern managed by the inference layer. The handlers themselves remain decoupled.

```mermaid
sequenceDiagram
    participant API as inference.generate_music()
    participant LLM as LLMHandler
    participant DiT_H as AceStepHandler
    participant Model as DiT/VAE Models
    
    API->>LLM: generate_with_stop_condition()
    Note over LLM: Phase 1: CoT + Audio Codes
    LLM-->>API: metadata, audio_codes
    
    API->>DiT_H: generate_music()
    Note over DiT_H: Phase 2: Diffusion Synthesis
    DiT_H->>Model: _execute_service_generate_diffusion()
    Model-->>DiT_H: latents
    DiT_H->>Model: vae_decode()
    Model-->>DiT_H: waveform
    DiT_H-->>API: audio tensors
```

**Interaction Flow**

Sources: [acestep/inference.py:394-634](), [acestep/core/generation/handler/service_generate_execute.py:146-161]()

---

## Memory Management Strategy

The system implements adaptive configuration based on detected hardware capabilities via `gpu_config.py`.

*   **VRAM Pre-flight Check**: Verification of available VRAM before starting diffusion to prevent OOM [acestep/core/generation/handler/generate_music.py:105-179]().
*   **Adaptive Batching**: Dynamic reduction of batch size based on available VRAM and requested audio duration [acestep/acestep_v15_pipeline.py:178-179]().
*   **CPU Offloading**: Automatic offloading of DiT or LM components to system RAM when VRAM is constrained [acestep/acestep_v15_pipeline.py:159-163]().
*   **Quantization Support**: Native tracking of quantization states including `int8_weight_only` and `fp8_weight_only` [acestep/handler.py:152-154]().

Sources: [acestep/gpu_config.py:149-182](), [acestep/acestep_v15_pipeline.py:159-163](), [acestep/core/generation/handler/generate_music.py:105-179]()

---

## Design Principles

### Mixin-Based Composition
`AceStepHandler` uses a mixin architecture to prevent "God Class" bloat. Each mixin (e.g., `DiffusionMixin`, `LoraManagerMixin`) handles a single, specific responsibility. This allows for easier testing and maintenance of discrete features like MLX acceleration or LoRA management. [acestep/handler.py:62-100]()

### Two-Phase Synthesis
The system separates semantic planning (Language Model) from acoustic synthesis (Diffusion Transformer). This "Chain-of-Thought" approach allows the model to "think" about music metadata and semantic codes before generating the actual audio waveform. [acestep/inference.py:99-109]()

### Hardware-Aware Optimization
The architecture dynamically adjusts its behavior (backend selection, offloading, chunking) based on the detected platform, providing specialized paths for NVIDIA (vLLM), Apple Silicon (MLX), and CPU/Generic (PyTorch). [acestep/acestep_v15_pipeline.py:149-182]()

Sources: [acestep/handler.py:62-100](), [acestep/inference.py:99-109](), [acestep/acestep_v15_pipeline.py:149-182]()

---

