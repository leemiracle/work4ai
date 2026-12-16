<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 9 API Reference · fetched 2026-11-19 -->

# API Reference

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
- [uv.lock](uv.lock)

</details>



This document provides an overview of the three main API surfaces in ACE-Step 1.5: the Python handler classes, the REST API server, and the Gradio API routes. For detailed method signatures and endpoint specifications, see the child pages:

- **[AceStepHandler API](#9.1)** — DiT model operations and audio generation
- **[LLMHandler API](#9.2)** — Language model operations and code generation  
- **[REST API Endpoints](#9.3)** — HTTP API specifications
- **[Data Structures & Models](#9.4)** — Pydantic models and configuration classes

For information about using these APIs in practice, see [Tutorials & Best Practices](#10) and [Common Patterns & Examples](#10.4).

---

## API Architecture Overview

ACE-Step 1.5 exposes three API layers that share common handler implementations:

### System Component Relationship
Title: ACE-Step 1.5 API Layer Architecture
```mermaid
graph TB
    subgraph "API Surfaces"
        CLI["acestep CLI<br/>Gradio UI"]
        API["acestep-api CLI<br/>FastAPI Server"]
        GRADIO_API["Gradio with --enable-api<br/>Hybrid Mode"]
        PYTHON["Direct Python Import<br/>Handler Classes"]
    end
    
    subgraph "Handler Layer"
        DIT_H["AceStepHandler<br/>acestep/handler.py"]
        LLM_H["LLMHandler<br/>acestep/llm_inference.py"]
        DATASET_H["DatasetHandler<br/>acestep/dataset_handler.py"]
    end
    
    subgraph "HTTP API Implementations"
        FASTAPI["api_server.py<br/>Async job queue"]
        GRADIO_ROUTES["gradio_ui/api_routes.py<br/>Direct sync execution"]
    end
    
    subgraph "Core Models"
        DIT_MODEL["DiT Model<br/>Diffusion Transformer"]
        LM_MODEL["LM Model<br/>5Hz Language Model"]
        VAE_MODEL["VAE<br/>Audio Encoder/Decoder"]
        TEXT_ENC["Text Encoder<br/>Qwen3-Embedding"]
    end
    
    CLI --> DIT_H
    CLI --> LLM_H
    CLI --> DATASET_H
    
    API --> FASTAPI
    FASTAPI --> DIT_H
    FASTAPI --> LLM_H
    
    GRADIO_API --> CLI
    GRADIO_API --> GRADIO_ROUTES
    GRADIO_ROUTES --> DIT_H
    GRADIO_ROUTES --> LLM_H
    
    PYTHON --> DIT_H
    PYTHON --> LLM_H
    PYTHON --> DATASET_H
    
    DIT_H --> DIT_MODEL
    DIT_H --> VAE_MODEL
    DIT_H --> TEXT_ENC
    
    LLM_H --> LM_MODEL
```
**Sources:** [acestep/api_server.py:1-114](), [acestep/handler.py:62-100](), [acestep/acestep_v15_pipeline.py:104-127](), [acestep/llm_inference.py:48-82]()

### Entry Points

| Entry Point | Command | Purpose | API Surface |
|------------|---------|---------|-------------|
| Gradio UI | `python -m acestep.acestep_v15_pipeline` | Interactive web interface | Python handlers via UI events |
| REST API | `python -m acestep.api_server` | Production HTTP API | FastAPI endpoints → handlers |
| Gradio + API | `acestep --enable-api` | Hybrid mode | Both UI and HTTP endpoints |
| Python Import | `from acestep.handler import AceStepHandler` | Direct programmatic use | Handler classes directly |

**Sources:** [acestep/acestep_v15_pipeline.py:144-182](), [acestep/api_server.py:1-14]()

---

## Python Handler APIs

The core functionality is encapsulated in handler classes that use a mixin-based architecture for modularity [acestep/handler.py:62-100]().

### AceStepHandler

Main class for DiT model operations. It inherits from over 30 mixins to handle initialization, audio encoding/decoding, diffusion inference, and LoRA management [acestep/handler.py:62-100](). The class orchestrates complex flows such as `generate_music`, which handles VRAM pre-flight checks [acestep/core/generation/handler/generate_music.py:105-179]() and progress estimation [acestep/core/generation/handler/generate_music_execute.py:18-56]().

Title: AceStepHandler Internal Logic Flow
```mermaid
graph LR
    subgraph "AceStepHandler"
        INIT["InitServiceMixin.initialize_service"]
        ENCODE["VaeEncodeMixin.vae_encode"]
        DECODE["VaeDecodeMixin.vae_decode"]
        INFER["DiffusionMixin.diffusion_step"]
        LORA["LoraManagerMixin.load_lora"]
        GEN_MUSIC["GenerateMusicMixin.generate_music"]
        SERVICE_GEN["ServiceGenerateMixin.service_generate"]
    end
    
    subgraph "Key Operations"
        PROCESS_AUDIO["IoAudioMixin.load_audio"]
        BUILD_INPUTS["ConditioningTextMixin.get_text_embedding"]
    end
    
    subgraph "Models"
        MODEL["self.model<br/>DiT weights"]
        VAE["self.vae<br/>Audio VAE"]
        TEXT_ENC["self.text_encoder<br/>Qwen3"]
    end
    
    INIT --> MODEL
    INIT --> VAE
    INIT --> TEXT_ENC
    
    ENCODE --> VAE
    DECODE --> VAE
    INFER --> MODEL
    LORA --> MODEL
    
    GEN_MUSIC --> SERVICE_GEN
    SERVICE_GEN --> INFER
    SERVICE_GEN --> DECODE
    SERVICE_GEN --> PROCESS_AUDIO
    SERVICE_GEN --> BUILD_INPUTS
```

**Key Responsibilities:**
- **Model Orchestration**: Manages the high-level `service_generate` pipeline [acestep/core/generation/handler/service_generate.py:21-68]().
- **Audio I/O**: Handles encoding/decoding via VAE and post-processing like normalization [acestep/inference.py:124-125]().
- **Diffusion Execution**: Manages diffusion steps, including advanced features like Differential Correction in Wavelet domain (DCW) [acestep/inference.py:145-148]() and Repaint waveform splicing [acestep/core/generation/handler/generate_music.py:15-17]().
- **Hardware Management**: Automatic batch size reduction based on VRAM availability [acestep/core/generation/handler/generate_music_request.py:72-72]() and support for Apple Silicon via MLX [acestep/handler.py:165-176]().

**See [AceStepHandler API](#9.1) for detailed method documentation.**

**Sources:** [acestep/handler.py:62-176](), [acestep/core/generation/handler/generate_music.py:51-179](), [acestep/core/generation/handler/service_generate.py:13-85](), [acestep/inference.py:124-125](), [acestep/core/generation/handler/generate_music_execute.py:18-56](), [acestep/core/generation/handler/generate_music_request.py:72-72]()

### LLMHandler

Main class for 5Hz Language Model operations. Handles initialization, constrained decoding, and two-phase generation (CoT + codes) [acestep/llm_inference.py:48-52]().

Title: LLMHandler Generation Pipeline
```mermaid
graph LR
    subgraph "LLMHandler"
        INIT_LLM["LLMHandler.initialize"]
        GEN["generate_with_stop_condition"]
        CONSTRAINED["_setup_constrained_processor"]
    end
    
    subgraph "Backend Support"
        VLLM["_initialize_5hz_lm_vllm<br/>nano-vllm backend"]
        PT["_load_pytorch_model<br/>PyTorch backend"]
        MLX["_load_mlx_model<br/>Apple Silicon"]
    end
    
    subgraph "Generation Phases"
        COT["Phase 1: CoT<br/>Metadata reasoning"]
        CODES["Phase 2: Codes<br/>Audio code synthesis"]
    end
    
    subgraph "Components"
        LLM_MODEL["self.llm<br/>LM Weights"]
        TOKENIZER["self.llm_tokenizer<br/>AutoTokenizer"]
        PROC["MetadataConstrainedLogitsProcessor"]
    end
    
    INIT_LLM --> VLLM
    INIT_LLM --> PT
    INIT_LLM --> MLX
    
    GEN --> COT
    COT --> CODES
    
    COT --> PROC
    CODES --> PROC
```

**Key Responsibilities:**
- **Multi-backend Support**: Initialization via vLLM (nano-vllm), PyTorch, or MLX [acestep/llm_inference.py:56-82]().
- **Compatibility Guards**: Pre-flight checks for Python version compatibility with vLLM on Linux [acestep/llm_inference.py:36-45]().
- **Constrained Decoding**: Uses `MetadataConstrainedLogitsProcessor` to ensure valid music metadata generation [acestep/llm_inference.py:73-74]().
- **Two-phase Reasoning**: Implements Chain-of-Thought reasoning, separating metadata planning from audio code generation [acestep/llm_inference.py:51-51]().

**See [LLMHandler API](#9.2) for detailed method documentation.**

**Sources:** [acestep/llm_inference.py:48-158](), [acestep/llm_inference.py:36-45]()

---

## REST API Server

The FastAPI server (`acestep/api_server.py`) provides HTTP endpoints for programmatic access with an asynchronous job queuing system [acestep/api_server.py:1-14]().

### API Server Architecture

Title: REST API Job Lifecycle
```mermaid
graph TB
    subgraph "HTTP Endpoints"
        RELEASE["POST /release_task"]
        QUERY["POST /query_result"]
        SAMPLE["POST /create_random_sample"]
        FORMAT["POST /format_input"]
    end
    
    subgraph "Job Management"
        QUEUE["asyncio.Queue<br/>job_queue"]
        STORE["_JobStore<br/>In-memory state"]
        WORKER["_queue_worker<br/>Background task"]
    end
    
    subgraph "Processing"
        RUN_JOB["run_one_job_runtime"]
        BLOCKING_GEN["run_blocking_generate"]
    end
    
    subgraph "Core Handlers"
        DIT_H["AceStepHandler"]
        LLM_H["LLMHandler"]
    end
    
    RELEASE --> QUEUE
    QUEUE --> WORKER
    WORKER --> RUN_JOB
    
    RUN_JOB --> BLOCKING_GEN
    BLOCKING_GEN --> DIT_H
    BLOCKING_GEN --> LLM_H
    
    QUERY --> STORE
```

**Key Features:**
- **Async Job Queue**: Handles concurrent requests by queuing tasks [acestep/api_server.py:188-195]().
- **Result Caching**: Stores generated audio and metadata for up to 7 days [acestep/api_server.py:109-110]().
- **Multi-Model Routing**: Can select between multiple loaded DiT checkpoints [acestep/api_server.py:44-44]().
- **Authentication**: Supports API Key verification via headers or request bodies [acestep/api_server.py:61-65]().

**Important:** The server uses an in-memory queue and should be run with `workers=1` to ensure consistency [acestep/api_server.py:13-14]().

**See [REST API Endpoints](#9.3) for endpoint specifications and schemas.**

**Sources:** [acestep/api_server.py:1-114](), [acestep/api_server.py:188-204]()

---

## Request/Response Patterns

### Standard Response Wrapper

All API endpoints wrap their output in a standard JSON structure:

```json
{
    "data": { ... },
    "code": 200,
    "error": null,
    "timestamp": 1715846400000,
    "extra": null
}
```
**Sources:** [acestep/api_server.py:120-128]()

### Core Data Structures

The inference pipeline relies on several high-level dataclasses to manage parameters:

| Dataclass | Purpose | File Reference |
|-----------|---------|----------------|
| `GenerationParams` | Comprehensive configuration for music generation (task type, lyrics, metadata, DiT settings) | [acestep/inference.py:56-109]() |
| `GenerationConfig` | Runtime settings like batch size and audio format | [acestep/inference.py:180-198]() |
| `GenerationResult` | Encapsulates output audio paths and generation metadata | [acestep/inference.py:201-218]() |

**See [Data Structures & Models](#9.4) for complete specifications.**

**Sources:** [acestep/inference.py:56-109](), [acestep/inference.py:180-198](), [acestep/inference.py:201-218]()

---

## Performance & Optimization

### GPU Memory Management
The API supports automatic offloading to CPU for hardware with limited VRAM [acestep/handler.py:134-135](). The system also implements a `_vram_preflight_check` to ensure sufficient headroom for diffusion activations before execution [acestep/core/generation/handler/generate_music.py:105-179]().

### Hardware Acceleration
- **CUDA/XPU**: Optimized via `nano-vllm` for the LM and Triton/FlashAttention for the DiT.
- **Apple Silicon (MLX)**: Native MLX implementations for both DiT and VAE are available for macOS users [acestep/handler.py:165-176]().
- **Platform-Specific Backends**: The `LLMHandler` automatically selects the best backend (vLLM, PT, or MLX) based on hardware [acestep/llm_inference.py:61-61]().

**Sources:** [acestep/handler.py:134-176](), [acestep/core/generation/handler/generate_music.py:105-179](), [acestep/llm_inference.py:56-82]()

---

For detailed method signatures and usage examples, proceed to the child pages:
- **[AceStepHandler API](#9.1)**
- **[LLMHandler API](#9.2)**
- **[REST API Endpoints](#9.3)**
- **[Data Structures & Models](#9.4)**

---

