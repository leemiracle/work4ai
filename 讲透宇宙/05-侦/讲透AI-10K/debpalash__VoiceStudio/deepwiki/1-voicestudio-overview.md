<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · page 1 VoiceStudio Overview · fetched 2026-11-19 -->

# VoiceStudio Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/core/archetypes.py](backend/core/archetypes.py)
- [backend/core/version.py](backend/core/version.py)
- [backend/main.py](backend/main.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [backend/tests/test_archetypes.py](backend/tests/test_archetypes.py)
- [bun.lock](bun.lock)
- [docs/engines/openai-compatible-asr.md](docs/engines/openai-compatible-asr.md)
- [docs/features.yaml](docs/features.yaml)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [docs/screenshot-launchpad.png](docs/screenshot-launchpad.png)
- [docs/superpowers/specs/2026-05-31-voice-gallery-design.md](docs/superpowers/specs/2026-05-31-voice-gallery-design.md)
- [notebooks/OmniVoice_Studio_Colab.ipynb](notebooks/OmniVoice_Studio_Colab.ipynb)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [tests/test_asr_openai_compat_877.py](tests/test_asr_openai_compat_877.py)
- [tests/test_colab_asr_setup.py](tests/test_colab_asr_setup.py)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_no_hardcoded_cjk.py](tests/test_no_hardcoded_cjk.py)
- [tests/test_voicestudio_branding.py](tests/test_voicestudio_branding.py)
- [uv.lock](uv.lock)

</details>



VoiceStudio is a local-first, open-source alternative to cloud-based AI voice platforms like ElevenLabs. It provides a comprehensive suite for high-fidelity speech synthesis, zero-shot voice cloning, voice design, cinematic video dubbing, transcription, and audiobook creation, supporting 646 languages. VoiceStudio emphasizes privacy by ensuring user data never leaves the local machine unless explicitly configured for remote use. Its modular architecture supports running on diverse hardware, from CPU-only environments to machines with high-end GPUs.

## System Architecture

VoiceStudio follows a sidecar-style layered architecture comprising a native desktop shell, a Python backend with FastAPI, and a modern web-based frontend. This design separates concerns for UI, API, model inference, and remote compute, facilitating robustness, extensibility, and ease of integration.

### Major Subsystems and Relationships

```mermaid
graph TD
    subgraph "Electron Desktop Shell (TypeScript)"
        ElectronMain["Electron Main Process"] --> |"Spawns and supervises"| FastAPIBackend["FastAPI Backend (Python, Port 3900)"]
        ElectronRenderer["React Renderer"] --> |"API (REST, SSE, WebSocket, IPC)"| FastAPIBackend
        ElectronRenderer --> |"State Management"| ZustandStore["Zustand Store (UI State)"]
    end

    subgraph "Backend Core (FastAPI/Python)"
        FastAPIBackend --> |"Routes and APIs"| APIRouters["/generate, /profiles, /dub, /settings, etc."]
        FastAPIBackend --> |"Engine Registry & Dispatch"| TTSEngines["_REGISTRY in services/tts_backend.py"]
        FastAPIBackend --> |"OmniVoice Model Wrapper"| OmniVoiceMod["OmniVoice class (omnivoice/models/omnivoice.py)"]
        FastAPIBackend --> |"Managed GPU Worker Pool"| GPUWorkerPool["executor threadpool (services/model_manager.py)"]
        FastAPIBackend --> |"Optional Remote GPU Workloads"| RemoteWorkers["gRPC worker_v1 protocol (backend/worker/)"]
        FastAPIBackend --> SQLiteDB["SQLite Model & Settings DB"]
    end

    subgraph "Voice Models & Engines"
        OmniVoiceMod --> |"Inference & Generation"| ModelWeights["Model weights, GGUF format"]
        TTSEngines --> |"Engine Adapters"| Sidecars["Engine Sidecars in isolated venvs"]
    end

    subgraph "Optional Remote Compute"
        RemoteWorkers --> GPUWorkerPool
    end

    %% Associations to Code Entities
    ElectronMain -.-> |"backend/ supervisor"_| [electron/src/main.ts:1-150]()
    ElectronRenderer -.-> |"frontend/ React UI"_| [electron/src/renderer/README.md]()
    FastAPIBackend -.-> |"backend/main.py entry point"_| [backend/main.py:1-132]()
    APIRouters -.-> |"/api/generate route"_| [backend/api/routers/generation.py:20-130]()
    TTSEngines -.-> |"tts_backend _REGISTRY"_| [backend/services/tts_backend.py:150-180]()
    OmniVoiceMod -.-> |"OmniVoice class"_| [omnivoice/models/omnivoice.py:50-120]()
    GPUWorkerPool -.-> |"ResilientGpuPool and Thread Executors"_| [backend/services/model_manager.py:1-150]()
    RemoteWorkers -.-> |"gRPC worker protocol and scheduler"_| [backend/worker/worker_v1.py:10-120]()
    SQLiteDB -.-> |"Core DB and Alembic migrations"_| [backend/core/database.py:1-50]()

```

