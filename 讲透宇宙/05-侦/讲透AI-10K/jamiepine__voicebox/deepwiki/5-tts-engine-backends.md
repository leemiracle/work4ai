<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 5 TTS Engine Backends · fetched 2026-11-19 -->

# TTS Engine Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app.py](backend/app.py)
- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/cache.py](backend/utils/cache.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)

</details>



Voicebox features a modular, multi-engine architecture that allows it to support a diverse range of Text-to-Speech (TTS) models, from lightweight CPU-friendly engines to large-scale generative speech models. The system is designed to be "local-first," ensuring that all synthesis occurs on the user's hardware.

## Architecture Overview

The backend is structured around a declarative model registry and a standardized protocol. This allows the frontend to dynamically query available engines and their capabilities (such as language support or instruction following) without hardcoding engine-specific logic in the route handlers [backend/backends/__init__.py:1-6]().

### The TTSBackend Protocol

Every engine must implement the `TTSBackend` protocol. This ensures a consistent interface for the `run_generation` service regardless of the underlying model's library (e.g., Transformers, MLX, or custom implementations).

| Method | Description |
| :--- | :--- |
| `load_model(model_size)` | Handles lazy-loading of weights and moving to the target device [backend/backends/__init__.py:71-73](). |
| `create_voice_prompt(...)` | Encodes reference audio into a format the model can ingest for cloning [backend/backends/__init__.py:75-87](). |
| `combine_voice_prompts(...)` | Concatenates multiple reference audio samples and transcripts [backend/backends/__init__.py:89-100](). |
| `generate(...)` | The primary entry point for synthesizing speech from text [backend/backends/__init__.py:102-116](). |
| `unload_model()` | Frees VRAM/RAM by deleting model instances and clearing caches [backend/backends/__init__.py:118-120](). |

### Model Configuration Registry

The `ModelConfig` dataclass defines the metadata for each engine, including HuggingFace repository IDs, display names, supported languages, and hardware requirements like `needs_trim` or `supports_instruct` [backend/backends/__init__.py:49-62]().

### System Entity Mapping: Engine Dispatch

The following diagram illustrates how the system bridges the gap between a user's request and the specific code entities responsible for execution.

**Engine Dispatch and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Generate English speech with Qwen'"]
    end

    subgraph "Code Entity Space (backend/)"
        Registry["TTS_ENGINES Registry [backends/__init__.py]"]
        Config["ModelConfig [backends/__init__.py]"]
        Service["run_generation [services/tts.py]"]
        
        subgraph "Engine Implementations"
            Qwen["PyTorchTTSBackend [backends/pytorch_backend.py]"]
            MLXQwen["MLXTTSBackend [backends/mlx_backend.py]"]
            Chatterbox["ChatterboxTTSBackend [backends/chatterbox_backend.py]"]
            Lux["LuxTTSBackend [backends/luxtts_backend.py]"]
        end
    end

    UserRequest --> Service
    Service --> Registry
    Registry --> Config
    Config -- "engine: 'qwen'" --> Qwen
    Config -- "engine: 'qwen' (on Mac)" --> MLXQwen
    Config -- "engine: 'chatterbox'" --> Chatterbox
    Config -- "engine: 'luxtts'" --> Lux