This diagram shows the core components from the desktop Electron shell, which runs the React renderer and supervises the Python FastAPI backend listening on port 3900. The backend exposes REST and WebSocket APIs consumed by the frontend. TTS and ASR engines are registered and dispatched within the backend, with the OmniVoice model at the core of voice synthesis. Heavy model inference is dispatched to a managed GPU worker pool or optionally to remote GPU workers via a gRPC protocol. All models, settings, and state persist in a local SQLite database for durable, local-first operation.

*Sources: [README.md:1-55](), [backend/main.py:1-132](), [backend/api/routers/generation.py:20-130](), [backend/services/tts_backend.py:150-180](), [backend/services/model_manager.py:1-150](), [backend/worker/worker_v1.py:10-120](), [omnivoice/models/omnivoice.py:50-120]()*


## Key Capabilities

VoiceStudio is a versatile suite integrating multiple flagship features accessible from the application's Launchpad UI:

| Feature                | Description                                                    | Relevant Code Area                     |
|------------------------|----------------------------------------------------------------|---------------------------------------|
| **Voice Cloning**       | Zero-shot voice cloning from 3-second audio references         | `backend/api/routers/generation.py`   |
| **Voice Design**        | Parameter-driven voice generation (age, gender, style, etc.)   | `backend/services/voice_design.py`    |
| **Video Dubbing**       | End-to-end video dubbing with timed transcription and translation | `backend/api/routers/dub.py`           |
| **Audiobook Editor**    | Import EPUB/PDF scripts and generate long-form narration       | `backend/services/longform_import.py` |
| **Dictation**           | System-wide transparent speech-to-text widget                  | `frontend/src-tauri/src/widget.rs`    |

All workflows operate locally by default. Model downloads, optional remote GPU workers, and analytics are opt-in. The architecture balances high-quality synthesis with performance and privacy.

*Sources: [README.md:107-128](), [docs/features.yaml:10-23]()*


## Subsystem Interaction Overview: From Natural Language Space to Code Entity Space

This sequence illustrates the transformation from a user's natural language input in the frontend to invocation of TTS model inference in the backend:

```mermaid
sequenceDiagram
    participant UI as "React Renderer (electron/src/renderer/)"
    participant API as "FastAPI Backend (backend/api/)"
    participant Service as "Service Layer (backend/services/model_manager.py)"
    participant GPU as "GPU Worker Pool (backend/services/model_manager.py)"
    participant OmniVoice as "OmniVoice Model (omnivoice/models/omnivoice.py)"
    
    UI->>API: POST /generate (text, voice params)
    API->>Service: queue TTS jobs (run_on_gpu_pool_guarded)
    Service->>GPU: allocate GPU worker, handle concurrency
    GPU->>OmniVoice: call OmniVoice.generate()
    OmniVoice-->>GPU: audio waveform tensor
    GPU-->>Service: synthesized audio
    Service-->>API: send WAV/Opus audio stream
    API-->>UI: Stream playable audio for playback/download
```

This flow illustrates VoiceStudio’s local-first pipeline: a React UI triggers API calls, handled by FastAPI routes, which dispatch to backend services managing model resources. The GPU worker pool isolates inference for reliability and concurrency limits. The OmniVoice package runs the core neural TTS model and voice design logic.

*Sources: [backend/api/routers/generation.py:20-130](), [backend/services/model_manager.py:1-150](), [omnivoice/models/omnivoice.py:50-120]()*


## Further Exploration

This page serves as a high-level introduction and parent to more detailed subtopics in the VoiceStudio codebase. To explore the project deeper, visit these child pages:

- **[Architecture Overview](#1.1)**  
  Detailed explanation of the layered Electron desktop shell, FastAPI backend on port 3900, React renderer, engine sidecars, and remote GPU workers. Covers communication methods including REST, SSE, WebSocket, IPC, and gRPC.

- **[Getting Started & Installation](#1.2)**  
  Guides for installing via scripts, from source with `uv` and `bun`, Docker headless setup, and through the Colab notebook. Covers hardware support and first-run bootstrap.

- **[Repository Layout & Developer Workflow](#1.3)**  
  Overview of the monorepo directory structure such as `backend/`, `electron/`, `omnivoice/`, `tests/`, with development workflows, dev scripts, and contributor documentation.

- **[Key Concepts & Terminology](#1.4)**  
  Glossary of domain vocabulary: Voice Profiles, zero-shot cloning, Voice Design instruct strings, Archetypes, dubbing pipeline, sidecar engines, watermarking, remote workers, and engine families.

These child pages provide architectural, operational, and conceptual detail for developers and contributors.

---

*Sources:*  
[README.md:1-55](), [backend/main.py:1-132](), [backend/api/routers/generation.py:20-130](), [backend/services/tts_backend.py:150-180](), [backend/services/model_manager.py:1-150](), [backend/worker/worker_v1.py:10-120](), [omnivoice/models/omnivoice.py:50-120]()

---