```
**Sources:** [backend/backends/__init__.py:49-219](), [backend/backends/pytorch_backend.py:26-28](), [backend/backends/mlx_backend.py:25-26](), [backend/backends/chatterbox_backend.py:40-41](), [backend/backends/luxtts_backend.py:31-32]()

---

## Engine Groups

Voicebox categorizes its engines based on their technical implementation and performance characteristics.

### Qwen3-TTS Backends
The flagship engines for high-quality multilingual cloning. These backends support zero-shot cloning and "instruct" mode for delivery control (e.g., "speak slowly"). They are implemented using **MLX** for macOS [backend/backends/mlx_backend.py:25-31]() and **PyTorch** for Windows/Linux [backend/backends/pytorch_backend.py:26-33](). A specialized `QwenCustomVoiceBackend` provides access to 9 built-in preset speakers such as "Ryan" and "Vivian" [backend/backends/qwen_custom_voice_backend.py:37-47]().
For details, see [Qwen3-TTS Backends (MLX and PyTorch)](#5.1).

### Chatterbox, LuxTTS, and Kokoro
A group of specialized engines focusing on speed and breadth:
- **Chatterbox**: Supports 23 languages and zero-shot voice cloning [backend/backends/chatterbox_backend.py:4-7]().
- **Chatterbox Turbo**: Fast, English-only cloning with paralinguistic tag support like `[laugh]` or `[cough]` [backend/backends/chatterbox_turbo_backend.py:4-7]().
- **LuxTTS**: A lightweight engine (ZipVoice) optimized for CPU performance with 48kHz output [backend/backends/luxtts_backend.py:4-6]().
- **Kokoro**: A tiny 82M parameter model with a large library of preset voices [backend/backends/__init__.py:218]().
For details, see [Chatterbox, LuxTTS, and Kokoro Backends](#5.2).

### HumeAI TADA Backend
A sophisticated Speech-Language Model (SLM) that uses Text-Acoustic Dual Alignment (TADA). It provides high coherence for long-form audio and supports 1B and 3B-ML variants [backend/backends/__init__.py:217](). It uses specialized logic to handle gated repository access and device-specific dtype selection.
For details, see [HumeAI TADA Backend](#5.3).

---

## Common Base Utilities

All backends leverage a shared set of utilities to handle hardware detection, caching, and model lifecycle management.

**Backend Utility Architecture**
```mermaid
graph LR
    subgraph "Backend Utilities"
        PD["platform_detect.py [utils/platform_detect.py]"]
        Base["base.py [backends/base.py]"]
        Cache["cache.py [utils/cache.py]"]
        Offline["hf_offline_patch.py [utils/hf_offline_patch.py]"]
    end

    subgraph "TTS Implementations"
        Engines["TTSBackend Classes [backends/__init__.py]"]
    end

    PD -- "get_backend_type()" --> Engines
    Base -- "get_torch_device()" --> Engines
    Base -- "model_load_progress()" --> Engines
    Cache -- "get_cached_voice_prompt()" --> Engines
    Offline -- "force_offline_if_cached()" --> Engines
```
**Sources:** [backend/backends/base.py:1-21](), [backend/utils/platform_detect.py:1-20](), [backend/utils/hf_offline_patch.py:1-5]()

### Hardware Detection
The system automatically detects available accelerators including CUDA, Apple Silicon (MLX/MPS), Intel XPU (IPEX), and DirectML [backend/backends/base.py:80-126](). It includes specific checks for CUDA compute capability to warn users of incompatible PyTorch builds [backend/backends/base.py:129-169]().

### Voice Prompt Caching
To speed up generation, reference audio is hashed along with its reference text to create a cache key [backend/utils/cache.py:25-44](). The system supports both `torch.Tensor` and dictionary-based prompt formats, persisting them to disk in the configured cache directory [backend/utils/cache.py:77-93]().

### Offline Support
The `hf_offline_patch` module provides a `force_offline_if_cached` context manager that mutates `huggingface_hub` and `transformers` constants to prevent network lookups during model loading [backend/utils/hf_offline_patch.py:34-48](). It also includes a patch for `_patch_mistral_regex` to prevent metadata lookup failures from crashing tokenizer loads [backend/utils/hf_offline_patch.py:148-162]().

---

## Developer Guide: Adding Engines
Integrating a new engine requires implementing the `TTSBackend` protocol, registering the model in `ModelConfig`, and adding it to the `TTS_ENGINES` map [backend/backends/__init__.py:211-219]().
For details, see [Adding a New TTS Engine](#5.4).

**Sources:**
- [backend/backends/__init__.py:48-219]()
- [backend/backends/base.py:24-208]()
- [backend/backends/pytorch_backend.py:26-193]()
- [backend/backends/mlx_backend.py:25-176]()
- [backend/backends/chatterbox_backend.py:40-215]()
- [backend/backends/chatterbox_turbo_backend.py:40-206]()
- [backend/backends/luxtts_backend.py:31-184]()
- [backend/backends/qwen_custom_voice_backend.py:58-184]()
- [backend/utils/hf_offline_patch.py:1-185]()
- [backend/utils/cache.py:1-127]()
- [backend/routes/health.py:102-118]()

---

