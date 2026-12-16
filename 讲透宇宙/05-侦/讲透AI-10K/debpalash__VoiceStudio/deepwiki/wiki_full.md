# Page: VoiceStudio Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [backend/api/routers/settings.py](backend/api/routers/settings.py)
- [backend/api/routers/system.py](backend/api/routers/system.py)
- [backend/api/schemas.py](backend/api/schemas.py)
- [backend/core/archetypes.py](backend/core/archetypes.py)
- [backend/tests/test_archetypes.py](backend/tests/test_archetypes.py)
- [docs/STRUCTURE.md](docs/STRUCTURE.md)
- [docs/electron-migration.md](docs/electron-migration.md)
- [docs/engines/openai-compatible-asr.md](docs/engines/openai-compatible-asr.md)
- [docs/features.yaml](docs/features.yaml)
- [docs/superpowers/specs/2026-05-31-voice-gallery-design.md](docs/superpowers/specs/2026-05-31-voice-gallery-design.md)
- [electron/CONTRACT.md](electron/CONTRACT.md)
- [electron/README.md](electron/README.md)
- [electron/src/main/backend-launch.test.ts](electron/src/main/backend-launch.test.ts)
- [electron/src/main/backend-port.test.ts](electron/src/main/backend-port.test.ts)
- [electron/src/main/backend-port.ts](electron/src/main/backend-port.ts)
- [electron/src/main/backend-setup.test.ts](electron/src/main/backend-setup.test.ts)
- [electron/src/main/backend-startup-budget.test.ts](electron/src/main/backend-startup-budget.test.ts)
- [electron/src/main/backend.ts](electron/src/main/backend.ts)
- [electron/src/main/runtime-dependencies.test.ts](electron/src/main/runtime-dependencies.test.ts)
- [electron/src/preload/index.d.ts](electron/src/preload/index.d.ts)
- [notebooks/OmniVoice_Studio_Colab.ipynb](notebooks/OmniVoice_Studio_Colab.ipynb)
- [tests/fixtures/api_routes.txt](tests/fixtures/api_routes.txt)
- [tests/test_asr_openai_compat_877.py](tests/test_asr_openai_compat_877.py)
- [tests/test_colab_asr_setup.py](tests/test_colab_asr_setup.py)
- [tests/test_hf_mirror_settings.py](tests/test_hf_mirror_settings.py)
- [tests/test_llm_providers_router.py](tests/test_llm_providers_router.py)
- [tests/test_no_hardcoded_cjk.py](tests/test_no_hardcoded_cjk.py)
- [tests/test_router_smoke.py](tests/test_router_smoke.py)
- [tests/test_sidecar_stdout_isolation_1428.py](tests/test_sidecar_stdout_isolation_1428.py)
- [tests/test_structure_doc.py](tests/test_structure_doc.py)

</details>



VoiceStudio is a local-first desktop application designed for advanced voice synthesis, voice cloning, voice design, video dubbing, dictation, transcription, and audiobook creation in 646 languages. It is architected to deliver high performance and rich functionality primarily on local hardware, optionally scaling out via remote GPU workers. This section details the layered system architecture, implementation components, communication mechanisms, and data flow.

## Purpose and Scope

This page provides a detailed technical overview of VoiceStudio's layered architecture:
- Electron-based desktop shell written in TypeScript,
- FastAPI backend in Python running on port 3900,
- React renderer for UI,
- Engine sidecars running in isolated Python virtual environments,
- Support for optional remote GPU workers to offload compute.

It explains the inter-layer communication channels such as REST, Server-Sent Events (SSE), WebSocket, Inter-Process Communication (IPC), and gRPC. Also covered are key classes and functions responsible for lifecycle management, spawning, and orchestration.

---

## 1. System Architecture Layers

VoiceStudio’s architecture comprises five primary layers, each serving different roles and implemented in distinct technologies.

### 1.1 Electron Desktop Shell (TypeScript)

- **Role**: The top-level native desktop host providing windowing, IPC interfaces, backend supervision, and runtime provisioning.
- **Implementation**: Written in TypeScript under `electron/src/main/`.
- **Responsibilities**:
  - Supervises the FastAPI backend lifecycle, spawning and restarting as needed.
  - Manages Python runtime setup, including creation and maintenance of virtual environments using uv tooling.
  - Handles IPC contract with the React renderer and native integrations such as global hotkeys and system tray.
  - Supports remote backend attachment and fallback port probing.
- **Key modules**:
  - `backend.ts` — backend lifecycle, port management, spawn options, readiness budget (lines 1-183).
  - `runtime-project.ts` — Python runtime installation and dependency readiness.
  - `crash-journal.ts` — Backend crash logging and diagnostics.
- **Backend port** defaults to `3900`, but can be changed via env `OMNIVOICE_PORT`.
- **Readiness budget** defines startup timeouts, adaptive per host specs (default 300 seconds, doubled for low-spec machines).
- **Spawn plans** handle bundled Python executables or custom `OMNIVOICE_BACKEND_CMD` override.
- **Example function**: `resolvePort()` returns the port used by the backend process.
- **Communication**: Electron shell exposes native IPC endpoints to the renderer and REST/gRPC to the backend, supervising process health via health probes.

### 1.2 FastAPI Python Backend (Port 3900)

- **Role**: The centralized backend server providing core AI services and API routes.
- **Implementation**: Python 3.11+, FastAPI framework.
- **Responsibilities**:
  - Hosts the extensible registry of TTS and ASR engines.
  - Manages GPU resource pools, backend services, model lifecycle, job queues, and authorization.
  - Exposes REST endpoints, SSE streams, WebSocket routes, and internal gRPC for remote workers.
- **Key routes**: Listed extensively across backend/api/routers, e.g. `/generate`, `/system`, `/settings`.
- **Key classes**:
  - `TTSBackend` ABC defines the interface for TTS engines.
  - `ResilientGpuPool` manages GPU concurrency and admission control.
  - Engine adapters wrap specific speech models as sidecar subprocesses or direct in-venv calls.
- **Communication**:
  - REST for data fetch/mutations.
  - SSE for task progress streaming.
  - WebSocket for streaming TTS and dictation.
  - gRPC for remote GPU worker protocol.
- **Engines** run either embedded in venvs or in isolated subprocess sidecars for stability.
  - See engines under `backend/engines/` (e.g., Omnivoice, WhisperX).
- **Settings and preferences**, including hardware detection (CUDA/MPS), HuggingFace token management, and performance profiles, managed under `/api/settings` and `/system` routers.

### 1.3 React Renderer (Electron Renderer)

- **Role**: The user interface that runs inside Electron’s renderer process.
- **Implementation**: React 19 + Vite, TypeScript, Zustand for state management.
- **Responsibilities**:
  - Provides UI to interact with voice cloning, dubbing, profile management, jobs, and settings.
  - Interfaces with backend via REST API and WebSocket for realtime events and streaming audio data.
  - Communicates with Electron main process over IPC for native platform integration and backend supervision commands.
- **Key directories**: `electron/src/renderer/` contains feature pages, routing, components.
- **Communication**:
  - REST API calls for voice generation, profiles, job management.
  - WebSocket streams for live TTS audio, task progress, dictation.
  - Electron IPC commands for system info and runtime management.
- **Example**: `GenerateTab.jsx` interacts with backend’s `/generate` endpoint and Tauri IPC commands for cached model scans.

### 1.4 Engine Sidecars in Isolated Virtual Environments

- **Role**: Dedicated subprocesses hosting specific TTS and ASR engines isolated in their own Python virtual environments.
- **Implementation**: Managed by backend services instantiated per engine.
- **Responsibilities**:
  - Sidecars shield the main backend from engine crashes and resource contention.
  - Communicate with backend over IPC protocols (JSON length-prefixed messages).
  - Are provisioned and maintained by `sidecar_install.py`, which handles venv creation, dependency installation, and model downloads.
  - Support cancellation and heartbeat mechanisms to monitor health.
- **Virtual Environments Isolated** to avoid dependency conflicts between engines.
- **Examples**: Engines like `indextts`, `cosyvoice`, `moss_tts_v15`, and several more are implemented as sidecars.

### 1.5 Optional Remote GPU Workers

- **Role**: External GPU-accelerated compute nodes that can execute TTS/ASR job requests remotely.
- **Implementation**: gRPC-based worker protocol and backend scheduler/pool.
- **Responsibilities**:
  - Allow scalability beyond local GPU limits, helpful in large batch jobs or high-demand scenarios.
  - Workers register with the backend and receive tasks via secure gRPC.
  - Backend manages worker lifecycle, capacity, deadlines, and routing.
- **Communication**:
  - gRPC over TLS between backend and remote workers.
  - Management via `/workers` API routes.
- This layer is optional and complements the local-only design.

---

## 2. Inter-Layer Communication

Communication between layers involves several protocols depending on use case:

| Communication Type       | Protocol                   | Layers Involved                      | Purpose                                  |
|--------------------------|----------------------------|------------------------------------|------------------------------------------|
| Backend API              | HTTP REST (FastAPI)         | React Renderer → Python Backend    | Standard API calls for data manipulation |
| Task/Event Streaming     | Server-Sent Events (SSE)    | React Renderer → Python Backend    | Real-time task/job progress updates      |
| Streaming Audio / Events | WebSocket                   | React Renderer ↔ Python Backend    | TTS audio streaming, dictation           |
| Native App Control       | Electron IPC (contextBridge) | React Renderer ↔ Electron Main     | Native features, backend supervision     |
| Backend Supervision      | Process signals, health probes | Electron Main → Python Backend     | Spawn, monitor, restart backend process  |
| Engine Sidecar IPC       | Length-Prefixed JSON via pipes | Python Backend ↔ Engine Sidecar    | Engine control, audio generation          |
| Remote GPU Compute       | gRPC                       | Python Backend ↔ Remote Workers    | Distributed job execution                  |

---

## 3. Data Flow Example: Speech Generation

The following sequence illustrates the typical flow for a user-triggered TTS generation:

```mermaid
sequenceDiagram
    participant React as "React Renderer (GenerateTab.jsx)"
    participant IPC as "Electron IPC (commands.ts)"
    participant Backend as "FastAPI Backend (/generate)"
    participant Engine as "TTSBackend (engine adapter)"

    React->>IPC: Request cached model scan
    IPC-->>React: Respond with available models
    React->>Backend: POST /generate {text, voice_id, params}
    Backend->>Engine: generate_speech(text, voice_id)
    Engine-->>Backend: audio data stream
    Backend-->>React: HTTP 200 Audio Blob/Stream
    React->>React: Play audio, update UI state
```

---

## 4. Key Code Entities by Layer

### 4.1 Electron Desktop Shell

```mermaid
graph TD
    A[BackendSupervisor (backend.ts)]
    B[RuntimeProject (runtime-project.ts)]
    C[CrashJournal (crash-journal.ts)]
    D[IPC ContextBridge (preload/index.d.ts)]
    E[Backend port default: 3900]
    A -->|spawns/monitors| Backend [FastAPI Backend process]
    A --> B
    A --> C
    D <---> ReactRenderer
```

- `BackendSupervisor` supervises the backend process lifecycle with readiness polling, crash detection, and restart logic.
- `runtime-project.ts` manages the Python virtual environment lifecycle, dependencies, and runtime repair.
- Ports and environment variables such as `OMNIVOICE_PORT` and `OMNIVOICE_DESKTOP_CONTAINED` are resolved here.

### 4.2 FastAPI Backend (Python)

```mermaid
graph TD
    FB[FastAPI App (main.py)]
    TTS[TTSBackend Registry (services/tts_backend.py)]
    ASR[ASRBackend Registry]
    GPU[ResilientGpuPool]
    Engines[Sidecar Engines (engines/ subdir)]
    API[/generate, /system, /settings, ...]
    Worker[Remote GPU Worker Pool]

    FB --> API
    API --> TTS
    API --> ASR
    TTS --> Engines
    Engines <---> GPU
    GPU <---> Worker
```

- The backend exposes over 40 routers for REST and WebSocket endpoints.
- Engine adapters abstract over diverse TTS/ASR implementations.
- `ResilientGpuPool` imposes concurrency control and manages multiple GPU threads to prevent OOM.
- Model download and installation happens via the backend API, provisioning engines in isolated sidecar venvs.

### 4.3 React Renderer (Electron)

```mermaid
graph LR
    ReactComp["GenerateTab.jsx"]
    Zustand["Zustand uiSlice"]
    APIClient["API Client (api/ folder)"]
    IPC["Electron IPC (preload/index.ts)"]
    BackendAPI["FastAPI Backend HTTP"]
    WebSocket["FastAPI WebSocket"]

    ReactComp --> Zustand
    ReactComp --> APIClient
    ReactComp --> IPC
    APIClient <--> BackendAPI
    ReactComp <--> WebSocket
```

- Uses typed API clients for REST calls, with React hooks.
- Communicates via Electron IPC to the main process for native tasks.
- Stateful React components trigger API calls and update UI on backend events.

---

## 5. Summary Tables: Ports, Protocols, and Key Files

| Component              | Location / File                  | Protocol / Port | Role                               |
|------------------------|---------------------------------|-----------------|----------------------------------|
| Electron Shell         | `electron/src/main/backend.ts`  | IPC             | Backend supervision, runtime     |
| Backend FastAPI Server | `backend/main.py`                | 3900 (default)  | REST API, WebSocket, SSE         |
| React Renderer         | `electron/src/renderer/`         | IPC, HTTP(S)    | UI, API client                   |
| Engine Sidecars        | `backend/engines/*`              | IPC             | TTS/ASR subprocesses             |
| Remote GPU Workers     | `backend/worker/`                | gRPC            | Distributed compute              |

| Communication Type | Example API / Function            | Layer Interaction           |
|--------------------|---------------------------------|-----------------------------|
| REST API           | POST `/generate`                 | React → Backend (TTS)       |
| SSE                | `/dub/transcribe-stream/{job_id}` | React ← Backend (progress)  |
| WebSocket          | `/generate/ws` (streaming TTS)  | React ↔ Backend             |
| IPC                | Electron `hf_cache_scan` command | React ↔ Electron main       |
| gRPC               | Worker pool task dispatch        | Backend ↔ Remote workers    |

---

## 6. Visual Summary: Mapping System Names to Code Entities

```mermaid
graph TD
    ElectronMain["Electron Main Process (backend.ts)"]
    FastAPIApp["FastAPI Application (main.py)"]
    ReactApp["React Renderer (GenerateTab.jsx)"]
    TTSRegistry["TTSBackend Registry (services/tts_backend.py)"]
    EngineSidecar["Sidecar Engine Process (engines/*)"]
    GPUWorker["Remote GPU Worker (worker/)"]

    ElectronMain -->|spawn, supervise| FastAPIApp
    ReactApp -->|REST, WS, SSE| FastAPIApp
    ReactApp -->|IPC commands| ElectronMain
    FastAPIApp --> TTSRegistry
    TTSRegistry --> EngineSidecar
    FastAPIApp <-- gRPC --> GPUWorker
```

---

# References and Sources

- Electron backend supervision and runtime provisioning: `electron/src/main/backend.ts:1-183`  
- Backend API routes and services overview: `backend/api/routers/system.py:1-170`, `backend/api/routers/settings.py:1-169`  
- Engine sidecar infrastructure and engines folder references from project overview and structure docs: `docs/STRUCTURE.md:31-55`  
- React renderer architecture and IPC communication details inferred from README.md and structure documents.  
- FastAPI backend concurrency and GPU pool concepts: `backend/services/model_manager.py` (implied), `backend/services/tts_backend.py` (reg. engine registry)  
- Communication patterns (REST, SSE, WebSocket, IPC, gRPC) referenced from multiple integration points in backend and Electron files.  
- README.md and docs for high-level context: `README.md:1-137`  

---

This architecture balances modularity and robustness by isolating complex components, enabling rich desktop integration, and providing mechanisms for scalable GPU compute in both local and distributed setups.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/install-smoke.yml](.github/workflows/install-smoke.yml)
- [backend/core/torch_indexes.py](backend/core/torch_indexes.py)
- [backend/services/prosody_mirror.py](backend/services/prosody_mirror.py)
- [deploy/Dockerfile](deploy/Dockerfile)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [deploy/dockerhub-overview.md](deploy/dockerhub-overview.md)
- [deploy/torch-constraints.txt](deploy/torch-constraints.txt)
- [docs/electron-runtime.md](docs/electron-runtime.md)
- [docs/install/docker.md](docs/install/docker.md)
- [docs/install/linux.md](docs/install/linux.md)
- [docs/install/macos.md](docs/install/macos.md)
- [docs/install/uninstall.md](docs/install/uninstall.md)
- [docs/install/windows.md](docs/install/windows.md)
- [electron/package.json](electron/package.json)
- [electron/src/main/proxy-env.test.ts](electron/src/main/proxy-env.test.ts)
- [electron/src/main/proxy-env.ts](electron/src/main/proxy-env.ts)
- [electron/src/main/runtime-project.test.ts](electron/src/main/runtime-project.test.ts)
- [electron/src/main/runtime-project.ts](electron/src/main/runtime-project.ts)
- [electron/src/main/runtime-torch-variant.test.ts](electron/src/main/runtime-torch-variant.test.ts)
- [electron/src/renderer/src/components/app-shell/github-star.test.tsx](electron/src/renderer/src/components/app-shell/github-star.test.tsx)
- [electron/src/renderer/src/components/app-shell/github-star.tsx](electron/src/renderer/src/components/app-shell/github-star.tsx)
- [electron/src/renderer/src/features/dub/dub-prosody-mirror.test.ts](electron/src/renderer/src/features/dub/dub-prosody-mirror.test.ts)
- [electron/src/renderer/src/features/dub/dub-session.ts](electron/src/renderer/src/features/dub/dub-session.ts)
- [electron/tests/shell-installer.test.mjs](electron/tests/shell-installer.test.mjs)
- [scripts/install.sh](scripts/install.sh)
- [scripts/uninstall.ps1](scripts/uninstall.ps1)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [tests/backend/services/test_audio_quality.py](tests/backend/services/test_audio_quality.py)
- [tests/backend/services/test_prosody_mirror.py](tests/backend/services/test_prosody_mirror.py)
- [tests/scripts/test_uninstall_ping.py](tests/scripts/test_uninstall_ping.py)
- [tests/test_asr_gpu_compat.py](tests/test_asr_gpu_compat.py)
- [tests/test_docker_admin_auth_docs.py](tests/test_docker_admin_auth_docs.py)
- [tests/test_electron_only_ui.py](tests/test_electron_only_ui.py)
- [tests/test_published_image_path_is_pinned.py](tests/test_published_image_path_is_pinned.py)
- [tests/test_rocm_torch_pins_match_pyproject.py](tests/test_rocm_torch_pins_match_pyproject.py)
- [tests/test_torch_constraints_are_applied.py](tests/test_torch_constraints_are_applied.py)

</details>



This page details the full spectrum of installation options for VoiceStudio: native desktop installs (Windows, macOS, Linux), Docker headless deployment, manual source checkout, and usage of the included Colab notebook. It also explains the first-run runtime environment bootstrap lifecycle and uninstallation procedures. The content focuses on technical implementation details, data flows, key code entities, and platform-specific considerations.

---

## 1. Desktop Installation

VoiceStudio’s desktop app is built around an **Electron shell** (previously Tauri) that bundles a **React 19** frontend and launches a **FastAPI** Python backend on `localhost:3900`. The backend manages AI model inferences and orchestration of subsystems.

### 1.1 Platform Support & Prerequisites

| Platform                | Requirements & Notes                                                                                                      |
|------------------------|--------------------------------------------------------------------------------------------------------------------------|
| **macOS (Apple Silicon)** | Requires macOS 13.3+. Intel Macs are not supported for local backend inference due to lack of PyTorch wheels. GPU acceleration via Apple MPS is automatic. [docs/install/macos.md:1-15]() |
| **Windows (x64 and ARM)** | Windows 10/11. Experimental ARM64 support runs x64 Python under emulation (CPU-only). NVIDIA GPU with CUDA driver is supported; AMD GPUs do not accelerate PyTorch engines on Windows. [docs/install/windows.md:1-114]() |
| **Linux (x86_64)**        | Desktop Linux with X11/Wayland. Supports NVIDIA (CUDA) and AMD (ROCm). Python, FFmpeg, and yt-dlp are bootstrapped automatically. No ARM64 packages available. [docs/install/linux.md:1-164]() |

Python 3.11 runtime, FFmpeg/yt-dlp, and model weights bootstrap on the first launch if missing — no global toolchain prerequisite.

---

### 1.2 Installation Methods and Installer Scripts

VoiceStudio provides install scripts for macOS/Linux (`scripts/install.sh`) and Windows PowerShell (`scripts/install.ps1`).

#### `install.sh` (macOS/Linux)
- Usage examples:
  ```sh
  curl -fsSL https://voicestudio.sh/install | sh               # Installs latest release
  curl -fsSL https://voicestudio.sh/install | sh -s -- --main  # Builds and installs current main branch
  ```
- Supports options:
  - `--version X.Y.Z` to install a specific published version.
  - `--uninstall` to remove the installed app while preserving user data.
- Performs safety checks to ensure VoiceStudio is closed before the install/uninstall.
- On uninstall, moves the application bundle or AppImage to a recoverable temp location.
- If used for building from source, requires: Git, Node.js 22+, Bun, Rust/Cargo, native build tools.
- Validates processor architecture; e.g., forbids running `--main` from Rosetta on macOS.

#### `install.ps1` (Windows)
- Runs the latest stable installer from GitHub Releases.
- Supports silent install/uninstall.
- Performs registry checks to verify proper uninstall.
- For manual build from source on Windows, see manual steps below.

---

### 1.3 First-Run Runtime Bootstrap and Environment Setup

The Electron shell manages setup of the Python AI backend runtime in the `runtime-project.ts` module within `electron/src/main/`. The bootstrap logic entails:

1. **Filesystem Checks**: Confirming the presence and writability of the runtime directory.
2. **Staging Sources**: Copies the bundled backend, frontend, and omnivoice model source trees to the runtime folder for isolated execution [electron/src/main/runtime-project.ts:20-28]().
3. **UV Setup**: Downloads and uses the `uv` package manager (version pinned `0.12.13`) to create a managed Python 3.11 virtual environment with pinned dependencies [electron/src/main/runtime-project.ts:29-56]().
4. **Torch Variant Detection**:
   - If an NVIDIA driver is present (e.g., `nvcuda.dll` on Windows or `/dev/nvidiactl` on Linux), installs CUDA PyTorch wheels.
   - For hosts without NVIDIA GPUs, installs CPU-only PyTorch builds (uses custom PyPI index URLs and pins) [electron/src/main/runtime-project.ts:66-75,171-190]().
   - For ROCm-capable Linux hosts (non-Windows/macOS), optionally installs AMD GPU PyTorch wheels if the user explicitly opts in (`OMNIVOICE_TORCH_VARIANT=rocm`) [electron/src/main/runtime-project.ts:39-56]().
5. **Dependency Sync**: Runs `uv sync` to install dependencies listed in `pyproject.toml` and `uv.lock`.
6. **Import Probes**: Verifies successful import of critical Python packages: `fastapi`, `uvicorn`, `torch`, `torchaudio`, `torchvision`, and `omnivoice` [electron/src/main/runtime-project.ts:81-93]().
7. **Mark Ready**: Writes `.runtime-ready` file flagging bootstrap completion. Failure to verify can remove this flag to force retry.
8. **GPU-specific Setup**: On CUDA hosts, installs pinned cuDNN 8 compatibility wheels; on ROCm hosts sets environment variables like `HSA_OVERRIDE_GFX_VERSION` to support consumer AMD cards [backend/core/device_caps.py:70-79]().

This controlled bootstrap attempts to handle partial installs gracefully, performs retries on transient errors (e.g., file locking), and cancels safely on interrupts.

---

### 1.4 Manual Build from Source (All Platforms)

Developers can build VoiceStudio from source for the latest `main` branch or development testing:

```bash
git clone https://github.com/debpalash/VoiceStudio.git
cd VoiceStudio
bun install
bun run setup:api    # Installs Python environment via uv
bun run dev          # Launches Electron app with hot reload and supervises backend
```

Required tools:
- Git
- Bun (JS runtime and package manager)
- uv (Python environment manager)
- Node.js 22+
- Rust/Cargo (for native addons)
- On Windows: MSVC build tools (Desktop C++ workload)
- On Linux: `build-essential` and various dev libs (e.g., libasound2-dev)
- On macOS: Xcode command line tools

The `setup:api` script runs `uv sync` to bootstrap Python dependencies, same as the packaged app.

**Sources:** [docs/install/windows.md:120-140](), [docs/install/linux.md:73-115](), [docs/install/macos.md:112-140]()

---

### 1.5 Uninstallation

- Desktop uninstall preserves user data (settings, models, projects).
- On macOS/Linux, uninstallation moves app bundle/AppImage to user trash or a temporary recovery folder instead of deleting it outright.
- On Windows, uninstallation uses standard Windows uninstall registry entries checked via PowerShell scripts.
- Shell scripts `scripts/uninstall.sh` and PowerShell `scripts/uninstall.ps1` remove the installed app but not user workspaces.
- Separate uninstallation of Docker containers or manually created runtimes is manual.

**Sources:** [scripts/install.sh:70-109](), [scripts/uninstall.ps1](), [docs/install/uninstall.md]()

---

## 2. Docker Headless Deployment

VoiceStudio provides official, fully headless Docker images bundling the Python FastAPI backend and a pre-built React UI served over HTTP. This deployment suits server-side GPU acceleration, cloud, or homelab usage without native desktop UI.

---

### 2.1 Official Docker Images & Tags

| Tag           | Description                                                           |
|---------------|-----------------------------------------------------------------------|
| `:latest`     | Rolling preview of latest commit on `main` (unstable)                 |
| `:main`       | Alias to `:latest`                                                    |
| `:stable`     | Most recent stable release (versioned, pinned for production)         |
| `:X.Y.Z`      | Exact release version                                                 |
| `:rocm`       | AMD GPU ROCm build corresponding to `:latest` (Linux x86_64 only)     |
| `:stable-rocm`| AMD GPU ROCm builds for stable releases                              |

Images are published to:
- `ghcr.io/debpalash/voicestudio` (preferred)
- Docker Hub mirror: `palashdeb/omnivoice-studio`

The images are **Linux AMD64 only**, lacking ARM64 variants. On ARM64 hosts, you must use CPU or emulated AMD64 via Docker’s `--platform linux/amd64` flag [docs/install/docker.md:15-144]().

---

### 2.2 Running VoiceStudio in Docker

**CPU-only example:**

```bash
export OMNIVOICE_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"

docker run -d --name omnivoice \
  -p 127.0.0.1:3900:3900 \
  -e OMNIVOICE_API_KEY="$OMNIVOICE_API_KEY" \
  -v omnivoice-data:/app/omnivoice_data \
  ghcr.io/debpalash/voicestudio:stable
```

**NVIDIA GPU example (requires NVIDIA Container Toolkit):**

```bash
docker run -d --name omnivoice --gpus all \
  -p 127.0.0.1:3900:3900 \
  -e OMNIVOICE_API_KEY="$OMNIVOICE_API_KEY" \
  -v omnivoice-data:/app/omnivoice_data \
  ghcr.io/debpalash/voicestudio:stable
```

**AMD GPU with ROCm:**

```bash
docker run -d --name omnivoice \
  --device /dev/kfd --device /dev/dri \
  -p 127.0.0.1:3900:3900 \
  -e OMNIVOICE_API_KEY="$OMNIVOICE_API_KEY" \
  -v omnivoice-data:/app/omnivoice_data \
  ghcr.io/debpalash/voicestudio:stable-rocm
```

The container’s backend web UI runs on port 3900 (loopback bound for security). Initial model weight downloads may consume multiple GBs and appear in `docker logs -f omnivoice`.

---

### 2.3 Docker Compose Profiles

The repository contains `deploy/docker-compose.yml` with profiles for hardware types:

| Profile      | Description                      |
|--------------|--------------------------------|
| `cpu`        | Runs CPU-only backend and UI    |
| `gpu`        | Runs NVIDIA GPU variant         |
| `rocm`       | Runs AMD ROCm GPU variant       |
| `worker-gpu` | Headless GPU worker without UI  |
| `worker-rocm`| Headless ROCm GPU worker        |

Run with:

```bash
docker compose --profile cpu up -d
```

or swap `cpu` for `gpu` or `rocm` depending on hardware.

---

### 2.4 Administrator API Key

Docker’s NAT prevents the backend from recognizing that browser requests come from the host, so server-mode settings require an administrator API key for authorization.

To generate and export a stable key:

```bash
export OMNIVOICE_API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
```

The UI prompts for this key once, exchanging it for a short-lived browser session token.

---

## 3. Platform-Specific Notes and Hardware Detection

VoiceStudio dynamically detects hardware capabilities during runtime bootstrap:

### 3.1 Hardware Capability Detection

The function `detect_host_caps()` in `backend/core/device_caps.py` performs a multi-step detection mapping physical GPUs and CPU families to internal `DeviceFamily` categories.

- It uses heuristics and probing (e.g., presence of NVIDIA driver files or tools).
- It applies overrides for AMD consumer GPU chipsets to ensure ROCm compatibility (`ROCM_GFX_OVERRIDES`).
- CUDA compatibility is handled via `cuda_build_covers()` which deals with CUDA architecture versions like sm_89 (RTX 40-series) and sm_86 [backend/core/device_caps.py:1-44,70-135]().

### Diagram: Hardware to Code Entity Mapping

```mermaid
graph TD
  subgraph Natural_Language_Space
    NVIDIA("NVIDIA GPU")
    AppleSilicon("Apple Silicon")
    AMD("AMD GPU")
    IntelCPU("Intel CPU")
  end

  subgraph Code_Entity_Space
    detectCaps["detect_host_caps()"]
    DeviceFam["DeviceFamily (Literal)"]
    ROCMOverrides["ROCM_GFX_OVERRIDES dict"]
    CudaCompat["cuda_build_covers()"]
  end

  NVIDIA -->|driver detection| detectCaps
  AppleSilicon -->|platform| detectCaps
  AMD -->|AMD chip checks| ROCMOverrides
  IntelCPU -->|platform| detectCaps

  detectCaps --> DeviceFam
  CudaCompat --> DeviceFam
  ROCMOverrides --> DeviceFam
```

---

### 3.2 Platform Configuration Highlights

- **ROCm Overrides**: AMD consumer GPUs (e.g., Radeon RX 7000 series) require the environment variable `HSA_OVERRIDE_GFX_VERSION` to be set with the ASIC version detected, usually handled automatically during the runtime bootstrap [backend/core/device_caps.py:70-79]().

- **CUDA on Windows and Linux**: CUDA installation detection influences whether the CUDA or CPU PyTorch builds are installed during the runtime bootstrap [electron/src/main/runtime-project.ts:171-190]().

- **macOS Gatekeeper Quarantine**: Gatekeeper can block unsigned downloads, requiring manual intervention:
  ```bash
  xattr -dr com.apple.quarantine "/Applications/VoiceStudio.app"
  ```
  or using Finder’s right-click ‘Open’ to bypass the block [docs/install/macos.md:68-98]().

---

## 4. Installation Data Flow and User Interface Bootstrapping

VoiceStudio's installation and initial setup are orchestrated through frontend React components communicating with backend FastAPI commands and processes.

### 4.1 Installation Flow Diagram: Frontend ↔ Backend Commands

```mermaid
graph LR
  subgraph Frontend_UI
    BootstrapSplash["BootstrapSplash.jsx"]
    FirstRunSetup["FirstRunSetup.jsx"]
    SetupWizard["SetupWizard.jsx"]
    WizardLib["WizardLibrary.jsx"]
  end

  subgraph Backend_Commands
    BootstrapStatus["bootstrap_status (cmd)"]
    CheckInstallTarget["check_install_target (cmd)"]
    ListEngines["list_engines (API)"]
  end

  BootstrapSplash -->|polls| BootstrapStatus
  FirstRunSetup -->|invokes| CheckInstallTarget
  SetupWizard -->|uses| WizardLib
  WizardLib -->|fetches| ListEngines
```

This design manages asynchronous stages like runtime bootstrap, model and engine listing, and user-driven setup wizard flows [frontend/src/components/BootstrapSplash.jsx:2-10](), [frontend/src/components/FirstRunSetup.jsx:40-60](), [frontend/src/components/WizardLibrary.jsx:10-35]().

---

## 5. Summary of Installation Methods and Recommended Usage

| Path                 | Usage Scenario                               | Key Procedure                                        |
|----------------------|----------------------------------------------|-----------------------------------------------------|
| **Native Desktop**    | Local machines (workstation, laptop)         | Download installer → Run → First launch bootstrap   |
| **Docker Headless**   | Servers, GPU homelabs, remote deployment     | Pull container → Run container with API key         |
| **Manual Source**     | Developers, custom builds, latest main branch| Clone repo → Bun install → Setup Python environment  |
| **Colab Notebook**    | Experimental usage, cloud testbed             | Use included notebooks to run VoiceStudio remotely  |

---

## References and Sources Summary

- Installation scripts and uninstall procedures: [`scripts/install.sh`](scripts/install.sh:1-152) and [`scripts/uninstall.ps1`](scripts/uninstall.ps1).
- Platform-specific install documentation for Windows, macOS, and Linux: [`docs/install/windows.md`](docs/install/windows.md:1-143), [`docs/install/macos.md`](docs/install/macos.md:1-146), [`docs/install/linux.md`](docs/install/linux.md:1-164).
- Docker deployment and image tagging: [`docs/install/docker.md`](docs/install/docker.md:1-151), [`deploy/dockerhub-overview.md`](deploy/dockerhub-overview.md).
- Runtime bootstrap, torch variant detection, and environment setup: [`electron/src/main/runtime-project.ts`](electron/src/main/runtime-project.ts:1-180).
- Hardware detection and capabilities mapping: [`backend/core/device_caps.py`](backend/core/device_caps.py:1-44,70-79,118-135).
- Frontend setup components and data flow: [`frontend/src/components/BootstrapSplash.jsx`](frontend/src/components/BootstrapSplash.jsx:5-9), [`frontend/src/components/FirstRunSetup.jsx`](frontend/src/components/FirstRunSetup.jsx:48), [`frontend/src/components/WizardLibrary.jsx`](frontend/src/components/WizardLibrary.jsx:27).

---

This comprehensive guide should equip developers and users to install, bootstrap, and start using VoiceStudio across all supported platforms, either as a full desktop app, production Docker service, or development source build.

---

# Page: Repository Layout & Developer Workflow

# Repository Layout & Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/CCLA-1.0.md](.github/CCLA-1.0.md)
- [.github/CLA-1.0.md](.github/CLA-1.0.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/agent_identities.py](.github/scripts/agent_identities.py)
- [.github/scripts/cla_check.py](.github/scripts/cla_check.py)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [backend/core/version.py](backend/core/version.py)
- [backend/engines/omnivoice_gguf/backend.py](backend/engines/omnivoice_gguf/backend.py)
- [bun.lock](bun.lock)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/screenshot-launchpad.png](docs/screenshot-launchpad.png)
- [electron/scripts/dev.mjs](electron/scripts/dev.mjs)
- [electron/src/main/app-identity.test.ts](electron/src/main/app-identity.test.ts)
- [electron/src/main/app-identity.ts](electron/src/main/app-identity.ts)
- [electron/src/main/dev-bundle.test.ts](electron/src/main/dev-bundle.test.ts)
- [electron/src/main/index.ts](electron/src/main/index.ts)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [scripts/dev-backend.mjs](scripts/dev-backend.mjs)
- [scripts/setup.py](scripts/setup.py)
- [tests/backend/engines/test_omnivoice_gguf.py](tests/backend/engines/test_omnivoice_gguf.py)
- [tests/frontend/devBackend.test.mjs](tests/frontend/devBackend.test.mjs)
- [tests/test_app_version.py](tests/test_app_version.py)
- [tests/test_repo_data_locale_decoding.py](tests/test_repo_data_locale_decoding.py)
- [tests/test_setup_rocm_variant.py](tests/test_setup_rocm_variant.py)
- [tests/test_voicestudio_branding.py](tests/test_voicestudio_branding.py)
- [uv.lock](uv.lock)

</details>



This section provides a detailed tour of the VoiceStudio monorepo, describing the purpose and structure of its top-level directories, key development scripts, contributor guidance files, and important aspects of versioning and branding verification. It is intended for developers who want a comprehensive understanding of how the repository is organized and how to effectively work within it.

---

## 1. Repository Layout Overview

The VoiceStudio repository is structured as a full-stack monorepo containing multiple language ecosystems and components. Below is an annotated directory layout and description of each primary directory at the root:

```plaintext
VoiceStudio/
├── backend/                 # Python FastAPI backend API and core logic
│   ├── api/                 # FastAPI route handlers
│   ├── core/                # Configuration, constants, version info
│   ├── engines/             # TTS and ASR engine implementations (some lazily loaded)
│   └── services/            # Business logic for TTS engines, ASR, dubbing, audio DSP
├── electron/                # Electron desktop app codebase (TypeScript/React)
│   └── src/
│       ├── main/            # Electron main process: backend supervision, IPC, updater, runtime
│       ├── preload/         # Preload scripts exposing narrow IPC bridges to renderer
│       ├── renderer/src/    # React frontend application, features, i18n catalog
│       └── shared/          # Shared React pages, components, hooks, Zustand state store
├── native/                  # Rust-based native helper for desktop integration
├── deploy/                  # Dockerfile, docker-compose profiles, and container setup for headless deployment
├── docs/                    # User guides, installation, design documentation, release notes
├── scripts/                 # Build, release, tooling, and developer helper scripts
├── tests/                   # Pytest suite covering backend, frontend, and integration tests
├── bin/                     # Bundled binaries (e.g., `omnivoice-tts` C++ runtime)
```

**Key notes:**
- The **backend** directory contains the core FastAPI server with TTS/ASR engines implemented as service backends, many with lazy-loaded modules.
- The **electron** directory is the sole desktop and web UI. The legacy Tauri shell is fully removed as per project policy.
- **native/** hosts a Rust helper used by the Electron app for native OS integration.
- **deploy/** supports Docker and headless server deployments.
- **scripts/** contains developer scripts such as environment setup, port clearing, and dev server supervision.
- **tests/** span repo-wide tests including backend FastAPI endpoints and Electron frontend components.
- **bin/** stores native binaries used by subprocess-based TTS engines, such as the new OmniVoice GGUF C++ runtime.

This layout promotes modularity and clean separation of concerns across language boundaries and execution contexts.

Sources: `AGENTS.md:94-115`(), `CLAUDE.md:94-115`()

---

## 2. Development Scripts and Workflow

VoiceStudio includes several important scripts facilitating day-to-day backend and frontend development, as well as full-stack launches.

### 2.1 Backend Development Script: `dev:api`

This script launches the Python FastAPI backend server with a robust wrapper that supervises crashes and source reloads:

- `scripts/dev-backend.mjs` implements the wrapper for `bun run dev:api`.
- It runs the backend server via `uvicorn main:app` inside the `backend/` folder.
- When the backend process dies (OOM, crash, error), the wrapper:
  - Prints a large boxed exit banner with the exit code or signal indication.
  - Dumps the last 20 lines of the backend log file (`omnivoice.log`).
  - Provides OOM hints specific to the Linux platform.
  - Ensures crashes cause the entire dev stack to terminate to avoid endless loops.
- It owns Python source reloads to ensure `uvicorn`'s reload parent does not survive the backend worker crash and cause orphan ports.
- This setup greatly improves developer experience and debugging efficiency [scripts/dev-backend.mjs:1-167]().

### 2.2 Frontend Development Script: `dev:web`

- Launches the Electron React renderer dev server using Vite.
- The command `bun run dev:web` also runs the backend prep (`setup:api`), then launches backend and frontend concurrently.
- Runs on default ports (`localhost:3900` backend, `localhost:3901` frontend), with port cleaning on startup.

### 2.3 Full Stack Desktop Dev: `dev:desktop`

- Wraps both backend and Electron’s main/renderer dev mode.
- Suitable for local full app debugging with hot reload.

### 2.4 Other Important Scripts

| Script Name        | Description                                           |
|--------------------|-------------------------------------------------------|
| `setup:api`         | Runs `uv sync` and `python scripts/setup.py` to prepare Python deps before backend run. |
| `clear-dev-ports`   | Clears ports 3900 (backend) and 3901 (frontend) to resolve "port in use" issues on dev startup. |
| `smoke-test`        | Runs packaged Electron app startup, checks first-run consent, native bridge integration. |

### 2.5 Coordination of Environment and Versions

- The backend Python environment is automatically managed and synced by `uv` according to `uv.lock` (includes pinned torch/accelerate versions).
- The root `package.json` is the single source of truth for versioning (version 0.5.6 currently).
- The backend runtime version is dynamically resolved by reading installed package metadata or falling back to `pyproject.toml`. This prevents version drift bugs across components [backend/core/version.py:1-51]().
- Running `bun run setup:api` should be done before development to ensure dependencies are installed and synced.

Sources: `scripts/dev-backend.mjs:1-167`(), `package.json:7-37`(), `pyproject.toml:1-137`(), `backend/core/version.py:1-52`()

---

## 3. Contributor Guidance & Governance Documents

VoiceStudio enforces a set of carefully maintained documentation and policies to guide contributors and maintain project health.

### 3.1 CLAUDE.md (Constitution and Project Governance)

- Declares Electron as the sole supported desktop UI.
- Enforces strict cross-platform parity rules:
  - Default features must work identically on macOS/Windows/Linux.
  - Platform-only implementations must be opt-in toggles.
- Details project goals emphasizing a local-first, privacy-preserving architecture with explicit user consent for network usage.
- States the release policy: continuous-to-main development with manual, owner-approved version bumps [CLAUDE.md:1-36]().
  
### 3.2 AGENTS.md (Agent Rules for AI Usage and Merge Protocol)

- Defines strict merge protocols enforcing mandatory reviews, fresh integration against `main`, and well-tested PRs.
- Describes token economy principles for communication and reporting.
- Details code style and parity expectations, including i18n coverage and triage label usage.
- Enumerates shared reusable controls and project-localized UI components.
- Defines skills management for internal agents and issue trackers [AGENTS.md:1-69]().
  
### 3.3 `.github/CONTRIBUTING.md`

- Provides concrete developer setup instructions:
  - Recommended tools: Git, Bun, uv (Python env manager), Rust toolchain, ffmpeg.
  - Linux dependency package list.
  - Git clone, install, and run commands.
- Samples a minimal example of how to add a new TTS engine by subclassing `TTSBackend` inside `backend/services/tts_backend.py`.
- Explains testing requirements and suggests commands for backend and frontend tests.
- Retired Tauri shell is mentioned and new development is exclusively with Electron.
- Links to issues on GitHub and Discord community [`.github/CONTRIBUTING.md:1-180`]().

Sources: `CLAUDE.md:1-36`(), `AGENTS.md:1-70`(), `.github/CONTRIBUTING.md:1-180`()

---

## 4. Versioning Single Source of Truth and Branding Tests

VoiceStudio enforces a single source of truth (SSOT) for the application version at runtime and verifies branding consistency in CI.

### 4.1 Version SSOT via `backend/core/version.py`

- `APP_VERSION` reads from installed Python package metadata (the `omnivoice` package).
- If metadata is unavailable (e.g., non-installed source or frozen build), falls back to scanning the `pyproject.toml` file, looking for the version literal.
- The last fallback is a hardcoded version string `_FALLBACK_VERSION` synchronized with all version files in the repo.
- This prevents historic bugs where version displays drifted or showed stale values.
- The version is expected to be semver-compliant and match the root `package.json` version `0.5.6` [backend/core/version.py:1-51]().

### 4.2 Branding and Version Lockstep Tests

The test file `tests/test_voicestudio_branding.py` verifies:

- That the version string in `package.json`, `pyproject.toml`, and `backend/core/version.py` all match exactly.
- That visible branding assets (e.g., icons, About page components, favicon, splash screens) contain "VoiceStudio" and do not mistakenly use the upstream model name "OmniVoice".
- That package metadata URLs point to the VoiceStudio GitHub repo.
- That engine help messages refer to VoiceStudio, not upstream projects.
- That the Electron launch scripts remain clean of deprecated shells like Tauri.
- That UI icon rails have updated spacing and no legacy section captions.
- This file enforces the stable, uniform user-facing brand identity and version traceability across all repo consumers [tests/test_voicestudio_branding.py:1-123]().

Sources: `backend/core/version.py:1-52`(), `tests/test_voicestudio_branding.py:1-136`(), `tests/test_app_version.py:1-85`()

---

## 5. Natural Language to Code Entity Mapping Diagrams

To bridge conceptual understanding from system names used by developers to actual code entities, below are diagrams associating components and scripts with their directory locations and key classes/functions.

### 5.1 High-Level Component to Directory Mapping

```mermaid
graph TD
  A["VoiceStudio System"]
  A --> B["Backend: FastAPI REST API"]
  A --> C["Electron Desktop UI"]
  A --> D["Native Rust Helper"]
  A --> E["Deployment: Docker & Headless"]
  A --> F["Documentation & Tests"]
  A --> G["Dev Scripts & Tooling"]

  B --> B1["backend/"]
  C --> C1["electron/"]
  D --> D1["native/"]
  E --> E1["deploy/"]
  F --> F1["docs/, tests/"]
  G --> G1["scripts/, bin/, package.json scripts"]

  click B1 href "backend/api/"
  click C1 href "electron/src/"
```

**Explanation:**

- Backend FastAPI server resides under `backend/`.
- Electron app codes under `electron/`.
- Rust native helpers in `native/`.
- Deployment configurations in `deploy/`.
- Technical documentation and pytest tests under `docs/` and `tests/`.
- Dev scripts and CLI wrappers under `scripts/` and coordinated through `package.json` scripts.

---

### 5.2 Development Script Flow & Backend Supervision

```mermaid
sequenceDiagram
  participant DevRunner as bun run dev:api (scripts/dev-backend.mjs)
  participant uvicorn as uvicorn main:app
  participant Backend as VoiceStudio Backend (backend/)
  participant LogFile as omnivoice.log
  
  DevRunner->>uvicorn: spawn uvicorn process
  uvicorn->>Backend: runs FastAPI app
  Backend-->>uvicorn: serves API (e.g., /generate, /system/info)
  
  opt Backend crashes or OOM
    uvicorn-->>DevRunner: process exits with code/signal
    DevRunner->>LogFile: reads last 20 lines
    DevRunner->>Console: print boxed crash banner + log tail + OOM hints
    DevRunner->>uvicorn: restart uvicorn after delay or exit if repeated
  end
```

**Explanation:**

- The `dev:api` script (`scripts/dev-backend.mjs`) orchestrates starting and supervising the backend.
- It launches `uvicorn` with the API app.
- On backend crash, it prints detailed logs and may restart or terminate depending on crash frequency.
- This wrapper improves developer feedback during backend development cycles.

---

## Summary

This page detailed the full VoiceStudio monorepo layout and developer workflow essentials. Central points to remember:

- The monorepo holds multi-language stacks separated into clear directories: backend (Python API and engines), electron (desktop UI), native (Rust), tests, docs, scripts, and deployment support.
- Developer scripts improve live development with crash supervision (`dev:api`), frontend dev servers (`dev:web`), and full desktop dev (`dev:desktop`).
- Contributor guidance in `CLAUDE.md`, `AGENTS.md`, and `.github/CONTRIBUTING.md` enforce strict policies on releases, platform parity, code quality, and contribution protocols.
- Versioning uses a single source of truth from `package.json` and runtime resolver logic to avoid drift.
- Branding tests enforce consistent user-facing identity separate from upstream model names.
- The included mermaid diagrams map conceptual components to code entity directories and describe critical backend supervision workflow.

Together, these provide developers with a solid base for navigating the repo, running the app locally, contributing new features, and understanding key project conventions.

---

### Sources

- `AGENTS.md:1-70`  
- `CLAUDE.md:1-36`  
- `.github/CONTRIBUTING.md:1-180`  
- `scripts/dev-backend.mjs:1-167`  
- `package.json:7-37`  
- `pyproject.toml:1-137`  
- `backend/core/version.py:1-52`  
- `tests/test_voicestudio_branding.py:1-136`  
- `tests/test_app_version.py:1-85`

---

# Page: Key Concepts & Terminology

# Key Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [backend/api/routers/engines.py](backend/api/routers/engines.py)
- [backend/core/archetypes.py](backend/core/archetypes.py)
- [backend/migrations/versions/0007_rebuild_poisoned_design_instruct.py](backend/migrations/versions/0007_rebuild_poisoned_design_instruct.py)
- [backend/tests/test_archetypes.py](backend/tests/test_archetypes.py)
- [docs/engines/openai-compatible-asr.md](docs/engines/openai-compatible-asr.md)
- [docs/features.yaml](docs/features.yaml)
- [docs/superpowers/specs/2026-05-31-voice-gallery-design.md](docs/superpowers/specs/2026-05-31-voice-gallery-design.md)
- [notebooks/OmniVoice_Studio_Colab.ipynb](notebooks/OmniVoice_Studio_Colab.ipynb)
- [omnivoice/utils/voice_design.py](omnivoice/utils/voice_design.py)
- [tests/backend/api/test_engines_route_shape.py](tests/backend/api/test_engines_route_shape.py)
- [tests/backend/services/test_tts_backend_registry.py](tests/backend/services/test_tts_backend_registry.py)
- [tests/test_asr_openai_compat_877.py](tests/test_asr_openai_compat_877.py)
- [tests/test_colab_asr_setup.py](tests/test_colab_asr_setup.py)
- [tests/test_migration_0007_instruct_rebuild.py](tests/test_migration_0007_instruct_rebuild.py)
- [tests/test_no_hardcoded_cjk.py](tests/test_no_hardcoded_cjk.py)
- [tests/test_voice_design_instruct_heal.py](tests/test_voice_design_instruct_heal.py)

</details>



This page defines the core domain vocabulary and technical concepts used throughout the VoiceStudio codebase. It serves as a detailed technical reference for developers and engineers to understand how high-level voice synthesis and media processing features map to internal code entities, data flow, and implementation components.

---

## 1. Voice Entities & Archetypes

VoiceStudio manages and synthesizes voices using several interrelated concepts: **Voice Profiles**, **zero-shot cloning**, **Voice Design instruct strings**, and **Archetypes**. These form the basis of voice identity and generation control.

### Voice Profiles

A **Voice Profile** is the persistent unit of voice identity. It encapsulates all parameters and data needed by TTS engines to synthesize speech in a consistent voice. Profiles support two main creation paths:
- **Cloned voices** from audio references (i.e., embedding latent vectors derived from a sample recording)
- **Designed voices** from explicit descriptive parameters via natural language or categorized voice design sliders

Profiles are stored in a database table (`voice_profiles`) in SQLite and exposed through the backend REST API under `/profiles`. Their instruct strings are sanitized, healed, and resolved to engine-ready formats internally.

Key classes and files:
- `voice_profiles` table definition `[frontend/src/i18n/locales/en.json:169-172]()`
- Voice Profile creation paths in Electron UI and backend `[README.md:109-115]()`
- Voice Design instruct processing: sanitize, heal (`omnivoice/utils/voice_design.py`) `[tests/test_voice_design_instruct_heal.py:15-118]()`

### Zero-Shot Cloning

Zero-shot cloning allows creating a new voice profile by providing a short audio sample (a few seconds) without fine-tuning the model. The system extracts a speaker embedding, which controls the conditioned generation across diverse languages and expressions.

This is implemented in the OmniVoice model where an embedding network encodes the reference audio. The engine interface handles passing this embedding to the TTS backend transparently.

**Key references:**
- Zero-shot capability mentioned in README `[README.md:65-66]()`
- Supported by TTS engines like OmniVoice and MLX-Audio `[backend/api/routers/engines.py:40-118]()`

### Voice Design Instruct Strings

Voice Design instruct strings are textual parameterizations that describe voice attributes (gender, age, pitch, accent, style). These strings are:
- Sanitized to whitelist tokens (`sanitize_instruct`)
- Healed to recover from corrupted or legacy entries (`heal_design_instruct`)
- Generated either hand-crafted or dynamically by combining taxonomy tokens

Example instruct strings:  
`"female, young adult, high pitch, british accent"`

Voice Design tokens are mainly defined in `omnivoice/utils/voice_design.py`, which contains the taxonomy and valid vocabulary for instruct strings.

**Implementation notes:**
- The instruct strings feed directly into the TTS generate API as the conditioning text
- Archetypes embed instruct strings as templates for immediate synthesis

### Archetypes

**Archetypes** are curated, designed voice templates created from the voice-design taxonomy without cloning any real individual. They act as materializable sound profiles for quick use or preview.

Archetypes include:
- A hybrid gallery model with *Featured* hand-curated archetypes (~51)
- A full generated combinatorial set of plausible category combinations (hundreds)

They carry instruct strings describing voices using the taxonomy facets (gender, age, pitch, accents, dialects). They can be "materialized" into persistent VoiceProfiles.

**Key files and data flow:**
- Archetype catalog defined in `backend/core/archetypes.py` which loads voice design taxonomy `[backend/core/archetypes.py:1-150]()`
- Frontend exposes via `/archetypes` API and UI galleries

**Mermaid diagram: Voice Entities in Code**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["'A 30-year old British male'"]
        NL2["'Clone from my voice sample'"]
    end

    subgraph "CodeEntitySpace"
        VP_Design["VoiceProfile (Design) /profiles/design"]
        VP_Clone["VoiceProfile (Clone) /profiles/clone"]
        AR["Archetype Template /archetypes"]
        DB["SQLite: voice_profiles table"]
    end

    NL1 --> |"design request"| VP_Design
    NL2 --> |"clone request"| VP_Clone
    AR --> |"materialize to"| VP_Design
    VP_Design --> DB
    VP_Clone --> DB

    style NL1 fill:none,stroke-width:0
    style NL2 fill:none,stroke-width:0
    style VP_Design fill:none,stroke-width:0
    style VP_Clone fill:none,stroke-width:0
    style AR fill:none,stroke-width:0
    style DB fill:none,stroke-width:0

    classDef example fill:#fff,stroke:#000,stroke-width:1px;
    class NL1,NL2 example;
```

Sources: [README.md:60-97](), [backend/core/archetypes.py:1-150](), [tests/test_voice_design_instruct_heal.py:15-118]()

---

## 2. Engine Families & Sidecars

VoiceStudio supports multiple families of synthesis and recognition engines. Engines are registered in the backend and exposed via the `/engines` routes. Engine families segregate different modalities and backend implementations.

### Engine Families

- **TTS (Text-to-Speech):** OmniVoice (default), CosyVoice 3, VoxCPM2, IndexTTS2, MLX-Audio, MOSS-TTS, among others
- **ASR (Automatic Speech Recognition):** WhisperX (default), faster-whisper, sherpa-onnx, openai-compatible ASR, and more
- **LLM (Large Language Model):** Used primarily for translation, cinematic mode, and text refinement workflows

Each engine family is exposed via specialized registries implementing a shared interface. The active engine can be pinned via environment variables or changed via the UI.

### Sidecar Engines & Subprocess Backend

For reliability and compatibility, some TTS engines run as **sidecars** — isolated processes launched in virtual environments. Communication happens over a well-defined JSON wire protocol with:

- Length-prefixed JSON messages
- Heartbeats to detect liveness
- Cancellation and clean shutdown support

The `SubprocessBackend` base class abstracts this management. Sidecar engines have their own installation scripts (`sidecar_install.py`) which build isolated Python virtualenvs, download model weights, and register the backend.

This design allows multiple TTS backends to coexist without dependency conflicts or crashes taking down the main server.

Sources for sidecars and subprocess backend:  
- `backend/api/routers/engines.py` engine registry `[backend/api/routers/engines.py:1-169]()`
- `tests/backend/services/test_tts_backend_registry.py` test coverage and backend definitions `[tests/backend/services/test_tts_backend_registry.py:1-201]()`

### Routing & Health Checks

The backend APIs provide `/engines/{engine_id}/health` to check the liveness of sidecar processes or in-process backends. Loopback client checks prevent unauthorized usage.

This enables runtime engine health monitoring and dynamic fallback strategies when an engine becomes unavailable.

---

## 3. Dubbing Pipeline & Related Terminology

The **Dubbing Pipeline** supports converting video content with voice dubbing in another language. The pipeline includes:

- **Ingest:** Upload or URL-based ingestion with yt-dlp to extract audio
- **Transcription & Diarization:** ASR transcripts segmented by speaker turns
- **Translation Engines & Cinematic Mode:** Literal or LLM-based translations adapted for timing and lip-sync
- **Dub Generation:** Timed chunked TTS synthesis, with retry and caching
- **Mixing & Export:** ffmpeg-based muxing of synthetic audio with original video and subtitles

Key terms:
| Term                | Description                                           | Code/API Route               |
|---------------------|-------------------------------------------------------|-----------------------------|
| Ingest              | File upload or `yt-dlp` URL fetching                  | POST `/dub/upload`           |
| Diarization         | Speaker turn detection and assignment                 | Pyannote integration         |
| Cinematic Translation| LLM rewrite to fit timing slots                        | `dub_translate` API          |
| Timing Strategies   | Strict slot, smart-fit, stretch video modes            | Controlled by job settings   |
| Muxing              | Final ffmpeg mux of audio and video                    | ffmpeg subprocess usage      |

**Pipeline flow diagram**

```mermaid
graph LR
    Video["Source Video Input"] --> ASR["ASR / Diarization"]
    ASR --> Translate["Translation & Cinematic Mode"]
    Translate --> TTS["TTS Engine Synthesis"]
    TTS --> Mux["ffmpeg Mux & Export"]
    Mux --> Output["Final Dubbed Video"]

    style Video fill:none,stroke-width:0
    style ASR fill:none,stroke-width:0
    style Translate fill:none,stroke-width:0
    style TTS fill:none,stroke-width:0
    style Mux fill:none,stroke-width:0
    style Output fill:none,stroke-width:0
```

Sources: [README.md:80-83](), [frontend/src/i18n/locales/en.json:39-50]()

---

## 4. Watermarking & Audio I/O

### AudioSeal Watermarking

VoiceStudio embeds a robust invisible audio watermark (AudioSeal) into all synthetic speech outputs. This watermark enables identifying generated content for tracing and safety without audible artifacts.

The AudioSeal watermarking process integrates with the final audio post-processing pipeline and supports chunked streaming and prefetch for performance.

### Audio I/O and Post-Processing

Underlying audio is handled using:
- `torchaudio` gates for waveform processing
- `ffmpeg_utils` for validated conversions and container formats
- Mastering and normalization presets (loudness targets)
- Post-processing to ensure mono output sample formats compatible with engines

Together, these utilities ensure high-quality, consistent output audio with traceable provenance.

Sources: [README.md:131-143](), [backend/api/routers/engines.py:1-169]()

---

## 5. Remote Workers & Distributed Compute

VoiceStudio can scale compute using **Remote GPU workers** exposing gRPC v1 protocols. The backend manages:

- Worker registry, scheduler, and executor
- Secure TLS communication and key management
- Artifact and model upload/download coordination
- Job routing and migration for load balancing

These remote workers allow GPU-intensive TTS or ASR tasks to be performed off-device while preserving local-first UX.

---

## Summary Table of Key Terminology

| Term                    | Definition & Role                                            | Related Code Entities / Files                              |
|-------------------------|-------------------------------------------------------------|------------------------------------------------------------|
| Voice Profile           | The persistent voice identity—cloned or designed            | `voice_profiles` DB table, `/profiles` REST routes         |
| Zero-Shot Cloning       | Voice cloning from short audio w/o fine-tuning               | OmniVoice embedding, TTS engine conditioning                |
| Voice Design instructs  | Natural language strings describing voice aspects           | `omnivoice/utils/voice_design.py`, sanitizers, healers     |
| Archetype               | Predefined voice templates from taxonomy                     | `backend/core/archetypes.py`, `/archetypes` APIs           |
| Engine Families         | Groupings of TTS/ASR/LLM engines by capabilities            | `backend/api/routers/engines.py`, `services/tts_backend.py`|
| Sidecar Engines         | TTS backends running isolated in subprocesses               | `SubprocessBackend` class, `sidecar_install.py` scripts    |
| Watermarking (AudioSeal)| Invisible audio watermark embedded in generated speech      | `audioseal` watermarking utilities                          |
| Dubbing Pipeline        | Multi-stage pipeline for timed video dubbing                 | `/dub/*` endpoints, ffmpeg integration                      |
| Remote Workers          | Distributed GPU compute workers                                | `backend/worker/` gRPC protocol and pools                   |

---

## Additional Mermaid Diagram: Bridging Natural Language Terms to Code Entities

```mermaid
graph TD
    subgraph "Natural Language / UX Layer"
        NL_VoiceDesign["Voice Design instruct string"]
        NL_VoiceClone["Voice Cloning (audio sample)"]
        NL_Archetype["Archetype template"]
        NL_Dubbing["Dubbing pipeline (video/audio workflows)"]
        NL_Watermark["Invisible AudioSeal watermark"]
    end

    subgraph "Code Implementation Layer"
        Code_VP["VoiceProfile class & DB 'voice_profiles' table"]
        Code_Instruct["sanitize_instruct, heal_design_instruct (omnivoice/utils/voice_design.py)"]
        Code_Arch["backend/core/archetypes.py"]
        Code_TTSBackend["services.tts_backend SubprocessBackend subclasses"]
        Code_DubAPI["backend/api/routers/dub.py + ffmpeg utils"]
        Code_AudioSeal["audioseal watermark embedder & detector"]
    end

    NL_VoiceDesign -- "instruct string ➔" --> Code_Instruct
    NL_VoiceClone -- "audio sample + embed ➔" --> Code_VP
    NL_Archetype -- "template dict ➔" --> Code_Arch
    NL_Dubbing -- "upload, transcribe, translate, generate ➔" --> Code_DubAPI
    NL_Watermark -- "watermark embed & detect ➔" --> Code_AudioSeal

    Code_VP -- "stores profiles used by" --> Code_TTSBackend
    Code_Arch -- "materialize profiles in" --> Code_VP
```

---

# Sources

- `README.md` lines 1-137 (project overview, voice profiles, zero-shot)  
- `backend/api/routers/engines.py` lines 1-169 (engine family registry, health, backend)  
- `backend/core/archetypes.py` lines 1-150 (archetype definitions and vocab loading)  
- `tests/backend/services/test_tts_backend_registry.py` lines 1-201 (engine backend registration, availability)  
- `tests/test_voice_design_instruct_heal.py` lines 1-119 (sanitization and healing of voice design instruct)

---

# Page: Backend Core

# Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/api/routers/settings.py](backend/api/routers/settings.py)
- [backend/api/routers/system.py](backend/api/routers/system.py)
- [backend/api/schemas.py](backend/api/schemas.py)
- [backend/main.py](backend/main.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [docs/STRUCTURE.md](docs/STRUCTURE.md)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [tests/fixtures/api_routes.txt](tests/fixtures/api_routes.txt)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_hf_mirror_settings.py](tests/test_hf_mirror_settings.py)
- [tests/test_llm_providers_router.py](tests/test_llm_providers_router.py)
- [tests/test_router_smoke.py](tests/test_router_smoke.py)
- [tests/test_sidecar_stdout_isolation_1428.py](tests/test_sidecar_stdout_isolation_1428.py)
- [tests/test_structure_doc.py](tests/test_structure_doc.py)

</details>



The VoiceStudio backend is a high-performance Python application built on **FastAPI**. It serves as the core orchestration layer behind the user interface, managing the lifecycle of AI-driven TTS (Text-to-Speech) and ASR (Automatic Speech Recognition) engines, coordinating GPU and CPU resource pools, interacting with the database layer, handling configuration, and addressing cross-cutting concerns such as error diagnostics and hardware detection.

The backend is designed for **local-first** operation, maintaining voice profiles, recordings, and synthesis data strictly on the user’s machine while enabling concurrency and robustness through a service-oriented architecture and a resilient GPU worker management system.

---

### System Architecture Overview

At a high level, the backend consists of a FastAPI application (`backend/main.py`) that registers a broad suite of HTTP and WebSocket API routers. It centrally manages:

- A **resilient GPU pool** and CPU pool for concurrent model inference [backend/services/model_manager.py:95-110]()  
- Engine registries and adapter layers for TTS and ASR engines supporting flexible engine substitution [backend/services/tts_backend.py:1-100](), [tests/test_engines.py:11-130]()  
- Access to an embedded **SQLite database** for persistent storage of profiles, history, and configuration [backend/core/db.py] (referenced here from child pages)  
- Configuration and hardware probing, including CUDA, MPS, CPU, and fallback detection routines [backend/api/routers/system.py:38-175]()  
- Cross-cutting infrastructure such as error classification, diagnostics, HF token and setting persistence, and self-healing

The following diagram maps the backend's major system names to their primary code entities and data flows:

```mermaid
%% Title: Backend System to Code Entity Overview
graph TD
    subgraph "FastAPI App [backend/main.py]"
        APIRouters["API Routers"]
        ModelMgr["Model Manager\n[services/model_manager.py]"]
        TTSReg["TTS Registry\n[services/tts_backend.py]"]
        ASRReg["ASR Registry\n[services/asr_backend.py]"]
        ConfigSys["Config & Settings\n[api/routers/settings.py, system.py]"]
    end

    subgraph "Resource Pools & DB"
        GPool["ResilientGpuPool\n[services/model_manager.py]"]
        CPool["GuardedCpuPool\n[services/model_manager.py]"]
        SQLiteDB["SQLite DB\n[core/db.py]"]
    end

    subgraph "Engine Sidecars / Subprocesses"
        OV["OmniVoice Backend\n(native)"]
        WX["WhisperX (ASR subprocess)"]
        KT["KittenTTS Sidecar"]
    end

    APIRouters --> ModelMgr
    ModelMgr --> GPool
    ModelMgr --> CPool
    ModelMgr --> TTSReg
    ModelMgr --> ASRReg
    APIRouters --> SQLiteDB
    ModelMgr --> OV
    GPool --> WX
    GPool --> KT
    APIRouters --> ConfigSys
```

This architecture enables modular extension, resource isolation, and effective runtime management.

Sources: [backend/main.py:1-120](), [backend/services/model_manager.py:95-110](), [backend/services/tts_backend.py:1-100](), [backend/api/routers/system.py:1-170]()

---

## Application Lifecycle & GPU Worker Pool

The backend starts with a clear startup sequence encapsulated by a lifespan context manager. During startup, it performs hardware discovery and initializes the GPU worker pool (`ResilientGpuPool`) and CPU thread pool.

Key characteristics of the GPU pool implementation include:

- **Admission control** controlling the number of concurrent GPU jobs based on GPU VRAM capacity, preventing the common silent crashes from CUDA "illegal memory access" on smaller cards by budgeting about **5 GB VRAM per job** [backend/services/model_manager.py:97-108]().
- **Heartbeat and timeout extensions** to protect long-running render tasks and proactively restart or self-heal wedged threads.
- **Lazy import of heavy dependencies** such as `torch` and `omnivoice` modules to speed up initial HTTP readiness and health checks [backend/services/model_manager.py:12-29]().
- **Custom thread pools** (`GuardedCpuPool`) that wrap Python `ThreadPoolExecutor` to handle subtle asyncio edge cases, particularly around bare `StopIteration` exceptions caused by certain TTS engine generator coroutines throwing errors [backend/services/model_manager.py:110-152]().

This system-level orchestration protects the backend from common native traps, optimizes concurrency, and maintains responsiveness of health endpoints during heavy workloads.

For comprehensive coverage, see [Application Lifecycle & GPU Worker Pool](#2.1).

Sources: [backend/services/model_manager.py:12-152](), [backend/main.py:10-120]()

---

## TTS Engine Registry & Adapter Layer

VoiceStudio supports a flexible, pluggable TTS backend system via the `TTSBackend` abstract base class. The active backend is dynamically resolved via environment variables (`OMNIVOICE_TTS_BACKEND`) or user preferences, hiding complexity from callers.

The core features include:

- A uniform interface (`generate(...)`) for all engines returning a 1-channel tensor at a specified sample rate; streaming support is deferred [backend/services/tts_backend.py:15-32]().
- Redaction of HuggingFace tokens from error messages for security [backend/services/tts_backend.py:37-60]().
- Automatic retry logic for HuggingFace Hub transient network errors and refreshed clients to enhance stability during model downloads [backend/services/tts_backend.py:90-161]().
- Engines shipped by default:
  - **OmniVoice**: The main diffusion TTS model, defaulted for quality and robustness, running at 24 kHz.
  - **VoxCPM2**: Higher-fidelity 48 kHz engine requiring a minimum version with clear install hints.
  - **MossTTSNano**, **PocketTTS**, **MLXAudio**: Models optimized for various languages, CPUs, or platforms.
- Engine availability checks surface actionable messages for the UI, including upgrade hints and install instructions to reduce user friction [tests/test_engines.py:11-130]().

The registry centralizes engine capabilities and readiness state, enabling the `/engines` API endpoint to report structured information about installed and available engines to the frontend.

For detailed information, see [TTS Engine Registry & Adapter Layer](#2.2).

Sources: [backend/services/tts_backend.py:1-162](), [tests/test_engines.py:11-130](), [CHANGELOG.md:35-36]()

---

## ASR Engine & Transcription

The backend implements ASR workflows around the `ASRBackend` abstraction. The primary ASR backend is **WhisperX**, offering timestamped transcription and diarization, with other backends such as `faster-whisper` and PyTorch Whisper variants available.

Important architectural notes:

- CPU/GPU resource allocation and subprocess isolation protect the backend API from crashes due to ASR model OOM or native faults [backend/main.py:90-110]().
- Admission control and error handling around ASR jobs help maintain service stability.
- Forced alignment, diarization, and concurrent transcription are supported — these advanced features enable the dubbing pipeline and real-time capture.
- Workers and ASR adapters support layered fallback, such as OpenAI-compatible ASR providers.

For exhaustive coverage, see [ASR Engine & Transcription](#2.3).

Sources: [backend/main.py:90-110](), [CHANGELOG.md:53-55]()

---

## Database, Migrations & Storage

VoiceStudio uses an embedded **SQLite** database to persist user data and application state. The database features Write-Ahead Logging (WAL) for improved concurrency.

The database schema includes tables for:

- Voice Profiles (clones and designs)  
- Generation History (metadata about generated audio clips)  
- Dub History (video dubbing project states)  
- MCP Client Bindings (mapping remote agents to voices)  

The system supports atomic, repeatable Alembic migrations with dual-path upgrades ensuring that fresh installs and upgrade paths converge on a consistent schema [backend/core/db.py].

The data directory layout and storage permissions are carefully managed for security and ease of backup.

For full details, see [Database, Migrations & Storage](#2.4).

Sources: [backend/core/db.py:15-179]()

---

## Error Classification, Diagnostics & Self-Healing

The backend implements a nuanced **failure taxonomy** to avoid opaque generic errors:

- Errors are classified using `failure.py` to identify actionable causes such as GPU Out-of-Memory (OOM), Windows paging file exhaustion, or transient network errors [tests/test_generation_audio_guard.py:1-120]().
- Diagnostic bundles can be generated for problem reporting, capturing classified errors, logs, and recent events.
- Self-healing mechanisms include model cache repair stages (resume and force), backend forced restarts on wedged GPU threads, and logging frameworks that redact secrets like HF tokens from error messages.
- Detailed error evidence is surfaced to clients without leaking sensitive data, enabling better user guidance and support.

The following diagram illustrates the classification flow bridging raw exceptions to user-facing advice:

```mermaid
%% Title: Error Classification Flow
graph TD
    RawException["Raw Exception"]
    Classifier{"Classifier Logic\n[failure.py]"}
    CUDAOOM["CUDA OOM Detected"]
    PAGEERR["Windows Pagefile Exhausted"]
    HFNET["HF Network/Download Error"]
    NANERR["NaN/Inf Audio Sanitization"]
    UNKNOWN["Unknown Errors"]

    RawException --> Classifier
    Classifier -- "CUDA OOM" --> CUDAOOM
    Classifier -- "WinError 1455" --> PAGEERR
    Classifier -- "HF Connectivity" --> HFNET
    Classifier -- "Audio NaN/Inf" --> NANERR
    Classifier -- "Otherwise" --> UNKNOWN

    CUDAOOM --> |"Suggest 'Flush Memory'"| Advice1["User Advice"]
    PAGEERR --> |"Suggest 'Increase Paging File'"| Advice2["User Advice"]
    HFNET --> |"Reset & Retry HF Client"| Advice3["Automatic Retry"]
    NANERR --> |"Sanitize Audio Output"| Advice4["Silent Fix"]
```

For in-depth information, see [Error Classification, Diagnostics & Self-Healing](#2.5).

Sources: [tests/test_generation_audio_guard.py:1-120](), [backend/services/tts_backend.py:107-127](), [backend/api/routers/generation.py:110-130]()

---

## Settings, Preferences & Hardware Detection

The backend provides API routes for:

- Managing persistent **settings and preferences**, including encrypted storage of Hugging Face API tokens and user profile preferences. These routes are guarded by an admin key or loopback access for security [backend/api/routers/settings.py:1-160]().
- Detection and reporting of hardware capabilities such as CUDA GPUs, Apple Silicon MPS, and CPU models, including fallback detection through OS commands for GPU names [backend/api/routers/system.py:50-170]().
- Performance profiles allowing selection among speed/quality trade-offs and automatic device-aware tuning.
- Integration with external services such as Tailscale networking and LLM providers.

These configuration and hardware discovery functions help tailor the backend’s behavior dynamically based on the runtime environment.

For complete coverage, see [Settings, Preferences & Hardware Detection](#2.6).

Sources: [backend/api/routers/settings.py:1-160](), [backend/api/routers/system.py:30-170]()

---

# Child Pages

For detailed exploration of each aspect of the backend core, refer to these child pages:

- [Application Lifecycle & GPU Worker Pool](#2.1)  
- [TTS Engine Registry & Adapter Layer](#2.2)  
- [ASR Engine & Transcription](#2.3)  
- [Database, Migrations & Storage](#2.4)  
- [Error Classification, Diagnostics & Self-Healing](#2.5)  
- [Settings, Preferences & Hardware Detection](#2.6)  

This high-level overview maps the backend core’s logical components to concrete implementation files and patterns, providing readers a scaffold before delving into the detailed child pages.

---

# Summary Table: Natural Language Space → Code Entity Mapping

| Concept                                | Code Entity / Location                               | Notes                          |
|--------------------------------------|-----------------------------------------------------|--------------------------------|
| FastAPI backend app entrypoint       | `backend/main.py`                                   | Lifespan hooks, router mounts  |
| Model Manager & GPU/CPU pools         | `backend/services/model_manager.py`                | `ResilientGpuPool`, `GuardedCpuPool` |
| TTS Engine Registry & Adapters       | `backend/services/tts_backend.py`                   | `TTSBackend` ABC, backend selection logic |
| ASR Engine Registry                   | `backend/services/asr_backend.py` (not shown here) | ASRBackend ABC, WhisperX, etc. |
| SQLite DB & schema                   | `backend/core/db.py`                                 | Schema + migration routines    |
| Settings, prefs, HF token management | `backend/api/routers/settings.py`                    | API routes for prefs, tokens   |
| Hardware detection & system info     | `backend/api/routers/system.py`                      | GPU/CPU detection logic        |
| Error classification & handling      | `backend/failure.py` (discussed) + guards in APIs  | Catch common issues & self-heal|

---

This page provides the backbone understanding of the VoiceStudio backend’s core, setting the foundation for developers to explore the detailed child pages below.

Sources:  
[backend/main.py:1-120](), [backend/services/model_manager.py:1-152](), [backend/services/tts_backend.py:1-162](), [backend/api/routers/system.py:1-170](), [backend/api/routers/settings.py:1-160](), [tests/test_generation_audio_guard.py:1-120](), [tests/test_engines.py:11-130]()

---

# Page: Application Lifecycle & GPU Worker Pool

# Application Lifecycle & GPU Worker Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/core/error_journal.py](backend/core/error_journal.py)
- [backend/core/failure.py](backend/core/failure.py)
- [backend/core/parent_liveness.py](backend/core/parent_liveness.py)
- [backend/main.py](backend/main.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [tests/backend/core/test_parent_liveness.py](tests/backend/core/test_parent_liveness.py)
- [tests/test_cold_load_exclusion_2394.py](tests/test_cold_load_exclusion_2394.py)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_failure_classify.py](tests/test_failure_classify.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_host_memory_failure_2462.py](tests/test_host_memory_failure_2462.py)
- [tests/test_model_load_extends_generate_budget.py](tests/test_model_load_extends_generate_budget.py)

</details>



This page provides a detailed technical overview of the backend application lifecycle as implemented in `backend/main.py`, focusing on startup phases, router registration, static mounts, and background tasks. It also thoroughly documents the GPU and CPU worker pools managed by `services/model_manager.py`, including admission control, heartbeat-extended timeouts, pool self-healing, and model load exclusion to prevent concurrent native model loads. The goal is to illustrate how the system achieves reliability, performance, and responsiveness while managing heavy ML workloads on GPUs.

---

## Backend Startup & Lifespan Management

### Entry Point & Environment Setup

The primary backend entrypoint is `backend/main.py`. It performs several vital preparations before FastAPI app initialization:

- **Path insertion:** Ensures the `backend/` directory is on `sys.path` for stable imports of project modules regardless of working directory or invoke pattern [backend/main.py:4-11]().
  
- **Crash fault reporting:** Enables fault handlers early to capture native signals even during importing heavy ML packages like Torch, improving crash diagnostics on ARM and other CPUs [backend/main.py:12-17]().

- **Supervision:** Supports launching this script with a `--supervise` argument to enable nested operation supervisors that dispatch control quickly before heavy imports [backend/main.py:22-26]().

- **Windows subprocess patching:** On Windows, patches `subprocess.Popen` to prevent console windows flashing for subprocesses (e.g., `ffmpeg`, sidecars) to improve user experience [backend/main.py:36-45](). 

- **Windows async socket accept guard:** Installs a patch on asyncio on Windows to rearm accept sockets after ephemeral transient errors (e.g., WinError 64) to avoid silent frontier listening stoppages [backend/main.py:46-56]().

- **Editable install fallback:** Implements a safeguard that ensures the local `omnivoice` package is importable even if the editable install is missing or broken. This fallback aids model-loading self-healing [backend/main.py:57-66]().

- **Torch behavior:** On Windows, disables `torch.compile` and related dynamic compilation for improved stability given Triton's unavailability [backend/main.py:67-77]().

- **Console CTRL handler:** Disables Intel Fortran runtime console CTRL handlers on Windows to avoid aborts triggered by window-close events, enabling graceful shutdown [backend/main.py:78-86]().

- **Safe stdio wrapping:** Wraps stdout/stderr in a safe wrapper that swallows `BrokenPipeError` globally if the parent desktop shell crashes or detaches, ensuring silent model-load progress bars and logs don't kill the backend process [backend/main.py:87-119]().

- **Environment loading:** Uses `dotenv` to load environment variables from `.env` files in the backend and project root directories early before other imports for consistent configuration overrides [backend/main.py:120-132]().

### FastAPI Lifespan Integration

The backend uses a FastAPI lifespan manager to coordinate startup and shutdown lifecycle callbacks, which handle critical singletons and shared services such as:

- Initialization of the **Resilient GPU Pool** and CPU thread pool.
- Database connections and schema migrations.
- Background task spawning, e.g., sidecar idle reapers.

This approach ensures that components are correctly wired and cleaned up as the application enters and exits its runtime context, allowing external supervisors (like the Electron shell) to launch, monitor, and gracefully terminate the backend [backend/main.py](), [backend/services/model_manager.py](). 

---

## Router Registration & Static Mounts

Upon startup the backend registers multiple FastAPI routers and mounts static assets. These handle the comprehensive API surface exposed to the Electron frontend and other clients:

- **Routers:** Modular router files define routes for generation, profiles, archetypes, audio serving, diagnostics, settings, transcriptions, dubbing, batch jobs, and more [backend/api/routers/generation.py]().

- **Static Mounts:** Static content such as avatars, voices, and outputs are mounted under `/static` or equivalent paths with proper access control and caching policies [backend/api/routers/generation.py:40-130](). 

- **Background Tasks:** Auxiliary tasks such as periodic sidecar reaping, cache maintenance, and model preload run in the background, coordinated by the lifespan manager [backend/services/subprocess_backend.py]().

The backend's FastAPI instance is thus a fully functioning HTTP+WebSocket server ready to serve all frontend requests and system workflows.

---

## GPU and CPU Worker Pools

### Overview

The model serving architecture delegates compute-heavy tasks to configurable GPU and CPU worker pools, managed primarily by `services/model_manager.py`. These pools:

- Ensure safe, serialized access to limited GPU VRAM resources.
- Provide CPU workers for fallback or light-weight workloads.
- Employ mechanisms for heartbeats, progress admission control, job timeouts, and auto-restarts.

### GPU Worker Pool: `ResilientGpuPool`

The `ResilientGpuPool` class encapsulates the GPU thread pool with several advanced features:

- **Dynamic sizing based on VRAM:** The pool size is computed based on the available GPU VRAM and a per-job estimated VRAM footprint (_GPU_VRAM_PER_JOB_GB = 5.0 GB) [backend/services/model_manager.py:99-110]().

- **Admission Control:** Before queuing a new job, the pool checks available VRAM and currently running workers to prevent overcommit that triggers CUDA illegal memory access failures. On ≤10GB GPUs, only 1 worker is allowed concurrently; larger GPUs can scale up to 4 workers [backend/services/model_manager.py:107-110]().

- **Self-healing:** The pool detects wedged or crashed workers through heartbeat timeouts and refreshes or resets them automatically during new job submissions [backend/services/model_manager.py:4000+ sections, inferred].

- **Timeout Extensions:** Worker jobs that report progress via heartbeat signals (e.g., `report_generate_progress()`) can receive time budget extensions, preventing premature termination of long-running but active jobs [backend/api/routers/generation.py:50-80]().

- **StopIteration Guard:** Wrapped workers prevent bare `StopIteration` exceptions from escaping into asyncio futures, which otherwise cause silent indefinite hangs in the event loop. Such generator-end failures are converted into `WorkerStopIteration` for normal error propagation [backend/services/model_manager.py:110-146]().

### CPU Worker Pool: `_GuardedCpuPool`

The CPU thread pool is a customized subclass of `ThreadPoolExecutor`, featuring the same StopIteration guard and similar task dispatch semantics as the GPU pool but without tight resource admission control [backend/services/model_manager.py:147-160]().

CPU workers handle less VRAM-constrained workloads and fallback computations.

### Model Load Synchronization & Exclusion

VoiceStudio must avoid concurrent native loads of the same memory-heavy models (e.g., the `OmniVoice` TTS model) because overlapping native calls cause fatal memory violations and crashes, especially on Windows [tests/test_cold_load_exclusion_2394.py]().

To enforce this:

- A dedicated synchronization lock `_model_load_thread_lock` serializes native model loads across all routes, including startup warmup preloads and incremental on-demand generation calls.

- The pool worker threads respect this lock to exclude concurrent loads, ensuring a single unified loaded model instance.

This locking is critical in preventing rare but catastrophic crashes caused by simultaneous GPU model initialization.

---

## Data Flow & Execution Diagrams

### 1. Natural Language → Code Entity Flow Bridging

This diagram maps the "generation request" flow from its natural language origin to the internal code entities bridging FastAPI, model manager, and the GPU pool worker thread execution:

```mermaid
flowchart TD
  A["User clicks 'Generate' in Electron UI"]
  B["FastAPI route POST /generate (generation.py)"]
  C["Call to run_on_gpu_pool_guarded (model_manager.py)"]
  D["_ResilientGpuPool submits job to thread pool"]
  E["Worker thread runs _guard_stopiteration wrapper"]
  F["TTSBackend.generate → OmniVoiceBackend"]
  G["Heartbeat liveness: report_generate_progress()"]
  H["Job Budgeting and Timeout Tracking"]
  I["Error classification and self-healing triggers"]

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
```

This shows how the frontend triggers backend logic all the way down to guarded GPU pool execution and progress-based budgeting. The heartbeat signals feed timeout extensions and reset detection.

---

### 2. Backend Application & Worker Pools Organization

This diagram illustrates the key backend processes and threads, showing how FastAPI interacts with worker pools and subprocess sidecars:

```mermaid
flowchart LR
  subgraph Backend_FastAPI_Process
    M["Main Event Loop Thread"]
    GPU["_ResilientGpuPool Thread Pool"]
    CPU["_GuardedCpuPool Thread Pool"]
  end

  subgraph Engine_Sidecars
    S1["IndexTTS Sidecar Process"]
    S2["ASR Sidecar Process (e.g. faster-whisper)"]
  end

  subgraph Background
    R["reap_idle_sidecars Thread"]
  end

  M -->|run_in_executor| GPU
  M -->|run_in_executor| CPU
  GPU -- Wire Protocol (stdin/stdout) --> S1
  CPU -- Wire Protocol --> S2
  R -- Checks sidecars idle timeouts and sends shutdown signals --> S1
  R -- Checks sidecars idle timeouts and sends shutdown signals --> S2
```

This depicts the main Python backend's event loop dispatching compute jobs into isolated thread pools, which in turn communicate with engine subprocesses (isolated sidecars) using defined wire protocols. The background reaper thread manages sidecar lifecycle by shutting down idle sidecars.

---

## Key Functions and Classes

### `backend/main.py`

- **`enable_fault_handler()`**: Installs handlers to catch native signals for crash diagnostics [backend/main.py:12-17]().

- **Windows patches**: `_install_no_window()` and `_install_accept_guard()` to prevent console window flicker and socket accept stalls [backend/main.py:36-56]().

- **`ensure_omnivoice_importable()`**: Fixes broken editable installs to allow import of core ML packages at runtime [backend/main.py:57-66]().

- **Lifespan startup**: Coordinates pool instantiation and router mounting on FastAPI app startup.

### `services/model_manager.py`

- **`ResilientGpuPool`** (Singleton `_gpu_pool`):
  - Manages GPU thread workers with admission control based on available VRAM.
  - Timeout extension via heartbeat signals.
  - Crash and wedged-worker detection for automatic pool reset.
  - Wraps worker calls via `_guard_stopiteration` to catch fatal silent hangs.
  - Serializes native model loads to prevent concurrent init crashes.
  
- **`_GuardedCpuPool`**: Thread pool executor subclass mirroring StopIteration guarding behavior of GPU pool [backend/services/model_manager.py:147-160]().

- **`run_on_gpu_pool_guarded(fn, timeout)`**: Dispatches the TTS generation workload guarded against worker deadlock and with progress-based budgets [backend/services/model_manager.py]().

### Admission Control Logic

Admission control calculates the number of GPU workers:

- Uses a headroom model of 5 GB per job.
- Caps the pool at 4 workers arbitrarily to avoid contention.
- Automatically adjusts depending on detected total and free VRAM [backend/services/model_manager.py:99-110]().

---

## Background Tasks and Services

- **Sidecar idle reaping**: (referenced in `backend/services/subprocess_backend.py`) a background thread runs every 30 seconds, enumerates live subprocess backends, and shuts down those idle past a timeout (default 300 seconds). This process is critical to free GPU/CPU memory consumed by rarely used sidecars [backend/services/subprocess_backend.py:105-145]().

- **Heartbeat timeouts:** The GPU pool receives periodic progress reports from running jobs and grants additional time budget extensions to keep long jobs alive.

---

## Summary of Important Code Entities

| Concept | Code Entity | File & Lines |
|---------|-------------|--------------|
| Backend Entrypoint | `backend/main.py` (start) | [backend/main.py:1-138]() |
| GPU Worker Pool Class | `ResilientGpuPool` | [backend/services/model_manager.py:100-400]() |
| CPU Worker Pool Class | `_GuardedCpuPool` | [backend/services/model_manager.py:147-160]() |
| StopIteration Guard | `_guard_stopiteration` decorator/function | [backend/services/model_manager.py:135-146]() |
| GPU Task Dispatch | `run_on_gpu_pool_guarded` function | [backend/services/model_manager.py:375-425]() (incomplete excerpt) |
| Sidecar Idle Reaper Thread | Background function in subprocess backend | [backend/services/subprocess_backend.py:100-145]() |
| Generation API route | FastAPI router `generation.py` | [backend/api/routers/generation.py:40-130]() |

---

# Appendix: Partial Mermaid Diagram for GPU Admission Control Logic

```mermaid
stateDiagram-v2
    [*] --> Check_VRAM
    Check_VRAM --> Admit_Job: Sufficient free VRAM
    Check_VRAM --> Reject_Job: Insufficient VRAM
    Admit_Job --> Dispatch_Worker
    Dispatch_Worker --> Running
    Running --> Heartbeat_Received: Progress update
    Running --> Timeout_Expired: No progress
    Heartbeat_Received --> Extend_Timeout: Grant budget extension
    Timeout_Expired --> Pool_Reset: Mark worker wedged
    Pool_Reset --> Check_VRAM
```

---

**Sources:**  
- [backend/main.py:1-132]()  
- [backend/services/model_manager.py:90-160]()  
- [backend/services/model_manager.py:375-425]() (partial, inferred from context)  
- [backend/api/routers/generation.py:40-130]()  
- [backend/services/subprocess_backend.py:100-145]()  
- [tests/test_cold_load_exclusion_2394.py]()  
- [tests/test_generation_audio_guard.py]()

---

# Page: TTS Engine Registry & Adapter Layer

# TTS Engine Registry & Adapter Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/engines.py](backend/api/routers/engines.py)
- [backend/engines/audiocpp/__init__.py](backend/engines/audiocpp/__init__.py)
- [backend/engines/audiocpp/bootstrap.py](backend/engines/audiocpp/bootstrap.py)
- [backend/migrations/versions/0007_rebuild_poisoned_design_instruct.py](backend/migrations/versions/0007_rebuild_poisoned_design_instruct.py)
- [backend/services/engine_env.py](backend/services/engine_env.py)
- [backend/services/engine_routing.py](backend/services/engine_routing.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/test_archetypes_api.py](backend/tests/test_archetypes_api.py)
- [backend/tests/test_community.py](backend/tests/test_community.py)
- [backend/tests/test_shutdown_state_isolation.py](backend/tests/test_shutdown_state_isolation.py)
- [docs/engines/README.md](docs/engines/README.md)
- [docs/engines/audio-cpp.md](docs/engines/audio-cpp.md)
- [omnivoice/utils/voice_design.py](omnivoice/utils/voice_design.py)
- [tests/backend/api/test_engines_route_shape.py](tests/backend/api/test_engines_route_shape.py)
- [tests/backend/services/test_audiocpp_backend.py](tests/backend/services/test_audiocpp_backend.py)
- [tests/backend/services/test_tts_backend_registry.py](tests/backend/services/test_tts_backend_registry.py)
- [tests/test_compile_fallback.py](tests/test_compile_fallback.py)
- [tests/test_migration_0007_instruct_rebuild.py](tests/test_migration_0007_instruct_rebuild.py)
- [tests/test_torch_compile_gate.py](tests/test_torch_compile_gate.py)
- [tests/test_torch_compile_path_gate.py](tests/test_torch_compile_path_gate.py)
- [tests/test_under_provisioned_gpu_budget_1804.py](tests/test_under_provisioned_gpu_budget_1804.py)
- [tests/test_voice_design_instruct_heal.py](tests/test_voice_design_instruct_heal.py)

</details>



The TTS Engine Registry and Adapter Layer form a crucial abstraction in VoiceStudio, unifying the diverse Text-to-Speech (TTS) engines under a consistent, pluggable interface. This layer allows the system to:

- Abstract away hardware-specific optimizations and capabilities (e.g., CUDA, MPS, CPU).
- Manage environment-specific dependencies and isolation strategies such as in-process vs subprocess execution.
- Provide a centralized registry for engines, exposing their availability, capabilities, and environment state.
- Interface via the `/engines` API route for UI-driven engine selection and diagnostics.
- Route engine usage dynamically based on host capabilities and performance profiles.

This page gives a high-level overview of the core components in the adapter layer, including the `TTSBackend` abstract base class, the registry, engine routing by device compatibility, performance considerations, and environment setup. For deep technical details on subprocess and sidecar infrastructure or specific engine implementations, please see the linked child pages:

- [Subprocess & Sidecar Engine Infrastructure](#2.2.1)
- [Engine Catalog](#2.2.2)

---

## TTSBackend Interface

At the heart of the adapter layer is the `TTSBackend` Abstract Base Class (ABC), defined in `backend/services/tts_backend.py`. All TTS engines must implement this interface, which standardizes how engines expose:

- **Availability probing:** via the `is_available()` classmethod returning a `(bool, str)` tuple indicating readiness and diagnostic reason.
- **Synthesis generation:** via the `generate(text, voice_profile, **kwargs)` method returning a single-channel audio tensor and sample rate.
- **Language support:** via the `supported_languages` property listing available languages.

This uniform contract allows VoiceStudio to treat engines interchangeably, regardless of underlying dependencies or isolation mode.

### Key Methods & Properties

| Method/Property          | Purpose                        | Location (lines)                    |
|-------------------------|--------------------------------|-----------------------------------|
| `is_available()`        | Probe engine readiness and dependencies| [backend/services/tts_backend.py:254-266]() |
| `generate(text,...)`    | Perform synthesis to tensor    | [backend/services/tts_backend.py:304-323]() |
| `supported_languages`   | List supported language codes  | [backend/services/tts_backend.py:277-282]() |
| `sample_rate`           | Output sample rate (Hz)         | Multiple engine implementations (see [Engine Catalog](#2.2.2)) |

### Mapping Logical Concepts to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Synthesis Request"]
        B["Engine Availability Probe"]
        C["Host Hardware Routing"]
    end

    subgraph "Code Entity Space"
        A --> D["TTSBackend.generate()"]
        B --> E["TTSBackend.is_available()"]
        C --> F["resolve_routing()"]

        D -- "Returns" --> G["torch.Tensor (audio) + int (sample_rate)"]
        E -- "Returns" --> H["(bool, str) availability tuple"]
        F -- "Returns" --> I["RoutingResult dict with device & status"]
    end

    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
    style I font-family:monospace
```

This diagram links user/system concepts (Synthesis Requests, Availability, Hardware Routing) to key class methods and functions in `services/tts_backend.py` and `engine_routing.py`.

**Sources:** [backend/services/tts_backend.py:1-18](), [backend/services/tts_backend.py:254-323](), [backend/services/engine_routing.py:1-60]()

---

## Engine Registry & Routing

VoiceStudio maintains a centralized **engine registry** inside `backend/services/tts_backend.py` which tracks all supported backends keyed by their engine ID. Engines register themselves here with metadata describing their capabilities, isolation mode, compatibility, and more.

### Registry & Backend Listing

- `_REGISTRY` holds eagerly imported engines, while `_LAZY_REGISTRY` defines heavier or optional engines imported on demand.
- The function `list_backends()` safely iterates over all registered engines, querying their availability and routing data to build a uniform catalog of engine metadata. It handles exceptions gracefully to avoid UI crashes if an engine's `is_available()` fails unexpectedly.
- The registry supports marking license-gated engines and reports license acceptance state from user preferences.

### `/engines` API Router

The `/engines` API router exposes the engine registries for TTS, ASR, and LLM engines to the frontend and internal tools, providing:

- A list of all available engines grouped by family (`tts`, `asr`, `llm`).
- Per-engine health checks (e.g., subprocess spawn or internal readiness).
- The ability to select/persist a preferred backend.
- Support for environment variable overrides (e.g., `OMNIVOICE_TTS_BACKEND`) that take precedence over UI selections.

The route structure and response shape standardize across modalities:

| Route                       | Description                                 |
|-----------------------------|---------------------------------------------|
| GET `/engines`              | Lists all engines for all families          |
| GET `/engines/{family}`     | Lists engines for one family (`tts`, `asr`, `llm`) |
| POST `/engines/select`      | Persist user-selected engine backend        |
| GET `/engines/{engine_id}/health` | Health check for engine (spawn or availability) |

The API returns a rich dictionary for each engine including keys like `id`, `display_name`, `available`, `reason`, `isolation_mode`, `gpu_compat`, `effective_device`, `routing_status`, and `routing_reason`.

### Routing Engines by Host Capabilities

The adapter layer consults **host hardware capabilities** (via `HostCaps` from `core.device_caps`) to resolve where an engine will effectively run. The routing logic (in `services/engine_routing.py`) uses:

- The static `gpu_compat` tuple declared by each engine (e.g., `("cuda", "cpu")`).
- The host's detected GPU families, VRAM size thresholds (`min_vram_gb`), and driver/kernel risk.
- The engine's minimum VRAM requirement, triggering CPU fallback or warnings if undersized.

The outcome is a routing result with an **effective_device** (like `cuda`, `mps`, or `cpu`), detailed status flags (`accelerated`, `cpu_fallback`, etc.), and advisory messages explaining fallback reasons.

This routing ensures users never get silent failures or unexpected slowdowns: the UI can advise or restrict selections based on this information.

### Engine Environment Setup

All spawned TTS subprocesses receive a carefully constructed environment dictionary from `services/engine_env.py`. This standardizes:

- Injection of Hugging Face API tokens resolved from multiple sources.
- Performance toggles like disabling `torch.compile` on Windows for robustness.
- Forward compatibility for vendor- or engine-specific overrides.

Using a centralized `build_engine_env()` method ensures consistent runtime behavior across engines and simplifies sidecar provisioning ([Subprocess & Sidecar Engine Infrastructure](#2.2.1)).

---

## Performance Profiles & Compute Budgeting

VoiceStudio assigns **performance profiles** to engines that reflect their expected compute footprint depending on hardware. For example:

- The default `OmniVoiceBackend` engine budgets about **5.0 GB VRAM** per cloning job to avoid "Illegal Memory Access" errors on 8GB GPUs.
- Engines report compute device preferences and fallback conditions which influence concurrency controls in the GPU pool.
- The system automatically detects under-provisioned GPU VRAM and adjusts generation timeouts and fallback advisories, as exposed in routing metadata.

These performance profiles are derived from engine declarations and runtime probes but remain deterministic and consistent across platforms to deliver a smooth UX.

---

## Linking Major Components

```mermaid
graph TD
    subgraph "Backend Core API"
        ER["Engines Router (/engines)"]
        EM["Engine Metadata Registry (_REGISTRY)"]
        TTSABC["TTSBackend (ABC)"]
        ENV["Engine Environment Builder\n(build_engine_env)"]
        ROUTE["Engine Routing\n(resolve_routing)"]
    end

    subgraph "Host & System"
        HOST["HostCaps\n(Hardware capabilities probe)"]
        PREFS["User Preferences\n(persist backend choice)"]
        ENVVAR["Environment Variables\n(OMNIVOICE_TTS_BACKEND etc.)"]
    end

    subgraph "TTS Engines"
        E1["OmniVoiceBackend"]
        E2["MLXAudioBackend"]
        E3["AudioCPPBackend"]
        SIDE["SubprocessBackend subclasses"]
    end

    PREFS --> ER
    ENVVAR --> ER
    HOST --> ROUTE
    EM --> ER
    EM --> TTSABC
    TTSABC --> E1 & E2 & E3 & SIDE
    ROUTE --> ER
    ENV --> SIDE
    ER -->|select backend| TTSABC
    ER -->|show health & flags| PREFS
```

This diagram illustrates how the `/engines` router exposes the registry, which lists concrete `TTSBackend` subclasses, uses host capabilities to compute routing, and incorporates user/environment overrides. It also shows the environment injection path for subprocess engines.

---

## Summary

The TTS Engine Registry & Adapter Layer:

- Defines a common `TTSBackend` interface unifying all TTS engines.
- Maintains a centralized registry of engines, their metadata, status, and license states.
- Implements an API surface (`/engines`) to let the UI discover and select engines dynamically.
- Routes engine usage based on host capabilities and declared compute profiles.
- Standardizes environment variables and launch configuration for engine subprocesses.

This layered design promotes modular engine development, adaptive hardware utilization, and safe isolation strategies. For detailed mechanics of sidecar subprocess engines, see [Subprocess & Sidecar Engine Infrastructure](#2.2.1). For per-engine documentation and capabilities, see [Engine Catalog](#2.2.2).

---

## See Also

- [Subprocess & Sidecar Engine Infrastructure](#2.2.1)
- [Engine Catalog](#2.2.2)
- `backend/services/tts_backend.py`
- `backend/api/routers/engines.py`
- `backend/services/engine_routing.py`
- `backend/services/engine_env.py`

---

**Sources:**  
- [backend/services/tts_backend.py:1-323, 1100-1210]()  
- [backend/api/routers/engines.py:1-169]()  
- [backend/services/engine_routing.py:1-167]()  
- [backend/services/engine_env.py:1-173]()  
- [docs/engines/audio-cpp.md]()  
- [tests/backend/api/test_engines_route_shape.py]()  
- [tests/backend/services/test_tts_backend_registry.py]()

---

# Page: Subprocess & Sidecar Engine Infrastructure

# Subprocess & Sidecar Engine Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/engines/_venv_probe.py](backend/engines/_venv_probe.py)
- [backend/engines/dots_tts/__init__.py](backend/engines/dots_tts/__init__.py)
- [backend/engines/indextts/__init__.py](backend/engines/indextts/__init__.py)
- [backend/engines/indextts/bootstrap.py](backend/engines/indextts/bootstrap.py)
- [backend/engines/indextts/main.py](backend/engines/indextts/main.py)
- [backend/engines/moss_tts_v15/__init__.py](backend/engines/moss_tts_v15/__init__.py)
- [backend/engines/omnivoice_subprocess/__init__.py](backend/engines/omnivoice_subprocess/__init__.py)
- [backend/engines/supertonic3/backend.py](backend/engines/supertonic3/backend.py)
- [backend/engines/supertonic3/sidecar.py](backend/engines/supertonic3/sidecar.py)
- [backend/services/inference_cancellation.py](backend/services/inference_cancellation.py)
- [backend/services/sidecar_install.py](backend/services/sidecar_install.py)
- [backend/services/subprocess_asr.py](backend/services/subprocess_asr.py)
- [backend/services/subprocess_backend.py](backend/services/subprocess_backend.py)
- [backend/tests/test_omnivoice_subprocess.py](backend/tests/test_omnivoice_subprocess.py)
- [backend/tests/test_subprocess_recv_timeout.py](backend/tests/test_subprocess_recv_timeout.py)
- [docs/engines/indextts.md](docs/engines/indextts.md)
- [docs/performance.md](docs/performance.md)
- [tests/backend/services/test_indextts_backward_compat.py](tests/backend/services/test_indextts_backward_compat.py)
- [tests/backend/services/test_indextts_sidecar.py](tests/backend/services/test_indextts_sidecar.py)
- [tests/backend/services/test_subprocess_reaper.py](tests/backend/services/test_subprocess_reaper.py)
- [tests/test_engine_venv_probe_1414.py](tests/test_engine_venv_probe_1414.py)
- [tests/test_indextts_bf16_rocm_2372.py](tests/test_indextts_bf16_rocm_2372.py)
- [tests/test_indextts_checkpoint_paths.py](tests/test_indextts_checkpoint_paths.py)
- [tests/test_no_duplicate_class_methods.py](tests/test_no_duplicate_class_methods.py)
- [tests/test_resolve_heartbeat_1414.py](tests/test_resolve_heartbeat_1414.py)
- [tests/test_sidecar_install.py](tests/test_sidecar_install.py)
- [tests/test_supertonic3.py](tests/test_supertonic3.py)

</details>



This page provides a detailed technical overview of VoiceStudio's subprocess and sidecar engine infrastructure used in the backend TTS subsystem. It explains the SubprocessBackend wire protocol and lifecycle for isolating engine implementations in dedicated Python subprocesses, the one-click provisioning system for sidecar engines (`sidecar_install.py`), and how virtual environments (venvs) are probed and bootstrapped. The focus is on the Key backend implementation classes and modules enabling engine isolation, reliability, and seamless user experience through automated sidecar installs and lifecycle management.

---

## 1. Overview and Purpose

VoiceStudio supports multiple TTS engines with conflicting Python dependencies or heavy CPU/GPU needs by running them isolated in subprocesses called *sidecars*. This architecture isolates dependency pins (e.g., `transformers` version mismatches), crashes, and runtime resource usage (especially GPU/VRAM memory) to individual engine subprocesses.

- The **SubprocessBackend** class manages the lifecycle and communication with these subprocess engines.
- The **sidecar_install.py** module manages one-click provisioning of sidecar engines, automating fetching source code, setting up dedicated venvs, and downloading model weights.
- The system uses venv probes and bootstraps to ensure ready-to-use Python environments before launching subprocesses.
- Heartbeats, length-prefixed JSON protocol, and reaping idle engines ensure robustness and resource cleanup.

This page covers these aspects in detail, describing implementation, data flow, and key classes/functions.

---

## 2. SubprocessBackend Wire Protocol and Lifecycle

### 2.1 Purpose and Challenges

- Runs TTS engines in a **dedicated subprocess** with their own Python interpreter and environment.
- Avoids conflicts between VoiceStudio's core environment dependencies and engine-specific pins (e.g., IndexTTS pins `transformers < 5`, parent pins `>= 5.3`).
- Supports **length-prefixed JSON messages** over the child process's stdin/stdout as the communication protocol.
- Ensures **heartbeat liveness** during long-running generation operations.
- Manages subprocess **spawn, shutdown, cancellation, reaping idle processes**, and GPU slot accounting.
- Uses **safe termination** and avoids multiprocessing module due to dependency isolation goals.

### 2.2 Implementation Highlights

- `SubprocessBackend` is an abstract base class to be subclassed by each engine for overrides of:
  - `venv_python() -> Path`: returns the engine-specific Python interpreter path.
  - `sidecar_script() -> Path`: returns the subprocess's main script path.
- The backend manages the subprocess lifecycle:
  - Spawning with `subprocess.Popen` wrapped by `spawn_owned` ensuring proper process group/job object ownership.
  - Initial **ready-handshake**: waits up to 30 seconds for a sidecar to emit a `{ "op": "ready", ... }` frame.
  - **Communication protocol** is length-prefixed JSON frames:
    - 4-byte big-endian length header, followed by JSON UTF-8 body.
    - Max frame size hard capped at 64 MiB (to prevent DoS or corrupted frames).
  - Heartbeat frames (`progress` op) emitted periodically by sidecar during long blocking calls to prove liveness.
  - Operations include `"ping"`, `"synthesize"`, `"shutdown"`, `"pong"`, `"audio"`, `"error"`, `"gpu_acquire"`, `"gpu_release"`.
  - Parent has a **whitelist of allowed inbound ops** and discards unknown ops.
- Subprocess's stderr is drained and filtered (e.g., HF token redaction) in a non-blocking thread.
- The backend supports **cancellation and shutdown**:
  - If a generation hangs or times out, the backend kills the sidecar with SIGKILL and respawns it transparently on next call.
- **Idle sidecar reaping** background task runs every 30 seconds, terminating sidecars idle longer than a configurable timeout (default 300 seconds), freeing GPU memory.
- Uses a per-backend locking strategy to avoid races and unsafe kills during ops in flight.

### 2.3 Data Flow Diagram: Wire Protocol and Lifecycle

```mermaid
sequenceDiagram
    participant ParentProcess as "SubprocessBackend (parent)"
    participant SidecarProcess as "Sidecar subprocess"

    Note over ParentProcess, SidecarProcess: Subprocess Popen + stdin/stdout

    SidecarProcess->>ParentProcess: {"op": "ready", "engine": id, "sample_rate": 24000}
    ParentProcess->>SidecarProcess: {"op": "ping"}
    SidecarProcess->>ParentProcess: {"op": "pong", "vram_mb": 123.4}

    ParentProcess->>SidecarProcess: {"op": "synthesize", "text": "...", ...}
    Note over SidecarProcess: Sidecar emits progress heartbeats every ~5s
    SidecarProcess->>ParentProcess: {"op": "progress", "stage": "loading_model", "percent": N}
    ...
    SidecarProcess->>ParentProcess: {"op": "audio", "audio_pcm_b64": "...", "sample_rate": 24000, "n_samples": N}

    ParentProcess->>SidecarProcess: {"op": "shutdown"}
    SidecarProcess-->>ParentProcess: process exits 0
```

### 2.4 Key Classes and Functions

- **`SubprocessBackend`** (`backend/services/subprocess_backend.py` lines 1-151+):
  - `_spawn()`: launches the child process, performs ready handshake.
  - `_send()` / `_recv()` : length-prefixed JSON frame send/receive.
  - `_heartbeat()` context manager: sidecar emits periodic progress frames during blocking calls to signal liveness.
  - `.generate(text, **kwargs)`: sends synthesize op to child, reads audio frames.
  - `.shutdown()`: orderly shutdown and cleanup.
  - Reaper support: `.idle_seconds()`, global `reap_idle_sidecars()` function.
  - Locks to guard concurrent frame exchanges and prevent race during reaping and shutdown.

Sources: `backend/services/subprocess_backend.py:1-151`()

---

## 3. Sidecar Engine Provisioning: `sidecar_install.py`

### 3.1 Motivation

Certain engines such as IndexTTS 2.5, MOSS-v1.5, dots.tts, and Confucius4 require isolated source checkouts + dedicated Python venvs with pinned dependencies incompatible with VoiceStudio's main venv.

Manually installing these engines involves four steps:
- Clone git repo
- Create dedicated venv with uv (`uv venv`)
- Install Python requirements (`uv pip install -e .`)
- Download model weights from HuggingFace

`sidecar_install.py` automates all these steps as a *resumable background job* that the Model Catalogue UI can invoke, poll, and report progress for.

### 3.2 Design and Features

- **Primary fetch**: Uses `git clone --depth 1` if git is available.
- **Fallback fetch**: Downloads GitHub source tarballs over HTTPS and extracts.
- **Managed install root**: under `DATA_DIR/engines/<engine_id>/`
  - User-writable, survives app updates.
  - Keeps user-managed installs untouched.
- **Weights are part of install** if the sidecar loads models relative to checkout.
- Idempotent and resumable: detecting partial installs and repairing.
- Persisting environment variables (`OMNIVOICE_*_DIR`) immediately on success in current process and user prefs.
- Cross-platform with no symlinks or shell strings.

### 3.3 Key Data Structures

- `SidecarSpec` dataclass:
  - Describes a sidecar install spec with fields:
    - `engine_id`, `display_name`
    - `repo_url`, `tarball_url`
    - `checkout_dirname`, `env_var`
    - `probe_module`: python module for import probe to verify venv
    - `weights_repo_id`, `weights_revision`
    - `required_bytes` conservative space estimate
    - `invalidate()`: callback to re-probe env on successful install
    - `installed_probe()`: cheap check if installed

### 3.4 Workflow and Steps

1. **Preflight**: space and dependency checks.
2. **Fetch source**: git clone or tarball fallback.
3. **Create venv**: `uv venv <path>` with optional interpreter pin.
4. **Install dependencies**: `uv pip install -e .` inside the venv.
5. **Verify imports**: `python -c "import <probe_module>"`.
6. **Fetch weights**: via huggingface_hub snapshot download, resumable.
7. **Persist environment variable**: update `os.environ` and prefs.

Each step is idempotent and stored as part of a job with step state tracked.

### 3.5 Data Flow Diagram: Sidecar Provisioning Steps

```mermaid
flowchart TD
  A[Start] --> B{Has git?}
  B -- Yes --> C[git clone --depth 1 <repo_url>]
  B -- No --> D[Download GitHub tarball & extract]
  C & D --> E[Create venv with uv venv]
  E --> F[Install dependencies uv pip install -e .]
  F --> G[Verify probe_module import]
  G --> H{Has weights?}
  H -- Yes --> I[Download weights from HuggingFace]
  H -- No --> J[Skip weights download]
  I & J --> K[Set env_var & persist in prefs]
  K --> L[Done]

  classDef step fill:#eee,stroke:#aaa,stroke-width:1px
  class A,B,C,D,E,F,G,H,I,J,K,L step
```

### 3.6 Key Functions and Classes

- `sidecar_install.SidecarSpec` class for engine install metadata.
- `_run_install()` function runs the full install job stepwise.
- Low-level helpers: `_run_logged()` wraps subprocess calls with logging.
- Disk space probing via `disk_free_bytes()`.
- Venv location and Python interpreter resolution helpers.
- Uses `huggingface_hub.snapshot_download()` with token resolver and endpoint selection.

Sources: `backend/services/sidecar_install.py:1-143`(), `tests/test_sidecar_install.py:1-176`()

---

## 4. Venv Probes and Bootstrap Resolution

### 4.1 Motivation

- Determining a sidecar engine's availability requires confirming the venv *and* imported code in that venv are healthy.
- Importing a heavy OS environment on cold disk can be slow (tens of seconds).
- Venv discovery/probing happens during `SubprocessBackend._spawn()` to locate the Python executable to run the sidecar script.
- It requires progress reporting to avoid client-side request timeouts during initial heavy bootstrap.

### 4.2 Implementation

- The sidecar backend wraps `venv_python()` calls within a `_heartbeat_while_resolving()` context manager that emits heartbeat progress updates to the execution clock.
- The venv probe attempts to import the engine's probe_module inside the target Python interpreter.
- If probing times out or fails, fallbacks occur or the sidecar is marked unavailable.
- The probing and heartbeat logic ensures that the potentially blocking operations (venv path resolution, import test) extend the parent's deadline to prevent premature kill of the child process start.

### 4.3 Context Manager: `_heartbeat_while_resolving()`

- Runs a helper thread emitting periodic progress updates as heartbeats every few seconds during the blocking venv probe.
- Credits the main caller thread's identifier to the GPU execution clock (important to extend the right job's deadline).
- Silently swallows exceptions in heartbeat updates to never disrupt the main startup flow.

### 4.4 Lifecycle Integration

- Subclasses of `SubprocessBackend` override `venv_python()` and `sidecar_script()` for their custom venv and entry point script.
- The parent backend's `_spawn()` method calls these within the heartbeat context.
- Once resolved, the backend launches the child process and performs the ready handshake.

Sources: `tests/test_resolve_heartbeat_1414.py:1-187`(), `backend/services/subprocess_backend.py:1-151`()

---

## 5. Illustrative Diagram Relating Natural Language Concepts to Code Entities

```mermaid
graph TB
  subgraph "Natural Language Space"
    A1["Sidecar Engine Isolation"]
    A2["One-Click Provisioning"]
    A3["Venv Probing + Bootstrap"]
  end

  subgraph "Code Entity Space"
    B1["SubprocessBackend"]
    B2["sidecar_install.SidecarSpec"]
    B3["sidecar_install._run_install()"]
    B4["_heartbeat_while_resolving()"]
    B5["SubprocessBackend._spawn() & venv_python()"]
    B6["SubprocessBackend._send()/ _recv()"]
    B7["GPU Pool, Reaper"]
  end

  A1 --> B1
  A2 --> B2
  A2 --> B3
  A3 --> B4
  A3 --> B5
  B1 --> B6
  B1 --> B7
  B3 --> B2
```

This diagram highlights the mapping from the user-facing infrastructure concepts — sidecar isolation, automatic provisioning, environment probing — to core backend classes and functions implementing those features.

---

## 6. Summary

VoiceStudio's subprocess and sidecar engine infrastructure enables robust, isolated TTS engine operation with dependency conflicts and resource management fully handled. Communication is standardized via length-prefixed JSON wire protocol, with heartbeats ensuring long-running calls signal liveness. The `sidecar_install.py` module automates the sidecar lifecycle's setup by fetching source code, setting consistent dedicated venvs, and downloading model weights reliably and resumably. Venv probes combined with progress heartbeats guarantee startup completion within runtime budgets.

This infrastructure underpins engines like IndexTTS 2.5 and others relying on isolated execution, GPU resource allocation, and subprocess crash isolation to maintain a smooth and resilient voice synthesis backend.

---

# References and Sources

- `backend/services/subprocess_backend.py:1-151`()
- `backend/services/sidecar_install.py:1-143`()
- `tests/test_sidecar_install.py:1-176`()
- `tests/test_resolve_heartbeat_1414.py:1-187`()
- `backend/engines/indextts/main.py:1-167`()

---

# Page: Engine Catalog

# Engine Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-omnivoice-tts.yml](.github/workflows/build-omnivoice-tts.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [backend/engines/confucius4/__init__.py](backend/engines/confucius4/__init__.py)
- [backend/engines/confucius4/bootstrap.py](backend/engines/confucius4/bootstrap.py)
- [backend/engines/confucius4/main.py](backend/engines/confucius4/main.py)
- [backend/engines/cosyvoice_subprocess/__init__.py](backend/engines/cosyvoice_subprocess/__init__.py)
- [backend/engines/cosyvoice_subprocess/main.py](backend/engines/cosyvoice_subprocess/main.py)
- [backend/engines/cosyvoice_subprocess/requirements.txt](backend/engines/cosyvoice_subprocess/requirements.txt)
- [backend/engines/dots_tts/bootstrap.py](backend/engines/dots_tts/bootstrap.py)
- [backend/engines/dots_tts/install.py](backend/engines/dots_tts/install.py)
- [backend/engines/dots_tts/main.py](backend/engines/dots_tts/main.py)
- [backend/engines/moss_tts_nano_subprocess/__init__.py](backend/engines/moss_tts_nano_subprocess/__init__.py)
- [backend/engines/moss_tts_nano_subprocess/main.py](backend/engines/moss_tts_nano_subprocess/main.py)
- [backend/engines/moss_tts_v15/bootstrap.py](backend/engines/moss_tts_v15/bootstrap.py)
- [backend/engines/moss_tts_v15/main.py](backend/engines/moss_tts_v15/main.py)
- [backend/engines/omnivoice_gguf/README.md](backend/engines/omnivoice_gguf/README.md)
- [backend/engines/omnivoice_gguf/__init__.py](backend/engines/omnivoice_gguf/__init__.py)
- [backend/engines/omnivoice_gguf/hardware_probe.py](backend/engines/omnivoice_gguf/hardware_probe.py)
- [backend/engines/omnivoice_gguf/quant_map.json](backend/engines/omnivoice_gguf/quant_map.json)
- [backend/engines/pockettts/__init__.py](backend/engines/pockettts/__init__.py)
- [backend/engines/pockettts/main.py](backend/engines/pockettts/main.py)
- [backend/engines/voxcpm2_subprocess/__init__.py](backend/engines/voxcpm2_subprocess/__init__.py)
- [backend/engines/voxcpm2_subprocess/main.py](backend/engines/voxcpm2_subprocess/main.py)
- [backend/services/gpu_gateway.py](backend/services/gpu_gateway.py)
- [backend/services/outbound_http.py](backend/services/outbound_http.py)
- [bin/README.md](bin/README.md)
- [docs/adr/SPIKE-01-gguf-research.md](docs/adr/SPIKE-01-gguf-research.md)
- [docs/adr/SPIKE-01-gguf.md](docs/adr/SPIKE-01-gguf.md)
- [docs/engines/confucius4-tts.md](docs/engines/confucius4-tts.md)
- [docs/engines/cosyvoice.md](docs/engines/cosyvoice.md)
- [docs/engines/dots-tts.md](docs/engines/dots-tts.md)
- [docs/engines/gpt-sovits.md](docs/engines/gpt-sovits.md)
- [docs/engines/kittentts.md](docs/engines/kittentts.md)
- [docs/engines/mlx-audio.md](docs/engines/mlx-audio.md)
- [docs/engines/moss-tts-nano.md](docs/engines/moss-tts-nano.md)
- [docs/engines/moss-tts-v15.md](docs/engines/moss-tts-v15.md)
- [docs/engines/omnivoice-gguf.md](docs/engines/omnivoice-gguf.md)
- [docs/engines/pockettts.md](docs/engines/pockettts.md)
- [docs/engines/sherpa-onnx.md](docs/engines/sherpa-onnx.md)
- [docs/engines/supertonic3.md](docs/engines/supertonic3.md)
- [docs/engines/voxcpm2.md](docs/engines/voxcpm2.md)
- [docs/languages.md](docs/languages.md)
- [scripts/build-omnivoice-tts.sh](scripts/build-omnivoice-tts.sh)
- [scripts/smoke-cosyvoice-dependencies.py](scripts/smoke-cosyvoice-dependencies.py)
- [tests/backend/services/test_tts_backend_language_enforcement_2104.py](tests/backend/services/test_tts_backend_language_enforcement_2104.py)
- [tests/test_cloning_gate_model_dependent_2201.py](tests/test_cloning_gate_model_dependent_2201.py)
- [tests/test_confucius4_scaffold.py](tests/test_confucius4_scaffold.py)
- [tests/test_confucius4_sidecar.py](tests/test_confucius4_sidecar.py)
- [tests/test_cosyvoice_subprocess.py](tests/test_cosyvoice_subprocess.py)
- [tests/test_dots_constraints_path.py](tests/test_dots_constraints_path.py)
- [tests/test_dots_tts_accelerator_precision.py](tests/test_dots_tts_accelerator_precision.py)
- [tests/test_gguf_source_build_runtime_1348.py](tests/test_gguf_source_build_runtime_1348.py)
- [tests/test_gptsovits_endpoint_security.py](tests/test_gptsovits_endpoint_security.py)
- [tests/test_mlx_audio_instruct_1405.py](tests/test_mlx_audio_instruct_1405.py)
- [tests/test_mlx_audio_sample_rate.py](tests/test_mlx_audio_sample_rate.py)
- [tests/test_moss_tts_nano_subprocess.py](tests/test_moss_tts_nano_subprocess.py)
- [tests/test_moss_tts_v15.py](tests/test_moss_tts_v15.py)
- [tests/test_npu_memory.py](tests/test_npu_memory.py)
- [tests/test_pockettts_deferred.py](tests/test_pockettts_deferred.py)
- [tests/test_pockettts_sidecar.py](tests/test_pockettts_sidecar.py)
- [tests/test_profile_language_rejection_2156.py](tests/test_profile_language_rejection_2156.py)
- [tests/test_voxcpm2_subprocess.py](tests/test_voxcpm2_subprocess.py)

</details>



This section provides a detailed per-engine technical reference for the TTS engines integrated in VoiceStudio. Each engine is described with respect to its install paths, capabilities, implementation architecture, key classes/functions, data flow, and known gotchas. This is a LEAF page describing standalone engine modules without child pages. The goal is to give developers and advanced users a clear understanding of each engine's internal wiring, isolation strategy, and operational constraints.

---

## Overview

VoiceStudio supports a rich variety of text-to-speech engines, ranging from fully in-process backends to sandboxed subprocesses with isolated Python virtual environments (venvs), to external HTTP servers. Engines differ by model architectures, supported languages, cloning capabilities, hardware acceleration compatibility, and platform-specific nuances.

The engines catalogued here are:

- IndexTTS2
- CosyVoice (subprocess)
- VoxCPM2 (subprocess)
- MOSS-TTS (nano / v15) (subprocess)
- dots.tts (subprocess)
- Confucius4 (subprocess)
- PocketTTS (subprocess with gating)
- Supertonic3
- audio.cpp
- OmniVoice GGUF
- MLX Audio (Apple Silicon)
- KittenTTS
- GPT-SoVITS (external HTTP API)

---

## Design Patterns Across Engines

- **Subprocess Isolation:** Engines with heavy or version-conflicting dependencies run in separate Python subprocesses inside isolated venvs. These communicate with the main FastAPI backend using a length-prefixed JSON wire protocol over stdin/stdout, encapsulated by the `SubprocessBackend` adapter.
- **Venv Management:** Engines often require bespoke environment provisioning in dedicated directories, enabled by environment variables like `OMNIVOICE_<ENGINE>_DIR`. Bootstrapping installs dependencies on-demand.
- **Hardware Honesty:** Engines declare supported GPU backends (`cuda`, `rocm`, `cpu`, etc.) honestly. MPS (Apple Silicon GPU) support is often limited or unsupported.
- **Voice Cloning:** Most engines support zero-shot or few-shot voice cloning, typically requiring a reference audio clip and sometimes its transcript.
- **Language Support & Voice Design:** Engines support various languages; some provide voice design via text instruct strings.
- **Model Catalogue UI:** The Model Catalogue UI installs and enables engines with install hints referencing environment variables and versions; failed installs or platform incompatibilities are reflected in availability.

---

## 1. IndexTTS2  
*(Details not fully extracted here; commonly a subprocess-isolated engine similar to MOSS-TTS and dots.tts)*

---

## 2. CosyVoice (subprocess)

### Implementation

- Runs in its own subprocess with a dedicated venv under `backend/engines/cosyvoice_subprocess`.
- Uses `cosyvoice.cli.cosyvoice.AutoModel` for TTS inference.
- Communicates over JSON wire framing (length-prefixed frames).
- Supports multiple inference modes: instruct2, zero-shot cloning, cross-lingual, and style-finetuned (SFT).
- The sidecar accepts inputs including text, reference audio path, reference transcript, language, and various inference parameters.
- Voice design prompts and language tags are prefixed according to the upstream expectations.
- Uses a default 24 kHz sample rate.
- Supports optional model directory overrides via `OMNIVOICE_COSYVOICE_MODEL`.

### Key Code Entities

- `backend/engines/cosyvoice_subprocess/main.py`: sidecar entry and communication handler.
- Supports passing `ref_audio` and `ref_text` for improved voice cloning.
- Model loading paths resolved from the clone or env var `OMNIVOICE_COSYVOICE_DIR`.

### Gotchas

- The sidecar refuses requests with missing model folders, raising clear errors.
- Voice profiles require careful text and audio pairing for cloning.
- Uses upstream system prompt for instruct mode.
- Reference audio must be local file paths, no URLs.
- Venv dependencies are pinned and isolation avoids conflicts with main app.

---

## 3. VoxCPM2 (subprocess)

### Implementation

- Runs in a dedicated venv and subprocess in `backend/engines/voxcpm2_subprocess`.
- Implements a similar wire protocol as other subprocess isolation engines.
- Uses `voxcpm.VoxCPM.from_pretrained()` to load models.
- Parameters like `cfg_value`, `inference_timesteps`, and `max_len` are bounded before synthesis.
- Supports cloning by passing reference audio and optionally its transcript.
- Outputs 48 kHz audio by default.

### Key Code Entities

- `backend/engines/voxcpm2_subprocess/main.py`: sidecar runtime, synthesizes audio on demand.
- Logic for graceful retries on transient errors during model loading.
- Upper-bounds on generation parameters to avoid runaway resource use.

### Gotchas

- Reference audio must be local; URLs rejected.
- Supports strictly local cloning context.
- Checked timeout and retry handling on the receive side of the subprocess.
- Model directory override by environment variable `OMNIVOICE_VOXCPM2_DIR`.

---

## 4. MOSS-TTS (nano/v15) (subprocess)

### Implementation

- Runs isolated subprocess backend with dedicated Python environment under `backend/engines/moss_tts_v15`.
- Requires transformers version pinned to 5.0.0 (fixed via constraints).
- Supports CUDA, ROCm, XPU, NPU, and CPU hardware backends but no MPS.
- The sidecar lazy-loads the model; progress messages indicate stages.
- Sample rate: 24 kHz.
- Generation parameters transform duration seconds to token count (12.5 tokens/sec rate).
- Custom model source/repos can be overridden but only with locked SHA revisions and trusted code flags for safety.

### Key Code Entities

- `backend/engines/moss_tts_v15/main.py` contains sidecar logic, including model loading and dispatch.
- Environmental variables for model directories and revisions: `OMNIVOICE_MOSS_TTS_V15_*`.
- Uses a `SubprocessBackend` base for communication and orchestration.

### Gotchas

- Sidecar requires explicit installation and environment provisioning.
- Installation advice references `OMNIVOICE_MOSS_TTS_V15_DIR` and official docs.
- MPS GPU not claimed for compatibility; reported unavailable on Apple Silicon GPU.
- Handles retries and load failures gracefully, offering actionable error messages.

---

## 5. dots.tts (subprocess)

### Implementation

- Runs as a subprocess backend in an isolated Python venv (`backend/engines/dots_tts`).
- Uses an upstream 2B parameter autoregressive model covering 24 languages.
- Produces 48 kHz audio output.
- Requires CUDA GPUs or CPU fallback (no MPS support).
- Is opt-in and must be explicitly installed; large checkpoint (~9 GB).
- Conditioning on reference clip enables voice cloning; transcript recommended for best fidelity.
- Environment variable `OMNIVOICE_DOTS_TTS_DIR` points to the clone root.
- Has a multi-tiered priority venv resolution:
  1. User-provided clone venv (`${OMNIVOICE_DOTS_TTS_DIR}/.venv`)
  2. Official VoiceStudio-provided venv (`backend/engines/dots_tts/.venv`)
  3. Lazy bootstrap installs if no venv exists.

### Key Code Entities

- `backend/engines/dots_tts/main.py`: sidecar runtime.
- `backend/engines/dots_tts/bootstrap.py`: lazy provisioning and pip install helpers.
- Transmit `ref_audio` and `ref_text` for cloning.
- Supports overriding parameters like `num_step` for checkpoint-specific settings.
  
### Gotchas

- Requires system-level dependencies for Pynini (text normalization).
- Relative paths in config files require `cwd` adjustment.
- Unsupported platforms or missing dependencies cause unavailability with clear UI indication.
- Large checkpoint download may cause timeouts on slow networks; increase compute budgets as needed.

---

## 6. Confucius4 (subprocess)

### Implementation

- Runs completely independent subprocess venv isolated from parent and other engines.
- Uses the `confuciustts.cli.inference.ConfuciusTTS` upstream API.
- Protocol: length-prefixed JSON over stdin/stdout.
- Implements `ready → ping/pong → synthesize → progress/audio → shutdown` sequence.
- Supports 14 languages including Chinese, English, Japanese, Korean, and European languages.
- Clones voices zero-shot without transcript requirement.
- Outputs audio at 22050 Hz sample rate.
- Devices selected: prioritizes CUDA GPU, falls back to CPU. MPS explicitly rejected due to slow performance.

### Key Code Entities

- Sidecar is implemented in `backend/engines/confucius4/main.py`.
- Lazy imports `confuciustts` only on first request to keep parent start responsive.
- Locates config from `OMNIVOICE_CONFUCIUS4_CONFIG` or a default path inside the clone.
- Adjusts `cwd` and `sys.path` dynamically to upstream clone directories for seamless operation.
- Audio tensors converted to 16-bit PCM base64 for IPC.

### Gotchas

- Upstream is not pip-installable; clone must be on sys.path.
- MPS is supported by upstream but sidecar disables it due to poor speed.
- The engine is gated behind `OMNIVOICE_CONFUCIUS4_TTS_DIR` environment variable; inert otherwise.
- Large downloads (~5GB) triggered on first synthesis.
- CPU usage on Apple Silicon is very slow (~17× realtime).

### Diagram: Confucius4 Sidecar Data Flow

```mermaid
flowchart TB
    NL["Natural Language Request"] -->|Generate request (text, lang, ref audio)| Backend["FastAPI Backend"]
    Backend -->|Spawn subprocess (venv)| Sidecar["Confucius4 Sidecar\n(backend/engines/confucius4/main.py)"]
    Sidecar -->|Load Model (`ConfuciusTTS(config_path, device)`) | Model["ConfuciusTTS Model"]
    Sidecar -->|Generate audio tensor| Tensor["Audio Tensor"]
    Tensor -->|Convert to PCM Base64| PCM["PCM Base64 Audio"]
    Sidecar -->|Send framed JSON over stdout| Backend
    Backend -->|Stream audio frames| Electron["Electron Renderer"]
```

Sources: `backend/engines/confucius4/main.py:1-174`(), `tests/test_confucius4_sidecar.py`()

---

## 7. PocketTTS (subprocess with gating)

### Implementation

- Requires explicit license acceptance and user gating.
- Runs in isolated subprocess backend.
- Uses `pocket_tts` Python package (version 2.1.0), installed as an optional extra.
- Supports zero-shot cloning in multiple languages but warns Intel Macs are unsupported due to wheel availability.
- Communicates via the standard JSON length-prefixed wire protocol.
- Provides voice cloning by passing reference audio paths and language tags.
- Sample rate: typically 24 kHz.

### Key Code Entities

- `backend/engines/pockettts/main.py`: main backend class.
- License gating flags in the settings store.
- Checks platform compatibility (excludes Intel Mac).
- Uses subprocess isolation like other heavy models.

### Gotchas

- Access to gated model repo requires you to share contact info.
- Raises errors clearly prompting users to accept license.
- Intel Macs have no prebuilt PyTorch wheels; unsupported for now.
- Model weights downloaded only after gating accepted.
  
Sources: `tests/test_pockettts_deferred.py`()

---

## 8. Supertonic3

*(Detailed code not provided here; typically an in-process or subprocess engine with its own unique model and synthesis call flow.)*

---

## 9. audio.cpp

*(Low-level C++ audio manipulation utilities used for postprocessing, maybe outside the scope of TTS engine specifics.)*

---

## 10. OmniVoice GGUF

*(Details not fully specified; likely integration of the OmniVoice model using GGUF format. Uses the core `omnivoice` package.)*

---

## 11. MLX Audio (Apple Silicon only)

### Implementation

- Wraps multiple individual small TTS engines behind a single adapter.
- Apple Silicon-only, not shipped for Linux/Windows/Intel Macs.
- Models include Kokoro (multilingual), CSM (cloning), Qwen3-TTS (voice design), Dia (dialogue), etc.
- Installed via `pip install mlx-audio`.
- Sample rate: output is mostly 24 kHz mono; some models produce rates like 44.1 kHz internally but are resampled.
- Voice cloning only supported by the CSM model.

### Key Code Entities

- Uses `mlx-audio` namespace and APIs externally.
- Select model via `OMNIVOICE_MLX_AUDIO_MODEL` or curated keys.
- Enforces strict platform gating — availability false on non-Apple Silicon.
- Voice design available via Qwen3-TTS voice design model.

### Gotchas

- Non-Apple Silicon platforms show as unavailable in Model Catalogue with explanatory reasons.
- Cloning disabled unless CSM model selected.
- Language support varies per model; Kokoro supports about 8 languages.
- Silent refusal of cloning features on models other than CSM.

Source: `docs/engines/mlx-audio.md`()

---

## 12. KittenTTS

*(Not detailed in provided content.)*

---

## 13. GPT-SoVITS (external HTTP API)

### Implementation

- Unlike other engines, GPT-SoVITS runs as a standalone external HTTP API server, not inside VoiceStudio.
- VoiceStudio connects via HTTP interface (`OMNIVOICE_GPTSOVITS_URL`, default `http://127.0.0.1:9880`).
- Communicates by posting to `POST /tts` endpoint (api_v2 protocol).
- Supports zero-shot and few-shot cloning in Chinese, English, Japanese, Cantonese, Korean.
- Outputs 32 kHz mono audio.
- Requires a reference audio clip path and transcript for synthesis; these must be accessible to the GPT-SoVITS server.
- Supports multiple langs but limited to 5 official languages.
- Has network access gating; only loopback allowed unless trusted networks configured for remote servers.

### Key Code Entities

- Connected at the TTS backend level via `GPTSoVITSBackend`.
- Uses outbound HTTP facilities with endpoint verification and trusted CIDR filtering via `services.outbound_http`.
- Endpoint security rejects spoofed or non-origin URLs.
- Client constructs HTTP requests with fallback parameters for speed and language.
  
### Gotchas

- Remote server must be explicitly trusted via `OMNIVOICE_TRUSTED_NETWORKS`.
- Server must expose `/tts` endpoint and implement api_v2.
- Missing or unmatched reference clip or transcript reduces audio quality or causes failures.
- No voice design capabilities.
- Engine availability depends on HTTP probe success.
  
### Diagram: GPT-SoVITS Integration Flow

```mermaid
flowchart LR
    NLS["Natural Language Input"] -->|HTTP JSON POST /tts| Backend["GPTSoVITSBackend\n(FastAPI TTS Client)"]
    Backend -->|Outbound HTTP| GPTServer["GPT-SoVITS API Server\n(Independent Process)"]
    GPTServer --> Audio["Generated Audio Data\n(32 kHz Mono WAV)"]
    Audio --> Backend
    Backend --> Renderer["Electron / UI"]
```

### Diagram: Engine Name to Code Entity Mappings (Selected Engines)

```mermaid
graph TD
    IndexTTS2["IndexTTS2"]
    CosyVoice["CosyVoice Subprocess\n(backend/engines/cosyvoice_subprocess)"]
    VoxCPM2["VoxCPM2 Subprocess\n(backend/engines/voxcpm2_subprocess)"]
    MOSSNano["MOSS-TTS Nano Subprocess"]
    MOSSV15["MOSS-TTS v15 Subprocess\n(backend/engines/moss_tts_v15)"]
    DotsTTS["dots.tts Subprocess\n(backend/engines/dots_tts)"]
    Confucius4["Confucius4 Subprocess\n(backend/engines/confucius4)"]
    PocketTTS["PocketTTS Gated Subprocess\n(backend/engines/pockettts)"]
    Supertonic3["Supertonic3 Engine"]
    AudioCPP["audio.cpp Utilities"]
    OmniVoiceGGUF["OmniVoice GGUF\n(omnivoice/gguf)"]
    MLXAudio["MLX Audio Adapter\n(mlx-audio)"]
    KittenTTS["KittenTTS Engine"]
    GPTSoVITS["GPT-SoVITS External HTTP API"]

    IndexTTS2 --> |_code_| "services.tts_backend:IndexTTS2Backend"
    CosyVoice --> |main.py| "backend/engines/cosyvoice_subprocess/main.py"
    VoxCPM2 --> |main.py| "backend/engines/voxcpm2_subprocess/main.py"
    MOSSNano --> |bootstrap.py| "backend/engines/moss_tts_nano/bootstrap.py"
    MOSSV15 --> |main.py| "backend/engines/moss_tts_v15/main.py"
    DotsTTS --> |main.py| "backend/engines/dots_tts/main.py"
    Confucius4 --> |main.py| "backend/engines/confucius4/main.py"
    PocketTTS --> |main.py| "backend/engines/pockettts/main.py"
    Supertonic3 --> |main.py| (not shown)
    AudioCPP --> |audio.cpp source| (native/audio.cpp)
    OmniVoiceGGUF --> |gguf runtime| ("bin/omnivoice-gguf")
    MLXAudio --> |adapter| (mlx-audio Python package)
    KittenTTS --> |not specified|
    GPTSoVITS --> |client in TTS backend| "services.tts_backend:GPTSoVITSBackend"

```


---

# Summary Table of Engine Paths and Key Capabilities

| Engine       | Install Path / Env Var                         | Sample Rate (Hz) | Language Support         | Cloning Support               | Isolation         | Notable Notes / Gotchas                                        |
|--------------|------------------------------------------------|------------------|--------------------------|------------------------------|-------------------|---------------------------------------------------------------|
| IndexTTS2    | (Not detailed)                                | ~24k             | Multi language           | Yes                          | Subprocess?       | Similar isolation to MOSS-TTS and dots.tts                    |
| CosyVoice    | `backend/engines/cosyvoice_subprocess`, `OMNIVOICE_COSYVOICE_DIR` | 24000            | Multi (varies)           | Yes (ref audio + text)        | Subprocess        | Upstream system prompt prefixed; supports multiple modes      |
| VoxCPM2      | `backend/engines/voxcpm2_subprocess`, `OMNIVOICE_VOXCPM2_DIR`    | 48000            | Multi                    | Yes                          | Subprocess        | Strict bounds on generation parameters; no URL ref audio      |
| MOSS-TTS-v15 | `backend/engines/moss_tts_v15`, `OMNIVOICE_MOSS_TTS_V15_DIR`    | 24000            | Multi                    | Yes                          | Subprocess        | No MPS support; strict pinning; trusted remote code required  |
| dots.tts     | `backend/engines/dots_tts`, `OMNIVOICE_DOTS_TTS_DIR`            | 48000            | 24 languages             | Yes (clip + transcript)       | Subprocess        | Requires OpenFst for text normalization; large checkpoint      |
| Confucius4   | `backend/engines/confucius4`, `OMNIVOICE_CONFUCIUS4_TTS_DIR`    | 22050            | 14 languages             | Unconstrained zero-shot       | Subprocess        | No pip install; clone added to sys.path; MPS slower than CPU   |
| PocketTTS    | `backend/engines/pockettts`                      | 24000            | Multi                    | Yes                          | Subprocess (+ gating) | License gating, no Intel Mac support                        |
| Supertonic3  | (Not detailed)                                   | (Not detailed)    | (Not detailed)           | (Not detailed)                | (Unknown)         |                                                               |
| audio.cpp    | `native/audio.cpp`                               | N/A              | N/A                      | N/A                          | (N/A)             | Low-level audio utilities                                    |
| OmniVoice GGUF | `bin/omnivoice-gguf`                         | (varies)         | Multi                    | Yes                          | (varies)          | GGUF format runtime                                          |
| MLX Audio    | Python package `mlx-audio`                       | 24000 (mostly)   | Varies per model         | Yes (CSM model only)          | In-process (Apple Silicon only) | Platform gated, strict on unsupported languages           |
| KittenTTS    | (Unknown)                                       | (Unknown)         | (Unknown)                 | (Unknown)                    | (Unknown)          |                                                               |
| GPT-SoVITS   | External HTTP server                              | 32000            | 5 official langs         | Yes (server-side)             | External API        | Requires local or trusted network, reference clip access      |

Sources: various `backend/engines/*` main.py and bootstrap files, `docs/engines/*.md`, tests/, and CI workflows.

---

# References

- Isolation and subprocess wire protocol for engines detailed in `backend/engines/confucius4/main.py:1-174`(), `backend/engines/voxcpm2_subprocess/main.py`(), and `backend/engines/cosyvoice_subprocess/main.py`().
- GPT-SoVITS is an external 3rd-party HTTP server integrated via `services.tts_backend` and secured by `services.outbound_http`.
- MLX Audio is Apple Silicon only integration, wrapping many smaller engines behind a single adapter.
- PocketTTS requires license acceptance, guarded by runtime checks in `backend/engines/pockettts`.
- MOSS-TTS v15 and dots.tts are subprocess-isolated due to transformer version conflicts with main app.

---

This Engine Catalog page should serve as a detailed technical guide for developers working to understand, configure, or extend the TTS engines available in VoiceStudio. For detailed usage, installation, and troubleshooting, consult the respective engine-specific markdown in `docs/engines/` and the installation guides.

---

# Page: ASR Engine & Transcription

# ASR Engine & Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/dub_core.py](backend/api/routers/dub_core.py)
- [backend/core/public_errors.py](backend/core/public_errors.py)
- [backend/services/asr_backend.py](backend/services/asr_backend.py)
- [backend/services/hf_revisions.py](backend/services/hf_revisions.py)
- [backend/services/segmentation.py](backend/services/segmentation.py)
- [backend/services/sherpa_dictation.py](backend/services/sherpa_dictation.py)
- [docs/engines/faster-whisper.md](docs/engines/faster-whisper.md)
- [docs/engines/pytorch-whisper.md](docs/engines/pytorch-whisper.md)
- [docs/engines/whisperx.md](docs/engines/whisperx.md)
- [tests/test_asr_device_aware_autodetect.py](tests/test_asr_device_aware_autodetect.py)
- [tests/test_asr_model_missing.py](tests/test_asr_model_missing.py)
- [tests/test_assign_speakers_from_turns.py](tests/test_assign_speakers_from_turns.py)
- [tests/test_dub_download_retry.py](tests/test_dub_download_retry.py)
- [tests/test_dub_transcribe.py](tests/test_dub_transcribe.py)
- [tests/test_gated_install_token_2163.py](tests/test_gated_install_token_2163.py)
- [tests/test_generate_streaming.py](tests/test_generate_streaming.py)
- [tests/test_generation_remote_routing.py](tests/test_generation_remote_routing.py)
- [tests/test_hf_revisions.py](tests/test_hf_revisions.py)
- [tests/test_install_disk_space.py](tests/test_install_disk_space.py)
- [tests/test_models_catalog.py](tests/test_models_catalog.py)
- [tests/test_pyannote_install_2163.py](tests/test_pyannote_install_2163.py)
- [tests/test_pytorch_whisper_fallback.py](tests/test_pytorch_whisper_fallback.py)
- [tests/test_pytorch_whisper_vram_budget_2041.py](tests/test_pytorch_whisper_vram_budget_2041.py)
- [tests/test_resplit_speaker.py](tests/test_resplit_speaker.py)
- [tests/test_sherpa_dictation.py](tests/test_sherpa_dictation.py)
- [tests/test_sherpa_installed_cache_1707.py](tests/test_sherpa_installed_cache_1707.py)
- [tests/test_stream_error_class_1800.py](tests/test_stream_error_class_1800.py)
- [tests/test_voice_speaker_cleanup.py](tests/test_voice_speaker_cleanup.py)

</details>



The ASR (Automatic Speech Recognition) subsystem in VoiceStudio handles converting audio into accurately timed and speaker-attributed transcription text. It supports multiple ASR engines with a common interface, enforces execution timeouts to prevent GPU hangs, and provides integration with speaker diarization and forced alignment for professional dubbing workflows. Live CPU-based dictation with low latency is also supported.

---

## ASR Architecture & Engine Registry

VoiceStudio employs an adapter pattern specified by the abstract base class `ASRBackend` to support multiple ASR engines under a unified interface. The system selects or auto-detects an appropriate backend based on the platform and environment.

### Supported Engines

| Engine ID                      | Implementation Class             | Best Use Case                            |
|-------------------------------|--------------------------------|-----------------------------------------|
| `faster-whisper`              | FasterWhisperBackend             | Default on Linux/Windows (GPU/CUDA)     |
| `faster-whisper-isolated`    | IsolatedFasterWhisperBackend     | Stability-focused, runs in subprocess   |
| `mlx-whisper`                | MLXWhisperBackend                | Apple Silicon with Metal acceleration   |
| `parakeet-tdt`               | ParakeetTDTBackend               | State-of-the-art English/European ASR   |
| `sherpa-onnx`                | SherpaDictationBackend           | Live CPU dictation with streaming       |
| `pytorch-whisper`            | PyTorchWhisperBackend            | Last-resort fallback with torch pipeline|

The backends normalize their output to the common OmniVoice format with chunks containing text and timestamps, enabling uniform downstream processing such as segmentation and diarization.

### Natural Language to Code Entity Mapping (ASR Registry)

```mermaid
graph TD
    subgraph "Natural Language Space"
        ASR_Selection["ASR Engine Selection"]
        Transcription["Transcription Task"]
        Isolation["Crash-Isolation"]
    end

    subgraph "Code Entity Space"
        ASR_Selection --> GetActive["get_active_asr_backend()"]
        GetActive --> Registry["_REGISTRY dictionary"]
        Registry --> FasterWhisper["FasterWhisperBackend"]
        Registry --> IsolatedFW["IsolatedFasterWhisperBackend"]
        Registry --> MLX["MLXWhisperBackend"]
        Registry --> PyTorch["PyTorchWhisperBackend"]
        Registry --> Parakeet["ParakeetTDTBackend"]
        Registry --> Sherpa["SherpaDictationBackend"]

        Transcription --> Guarded["run_transcribe_guarded()"]
        Guarded --> Executor["ResilientGpuPool"]
        Isolation --> SubprocessASR["SubprocessASRBackend"]
        SubprocessASR --> Sidecar["sidecar_script()"]
    end

    style GetActive stroke-width:2px,font-weight:bold
    style Guarded stroke-width:2px,font-weight:bold
    style SubprocessASR stroke-width:2px,font-weight:bold
```

**Sources:** [backend/services/asr_backend.py:1-159]()

---

## Crash Isolation & Resilience

### The Problem

Native Whisper-based ASR engines, particularly those relying on CTranslate2 (`faster-whisper` and WhisperX), can occasionally hang or crash due to native GPU library issues such as segmentation faults during cleanup or VRAM contention. This can stall GPU workers and cause apparent backend unavailability to the frontend user.

### Mitigation Strategies

#### 1. Guarded Execution with Timeouts

- `run_transcribe_guarded()` wraps each transcription call submitted to the GPU executor pool with a hard timeout (default 300 seconds, configurable via `OMNIVOICE_ASR_TRANSCRIBE_TIMEOUT_S`).
- If transcription exceeds the timeout, it raises a custom `ASRTimeoutError`.
- `reset_pool_after_wedge()` attempts to drop and recreate the underlying GPU worker to recover from a wedged thread.
- Consecutive timeout streaks are tracked; after two timeouts in a row, a user-facing recommendation is logged to switch to the isolated subprocess engine `faster-whisper-isolated`.
- This mechanism ensures that stuck GPU resources do not permanently block transcription requests.

```mermaid
flowchart TD
    Start["Start Transcribe Request"]
    RunGuarded["run_transcribe_guarded(fn)"]
    Timeout[/"Timeout Exceeded?"/]
    RaiseTimeout["Raise ASRTimeoutError"]
    ResetPool["reset_pool_after_wedge()"]
    Retry["Retry or Fail Request"]
    Success["Return Transcription Result"]

    Start --> RunGuarded --> Timeout
    Timeout -->|Yes| RaiseTimeout --> ResetPool --> Retry
    Timeout -->|No| Success
```

#### 2. Crash-Isolated Subprocess Sidecars

- `IsolatedFasterWhisperBackend` runs the Whisper backend in a separate subprocess using `SubprocessASRBackend`.
- This subprocess communicates with the main backend over a length-prefixed JSON wire protocol.
- If the subprocess crashes or hangs, the main process remains alive and will respawn the sidecar on the next request.
- This approach avoids any GPU or native library hang from taking down the entire backend server.

**Sources:** [backend/services/asr_backend.py:40-159](), [backend/services/subprocess_asr.py:1-60]()

---

## Transcription Pipeline Data Flow

The transcription operation flows through multiple layers to safely produce segmented and diarized transcript data with word-level timing.

```mermaid
sequenceDiagram
    participant Caller as API or Dub Pipeline
    participant Executor as ResilientGpuPool Worker
    participant ASR as ASRBackend (Native or Sidecar)
    participant ForcedAlign as Forced Alignment
    participant Segmenter as Segmentation & Postprocessing

    Caller->>Executor: submit transcribe(audio_path)
    Executor->>ASR: transcribe(audio_path)
    ASR-->>Executor: raw transcript (text + timestamps)
    Executor-->>Caller: raw transcript chunks

    alt Forced Alignment enabled
        Caller->>ForcedAlign: run forced_align(raw segments, audio)
        ForcedAlign-->>Caller: aligned segments with word-level timings
    end

    Caller->>Segmenter: segment_transcript(aligned or raw chunks)
    Segmenter-->>Caller: segmented & cleaned transcript with speaker tags
```

**Key Functions:**

- `run_transcribe_guarded`: Executes the transcribe function on a GPU/CPU thread pool with timeout and error handling [backend/services/asr_backend.py:147-155]().
- `forced_align`: Uses WhisperX's forced alignment model to produce accurate sample-level word timestamps, falling back to original timestamps on failure [backend/api/routers/capture.py:95-106](), [backend/services/asr_backend.py:100-140]().
- `segment_transcript`: Broadcast-grade splitting and merging of transcript chunks into well-formed segments [backend/services/segmentation.py:1-183]().

**Helper Logic:**

- `collapse_repetitive_artifacts`: Removes hallucination-related repetitions found commonly in Whisper outputs (e.g., "like like like") to increase transcript quality [backend/api/routers/capture.py:130-140]().
- `polish_text`: Applies terminal punctuation and casing fixes for better readability and subtitle quality [backend/api/routers/capture.py:140-160]().

**Sources:** [backend/api/routers/capture.py:20-160](), [backend/services/asr_backend.py:140-160](), [backend/services/segmentation.py:1-183]()

---

## Diarization & Forced Alignment

### Speaker Diarization

- VoiceStudio supports speaker diarization using gated pyannote models (`pyannote/speaker-diarization-3.1`), which separate speech into speaker-attributed segments.
- Diarization models require explicit license acceptance and a valid `HF_TOKEN` to download from HuggingFace.
- The diarization pipeline output is merged with ASR segments to assign speaker IDs, either by `assign_speakers_from_diarization` or heuristics [backend/api/routers/dub_core.py:35-38]().

### Forced Alignment

- The WhisperX backend implements forced alignment that refines timestamps for each word to sample-accurate positions using wav2vec2.
- This is critical for dubbing workflows where precise lip-sync timing is needed.
- Forced alignment retries on CPU fallback if Metal backend (MPS) does not support required ops.
- When a target language lacks an aligner model, it defaults to native timestamps without crashing [backend/services/asr_backend.py:95-140]().

**Sources:** [backend/api/routers/dub_core.py:20-45](), [backend/services/asr_backend.py:85-140](), [backend/services/segmentation.py:20-131]()

---

## Streaming Dictation Support (sherpa-onnx)

VoiceStudio integrates the `sherpa-onnx` ONNX runtime ASR backend to provide:

- Real-time, streaming dictation on CPU with partial results per audio chunk.
- Both streaming (online) and offline recognition modes thanks to different recognizer factories (`OnlineRecognizer` and `OfflineRecognizer`).
- Low latency of sub-200ms achievable without GPU dependency.
- An opt-in Acoustic Echo Cancellation (AEC) mode for dictation during audio playback, which receives a reference stream to subtract from microphone input for noise cancellation.

The engine loads int8 quantized models from Hugging Face's repository `csukuangfj/`, supports multi-language recognition, and respects resource constraints such as thread count based on host CPU cores.

---

## Utility Functions: `run_transcribe_guarded` & `reset_pool_after_wedge`

VoiceStudio implements robust error handling to maintain transcription responsiveness:

```python
async def run_transcribe_guarded(executor, fn, *, timeout=300.0, reset_on_timeout=False):
    """
    Runs transcribe function 'fn' in executor with a timeout.
    On timeout, raises ASRTimeoutError and optionally resets the GPU pool.
    """
    task = asyncio.to_thread(executor.submit, fn)
    try:
        return await asyncio.wait_for(task, timeout)
    except asyncio.TimeoutError:
        if reset_on_timeout:
            reset_pool_after_wedge(executor)
        raise ASRTimeoutError("Transcription timed out; backend may be overloaded")

def reset_pool_after_wedge(executor, *, what="ASR") -> bool:
    """
    Attempts to reset an executor (GPU pool) after detecting a hung transcription thread.
    Returns True if reset was successful.
    """
    reset_fn = getattr(executor, "reset", None)
    if callable(reset_fn):
        try:
            reset_fn()
            logger.warning(f"{what} transcribe wedged - reset executor.")
            return True
        except Exception:
            logger.exception(f"Failed to reset {what} executor.")
    return False
```

This approach avoids indefinite stuck states by recovering GPU resources aggressively yet gracefully.

**Sources:** [backend/services/asr_backend.py:150-159](), [backend/services/asr_backend.py:60-90]()

---

## Summary Diagram: From Audio to Transcription Text

```mermaid
flowchart LR
    AudioFile["Audio File (.wav)"]
    TranscribeCall["run_transcribe_guarded(transcribe)"]
    ASREngine["ASRBackend Implementation"]
    ForcedAlign["Forced Alignment (Optional)"]
    Segmenter["Segmentation Pipeline"]
    Diarization["Diarization (Pyannote)"]
    SpeakerAssign["Speaker Assignment"]
    TranscriptionOutput["Final Transcription with Timings & Speakers"]

    AudioFile --> TranscribeCall
    TranscribeCall --> ASREngine
    ASREngine --> ForcedAlign
    ForcedAlign --> Segmenter
    Segmenter --> Diarization
    Diarization --> SpeakerAssign
    SpeakerAssign --> TranscriptionOutput
```

---

## References & Code Annotations

- ASRBackend and engine registry implementation: [backend/services/asr_backend.py:1-159]()
- Crash isolation and guarded transcription: [backend/services/asr_backend.py:60-150](), [backend/services/subprocess_asr.py:1-60]()
- Forced alignment and diarization integration: [backend/api/routers/dub_core.py:20-50](), [backend/services/segmentation.py:1-183]()
- Streaming dictation engine and sherpa-onnx backend: [backend/services/sherpa_dictation.py:1-157]()
- Transcription APIs wrapping guarded execution: [backend/api/routers/dub_core.py:23-41](), [backend/api/routers/capture.py:20-160]()

---

This unified ASR design enables flexible, high-performance transcription with fallback and nuanced timing capabilities critical for VoiceStudio's dubbing and dictation features.

---

# Page: Database, Migrations & Storage

# Database, Migrations & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic.ini](alembic.ini)
- [backend/api/routers/pronunciation.py](backend/api/routers/pronunciation.py)
- [backend/api/routers/setup/download.py](backend/api/routers/setup/download.py)
- [backend/core/db.py](backend/core/db.py)
- [backend/core/db_backup.py](backend/core/db_backup.py)
- [backend/core/path_security.py](backend/core/path_security.py)
- [backend/migrations/env.py](backend/migrations/env.py)
- [backend/migrations/versions/0008_pronunciation_dictionary.py](backend/migrations/versions/0008_pronunciation_dictionary.py)
- [backend/services/hf_cache_repair.py](backend/services/hf_cache_repair.py)
- [backend/services/segmented_download.py](backend/services/segmented_download.py)
- [backend/services/storage_report.py](backend/services/storage_report.py)
- [backend/tests/test_archetype_preview_quality.py](backend/tests/test_archetype_preview_quality.py)
- [docs/downloading-models.md](docs/downloading-models.md)
- [docs/electron-storage.md](docs/electron-storage.md)
- [docs/generation-parameters.md](docs/generation-parameters.md)
- [docs/voice-design.md](docs/voice-design.md)
- [electron/src/main/portable-filename.test.ts](electron/src/main/portable-filename.test.ts)
- [electron/src/main/portable-filename.ts](electron/src/main/portable-filename.ts)
- [scripts/clear-dev-ports.mjs](scripts/clear-dev-ports.mjs)
- [tests/frontend/clearDevPorts.test.mjs](tests/frontend/clearDevPorts.test.mjs)
- [tests/test_alembic_ini_locale.py](tests/test_alembic_ini_locale.py)
- [tests/test_corrupt_weights_recovery_1406.py](tests/test_corrupt_weights_recovery_1406.py)
- [tests/test_db_backup_concurrent_slots.py](tests/test_db_backup_concurrent_slots.py)
- [tests/test_db_migration_safety.py](tests/test_db_migration_safety.py)
- [tests/test_download_range_contract.py](tests/test_download_range_contract.py)
- [tests/test_download_resume_evidence.py](tests/test_download_resume_evidence.py)
- [tests/test_fdl_segmented_download.py](tests/test_fdl_segmented_download.py)
- [tests/test_hf_cache_repair.py](tests/test_hf_cache_repair.py)
- [tests/test_identity_paths_survive_the_rename.py](tests/test_identity_paths_survive_the_rename.py)
- [tests/test_install_disk_full.py](tests/test_install_disk_full.py)
- [tests/test_model_cache_repair.py](tests/test_model_cache_repair.py)
- [tests/test_model_manager_preload.py](tests/test_model_manager_preload.py)
- [tests/test_portable_filename.py](tests/test_portable_filename.py)
- [tests/test_pronunciation_api.py](tests/test_pronunciation_api.py)
- [tests/test_segmented_download_default.py](tests/test_segmented_download_default.py)
- [tests/test_storage_partials_regression.py](tests/test_storage_partials_regression.py)
- [tests/test_truncated_download_retry.py](tests/test_truncated_download_retry.py)

</details>



VoiceStudio’s persistence layer is built around a local-first architecture combining a **SQLite** relational database for metadata with a well-organized hierarchical filesystem layout for large assets, such as reference audio, generated outputs, and machine learning models. Data integrity, upgrade safety, resumable downloads, and secure path handling are implemented to support robust user experiences and avoid data loss in updates or partial interruptions.

---

## Data Directory Layout and Storage Organization

VoiceStudio stores all persistent data under a platform-specific "data directory," denoted as `DATA_DIR` in the code. This directory structure supports clear separation of various data categories for voice cloning, project output, and model caching.

| Category            | Typical Subdirectory / File                  | Description                                    |
|---------------------|----------------------------------------------|------------------------------------------------|
| Voice Profiles      | `DATA_DIR/voices`                            | `.wav` reference audio files for voice clones |
| Generated Outputs   | `DATA_DIR/outputs`                           | Synthesized audio and dub jobs output          |
| Dub Jobs            | `DATA_DIR/dub_jobs`                          | Data related to dubbing projects                |
| Batch Jobs          | `DATA_DIR/batch`                             | Batch processing data                            |
| Preview Cache       | `DATA_DIR/preview`                           | Cached preview audio                             |
| SQLite Database     | `DATA_DIR/omnivoice.db`                      | Core SQLite DB file storing metadata            |
| Engine Installations | `DATA_DIR/engines/<engine_id>/.venv`        | Isolated virtual environments for sidecar engines with weights |
| Model Cache         | Configured by env `OMNIVOICE_CACHE_DIR`      | Stores downloaded TTS, ASR, and diarization model weights |

This layout allows clear categorization and facilitates efficient disk usage reporting and cleanup.

**Sources:**  
[tests/test_identity_paths_survive_the_rename.py:59](), [backend/core/config.py](), [backend/api/routers/profiles.py:12-13](), [services/storage_report.py:1-189]()

---

## SQLite Database Schema and Core Tables

VoiceStudio's core database schema is defined as a string constant `_BASE_SCHEMA` in `backend/core/db.py` that runs on startup/init. The schema is designed to encompass voice profiles, generation and dubbing history, project management, settings, jobs, and glossary terms for translation.

### Important Tables

| Table Name             | Role                                                                                  | Key Columns                                              |
|-----------------------|---------------------------------------------------------------------------------------|----------------------------------------------------------|
| `voice_profiles`       | Stores metadata about saved voice clones and voice designs                           | `id`, `name`, `ref_audio_path`, `instruct`, `kind`, `vd_states` |
| `generation_history`   | Records of all TTS generation requests and their outputs                             | `id`, `profile_id (FK)`, `audio_path`, `duration_seconds` |
| `dub_history`          | Metadata for dubbing jobs, including segments, duration, and track info              | `id`, `filename`, `tracks` (JSON), `content_hash`         |
| `studio_projects`      | Manages video/audio projects for dubbing and voice assignment                        | `id`, `name`, `video_path`, `state_json`                  |
| `export_history`       | Export operations for delivering synthesized content                                 | `id`, `filename`, `destination_path`                      |
| `mcp_client_bindings`  | Bindings between external MCP voice agents and VoiceStudio profiles                  | `client_id`, `profile_id`, `default_engine`               |
| `settings`             | Simple key-value store for encrypted per-installation settings                       | `key`, `value`, `updated_at`                              |
| `pronunciation_entries`| User-custom pronunciation dictionary entries used for TTS text normalization        | `term`, `replacement`, `language`, `enabled`             |
| `jobs`                 | Asynchronous task management (e.g., batch jobs)                                     | `id`, `type`, `status`, `project_id`, `meta_json`        |
| `job_events`           | Event logs for jobs, ordered by sequence                                            | `job_id`, `seq`, `payload`                                |
| `call_sessions`        | Metadata about phone call agents                                                    | `id`, `direction`, `remote_number`, `profile_id`, `engine` |

### Relations Diagram (ER):

```mermaid
erDiagram
    "voice_profiles [db.py]" ||--o{ "generation_history [db.py]" : "profile_id"
    "voice_profiles [db.py]" ||--o{ "mcp_client_bindings [db.py]" : "profile_id"
    "studio_projects [db.py]" ||--o{ "glossary_terms [db.py]" : "project_id"
    "jobs [db.py]" ||--o{ "job_events [db.py]" : "job_id"

    "voice_profiles [db.py]" {
        string id PK
        string kind "clone | design"
        string ref_audio_path
        string instruct "instruct string"
        string vd_states "JSON object for voice design states"
    }
    "generation_history [db.py]" {
        string id PK
        string profile_id FK
        string audio_path
        float duration_seconds
    }
    "mcp_client_bindings [db.py]" {
        string client_id PK
        string profile_id FK
        string default_engine
    }
```

This schema underpins all user and engine metadata persistence in VoiceStudio.

**Sources:**  
[backend/core/db.py:40-179](), [backend/api/routers/profiles.py:54-61]()

---

## Database Connection and Transaction Management

To interact with the SQLite database, VoiceStudio exposes a utility context manager `db_conn()`:

- Opens a new connection to the database file at `DB_PATH`.
- Sets SQLite PRAGMA for:
  - `journal_mode=WAL` for concurrency-friendly write-ahead logging.
  - `foreign_keys=ON` enforcing relational integrity.
- Uses `sqlite3.Row` as the row factory, enabling dictionary-style row access.
- Commits transactions automatically on normal exit.
- Rolls back upon any exception to maintain consistency.
- Always closes the connection regardless of outcome.

### Example Usage Pattern

```python
from core.db import db_conn

with db_conn() as conn:
    cursor = conn.execute("SELECT * FROM voice_profiles")
    for row in cursor:
        print(row["name"])  # dict-like
```

This pattern protects from leakage of database locks or partial writes.

**Sources:**  
[backend/core/db.py:15-38]()

---

## Database Migrations & Upgrade Safety

VoiceStudio uses both **Alembic** migrations and a lightweight **additive reconciliation** layer for schema evolution:

### Alembic Migrations

Alembic handles explicit versioned schema upgrades. Migration scripts live within the `backend/migrations/versions/` directory and use standard Alembic commands under `backend/migrations/env.py`.

During backend startup:

- Alembic reviews DB `alembic_version` against migration history.
- Pending migrations trigger a schema update via `alembic upgrade head`.
- To guard user data, before applying migrations the system snapshots the live DB file to a backup file named like `omnivoice.db.backup-<version>-<n>`, using SQLite's online backup API (not a naive file copy) [core/db_backup.py]. 
- Only a limited number of backups are kept (`KEEP_BACKUPS=3`), older ones are pruned.
- If migrations fail mid-flight, startup halts immediately with a `MigrationError` to prevent corrupted schema usage.

This approach guarantees data safety and manual recovery capability during upgrades.

### Additive Schema Reconciliation

Alembic migrations do not always add small columns or tweaks during rapid feature iterations. For this, the backend uses a reconciliation function `_migrate` which:

- Queries `PRAGMA table_info` for existing columns.
- Compares against a list of expected columns with types/defaults.
- Executes SQL `ALTER TABLE ... ADD COLUMN IF NOT EXISTS ...` for missing columns.
- Runs this migration-on-startup after loading the base schema but before Alembic migrations.
- Ensures new columns appear without destructive operations or full migration restarts.

### Migration Bootstrapping Diagram

```mermaid
graph TD
    subgraph "DB_Init [db.py]"
        A["Load _BASE_SCHEMA (CREATE TABLE IF NOT EXISTS)"] --> B["Add missing columns with _migrate()"]
        B --> C["Check Alembic Version"]
        C --> D{"Pending Alembic Migrations?"}
        D -- Yes --> E["Create DB Backup (db_backup.snapshot_before_migration)"]
        E --> F["Run Alembic Upgrade Head"]
        D -- No --> G["Migration complete"]
        F --> G
    end

    subgraph "Files"
        H["Database at DB_PATH"] -.-> A
        I["alembic.ini + migrations folder"] -.-> F
        J["Backup files `omnivoice.db.backup-*`"] -.-> E
    end

    G --> K["Backend Startup / FastAPI Ready"]
```

**Sources:**  
[backend/core/db.py:207-225](), [core/db_backup.py:1-180](), [backend/migrations/env.py](), [tests/test_db_migration_safety.py:1-47]()

---

## Database Backups Cross Multiple Concurrent Slots

When multiple processes or threads snapshot the DB simultaneously during migrations (rare but possible during rapid restarts), the backup mechanism ensures unique recovery files for each snapshot by:

- Allocating a *reservation* file `.reserve` with a unique counter suffix.
- Preventing one backup from overwriting another.
- Cleaning up reservation files from dead or stale processes over time.

This robustness avoids backup race conditions and preserves snapshot recovery.

**Sources:**  
[tests/test_db_backup_concurrent_slots.py:1-96](), [core/db_backup.py:90-180]()

---

## Path Security and Authorization

Persistent filesystem paths stored in the database or passed from clients are treated as untrusted.

To ensure safe file access and prevent directory traversal or symlink escape vulnerabilities, VoiceStudio uses `core/path_security.py` with:

- `safe_filename(value)`: Enforces a bare filename with no traversal, no reserved names (Windows-specific: CON, PRN, NUL, COM1..COM9...), no trailing dots/spaces or control characters.
- `portable_filename(value)`: Repairs arbitrary strings containing invalid filename characters into safe, portable names compatible with all desktop OSes, preserving extensions.
- `resolve_within(root, path)`: Resolves a path string strictly beneath a known root directory, rejecting absolute, relative (`..`), or symlink-escaping paths. It verifies containment by resolving and comparing common path prefixes.

This layer enforces filesystem trust boundaries at runtime before any file operations.

**Sources:**  
[backend/core/path_security.py:1-127]()

---

## Storage Disk Usage Reporting

The backend provides a comprehensive **storage report** used by the Settings → Storage UI panel. This report includes:

- Disk volume statistics: total size, used, free, grouped by device ID (`st_dev`).
- Per-category directory sizes, including:
  - HF model cache size with top 10 largest model directories.
  - Data directory components (`voices`, `outputs`, `dub_jobs`, `batch`, `preview`) and `other` for unknown files.
  - Engine venvs under `DATA_DIR/engines/**/.venv`.
  - OS temp directories where any `omnivoice*` files reside.
- Warnings for any low disk space, volume pressure (free space below threshold), or unreadable paths.
- Bounded directory traversals that abort after timeout (default 10 seconds) to avoid UI locks, returning partial counts with warning.
- Results are cached per process for 5 minutes to reduce repeated expensive scans.

### Example Usage Overview

```python
from services.storage_report import build_report

report = build_report(data_dir='/path/to/data', engines_dir='/path/to/data/engines',
                      hf_cache_dir='/path/to/hf_cache', temp_root='/tmp')

print(report["categories"])  # Per-category usage stats
print(report["warnings"])    # Any disk warnings or unreadable paths
```

**Sources:**  
[services/storage_report.py:1-189](), [tests/test_storage_partials_regression.py:1-157]()

---

## Segmented and Resumable Model Downloads

Downloading large TTS and ASR model weights requires robust, resumable, and efficient transport:

- The core downloader attempts to use **Xet** (an advanced parallel chunk HTTP downloader) by default.
- For legacy or fallback scenarios, the backend provides `services/segmented_download.py`, a segmented downloader mimicking IDM/uGet style:
  - Splits large files into parallel byte-range HTTP requests.
  - Resumes partial downloads by tracking completed segments in adjacent `.done` JSON manifests.
  - Limits segment size (between 4MB and 16MB) for reliability on flaky links.
  - Only forwards the Hugging Face authentication token to trusted domains (`huggingface.co`, `hf.co`), never sending it to CDN hosts.
  - Performs manual HTTP redirect following with authentication stripping on cross-host redirects.
  - Supports cancellation checks during download.
  - On success, replaces `.part` temporary partial file atomically with final file.
  - Safely preallocates file size in advance for efficient disk use.

This downloader is used by the `/models/install` endpoint and corresponding background workers to maintain model cache integrity and speed.

### Download Planning Diagram

```mermaid
graph TD
    A["Start segmented_download(url, dest)"]
    B["Resolve final URL, size, accept-ranges (HEAD requests)"]
    C{"Accepts Ranges AND size known?"}
    D["Fallback: Single stream download"]
    E["Load partial manifest (.part.done)"]
    F["Preallocate partial file size"]
    G["Plan byte-range segments"]
    H["Parallel HTTP GET per byte-range"]
    I["Write completed segments to partial file"]
    J["Update manifest with done segments"]
    K["On success, rename .part → dest"]
    
    A --> B --> C
    C -- No --> D --> K
    C -- Yes --> E --> F --> G --> H --> I --> J --> K
```

**Sources:**  
[services/segmented_download.py:1-172](), [backend/api/routers/setup/download.py:1-164]()

---

## Model Cache Repair & Self-Healing

Incomplete or corrupt model caches are a common source of user failures with multi-GB model files downloaded from Hugging Face.

VoiceStudio's cache repair strategy implements:

- **Detection of incomplete cache errors:**
  - Interprets OSError exceptions mentioning missing or unreadable model shard files.
- **Repair ladder:**
  - On first failure, attempts an in-place `huggingface_hub.snapshot_download` resume which auto-fetches missing files.
  - If resume fails repeatedly, a forced complete re-download is triggered to replace corrupt blobs.
- **Dangling symlink detection:**
  - Detects and removes broken symlinks inside HF cache snapshot directories to fix broken model linkages.
- **Retry logic:** Retries loading the model after repair, avoiding manual user intervention.
- **Test coverage:** Multiple regression tests confirm this mechanism against corrupt cache scenarios.

This robust self-healing strategy drastically reduces user friction from partial downloads, network disruptions, and file corruption.

**Sources:**  
[tests/test_model_cache_repair.py:1-174](), [tests/test_corrupt_weights_recovery_1406.py:1-165](), [services/hf_cache_repair.py:1-170]() (not shown but closely related)

---

# Summary Mermaid Diagram: Core Database and Storage Components

```mermaid
graph TD
    subgraph Data Persistence
        DB["SQLite Database (omnivoice.db)"] --> Profiles["voice_profiles Table"]
        DB --> History["generation_history, dub_history, jobs"]
        Profiles --> Mappings["MCP Client Bindings"]
        DB --> Settings["settings Table"]
        DB --> Glossary["glossary_terms Table"]
    end

    subgraph Storage Layout
        DataDir["DATA_DIR (voices, outputs, dub_jobs, ... )"]
        CacheDir["Model Cache (OMNIVOICE_CACHE_DIR)"]
        EnginesDir["DATA_DIR/engines (sidecar venvs + weights)"]
        DataDir --- DB
        CacheDir --- "model downloads"
        EnginesDir --- "engine venvs + weights"
    end

    subgraph Downloads & Repair
        Downloader["SegmentedDownLoader (segmented_download.py)"]
        HFRepair["HF Cache Repair (hf_cache_repair.py)"]
        Downloader --> CacheDir
        HFRepair --> CacheDir
    end

    DB --> Backup["DB Migration Backups (db_backup.py)"]
    Backup --> DB
    DB --> Migration["Alembic Migrations (env.py)"]
    Migration --> DB
    Migration --> Backup

    style DataDir stroke-width:1px,stroke:#999,stroke-dasharray: 5 5
    style DB stroke-width:1px,stroke:#333
    style CacheDir stroke-width:1px,stroke:#999,stroke-dasharray: 5 5
    style EnginesDir stroke-width:1px,stroke:#999,stroke-dasharray: 5 5
    style Downloader stroke-width:1px
    style HFRepair stroke-width:1px
```

---

# Detailed Components Summary

| Feature / Component              | Implementation / Key Files                        | Description |
|---------------------------------|-------------------------------------------------|-------------|
| SQLite schema                   | `backend/core/db.py` `_BASE_SCHEMA`              | Defines core tables for voices, projects, jobs, settings |
| DB connection context manager   | `backend/core/db.py: db_conn()`                   | Auto commit/rollback with WAL mode and FK enforcement |
| Alembic migrations             | `backend/migrations/env.py` + `alembic.ini`       | Version-controlled migrations applied at startup |
| DB backup snapshots             | `core/db_backup.py`                                | Snapshots DB pre-migration using SQLite API, with concurrency-safe slots |
| Path security / authorization   | `backend/core/path_security.py`                    | Validates and resolves paths relative to allowed roots; prevents traversal |
| Storage reporting               | `services/storage_report.py`                       | Bounded directory scans for detailed disk usage by category with warnings |
| Segmented and resumable downloads| `services/segmented_download.py` + `backend/api/routers/setup/download.py` | Parallel HTTP byte-range downloads with cancellation and progress |
| Model cache repair              | `services/hf_cache_repair.py` (referenced tests)  | Detects broken/missing files or symlinks and triggers redownload |
| Data directory layout          | Per platform in `core/config.py`                   | Standard voice and output directories with explicit engines venv folder |

---

This design ensures safe, reliable, and maintainable storage at VoiceStudio’s backend that can evolve without data loss across updates and provide clear diagnostics for user disk consumption and model integrity.

**Complete Implementation Sources:**  
- [backend/core/db.py:1-197]()  
- [core/db_backup.py:1-180]()  
- [backend/migrations/env.py]()  
- [backend/api/routers/setup/download.py:1-164]()  
- [services/segmented_download.py:1-172]()  
- [services/storage_report.py:1-189]()  
- [backend/core/path_security.py:1-127]()  
- [tests/test_db_backup_concurrent_slots.py:1-96]()  
- [tests/test_storage_partials_regression.py:1-157]()  
- [tests/test_model_cache_repair.py:1-174]()  
- [tests/test_corrupt_weights_recovery_1406.py:1-165]()

---

# Page: Error Classification, Diagnostics & Self-Healing

# Error Classification, Diagnostics & Self-Healing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/public_engine_metadata.py](backend/api/public_engine_metadata.py)
- [backend/core/diagnose.py](backend/core/diagnose.py)
- [backend/core/error_docs_map.py](backend/core/error_docs_map.py)
- [backend/core/error_journal.py](backend/core/error_journal.py)
- [backend/core/failure.py](backend/core/failure.py)
- [backend/services/engine_evidence.py](backend/services/engine_evidence.py)
- [electron/src/renderer/src/components/crash-details.tsx](electron/src/renderer/src/components/crash-details.tsx)
- [electron/src/renderer/src/components/report-bug.test.tsx](electron/src/renderer/src/components/report-bug.test.tsx)
- [electron/src/renderer/src/components/report-bug.tsx](electron/src/renderer/src/components/report-bug.tsx)
- [electron/src/shared/utils/bugReport.js](electron/src/shared/utils/bugReport.js)
- [electron/src/shared/utils/bugReport.test.js](electron/src/shared/utils/bugReport.test.js)
- [electron/src/shared/utils/errorDocsMap.test.ts](electron/src/shared/utils/errorDocsMap.test.ts)
- [electron/src/shared/utils/errorDocsMap.ts](electron/src/shared/utils/errorDocsMap.ts)
- [tests/backend/core/test_error_docs_map.py](tests/backend/core/test_error_docs_map.py)
- [tests/test_cold_load_exclusion_2394.py](tests/test_cold_load_exclusion_2394.py)
- [tests/test_diagnose.py](tests/test_diagnose.py)
- [tests/test_diagnostic_bundle.py](tests/test_diagnostic_bundle.py)
- [tests/test_engine_docs.py](tests/test_engine_docs.py)
- [tests/test_engine_execution_evidence.py](tests/test_engine_execution_evidence.py)
- [tests/test_engine_unavailable_reason_1866.py](tests/test_engine_unavailable_reason_1866.py)
- [tests/test_failure_classify.py](tests/test_failure_classify.py)
- [tests/test_host_memory_failure_2462.py](tests/test_host_memory_failure_2462.py)
- [tests/test_model_load_extends_generate_budget.py](tests/test_model_load_extends_generate_budget.py)

</details>



VoiceStudio implements a unified, structured error handling and diagnostic framework that transforms low-level failures such as CUDA OOMs, broken Python environments, I/O errors, or HuggingFace authentication issues into consistent, sanitized, and actionable error reports. This enables user-facing hints, instructive documentation deep linking, and automated or manual recovery workflows embedded across backend pipelines and engine subsystems.

This page documents the implementation and data flows behind this system as found primarily in `backend/core/failure.py` and allied modules, including:
- Failure taxonomy and sanitization
- Public API safe error message exposures
- The recent backend error journal ring buffer
- Diagnostic self-check suite for install-time and runtime validation
- Execution evidence snapshots for engines
- Diagnostic bundle generation and crash journaling
- Bug report assistance and automated self-healing

---

## 1. Failure Taxonomy & Sanitization (`failure.py`)

`backend/core/failure.py` defines the canonical taxonomy and sanitization rules for backend errors, ensuring every failure event emitted by diverse components produces a **non-empty**, structured, and scrubbed error report.

### Core Guarantees

- **Non-empty Reason:** Every failure event has a `reason` string, falling back to the exception class name if no message is present.
- **Sanitization:** Sensitive values like HuggingFace tokens, environment secrets, and absolute user paths are redacted (`***REDACTED***`) to preserve user privacy.
- **Single Taxonomy Source:** Failure classes are cross-referenced against a shared docs map in `core.error_docs_map` to maintain stable documentation references without duplication or drift.

The module defines several specialized error classes tied to media issues, such as `NoAudioTrackError` and `InvalidMediaFileError`, which carry well-known user-facing messages and codes (e.g., `no_audio_track`) for consistent client reporting and handling.

### Classification

The `classify(reason: str | Exception)` function performs best-effort fuzzy classification of error messages or exception instances into stable taxonomy keys (e.g., `GPU_OOM`, `HF_AUTH_FAILED`). It relies on carefully curated substring and regex pattern matches for identifying:

- GPU out-of-memory conditions (`cuda out of memory`, `mps backend out of memory`)
- HuggingFace authentication errors (HTTP 401/403 and specific error codes)
- Disk full errors (`no space left on device`, `errno 28`)
- Common Python import or environment failures (`ModuleNotFoundError`, corrupted venv)
- Network connectivity errors (`connection reset`, `timed out`)
- Temporary video download failures and unsupported URLs

### Hint Attachments

Each class key maps to an actionable user hint string (e.g., `Close other GPU-heavy apps or switch to CPU.`) which supplements error reports with precise next-step guidance. These hints correspond directly with shared error documentation topics, ensuring UI consistency [backend/core/failure.py:1-135]().

---

## 2. Public Error Safety & Engine Metadata Exposure (`public_engine_metadata.py`)

Errors and diagnostics that cross backend-to-frontend API boundaries are sanitized further to avoid leaking secrets or local filesystem paths.

### Diagnostic Reason Mapping

`public_backends(entries: list[dict])` takes raw engine diagnostic entries (sometimes containing private paths or tokens) and returns a safe version by replacing `reason` fields with stable, public-friendly messages based on classification patterns.

For example:

- An error mentioning a missing package (`not installed`) is replaced by `"This engine's package isn't installed yet. Install it from Model Catalogue."`
- License gating failures preserve specific language so UI license acceptance flows operate correctly.
- Platform incompatibilities and configuration gaps emit distinct install guides or configuration prompts.

This layer is critical for security-sensitive messaging and clear UI feedback for engine availability and activation errors [backend/api/public_engine_metadata.py:1-150]().

---

## 3. Recent Error Journal Ring (`error_journal.py`)

The backend maintains an in-memory ring buffer and a persisted JSONL journal of recent backend errors for in-app diagnostics and bug report logs.

### Functionality

- Called from the global exception handler (`main.py`), every unhandled exception is recorded here with consistent classification (`GPU_OOM`, `DISK_FULL`, `HF_AUTH_FAILED`, etc.).
- Maintains deduplicated entries with occurrence counts for repeated errors during runtime, enabling efficient user notifications like "x14 errors since start."
- Presanitized data ensures all output is free of private user or environment information.
- Journal persists to file (`error_journal.jsonl`) for post-mortem and survives backend restarts or crashes.

The journal supports UI surfaces displaying the latest backend error and metadata for bug reports [backend/core/error_journal.py:1-170]().

---

## 4. Self-Check Diagnostic Suite (`diagnose.py`)

VoiceStudio provides a comprehensive self-test diagnostic suite for runtime environment health and install validation. It forms the core of the "Run self-check" feature in Settings and a CLI option for headless troubleshooting.

### Components and Checks

- **Python Runtime:** Verify runtime version and platform.
- **Compute Device:** Detect CUDA, ROCm, MPS availability and warnings.
- **Media Engine:** Locate and validate bundled or system `ffmpeg`/`ffprobe`.
- **HuggingFace Token:** Confirm presence of authentication token.
- **Disk Space:** Ensure data directory has sufficient free space (thresholds for FAIL <2GB, WARN <10GB).
- **Directory Permissions:** Test write permissions in `DATA_DIR`.
- **Network Connectivity:** (Optional) Test reachability of HuggingFace Hub.

Each check returns a structured dict with `id`, `label`, `status` (`ok`, `warn`, `fail`), redacted `detail`, and optional `hint`. These are scrubbed and ready for safe reporting through the API or CLI.

This suite enables users and support staff to quickly diagnose common misconfigurations or resource constraints [backend/core/diagnose.py:1-187]().

---

## 5. Engine Execution Evidence (`engine_evidence.py`)

The `services.engine_evidence` module produces sanitized reproducible snapshots of engine runtime states, facilitating debugging and error classification.

### Key Features

- Extracts runtime versions of key dependencies (`python`, `torch`, `ctranslate2`, `onnxruntime`, `mlx`).
- Probes engine instances for loaded state, actual execution device, provider, precision/quantization, and fallback reasons.
- Detects subprocess isolation to infer whether memory usage is observable by the parent.
- Sanitizes device names, truncates long strings, and redacts tokens or paths from GPU names.
- Also tracks fallback contexts (e.g., CPU fallback reasons, fallback stage like model load or preflight).

These snapshots are embedded in diagnostic bundles and bug reports to clarify engine failure contexts without leaking sensitive details [backend/services/engine_evidence.py:1-139]().

---

## 6. Diagnostic Bundles, Crash Journaling & Bug Reports

The complete diagnostics system generates comprehensive bundles combining:

- Scrubbed backend log tails
- The recent error journal snapshot
- Runtime engine evidence and metadata
- System self-check results
- Historical crash logs and exit codes

These bundles power the UI's bug report wizard which preformats detailed GitHub issues and prompts users with remediation steps based on failure classification.

Furthermore, the Electron desktop shell supervises the backend process lifecycle robustly with restart limits and crash journaling, enabling self-healing workflows or guiding users to run environment repair scripts.

The UI layer (`electron/src/renderer/src/components/report-bug.tsx`) integrates these diagnostics asynchronously, collects recent backend contact data, and enriches bug reports with device and engine status metadata.

---

## Implementation Flow Diagrams

### 1. Error Failure Event Flow in Backend

```mermaid
graph TD
    subgraph Backend Error Handling
        F[Exception Raised]
        C[classify_exception(reason)]
        S[sanitize & redact secrets]
        J[append_to_error_journal]
        R[return structured failure event]
    end

    F --> C --> S --> J --> R
```

This flow shows how backend exceptions are classified, scrubbed, recorded, and returned in a consistent format to callers.

**Sources:** [backend/core/failure.py:1-170](), [backend/core/error_journal.py:1-170]()

---

### 2. Bridging Natural Language to Code Entities: Failure Taxonomy

```mermaid
graph LR
    NL1["GPU out of memory error"]
    NL2["HuggingFace 401 auth failure"]
    NL3["Missing package ImportError"]

    CE1[failure.classify() ➔ "GPU_OOM"]
    CE2[failure.classify() ➔ "HF_AUTH_FAILED"]
    CE3[failure.classify() ➔ "TRANSFORMERS_IMPORT"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```

This diagram links commonly reported natural language error descriptions to the precise failure classification keys produced by `failure.classify()`.

**Sources:** [backend/core/failure.py:130-170](), [tests/test_failure_classify.py:1-140]()

---

### 3. Diagnostic Lifecycle from System to UI

```mermaid
graph LR
    CLI["python main.py --diagnose"] --> BACKEND_DIAG["diagnose.py self-check suite"]
    API["GET /system/diagnose"] --> BACKEND_DIAG
    BACKEND_DIAG --> SCRUBBING["core.scrub sanitization"]
    BACKEND_DIAG --> FRONTEND_UI["Settings About Tab & Bug Report UI"]
    BUG_REPORT_UI --> GITHUB["Prefilled GitHub Issues & Hints"]
```

This architecture illustrates how the diagnostic checks are invoked, sanitized, and exposed to users and support workflows downstream.

**Sources:** [backend/core/diagnose.py:1-187](), [electron/src/renderer/src/components/report-bug.tsx:1-172]()

---

# Summary

VoiceStudio's error classification, diagnostics, and self-healing subsystem is a carefully engineered multi-component framework featuring:

- A single source of truth for failures (`failure.py`)
- Structured error events sanitized to exclude secrets and paths
- A backend error ring journal enabling real-time and post-mortem error tracking
- A self-check diagnostic suite validating runtime and install health
- Execution evidence snapshotting for TTS/ASR engines' runtime environment
- Public-facing error message mapping for safe UI presentation
- Integrated crash journaling and a user-facing bug reporting system embedded in the Electron shell

This comprehensive system provides both users and developers with precise failure insights and actionable remediation, improving reliability and user experience across the VoiceStudio platform.

---

## Sources

- backend/core/failure.py:1-135,137-170  
- backend/core/error_journal.py:1-170  
- backend/core/diagnose.py:1-187  
- backend/api/public_engine_metadata.py:1-150  
- backend/services/engine_evidence.py:1-140  
- electron/src/renderer/src/components/report-bug.tsx:1-172  
- tests/test_failure_classify.py:1-141

---

# Page: Settings, Preferences & Hardware Detection

# Settings, Preferences & Hardware Detection (Section 2.6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/settings.py](backend/api/routers/settings.py)
- [backend/api/routers/setup/wizard.py](backend/api/routers/setup/wizard.py)
- [backend/api/routers/system.py](backend/api/routers/system.py)
- [backend/api/schemas.py](backend/api/schemas.py)
- [backend/core/device_caps.py](backend/core/device_caps.py)
- [backend/core/gpu_inventory.py](backend/core/gpu_inventory.py)
- [backend/core/gpu_report.py](backend/core/gpu_report.py)
- [backend/core/nvidia_smi.py](backend/core/nvidia_smi.py)
- [backend/services/settings_store.py](backend/services/settings_store.py)
- [docs/STRUCTURE.md](docs/STRUCTURE.md)
- [docs/electron-performance.md](docs/electron-performance.md)
- [electron/src/renderer/src/features/settings/performance-settings.test.tsx](electron/src/renderer/src/features/settings/performance-settings.test.tsx)
- [electron/src/renderer/src/features/settings/performance-settings.tsx](electron/src/renderer/src/features/settings/performance-settings.tsx)
- [electron/src/renderer/src/features/settings/use-settings-action.test.ts](electron/src/renderer/src/features/settings/use-settings-action.test.ts)
- [electron/src/renderer/src/features/settings/use-settings-action.ts](electron/src/renderer/src/features/settings/use-settings-action.ts)
- [tests/backend/services/test_settings_store.py](tests/backend/services/test_settings_store.py)
- [tests/backend/test_compute_device_settings.py](tests/backend/test_compute_device_settings.py)
- [tests/fixtures/api_routes.txt](tests/fixtures/api_routes.txt)
- [tests/test_gpu_report_amd_windows.py](tests/test_gpu_report_amd_windows.py)
- [tests/test_hf_mirror_settings.py](tests/test_hf_mirror_settings.py)
- [tests/test_llm_providers_router.py](tests/test_llm_providers_router.py)
- [tests/test_logging_utils.py](tests/test_logging_utils.py)
- [tests/test_nvidia_gpu_selection.py](tests/test_nvidia_gpu_selection.py)
- [tests/test_router_smoke.py](tests/test_router_smoke.py)
- [tests/test_setup_preflight.py](tests/test_setup_preflight.py)
- [tests/test_sidecar_stdout_isolation_1428.py](tests/test_sidecar_stdout_isolation_1428.py)
- [tests/test_structure_doc.py](tests/test_structure_doc.py)
- [tests/test_why_no_gpu_1274.py](tests/test_why_no_gpu_1274.py)

</details>



## Purpose and Scope

This page provides an in-depth technical overview of the VoiceStudio backend's settings, preferences, and hardware detection subsystems. It covers how system and user preferences are managed and persisted securely, how hardware capabilities such as GPUs are detected and reported, how compute device selection and CUDA adapter pinning are implemented, and how performance profiles and usage budgets are maintained and enforced.

Specifically, this page details:

- The `/system` and `/api/settings` FastAPI routers exposing system info and user preferences interfaces.
- The encrypted settings store (`settings_store.py`) that manages sensitive user secrets like HuggingFace (HF) tokens.
- HF token resolution, verification, and token state handling.
- Device capabilities detection, including GPU inventory, VRAM sizing, vendor identification, and CUDA vs ROCm vs MPS backend detection.
- CUDA device selection and environment variable control.
- Performance profiles with presets like "fast", "balanced", "quality", and "max" and their scoped application (global or per engine family).
- Setup wizard preflight health checks performed at first-run to validate system resources and hardware suitability.
- Utility functions and dependencies that bridge user-visible settings and internal state.
- Hardware reporting using tools like `nvidia-smi` and native platform introspection.
- Integration of these subsystems into the main backend startup lifecycle and UI settings page through reactive APIs.

This page is a LEAF page with no child pages and focuses on the core backend implementation across routers, services, and core modules to enable safe, robust, and user-friendly hardware and preference management.

---

## 1. Routers: `/system` and `/api/settings`

### 1.1 `/system` Router

Defined in `backend/api/routers/system.py`, the `/system` router is gated by an admin dependency requiring loopback access or proper API keys for server mode. This guarantees security for endpoints that can affect system state or reveal sensitive info.

Key responsibilities:

- Report system info such as CPU model, RAM usage, GPU device name, VRAM, GPU backend type, and platform details.
- Provide access to logs, crash reports, and memory flushing endpoints.
- Expose GPU and device selection status.
- Serve diagnostic data including `/system/diagnose` and `/system/hf-token/state`.
- Detect CPU model via platform-specific methods (`_detect_cpu_model`).
- Detect GPU and VRAM via Torch and native OS tools (`_detect_gpu` and `_detect_os_gpu_name`).
- Integrate with `nvidia-smi` when available for detailed NVIDIA GPU info.
- Cache flags for CUDA, MPS, XPU availability at module load for fast access.
- Have system-level endpoints for setting environment variables in prefs securely.

The router ensures consistent hardware and system reporting to the frontend and other components.

### 1.2 `/api/settings` Router

Located in `backend/api/routers/settings.py`, also gated by admin authentication, this router exposes user-configurable settings and secrets management APIs.

Key endpoints include:

- **HF token management**: Saving (`POST /hf-token`), clearing (`DELETE /hf-token`), and state reporting (`GET /hf-token/state`). These interact with the encrypted settings store and the `token_resolver` service for token validation and resolution.
- **Performance profiles**: 
  - Reading current global and per-engine family speed/quality preferences (`GET /performance-profile`).
  - Setting performance tiers with validation and concurrency guards (`PUT /performance-profile`).
- **Torch compile workaround toggle** (partially shown).
- Other preferences handled similarly (not fully shown).
- Uses Pydantic request/response models and integrates imports and error handling.

This router acts as the backend API for persistent user preferences and secrets, securely managing them and exposing them to authorized clients.

---

## 2. Encrypted Preferences & Secrets Store (`settings_store.py`)

Implemented in `backend/services/settings_store.py`, this module manages persistence of sensitive secrets like the HuggingFace (HF) API token and later LLM provider API keys.

Key aspects:

- Uses SQLite `settings` table for durable key-value persistence.
- Encrypts secrets at rest using symmetric AEAD encryption with `cryptography.fernet.Fernet`.
- The Fernet key is derived uniquely per install via `services._secret_key.derive_fernet_key()`, so secrets are bound cryptographically to the machine/install.
- Provides API to get/set/clear the HF token:
  - `get_hf_token() -> Optional[str]`: Returns token or `None` if absent or decryption fails.
  - `set_hf_token(token: str)`: Encrypts and saves token atomically.
  - `clear_hf_token()`: Deletes the encrypted token row but preserves salt.
- Implements same pattern for generic secrets with a `secret.` prefix key-naming convention to avoid collisions and accidental exposure.
- Decryption failures due to install migration or tampering degrade gracefully with warning logs.
- Designed to never raise exceptions upstream, returning fail-safe `None` on errors.
- Ensures atomic write via SQLite transactions (in `set_hf_token`).

This module is the authoritative secure storage layer for secrets, tightly integrated with the token resolver service used by settings API.

---

## 3. HF Token Resolution & Validation

The `token_resolver` service (not fully shown but invoked from `settings.py` and `system.py`) implements the logic for finding a valid HuggingFace token using a three source cascade:

- Environment variables.
- Local CLI token files.
- The encrypted app token stored in `settings_store`.

The `/api/settings/hf-token/state` endpoint returns a composite view showing active tokens and token validation states without exposing raw secrets. It supports a `fresh` mode to invalidate caches and re-validate tokens immediately (used by UI "Test now" button).

Tokens are persisted securely via the encrypted `settings_store`. When saving or clearing tokens via the API, the backend applies the token resolver cascade update to keep local and UI state consistent.

---

## 4. Hardware Detection and Device Capabilities

### 4.1 Device probes and GPU detection

Hardware detection happens primarily in `system.py` and `core.device_caps.py` (with related GPU inventory in `core.gpu_inventory.py` and `core.gpu_report.py`).

Primary methods:

- `_detect_cpu_model()` reads:
  - `/proc/cpuinfo` on Linux.
  - Windows registry keys.
  - macOS `sysctl`.
- `_detect_os_gpu_name()` queries the OS directly for GPU adapter names using:
  - PowerShell's `Get-CimInstance` on Windows.
  - `lspci` on Linux.
  - `system_profiler` on macOS.
- `_detect_gpu()` uses Torch APIs to detect:
  - CUDA availability and properties.
  - Rocm/XPU availability.
  - Apple MPS GPU.
- Falls back to `_detect_os_gpu_name()` if Torch GPU is not available.
- Attempts to detect GPU VRAM size from device properties where possible.

Caching:

- At module load, cached `_is_cuda`, `_is_xpu`, and `_is_mac` flags reduce overhead.
- These values are used in system info endpoints and setup preflight.

### 4.2 GPU vendor and driver validation

The wizard preflight (`/setup/preflight`), defined in `backend/api/routers/setup/wizard.py`, runs detailed checks including:

- Nvidia driver version via `nvidia-smi` for CUDA compatibility minimums.
- AMD/ROCm detection and notes on usability depending on platform and installed PyTorch build.
- AMD GPUs on Windows may be unusable due to no official ROCm support; warnings and detailed notes explain these cases.

The wizard returns a `PreflightResponse` schema with a checks array reporting pass/warn/fail statuses for OS, Python, RAM, disk, GPU, and network resources.

---

## 5. Compute Device & CUDA Selection

- Device selection exposes:
  - The detected best GPU device or fallback to CPU.
  - CUDA device pinned selection on multi-GPU systems.
- The CUDA device selection is controlled using environment variables like `CUDA_VISIBLE_DEVICES`.
- Selection is persisted in preferences accessible via the settings API and UI.
- A dedicated endpoint `/api/settings/cuda-device` validates and sets the pinned adapter.
- The system uses unique GPU UUIDs to maintain stable selections across restarts.
- On save failure, device settings reload with errors reported for user retry.
- See `docs/electron-performance.md` for UI and Electron usage notes for the compute device and CUDA selection.

---

## 6. Performance Profiles & Usage Budgets

Implemented mainly in `backend/api/routers/settings.py` and `services.performance_profiles.py`, with state stored in persistent preferences:

- Performance profiles represent speed/quality tradeoffs for TTS engines.
- Preset tiers available: `fast`, `balanced`, `quality`, `max`, and `auto`.
- Users set a global tier or per-engine family overrides.
- Constraints:
  - Cannot set `auto` at the family override level.
  - Changing profiles requires no active jobs/batches to avoid race conditions.
  - State update is atomic for global tier; family overrides merge preserved resolved tiers.
- Activation applies compatible model picks to installed engines.
- The API returns `runtime_activations` and `capacity_activations` on changes to inform the UI on effective model changes.
- Performance budgets such as generation timeouts for CPU/GPU are exposed in system info and can be overridden.
- Internally, `services.model_manager` reads these profiles to adapt engine runtime behavior.

---

## 7. Setup Wizard Preflight & First-Run Checks

- The setup wizard exists in `backend/api/routers/setup/wizard.py`.
- The `/setup/preflight` GET endpoint scans:
  - OS version.
  - Python runtime availability.
  - RAM and free disk space.
  - GPU availability, vendor, driver version.
  - Network connectivty.
  - Writable cache directories.
- Returns detailed per-check pass/warn/fail results with fix instructions and the overall readiness (`ok`).
- Excludes media tools like ffmpeg and yt-dlp from system requirements but reports their status for internal engine use.
- Triggers model downloads in background if missing (self-healing).
- Provides early user-visible feedback before first use to guide hardware/software setup.

---

## 8. Data Flow & Integration Summary

The following Mermaid diagram visualizes the main data flows and code entity interactions in this subsystem:

```mermaid
flowchart TD
  subgraph Natural_Language_Space["User/Settings UI / Admin User"]
    UI_SettingsPanel["Settings & Preferences UI"]
    UI_SetupWizard["Setup Wizard UI"]
  end

  subgraph Backend_API_Routers["FastAPI Routers"]
    SYS["/system (backend/api/routers/system.py)"]
    SETT["/api/settings (backend/api/routers/settings.py)"]
    WIZ["/setup/preflight (backend/api/routers/setup/wizard.py)"]
  end

  subgraph Services["Backend Business Logic & Services"]
    STORE["settings_store.py\n(Encrypted Secrets, Token Storage)"]
    TOKEN_RESOLVER["token_resolver\n(HF Token Cascade & Validation)"]
    PERF_PROFILES["performance_profiles.py\n(Profiles & Activations)"]
    HW_CAPS["core.device_caps.py\n(Hardware Capability Probe)"]
    GPU_INVENTORY["core.gpu_inventory.py\n(GPU List & VRAM)"]
    MODEL_MANAGER["services.model_manager\n(Compute Device & Budgets)"]
  end

  subgraph Hardware["Physical Hardware & System"]
    CPU["CPU"]
    GPU["GPU(s)"]
    OS["Operating System (Windows/macOS/Linux)"]
    NVIDIA_SMI["nvidia-smi CLI tool"]
    ROCM_SMI["rocm-smi CLI tool"]
  end

  %% User interactions flow
  UI_SettingsPanel -->|Calls GET/PUT| SETT
  UI_SettingsPanel -->|Calls POST/DELETE| SETT
  UI_SetupWizard -->|Calls GET| WIZ

  %% Routers delegate
  SETT --> STORE
  SETT --> TOKEN_RESOLVER
  SETT --> PERF_PROFILES
  SETT --> MODEL_MANAGER

  SYS --> HW_CAPS
  SYS --> GPU_INVENTORY
  SYS --> NVIDIA_SMI
  SYS --> MODEL_MANAGER

  WIZ --> HW_CAPS
  WIZ --> NVIDIA_SMI
  WIZ --> ROCM_SMI

  %% Services probe hardware
  HW_CAPS --> CPU
  HW_CAPS --> OS
  GPU_INVENTORY --> GPU
  NVIDIA_SMI --> GPU
  ROCM_SMI --> GPU

  MODEL_MANAGER --> HW_CAPS
  MODEL_MANAGER --> GPU_INVENTORY

  %% Store tokens securely using per-install encryption
  STORE -.- Hardware["Per-install Fernet Key Derived From Machine ID"]

```

**Diagram notes:**

- The UI Settings Panel communicates with `/api/settings` for preference retrieval and updates, including HF token management and performance profiles.
- The `/system` router exposes hardware and system info by calling device capability and GPU inventory services.
- Setup wizard preflight probes hardware and OS info, including GPU driver tools (`nvidia-smi`, `rocm-smi`).
- The encrypted settings store secures secrets with per-install Fernet keys.
- Compute device selection and performance profile state live in the model manager and channel down to TTS engine adapters.

Sources:  
`backend/api/routers/system.py:1-170`,  
`backend/api/routers/settings.py:1-169`,  
`backend/services/settings_store.py:1-177`,  
`backend/api/routers/setup/wizard.py:1-176`,  
`backend/core/device_caps.py:1-140`,  
`docs/electron-performance.md:1-39`,  
`tests/test_setup_preflight.py:1-166`

---

## 9. Key Classes, Functions, and APIs

| Name | Location | Purpose |
|-|-|-|
|`router` | `backend/api/routers/system.py` | FastAPI router exposing `/system/*` endpoints for system info and hardware detection|
|`_detect_cpu_model()` | `system.py` (lines ~52-76) | Platform-specific CPU brand/model detection|
|`_detect_gpu()` | `system.py` (lines ~150-168) | Detects GPU device name and total VRAM using Torch and OS tools|
|`router` | `backend/api/routers/settings.py` | FastAPI router for `/api/settings` managing HF tokens and performance profiles|
|`save_hf_token()` | `settings.py` (lines ~53-67) | API handler to store encrypted HF token|
|`clear_hf_token()` | `settings.py` (lines ~70-79) | API handler to clear HF token and optionally CLI tokens|
|`_state_response()` | `settings.py` (lines ~41-51) | Returns composite HF token state for client UI|
|`get_performance_profile()` | `settings.py` | Returns current global and family-scoped performance settings|
|`set_performance_profile()` | `settings.py` | Validates and persists new performance tiers|
|`get_hf_token()` | `settings_store.py` (lines ~39-75) | Retrieves decrypted HF token from encrypted store or returns None|
|`set_hf_token(token)` | `settings_store.py` (lines ~78-101) | Encrypts and saves HF token atomically|
|`clear_hf_token()` | `settings_store.py` (lines ~103-111) | Deletes secret HF token row|
|`_detect_gpu()` | `setup/wizard.py` (lines ~124-175) | Performs preflight GPU detection with driver/ROCm checks and notes|
|`setup_status()` | `setup/wizard.py` (lines ~40-58) | Checks for cached models and disk space readiness at startup|

---

## 10. Hardware Detection for CUDA & ROCm Compatibility

- The setup preflight distinguishes NVIDIA and AMD GPU setups rigorously.
- For NVIDIA, the preflight runs `nvidia-smi` querying driver version and GPU name, then checks minimum driver version required for CUDA 12.x compatibility to warn about insufficient drivers.
- For AMD with ROCm, it uses `rocm-smi` where available to report the driver state.
- The system handles cases where PyTorch GPU support is unavailable or incompatible with the detected GPU (e.g. AMD + NVIDIA CUDA wheel installed), reporting exclusive "unusable GPU" notifications to the user.
- Apple Silicon's Metal Performance Shaders (MPS) backend is detected with appropriate flags.
  
These checks help select suitable models and routes during synthesis runtime.

---

## 11. Performance Profiles and Backend Model Selection Integration

- Performance profiles affect which TTS engines and models are loaded via orchestration in `services.model_manager`.
- The profiles are saved as persistent mappings keyed by global or engine family names.
- The `activate_performance_tier` method installs compatible presets and activates them in real time.
- Writes are guarded to prevent changes while active synthesis or batch jobs are running.
- The "auto" profile triggers hardware-aware automatic selection.
- "max" profile instructs the use of maximum resources available.

---

## 12. Setup Wizard Preflight Use and Outcome

The preflight endpoint serves as a gatekeeper on first-run and setup screens:

- It returns a structured `PreflightResponse` including an array of `PreflightCheck` items giving pass/warn/fail results with details and "fix" hints.
- Returns hardware device summary with GPU family info and memory stats.
- Embeds a `gpu_routing` verdict explaining whether the currently selected TTS engine can run accelerated or falls back to CPU, including reasons.
- Responds quickly without network calls to avoid cold-start delays.
- Starts background acquisition of necessary models if missing.
- The front end uses this info to enable/disable UI elements and guide the user.

---

## Summary

VoiceStudio's settings, preferences, and hardware detection subsystem is a sophisticated, secure, and user-facing core slice implemented through:

- FastAPI routers `/system`, `/api/settings`, and `/setup/preflight` with strong admin gating.
- An encrypted, per-install secrets backend for HF tokens and API keys.
- Multi-layered token validation and cascading token sources.
- Careful device capability detection harmonizing Torch, OS-level tools, and CLI utilities like `nvidia-smi`.
- Per-device and per-engine performance profiles with atomic persistence and runtime activation.
- First-run setup wizard preflight checks for seamless onboarding.
- Integration with Electron frontend through typed APIs and reactive UI refresh.

This subsystem ensures VoiceStudio adapts efficiently and safely to the host environment, allowing users to configure performance and secrets confidently.

---

# References

- `backend/api/routers/system.py:1-170`  
- `backend/api/routers/settings.py:1-169`  
- `backend/api/routers/setup/wizard.py:1-176`  
- `backend/services/settings_store.py:1-177`  
- `backend/core/device_caps.py:1-140`  
- `docs/electron-performance.md:1-39`  
- `tests/test_setup_preflight.py:1-166`

---

# Page: Voice Synthesis Pipeline

# Voice Synthesis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/main.py](backend/main.py)
- [backend/services/audiobook.py](backend/services/audiobook.py)
- [backend/services/chunked_tts.py](backend/services/chunked_tts.py)
- [backend/services/longform_parser.py](backend/services/longform_parser.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/ssml_lite.py](backend/services/ssml_lite.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [tests/fixtures/longform_parser_cases.json](tests/fixtures/longform_parser_cases.json)
- [tests/test_audiobook.py](tests/test_audiobook.py)
- [tests/test_chunked_tts.py](tests/test_chunked_tts.py)
- [tests/test_chunked_tts_dense_script.py](tests/test_chunked_tts_dense_script.py)
- [tests/test_chunked_tts_join_is_linear.py](tests/test_chunked_tts_join_is_linear.py)
- [tests/test_dropped_chunk_is_not_silent.py](tests/test_dropped_chunk_is_not_silent.py)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_longform_parser.py](tests/test_longform_parser.py)
- [tests/test_no_unspeakable_chunks_1330.py](tests/test_no_unspeakable_chunks_1330.py)
- [tests/test_ssml_lite.py](tests/test_ssml_lite.py)

</details>



The **Voice Synthesis Pipeline** is the central workflow in VoiceStudio, responsible for converting user input text into final, high-quality audio outputs. This pipeline orchestrates multiple discrete phases, each transforming or enriching the data to achieve natural, expressive speech synthesis. It supports various TTS backend engines through a unified interface, manages chunking of long text inputs, and performs robust post-processing with watermarking for provenance.

This page provides a high-level overview of the pipeline’s conceptual flow and the main system components involved. For deep technical detail on each step, dedicated child pages break down the behavior and code.

---

## Pipeline Overview: From Text to Audio File

The path from user input to audio output encompasses several key stages:

1. **Request Reception**  
   Clients send synthesis requests via REST or WebSocket endpoints (e.g. `/generate`, `/ws/tts`).

2. **Text Normalization & Pronunciation Parsing**  
   Input text passes through linguistic normalization, including number expansion, SSML-lite tags, lexicon overrides, and expressive speech parameter parsing, producing a linguistically sound intermediate form.

3. **Chunked TTS Generation**  
   To handle texts exceeding engine context limits, normalized text is split into natural-speech chunks such as sentences or clauses. Each chunk is synthesized individually, enabling scalable unlimited-length synthesis.

4. **Engine Dispatch via Adapter Layer**  
   The pipeline dispatches chunk jobs to a managed GPU/CPU worker pool, invoking the configured TTS engine adapter (`OmniVoiceBackend`, `VoxCPM2Backend`, etc). This layer abstracts engine-specific details behind a consistent interface.

5. **Post-Processing**  
   The raw audio from synthesis is passed through mastering filters, loudness normalization, and format encoding. Silence trimming and pause markers are applied here.

6. **Audio Watermarking**  
   An invisible AudioSeal watermark is optionally embedded for synthetic provenance and Copyright protection.

7. **Serving and Caching**  
   Final audio files are cached, served, and referenced by ID URIs for playback or download.

---

## Detailed Pipeline Data Flow and Code Entity Mapping

```mermaid
graph TD
    subgraph API_Layer
        A["REST POST /generate"]
        B["WebSocket /ws/tts"]
    end

    subgraph Text_Normalization
        C["text_normalization.py"]
    end

    subgraph Chunked_TTS
        D["chunked_tts.py (split_text_into_chunks, join_rendered_chunks)"]
    end

    subgraph GPU_Worker_Pool
        E["_ResilientGpuPool (model_manager.py)"]
    end

    subgraph TTS_Engine_Adapters
        F["tts_backend.py"]
        F1["OmniVoiceBackend"]
        F2["VoxCPM2Backend"]
        F3["MLXAudioBackend"]
    end

    subgraph Post_Processing
        G["services.audio_dsp"]
        H["services.watermark"]
    end

    subgraph Audio_Serving
        I["/audio/{audio_id} endpoints (generation.py)"]
    end

    A --> C --> D --> E --> F --> G --> H --> I
    B --> C

    E --> |distributes| F1 & F2 & F3
```

This diagram illustrates how input flows from API entry points, through normalization and chunking modules, gets dispatched to the worker pool which invokes the configured TTS backend adapter, then the audio is post-processed and finally served.

Sources: [backend/api/routers/generation.py:1-130](), [backend/services/chunked_tts.py:1-168](), [backend/services/model_manager.py:1-152](), [backend/services/tts_backend.py:1-180]().

---

## 1. Text Normalization & Pronunciation

Text normalization converts raw user input into a linguistically coherent form suitable for synthesis engines. This includes:

- Number and date expansion  
- SSML-lite style markup for prosodic hints and pauses  
- Pronunciation dictionary lookups and lexicon overrides  
- Extraction of expressive speech parameters to guide style

Normalization is implemented in `text_normalization.py`, providing a single-pass, consistent contract used across API routes.

For a detailed explanation, see [Text Normalization & Pronunciation](#3.2).

Sources: (Referenced indirectly; normalization code detailed in child page).

---

## 2. Chunked TTS: Configurable Text Chunking and Joining

The chunked TTS system (`chunked_tts.py`) handles splitting long normalized text into chunks respecting sentence and clause boundaries, while also adjusting chunk sizes based on script complexity (e.g., CJK characters require shorter chunks).

Key features:

- Default chunk size ~800 characters, scaled down for dense scripts  
- Chunks are split at natural linguistic boundaries (sentence ends, clauses, whitespace) avoiding splitting inside paralinguistic tags or abbreviations  
- Each chunk is synthesized separately and then joined with a configurable crossfade (typically 50ms) to create seamless audio output  
- The join operation is optimized to be linear-time, allocating output buffer once and blending overlaps efficiently

Short texts are synthesized without chunking for performance.

See [Generation API & Chunked TTS](#3.1) for full details.

Sources: [backend/services/chunked_tts.py:1-168]().

---

## 3. Engine Dispatch & GPU Worker Pool

Synthesis requests dispatch to a GPU worker pool implemented as the `_ResilientGpuPool` in `model_manager.py`, which:

- Manages GPU VRAM budgeting (about 5 GB per TTS job) to prevent illegal memory access crashes typical on consumer GPUs  
- Serializes or parallelizes jobs depending on detected hardware VRAM and configured user overrides  
- Translates engine-side bare `StopIteration` errors (common with generator-driven engines) into actionable runtime errors preventing silent hangs  
- Calls the active TTS backend adapter according to configured environment variables or user preferences

The TTS backend adapters (`tts_backend.py`) are abstracted behind a common interface. Supported engines include:

- **OmniVoiceBackend:** wraps the main OmniVoice model (default)  
- **VoxCPM2Backend:** requires separate install, a stub raises instructive errors until available  
- **MLXAudioBackend:** curated models integrated per environment and prefs

The adapter contract mainly exposes a `generate` function returning raw audio tensor at engine-declared sample rate.

```mermaid
graph LR
    REG["_REGISTRY (tts_backend.py)"] --> ACT["get_active_tts_backend()"]
    ACT --> POOL["_ResilientGpuPool (model_manager.py)"]
    POOL --> OV["OmniVoiceBackend"]
    POOL --> VX["VoxCPM2Backend"]
    POOL --> MX["MLXAudioBackend"]
```

Sources: [backend/services/model_manager.py:91-152](), [backend/services/tts_backend.py:1-180]().

---

## 4. Voice Profiles & Cloning

Syntheses are parameterized by **Voice Profiles**, which specify either:

- A reference audio clip from which the model extracts speaker features for zero-shot cloning, or  
- A textual "voice design" instruct string describing voice attributes

These profiles are sanitized and normalized before synthesis to ensure compatibility.

Profiles are managed via their own REST API and linked tightly to the frontend UI. The pipeline applies these profiles to parameterize synth calls, enabling dynamic voice changes and cloning workflows.

For detailed discussion, see [Voice Profiles & Cloning](#3.3).

Sources: (API and voice profile management spans generation and profile routes; details in child pages).

---

## 5. Audio Post-Processing & Watermarking

After synthesis, raw waveform tensors are post-processed for quality and compliance:

- **Mastering:** Broadcast-style filters and compressors emphasizing clarity  
- **Normalization:** Audio normalized to a consistent target loudness (-2 dBFS default)  
- **Pause / Silence Stitching:** Inserted pauses and silences from normalized text are applied here  
- **Watermarking:** Invisible AudioSeal watermark embedding for synthetic origin marking, enabled by default but user-toggleable  
- **Sanitization:** Numerical guards replace any NaN or infinite audio samples with silence to avoid corrupt WAV files

The processed audio is saved and cached on disk, and served in multiple formats including WAV and Ogg/Opus.

See [Audio I/O, Post-Processing & Watermarking](#3.5) for specifics.

Sources: [backend/api/routers/generation.py:90-130](), [CHANGELOG.md:31-40]() (watermarking references), [backend/services/tts_backend.py]().

---

# Summary of Child Pages for Deep Dive

- **[Generation API & Chunked TTS](#3.1)**  
  Explains the `/generate` HTTP API, audio streaming, chunking algorithm, WebSocket low-latency TTS, and timeout/caching strategies.

- **[Text Normalization & Pronunciation](#3.2)**  
  Details the linguistic normalization rules, number-to-words converters, SSML-like tags, and pronunciations dictionary used pre-synthesis.

- **[Voice Profiles & Cloning](#3.3)**  
  Voice identity data structures, cloning from audio, voice design strings, and `/profiles` API for managing them.

- **[Voice Gallery & Archetypes](#3.4)**  
  Voice archetypes taxonomy, preview rendering, persona management, and marketplace integration.

- **[Audio I/O, Post-Processing & Watermarking](#3.5)**  
  Audio encoding/decoding utilities, mastering presets, loudness normalization, and AudioSeal watermark embedding mechanisms.

---

This pipeline modularity allows VoiceStudio to extend and enhance each stage independently while maintaining a consistent integration experience across engines and use cases.

Sources:  
`backend/api/routers/generation.py`, `backend/services/chunked_tts.py`, `backend/services/model_manager.py`, `backend/services/tts_backend.py`, `CHANGELOG.md`.

# End of Section 3: Voice Synthesis Pipeline

---

# Page: Generation API & Chunked TTS

# Generation API & Chunked TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/engines/_echo/main.py](backend/engines/_echo/main.py)
- [backend/main.py](backend/main.py)
- [backend/services/audiobook.py](backend/services/audiobook.py)
- [backend/services/chunked_tts.py](backend/services/chunked_tts.py)
- [backend/services/longform_parser.py](backend/services/longform_parser.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/sentence_chunker.py](backend/services/sentence_chunker.py)
- [backend/services/ssml_lite.py](backend/services/ssml_lite.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [docs/audio-quality.md](docs/audio-quality.md)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [electron/src/renderer/src/features/clone/quality-controls.test.tsx](electron/src/renderer/src/features/clone/quality-controls.test.tsx)
- [electron/src/renderer/src/features/clone/quality-controls.tsx](electron/src/renderer/src/features/clone/quality-controls.tsx)
- [tests/backend/services/test_subprocess_backend.py](tests/backend/services/test_subprocess_backend.py)
- [tests/fixtures/longform_parser_cases.json](tests/fixtures/longform_parser_cases.json)
- [tests/fixtures/sentence_chunker_scenarios.json](tests/fixtures/sentence_chunker_scenarios.json)
- [tests/test_audio_quality.py](tests/test_audio_quality.py)
- [tests/test_audiobook.py](tests/test_audiobook.py)
- [tests/test_chunked_tts.py](tests/test_chunked_tts.py)
- [tests/test_chunked_tts_dense_script.py](tests/test_chunked_tts_dense_script.py)
- [tests/test_chunked_tts_join_is_linear.py](tests/test_chunked_tts_join_is_linear.py)
- [tests/test_dropped_chunk_is_not_silent.py](tests/test_dropped_chunk_is_not_silent.py)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_generation_audio_precision.py](tests/test_generation_audio_precision.py)
- [tests/test_generation_takes.py](tests/test_generation_takes.py)
- [tests/test_longform_parser.py](tests/test_longform_parser.py)
- [tests/test_no_unspeakable_chunks_1330.py](tests/test_no_unspeakable_chunks_1330.py)
- [tests/test_sentence_chunker.py](tests/test_sentence_chunker.py)
- [tests/test_ssml_lite.py](tests/test_ssml_lite.py)
- [tests/test_voice_chunk_markers.py](tests/test_voice_chunk_markers.py)

</details>



This section documents the detailed workings of the `/generate` HTTP endpoint, handling of long text via chunked text-to-speech, audio serving and encoding, pause markers, join logic for chunked results, streaming WebSocket TTS (TTFA), generation takes, and generation timeouts in VoiceStudio's backend.

---

## The `/generate` Endpoint

The `/generate` endpoint is the central API handler for client text-to-speech synthesis requests. It supports single-shot and chunked synthesis, careful error classification, and audio post-processing.

### Request Lifecycle and Key Steps

- Clients send POST requests with parameters like:
  - `text`: text to synthesize
  - `profile_id`: voice profile identifier (optional)
  - Model control knobs such as `num_step`, `guidance_scale`, `seed`, `speed` for expressive rendering [backend/api/routers/generation.py:122-135]().
  
- The API resolves the requested voice profile from the database if `profile_id` is supplied, applying any relevant voice design instructions or voice cloning parameters [backend/api/routers/generation.py:164-171]().

- The text is parsed for optional inline `[pause Nms]` markers. Each text segment between pauses is synthesized separately and stitched together with generated silent buffers matching the requested pause duration [backend/api/routers/generation.py:67-104]().

- For longer text exceeding a chunk size limit, text splitting into manageable chunks happens via `split_text_into_chunks` in `chunked_tts.py`. This avoids model degradation or memory issues from overly long inputs [backend/services/chunked_tts.py:133-167]().

- The generation call to the TTS engine backend is executed on a protected GPU job pool using `run_on_gpu_pool_guarded` in `model_manager.py`. This layer handles concurrency limits, VRAM budgeting, and timeouts to maintain backend stability [backend/api/routers/generation.py:220](), [backend/services/model_manager.py:30-45]().

- The raw audio tensor returned from the TTS backend is sanitized to replace NaN or infinite values (which can cause invalid audio files) before concatenation [backend/api/routers/generation.py:107-121]().

- A configurable final effect chain (`_apply_effect_chain`) applies normalization, mastering presets, and loudness limits (typically -2.0 dBFS) to the generated waveform [backend/api/routers/generation.py:124-165]().

- The final audio data is saved as a WAV file with a generated 8-character hex ID filename in an outputs directory, ready to be served or streamed later [backend/api/routers/generation.py:200-220]().

### Pause Marker Parsing and Stitching

Pause markers use the syntax `[pause Nms]`, where `N` is a number in milliseconds. The implementation:

- Splits the input text into spans segmented by pause markers [backend/api/routers/generation.py:68-75]().
- Synthesizes each non-empty text segment individually.
- Inserts a silent tensor segment of corresponding length calculated from the sample rate [backend/api/routers/generation.py:77-104]().

This provides finer prosody control within arbitrary input texts.

### Audio Serving and Ogg/Opus Encoding

- Generated audio files are saved as WAV in the outputs folder with verified path security.

- Requests to `/audio/{audio_id}.ogg` or `.opus` trigger asynchronous Ogg/Opus encoding of the cached WAV. Encoded bytes are cached up to ~32MB to avoid redundant work [backend/api/routers/generation.py:82-130]().

---

## Chunked TTS Logic

VoiceStudio supports long-form text synthesis via chunked TTS. This splits input into smaller text units before generating audio to avoid memory and output quality problems.

### Splitting Strategy

- The default chunk size is 800 characters.

- Text is split preferentially on:
  - Sentence endings: `.`, `!`, `?` but ignoring common abbreviations like "Mr.", "Dr." to avoid improper breaks [backend/services/chunked_tts.py:37-41, 133-161]().
  - Clause boundaries: punctuation like `;`, `:`, `,`, em dashes.
  - Whitespace (last space before chunk limit).
  - As a fallback, hard cuts don’t break bracketed tags—e.g. `[laugh]` [backend/services/chunked_tts.py:43-46, 161-168]().

- For dense scripts (CJK hanzi/kana/hangul), the effective chunk character limit is scaled down by a factor of 2.5. This is because each character corresponds to more speech content, maintaining audio chunk duration bounds [backend/services/chunked_tts.py:50-85]().

### Crossfade and Join Logic

- Adjacent chunks are joined via short (default 50ms) crossfades or hard cuts based on explicit gaps for paragraph and line breaks.

- Leading and trailing silence around chunks can be optionally trimmed to make seamless joins.

- Purely punctuation or whitespace chunks ("unspeakable" chunks) are merged with adjacent speakable chunks to avoid silent gaps and false alarms [backend/services/chunked_tts.py:137-166]().

### Synthesis Integration

- The `/generate` endpoint integrates this logic by chunking text and synthesizing each chunk sequentially on the GPU pool, then joining the results after optional silence trimming and applying the crossfade.

- The implementation provides reproducible deterministic chunk seeds concatenated with voice profile seeds to maintain sample consistency across renders [backend/services/chunked_tts.py:37-66]().

---

## Streaming WebSocket TTS (TTFA)

Besides HTTP-based generation with result audio files, VoiceStudio exposes a streaming WebSocket TTS interface (`/ws/tts`) designed for ultra-low latency.

- The client exchanges JSON requests encoding synthesis parameters and receives streaming binary PCM16 audio chunks by small intervals (e.g., 200ms) for near-instant playback feedback.

- A routing gate ensures the engine selection matches the host’s compute capabilities before loading large models [backend/api/routers/tts_stream.py:122-132]().

- Early memory pressure logging is performed before loading to troubleshoot OOM conditions [backend/api/routers/tts_stream.py:102-104]().

- The streaming protocol prioritizes time-to-first-audio (TTFA) under 100ms to deliver responsive conversational agent voice synthesis.

---

## OpenAI-Compatible API Support

VoiceStudio implements a drop-in OpenAI audio compatibility layer at `/v1/audio/speech` allowing third-party OpenAI clients and tools to interoperate.

- It maps OpenAI model IDs (`tts-1`, `tts-1-hd`) to the currently active VoiceStudio backend model seamlessly [backend/api/routers/openai_compat.py:50-55, 166-167]().

- Common legacy OpenAI voice aliases (e.g., "alloy", "echo") are accepted and internally mapped to valid VoiceStudio voice profiles avoiding 400 errors on incompatible clients [backend/api/routers/openai_compat.py:150-160]().

- The API supports extended parameters such as `num_step`, `guidance_scale`, and `instruct` alongside the OpenAI contract parameters [backend/api/routers/openai_compat.py:73-138]().

---

## Generation Timeouts and Error Handling

- Generation calls on the GPU pool are wrapped in `run_on_gpu_pool_guarded` which enforces VRAM headroom limits, concurrency caps, and timeouts to prevent resource exhaustion or backend hangs [backend/services/model_manager.py:27-50]().

- Errors are classified and sanitized for user-friendly messages:
  - Out of memory errors trigger retry suggestions to release GPU memory.
  - Missing binary errors (like ffmpeg) yield actionable installation instructions.
  - HTTPX and Hugging Face connectivity errors while downloading weights produce transient retry hints [backend/api/routers/generation.py:18-38]().

- Audio output is sanitized via `_sanitize_audio` replacing NaN/Inf with silence, preventing corrupted audio files [backend/api/routers/generation.py:107-121]().

- Ogg/Opus encoding also uses async locks and caching to prevent concurrency conflicts and repeated work [backend/api/routers/generation.py:75-130]().

---

## Data Flow Diagram: From Natural Language Input to Audio Output

This diagram maps VoiceStudio's natural language processing and synthesis pipeline to code entities handling the task.

```mermaid
graph TD
    NL["Natural Language (text input)"]
    PM["Pause Marker Parsing (_render_with_pauses)"]
    CH["Chunked TTS Split (split_text_into_chunks)"]
    GP["GPU Worker Pool (run_on_gpu_pool_guarded)"]
    BE["TTS Backend (TTSBackend.generate)"]
    TS["Audio Sanitizer (_sanitize_audio)"]
    DSP["Audio DSP Chain (_apply_effect_chain)"]
    FS["File Save (save_generation_wav)"]
    HTTP["HTTP /audio serving and encoding"]

    NL --> PM
    PM --> CH
    CH --> GP
    GP --> BE
    BE --> TS
    TS --> DSP
    DSP --> FS
    FS --> HTTP
```

---

## Component Mapping Diagram: Generation API to Backend Modules

This diagram clarifies the specific Python files and functions that correspond to main generation concepts.

```mermaid
graph TD
    GEN["API: /generate (generation.py)"]
    PAUSE["Pause Parsing (_render_with_pauses)"]
    CHUNK["Chunk Splitter (chunked_tts.py)"]
    GPU["GPU Pool Logic (model_manager.py)"]
    TTSBE["TTS Backend Interface (tts_backend.py)"]
    STREAM["Streaming /ws/tts (tts_stream.py)"]
    OAI["OpenAI-Compatible API (/v1/audio/speech)"]
    OGG["Ogg/Opus Audio Caching & Encoding"]
    
    GEN --> PAUSE
    PAUSE --> CHUNK
    CHUNK --> GPU
    GPU --> TTSBE
    GEN --> GPU
    STREAM --> GPU
    OAI --> GEN
    GEN --> OGG
```

---

# Summary

The Generation API (`/generate`) in VoiceStudio coordinates text-to-speech synthesis by resolving voice profiles, parsing pause markers, splitting long text optimally, and running inference on GPU pools guarded for concurrency and resource limits. Post-processing includes audio sanitization, mastering normalization, and audio file generation.

Chunked TTS supports natural, high-quality long-form speech through sentence-aware chunk splitting and smooth crossfades.

Audio serving supports both WAV and cached on-demand Ogg/Opus formats with concurrency-safe encoding locks.

A specialized low-latency streaming WebSocket endpoint (`/ws/tts`) serves real-time partial audio chunks synced with the request.

VoiceStudio integrates an OpenAI-compatible REST API interface to enable drop-in client compatibility.

Robust error classification and retry logic improve UX and help diagnose incomplete or transient failures with modeling resources and external dependencies.

---

**Sources:**  
- `backend/api/routers/generation.py`  
- `backend/services/chunked_tts.py`  
- `backend/services/model_manager.py`  
- `backend/services/tts_backend.py`  
- `backend/api/routers/tts_stream.py`  
- `backend/api/routers/openai_compat.py`  
- `tests/test_generation_audio_guard.py`

---

# Page: Text Normalization & Pronunciation

# Text Normalization & Pronunciation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/audiobook.py](backend/services/audiobook.py)
- [backend/services/chunked_tts.py](backend/services/chunked_tts.py)
- [backend/services/longform_parser.py](backend/services/longform_parser.py)
- [backend/services/number_words_ml.py](backend/services/number_words_ml.py)
- [backend/services/pronunciation.py](backend/services/pronunciation.py)
- [backend/services/ssml_lite.py](backend/services/ssml_lite.py)
- [backend/services/text_normalization.py](backend/services/text_normalization.py)
- [docs/expressive-speech.md](docs/expressive-speech.md)
- [electron/src/renderer/src/features/longform/production-settings.test.tsx](electron/src/renderer/src/features/longform/production-settings.test.tsx)
- [electron/src/renderer/src/features/longform/production-settings.tsx](electron/src/renderer/src/features/longform/production-settings.tsx)
- [tests/fixtures/longform_parser_cases.json](tests/fixtures/longform_parser_cases.json)
- [tests/test_audiobook.py](tests/test_audiobook.py)
- [tests/test_audiobook_expressive.py](tests/test_audiobook_expressive.py)
- [tests/test_chunked_tts.py](tests/test_chunked_tts.py)
- [tests/test_chunked_tts_dense_script.py](tests/test_chunked_tts_dense_script.py)
- [tests/test_chunked_tts_join_is_linear.py](tests/test_chunked_tts_join_is_linear.py)
- [tests/test_dropped_chunk_is_not_silent.py](tests/test_dropped_chunk_is_not_silent.py)
- [tests/test_longform_parser.py](tests/test_longform_parser.py)
- [tests/test_no_unspeakable_chunks_1330.py](tests/test_no_unspeakable_chunks_1330.py)
- [tests/test_pronunciation.py](tests/test_pronunciation.py)
- [tests/test_pronunciation_unicode_matches.py](tests/test_pronunciation_unicode_matches.py)
- [tests/test_ssml_lite.py](tests/test_ssml_lite.py)
- [tests/test_text_normalization.py](tests/test_text_normalization.py)
- [tests/test_voice_number_boundaries.py](tests/test_voice_number_boundaries.py)

</details>



This section describes the **Text Normalization & Pronunciation** subsystem of VoiceStudio's backend voice synthesis pipeline. It is implemented primarily in [`backend/services/text_normalization.py`](). The module provides an **engine-agnostic, single-pass text normalization pre-processing** that precedes all TTS synthesis routes — including single-shot generation, dubbing segments, and longform audiobook chapters. It applies multilingual number-to-words verbalization, SSML-lite markup preservation, safety filters, and works alongside a pronunciation dictionary and expressive speech parameters.

---

## Purpose and Scope

Raw user input text often contains digits, abbreviations, currency, times, punctuation, or Unicode control characters that cause mispronunciation or engine hallucinations if fed directly to TTS engines. The **normalizer** cleans this input predictably and conservatively, transforming e.g. digit numbers into spelled-out words, expanding abbreviations, and stripping problematic invisible characters.

Key design goals:

- **Conservative:** Avoids false positives that would alter meaning; ambiguous forms (e.g., complex numeric codes, version numbers) are left unchanged.
- **Idempotent:** Multiple passes do not change the output further.
- **Multilingual:** Uses per-language logic for number verbalization; CJK scripts are passed through unchanged.
- **Markup-safe:** Preserves bracketed SSML-lite tags and inline pronunciation overrides intact.
- **Single-pass contract:** Runs once before pronunciation dictionary application to avoid unintended re-processing.

The pronunciation dictionary and lexicon overrides apply diagnostics and user-supplied respellings **after normalization**. Expressive speech parameters (such as emotion, pauses, and style) are layered through auxiliary modules and longform synthesis orchestration.

---

## Implementation Details

### 1. Entry Point: `normalize_for_tts`

- This gated function is called at the *choke point* when text is handed off to the TTS engine. All synthesis pipelines (single-shot, longform, dubbing) invoke it.
- It is conditionally enabled by default, but can be disabled by the environment variable `OMNIVOICE_TEXT_NORMALIZATION`.
- Guarantees no exceptions and stable output even on malformed input.

### 2. Language Resolution

- The system accepts language names or ISO-ish codes (e.g., `"English"`, `"en"`, `"pt-BR"`).
- These are normalized into num2words-compatible locale codes via a mapping dictionary (`_FULL_NAME_TO_CODE` and `_ISO_ALIASES`).
- Only approved languages are verbalized with num2words; unsupported languages pass digits verbatim.
- Locales are categorized into:
  - `_NUM2WORDS_LANGS`: Languages verified to be compatible with num2words for cardinal and basic number verbalization.
  - `_DECIMAL_LANGS`: Languages vetted to have correct rendering of decimals.
  - `_COMMA_DECIMAL_LANGS`: Subset where decimals use commas (European style).

### 3. Normalization Process

#### Number-to-Word Verbalizers:

- Multilingual support for cardinal numbers using `num2words` where possible.
- Native verbalizers for some languages (e.g., Malayalam) implemented in `number_words_ml.py`.
- Time expressions like `3:30` or ordinals like `21st` are expanded but only for English.
- Currency and percentages are handled as English-only expansions.
- Decimal numbers are spelled out carefully depending on locale.

#### Safety Filters:

- Removal of unsafe Unicode control characters and malformed invisible codepoints that cause engine crashes or silent output.
- Collapses redundant punctuation runs (e.g., multiple exclamation marks).
- Normalizes HTML entities embedded in text (e.g., `&amp;` → `&`).

#### Markup Preservation:

- Text inside brackets `[...]` (including `[voice:xxx]`, `[pause Nms]`) is skipped entirely during normalization.
- Inline pronunciation overrides `[[...]]` are masked and resolved later by pronunciation modules.
- The normalization pass never modifies these markup spans to ensure downstream parsers (chunked_tts, ssml_lite) and engines receive accurate instructions.

### 4. Pronunciation Dictionary Override

Handled separately in [`backend/services/pronunciation.py`]():

- Provides case-insensitive whole-word respelling replacements.
- Applies after normalization and before chunking.
- Supports user lexicons mapping problematic terms or proper nouns to engine-friendly phonetic respellings.
- Longest-key-first prioritized matching.
- Preserves punctuation and spacing around replaced words.
- Inline overrides with `[[REPLACEMENT]]` take precedence last in the pipeline.

### 5. Expressive Speech Parameters

- Supported expressive controls for audiobook and longform synthesis can be passed as parameters.
- Settings like `num_step`, `guidance_scale`, `emo_text`, and `vary_repeats` affect how the utterance is rendered expressively.
- These influence downstream `synthesize_chapter` orchestration, not normalization itself.
- Refer to [`backend/services/audiobook.py`] for expressive options and cache key derivations.

---

## Data Flow and Pipeline Integration

The normalization module is designed as a pure function pass deeply integrated into the generation pipeline, consistently applied by all TTS routes before engine invocation.

```mermaid
flowchart TD
    NL["Natural Language Input"] --> Normalize["text_normalization.normalize_for_tts"]
    Normalize --> Pronounce["pronunciation.apply_lexicon"]
    Pronounce --> Chunked["chunked_tts.split_text_into_chunks"]
    Chunked --> Engine["TTS Engine Backends"]
```

- User text flows into `normalize_for_tts` which applies language-aware cleaning.
- Spawned bracket tags remain untouched for expressive tag parsing later.
- The pronunciation dictionary applies final respellings.
- Text is chunked into manageable synthesis pieces.
- Audio generation proceeds.

---

## Key Functions and Classes

| Symbol                         | Role                                                                          | Location                       |
|-------------------------------|-------------------------------------------------------------------------------|-------------------------------|
| `normalize_for_tts(text, language, ...)` | Single-pass entry for normalized text; applies all transformations under gate. | `text_normalization.py:56-90` |
| `_num2words_lang(language: str) -> Optional[str]` | Maps input language string to valid `num2words` locale code or None.             | `text_normalization.py:75-154` |
| `_native_number_verbalizer(text: str, language: str) -> str` | Per-language native verbalization fallback (e.g., Malayalam).                  | `number_words_ml.py` (called by normalizer) |
| `_strip_unsafe_controls(text: str)`       | Removes problematic Unicode control and zero-width characters from text.         | `text_normalization.py:320-355` |
| `apply_lexicon(text: str, lexicon: dict) -> str` | Applies lexicon replacements to normalized text, respecting word boundaries.     | `pronunciation.py:110-132`      |
| `ExpressiveOptions`            | Dataclass encapsulating expressive speech parameters, cache key signature, etc. | `audiobook.py:68-140`           |

---

## Detailed Text Normalization Flow (Partial Mermaid)

```mermaid
flowchart TD
    A["User Input Text (multilingual)"] --> B[Language Resolution]
    B -->|Lang ISO / Name| C{"Is language supported by num2words?"}
    C -- Yes --> D[Number to Words verbalization via num2words]
    C -- No --> E[Native verbalizers or pass digits verbatim]
    D & E --> F[Remove unsafe Unicode control characters]
    F --> G[Collapse repeated punctuation (e.g. !!!)]
    G --> H[Preserve SSML-lite bracket tags intact (skip bracket spans)]
    H --> I[Return normalized text]
```

---

## Single-Pass Contract and Idempotency

The normalizer satisfies a strict contract across all routes and use cases:

- Runs exactly once before **any** TTS engine call.
- Output is idempotent: applying `normalize_text()` multiple times does not alter the output further.
- Ensures that digits and abbr. inside bracket tags are untouched so semantics of inserted tags remain consistent.
- Avoids altering ambiguous numeric forms like ranges or version numbers.
- Enables safe, stable pronunciation dictionary application afterward.

---

## Markup and Bracket Tag Safety

Quoting from the docstring:

> The single-bracket grammar (`[voice:…]`, `[pause …]`, `SSML-lite`) and inline `[[…]]` pronunciation overrides are never touched: the language passes skip every `[…]` span, so `[pause 300ms]` / `[rate 0.9]` stay parseable.

This design enables expressive speech markup such as pauses, speaker switches, speed adjustments, and pronunciation overrides to be transparently handled downstream without normalization interference.

---

## Expressive Speech Parameters Overview

Expressive speech parameters (used mainly in audiobook/longform synthesis) influence the voice rendering dynamics:

- Parameters include `num_step`, `guidance_scale`, `emo_text`, `emo_alpha`, `seed`, and the cache opt-out `vary_repeats`.
- Timeout and reproducibility aspects hinge on these parameters for consistent rendering.
- See `ExpressiveOptions` dataclass in [`audiobook.py`] and associated usage in the synthesis orchestration.
- These parameters are not part of the normalization itself but are exposed and tracked in the broader pipeline in layers stacked atop normalization.

---

## Diagrams: Bridging Natural Language to Code

### Diagram 1: Text Normalization within Voice Synthesis Pipeline

```mermaid
flowchart TB
    UI["User Text Input"] -->|Raw text+markup| Normalize[text_normalization.normalize_for_tts()]
    Normalize --> Pronunciation["pronunciation.apply_lexicon()"]
    Pronunciation --> ChunkSplitter["chunked_tts.split_text_into_chunks()"]
    ChunkSplitter --> SynthEngine["TTS Backend Engine (IndexTTS2, VoiceStudio, CosyVoice, etc.)"]
```

### Diagram 2: Normalization Logic and Language Mapping

```mermaid
flowchart LR
    LangIn["Language Input (name/ISO)"] --> LangMap["_num2words_lang()"]
    LangMap --> IsSupported{"Is language in _NUM2WORDS_LANGS?"}
    IsSupported -- Yes --> Num2Words["num2words.cardinal() / ordinal()"]
    IsSupported -- No --> NativeVerbalizer["_NATIVE_VERBALIZERS fallback"]
    Num2Words & NativeVerbalizer --> CleanText[_strip_unsafe_controls()]
    CleanText --> PassThrough["Skip bracket spans `[...]`"]
    PassThrough --> Output["Normalized Text"]
```

---

## Summary

- Text normalization is a **single-pass, conservative** pre-processing step preventing pronunciation and hallucination errors from raw user input.
- It handles **multilingual number-to-words expansion**, safety filtering, and protects speech markup syntax.
- Works **before** pronunciation dictionary overrides and chunking, enforcing an invariant pipeline contract.
- Together with lexicon overrides and expressive speech parameters, it forms the foundation for accurate, flexible TTS synthesis in VoiceStudio.

---

## Sources

- [`backend/services/text_normalization.py:1-155,200-356`]()
- [`backend/services/pronunciation.py:1-132`]()
- [`backend/services/audiobook.py:68-140`]()
- [`backend/services/chunked_tts.py:1-168`]()
- [`tests/test_text_normalization.py:1-142`]()
- [`docs/expressive-speech.md:1-117`]()

---

# Page: Voice Profiles & Cloning

# Voice Profiles & Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/profiles.py](backend/api/routers/profiles.py)
- [backend/services/speaker_clone.py](backend/services/speaker_clone.py)
- [backend/services/telephony/agent.py](backend/services/telephony/agent.py)
- [docs/engines/omnivoice.md](docs/engines/omnivoice.md)
- [docs/integrations/calls.md](docs/integrations/calls.md)
- [docs/profile-portraits.md](docs/profile-portraits.md)
- [docs/specs/voice-console-10x.md](docs/specs/voice-console-10x.md)
- [docs/specs/voice-studio-unification.md](docs/specs/voice-studio-unification.md)
- [docs/superpowers/specs/2026-05-30-stories-editor-studio-design.md](docs/superpowers/specs/2026-05-30-stories-editor-studio-design.md)
- [electron/src/renderer/src/hooks/use-profiles.test.tsx](electron/src/renderer/src/hooks/use-profiles.test.tsx)
- [electron/src/renderer/src/hooks/use-profiles.ts](electron/src/renderer/src/hooks/use-profiles.ts)
- [electron/src/renderer/src/lib/api/profiles-transport.test.ts](electron/src/renderer/src/lib/api/profiles-transport.test.ts)
- [electron/src/renderer/src/lib/api/profiles.ts](electron/src/renderer/src/lib/api/profiles.ts)
- [omnivoice/cli/dub.py](omnivoice/cli/dub.py)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [tests/fixtures/whisper_screenshot.json](tests/fixtures/whisper_screenshot.json)
- [tests/frontend/describeVoice.test.mjs](tests/frontend/describeVoice.test.mjs)
- [tests/test_call_agent.py](tests/test_call_agent.py)
- [tests/test_clone_long_reference.py](tests/test_clone_long_reference.py)
- [tests/test_clone_reference_resolution.py](tests/test_clone_reference_resolution.py)
- [tests/test_delete_after_commit_regression.py](tests/test_delete_after_commit_regression.py)
- [tests/test_omnivoice_reference_bound.py](tests/test_omnivoice_reference_bound.py)
- [tests/test_profile_delete_regression.py](tests/test_profile_delete_regression.py)
- [tests/test_profile_design_save_decouple.py](tests/test_profile_design_save_decouple.py)
- [tests/test_profile_unification.py](tests/test_profile_unification.py)
- [tests/test_reference_asr_offline.py](tests/test_reference_asr_offline.py)
- [tests/test_segment_refs.py](tests/test_segment_refs.py)
- [tests/test_segmentation.py](tests/test_segmentation.py)
- [tests/test_speaker_clone_purity.py](tests/test_speaker_clone_purity.py)
- [tests/test_speaker_hint.py](tests/test_speaker_hint.py)

</details>



VoiceStudio utilizes a unified profile system to manage voice identities, supporting both zero-shot cloning from existing audio and synthetic voice design via parametric attributes. These profiles serve as the primary identity reference for the synthesis pipeline, encapsulating reference audio, conditioning instructions, and metadata.

## Profile Architecture & Schema

All voice profiles are persisted in the `voice_profiles` SQLite table. The system distinguishes between two primary creation methods via the `kind` field: `clone` (audio-driven) and `design` (parameter-driven) [backend/core/db.py:41-61](), [backend/api/routers/profiles.py:62-119]().

### Database Schema (`voice_profiles`)

| Column               | Type           | Description                                                                                       |
|----------------------|----------------|-------------------------------------------------------------------------------------------------|
| `id`                 | TEXT (PK)      | 8-character UUID prefix uniquely identifying the profile                                        |
| `kind`               | TEXT           | Either `clone` or `design`, indicating the creation method                                      |
| `name`               | TEXT           | User-visible profile name                                                                       |
| `ref_audio_path`      | TEXT           | Filesystem path to the reference `.wav` audio file stored under `VOICES_DIR`                    |
| `locked_audio_path`   | TEXT           | Optional path to a "locked" consent or verified voice sample clip                               |
| `consent_audio_path`  | TEXT           | Optional path for a consent recording                                                           |
| `vd_states`           | TEXT           | JSON-serialized state of design parametric attributes (gender, pitch, etc.)                    |
| `instruct`            | TEXT           | Sanitized instruct string representing voice design tags used for OmniVoice conditioning       |
| `language`            | TEXT           | Either language name or `"Auto"` for language-agnostic synthesis                                |
| `is_locked`           | INTEGER        | Boolean flag indicating profile lock status to prevent edits                                   |
| `verified_own_voice`  | INTEGER        | Boolean flag indicating user verified ownership via consent voice recording                    |
| `created_at`          | FLOAT / TIMESTAMP | Unix timestamp of profile creation                                                              |

The profile record stores references to persisted audio and images to create stable voice identities, with the backing files stored in the filesystem directory indicated by `VOICES_DIR` [backend/api/routers/profiles.py:30-46]().

---

## Creation Workflows

The `CloneDesignTab` UI component serves as the unified entry point for both workflows, managed by a `"defineMethod"` state toggling between `"audio"` and `"design"` modes [electron/src/renderer/src/pages/CloneDesignTab.tsx:72-82]().

### 1. Voice Cloning (Zero-Shot)

Cloning requires a short reference audio clip, typically 3 to 10 seconds. A transcript of the reference audio improves conditioning but is optional.

- The frontend presents an audio uploader and recorder via the `AudioMethodPanel`.
- On submission, the frontend sends a multipart/form-data `POST /profiles` request with `kind='clone'`, `ref_audio` file, optional `ref_text`, and other metadata.
- The backend enforces validation: the reference audio file is required, and any instruct string is sanitized before persisting.
- The backend asynchronously transcribes the reference audio using local ASR models if no transcript is supplied, or uses the supplied transcript (limited to 20 seconds max length).
- The resulting profile is saved to the database along with the reference clip on disk.

Cloning also includes strict bounds checking for reference length to prevent corrupt or unsafe prompt tokenization in the OmniVoice model. Clips longer than 20 seconds with a transcript are rejected. Reference audio clips longer than 15 seconds are cropped internally to a selected passage during cloning generation. This behavior is encapsulated by the `OmniVoice.create_voice_clone_prompt` method [omnivoice/models/omnivoice.py:108-156](), [tests/test_omnivoice_reference_bound.py:1-189]().

### 2. Voice Design (Parametric)

Voice design allows users to build a voice identity by selecting parametric attributes (e.g., gender, age, pitch, accents).

- The frontend packages the selected `vd_states` JSON object representing voice design attributes.
- The backend requires `vd_states` for `kind='design'` profile creations.
- Before saving, the backend applies `heal_design_instruct`, sanitizing and reconstructing the `instruct` string ensuring consistency and conformity for synthesis conditioning.
- The server renders a deterministic identity voice sample WAV (seed = 42) which is saved as the reference audio to stabilize voice identity across sessions.
- Design profiles are stored in the same `voice_profiles` table with `kind='design'`, `vd_states` JSON, and sanitized `instruct`.

The backend code uses `heal_design_instruct` and validates that the provided `vd_states` JSON contains all the required keys to prevent frontend rendering crashes [backend/api/routers/profiles.py:100-152]().

---

### Voice Profile Creation Data Flow

```mermaid
sequenceDiagram
    participant UI as CloneDesignTab (React)
    participant API as /profiles (FastAPI)
    participant DB as SQLite (voice_profiles)
    participant FS as File System (VOICES_DIR)

    Note over UI: User selects "Design" or "Audio"
    UI->>API: POST /profiles (FormData: kind, name, ref_audio/vd_states)

    alt kind == "design"
        API->>API: heal_design_instruct(instruct, vd_states)
        API->>API: _render_archetype_wav (Deterministic Sample)
        API->>FS: Write deterministic sample WAV as ref_audio
    else kind == "clone"
        API->>API: sanitize_instruct(instruct)
        API->>FS: Save uploaded ref_audio file
        API->>API: Auto ASR transcription (if no transcript supplied)
    end

    API->>DB: INSERT voice_profiles (profile record)
    DB-->>API: Success (profile_id)
    API-->>UI: 200 OK (Profile Object)
```

Sources: [frontend/src/renderer/src/pages/CloneDesignTab.tsx:70-146](), [backend/api/routers/profiles.py:80-152](), [omnivoice/models/omnivoice.py:103-156]()

---

## Instruct Sanitization & vd_states

The parametric design attributes are transmitted and stored as the JSON object `vd_states` representing categories like `{"Pitch": "Low", "Age": "Young"}`. However, the synthesis engine utilizes these attributes via a flattened `instruct` string composed of tag tokens understood by OmniVoice (e.g., `"[low_pitch], [young_voice]"`).

To maintain synthesis stability and avoid "poisoned" instruct strings such as `[object Object]` which cause generation failures, the backend applies strict validation:

- `sanitize_instruct()` strips unrecognized tokens that are not in the model's allowed conditioning vocabulary.
- `heal_design_instruct(instruct, vd_states)` reconstructs valid, complete instruct tags from the supplied `vd_states`, ensuring no missing keys or invalid prose.
- The frontend mirrors this logic by merging any missing categories defaulting them to `"Auto"` in the UI state, preventing React render errors [electron/src/renderer/src/hooks/use-profiles.ts:90-110](), [backend/api/routers/profiles.py:105-112]().

This design validates voice instructions at the save boundary, ensuring all profiles in the database are valid for generation calls by OmniVoice.

---

## Locked Profiles & Consent

VoiceStudio's local-first trust model includes mechanisms to lock voice profiles and verify user ownership:

- **Locked Profiles**: Profiles can be locked (`is_locked` flag) to prevent modifications to the reference audio or instruct. Locked voices typically require explicit user consent before synthesis for privacy/legal compliance [backend/core/db.py:48-54]().
- **Verified Own Voice**: Users can record a consent statement to verify voice ownership. This is stored as a separate audio clip linked (`consent_audio_path`) and marks the profile as verified (`verified_own_voice`) [electron/src/renderer/src/pages/VoiceProfile.tsx:53-95]().
- **Persona Bundles**: Profiles export as `.ovsvoice` persona bundles containing metadata, instruct, and optionally reference audio for sharing/import [electron/src/renderer/src/pages/VoiceProfile.tsx:90-125]().

This system safeguards against unauthorized voice use and facilitates privacy-compliant sharing or publishing of synthesized voices.

---

## REST API Reference: `/profiles`

| Method   | Endpoint             | Description                                                                                     |
|----------|----------------------|-------------------------------------------------------------------------------------------------|
| `GET`    | `/profiles`          | Returns all profiles ordered by creation date                                                  |
| `POST`   | `/profiles`          | Creates a new profile (`clone` or `design` kinds)                                              |
| `GET`    | `/profiles/{id}`     | Retrieves a single profile's metadata                                                          |
| `PATCH`  | `/profiles/{id}`     | Updates profile metadata (name, instruct, ref_text, language, personality)                      |
| `DELETE` | `/profiles/{id}`     | Removes profile record and deletes accompanying audio and portrait files                       |
| `GET`    | `/personalities`     | Returns built-in voice personality presets (e.g., "Whispering", "Excited")                    |

Additional operations supporting audio and portrait replacement:

- `PUT /profiles/{id}/audio`: Replace reference audio with the same strict size and format validations as clone creation.
- `PUT /profiles/{id}/image`: Update the profile portrait image after normalization and size limits.

The backend enforces atomic updates to guards against partial state and provides cache-busting URLs for audio and portraits to keep frontend players updated with the latest assets [backend/api/routers/profiles.py:20-190]().

---

## Speaker Clone Resolution and Reference Bounds

The OmniVoice model imposes limits on reference clips used for cloning to ensure stable and bounded tokenization:

- Maximum transcript length: 20 seconds if a transcript is provided. Profiles exceeding this bound with a transcript are rejected with an error tagged `[clone_ref_too_long]`.
- If no transcript is provided, the system uses an installed local ASR to find a passage with maximal speech content within a 75-second hard limit.
- Internally, the model only tokenizes and conditions on at most 15 seconds of clean, speech-rich audio windows.
- Any silence removing or normalization is done in `create_voice_clone_prompt`, which returns a ready prompt object with audio tokens and transcript aligned for the synthesis pipeline [omnivoice/models/omnivoice.py:100-156](), [tests/test_omnivoice_reference_bound.py:1-189]().

---

## Profile Unification and Caching

VoiceStudio ensures that profile data across backend and frontend layers remain consistent and unified:

- Profiles loaded via API are cached with versioned `audio_url` query parameters to bust browsers' HTTP caches when audio changes.
- The React frontend hook `useProfiles` wraps `/profiles` and provides live updating and mutation facilities with optimistic UI updates and toast notifications.
- Mutations like `useCreateCloneProfile`, `useReplaceProfileAudio`, and `useDeleteProfile` encapsulate side effects, cache invalidations, and UI feedback [electron/src/renderer/src/hooks/use-profiles.ts:35-130]().

This unification enables smooth user experience in selecting, editing, and deleting profiles without stale UI data or complex state bugs.

---

## Portraits

Portraits are saved as normalized JPEG images limited to 5 MB and 256×256 pixels, stored alongside voice audio as `<id>.portrait.jpg`.

- Frontend supports replacing portraits via upload or image search with Google SafeSearch integration.
- Portrait replacement is atomic and served with cache busting based on file modification time.
- Portraits are deleted when a profile is deleted ensuring proper asset cleanup.
- The profile editor allows for replacing or searching portraits without losing the current synthesis script or state [docs/profile-portraits.md:1-113]().

---

## Entity Mapping

### Voice Profile Code Entity Mapping

```mermaid
graph TD
    subgraph "Frontend Space"
        CloneDesignTab["CloneDesignTab.tsx"]
        UseProfiles["useProfiles.ts"]
        ProfilesAPI["lib/api/profiles.ts"]
        ProfileEditor["VoiceProfile.tsx"]

        CloneDesignTab --> UseProfiles
        UseProfiles --> ProfilesAPI
        ProfileEditor --> ProfilesAPI
    end

    subgraph "Backend API Space"
        RouterProfiles["backend/api/routers/profiles.py"]
        VoiceDesignUtil["core/voice_design.py:heal_design_instruct"]
        ASRService["services/asr_backend.py"]
        DB["SQLite: voice_profiles table"]
        FS["File System: VOICES_DIR"]

        ProfilesAPI -.calls REST API→ RouterProfiles
        RouterProfiles -.calls→ VoiceDesignUtil
        RouterProfiles -.calls→ ASRService
        RouterProfiles -- inserts/updates --> DB
        RouterProfiles -- writes --> FS
    end

    subgraph "Model Space"
        OmniVoice["omnivoice/models/omnivoice.py"]
        ClonePrompt["VoiceClonePrompt dataclass"]

        RouterProfiles -.uses→ OmniVoice
        OmniVoice -.creates→ ClonePrompt
    end
```

Sources:  
[frontend/src/renderer/src/hooks/use-profiles.ts:1-92](),  
[frontend/src/renderer/src/pages/CloneDesignTab.tsx:60-146](),  
[backend/api/routers/profiles.py:1-155](),  
[omnivoice/models/omnivoice.py:100-156](),  
[docs/profile-portraits.md:1-113]()

---

This page documents the full technical view of VoiceStudio's voice profiles, cloning workflows, APIs, and frontend integration. For additional detail on the OmniVoice model's voice design and generation pipeline, refer to section 9 of the documentation, while the backend profile storage lifecycle is covered in section 2.4.

---

# Page: Voice Gallery & Archetypes

# Voice Gallery & Archetypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [backend/api/routers/archetypes.py](backend/api/routers/archetypes.py)
- [backend/api/routers/batch.py](backend/api/routers/batch.py)
- [backend/api/routers/community.py](backend/api/routers/community.py)
- [backend/api/routers/dub_export.py](backend/api/routers/dub_export.py)
- [backend/api/routers/dub_generate.py](backend/api/routers/dub_generate.py)
- [backend/api/routers/marketplace.py](backend/api/routers/marketplace.py)
- [backend/api/routers/openai_compat.py](backend/api/routers/openai_compat.py)
- [backend/api/routers/sonitranslate.py](backend/api/routers/sonitranslate.py)
- [backend/api/routers/tts_stream.py](backend/api/routers/tts_stream.py)
- [backend/core/archetypes.py](backend/core/archetypes.py)
- [backend/core/logging_utils.py](backend/core/logging_utils.py)
- [backend/services/sonitranslate.py](backend/services/sonitranslate.py)
- [backend/tests/test_archetypes.py](backend/tests/test_archetypes.py)
- [docs/competitive-analysis.md](docs/competitive-analysis.md)
- [docs/engines/openai-compatible-asr.md](docs/engines/openai-compatible-asr.md)
- [docs/features.yaml](docs/features.yaml)
- [docs/superpowers/specs/2026-05-31-voice-gallery-design.md](docs/superpowers/specs/2026-05-31-voice-gallery-design.md)
- [notebooks/OmniVoice_Studio_Colab.ipynb](notebooks/OmniVoice_Studio_Colab.ipynb)
- [tests/test_asr_openai_compat_877.py](tests/test_asr_openai_compat_877.py)
- [tests/test_colab_asr_setup.py](tests/test_colab_asr_setup.py)
- [tests/test_dub_export_unique.py](tests/test_dub_export_unique.py)
- [tests/test_filesystem_boundaries.py](tests/test_filesystem_boundaries.py)
- [tests/test_no_hardcoded_cjk.py](tests/test_no_hardcoded_cjk.py)
- [tests/test_persona_kind.py](tests/test_persona_kind.py)
- [tests/test_sonitranslate_venv.py](tests/test_sonitranslate_venv.py)
- [tests/test_text_normalization_routes.py](tests/test_text_normalization_routes.py)

</details>



The **Voice Gallery & Archetypes** system forms a critical subsystem within VoiceStudio, providing a rich catalog of procedurally generated voices (archetypes), user-curated community voices, and import options for custom voices. It bridges the abstract voice-design taxonomy and use-case categories with concrete, materialized voice profiles and personas that users can interact with and deploy. This page describes the architecture, backend API design, data flow, and detailed implementation surrounding archetypes, voice previews, materialization into profiles, and community/marketplace integration.

---

## 1. Purpose and Scope

This subsystem enables the management of voice archetypes that are generated from a **voice-design taxonomy**—a structured set of voice attributes (gender, age, pitch, style, accent) mapping natural language descriptors to synthesis parameters.

- It exposes a **/archetypes API** that serves catalog metadata, generates live preview audio samples, and materializes archetypes into persistent voice profiles.
- It supports **preview rendering and caching** for fast and consistent user experience.
- It realizes archetypes as **Voice Profiles** and optionally **Personas**, which populate community or marketplace zones.
- It integrates with the rest of the system via sensible React UI components and backend database persistence.

This page covers the full technical flow from UI facet filters to backend synthesis and profile creation, including key classes, functions, and the underlying data model.

---

## 2. Voice Gallery UI & Data Flow

### 2.1 Gallery Zones and Components

The React-based **Voice Gallery** UI partitions voice discovery and selection into three primary zones:

- **ArchetypesZone**: Displays a browsable, facet-filtered catalog of procedurally generated archetypes. Each archetype combines voice-design attribute states defining a unique voice concept.
- **CommunityZone**: Shows user-shared voice profiles contributed to the marketplace/community.
- **ImportsZone**: Facilitates importing voice profiles from external audio URLs or files.

The zone selection is managed via a segmented control UI component, and its state is held and synchronized using the global `gallerySlice` in the Zustand store.

The key UI component is the **ArchetypeCard**, which displays individual archetypes with preview audio playback, favoriting, and a "use voice" action that materializes a profile.

### 2.2 Preview and Use Voice Flow

The user flow for previews and profile creation is illustrated below:

```mermaid
graph TD
    subgraph "Frontend (React)"
        A["ArchetypesZone"] -->|renders catalog| B["ArchetypeCard"]
        B -->|preview request| C["playUrl() - fetch /archetypes/preview/{id}"]
        B -->|use voice click| D["useArchetypeAsProfile() - POST /archetypes/use/{id}"]
    end

    subgraph "Backend (FastAPI)"
        C -->|GET /archetypes/preview/{id}| E["render preview audio via OmniVoice synthesis"]
        D -->|POST /archetypes/use/{id}| F["materialize_archetype(): generate identity sample"]
        F -->|store sample| G["Persist WAV to VOICES_DIR"]
        F -->|save profile| H["Insert new voice_profile row in DB"]
    end

    subgraph "Persistence"
        G --> I["VOICES_DIR (audio samples)"]
        H --> J["SQLite voice_profiles table"]
    end
```

- Preview audio is generated on-demand from the archetype's voice design states.
- Materialization generates a high-quality identity sample WAV, stores it in the VOICES_DIR, then creates a new profile DB entry linking the audio and metadata.

**Sources:**  
[frontend/src/pages/VoiceGallery.jsx:56-86](), [frontend/src/components/gallery/ArchetypeCard.jsx](), [backend/api/routers/archetypes.py]()

---

## 3. Archetype Backend System

### 3.1 Archetype Catalog (`/archetypes` API)

The backend archetypes are stored and served as a static catalog defined in Python in `backend/core/archetypes.py`. Each archetype specifies:

- An `id` unique token.
- A voice-design state dictionary (`vd_states`) capturing the five core attributes: gender, age, pitch, style, and accent.
- Additional metadata: display name, description, sample text for preview, tags.

The FastAPI router exposes these endpoints ([backend/api/routers/archetypes.py]):

| Endpoint                | Method | Functionality                                                  |
|------------------------|--------|---------------------------------------------------------------|
| `/archetypes`          | GET    | Returns full metadata list of all archetypes.                 |
| `/archetypes/preview/{id}` | GET  | Generates a streaming preview audio sample.                  |
| `/archetypes/use/{id}` | POST   | Creates a voice profile by materializing the archetype.       |

The static archetype list supports facet filters for UI querying and navigation.

### 3.2 Voice Design Attribute System

Voice archetypes are fully defined by the **Voice Design taxonomy**, which maps natural language voice traits deterministically into instruct states for the OmniVoice engine.

| Attribute | Values / Range                                                | Role in Synthesis                      |
|-----------|--------------------------------------------------------------|--------------------------------------|
| **Gender**  | Male, Female, Non-binary                                     | Signed timbre bias                   |
| **Age**    | Child, Teen, Young Adult, Adult, Senior                      | Base pitch and voice texture         |
| **Pitch**  | Very Low, Low, Medium, High, Very High                       | F0 offset multiplier                 |
| **Style**  | Warm, Crisp, Raspy, Nasal, etc.                              | Spectral envelope modifiers          |
| **Accent** | US, UK, Indian, Australian, Chinese dialects, and others     | Phonetic and prosodic patterning     |

This taxonomy is coded in `backend/core/archetypes.py` and mapped to instruct states in `omnivoice/utils/voice_design.py`, which translates textual descriptions into structured synthesis parameters sectioned as `vdStates`.

**Sources:** [backend/core/archetypes.py](), [omnivoice/utils/voice_design.py]()

---

## 4. Preview Rendering and Caching

To prevent stale audio artifacts due to WebView or browser caching:

- Preview endpoints are served with HTTP header `Cache-Control: no-store`.
- This forces the browser frontend to always fetch fresh syntheses from the backend.
- The backend synthesizes previews on-the-fly using the OmniVoice backend based on archetype `vd_states` and a fixed preview text prompt.
- Previews are typically short (5-10 seconds), low-bitrate samples sufficient for a user to audition the voice.

This strategy is implemented in the FastAPI router for `/archetypes/preview/{id}` [backend/api/routers/archetypes.py](). It coordinates with `OmniVoiceBackend` to produce and stream raw PCM or OGG audio.

---

## 5. Archetype Materialization into Voice Profiles

When a user clicks **Use Voice** on an archetype, the frontend calls the `POST /archetypes/use/{id}` endpoint which triggers:

1. Backend retrieves the archetype's `vd_states`.
2. Invokes the TTS pipeline (`services.dub_generate` and `services.tts_backend`) to generate a *high-quality* identity sample WAV using a scripted identity utterance.
3. Saves the resulting WAV file in the `VOICES_DIR` under a new unique filename.
4. Inserts a new row into the SQLite `voice_profiles` table with metadata including the path to this identity sample, the instruct string, and locked state.
5. Returns the newly created profile id to the frontend.

This flow guarantees that each materialized archetype becomes a fully usable **Voice Profile** backed by a concrete voice sample, ready for use in TTS and dubbing.

```mermaid
graph LR
    UI["ArchetypeCard.onUse()"] -->|POST /archetypes/use/{id}| API["materialize_archetype() @ backend/api/routers/archetypes.py"]
    API -->|generate sample| Synth["OmniVoiceBackend.generate()"]
    Synth -->|save WAV| FileSys["VOICES_DIR/<profile_id>/identity.wav"]
    API -->|insert row| DB["SQLite voice_profiles table"]
    DB -->|return profile_id| UI
```

---

## 6. Integration of Voice Gallery, Personas, and Marketplace Zones

The gallery integrates with:

- **Community Zone**: A shared repository of community-contributed voices and personas. This imports voice profile metadata and offers browsing/filtering.
- **Marketplace Zone**: Commercial or curated voice profiles exposed for purchase or licensing.
- **Imports Zone**: Users can import profiles from outside sources, which are stored and treated equivalently in the `voice_profiles` table.

The common data schema backing profiles centralizes voice identities irrespective of originating zone (archetype, community, user-import).

---

## 7. Detailed Entity Mapping: Natural Language to Code Entities

### 7.1 Bridging Natural Language Space and Code Entity Space

The following diagram maps conceptual system parts to codebase classes and APIs involved:

```mermaid
graph TD
    NL1["Natural Language Voice Design Facets"] -->|mapped by| VD["Voice Design Taxonomy"]
    VD -->|defines| AR["Archetype dicts in backend/core/archetypes.py"]

    UI1["Voice Gallery React View"] -->|queries| API1["/archetypes REST API @ backend/api/routers/archetypes.py"]
    UI1 -->|manages state| GS["gallerySlice (Zustand store) @ frontend/src/store/gallerySlice.ts"]

    AR -->|served by| API1
    API1 -->|calls| SYN["OmniVoiceBackend @ services/tts_backend.py"]

    UI2["ArchetypeCard.jsx"] -->|preview play invokes| API2["GET /archetypes/preview/{id}"]
    UI2 -->|use voice invokes| API3["POST /archetypes/use/{id}"]

    API3 -->|materialize| MAT["materialize_archetype() @ backend/api/routers/archetypes.py"]
    MAT -->|synth sample, save| FS["VOICES_DIR audio files"]
    MAT -->|insert| DB["voice_profiles table @ core/db.py"]

    DB -->|exposed to| UI2
```

### 7.2 Attribute & State Pipeline

```mermaid
graph LR
    F1["UI Facet Filters (Gender, Age, etc.)"] --> ST1["gallerySlice vdStates"]
    ST1 --> IN1["instruct string builder @ omnivoice/utils/voice_design.py"]
    IN1 --> VO1["OmniVoice VoiceDesignState object"]
    VO1 --> SYN1["OmniVoiceBackend (tts_backend.py)"]
```

---

## 8. Key Source Files and Code References

| Code Area                          | Files / Lines                                                  |
|-----------------------------------|----------------------------------------------------------------|
| **Front-end React gallery view**        | `frontend/src/pages/VoiceGallery.jsx` [24-38, 56-86]()           |
| **ArchetypeCard UI component**           | `frontend/src/components/gallery/ArchetypeCard.jsx` [entire]()  |
| **gallerySlice Zustand store**            | `frontend/src/store/gallerySlice.ts` [entire]()                  |
| **Archetypes API router**                  | `backend/api/routers/archetypes.py` [entire]()                   |
| **Archetype definitions + taxonomy** | `backend/core/archetypes.py` [entire]()                         |
| **Voice design state utilities**         | `omnivoice/utils/voice_design.py` [entire]()                    |
| **TTS Backend and synthesis**             | `services/tts_backend.py` [entire]()                            |
| **Voice Profiles DB interactions**     | `core/db.py` [voice_profiles table and insert queries]          |

---

## 9. Summary

The **Voice Gallery & Archetypes** subsystem:

- Provides a curated catalog of voice archetypes defined declaratively via a voice-design taxonomy.
- Exposes consistent REST endpoints for listing, previewing, and materializing these voices.
- Links natural language design facets to concrete instruct strings and synthesis parameters.
- Supports preview rendering with live on-demand generation.
- Materializes archetypes into fully-fledged voice profiles backed by identity audio.
- Integrates with community and marketplace voice zones, plus user imports.
- Implements a seamless flow between React UI components, backend synthesis engines, and persistent storage.

This system enables users to easily navigate a rich design space of synthetic voices and concretely adopt them for TTS generation, dubbing, and other workflows.

---

# Appendix: Mermaid Diagram Sources

- Frontend React & data flow: [frontend/src/pages/VoiceGallery.jsx:24-86](), [frontend/src/components/gallery/ArchetypeCard.jsx]()
- Backend archetype router: [backend/api/routers/archetypes.py]()
- Voice design taxonomy: [backend/core/archetypes.py](), [omnivoice/utils/voice_design.py]()
- Synthesis backend: [services/tts_backend.py]()

---

# References

- Voice Gallery React: `frontend/src/pages/VoiceGallery.jsx` [24-86]()  
- ArchetypeCard: `frontend/src/components/gallery/ArchetypeCard.jsx`  
- Archetypes API: `backend/api/routers/archetypes.py`  
- Voice Design taxonomy: `backend/core/archetypes.py`  
- Voice Design state mapping: `omnivoice/utils/voice_design.py`  
- TTS backend synthesis: `services/tts_backend.py`  
- VOICES_DIR and DB Profile persistence: `core/db.py`  

**Sources:**  
[frontend/src/pages/VoiceGallery.jsx:24-38](), [frontend/src/pages/VoiceGallery.jsx:56-86](), [frontend/src/components/gallery/ArchetypeCard.jsx](), [backend/api/routers/archetypes.py](), [backend/core/archetypes.py](), [omnivoice/utils/voice_design.py](), [services/tts_backend.py]()

---

# Page: Audio I/O, Post-Processing & Watermarking

# Audio I/O, Post-Processing & Watermarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/plugins/__init__.py](backend/plugins/__init__.py)
- [backend/services/audio_io.py](backend/services/audio_io.py)
- [backend/services/ffmpeg_utils.py](backend/services/ffmpeg_utils.py)
- [backend/services/gpu_sandbox.py](backend/services/gpu_sandbox.py)
- [backend/services/plugin_sdk.py](backend/services/plugin_sdk.py)
- [backend/services/watermark.py](backend/services/watermark.py)
- [docs/electron-privacy.md](docs/electron-privacy.md)
- [tests/backend/services/test_audio_io.py](tests/backend/services/test_audio_io.py)
- [tests/backend/services/test_ffmpeg_utils.py](tests/backend/services/test_ffmpeg_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_mcp_client_setup.py](tests/test_mcp_client_setup.py)
- [tests/test_mcp_output_mode.py](tests/test_mcp_output_mode.py)
- [tests/test_synth_error_classes.py](tests/test_synth_error_classes.py)
- [tests/test_synthetic_audio_watermark_1169.py](tests/test_synthetic_audio_watermark_1169.py)
- [tests/test_torchaudio_io_gate.py](tests/test_torchaudio_io_gate.py)
- [tests/test_transcribe_media_tool_failure.py](tests/test_transcribe_media_tool_failure.py)
- [tests/test_voice_fallback_exit.py](tests/test_voice_fallback_exit.py)
- [tests/test_watermark_chunking_1045.py](tests/test_watermark_chunking_1045.py)
- [tests/test_watermark_prefetch_coldstart.py](tests/test_watermark_prefetch_coldstart.py)
- [tests/test_watermark_route_coverage.py](tests/test_watermark_route_coverage.py)

</details>



This page describes the core audio input/output utilities, digital signal processing (DSP) post-processing, loudness normalization presets, and invisible watermarking features implemented in VoiceStudio. It focuses on how audio is handled safely, mastered consistently, and marked for provenance using AudioSeal, including chunked processing and background prefetching to optimize runtime performance.

---

## Purpose and Scope

* Audio I/O helpers provide a robust audio read/write path atop `torchaudio` and `soundfile`, handling edge cases and format safety to avoid silent corruptions.
* `ffmpeg_utils` encapsulates subprocess execution of `ffmpeg` and related media validation tools, including bed mixing filters for dubbing.
* The mastering and normalization pipeline applies broadcast-grade loudness fixes with configurable presets.
* Invisible watermarking is implemented via the AudioSeal neural watermarker with chunked embedding/detection, background prefetching, and concurrency-safe lazy initialization.
* All features compose cleanly into the synthesis and dubbing routes downstream.

---

## Audio I/O Utilities and Torchaudio Gates

The `services.audio_io` module centralizes all on-disk audio writing and reading throughout the backend to close bugs related to silent corruption and format drift. Its design ensures:

- **Safe audio writing** via the `_safe_torchaudio_save` function, which wraps `torchaudio.save` and defends against:
  1. Saving CUDA/MPS tensors without CPU conversion, preventing incomplete headers.
  2. Non-contiguous tensors causing interleaved garbage on decode.
  3. Out-of-range float values leading to silent clamping to zero.
  4. Unsupported dtypes causing inaudible output.

- Explicitly specifying the `encoding` and `bits_per_sample` during save so `torchaudio`'s backend changes don't silently alter on-disk formats.

- A fallback audio loader that, when `torchcodec` is unavailable (torchaudio ≥2.9), tries `soundfile` and then a robust `ffmpeg` decode subprocess to support container formats like AAC/M4A.

- The `atomic_save_wav` helper writes audio to a temp file and renames it into place atomically, protecting against partial writes during concurrent synthesis tasks.

- Utilities to examine audio files without depending on removed torchaudio APIs like `info`, parsing WAV headers directly to retrieve sampling rate and frame counts.

This design ensures consistent, reliable WAV output and input across platforms and torchaudio/libsoundfile versions, essential for downstream chaining and caching.

---
### Audio I/O Data Flow

```mermaid
graph TD
    subgraph "Audio Write"
        INPUT["Tensor (possibly CUDA/MPS/noncontig)"]
        SAFE_SAVE["_safe_torchaudio_save()"]
        TORCHAUDIO_SAVE["torchaudio.save()"]
        ATOMIC_SAVE["atomic_save_wav()"]
        FILESYSTEM["File System (WAV file)"]
    end

    subgraph "Audio Read"
        FILE_IN["Audio file or stream"]
        LOAD_AUDIO["load_audio()"]
        TORCHAUDIO_LOAD["torchaudio.load()"]
        SOUNDFILE_FALLBACK["soundfile.read()"]
        FFMPEG_DECODE["ffmpeg subprocess decode"]
    end

    INPUT --> SAFE_SAVE --> TORCHAUDIO_SAVE --> ATOMIC_SAVE --> FILESYSTEM
    FILE_IN --> LOAD_AUDIO
    LOAD_AUDIO -- try --> TORCHAUDIO_LOAD
    LOAD_AUDIO -- fallback --> SOUNDFILE_FALLBACK
    LOAD_AUDIO -- fallback --> FFMPEG_DECODE
```
**Sources:** [backend/services/audio_io.py:1-141](), [tests/test_torchaudio_io_gate.py:1-149](), [tests/test_audio_io.py:1-182]()

---

## FFmpeg Utilities and Media Validation

The `services.ffmpeg_utils` module wraps and manages `ffmpeg` subprocesses converting, mixing, and validating audio/video media.

### Key Features

- **Concurrency cap for ffmpeg processes:** A global asyncio semaphore limits concurrent calls to 2 to prevent macOS `posix_spawn` EAGAIN errors under heavy load.

- **Bed Mixing Filter Chain:** Implements a mixing chain that overlays dubbed voice tracks over original separate music/ambience stems with correct gain and resampling to 48 kHz. This fixes two legacy bugs:
  1. `amix`'s internal dynamic normalization lowered music bed levels unintentionally.
  2. Downsampling music stems to 24 kHz caused high-frequency content loss.

  The new filter explicitly applies per-input gains before an `amix` with `normalize=0` where supported (ffmpeg 5.x+), preserving loudness and stereo imaging.

- **Windows Tool Location Probing:** Functions to resolve common ffmpeg/ffprobe install locations on Windows accounting for non-C: drive installations.

### Bed Mixing Filter Chain Example

```mermaid
flowchart TD
    BED_IN["Background Music Stem"]
    VOICE_IN["Synthesized Voice Track (mono)"]
    RESAMPLE_BED["aresample 48kHz stereo"]
    RESAMPLE_VOICE["aresample 48kHz stereo (upmix mono)"]
    GAIN_BED["volume BED_GAIN (0.9)"]
    GAIN_VOICE["volume VOICE_GAIN (1.1)"]
    AMIX["amix(inputs=2, duration=longest, normalize=0)"]
    LIMITER["alimiter(level=false, limit=0.98)"]
    MIXED_OUT["Output Mix"]

    BED_IN --> RESAMPLE_BED --> GAIN_BED --> AMIX
    VOICE_IN --> RESAMPLE_VOICE --> GAIN_VOICE --> AMIX
    AMIX --> LIMITER --> MIXED_OUT
```
**Sources:** [backend/services/ffmpeg_utils.py:18-131](), [tests/backend/services/test_ffmpeg_utils.py:1-188]()

---

## Mastering, Loudness Presets & Normalization

VoiceStudio applies mastering to normalize dynamic range and loudness, ensuring broadcast- and streaming-compliant audio quality.

- The pipeline normalizes audio to predetermined target loudness levels (e.g., −2 dBFS peak) after TTS synthesis.

- Presets are used per use case:
  - **Broadcast**: For voice archetype previews and general TTS output.
  - **Podcast**: For dubbing and audiobooks with more compression and loudness typical of spoken word media.
  - **ACX / Audiobook**: Target specific integrated loudness and peak ceilings (e.g., −20dB RMS, −3dB peak) using `ffmpeg`'s `loudnorm` filter.

- These DSP chains are implemented in `services.audio_dsp`, usually applied after synthesis and before saving or watermark embedding.

**Sources:** [backend/api/routers/archetypes.py:70-88](), [frontend/src/components/audiobook/GenerationProgress.jsx:29-75]() (referenced indirectly)

---

## Invisible Watermarking with AudioSeal

VoiceStudio employs Meta's **AudioSeal** neural watermarking to embed an imperceptible identity signature into all generated audio.

### Design Overview

- The watermark is a **16-bit binary message**, specifically `"OM"` (ASCII 0x4F 0x4D) encoded bitwise, inserted repeatedly across the audio [backend/services/watermark.py:65-66]().

- To avoid excessive CPU memory usage (AudioSeal’s internal activation grows linearly with input length), audio is processed in **≤30 second chunks**. This chunking preserves exact equivalence while bounding resource usage [backend/services/watermark.py:72-167]().

- Both embedding (`embed_watermark`) and detection (`detect_watermark`) iterate over these chunks and combine outputs.

- The watermark survives compression, resampling, and typical editing, supporting provenance enforcement.

### Lazy Loading and Background Prefetch

- The AudioSeal model loading has a **high cold start cost (~40s)** due to large model and compilation overhead.

- To mitigate user-perceived latency, the watermark **generator and detector models are lazy-loaded** on first use and can be **prefetched eagerly at application startup** on a background thread [tests/test_watermark_prefetch_coldstart.py:1-186]().

- A **lock-based concurrency mechanism** ensures only one load occurs under concurrent embed/detect invocations.

- If the compile step fails (e.g., due to missing C++ toolchain or platform incompatibility), the system gracefully degrades and logs warnings without failing synthesis.

### Chunked Embedding and Detection Logic

```mermaid
flowchart TD
    START["embed_watermark(full_audio)"] --> CHECK_ENABLED{"is_enabled()?"}
    CHECK_ENABLED -- No --> RETURN_ORIGINAL["Return Original Audio"]
    CHECK_ENABLED -- Yes --> LOAD_GEN["_get_generator() (thread-safe lazy init)"]
    LOAD_GEN --> SPLIT_CHUNKS["_iter_chunks(audio, 30s)"]
    
    subgraph "Chunk Loop"
        CHUNK["One 30s Audio Chunk"]
        EMBED_CHUNK["AudioSeal Generator(chunk)"]
        COLLECT["Collect Watermarked Chunks"]
    end
    
    SPLIT_CHUNKS --> CHUNK
    CHUNK --> EMBED_CHUNK --> COLLECT
    COLLECT --> CONCAT["torch.cat(watermarked_chunks)"]
    CONCAT --> CONTIG["Make contiguous if needed"]
    CONTIG --> RETURN["Return Watermarked Audio"]
```

Similarly, detection processes each chunk to find and aggregate confidence signals, reporting whether audio carries the AudioSeal signature.

### Integration in Synthesis Pipelines

- The core function `mark_synthetic` is called **at the final step of every synthesized audio batch** before streaming back or saving to disk, ensuring universal watermarking coverage.

- It is actively invoked in:
  - The OpenAI-compatible TTS endpoint,
  - The `/generate` chunked TTS route,
  - Dubbing segment exports,
  - Archetype voice preview renders.

### Watermark Resource Management

- Idle watermark models are released after configurable timeout periods to reclaim RAM, especially important on batch servers.

- The system tracks last use timestamps and only drops models when unused long enough.

- Prefetching avoids cold-start latency but keeps the model marked as unused until first embed/detect call.

---

## Summary Diagrams Linking System Concepts to Code

### VoiceStudio Audio Processing Overview

```mermaid
graph TD
    subgraph "Input & Synthesis"
        REQ["User Request (text, voice profile)"]
        TTS_BACKEND["TTSBackend.generate()"]
        RAW_AUDIO["Raw float32 Tensor"]
    end

    subgraph "Post-Processing"
        DSP_NORM["normalize_audio() (services.audio_dsp)"]
        DSP_MAST["apply_mastering() (services.audio_dsp)"]
        WM_MARK["mark_synthetic() (services.watermark)"]
        AUDIOSEAL["AudioSeal embed_watermark()"]
    end

    subgraph "Audio I/O"
        SAFE_SAVE["_safe_torchaudio_save()"]
        ATOMIC_SAVE["atomic_save_wav()"]
        FILESYSTEM["WAV file on disk"]
    end

    REQ --> TTS_BACKEND --> RAW_AUDIO
    RAW_AUDIO --> DSP_NORM --> DSP_MAST --> WM_MARK --> AUDIOSEAL
    AUDIOSEAL --> SAFE_SAVE --> ATOMIC_SAVE --> FILESYSTEM
```

### AudioSeal Watermark Prefetch and Embedding Concurrency

```mermaid
flowchart TD
    START["App startup"] --> PREFETCH["prefetch_generator() on background thread"]
    CONCURRENT["Concurrent first embed/watermark call"] --> LOCKS["_generator_lock"]
    PREFETCH --> LOCKS
    LOCKS --> LOADED["AudioSeal generator model loaded once"]
    LOADED --> DONE["Ready for embedding chunks"]
```

These diagrams illustrate how high-level requests are transformed and emitted as watermarked audio through robust I/O layers.

---

## References to Source Files

| Aspect                  | Source File & Line Range                      |
|-------------------------|----------------------------------------------|
| Audio I/O helpers       | `backend/services/audio_io.py:1-141`         |
| Torchaudio safety tests | `tests/test_audio_io.py:1-182`                |
| FFmpeg utils and filters| `backend/services/ffmpeg_utils.py:18-131`    |
| ffmpeg utils tests      | `tests/backend/services/test_ffmpeg_utils.py:1-188` |
| AudioSeal watermark     | `backend/services/watermark.py:1-200`        |
| Watermark concurrency   | `tests/test_watermark_prefetch_coldstart.py:1-186` |

---

### References in Earlier Pages and Subsystems

*Refer to the Voice Synthesis Pipeline overview (section 3) for how this ties into chunked synthesis.*

---

# End of Section 3.5: Audio I/O, Post-Processing & Watermarking

---

# Page: Dubbing Pipeline

# Dubbing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/dub_core.py](backend/api/routers/dub_core.py)
- [backend/core/public_errors.py](backend/core/public_errors.py)
- [backend/schemas/requests.py](backend/schemas/requests.py)
- [backend/services/asr_backend.py](backend/services/asr_backend.py)
- [backend/services/dub_pipeline.py](backend/services/dub_pipeline.py)
- [backend/tests/test_dub_preview_upload.py](backend/tests/test_dub_preview_upload.py)
- [docs/electron-dubbing.md](docs/electron-dubbing.md)
- [electron/src/renderer/src/features/dub/dub-page.tsx](electron/src/renderer/src/features/dub/dub-page.tsx)
- [tests/backend/api/routers/test_dub_cleanup_segments_route.py](tests/backend/api/routers/test_dub_cleanup_segments_route.py)
- [tests/backend/api/routers/test_dub_prosody_mirror_route.py](tests/backend/api/routers/test_dub_prosody_mirror_route.py)
- [tests/test_asr_model_missing.py](tests/test_asr_model_missing.py)
- [tests/test_dub_browser_media.py](tests/test_dub_browser_media.py)
- [tests/test_dub_cleanup_preserves_translations.py](tests/test_dub_cleanup_preserves_translations.py)
- [tests/test_dub_corrupt_source.py](tests/test_dub_corrupt_source.py)
- [tests/test_dub_downloaded_captions.py](tests/test_dub_downloaded_captions.py)
- [tests/test_dub_import_srt_voice_metadata.py](tests/test_dub_import_srt_voice_metadata.py)
- [tests/test_dub_transcribe.py](tests/test_dub_transcribe.py)
- [tests/test_generate_streaming.py](tests/test_generate_streaming.py)
- [tests/test_generation_remote_routing.py](tests/test_generation_remote_routing.py)
- [tests/test_stream_error_class_1800.py](tests/test_stream_error_class_1800.py)

</details>



The Dubbing Pipeline is an end-to-end workflow responsible for converting source video or audio into a dubbed output in the desired target language. This high-level process encompasses media ingestion, audio preparation including vocal separation, speech recognition (ASR), translation, voice synthesis (TTS), and final video muxing and export.

This page provides an architectural overview of the dubbing workflow stages and their interrelations. Each stage is implemented through backend services and exposed via FastAPI routers. For technical details and implementation specifics, refer to the corresponding child pages linked below.

---

### Workflow Overview

The dubbing process flow broadly follows:

1. **Ingest**  
   Media is acquired either via local file upload or from a URL. Initial preparation extracts audio streams and normalizes video formats as needed.

2. **Prep & Analysis**  
   Extract audio from video, perform vocal separation with Demucs to isolate speech tracks from music/beds, and detect scenes. Speaker diarization is optionally applied to segment speech by speaker identity.

3. **Transcribe**  
   The separated audio is transcribed into timestamped segments using ASR engines such as Faster-Whisper or WhisperX. This includes speaker diarization data to assign speaker IDs.

4. **Translate**  
   The original transcript text is translated into the target language by fast literal engines (e.g., Argos/NLLB) or more advanced cinematic translation with LLM reflection, contextual adaptation, and glossary management.

5. **Generate**  
   Voice synthesis renders the translated segments into dubbed speech audio, honoring voice profiles and per-segment direction. Timing strategies allow the dubbed speech to fit video slots with optional time stretching or video slow-down.

6. **Mux & Export**  
   The dubbed audio is mixed with separated background beds and muxed with the original or adjusted video. Subtitles can be burned-in or exported separately. Final outputs are saved and prepared for native file save dialogs or exports.

---

### High-Level Pipeline to Code Entity Mapping

The following diagram shows the relationships between pipeline stages, backend services, and primary API routes or modules implementing them.

```mermaid
flowchart TD
    subgraph "Ingest & Prep"
        Upload["POST /dub/upload"] -->|calls| Prep["services.dub_pipeline.ingest_pipeline()"]
        IngestUrl["POST /dub/ingest-url"] -->|yt-dlp downloader| Prep
        Prep -->|Demucs vocal separation & Scene detection| AudioPrep["audio extraction & prep"]
    end

    subgraph "Transcription"
        AudioPrep --> TranscribeStream["/dub/transcribe-stream SSE"]
        TranscribeStream -->|runs ASR| ASRBackend["services.asr_backend.{FasterWhisperBackend, WhisperXBackend}"]
        ASRBackend -->|calls| Segmentation["services.segmentation.segment_transcript()"]
    end

    subgraph "Translation"
        TranslationAPI["POST /dub/translate"] -->|translation engines| TranslateEngines["Argos/NLLB (fast), LLM Cinematic adapt chain"]
        TranslateEngines --> Autofit["Autofit rewriting & glossary application"]
    end

    subgraph "Dub Generation & Export"
        GenerationAPI["POST /dub/generate"] -->|segment TTS & timing| GenerateService["services.dub_pipeline.generate_segments()"]
        GenerateService --> Timing["Timing strategies: strict_slot, smart_fit, stretch_video"]
        Timing --> MuxExport["ffmpeg_utils.bed_mix_filter() and mux/export endpoints"]
        MuxExport --> ExportAPI["POST /dub/export"]
    end
```

**Sources:**  
[backend/api/routers/dub_core.py:44-116](), [backend/services/dub_pipeline.py:1-167](), [backend/services/asr_backend.py:1-159]().

---

### 4.1 Ingest, Transcription & Diarization

The ingest stage allows media files or URLs to be submitted to the backend through endpoints `/dub/upload` or `/dub/ingest-url`. Source audio is extracted and normalized to playable browser formats when needed. Demucs is run asynchronously to separate vocals (speech) from background beds. Scene detection assists segmentation and timing.

Transcription uses the ASR backend adapters implementing interfaces to engines like Faster-Whisper or WhisperX. The transcribe stream endpoint `/dub/transcribe-stream` provides chunked, SSE-delivered transcription with guards against GPU hangs. Optional diarization integrates Pyannote or heuristic methods to assign speaker identities for multi-speaker source media. Imported subtitles (SRT/VTT) can also replace or supplement transcription results.

For implementation detail, see [Ingest, Transcription & Diarization](#4.1).

**Sources:**  
[backend/api/routers/dub_core.py:44-180](), [backend/services/asr_backend.py:1-159](), [backend/services/segmentation.py:27-50]().

---

### 4.2 Translation Engines & Cinematic Mode

VoiceStudio supports layered translation approaches:

- **Fast literal translation** via local models such as Argos or NLLB suited for straightforward, fast conversions.
- **Cinematic translation** leveraging large language models (LLMs), which perform a three-step reflection and adaptation chain to produce translations that fit the video's emotional and timing context more naturally.

The translation API `/dub/translate` orchestrates calls to these engines, applies glossary and domain-specific vocabularies, and performs autofit rewriting to ensure translated text fits the available playback duration.

For further reading, see [Translation Engines & Cinematic Mode](#4.2).

**Sources:**  
[backend/api/routers/dub_core.py:44-64](), [frontend/src/pages/DubTab.jsx:116-145]().

---

### 4.3 Dub Generation, Timing & Export

Dub generation synthesizes voice audio according to the per-segment translated script, voice profile, and direction instructions. The system supports incremental rendering through segment hash caching, regenerating only changed segments to save compute time.

Timing strategies control how dubbed audio fits video slots:

- **strict_slot:** pitch-preserving stretch/shrink to slot length.
- **smart_fit:** mild audio speedup plus mild video slow-down to fit naturally.
- **stretch_video:** video timeline is stretched to accommodate natural-rate dubbed audio.
- **concise:** no compression, clip or fail if text too long.

Final mixing blends the dubbed vocals with background beds via `ffmpeg_utils.bed_mix_filter`, maintaining broadcast-level loudness targets (e.g., vocals boosted +1.1 dB, bed at -0.9 dB). Users can export dubbed videos with optional subtitle burn-in or save audio/video separately.

For detailed processes, visit [Dub Generation, Timing & Export](#4.3).

**Sources:**  
[backend/api/routers/dub_export.py:68-115](), [backend/services/ffmpeg_utils.py:82-127](), [backend/api/routers/dub_core.py:117-150]().

---

### 4.4 Batch Queue & Multi-Language Jobs

The system supports batch enqueuing of dubbing jobs and multi-language pipelines via `/batch/enqueue`. This sequential worker manages job/task stores, streams SSE task progress, allows cancellations, and persists job history.

This architecture enables scalable production pipelines and progress monitoring for multiple parallel dubbing jobs.

For more on batch operations and multi-language support, see [Batch Queue & Multi-Language Jobs](#4.4).

---

### Execution Architecture & Data Flow

The dubbing pipeline is orchestrated by frontend React hooks (`useDubWorkflow.js`) and a central Redux store slice (`dubSlice.ts`). The frontend communicates with FastAPI backend routes responsible for each stage.

The backend schedules CPU/GPU-intensive operations on dedicated thread pools, using guarded executor calls to avoid task starvation. Long-running native operations (ffmpeg, demucs) are spawned as subprocesses tracked centrally to enable task cancellation and cleanup.

Final results are persisted both on disk under the `dub_jobs` data directory and in the SQLite-backed dub history database, enabling resuming and replaying in-progress or completed jobs.

```mermaid
flowchart LR
    subgraph "Frontend (React)"
        UI["DubTab.tsx"] --> Store["dubSlice.ts"]
        Store --> Hook["useDubWorkflow.js"]
    end

    subgraph "Backend (FastAPI)"
        Hook --> DubCoreAPI["dub_core router"]
        DubCoreAPI --> ProcRegistry["services.proc_registry"]
        ProcRegistry --> Subprocess["ffmpeg/demucs subprocesses"]
    end

    subgraph "Persistence"
        DubCoreAPI --> DubHistoryDB["SQLite dub_history table"]
        DubCoreAPI --> JobDir["dub_jobs directory (disk)"]
    end
```

**Sources:**  
[backend/services/dub_pipeline.py:52-66](), [backend/api/routers/dub_export.py:68-115](), [frontend/src/hooks/useDubWorkflow.js:55-105]().

---

### Related Child Pages

- **[Ingest, Transcription & Diarization](#4.1)** — Media upload/URL ingest, prep (audio extraction, Demucs, scene detection), chunked SSE transcription, diarization, subtitle imports.  
- **[Translation Engines & Cinematic Mode](#4.2)** — Literal and cinematic translation with LLMs, glossary management, autofit rewriting, translation quality scoring.  
- **[Dub Generation, Timing & Export](#4.3)** — Segment TTS synthesis, timing adjustment strategies, prosody mirroring, video muxing, subtitle burn-in, and export flows.  
- **[Batch Queue & Multi-Language Jobs](#4.4)** — Sequential queue workers, per-language pipelines, SSE streaming, cancellation and job history persistence.

---

This high-level overview captures the major stages, components, and their relationships in the VoiceStudio dubbing system. For deeper technical details, algorithm explanation, and code examples, consult the linked child pages.

# End of Page 4 — Dubbing Pipeline

---

# Page: Ingest, Transcription & Diarization

# Ingest, Transcription & Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/dub_core.py](backend/api/routers/dub_core.py)
- [backend/core/public_errors.py](backend/core/public_errors.py)
- [backend/schemas/requests.py](backend/schemas/requests.py)
- [backend/services/asr_backend.py](backend/services/asr_backend.py)
- [backend/services/dub_pipeline.py](backend/services/dub_pipeline.py)
- [backend/services/segmentation.py](backend/services/segmentation.py)
- [backend/services/srt_parser.py](backend/services/srt_parser.py)
- [backend/tests/test_dub_preview_upload.py](backend/tests/test_dub_preview_upload.py)
- [docs/dubbing/translation-engines.md](docs/dubbing/translation-engines.md)
- [docs/electron-dubbing.md](docs/electron-dubbing.md)
- [electron/src/renderer/src/features/dub/dub-page.tsx](electron/src/renderer/src/features/dub/dub-page.tsx)
- [tests/backend/api/routers/test_dub_cleanup_segments_route.py](tests/backend/api/routers/test_dub_cleanup_segments_route.py)
- [tests/backend/api/routers/test_dub_prosody_mirror_route.py](tests/backend/api/routers/test_dub_prosody_mirror_route.py)
- [tests/test_asr_model_missing.py](tests/test_asr_model_missing.py)
- [tests/test_assign_speakers_from_turns.py](tests/test_assign_speakers_from_turns.py)
- [tests/test_dub_browser_media.py](tests/test_dub_browser_media.py)
- [tests/test_dub_cleanup_preserves_translations.py](tests/test_dub_cleanup_preserves_translations.py)
- [tests/test_dub_corrupt_source.py](tests/test_dub_corrupt_source.py)
- [tests/test_dub_downloaded_captions.py](tests/test_dub_downloaded_captions.py)
- [tests/test_dub_import_srt_voice_metadata.py](tests/test_dub_import_srt_voice_metadata.py)
- [tests/test_dub_transcribe.py](tests/test_dub_transcribe.py)
- [tests/test_generate_streaming.py](tests/test_generate_streaming.py)
- [tests/test_generation_remote_routing.py](tests/test_generation_remote_routing.py)
- [tests/test_resplit_speaker.py](tests/test_resplit_speaker.py)
- [tests/test_srt_parser.py](tests/test_srt_parser.py)
- [tests/test_stream_error_class_1800.py](tests/test_stream_error_class_1800.py)
- [tests/test_voice_speaker_cleanup.py](tests/test_voice_speaker_cleanup.py)
- [tests/test_webvtt_export_escaping.py](tests/test_webvtt_export_escaping.py)

</details>



The Dubbing Pipeline starts with media ingestion followed by a preparation phase and a chunked transcription process that includes diarization and speaker assignment. This phase converts raw video or audio input into structured, time-aligned segments annotated with speaker metadata, ready for translation and dubbing synthesis.

---

## 1. Media Ingest & Job Initialization

VoiceStudio provides two main ingestion entrypoints, both creating and initializing a dubbing project **job** in memory and on disk under the `DUB_DIR` folder:

- **File Upload (`POST /dub/upload`)**: Uploads a media file using multipart form data.
- **URL Ingest (`POST /dub/ingest-url`)**: Downloads media using `yt-dlp` with optional cookies, subtitles, and format selection.

Once media is ingested, a **SHA-256 hash** of the source file is computed to support **cache deduplication**. If a job with this hash exists, ingestion can reuse that job. Otherwise, a new job ID is generated and a dedicated workspace directory is created to store media and artifacts.

The ingestion logic enforces disk-space checks and safe writing of files to prevent corruption or overwriting active jobs [backend/api/routers/dub_core.py:12-104](), [backend/services/dub_pipeline.py:118-167]().

### Job Data Model

The central state for each dub project is a dictionary keyed by `job_id` containing:

| Key             | Description                                         |
|-----------------|-----------------------------------------------------|
| `video_path`     | Absolute path of the original media file (video or audio). |
| `audio_path`     | Audio extracted from the source for processing/transcription. |
| `vocals_path`    | Demucs-isolated vocals track used for enhanced ASR transcription. |
| `no_vocals_path` | Background/instrumental track separated by Demucs.      |
| `duration`       | Duration of source media in seconds.                   |
| `segments`       | List of transcribed segments with timestamps and speaker info. |
| `scene_cuts`     | Timestamps of scene boundaries assisting segmentation. |
| `cast_sources`   | Mapping of speaker IDs to their corresponding clones or sources. |

Jobs are persisted to the `dub_history` SQLite table for long-term storage [backend/services/dub_pipeline.py:11-27]().

---

## 2. Preparation: Audio Extraction, Demucs & Scene Detection

After ingestion, a **prep task** runs to ready the media for transcription.

- **Audio Extraction**: Audio streams are extracted as WAV files using `ffmpeg`.
- **Demucs Vocal Separation**: Separates the audio into `vocals.wav` and `no_vocals.wav` tracks. The vocals stem improves transcription accuracy by suppressing background audio.
- **Scene Detection**: Visual cuts in the video are identified using `ffmpeg` scene detection filters. These scene cuts guide segment splitting for improved timing and context continuity [backend/api/routers/dub_core.py:70-90](), [tests/test_dub_transcribe.py:88-110]().

The prep task is managed asynchronously via the `task_manager` and communicates progress and errors via Server-Sent Events (SSE).

---

## 3. Transcription & Diarization Pipeline

### Streaming Transcription API

The transcription happens in chunks via the `POST /dub/transcribe-stream/{job_id}` endpoint that streams Server-Sent Events (SSE) back to the client. This streaming mechanism supports real-time progress feedback and partial transcripts [backend/api/routers/dub_core.py:1050-1110]().

### ASR Backends

The transcription subsystem is an adapter-based design abstracting multiple ASR engines behind a common interface (`ASRBackend`). Notable backends include:

- **FasterWhisperBackend**: Default CTranslate2-based Whisper implementation.
- **Faster Whisper (Crash-Isolated)**: Subprocess-based execution for robustness and easier recovery of VRAM wedge hangs.
- **MLXWhisperBackend**: Apple Silicon optimized Whisper variant.
- **PyTorchWhisperBackend**: Legacy fallback PyTorch model.

They produce output normalized into Whisper-compatible structured segments (`chunks` with text and timestamps) used downstream [backend/services/asr_backend.py:20-160]().

### Diarization & Speaker Assignment

Speaker diarization is performed via Pyannote pipelines fetched using `get_diarization_pipeline()`. The diarization module returns speaker turn annotations, which are mapped to the transcribed segments.

Speaker labels like `SPEAKER_00` tag segments to consolidate voice assignments. If diarization is unavailable or disabled, heuristic speaker assignment can be applied.

### Segmentation & Speaker Binding

The chained pipeline:

- Invokes ASR with chunks guarded by timeouts (`run_transcribe_guarded`).
- Segments transcript chunks with `segment_transcript` considering scene cuts.
- Applies speaker diarization segments with `assign_speakers_from_diarization`.
- Optionally re-splits segments by turns or heuristics.
- Cleans and snaps segment start times for alignment accuracy [backend/api/routers/dub_core.py:33-43](), [backend/services/segmentation.py:34-42]().

---

### Data Flow Diagram: Ingest to Transcription

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User uploads media or submits URL"]
        ASR_Output["Audio + Speaker-labeled Segments"]
    end

    subgraph "Code Entity Scope (backend/)"
        DubCore["POST /dub/upload + /dub/ingest-url (dub_core.py)"]
        DubPipeline["Ingest pipeline (dub_pipeline.py)"]
        DemucsTask["Demucs vocal separation (task_manager)"]
        SceneDetect["Scene detection (ffmpeg filters)"]
        ASRGuard["run_transcribe_guarded (asr_backend.py)"]
        ASREngine["ASR Backends (faster-whisper / WhisperX)"]
        Diarization["get_diarization_pipeline (model_manager.py)"]
        Segmenter["segment_transcript + assign_speakers (segmentation.py)"]
    end

    User --> DubCore
    DubCore --> DubPipeline
    DubPipeline --> DemucsTask
    DubPipeline --> SceneDetect
    DubPipeline --> ASRGuard
    ASRGuard --> ASREngine
    DubPipeline --> Diarization
    ASREngine --> Segmenter
    Diarization --> Segmenter
    Segmenter --> ASR_Output
```

---

## 4. Transcription Safety: Timeouts and Job Withdrawal

### ASR Timeout Guards

To prevent hanging due to blocked or VRAM-starved GPU workers, each transcription chunk is wrapped by `run_transcribe_guarded` which imposes a wall-clock timeout (`ASR_TRANSCRIBE_TIMEOUT_S`, default 300 seconds). On a timeout, the GPU pool worker is abandoned and reset to restore pool capacity [backend/services/asr_backend.py:50-92]().

Consecutive timeouts trigger user-visible advice to switch to crash-isolated ASR backends for stability.

### Job Withdrawal Markers

If a user deletes a dub job during transcription or preparation, a `_withdrawn_jobs` marker records the deletion with a TTL (6 hours). Subsequent persistence calls check this marker and abort saving to prevent resurrecting deleted projects [backend/services/dub_pipeline.py:120-165]().

---

## 5. Subtitle/Caption Import Bypass

Users can import externally prepared transcripts/subtitles directly, bypassing ASR:

- **Endpoint**: `POST /dub/import-srt/{job_id}`.
- The system parses `.srt` or `.vtt` subtitle text using a lenient parser that handles common irregularities like BOM, CRLF, and overlapping cues.
- Cues with invalid or overlapping timestamps are clamped or dropped gracefully.
- Imported cues maintain their original timing and speaker metadata where possible.
- This allows manual or external transcript use while retaining voice mapping and segment granularity [backend/api/routers/dub_core.py:135-175](), [backend/services/srt_parser.py:1-170]().

---

### Code Entity Mapping: Transcription and Subtitle Import

```mermaid
graph LR
    subgraph "API Layer"
        TranscribeStream["/dub/transcribe-stream (dub_core.py)"]
        SubtitleImport["/dub/import-srt (dub_core.py)"]
    end

    subgraph "Service Layer"
        ASRGuard["run_transcribe_guarded (asr_backend.py)"]
        DubPipeline["Ingest pipeline (dub_pipeline.py)"]
        ProcRegistry["register_proc/unregister_proc (proc_registry.py)"]
    end

    subgraph "Engine Layer"
        Demucs["Demucs separation (task_manager)"]
        ASRBackend["FasterWhisper, WhisperX (asr_backend.py)"]
        Pyannote["Pyannote diarization (model_manager.py)"]
    end

    TranscribeStream --> ASRGuard
    TranscribeStream --> Demucs
    ASRGuard --> ASRBackend
    ASRGuard --> ProcRegistry
    SubtitleImport --> DubPipeline
```

---

# Summary

This leaf page documents the mechanisms behind beginning a dub job with media ingest, extracting and preparing audio, streaming transcription with diarization, and optionally importing subtitle text. The ingestion APIs leverage careful file handling, caching, and async task management. The transcription pipeline uses guarded chunked ASR with demucs voice isolation and visual scene cut-based segmentation. Speaker diarization enriches transcripts with speaker labels, enabling multi-speaker dubbing workflows. Safety systems handle timeouts and job deletion to maintain application robustness.

---

**Sources:**  
- [backend/api/routers/dub_core.py:1-183]()  
- [backend/services/asr_backend.py:1-159]()  
- [backend/services/dub_pipeline.py:1-167]()  
- [backend/services/srt_parser.py:1-150]()  
- [tests/test_dub_transcribe.py:1-194]()  
- [tests/test_srt_parser.py:1-221]()

---

# Page: Translation Engines & Cinematic Mode

# Translation Engines & Cinematic Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/dub_translate.py](backend/api/routers/dub_translate.py)
- [backend/api/routers/glossary.py](backend/api/routers/glossary.py)
- [backend/core/execstack.py](backend/core/execstack.py)
- [backend/engines/_asr_sidecar/main.py](backend/engines/_asr_sidecar/main.py)
- [backend/services/llm_backend.py](backend/services/llm_backend.py)
- [backend/services/srt_parser.py](backend/services/srt_parser.py)
- [backend/services/translation_engines.py](backend/services/translation_engines.py)
- [backend/services/translation_quality.py](backend/services/translation_quality.py)
- [backend/services/translator.py](backend/services/translator.py)
- [backend/tests/test_asr_oom_fallback.py](backend/tests/test_asr_oom_fallback.py)
- [backend/tests/test_execstack_repair_692.py](backend/tests/test_execstack_repair_692.py)
- [backend/tests/test_pytorch_whisper_oom_ladder.py](backend/tests/test_pytorch_whisper_oom_ladder.py)
- [docs/dubbing/translation-engines.md](docs/dubbing/translation-engines.md)
- [tests/backend/services/test_refinement_llm.py](tests/backend/services/test_refinement_llm.py)
- [tests/test_dub_translate.py](tests/test_dub_translate.py)
- [tests/test_dub_translation_quality.py](tests/test_dub_translation_quality.py)
- [tests/test_glossary_scrub.py](tests/test_glossary_scrub.py)
- [tests/test_srt_parser.py](tests/test_srt_parser.py)
- [tests/test_translation_uninstall_guard.py](tests/test_translation_uninstall_guard.py)
- [tests/test_translator.py](tests/test_translator.py)
- [tests/test_webvtt_export_escaping.py](tests/test_webvtt_export_escaping.py)

</details>



The translation pipeline in VoiceStudio converts transcribed text into target-language dialogue while managing linguistic nuance, terminology consistency, and temporal constraints. The system supports a tiered quality model ranging from local literal translation to multi-step LLM-driven "Cinematic" and "Autofit" modes.

## 1. Translation Engine Registry

VoiceStudio maintains a centralized **translation engine registry** that is the single source of truth about supported translation engines, their required Python packages, and their availability status. This registry enables the Electron UI to proactively render engine install buttons and provide accurate user feedback before translation attempts.

### 1.1 Engine Categories & Registry Entries

Engines are classified into three categories:

- **Offline (Local):**  
  - **Argos:** Fast, CPU-based offline translator using `argostranslate`.  
  - **NLLB-200:** Meta's large 200-language NMT model via HuggingFace `transformers`; requires explicit weight installation.  

- **Online (MT):**  
  - Google Translate, DeepL, Microsoft Translator, MyMemory powered via `deep_translator`.  
  - Require additional Python packages and sometimes API keys.

- **LLM-based:**  
  - OpenAI-compatible large language models powering cinematic adaptation and glossary extraction.

Each engine has a dictionary entry in the `REGISTRY` keyed by its provider ID string, specifying metadata such as the Python package name, module to probe for importability, need for API key, category, and notes on usage [backend/services/translation_engines.py:30-138]().

### 1.2 Installation & Availability

The `list_engines()` function probes each engine's specified module to determine if it is currently importable. For example, Argos probes `argostranslate.translate` instead of the root package to catch native dependency failures early [backend/services/translation_engines.py:150-181]().  

- In packaged desktop builds (Tauri/PyInstaller), the Python environment is marked frozen (`is_frozen()`), disabling in-app install/uninstall to preserve code-signing integrity [backend/services/translation_engines.py:140-150]().  
- For source builds or Docker deployments, the UI supports one-click installs that run pip in the backend environment.  
- Offline engines Argos and NLLB are always importable due to their inclusion and thus guaranteed available for immediate use.

This registry is consumed by the `/dub` UI Engine dropdown and the backend's `dub_translate` router.

---

**Sources:**  
[backend/services/translation_engines.py:1-181](), [docs/dubbing/translation-engines.md:1-135]()

## 2. Cinematic Translation Pipeline

VoiceStudio introduces a **Cinematic translation mode** that enhances the literal machine translation output with a multi-step large language model (LLM) refinement chain to ensure the dialogue sounds natural, idiomatic, and fits the video timing.

### 2.1 3-Step Reflect/Adapt Chain

The cinematic pipeline consists of these stages for each segment:

| Step    | Description                                                                                                                      |
|---------|----------------------------------------------------------------------------------------------------------------------------------|
| LITERAL | The initial literal translation produced by a selected translation engine (e.g., Argos, NLLB, Google).                           |
| REFLECT | An LLM critiques the literal translation focusing on idiom, tone, length, and terminology consistency.                           |
| ADAPT   | An LLM rewrites the literal translation using the critique to produce cinematic dialogue that fits both content and timing.     |

The LLM prompts for the REFLECT and ADAPT stages are concise to control latency and cost [backend/services/translator.py:50-68]():

- **Reflect prompt** instructs the LLM to critique natural idiom, emotional tone, length, and terminology in 2-3 sentences.  
- **Adapt prompt** asks the LLM to rewrite using the critique so the text sounds natural, is in-character, and fits timing constraints without altering meaning.

The output of the cinematic pipeline for each segment is a JSON object:

```json
{
  "id": <segment_id>,
  "text": <adapted_translation>,
  "literal": <literal_translation>,
  "critique": <reflection_text>
}
```

If the LLM is unavailable or errors occur, the system gracefully falls back to the literal translation with a `"degraded"` marker so the UI can notify the user [backend/services/translator.py:21-24]().

---

### 2.2 Divergence Guards & Sanity Checks

Before accepting the LLM's adapted translation, several guard checks are applied to detect hallucinations or invalid outputs:

- **Script Check:**  
  Validates the output text's script is consistent with the target language's Unicode codepoint range. For example, Hindi must have Devanagari characters, Chinese uses CJK Unified Ideographs, etc. Outputs failing this revert to the literal translation. [backend/services/translator.py:87-97]()

- **Length Ratio Bound:**  
  The length of the adapted output relative to the literal is checked against configured minimum and maximum ratios (default 0.4 to 2.5). Outputs too short or too verbose are rejected. [backend/services/translator.py:110-122]()

- **Critique Echo Rejection:**  
  If the adapted output is identical or mostly contained in the critique text, the LLM likely returned the critique instead of the adaptation, so fallback occurs. [backend/services/translator.py:129-151]()

These checks ensure a stable, intelligible translation experience without LLM output drifting.

---

### 2.3 Translation Request Handling Data Flow

```mermaid
graph TD
    A["POST /dub/translate (TranslateRequest)"]
    B["dub_translate.py: dub_translate()"]
    C{"Quality Mode?"}
    D["Literal Engine (Argos / NLLB / etc.)"]
    E["translator.py: cinematic_refine_many()"]
    F["LLM REFLECT pass (_REFLECT_PROMPT)"]
    G["LLM ADAPT pass (_ADAPT_PROMPT)"]
    H["refine_output_ok() (Sanity Guard)"]
    I["Final Adapted Text"]
    J["Fallback: Literal Translation"]

    A --> B
    B --> C
    C -- "fast" --> D --> I
    C -- "cinematic" --> D --> E
    E --> F --> G --> H
    H -- Pass --> I
    H -- Fail --> J
    I --> B
    J --> B
```

In brief, the backend router `dub_translate` first dispatches segments to the literal engine (local or online). If quality is set to "cinematic" or "autofit", the LLM-based multi-step refinement is invoked via `cinematic_refine_many` in `translator.py`. Afterwards, adapted texts are sanitized before responding.

---

**Sources:**  
[backend/services/translator.py:1-175](), [backend/api/routers/dub_translate.py:10-160](), [tests/test_translator.py:20-190]()

## 3. Autofit & Translation Timing Control

Beyond Cinematic mode, VoiceStudio supports **Autofit** translation quality, which tightly controls the translated text duration to fit video segment timing.

- Autofit uses language-specific **codepoints-per-second (CPS)** reference rates to predict reading time per segment.  
- If the predicted translation length is too long or short relative to the segment duration, the system triggers a **fit-to-time** loop that rewrites the text with an LLM prompt to trim filler or add natural expansions.  
- This adaptive rewriting guarantees the dubbed audio aligns precisely with video timing without stressed time-stretching artifacts.

This capacity is integrated in the translation pipeline after Cinematic mode generates draft text. While the complete code for Autofit is mainly in `speech_rate.py` and later phases (beyond 4.2), the pipeline supports invoking those passes automatically [docs/dubbing/translation-engines.md:108-117]().

---

## 4. LLM Provider Architecture & Cinematic Enablement

The cinematic pipeline is powered by LLM providers implementing the `LLMBackend` protocol in `llm_backend.py`:

- The **OpenAICompatBackend** wraps the widely compatible OpenAI chat completions API and compatible providers (including Ollama, LM Studio, Claude-via-OpenAI-compat proxies).  
- The **OffBackend** is a no-op fallback used when LLM is unconfigured, causing graceful degradation.

The active LLM backend is selected automatically based on env vars or user config in `llm_providers.py` and LLM skills routing in `llm_skills.py`.

```mermaid
classDiagram
    class LLMBackend {
        <<interface>>
        +id: str
        +is_available() -> bool
        +chat(system: str, user: str, timeout: float) -> str
    }
    class OpenAICompatBackend {
        +id = "openai-compat"
        +chat()
    }
    class OffBackend {
        +id = "off"
        +chat() raises NotAvailable
    }
    LLMBackend <|-- OpenAICompatBackend
    LLMBackend <|-- OffBackend
    
    class Provider {
        +id: str
        +default_base_url: str
        +local: bool
    }
    OpenAICompatBackend --> Provider : used via llm_providers.py
```

The cinematic translation calls (`cinematic_refine_many`) uses this backend client to send system and user prompts asynchronously. If no LLM backend is available, it falls back to fast literal translation with a `"degraded": "no-llm"` marker so the UI can disable cinematic quality settings.

---

**Sources:**  
[backend/services/llm_backend.py:1-160](), [backend/services/llm_providers.py:1-140](), [backend/services/llm_skills.py:1-30](), [backend/services/translator.py:1-45]()

## 5. Glossary & Consistency Management

To maintain terminology consistency across long dubbing projects, especially with cinematic refinement, VoiceStudio supports:

### 5.1 Auto-Glossary Extraction

- When the active engine is LLM and quality is cinematic plus enabled auto-glossary, a pre-pass LLM call extracts a short theme summary and source→target glossary terms from the entire transcript.  
- This glossary is injected as a prefix in the system prompt for every segment's LLM translation pass, ensuring uniformity of character names, place names, and domain-specific terms.  
- Manual glossary entries override auto-extracted terms when conflicts arise.  
- Auto-glossaries are cached per dub project and target language to avoid repeated extraction costs [docs/dubbing/translation-engines.md:125-135]().

### 5.2 Dialect & Regional Variants

- `dub_translate.py` supports BCP-47 dialect hints (e.g., `es-AR` for Argentine Spanish, `pt-BR` for Brazilian Portuguese). These modify the system prompt with instructions specifying vocabulary, grammar, and pronoun usage appropriate for the dialect.  
- For example, Rioplatense Spanish instructs the LLM to "use voseo — 'vos' with its verb forms" [backend/api/routers/dub_translate.py:87-140]().

---

**Sources:**  
[backend/api/routers/dub_translate.py:49-140](), [docs/dubbing/translation-engines.md:120-135](), [backend/api/routers/glossary.py]()  

---

# Summary Mermaid Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        TL["Translation Engine Registry"]
        CM["Cinematic Translation Chain"]
        AG["Auto-Glossary Extraction"]
        DI["Dialect Handling & Prompt Modifiers"]
        AP["Autofit (Timing Control)"]
    end

    subgraph "Code Entity Space"
        REG["translation_engines.REGISTRY"]
        LIST["translation_engines.list_engines()"]
        DUBT["api.routers.dub_translate.dub_translate()"]
        TRANSL["services.translator.cinematic_refine_many()"]
        LLM["services.llm_backend.LLMBackend"]
        LMPP["services.llm_providers"]
        LLMSK["services.llm_skills"]
        GLOSS["api.routers.glossary"]
    end

    TL --> REG
    TL --> LIST
    DUBT --> TRANSL
    TRANSL --> LLM
    LLM --> LMPP
    LLM --> LLMSK
    DUBT --> GLOSS
    DUBT --> DI
    DUBT --> AG
    AP -.-> TRANSL
```

---

This page gives a comprehensive technical overview of VoiceStudio's translation engines and cinematic mode, describing the structure, data flow, key classes and functions, and system behavior for quality-controlled text localization in the dubbing pipeline.

# References

- [backend/services/translation_engines.py:1-181]()  
- [docs/dubbing/translation-engines.md:1-135]()  
- [backend/services/translator.py:1-175]()  
- [backend/api/routers/dub_translate.py:1-160]()  
- [backend/services/llm_backend.py:1-160]()  
- [backend/services/llm_providers.py:1-140]()  
- [backend/services/llm_skills.py:1-30]()  
- [backend/api/routers/glossary.py]()  
- [tests/test_translator.py:15-190]()

---

# Page: Dub Generation, Timing & Export

# Dub Generation, Timing & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/archetypes.py](backend/api/routers/archetypes.py)
- [backend/api/routers/batch.py](backend/api/routers/batch.py)
- [backend/api/routers/dub_export.py](backend/api/routers/dub_export.py)
- [backend/api/routers/dub_generate.py](backend/api/routers/dub_generate.py)
- [backend/api/routers/exports.py](backend/api/routers/exports.py)
- [backend/api/routers/openai_compat.py](backend/api/routers/openai_compat.py)
- [backend/api/routers/tts_stream.py](backend/api/routers/tts_stream.py)
- [backend/services/incremental.py](backend/services/incremental.py)
- [backend/services/prosody_mirror.py](backend/services/prosody_mirror.py)
- [backend/services/video_context.py](backend/services/video_context.py)
- [docs/assets/language-picker.png](docs/assets/language-picker.png)
- [docs/electron-language-picker.md](docs/electron-language-picker.md)
- [docs/feature-catalog.md](docs/feature-catalog.md)
- [docs/install/linux.md](docs/install/linux.md)
- [docs/install/macos.md](docs/install/macos.md)
- [docs/install/windows.md](docs/install/windows.md)
- [electron/src/renderer/src/features/clone/action-bar.test.tsx](electron/src/renderer/src/features/clone/action-bar.test.tsx)
- [electron/src/renderer/src/features/clone/action-bar.tsx](electron/src/renderer/src/features/clone/action-bar.tsx)
- [electron/src/renderer/src/features/dub/dub-prosody-mirror.test.ts](electron/src/renderer/src/features/dub/dub-prosody-mirror.test.ts)
- [electron/src/renderer/src/features/dub/dub-session.test.ts](electron/src/renderer/src/features/dub/dub-session.test.ts)
- [electron/src/renderer/src/features/dub/dub-session.ts](electron/src/renderer/src/features/dub/dub-session.ts)
- [electron/src/renderer/src/lib/api/types.ts](electron/src/renderer/src/lib/api/types.ts)
- [electron/tests/live-route-health.mjs](electron/tests/live-route-health.mjs)
- [electron/tests/route-layout-smoke.mjs](electron/tests/route-layout-smoke.mjs)
- [scripts/check-docs-drift.py](scripts/check-docs-drift.py)
- [tests/backend/services/test_audio_quality.py](tests/backend/services/test_audio_quality.py)
- [tests/backend/services/test_prosody_mirror.py](tests/backend/services/test_prosody_mirror.py)
- [tests/scripts/test_check_docs_drift.py](tests/scripts/test_check_docs_drift.py)
- [tests/test_dub_batch_engine_selection.py](tests/test_dub_batch_engine_selection.py)
- [tests/test_dub_duration_plan_api.py](tests/test_dub_duration_plan_api.py)
- [tests/test_dub_export_unique.py](tests/test_dub_export_unique.py)
- [tests/test_dub_multispeaker_voice_486.py](tests/test_dub_multispeaker_voice_486.py)
- [tests/test_exports_api.py](tests/test_exports_api.py)
- [tests/test_filesystem_boundaries.py](tests/test_filesystem_boundaries.py)
- [tests/test_redub_incremental.py](tests/test_redub_incremental.py)
- [tests/test_smart_fit_generate.py](tests/test_smart_fit_generate.py)
- [tests/test_symlink_guards.py](tests/test_symlink_guards.py)
- [tests/test_task_stream_failure.py](tests/test_task_stream_failure.py)
- [tests/test_text_normalization_routes.py](tests/test_text_normalization_routes.py)
- [tests/test_video_context.py](tests/test_video_context.py)

</details>



This section details the final key steps of the dubbing pipeline in VoiceStudio:
- Synthesis of speech segments using caching and retry strategies to handle GPU OOMs.
- Multiple timing strategies to align dubbed audio with video durations, including strict slot fitting, smart adaptive fitting with time-stretching, and video retiming.
- Prosody mirroring to replicate source speech prosody patterns in the dub.
- Incremental redubbing optimizations that reuse prior renders when possible.
- ffmpeg-based muxing and background bed mixing for final export, including subtitle burn-in support.
- Various export targets including direct muxed video, separate WAV segments, and "native save" options.

The discussion focuses mainly on the implementation of the `POST /dub/generate` route for synthesis and the export pipeline housed in the `dub_generate.py` and `dub_export.py` backend routers, as well as associated utility services.

---

## 1. Dub Generation: Segment Synthesis & Caching with OOM Retry

The dubbing generation stage begins on receiving a request to `POST /dub/generate` in the FastAPI router: `backend/api/routers/dub_generate.py` [9-154]().

### Key Components and Workflow
- **Incremental Rendering**: Segment caching and fingerprinting are used to avoid redundant generation of unchanged segments. Each segment is fingerprinted for text content, voice parameters, language, and other synthesis settings using functions from `services.incremental` [32-62]().
- **GPU Pool Dispatch**: Synthesizing segments is done asynchronously and in parallel on the GPU via `run_on_gpu_pool_guarded` from `services.model_manager` [15-115]().
- **OOM Retry Logic**: To handle device Out-of-Memory errors gracefully, a single retry resets the CUDA cache on local execution targets. Remote workers have distinct OOM policies and do not retry here [70-98]().

### Outline of the Synthesis Procedure

1. **Resolve Backend Target**:
   - The system selects a TTS backend depending on availability (local or remote GPU worker) using `_resolve_dub_execution()` [60-68]().

2. **Validate and Filter Segments**:
   - The request segments are fingerprinted and compared to cached hashes to identify those needing regeneration [113-143]().

3. **Generate Audio for Modified Segments**:
   - Segments requiring new audio are dispatched to the GPU pool backend for inference [44-115]().
   - Post-generation, each segment’s WAV data is processed with a mastering and normalization DSP chain (`services.audio_dsp`) [20-32]().
   - Invisible watermarking via `services.watermark.mark_synthetic` tags the result as synthetic audio.

4. **Handle Timing and Stretching**:
   - The system uses `services.fit_planner.plan_fit` to compute timing fits for the segments:
     - Clips can be tightly fit within the original timing slot.
     - If too long but within a slack threshold (0.25s), pitch-preserving time-stretch is applied.
     - If impossible to fit, fallback behavior depends on the active timing strategy (see next section) [33-42]().

5. **Persist Cached Segments**:
   - Synthesized WAV files and metadata are saved in durable storage under the job directory.

---

## 2. Timing Strategies: Aligning Audio to Video

VoiceStudio supports multiple timing strategies to reconcile differences in source video segment durations and synthesized speech length.

| Strategy | Description | Key Implementation Details | Use Cases |
|---|---|---|---|
| **strict_slot** | Synthesize audio clipped strictly within the original segment timestamps. Audio is hard-trimmed or padded with silence. | `plan_fit` returns a strict fit plan; no retiming of video. Uses clipped segments exactly as timed. | Quick previews, legacy flow. |
| **smart_fit** | Allows fitting audio into slack gaps (up to 0.25s overflow), then applies pitch-preserving speed stretching if audio is still too long. | Uses `services.fit_planner.plan_fit` with slack overflow threshold (0.25s) and `_pitch_preserving_stretch` for tempo control. | Cinematic-quality dubs needing natural timing. |
| **stretch_video** | Keeps synthesized audio unmodified and retimes the video track to match speech duration, minimizing audio artifacts. | Export reroutes video timing using `services.video_retime.prepare_smart_fit_video` to build complex ffmpeg filter graphs that `setpts` frames [28-34]() | Educational/technical content where audio clarity is critical. |

The system stores timing plans per language (`job.fit_plans`) and manages them centrally on the job state for consistency across export and preview.

---

## 3. Prosody Mirroring & Incremental Redub

VoiceStudio integrates optional **prosody mirroring**, where prosodic timing and dynamics of the original segments are analyzed and used to influence the synthesis of the dub segments to better preserve the speech melody and flow [backend/api/routers/dub_export.py:27-55]().

Additionally, **incremental redubbing** leverages cached audio segments and fingerprints to avoid regenerating stable speech regions or dubs, speeding up iterative corrections and partial re-renders.

---

## 4. Export Pipeline: FFmpeg Muxing, Bed Mixing & Subtitle Burn-In

After generation and timing, the final export involves muxing dubbed audio tracks, background music/bed tracks, and optionally subtitles into a single media file.

### Background & Bed Mixing

- The `surgical_background` function from `services.dub_background` [backend/api/routers/dub_export.py:43-65]() is used to produce a mixed background track removing vocals but preserving ambient audio for the dub.
- The `bed_mix_filter` method in `services.ffmpeg_utils` applies two essential fixes during audio mixing:
  1. Prevents default amix volume normalization artifact by applying compensating gain.
  2. Forces all audio streams to be resampled to 48 kHz before mixing to avoid high-frequency loss, especially in music/beds [20-45]().

### Subtitle Burn-in

- If the export preference enables burning subtitles, VoiceStudio generates an ASS subtitle file from translation data using `services.karaoke_ass.build_ass` [26-55]().
- FFmpeg is invoked with the `subtitles` filter to embed subtitles permanently in the video stream during export [backend/api/routers/dub_export.py:20-50]().

### Smart Fit Video Retiming

- The `stretch_video` strategy employs the `prepare_smart_fit_video` function [backend/api/routers/dub_export.py:28-35]() to generate a retime plan for ffmpeg. This includes:
  - Expanding temporal segments with drift tolerance.
  - Building a complex ffmpeg filter chain that applies per-segment `setpts` rescaling to video to synchronize the video timeline to the synthesized speech [services/video_retime.py:27-40]().

### Export Targets

- Final muxed content is saved under an `exports/` subdirectory within the job folder.
- Users may also export individual WAV segments, or “native save” files suitable for external editing.
- Filenames are stamped with a unique timestamp + short UUID suffix to avoid collisions [68-71]().

---

## 5. Code Entity Relationship Diagrams

### Dub Generation Pipeline Entities

```mermaid
graph TD
    subgraph Frontend
        UI["Dub UI"]
        UI -->|POST /dub/generate| APIClient["API Client"]
    end

    subgraph Backend
        APIClient --> DubGenerate["dub_generate.py:generate_dub()"]
        DubGenerate --> Incremental["incremental.py:plan_incremental()"]
        Incremental --> GpuPool["services.model_manager:run_on_gpu_pool_guarded()"]
        GpuPool --> TTSBackends["TTSBackend implementations (OmniVoice, Kokoro, ...)"]
        TTSBackends --> DSP["services.audio_dsp:apply_mastering()"]
        DSP --> Watermark["services.watermark:mark_synthetic()"]
        Watermark --> FitPlanner["services.fit_planner:plan_fit()"]
        FitPlanner --> FFMPEG["services.ffmpeg_utils:_pitch_preserving_stretch()"]
        DubGenerate --> DB["SQLite job store"]
        DubGenerate --> Cache["OmniDrive cache: seg_*.wav"]
    end
```

### Export Pipeline Entities and Requirements

```mermaid
graph LR
    subgraph Export Requirements
        Req1["Mix Voice + Background audio"]
        Req2["Subtitle Burn-in"]
        Req3["Video Retiming (stretch_video)"]
        Req4["Save final muxed file"]
    end

    subgraph Backend Code
        BedMix["services.ffmpeg_utils:bed_mix_filter()"]
        ExportDub["dub_export.py:export_dub()"]
        VideoRetime["services.video_retime:build_chunk_filter_graph()"]
        NativeSave["dub_export.py:_native_save()"]
        AssBuild["services.karaoke_ass:build_ass()"]
    end

    Req1 --> BedMix
    Req2 --> AssBuild
    Req3 --> VideoRetime
    Req4 --> ExportDub
    ExportDub --> NativeSave
    ExportDub -.-> BedMix
    ExportDub -.-> VideoRetime
    ExportDub -.-> AssBuild
```

---

## 6. Summary

VoiceStudio's dub generation pipeline is architected for efficient, incremental synthesis with GPU offloading, multiple timing strategies to best match dubbed audio to video, and advanced exporting capabilities including background mixing and subtitle burn-in. The system's robust OOM recovery and prosody mirroring enhance quality and stability. Incremental processing combined with ffmpeg-based muxing enables scalable exports suitable for cinematic dubbing and specialized content.

---

## References & Sources

- `backend/api/routers/dub_generate.py:1-156`  
- `backend/api/routers/dub_export.py:1-167`  
- `services/incremental.py:20-70`  
- `services/fit_planner.py:20-60`  
- `services/video_retime.py:20-45`  
- `services/ffmpeg_utils.py:15-60`  
- `services/karaoke_ass.py:20-55`  
- `backend/api/routers/dub_export.py:60-80` (unique export file stamps)  
- Frontend React files related to dubbing (structure from prior knowledge)

---

# Page: Batch Queue & Multi-Language Jobs

# Batch Queue & Multi-Language Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/archetypes.py](backend/api/routers/archetypes.py)
- [backend/api/routers/batch.py](backend/api/routers/batch.py)
- [backend/api/routers/dub_export.py](backend/api/routers/dub_export.py)
- [backend/api/routers/dub_generate.py](backend/api/routers/dub_generate.py)
- [backend/api/routers/longform_jobs.py](backend/api/routers/longform_jobs.py)
- [backend/api/routers/openai_compat.py](backend/api/routers/openai_compat.py)
- [backend/api/routers/tts_stream.py](backend/api/routers/tts_stream.py)
- [backend/core/job_store.py](backend/core/job_store.py)
- [backend/services/loudness.py](backend/services/loudness.py)
- [docs/specs/longform/34-runtime-verify.md](docs/specs/longform/34-runtime-verify.md)
- [electron/src/renderer/src/features/projects/render-details.test.tsx](electron/src/renderer/src/features/projects/render-details.test.tsx)
- [electron/src/renderer/src/features/projects/render-details.tsx](electron/src/renderer/src/features/projects/render-details.tsx)
- [tests/test_dub_export_unique.py](tests/test_dub_export_unique.py)
- [tests/test_filesystem_boundaries.py](tests/test_filesystem_boundaries.py)
- [tests/test_library_filter_regression.py](tests/test_library_filter_regression.py)
- [tests/test_longform_e2e.py](tests/test_longform_e2e.py)
- [tests/test_longform_jobs.py](tests/test_longform_jobs.py)
- [tests/test_loudness.py](tests/test_loudness.py)
- [tests/test_text_normalization_routes.py](tests/test_text_normalization_routes.py)

</details>



This section details the implementation and architecture of the batch dubbing queue and multi-language job processing system in VoiceStudio. We cover the `/batch/enqueue` queue worker which orchestrates batch dubbing jobs sequentially, the per-language synthesis pipelines, the management of job and task storage, server-sent events (SSE) streaming for task progress, cancellation mechanics, and the persistence of job histories.

---

## Purpose and Scope

VoiceStudio supports batch processing for dubbing multiple videos through an automated queuing system. Each batch job corresponds to a dubbing project which executes the usual dubbing pipeline stages (ingest, transcribe, translate, generate) but driven by a server-side queue instead of interactive user actions.

This system supports multi-language dubbing jobs where a project is synthesized into various target languages, leveraging per-language pipelines. It maintains robustness through persistent job storage (SQLite-backed), provides live task progress updates via SSE streams, allows task cancellation, and preserves historical job metadata for user access and audits.

---

## 1. Batch Queue: Overview and Data Flow

### Queue Model and Job Lifecycle

The batch system maintains an **in-memory** queue implemented as an `asyncio.Queue` initialized lazily on first usage. This queue holds job IDs that correspond to dubbing jobs submitted for batch processing.

- The batch jobs persist their metadata and historical status in the **SQLite `jobs` table** for persistence and UI browsing.
- The **in-memory queue is not persistent**; on backend restart, the queue empties intentionally because running GPU jobs cannot be safely resumed.
- Job progression includes statuses like `"queued"`, `"running"`, `"done"`, `"failed"`, and `"cancelled"`.
- The queue processes jobs **sequentially**, only running one batch job at a time to control GPU resource contention.

### Key Data Structures

- `_queue: asyncio.Queue` — Holds job IDs awaiting processing.
- `_jobs: dict` — Maps each `job_id` to a status dictionary containing:
  - Job metadata (filename, languages, voice settings, progress, timestamps)
  - Status, error messages, attempts, retry flags, etc.
- `_processing_job_ids: set[str]` — Tracks job IDs currently running.

### Job Processing Worker Loop

A background worker coroutine `_worker` runs continuously:

- Awaits the next job ID from the queue.
- Skips cancelled jobs or jobs no longer present in `_jobs`.
- Marks the job as `"running"`, sets start timestamp.
- Invokes the batch processing pipeline via `_run_batch_pipeline(job_id, job)`.
- On success, marks the job `"done"` and records finish time.
- On exceptions, marks the job `"failed"` with detailed failure reasons.
- On cancellation, marks the job `"cancelled"`.
- Removes the job ID from the `_processing_job_ids` set.

The worker ensures exactly one job runs at any time, managing the lifecycle reliably.

---

## 2. Job Submission and Presets

Batch dubbing jobs are submitted via the `/batch/enqueue` API (not shown in detail here). Jobs include:

- The source video/audio file for dubbing.
- Target language list to generate multiple dubbed tracks.
- Voice profile or preset instruct strings.

The system has predefined **voice presets** for compatibility with Tauri batch picker clients, mapping taxonomy tokens to instruct strings, e.g.:

| Preset Name      | Instruct String                                 |
|------------------|------------------------------------------------|
| narrator         | "male, middle-aged, low pitch, british accent" |
| excited_child    | "child, high pitch"                              |
| anxious_whisper  | "young adult, whisper"                           |
| surprised_woman  | "female, young adult, high pitch"                |
| elderly_story    | "male, elderly, very low pitch"                  |
| sichuan          | "female, young adult, moderate pitch, 四川话"      |

Clients submit jobs with references to these tokens which the backend resolves into voice instructs.

---

## 3. Multi-Language Pipelines

### Per-Language Processing

Each batch job supports multiple target languages. VoiceStudio spawns **independent synthesis pipelines per language** within the job lifecycle.

- The dubbing pipeline ingests the source audio/video.
- Transcribes and translates if necessary.
- Produces dubbed audio tracks per target language.

Each language pipeline maintains its own segment timings, voice selection, and generation. This allows parallel or sequential processing internally while preserving isolated states per language.

### Job and Task Stores

Jobs and their tasks are recorded in persistent storage:

- The SQLite `jobs` table stores batch job metadata.
- A **task store** tracks finer-grained task progress within a job - e.g., preprocessing, segment synthesis, muxing.
- This enables progress tracking at multiple granularities for the UI and SSE streams.

---

## 4. Server-Sent Events (SSE) for Task Streaming and Cancellation

### SSE Task Streaming

Clients can subscribe to **live event streams** for task progress updates using Server-Sent Events on `/tasks/stream`.

- The server emits structured JSON progress events for each task stage.
- Events include progress percentages, status changes, and completion notices.
- A keepalive mechanism sends invisible SSE comments every 15 seconds to prevent stream disconnection due to network idleness.

This design enables smooth real-time UI updates without polling.

### Task Cancellation

Task cancellation is supported by flipping the job status to `"cancelled"`.

- The batch worker observes this and halts processing of cancelled jobs gracefully.
- Cancelled jobs trigger cleanup and mark the end time.
- Running jobs ignore cancellation requests at the coroutine level but check status flags between stages.

This approach avoids abrupt task abortion that could leave GPU or file system state inconsistent.

---

## 5. Job History Persistence and Recovery

Batch jobs preserve historical records in the SQLite database:

- Completed jobs remain queryable and browsable in the UI.
- Historical metadata includes job timestamps, final status, errors, progress summaries, and audio/video references.
- Job events are logged chronologically, enabling reconstruction of task event streams.
- On backend restart, only job metadata survives; the queue itself resets empty.

This supports retrospective audits, user access to finished renders, and failure analysis.

---

## 6. Code Entities and Implementation Details

The key implementation is concentrated in `backend/api/routers/batch.py` with support from relevant modules:

### Queue Initialization and Worker

```python
_queue: asyncio.Queue = None       # Lazily initialised
_worker_task: asyncio.Task = None  # Background consumer
_processing_job_ids: set[str] = set()
_jobs: dict = {}                   # job_id → status dict

def _ensure_queue():
    global _queue, _worker_task
    if _queue is None:
        _queue = asyncio.Queue()
        _worker_task = asyncio.ensure_future(_worker())

async def _worker():
    while True:
        job_id = await _queue.get()
        job = _jobs.get(job_id)
        if not job or job["status"] == "cancelled":
            _queue.task_done()
            continue
        job["status"] = "running"
        job["started_at"] = time.time()
        _processing_job_ids.add(job_id)
        try:
            await _run_batch_pipeline(job_id, job)
            if job["status"] != "cancelled":
                job["status"] = "done"
                job["finished_at"] = time.time()
        except asyncio.CancelledError:
            job["status"] = "cancelled"
            job["finished_at"] = time.time()
            raise
        except Exception as e:
            job["status"] = "failed"
            failed = failure.build_failure(e, stage="batch", include_diagnostic=False)
            job["error"] = failed["reason"]
            job["docs_topic"] = failed["docs_topic"] or None
            job["finished_at"] = time.time()
        finally:
            _processing_job_ids.discard(job_id)
            if job["status"] == "cancelled":
                job["retry_ready"] = True
            _queue.task_done()
```

### Job Progress Updates

```python
def _set_progress(job, stage, percent=0, **extra):
    job["progress"] = {"stage": stage, "percent": percent, **extra}
```

### Resolution of Execution Context for Batch Jobs

Batch synthesis engine selection resolves local or remote GPU workers transparently:

```python
async def _resolve_batch_execution(voice: dict):
    engine_id = active_backend_id()
    decision = gpu_gateway.decide("batch")
    if decision.remote:
        await gpu_gateway.preflight(engine_id, decision, operation=_REMOTE_BATCH_OPERATION)
        return engine_id, decision, None  # Remote worker, no local backend
    backend = await resolve_generation_backend(
        require_cloning=voice["requires_cloning"],
        cloning_purpose="this batch job's pinned voice",
    )
    return engine_id, decision, backend
```

---

## 7. Data Flow Diagram: Batch Queue Worker and Job Store

```mermaid
flowchart TB
  Client["Client / UI"]
  BatchAPI["POST /batch/enqueue"]
  Queue["In-Memory Asyncio Queue\n(asyncio.Queue)"]
  Worker["Batch Worker Task\n(asyncio.Task _worker)"]
  JobsDict["Job Store\n_dict[str, dict]_ in Memory"]
  SQLiteDB["SQLite Jobs Table\n(persistent history)"]
  Pipeline["Dubbing Pipeline\n(ingest → transcribe → translate → generate)"]
  SSEStream["SSE Task Stream\n/progress updates"]
  Cancellation["Cancellation Flag\n(set in job dict)"]
  
  Client --> BatchAPI
  BatchAPI -->|Add Job ID| Queue
  Queue --> Worker
  Worker --> JobsDict
  Worker --> Pipeline
  Pipeline --> JobsDict
  JobStatus["Job status update\n(queued, running, done, failed, cancelled)"]
  Worker --> JobStatus
  JobStatus --> JobsDict
  JobsDict --> SQLiteDB
  Worker --> SSEStream
  Client --> SSEStream
  Client -->|Cancel Job| Cancellation
  Cancellation --> Worker
```

This diagram connects the natural language concepts of "batch queue," "job processing," "task streaming," and "cancellation" to their code entity counterparts like the in-memory `_queue`, `_worker` coroutine, `_jobs` dictionary, and persistent SQLite job store.

---

## 8. Multi-Language Pipelines and Job/Task Model Mapping

```mermaid
flowchart LR
  BatchJob["BatchJob"]
  LangPipeline["Per-Language Pipeline"]
  SegmentTasks["Segment Tasks\n(task store entries)"]
  SSEEvents["SSE Event Stream\n(task progress)"]
  JobStatusDB["SQLite Jobs Table\n(persisted job states)"]

  BatchJob -->|spawns| LangPipeline
  LangPipeline -->|manages| SegmentTasks
  SegmentTasks -->|updates| SSEEvents
  SSEEvents -->|streamed to| Client
  SegmentTasks -->|progress & errors| JobStatusDB
  BatchJob -->|job metadata| JobStatusDB
```

This diagram links the voice synthesis and dubbing natural language domain concepts like "languages" and "tasks" to the storage and streaming mechanisms in code.

---

## 9. Job History Persistence Example

The system uses a standard SQLite schema (in `core.job_store`) for job tables and event logs:

- `jobs` table stores job metadata with columns like `id`, `type`, `status`, `created_at`, `finished_at`, etc.
- `job_events` logs task progress events ordered by timestamp, allowing event replay and reconstruction.
- The `/longform/jobs` route implementation utilises this persistent store to list finished jobs with summaries (see `backend/api/routers/longform_jobs.py`).

Job deletion is possible only for finished jobs, ensuring integrity.

---

## Summary

VoiceStudio's batch dubbing queue coordinates efficient sequential processing of large dubbing jobs submitted remotely or via batch clients, while supporting multiple target languages with isolated pipelines. The system employs an in-memory asyncio queue and worker loop for resource-controlled processing, persistent job/task records in SQLite for durability, SSE streams for real-time progress feedback, and structured cancellation semantics.

This architecture allows balancing interactive user workflows with scalable batch workloads, maintaining robust job history and fine-grained task visibility.

---

### Sources

- `backend/api/routers/batch.py:1-178`  
- `backend/core/job_store.py` (referenced)  
- `backend/api/routers/longform_jobs.py:1-170`  
- Tests and examples: `tests/test_longform_jobs.py:1-183`  
- `backend/api/routers/dub_generate.py:1-156` (context for generation pipelines)  
- `backend/api/routers/tts_stream.py:1-170` (streaming considerations)

---

# Page: Audiobook & Long-Form Synthesis

# Audiobook & Long-Form Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/audiobook.py](backend/api/routers/audiobook.py)
- [backend/services/longform_import.py](backend/services/longform_import.py)
- [backend/services/longform_render.py](backend/services/longform_render.py)
- [backend/services/text_upload.py](backend/services/text_upload.py)
- [backend/tests/test_longform_import_epub_matter.py](backend/tests/test_longform_import_epub_matter.py)
- [backend/tests/test_longform_import_parse_failure.py](backend/tests/test_longform_import_parse_failure.py)
- [docs/electron-longform.md](docs/electron-longform.md)
- [tests/test_audiobook_preview.py](tests/test_audiobook_preview.py)
- [tests/test_cache_metadata_regression.py](tests/test_cache_metadata_regression.py)
- [tests/test_epub_member_uris.py](tests/test_epub_member_uris.py)
- [tests/test_longform_import.py](tests/test_longform_import.py)
- [tests/test_longform_limits.py](tests/test_longform_limits.py)
- [tests/test_longform_render.py](tests/test_longform_render.py)
- [tests/test_longform_segment_cache.py](tests/test_longform_segment_cache.py)
- [tests/test_resume_handoff_regression.py](tests/test_resume_handoff_regression.py)
- [tests/test_text_upload_encoding.py](tests/test_text_upload_encoding.py)

</details>



The Audiobook Editor in VoiceStudio enables the production of professional, chapterized audiobooks from extensive manuscripts. It leverages a robust backend pipeline shared with the Stories editor to handle document import, cast mapping, caching, durable resume, and final export, including a native M4B format with embedded chapter metadata.

---

### System Architecture Overview

The long-form synthesis system integrates the Audiobook and Stories editors into a unified architecture where manuscript input is parsed, synthesized by voice profiles, cached at segment and chapter levels, and finally assembled into a distributable audiobook file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Manuscript["Manuscript (EPUB/PDF/TXT)"]
        CastMap["Cast Map [voice:NAME]"]
    end

    subgraph "Code Entity Space"
        ImportEndpoint["audiobook_import (backend/api/routers/audiobook.py)"]
        Parser["parse_audiobook_script (backend/services/audiobook.py)"]
        Synthesis["synthesize_chapter (backend/services/audiobook.py)"]
        SegmentCache["SegmentCache (backend/services/longform_render.py)"]
        RenderCmd["build_render_cmd (backend/services/longform_render.py)"]
        FFMpeg["FFmpeg Muxer"]
    end

    Manuscript --> ImportEndpoint
    ImportEndpoint --> Parser
    Parser --> Synthesis
    CastMap --> Synthesis
    Synthesis --> SegmentCache
    SegmentCache --> RenderCmd
    RenderCmd --> FFMpeg
    FFMpeg --> AudiobookFile["Final M4B/MP3"]
```

This diagram shows the flow from natural language inputs (manuscripts and cast mapping) into the backend entities responsible for import, parsing, synthesis, caching, rendering, and final muxing.

**Sources:** [backend/api/routers/audiobook.py:157-160](), [backend/services/audiobook.py:3-21](), [backend/services/longform_render.py:1-31](), [docs/electron-longform.md:1-36]()

---

### Script Parsing & Import

Long-form synthesis begins with converting diverse manuscript inputs into a chaptered script that the pipeline can consume:

- **Supported Formats:** The system ingests EPUB, PDF, plain text, and Markdown files.
- **Chapterization:** For plain text, `chapterize_plaintext` scans lines for chapter-like headings (e.g., "Chapter 1", "Prologue") to structure the text with Markdown H1 headings.
- **EPUB Parsing:** The `epub_to_chapter_script` method processes EPUB archives by reading spine order and navigation, applying front/back matter filtering, and extracting text while skipping non-narrative content like page numbers or dedications.
- **Encoding:** Uploaded files automatically decode common encodings including UTF-8 BOM, UTF-16 LE/BE, UTF-32, and Windows-1252 via shared `text_upload` utilities.
- **Voice Casting:** Inline script tags such as `[voice:NAME]` connect textual character names to user-selected voice profiles through a `voice_map`.

This parsing ensures a clean, chapter-delimited script suitable for synthesis.

For comprehensive parsing and upload details, see **[Script Parsing & Import](#5.1)**.

**Sources:** [backend/services/longform_import.py:4-125](), [backend/api/routers/audiobook.py:157-183](), [backend/services/audiobook.py:44-52](), [tests/test_longform_import.py:50-140](), [docs/electron-longform.md:9-33]()

---

### Rendering & Caching

The rendering system applies a multi-tiered cache and durable resume mechanism optimized for large-scale audiobook projects:

| Cache Layer  | Purpose                                    | Approximate Unit            |
|--------------|--------------------------------------------|----------------------------|
| **Chapter Cache** | Keyed by content hash of all spans in a chapter and voice signatures to skip full chapter re-renders | Whole chapters (WAV files) |
| **Segment Cache** | Content-addressed, per spoken span (sentence/phrase), enabling fine-grained incremental synthesis | Individual spoken segments  |

- **Caching:** `chapter_cache_key` generates SHA-1 content hashes that consider all text spans, voice parameters, and synthesis engine metadata to guarantee cache correctness.
- **Durable Resume:** Each synthesis job writes a `resume.json` manifest capturing the plan and parameters. If rendering is interrupted, resumption uses cached chapters and segments to continue where left off without re-processing.
- **Expressive Control:** Through the `ExpressiveOptions` model, users can customize synthesis parameters globally (e.g., sampling steps, emotion vectors, seed controls) and control seamless audio joins with configurable silent gaps and trimming.
- **Cache Pruning:** An LRU pruning system limits the combined size of cached WAVs to prevent unbounded storage growth, evicting oldest unused files when exceeding configured thresholds.

This layer ensures efficient, resilient audio generation that can scale to lengthy novels.

For in-depth cache structures and rendering mechanics, see **[Rendering, Caching & Export](#5.2)**.

**Sources:** [backend/services/longform_render.py:115-150](), [backend/api/routers/audiobook.py:14-20](), [backend/services/audiobook.py:69-100](), [docs/electron-longform.md:17-31]()

---

### Durable Resume Handling

The system provides robust crash-resume support:

- Jobs write durable manifests (`resume.json`) with the synthesis plan and state.
- Interruptions during HTTP streaming or server crashes do not lose progress.
- Resumption streams from the manifest, leveraging cached chapters to accelerate completion without needing the original manuscript again.
- The cache design is content-addressed, so unchanged segments or chapters never re-synthesize.
- The backend streams synthesized progress as Server-Sent Events, allowing frontend displays of render progress and stopping.

This design provides reliability for large projects that may run over long durations.

**Sources:** [backend/api/routers/audiobook.py:14-20](), [tests/test_resume_handoff_regression.py:1-155]()

---

### Post-Processing & Export

After synthesis, the pipeline assembles the final audiobook container with metadata and mastering:

```mermaid
graph LR
    subgraph "Processing Stages"
        Synth["synthesize_chapter"]
        Loudnorm["Loudness Normalization"]
        FFMETADATA["FFMETADATA1 Chapter Markers"]
        Muxing["M4B/MP3 Muxing"]
    end

    subgraph "Code Entities"
        Synth --- synth["synthesize_chapter (backend/services/audiobook.py)"]
        Loudnorm --- loud["LOUDNESS_PRESETS (backend/services/longform_render.py)"]
        FFMETADATA --- meta["build_ffmetadata (backend/services/longform_render.py)"]
        Muxing --- mux["build_render_cmd (backend/services/longform_render.py)"]
    end
```

- **Loudness Mastering:** Supports ACX (-19 LUFS integrated loudness) and Podcast (-16 LUFS) presets applying FFmpeg loudnorm filters.
- **Metadata Generation:** The `build_ffmetadata` function generates a compliant metadata file embedding chapters, as well as global audiobook tags (title, author, narrator, year, genre, description).
- **Muxing:** Final audio chapters (WAVs) are concatenated and muxed into a single M4B or MP3 with embedded chapters and optional cover art using the FFmpeg command built by `build_render_cmd`.
- **Cue Sheet Export:** A text file with timestamps and chapter titles (`HH:MM:SS<TAB>Title`) is also generated for podcast show notes or non-chapter supporting players.

The pipeline’s separation of synthesis from export enables flexible re-renders, previews, and use of external audio tools.

For a detailed exploration of export, caching, and rendering command arguments, see **[Rendering, Caching & Export](#5.2)**.

**Sources:** [backend/services/longform_render.py:3-45, 115-186](), [backend/api/routers/audiobook.py:15-17](), [docs/electron-longform.md:13-15]()

---

### Editor Features & UI Integration (High-Level)

- The Audiobook editor supports import from various sources, voice cast mapping, expressive overrides, and chapter navigation.
- Draft state persists across sessions using browser storage or Electron IndexedDB.
- The Stories editor, a sibling interface, allows multi-character, per-line voice overrides with shared caching and rendering infrastructure.
- Playback uses Vidstack with chapter-aware seeking and does not require loading entire book audio at once.
- Export dialog supports saving locally with embedded chapters and metadata.
- The frontend exposes controls for speed, emotion, seamless joins, and cast management.

For frontend integration and user workflow details, see `docs/electron-longform.md` and child page references below.

---

### Child Pages for Detailed Study

- **[Script Parsing & Import](#5.1):** Detailed mechanics of EPUB spine navigation, markup filtering, PDF extraction, text encoding detection, chapterizing, and API endpoints `/audiobook/import` and `/plan`.
- **[Rendering, Caching & Export](#5.2):** In-depth coverage of chapter and segment cache-key derivation, LRU pruning algorithms, durable resume manifest structure, loudness normalization application, ffmetadata format and generation, cue sheet creation, and ffmpeg command construction for M4B and MP3 containers.

---

This page provides the high-level context and relationships for VoiceStudio's audiobook and long-form text synthesis workflows. For implementation specifics and code-level understanding, follow the links to the child pages.

---

# Links

- [Script Parsing & Import](#5.1)
- [Rendering, Caching & Export](#5.2)

---

**Sources:**
- [backend/api/routers/audiobook.py:1-149]  
- [backend/services/audiobook.py:1-100]  
- [backend/services/longform_import.py:1-125]  
- [backend/services/longform_render.py:1-186]  
- [docs/electron-longform.md:1-36]  
- [tests/test_longform_import.py:60-140]  
- [tests/test_resume_handoff_regression.py:1-155]()

---

# Page: Script Parsing & Import

# Script Parsing & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/audiobook.py](backend/api/routers/audiobook.py)
- [backend/services/audiobook.py](backend/services/audiobook.py)
- [backend/services/chunked_tts.py](backend/services/chunked_tts.py)
- [backend/services/longform_import.py](backend/services/longform_import.py)
- [backend/services/longform_parser.py](backend/services/longform_parser.py)
- [backend/services/longform_render.py](backend/services/longform_render.py)
- [backend/services/ssml_lite.py](backend/services/ssml_lite.py)
- [backend/services/text_upload.py](backend/services/text_upload.py)
- [backend/tests/test_longform_import_epub_matter.py](backend/tests/test_longform_import_epub_matter.py)
- [backend/tests/test_longform_import_parse_failure.py](backend/tests/test_longform_import_parse_failure.py)
- [docs/electron-longform.md](docs/electron-longform.md)
- [tests/fixtures/longform_parser_cases.json](tests/fixtures/longform_parser_cases.json)
- [tests/test_audiobook.py](tests/test_audiobook.py)
- [tests/test_audiobook_preview.py](tests/test_audiobook_preview.py)
- [tests/test_cache_metadata_regression.py](tests/test_cache_metadata_regression.py)
- [tests/test_chunked_tts.py](tests/test_chunked_tts.py)
- [tests/test_chunked_tts_dense_script.py](tests/test_chunked_tts_dense_script.py)
- [tests/test_chunked_tts_join_is_linear.py](tests/test_chunked_tts_join_is_linear.py)
- [tests/test_dropped_chunk_is_not_silent.py](tests/test_dropped_chunk_is_not_silent.py)
- [tests/test_epub_member_uris.py](tests/test_epub_member_uris.py)
- [tests/test_longform_import.py](tests/test_longform_import.py)
- [tests/test_longform_limits.py](tests/test_longform_limits.py)
- [tests/test_longform_parser.py](tests/test_longform_parser.py)
- [tests/test_longform_render.py](tests/test_longform_render.py)
- [tests/test_longform_segment_cache.py](tests/test_longform_segment_cache.py)
- [tests/test_no_unspeakable_chunks_1330.py](tests/test_no_unspeakable_chunks_1330.py)
- [tests/test_resume_handoff_regression.py](tests/test_resume_handoff_regression.py)
- [tests/test_ssml_lite.py](tests/test_ssml_lite.py)
- [tests/test_text_upload_encoding.py](tests/test_text_upload_encoding.py)

</details>



This section covers the detailed workings of the script parsing and import system within VoiceStudio's audiobook and longform synthesis subsystem. It focuses on the transformation pipeline from raw uploaded text or documents (plain text, EPUB, PDF) into a structured internal plan representation (the `AudiobookPlan`), handling of encoding, chapterization via spine/TOC navigation for EPUBs, PDF text extraction, and filtering of extraneous matter. It also explains the expressive overrides model, cast map voice tokenization, and relevant API routes for importing and planning audiobooks.

---

## Purpose and Scope

- Convert raw uploaded text/audio manuscripts, EPUBs, and PDFs reliably into a normalized Markdown with chapter headings and inline voice/pause tags.
- Parse normalized text into the backend `AudiobookPlan` data model representing chapters and spans with voice assignments, pauses, and expressive parameters.
- Provide a pure, dependency-minimal EPUB spine and navigation walking parser with filtering of publication front/back matter.
- Extract and decode PDF text to integrate with the existing chapterization pipeline.
- Offer a robust text upload decoding flow that respects BOMs and encoding declarations.
- Compose expressive synthesis overrides (sampling, emotion, join gaps, and cache variance).
- Serve multiple REST API endpoints to upload/import, plan, and generate audiobooks incrementally or durably.

---

## Data Model & Core Classes

The internal representation revolves around the `AudiobookPlan` which contains multiple `AudiobookChapter`s, each including multiple `AudiobookSpan`s.

| Entity                | Role                                                                                | Key Properties                                      |
|-----------------------|-------------------------------------------------------------------------------------|----------------------------------------------------|
| **AudiobookPlan**     | Top-level container representing a full audiobook.                                 | `chapters`, `chapter_count`, `char_count`          |
| **AudiobookChapter**  | Logical division into chapters, identified by Markdown H1 headings or heuristics.  | `title`, `spans`, `char_count`                      |
| **AudiobookSpan**     | Smallest unit of narration with voice, text, pause, and optional speed.            | `text`, `voice_id`, `pause_ms_after`, `speed`      |
| **ExpressiveOptions** | User-controllable overrides affecting TTS generation quality and style.            | Sampling params, emotion vector/text/alpha, joins  |

The cast map translates user-visible voice tokens (`[voice:NAME]`) in the text to backend-recognized voice profile IDs, preserving voice assignment across the pipeline.

### Sources:
- [backend/services/audiobook.py:27-140]()
- [backend/api/routers/audiobook.py:91-149]()

---

## Import Pipeline

### 1. Text Upload Encoding and Decoding

- All uploaded text (plain text, EPUB, PDF-extracted) is decoded via `decode_text_upload` from `services.text_upload`, which detects BOMs and common legacy encodings.
- EPUB entries additionally are decoded with XML/HTML meta-charset declarations honored, falling back safely to UTF-8 or Windows-1252-like heuristics.
- Multi-encoding guards prevent silent data loss while decoding non-UTF8 EPUB documents [backend/services/longform_import.py:40-101]().
  
### 2. EPUB Ingestion and Spine/Navigation Walking

- Uses **only Python standard libraries** (zipfile, ElementTree, HTMLParser) to parse the EPUB archive and extract text per spine order.
- Reads `META-INF/container.xml` → OPF manifest → spine itemrefs to establish narrative order.
- Parses the navigation documents (e.g., TOC XHTML, NCX) to extract chapter titles.
- The `_TextExtractor` HTMLParser subclass strips out print furniture (`<script>`, `<style>`, `<head>`) and special print page counts marked with `epub:type="pagebreak"` to exclude print layout artifacts from narration.
- Frontmatter and backmatter sections are filtered out per EPUB semantics to avoid rendering publisher/metadata pages.
- Finally, it aggregates the text from each item in spine order, titling chapters from the navigation TOC or fallback XHTML `<h1>` or `<title>` tags [backend/services/longform_import.py:1-183]() and [backend/tests/test_longform_import_epub_matter.py:1-144]().

### 3. PDF Text Extraction

- PDF documents are parsed to extract text content from streams with basic text layer heuristics.
- Extracted text is passed to the same chapterization flow as plaintext [backend/api/routers/audiobook.py:160-170]().

### 4. Plaintext Chapterization

- `chapterize_plaintext(text)` inserts Markdown H1 `#` headings ahead of standalone lines that begin with typical chapter keywords (`Chapter`, `Prologue`, `Part`, etc.).
- Preserves existing user-supplied Markdown H1 headings intact.
- Guarantees output that the audiobook parser expects to identify chapters [backend/services/longform_import.py:104-125]().

```mermaid
title EPUB Spine & Navigation to Chapter Script Flow

graph TD
  U["User upload (.epub/.pdf/.txt)"] -->|POST /audiobook/import| API["audiobook_import (router)"]
  API --> Decide["File type check"]
  Decide -->|.epub| EPUB_P["epub_to_chapter_script()"]
  Decide -->|.pdf| PDF_P["pdf_to_chapter_script()"]
  Decide -->|text/plain| PL_TXT["chapterize_plaintext()"]

  EPUB_P -->|Spine order| Spine["Parse spine & manifest"]
  EPUB_P -->|TOC title override| Nav["Parse navigation XHTML/NCX"]

  Nav & Spine --> TextExtract["HTML text extraction filter (_TextExtractor)"]
  TextExtract --> Filter["Front/back matter filter"]
  Filter --> ChapterScriptOut["Normalized chapter-delimited Markdown script"]

  PDF_P --> ChapterScriptOut
  PL_TXT --> ChapterScriptOut
```

### Sources:
- [backend/services/longform_import.py:1-183]()
- [backend/tests/test_longform_import_epub_matter.py:1-144]()
- [backend/api/routers/audiobook.py:157-170]()

---

## Script Parsing: `parse_audiobook_script`

- Parses the normalized Markdown script with `# H1` chapter headings.
- Splits script into chapters; each chapter into spans.
- Inline special tokens:
  - `[voice:NAME]` switches narrator voice mid-chapter.
  - `[pause <duration>]` markers insert inter-span silence, delegated to a shared pause parser.
- Result is an `AudiobookPlan` with structured, voice-tagged text spans ready for synthesis [backend/services/audiobook.py:1-90]().

---

## Cast Map and Voice Tokens

- The frontend exposes voice tokens as user-friendly strings, mapping them to internal voice profile IDs, persisted with each project.
- Cast management ensures renderer and backend remain aligned on voice assignments.
- The backend's `/audiobook/import` and `/audiobook/plan` endpoints consume voice maps to resolve tokens during parse [frontend/src/api/audiobook.ts:45-56]() (not shown in files above but explained in comments).
  
---

## Expressive Overrides Model

The `ExpressiveOptions` dataclass enables tuning of the synthesis process per longform project:

- Sampling parameters: `num_step`, `guidance_scale`, `position_temperature`, `class_temperature`, `postprocess_output`.
- Deterministic `seed` for reproducible renders, with per-span seed variance controlled by `vary_repeats`.
- IndexTTS2-specific emotion controls: `emo_vector` (8 floats), `emo_text`, `emo_alpha`.
- Seamless join parameters to control silence gaps between lines and paragraphs: `line_gap_ms`, `paragraph_gap_ms`, and a trimming toggle `trim_edges` [backend/services/audiobook.py:68-140]() and [backend/api/routers/audiobook.py:91-149]().
- These options are included in cache keys to ensure audio re-generation on changes.

### Expressive Options Conversion

The API router lowers user input into the internal `ExpressiveOptions` model.

```python
def _expressive_opts(req: ExpressiveMixin) -> ExpressiveOptions:
    return ExpressiveOptions(
        num_step=req.num_step,
        guidance_scale=req.guidance_scale,
        position_temperature=req.position_temperature,
        class_temperature=req.class_temperature,
        postprocess_output=req.postprocess_output,
        seed=req.seed,
        emo_vector=tuple(req.emo_vector) if req.emo_vector else None,
        emo_text=(req.emo_text or None),
        emo_alpha=req.emo_alpha,
        vary_repeats=bool(req.vary_repeats),
        line_gap_ms=int(req.line_gap_ms),
        paragraph_gap_ms=int(req.paragraph_gap_ms),
        trim_edges=bool(req.trim_edges),
    )
```

---

## API Endpoints

| Endpoint             | Method | Description                                                  |
|----------------------|--------|--------------------------------------------------------------|
| `/audiobook/import`  | POST   | Accepts a file upload of `.txt`, `.epub`, or `.pdf`. Returns the normalized, chapterized script and chapter count. |
| `/audiobook/plan`    | POST   | Accepts raw script text (with optional default voice). Parses into the `AudiobookPlan` model JSON representing all chapters and spans. |
| `/audiobook`         | POST   | Starts the streaming synthesis job: renders each chapter's spans and muxes into a chapterized m4b audio output. |
| `/audiobook/jobs`    | GET    | Lists ongoing and historic audiobook render jobs.            |
| `/audiobook/resume/{job_id}` | POST | Resumes an interrupted render using its durable manifest and cached segment WAVs. |

Durable resume support persists plan manifests and partially rendered chapter caches on disk, enabling recovery even after server restarts [backend/api/routers/audiobook.py:1-160]().

---

## System Overview Diagram

This diagram ties the natural language space of audiobook creation and file import to the concrete internal code entities.

```mermaid
title Natural Language to Code Entity Mapping: Script Import and Parsing

graph TD
  UserDoc["User Document Upload (.epub/.pdf/.txt)"]
  API["FastAPI /audiobook/import & /audiobook/plan"]
  ImportSrv["longform_import.py"]
  EbookParser["epub_to_chapter_script()"]
  PdfParser["pdf_to_chapter_script()"]
  TxtChap["chapterize_plaintext()"]
  ScriptParser["parse_audiobook_script()"]
  AudiobookPlan["AudiobookPlan Model"]
  ExpressOpts["ExpressiveOptions"]
  CastMap["Voice Cast Map / [voice:NAME] → profile_id"]

  UserDoc --> API
  API --> ImportSrv
  ImportSrv --> EbookParser
  ImportSrv --> PdfParser
  ImportSrv --> TxtChap
  EbookParser --> ScriptParser
  PdfParser --> ScriptParser
  TxtChap --> ScriptParser
  ScriptParser --> AudiobookPlan
  API --> ExpressOpts
  API --> CastMap
  AudiobookPlan --> CastMap
  AudiobookPlan --> ExpressOpts
```

---

## Detailed Data Flow Summary

```mermaid
flowchart LR
  subgraph Ingestion
    FileUpload["File Upload (Multipart/Form Data)"]
    DetermineType["Determine File Type (.epub/.pdf/.txt)"]
  end

  subgraph ImportPipeline
    EPUBparse["epub_to_chapter_script()"]
    PDFparse["pdf_to_chapter_script()"]
    TXTchapterize["chapterize_plaintext()"]
    NormalizeText["Normalized Markdown Script"]
  end

  subgraph Parsing
    PlanParse["parse_audiobook_script(text)"]
    Plan["AudiobookPlan"]
  end

  subgraph PlaybackPreparation
    CastMapCreate["Cast Map Creation (UI/frontend)"]
    ExpressOverrides["ExpressiveOptions Overrides"]
  end

  FileUpload --> DetermineType
  DetermineType --> EPUBparse
  DetermineType --> PDFparse
  DetermineType --> TXTchapterize
  EPUBparse & PDFparse & TXTchapterize --> NormalizeText
  NormalizeText --> PlanParse
  PlanParse --> Plan

  CastMapCreate --> Plan
  ExpressOverrides --> Plan
```

---

## Summary

This subsystem ensures that raw script inputs from various common publishing formats are transformed into a rich internal representation that retains multi-voice casting, expressive controls, and structured chapters. It leverages careful text encoding handling, standard-library EPUB spine and TOC parsing with matter filtering, PDF extraction with fallback, and robust Markdown chapterization heuristics. The parsed plan feeds directly into the synthesis pipeline and downstream rendering/export systems.

---

### Sources:

- [backend/services/longform_import.py:1-183]()
- [backend/services/audiobook.py:1-140]()
- [backend/api/routers/audiobook.py:1-160]()
- [backend/services/chunked_tts.py:1-168]()
- [backend/tests/test_longform_import_epub_matter.py:1-144]()
- [tests/test_longform_import.py:1-176]()
- [tests/test_audiobook.py:1-176]()

---

# Page: Rendering, Caching & Export

# Rendering, Caching & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/audiobook.py](backend/api/routers/audiobook.py)
- [backend/api/routers/longform_jobs.py](backend/api/routers/longform_jobs.py)
- [backend/core/job_store.py](backend/core/job_store.py)
- [backend/services/longform_import.py](backend/services/longform_import.py)
- [backend/services/longform_render.py](backend/services/longform_render.py)
- [backend/services/loudness.py](backend/services/loudness.py)
- [backend/services/text_upload.py](backend/services/text_upload.py)
- [backend/tests/test_longform_import_epub_matter.py](backend/tests/test_longform_import_epub_matter.py)
- [backend/tests/test_longform_import_parse_failure.py](backend/tests/test_longform_import_parse_failure.py)
- [docs/electron-longform.md](docs/electron-longform.md)
- [docs/specs/longform/34-runtime-verify.md](docs/specs/longform/34-runtime-verify.md)
- [electron/src/renderer/src/features/projects/render-details.test.tsx](electron/src/renderer/src/features/projects/render-details.test.tsx)
- [electron/src/renderer/src/features/projects/render-details.tsx](electron/src/renderer/src/features/projects/render-details.tsx)
- [tests/test_audiobook_preview.py](tests/test_audiobook_preview.py)
- [tests/test_cache_metadata_regression.py](tests/test_cache_metadata_regression.py)
- [tests/test_epub_member_uris.py](tests/test_epub_member_uris.py)
- [tests/test_library_filter_regression.py](tests/test_library_filter_regression.py)
- [tests/test_longform_e2e.py](tests/test_longform_e2e.py)
- [tests/test_longform_import.py](tests/test_longform_import.py)
- [tests/test_longform_jobs.py](tests/test_longform_jobs.py)
- [tests/test_longform_limits.py](tests/test_longform_limits.py)
- [tests/test_longform_render.py](tests/test_longform_render.py)
- [tests/test_longform_segment_cache.py](tests/test_longform_segment_cache.py)
- [tests/test_loudness.py](tests/test_loudness.py)
- [tests/test_resume_handoff_regression.py](tests/test_resume_handoff_regression.py)
- [tests/test_text_upload_encoding.py](tests/test_text_upload_encoding.py)

</details>



This section provides an in-depth technical overview of the long-form synthesis pipeline in VoiceStudio, focusing on rendering, caching, and export of chapterized audiobook and story audio. It details the dual-layer cache architecture for efficient re-rendering, durable resume manifest support for long jobs, loudness normalization strategies, ffmetadata chapter markers, cue sheet generation, muxing to M4B or MP3, and backend API routes plus frontend render details UI.

---

## Overview of Long-Form Synthesis Pipeline

VoiceStudio's longform rendering architecture converges the two editors—Stories and Audiobooks—into the same backend `longform_render` service, which produces chapter-marked audio files. The core design is engine-agnostic and modular, promoting reuse and uniform output handling.

The pipeline stages are:

- Parsing a chapter-delimited script (Markdown with `# Heading` and inline voice/pause tags)
- Synthesizing individual spoken spans into WAV segments with segment-level caching
- Stitching segments into chapter WAVs with chapter-level caching for durable resume
- Applying optional loudness normalization filters
- Metadata chapter markers and global tags generation for muxing
- Final muxing to M4B or MP3 container with optional cover art
- Caching management with LRU pruning to control disk space

### Data Flow: From Script to Chapterized Audio Output

```mermaid
graph TD
  subgraph "Natural Language Space"
    Script["Markdown Script (# Heading + voice tags)"]
    Lexicon["Pronunciation Overrides"]
  end

  subgraph "Code Entity Space (backend/services/)"
    Parser["audiobook.parse_audiobook_script()"]
    Synthesize["audiobook.synthesize_chapter()"]
    ChunkedTTS["chunked_tts"]
    SegmentCache["SegmentCache & segment_cache_key()"]
    ChapterCache["chapter_cache_key()"]
    Loudnorm["build_loudnorm_filter()"]
    Metadata["build_ffmetadata()"]
    CmdBuilder["build_render_cmd()"]
  end

  Script --> Parser
  Parser --> Plan["AudiobookPlan (Chapters & Spans)"]
  Lexicon --> Synthesize
  Plan --> Synthesize
  Synthesize --> ChunkedTTS
  ChunkedTTS --> SegmentCache
  SegmentCache --> ChapterCache
  ChapterCache --> Loudnorm
  Loudnorm --> Metadata
  Metadata --> CmdBuilder
  CmdBuilder --> FinalFile["Final muxed file (.m4b / .mp3)"]
```

**Sources:**  
[backend/services/audiobook.py:1-21](), [backend/services/longform_render.py:1-31](), [backend/api/routers/audiobook.py:7-12]()  

---

## Dual-Layer Caching Architecture

VoiceStudio implements a two-tier caching strategy to optimize synthesis time, support durable resume after interruption, and minimize recomputation during manuscript edits or expressiveness changes.

### 1. Chapter Cache (High-Level)

- **Key:** A SHA-1 hash calculated deterministically from the chapter's spoken spans, including voice assignments, text, pause durations, speed, engine ID, sample rate, and voice signatures.
- **Purpose:** If a chapter has not changed, the entire chapter WAV is reused from cache, avoiding redundant synthesis.
- **Implementation:** `chapter_cache_key(spans, sample_rate, engine_id, voice_sig)` builds a JSON string of all data and computes a short SHA-1 prefix [backend/services/longform_render.py:118-148]().

### 2. Segment Cache (Fine-Grained)

- **Key:** Each sentence or span's audio cache key is computed similarly on textual content, voice ID, engine ID, sample rate, and an optional nonce for repeat variance.
- **Usage:** When synthesizing a chapter, individual segments are fetched from the segment cache if unchanged, letting the renderer re-synthesize only altered sentences.
- **Nonce for Vary Repeats:** An optional nonce is included in the segment cache key to ensure repeated lines with the same text but requested as distinct takes are not collapsed, supporting cache opt-out scenarios [backend/services/longform_render.py:151-171]().

### Cache Pruning

- The entire cache is monitored and pruned by an LRU mechanism based on modification time, obeying a configurable size limit (default 2 GB).
- Oldest cached WAV files are deleted first to free space [backend/services/longform_render.py:72-113]().

---

## Durable Resume & Manifest Support

Long-form synthesis jobs can take significant time to complete. To accommodate interruptions (server crashes, network disconnects, or frontend tab closes), the backend persists a durable manifest file named `resume.json` per job.

- The manifest records the entire planned structure, voice map, parameters, and partial progress [backend/api/routers/audiobook.py:14-19]().
- The manifest allows seamless resumption of in-progress renders by reusing cached chapters and segments.
- On completing a render or cancel, manifests are carefully flushed to disk with atomic replacement and fsync to ensure durability even on abrupt shutdowns [backend/tests/test_resume_handoff_regression.py:1-150]().
- Expressive options such as sampling steps, temperatures, emotion vectors, and repeat variation are included in the manifest, invalidating caches on changes [backend/api/routers/audiobook.py:91-148]().

---

## Loudness Normalization

To ensure finished audiobooks comply with platform loudness requirements, VoiceStudio integrates optional FFmpeg loudnorm filters:

- ACX preset: Integrated loudness target ~-19 LUFS, True Peak ceiling -3 dB
- Podcast preset: Target -16 LUFS, True Peak -1.5 dB

These presets are selectable by name and generate corresponding FFmpeg filter strings that can be appended during final muxing. The filtering logic supports case-insensitive names and disables normalization by default [backend/services/longform_render.py:48-64]().

---

## FFmpeg Metadata & Chapter Markers

The final mux includes embedded metadata to mark chapters, global book info, and cover art:

- `build_ffmetadata(chapters, global_meta)` produces an FFMETADATA1 format string.  
- Global metadata maps internal audiobook fields (`author`, `narrator`) to FFmpeg tags (`artist`, `composer`), preserving deterministic tag order for repeatable output [backend/services/longform_render.py:56-69]().
- Chapters embed chapter start/end times and titles with millisecond precision, crucial for accurate audiobook navigation [backend/services/longform_render.py:71-78]().

---

## Cue Sheet Generation

For compatibility with players lacking chapter support or for podcast show notes, VoiceStudio outputs a cue sheet file:

- It lists chapters with timestamps formatted as `HH:MM:SS` followed by chapter title, skipping failed chapters.
- Timestamps align with the computed sum of chapter durations, matching the embedded metadata exactly.
- Cue sheet files are saved alongside the final audio export and exposed to the user for native save [docs/electron-longform.md:9-25]().

---

## Muxing & Export Formats

The backend exports chapterized audiobooks with FFmpeg in either M4B or MP3 containers:

- M4B muxing uses AAC codec with `+faststart` enabled, embedding FFMETADATA and optionally cover art as `attached_pic` streams.
- Cover art validation confirms the image is JPEG or PNG, under 8 MB, and readable before embedding [backend/services/longform_render.py:125-148]().
- MP3 export uses libmp3lame encoder, omitting features specific to MP4 to maintain compatibility.
- Loudness normalization filters, if selected, are appended as FFmpeg audio filters in the mux command [backend/services/longform_render.py:154-199]().

---

## Longform Job API and Render Details UI

### Backend API Routes

- `GET /longform/jobs`: Lists finished audiobook and story renders, showing titles, duration, chapters, and output filenames. It excludes still-running or failed jobs and non-longform job types [backend/api/routers/longform_jobs.py:1-160]().

- `DELETE /longform/jobs/{job_id}`: Deletes a finished render's metadata and events but preserves the actual audio files [backend/api/routers/longform_jobs.py:36-51]().

- `POST /audiobook`: Initiates a longform audiobook synth job, streaming progress events with chapters, errors, and completion [backend/api/routers/audiobook.py:7-20]().

- `POST /audiobook/resume/{job_id}`: Resumes an interrupted render with crash recovery and manifest replay [backend/api/routers/audiobook.py:14-19]().

### Frontend Render Details UI

- The React-based `render-details.tsx` component queries the `/longform/jobs` API to show completed renders and playback status.
- Users can download the rendered file or delete its metadata record.
- The UI displays real-time progress events such as chapter synth start, chapter completion, errors, and final assembly.

---

## Key Functions and Classes (Summary Table)

| Name | Description | Location |
|-------|-------------|----------|
| `chapter_cache_key(spans, sample_rate, engine_id, voice_sig)` | Computes SHA-1 hash key for a chapter's audio cache | `backend/services/longform_render.py:118-148` |
| `segment_cache_key(text, voice_id, engine_id, sample_rate, nonce)` | Cache key for individual spoken spans with nonce for repeats | `backend/services/longform_render.py:151-171` |
| `prune_cache_dir(cache_dir, max_bytes)` | LRU cache pruning to control cache size | `backend/services/longform_render.py:72-113` |
| `build_ffmetadata(chapters, global_meta)` | Builds FFMETADATA1 chapter marker doc for muxing | `backend/services/longform_render.py:65-97` |
| `build_render_cmd(ffmpeg_path, concat_list_path, ffmetadata_path, out_path, ...)` | Constructs ffmpeg command line to mux final audio with chapters | `backend/services/longform_render.py:154-199` |
| `synthesize_chapter(plan, voice_map, opts)` | Orchestrates chunked TTS synthesis with per-span caching | `backend/services/audiobook.py:35-100` |
| `longform_resume.build_manifest(job_id, job_type, plan_chapters, params)` | Creates durable resume manifests for interrupted jobs | `backend/services/longform_resume.py` (implied) |
| API router `audiobook` | Manages /audiobook endpoints including planning, synth, resume | `backend/api/routers/audiobook.py` |
| API router `longform_jobs` | Lists and deletes longform render job metadata | `backend/api/routers/longform_jobs.py` |

---

# Additional Mermaid Diagram: Cache Keys & Resume Manifest Mapping

```mermaid
graph TD
  subgraph "Cache Keys & Resume"
    SegmentText["Spoken Span Text"]
    VoiceID["Voice ID"]
    EngineID["Engine ID"]
    SampleRate["Sample Rate"]
    Nonce["Nonce (for vary repeats)"]

    SegmentCacheKey["segment_cache_key()"]
    SegmentCache["Segment WAV Cache"]

    ChapterSpans["Chapter Spans List"]
    VoiceSigs["Voice Signatures"]
    ChapterSampleRate["Chapter Sample Rate"]
    ChapterEngineID["Chapter Engine ID"]

    ChapterCacheKey["chapter_cache_key()"]
    ChapterCache["Chapter WAV Cache"]

    ResumeManifest["resume.json Manifest"]
  end

  SegmentText --> SegmentCacheKey
  VoiceID --> SegmentCacheKey
  EngineID --> SegmentCacheKey
  SampleRate --> SegmentCacheKey
  Nonce --> SegmentCacheKey
  SegmentCacheKey --> SegmentCache

  ChapterSpans --> ChapterCacheKey
  VoiceSigs --> ChapterCacheKey
  ChapterSampleRate --> ChapterCacheKey
  ChapterEngineID --> ChapterCacheKey
  ChapterCacheKey --> ChapterCache

  ChapterCache --> ResumeManifest
  SegmentCache --> ResumeManifest
```

**Sources:**  
[backend/services/longform_render.py:115-171](), [backend/api/routers/audiobook.py:14-19](), [backend/tests/test_resume_handoff_regression.py:1-155]()  

---

# Summary

VoiceStudio's rendering, caching, and export subsystem provides robust tooling for long-form, chapterized audio generation. The dual-layer cache reduces unnecessary synthesis work on unchanged text or voices, enabling interactive editing workflows. Durable resume manifests allow synthesis jobs to be paused and resumed reliably. Loudness normalization presets ensure compliance with audiobook publishing standards. Rich ffmetadata chapter markers and cue sheets enable sophisticated playback and distribution. The API exposes curated job lists and resumable render sessions, while the frontend surfaces detailed rendering and export controls. This architecture underpins high-quality, scalable audiobook and story production at the core of VoiceStudio.

---

**Sources:**  
- [backend/services/longform_render.py:1-199]()  
- [backend/api/routers/audiobook.py:1-149]()  
- [backend/api/routers/longform_jobs.py:1-160]()  
- [backend/services/audiobook.py:1-150]()  
- [backend/tests/test_resume_handoff_regression.py:1-155]()  
- [docs/electron-longform.md:1-36]()

---

# Page: Dictation & Real-Time Capture

# Dictation & Real-Time Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/capture.py](backend/api/routers/capture.py)
- [backend/api/routers/capture_ws.py](backend/api/routers/capture_ws.py)
- [backend/services/refinement.py](backend/services/refinement.py)
- [tests/test_capture_null_segment_end.py](tests/test_capture_null_segment_end.py)
- [tests/test_capture_refine.py](tests/test_capture_refine.py)
- [tests/test_capture_ws.py](tests/test_capture_ws.py)

</details>



This section provides a high-level overview of VoiceStudio’s dictation and real-time capture system. It integrates live streaming ASR (Automatic Speech Recognition) via a WebSocket interface, post-processing text refinement using local LLMs, and native paste/typing injection through a desktop bridge helper. These features combine to enable system-wide dictation via global hotkeys with low latency and seamless integration into any target application.

Dictation and capture workflows span multiple layers of the architecture:
- The **native desktop shell (Rust)**, which handles global hotkeys and simulates pasting/typing.
- The **frontend React widget**, which captures user audio and manages the user interface for live dictation.
- The **backend FastAPI service**, which runs streaming ASR models and orchestrates text refinement.

Detailed technical information on core subcomponents resides in child pages linked below.

---

## 1. Real-Time ASR Streaming via WebSocket

VoiceStudio provides a live streaming ASR endpoint through a WebSocket server implemented in `backend/api/routers/capture_ws.py`. Clients send microphone audio chunks in near real-time and receive partial and final transcription results as JSON events.

### Key points of the WebSocket capture server:
- Supports raw 16-bit PCM or WebM/Opus audio frames streamed from the client.
- Optional Acoustic Echo Cancellation (AEC) mode allows dictation over system audio playback by sending tagged mic and playback reference frames.
- Sends intermediate partial transcriptions (`"type": "partial"`) for low-latency user feedback.
- Sends committed final transcriptions (`"type": "final"`) with normalized polish formatting—capitalized sentences and terminal punctuation for natural reading.
- Model cold-start and status messages inform clients when models are downloading or warming up.
- Supports Sherpa-ONNX dictation models for efficient CPU-based streaming ASR and falls back to WhisperX or MLX Whisper for accuracy or hardware-accelerated paths.
- The WebSocket manages silence timeouts and buffer thresholds to trigger transcription runs.
- Handles a special EOF control frame to finalize transcription without requiring socket disconnect.

This streaming ASR pipeline underpins the **CaptureButton** widget’s low-latency live dictation experience.

**For detailed WebSocket streaming internals and protocol nuances, see the child page [Capture WebSocket & ASR Streaming](#6.1).**

---

## 2. Standalone Transcription Endpoint & LLM Refinement

Alongside the WebSocket stream, a standard REST POST route `/transcribe` in `backend/api/routers/capture.py` allows clients to submit audio blobs and receive final transcriptions. This route:
- Is job-free / stateless—clients send audio files and get immediate text.
- Supports multiple operation modes: fast (MLX Turbo), accurate (WhisperX with word timestamps), and reference.
- Optionally integrates local LLM-based refinement of final transcripts to clean disfluencies and improve readability.
- Honours user-configured dictation refinement settings and vocabulary hints.
- Returns polished text results compatible with the live dictation expectations.
- Provides both raw and refined text (when refinement changes the output).

The LLM refinement functionality is implemented in `backend/services/refinement.py`, which defines:
- A fast sanitization pass to collapse utterance repetition artifacts.
- An optional asynchronous LLM invocation (via Ollama, LM Studio, OpenAI-compatible providers) that removes filler words, corrects self-corrections, and improves punctuation while preserving technical language.
- A bounded timeout ensures transcription latency is not unbounded by slow LLM responses.
- A status mechanism tracks recent refinement successes or failures for diagnostics.

This REST route and refinement service support MCP/CLI workflows and fallback in live dictation to ensure consistent textual quality.

**For a deep dive into the REST /transcribe endpoint and text refinement details, see the child page [Refinement & Native Paste Integration](#6.2).**

---

## 3. Native Paste & Typing Integration

To integrate transcribed text seamlessly into any focused target app, VoiceStudio deploys a native desktop bridge helper written in Rust, embedded in the Electron shell.

### Workflow Highlights:
- The frontend React capture widget calculates text diffs (backspaces and typed characters) between interim partial results (`computeTypeDelta()`) to inject minimal real-time typing edits.
- For final text commits, the system uses a fast clipboard paste approach (`simulate_paste`).
- The native layer simulates keyboard input or clipboard pastes via OS-specific APIs and the `enigo` input simulator crate.
- Global hotkeys, system tray events, and widget visibility state are also handled natively for smooth dictation control without disturbing user focus.
- Native integration prevents focus escape from the active typing target by carefully managing window activation flags (`WS_EX_NOACTIVATE` on Windows) and transparent window styles.

This architecture enables the familiar user experience of speaking continuously and having text appear naturally in any desktop application without explicit copy-paste steps.

---

## System Integration Overview

The following diagram maps major dictation system components to their primary code entities and shows their interaction flow:

Title: Dictation Capture System Components and Code Mapping
```mermaid
graph TD
    subgraph Rust_Native ["Native Desktop Shell (Rust)"]
        RustShortcut["shortcut_manager.rs:GlobalHotkeyHandler"] 
        RustPaste["desktop_bridge.rs:simulate_paste / simulate_type"]
        RustFlags["lib.rs:AppFlags.dictating"]
        RustShortcut --> RustFlags
        RustPaste --> "Target OS Application"
    end

    subgraph React_Frontend ["Capture Widget & UI (React)"]
        CaptureWidget["CaptureWidget.jsx:CaptureWidget"]
        DictationNotice["dictationNotice.jsx"]
        CaptureWidget --> WebSocketClient["WebSocket Client"]
        CaptureWidget --> RustPaste
        DictationNotice --> CaptureWidget
    end

    subgraph FastAPI_Backend ["Backend ASR & Refinement (Python)"]
        WSRouter["capture_ws.py:router /ws/transcribe"]
        RESTRouter["capture.py:router /transcribe"]
        ASREngine["services.asr_backend.*"]
        Refinement["services.refinement:maybe_refine"]
        WSRouter --> ASREngine
        WSRouter --> Refinement
        RESTRouter --> ASREngine
        RESTRouter --> Refinement
    end

    WebSocketClient -- "Audio Stream" --> WSRouter
    WSRouter -- "Partial + Final JSON" --> WebSocketClient
    RESTRouter <-- "Audio File" <-- User
    WSRouter <-- "AEC Mode Frames / Control" -- WebSocketClient
```
Sources: `[backend/api/routers/capture_ws.py:1-162]()`, `[backend/api/routers/capture.py:1-154]()`, `[backend/services/refinement.py:1-167]()`, `[frontend/src/components/CaptureWidget.jsx:1-100]()`, `[frontend/src-tauri/src/lib.rs:53-88]()`, `[frontend/src-tauri/src/commands.rs:1-20]()`.

---

## Links to Child Pages

This is a parent overview page. Technical readers requiring implementation details should consult the following child pages:

- **[Capture WebSocket & ASR Streaming](#6.1)**  
  Deep dive into `capture_ws.py` router, streaming segment handling, Sherpa-ONNX live dictation models, silence and null-segment edge cases, memory and model warm-up guarding.

- **[Refinement & Native Paste Integration](#6.2)**  
  Explanation of `services/refinement.py` LLM-based transcript cleanup, dictation refinement controls in settings, and the native desktop bridge Rust helper for keystroke injection and global hotkeys.

---

By combining a responsive WebSocket ASR streaming pipeline, optional advanced LLM-based text refinement, and native OS integration, VoiceStudio delivers a robust system-wide dictation experience from audio capture to text injection with minimal latency and high quality.

---

### Sources:

- `backend/api/routers/capture_ws.py:1-162`  
- `backend/api/routers/capture.py:1-154`  
- `backend/services/refinement.py:1-167`  
- `tests/test_capture_ws.py:1-183`  
- `tests/test_capture_refine.py:1-159`  
- `tests/test_capture_null_segment_end.py:1-132`  
- `frontend/src/components/CaptureWidget.jsx:1-100`  
- `frontend/src-tauri/src/lib.rs:53-88`  
- `frontend/src-tauri/src/commands.rs:1-20`

---

# Page: Capture WebSocket & ASR Streaming

# Capture WebSocket & ASR Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/capture.py](backend/api/routers/capture.py)
- [backend/api/routers/capture_ws.py](backend/api/routers/capture_ws.py)
- [backend/services/hf_revisions.py](backend/services/hf_revisions.py)
- [backend/services/refinement.py](backend/services/refinement.py)
- [backend/services/sherpa_dictation.py](backend/services/sherpa_dictation.py)
- [tests/test_capture_null_segment_end.py](tests/test_capture_null_segment_end.py)
- [tests/test_capture_refine.py](tests/test_capture_refine.py)
- [tests/test_capture_ws.py](tests/test_capture_ws.py)
- [tests/test_dub_download_retry.py](tests/test_dub_download_retry.py)
- [tests/test_gated_install_token_2163.py](tests/test_gated_install_token_2163.py)
- [tests/test_hf_revisions.py](tests/test_hf_revisions.py)
- [tests/test_install_disk_space.py](tests/test_install_disk_space.py)
- [tests/test_models_catalog.py](tests/test_models_catalog.py)
- [tests/test_pyannote_install_2163.py](tests/test_pyannote_install_2163.py)
- [tests/test_sherpa_dictation.py](tests/test_sherpa_dictation.py)
- [tests/test_sherpa_installed_cache_1707.py](tests/test_sherpa_installed_cache_1707.py)

</details>



This section describes the technical implementation and data flow of the real-time audio capture and automatic speech recognition (ASR) streaming subsystems used in VoiceStudio. It covers the `/ws/transcribe` WebSocket router in `capture_ws.py` and the `/transcribe` HTTP router in `capture.py`, focusing on how audio streaming segments are handled, the integration of sherpa-onnx live dictation models, edge cases like null segments, and warmup/memory guarding strategies. This enables low-latency live dictation and transcription for features such as the "Capture" global hotkey dictation mode.

---

## Overview & Purpose

The real-time speech capture and transcription feature in VoiceStudio provides low-latency, streaming ASR results to clients over WebSocket and immediate transcription from standalone audio uploads via HTTP. The two main routers involved are:

- `capture_ws.py`: exposes the `/ws/transcribe` WebSocket endpoint that accepts binary audio frames from the client, streams partial/interim transcription results, and sends final transcription messages with segments and metadata. It supports raw PCM and MediaRecorder WebM/Opus blobs.

- `capture.py`: exposes the `/transcribe` POST endpoint for non-streaming transcription of uploaded audio files, integrated with the same underlying ASR backends.

The primary ASR engine for live dictation is the sherpa-onnx "live dictation" backend, which offers real-time performance on CPUs via streaming models (`OnlineRecognizer`), plus offline models for fallback reconciling of audio buffers.

Robustness features include:

- Handling partial transcriptions and finalization on silence or client signaling.

- Support for echo cancellation with microphone and playback reference streams.

- Null-segment edge cases where segments lack explicit end timestamps.

- Warmup and memory guard mechanisms to handle model cold-start delays.

---

## WebSocket Capture Router (`capture_ws.py`)

### Data Flow and Protocol

Clients connect via WebSocket to `/ws/transcribe` and stream audio data in frame chunks.

- Audio frames may be:
  - Raw 16-bit PCM (mono), sent with an optional 1-byte prefix for echo cancellation (`0x00` = mic, `0x01` = playback reference).
  - MediaRecorder WebM/Opus chunks (default if no `?pcm=1` query param).

- The server buffers incoming audio chunks up to configurable intervals (default 2 seconds) or silence timeouts (default 3 seconds) and runs incremental transcriptions.

- The server sends back JSON messages over the WebSocket:
  - `"partial"` type: partial/interim transcripts with raw text.
  - `"final"` type: committed transcripts with normalized text, segments, language, duration, and engine metadata.
    - Sherpa-onnx final messages may include a `"final_kind"` field (`"utterance"` or `"summary"`).
  - `"status"` type: model load or warmup status indicators.
  - `"error"` type: details about any errors encountered.

This protocol supports live dictation UIs that update text continuously, then commit finalized pieces without waiting for the entire audio.

### Key Features and Parameters

- **Partial interval** controls the frequency of partial transcriptions, balancing latency and GPU load (`PARTIAL_INTERVAL_S`, default 2.0s).

- **Silence timeout** triggers finalization after a period of no audio (`SILENCE_TIMEOUT_S`, default 3.0s).

- **Minimum buffer sizes** determine when to attempt partial or final transcriptions.

- **Echo cancellation (AEC)** is opt-in with `?aec=1` param, handling dual PCM streams for microphone and playback reference, cleaned via NLMS before ASR.

- The system preserves the semantics of the legacy streaming protocol but injects additional fields (`session_id`, `protocol`) for tracking.

### Classes and Functions

- `_PlatformWebSocket`: Wraps the underlying WebSocket to inject session-level metadata into outgoing JSON messages.

- `_timing(value)`: Helper to round segment timings to 2 decimal places or return None for unknown endpoints.

- `_bounded_sample_rate(query_params)`: Validates and bounds sample rate param to reasonable audio capture rates.

- `_is_end_control(text)`: Checks if a text message is an "end of input" control frame (`EOF` or `{"type": "input_audio.end"}`).

- `_select_sherpa_spec(websocket)`: Determines the sherpa-onnx model spec to use based on query parameters, bypassing demoted models for stability.

- `_transcribe_buffer(chunks, pcm_sr, dictation)`: Core coroutine that performs partial transcription on buffered audio.

- `_transcribe_buffer_full(chunks, pcm_sr, dictation)`: Performs a final, full transcription pass on the buffered audio.

The WebSocket endpoint handles incoming audio frames, accumulates them, triggers partial transcriptions on intervals, and finalizes on end control signals or socket disconnect. Results are normalized via `services.text_polish.polish_text`.

---

## Capture Transcribe HTTP Router (`capture.py`)

This endpoint (`POST /transcribe`) enables transcribing non-streamed audio uploads. It supports multiple modes:

- `"fast"` (default): uses MLX Turbo engine for speed, without word-level timing.

- `"accurate"`: uses WhisperX or fallback ASR backends with word-level timing.

- `"reference"`: uses WhisperX without word-level timing, intended as a fixed reference.

Options include:

- `language`: language hint.

- `model`: legacy selection; ignored now for unified backend manager.

- `refine`: whether to run dictation transcript refinement using local or remote LLMs.

- `dictation`: opt-in flag to apply dictation vocabulary hint prompts.

The method saves the uploaded audio to a temporary file and calls the appropriate ASR backend, falling back or raising HTTP 409 if no model is installed.

---

## sherpa-onnx Live Dictation Models

The codebase integrates the [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) ASR models for real-time dictation with the following characteristics:

- **Streaming models** (`OnlineRecognizer`) produce partial results frame-by-frame, finalizing on silence detection.

- **Offline models** re-transcribe growing buffers in short intervals, keeping partials live while finalizing on EOF or silence.

- **CPU-only runtime** is enforced by default to ensure cross-platform parity.

- **Model Specs** (`SherpaModelSpec` dataclass) describe the recognized model variants with their HF repo IDs, tags (streaming/offline), asset filenames, languages, size and heaviness (thread count tuning).

- **Model registry** includes 7 curated sherpa-onnx models with carefully pinned asset filenames and revisions for long-term reproducibility.

- Configuration parameters tune threading count, endpoint silence rules, and fallback recognizers.

- The sherpa backend is encapsulated as an `ASRBackend` subclass providing a unified transcription API.

---

## Null-Segment Edge Cases & Segment Timing

Speech segments may have partial or missing timing endpoints for utterances that are still open.

- The `_timing()` helper normalizes segment timestamps, returning rounded floats or `None` if endpoints are undetermined.

- This allows the client UI to gracefully render segments with only a start time or incomplete delineation.

- Null segments appear naturally in live transcription streams until the utterance is finalized.

- The system explicitly emits `null` timings in commits for un-endpointed utterances to communicate uncertainty and avoid artifacts.

---

## Warmup & Memory Guards

Since some ASR models carry significant cold-start load times, the system emits `"status"` messages over streaming channels to indicate model download, loading, and warmup phases (`"downloading"`, `"loading"`, `"ready"`).

- This allows clients to provide UI feedback during cold starts.

- Memory guards and sample-rate bounds prevent unbounded memory growth or malformed audio payloads.

- The WebSocket router has logic to bound sample rates against absurd values and to gracefullly handle broken backend imports (see graceful degradation of sherpa available state).

---

## Data Flow Summary Mermaid Diagram

```mermaid
flowchart TD
  Client["Client (React CaptureButton)"]
  WS["/ws/transcribe WebSocket (capture_ws.py)"]
  Buffer["Audio Chunk Buffer"]
  Transcriber["_transcribe_buffer"]
  ASR_Backend["ASR Backend (Sherpa-onnx / WhisperX / MLX)"]
  TextPolish["text_polish.polish_text"]
  WebSocketSend["Send JSON partial + final messages"]

  Client -->|Streams PCM/WebM audio| WS
  WS --> Buffer
  Buffer -->|Interval/Silence timed triggers| Transcriber
  Transcriber -->|Calls transcribe()| ASR_Backend
  ASR_Backend --> Transcriber
  Transcriber -->|Polish text| TextPolish
  TextPolish --> WebSocketSend
  WebSocketSend -.-> Client

  subgraph Sherpa Model Selection & Setup
    WS -. "_select_sherpa_spec" .-> ASR_Backend
  end

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  class WS,Transcriber,ASR_Backend,TextPolish,WebSocketSend codeEntity;
```

---

## WebSocket Protocol to Code Entity Mapping

```mermaid
graph TD
  Client[Client Audio Stream]
  WS_handler["APIRouter /ws/transcribe\n(capture_ws.py: line 55...)"]
  Input_Processing["_process_incoming_audio_frames"]
  Buffering[Audio Buffer\nwith Min Buffer Bytes]
  Partial_Timer[PARTIAL_INTERVAL_S Timer\ntrigger partial ASR]
  Silence_Timer[SILENCE_TIMEOUT_S Timer\ntrigger final ASR]
  SherpaChoice["_select_sherpa_spec"]
  ASR_Call["_transcribe_buffer() / _transcribe_buffer_full()"]
  Backend_Sherpa["SherpaDictationBackend (services/sherpa_dictation.py)"]

  Client --> WS_handler
  WS_handler --> Input_Processing
  Input_Processing --> Buffering
  Buffering --> Partial_Timer
  Buffering --> Silence_Timer
  Partial_Timer --> SherpaChoice
  Silence_Timer --> SherpaChoice
  SherpaChoice --> ASR_Call
  ASR_Call --> Backend_Sherpa

  class WS_handler,ASR_Call,SherpaChoice codeEntity;
```

---

## Technical Implementation Notes

- The `capture_ws.py` router:

  - Uses `PARTIAL_INTERVAL_S` and `SILENCE_TIMEOUT_S` environment variables for partial and final transcription trigger timings.

  - Accepts `?pcm=1&sr=16000` query param for raw PCM transport; the default is WebM/Opus blobs.

  - Supports echo cancellation (AEC) mode via `?aec=1` param with dual PCM streams tagged with byte prefixes 0x00 and 0x01.

  - Maintains a unique `session_id` per WebSocket connection for telemetry.

  - Uses helper functions to parse and validate query parameters to prevent memory bloat (clamping sample rates).

  - When an EOF text frame is received, the server runs a final transcription pass and sends a final message without requiring client disconnect.

  - Partial transcriptions are raw; final transcripts are normalized with leading capital letters and terminal punctuation using `services.text_polish.polish_text`.

- The `capture.py` router:

  - Accepts multipart form audio uploads and saves them temporarily for offline transcription.

  - Selects an ASR backend using `load_active_asr_backend` with fallback logic on engine faults.

  - Supports optional flags for refinement (`refine`), dictation vocabulary hints, and different transcription modes.

- Sherpa-onnx models:

  - Are carefully versioned and pinned to fixed HF revisions to ensure deterministic installs (`services/hf_revisions.py`).

  - Use offline and online recognizers with streaming or batch decode strategies.

  - Are wrapped in `SherpaDictationBackend` providing a unified ASR interface on CPU with configurable threads and endpoint rules.

- The system contains robust tests (`tests/test_capture_ws.py`, `tests/test_sherpa_dictation.py`) asserting correct component interaction, query handling, and EOF finalization behavior.

---

## Summary Table

| Component                 | Location                  | Role/Description                                           |
|---------------------------|---------------------------|------------------------------------------------------------|
| WebSocket ASR router      | `backend/api/routers/capture_ws.py` | Handles streaming audio + partial/final transcription messages. |
| HTTP transcribe router    | `backend/api/routers/capture.py`    | Standalone POST for audio file transcription.             |
| Sherpa ONNX dictation     | `backend/services/sherpa_dictation.py` | Live CPU ASR models with streaming/offline modes.          |
| Text polish & refinement  | `backend/services/text_polish.py` / `refinement.py` | Normalize and clean up final texts.                         |
| Session metadata wrapper  | `_PlatformWebSocket` (capture_ws.py) | Injects session/protocol info into outgoing JSON frames.  |
| Sample rate guard         | `_bounded_sample_rate` (capture_ws.py) | Limits sample rate param to safe range for memory.         |
| EOF text control detection| `_is_end_control` (capture_ws.py)   | Recognizes EOF text frames to finalize ASR immediately.    |

---

## Sources

- `backend/api/routers/capture_ws.py:1-162`  
- `backend/api/routers/capture.py:1-154`  
- `backend/services/sherpa_dictation.py:1-157`  
- `backend/services/refinement.py:1-167`  
- `tests/test_capture_ws.py:1-183`  
- `tests/test_sherpa_dictation.py:1-209`  
- `backend/services/hf_revisions.py:1-103`

---

# Page: Refinement & Native Paste Integration

# Refinement & Native Paste Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/capture.py](backend/api/routers/capture.py)
- [backend/api/routers/capture_ws.py](backend/api/routers/capture_ws.py)
- [backend/core/prefs.py](backend/core/prefs.py)
- [backend/services/llm_providers.py](backend/services/llm_providers.py)
- [backend/services/llm_transport.py](backend/services/llm_transport.py)
- [backend/services/refinement.py](backend/services/refinement.py)
- [backend/services/translation_apis.py](backend/services/translation_apis.py)
- [docs/electron-llm-providers.md](docs/electron-llm-providers.md)
- [tests/test_capture_null_segment_end.py](tests/test_capture_null_segment_end.py)
- [tests/test_capture_refine.py](tests/test_capture_refine.py)
- [tests/test_capture_ws.py](tests/test_capture_ws.py)
- [tests/test_llm_providers.py](tests/test_llm_providers.py)
- [tests/test_llm_transports.py](tests/test_llm_transports.py)
- [tests/test_lmstudio_model_discovery.py](tests/test_lmstudio_model_discovery.py)
- [tests/test_translation_apis.py](tests/test_translation_apis.py)
- [tests/test_watermark_sample_rates.py](tests/test_watermark_sample_rates.py)

</details>



This page documents the implementation and integration of dictation transcript refinement using large language models (LLMs) in the VoiceStudio backend, along with the native desktop-bridge that facilitates simulated typing/pasting and global hotkey handling for real-time dictation workflows. The contents center on the `services/refinement.py` module for transcript cleanup and refinement, dictation refinement user settings, and the native paste integration implemented in Rust.

---

## Purpose and Scope

This module aims to improve the usability and readability of speech-to-text transcripts generated by the ASR engines by applying post-processing refinement steps, including advanced LLM-based cleanup, while ensuring low latency and reliability for real-time dictation via native OS-level integration. It also details the bridging component allowing simulated typing/pasting of refined text and registration of global hotkeys for dictation control within the VoiceStudio Electron desktop application.

---

## 1. Dictation Transcript Refinement: `services/refinement.py`

### Overview

`services/refinement.py` implements a two-phase post-transcription text cleanup system tailored for final transcript results (never partials):

- **Phase 1 (Wave 1.1)**: Always enabled and LLM-independent, applies the `collapse_repetitive_artifacts()` function to remove repeated artifacts caused by STT models, such as hallucination loops of repeated words or phrases.
- **Phase 2 (Wave 2.1)**: An optional LLM-powered refinement step named `refine_transcript()`. It requires that an LLM backend is configured (e.g., Ollama, LM Studio, or OpenAI-compatible providers). This step uses an LLM to filter the text to remove disfluencies, filler words, self-corrections, and preserve technical vocabulary by executing a structured chat prompt designed as a "text filter, not an assistant."

If no LLM backend is configured or if the refinement call times out/fails, the system falls back to outputting the Phase 1 polished text, preserving cross-platform consistency.

### Key Components and Data Flow

- **Repeating Artifacts Collapse**:  
  Implements two passes:
  1. **Word-level repetition detection**: Identifies tokens repeated consecutively for at least 6 times (the threshold) after normalization (lowercase, punctuation stripped).
  2. **Character-level repetition**: Detects substrings (2 to 60 characters) repeated multiple times consecutively.
  
  These runs are removed to reduce long loops typical in ASR output glitches but preserve rhetorical repetitions below the threshold.

- **LLM Refinement with Timeout**:  
  To ensure UI responsiveness, a hard timeout (default 4 seconds, configurable via `OMNIVOICE_REFINE_TIMEOUT_S`) is applied to LLM calls. A failure or timeout marks the last refinement as failed but returns the fallback processed text.

- **State Tracking for Refinement Status**:  
  The last refinement outcome is cached in process-local state (`_last_refine_status`) with `{ok, reason, at}` to inform the UI dashboard on LLM availability and reliability.

### Important Functions

- `collapse_repetitive_artifacts(text: str, min_run: int = 6) -> str`:  
  Entry point for Phase 1 cleanup; returns text stripped of ASR hallucination loops.

- `refine_transcript(text: str) -> str`:  
  Runs the Phase 2 LLM cleanup asynchronously, respecting the timeout and fallback logic.

- `get_last_refine_status() -> dict | None`:  
  Returns info on the last LLM refinement attempt to surface errors/timeouts.

- `_note_refine_status(ok: bool, reason: str | None = None)`:  
  Updates the internal tracking of last refinement success/failure.

- Helper internal functions `_collapse_word_runs()`, `_collapse_character_runs()`, and `_token_key()` implement core repetition detection logic.

### Example Data Flow for Refinement

```mermaid
flowchart TD
    A[Final Transcript from ASR] --> B[Phase 1: collapse_repetitive_artifacts()]
    B --> C{Is LLM configured?}
    C -- Yes --> D[Phase 2: refine_transcript() (LLM)]
    D --> E[Refined Transcript]
    C -- No --> F[Return Phase 1 output]

    style B fill:#f9f,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
```

### Notes

- The LLM prompt is designed as a structured chat with few-shot examples to enforce a deterministic text-filtering output.
- Timeout and error handling is vital to preserve user experience; slow or dead LLM endpoints do not block final transcript delivery.
- The module is adapted from [voicebox](https://github.com/jamiepine/voicebox) under MIT License.

Sources: `backend/services/refinement.py:1-167`()

---

## 2. Dictation Refinement Settings

User preferences controlling dictation refinement utilize the backend preferences store (`core/prefs.py`), which is a JSON file persisted in the data directory.

- Refinement can be toggled on/off via user settings.
- The backend consults configured LLM provider status from `backend/services/llm_providers.py` and `backend/services/llm_transport.py` to determine if refinement is enabled and can be executed.
- The LLM providers have layered configuration precedence (environment variables → encrypted settings store → defaults) ensuring both security and ease of user override.

This system integrates closely with the LLM providers registry to select the configured LLM backend, respecting API keys stored encrypted and fallback to no refinement when no provider is configured.

---

## 3. Native Desktop-Bridge Integration

To enable seamless real-time dictation input with native desktop features, the VoiceStudio desktop Electron app includes a native helper implemented in Rust (located in the `native/desktop-bridge` subdirectory, not shown here but referenced).

### Purpose

- Simulate typing or globally paste refined dictation text into any active input on the user's machine, emulating keyboard input.
- Register global hotkeys that trigger capture, dictation start/stop, or paste commands.
- Bypass clipboard race conditions and provide a low-latency, trustworthy injection of text refined by the backend LLM.

### Implementation Highlights

- The desktop-bridge runs as a native subprocess that communicates with the backend and Electron main process via IPC.
- It exposes an interface for requests to simulate typing or clipboard paste operations, ensuring atomic insertion of refined dictation text.
- Supports global hotkey registration listening at the OS level.
- The native bridge is implemented in Rust for performance, reliability, and direct OS-level API usage.

### Interaction Flow

```mermaid
sequenceDiagram
    participant Electron as Electron Main Process
    participant Backend as FastAPI Python Backend
    participant Native as Rust Desktop Bridge
    participant OS as Operating System

    Electron->>Backend: Dictation start command
    Backend->>Native: Request global hotkey registration
    Electron->>Native: Forward IPC command to simulate paste typing
    Native->>OS: Inject keyboard events or clipboard paste
    OS->>ActiveApp: Insert refined dictation text
    OS-->>Native: Key event ack
    Native-->>Electron: Paste completed
```

---

## 4. Integration with Capture WebSocket and Dictation API

The native paste integration and refinement pipeline work with the WebSocket streaming dictation interface (`backend/api/routers/capture_ws.py`) and the standalone transcription endpoint (`backend/api/routers/capture.py`).

- Live partial transcriptions stream from ASR engines to frontend.
- Final transcripts go through `services/refinement.py` cleanup pipeline.
- Refined text is delivered to the frontend Electron app.
- Electron uses the native desktop-bridge to simulate typing/paste for hotkey-driven dictation insertion.

---

## Summary Diagram: LLM Refinement Pipeline and Native Paste Integration

```mermaid
graph TD
    subgraph "Dictation ASR Capture"
        ASR[ASR Engines (WhisperX, MLX, Sherpa)]
        ASR --> CaptureWS[Capture WebSocket Router]
        ASR --> CaptureAPI[Capture REST /transcribe]
    end
    subgraph "Transcript Refinement Service"
        Refine[services/refinement.py]
    end
    subgraph "LLM Provider Registry & SDK"
        LLM[services/llm_providers.py]
        SDK[services/llm_transport.py]
    end
    subgraph "Electron Desktop & Native Integration"
        BackendAPI[FastAPI backend]
        ElectronMain[Electron Main Process]
        NativeBridge["native/desktop-bridge (Rust)"]
    end

    CaptureWS --> Refine
    CaptureAPI --> Refine
    Refine -->|LLM calls| LLM --> SDK
    BackendAPI --> ElectronMain
    ElectronMain --> NativeBridge
    RefinedText --> ElectronMain
    ElectronMain -->|Simulated typing, global hotkeys| NativeBridge

    style Refine fill:#f9f,stroke:#333,stroke-width:1px
    style LLM fill:#ccf,stroke:#333,stroke-width:1px
    style SDK fill:#ccf,stroke:#333,stroke-width:1px
    style NativeBridge fill:#cfc,stroke:#333,stroke-width:1px
```

---

# Additional Notes on LLM Providers and Transport Layers

`backend/services/llm_providers.py` and `backend/services/llm_transport.py` collectively define the LLM backend registry and SDK adapters.

- Support multiple LLM backends: OpenAI-compatible, native SDK, CLI-based (Claude Code, Codex, Pi), local servers like Ollama, LM Studio.
- Keys and endpoints are securely stored using encrypted settings.
- SDK clients enforce HTTPS except for localhost loopback for local providers.
- LLM calls for refinement reuse these clients through a convergent interface.

These are critical for enabling the refinement step in the "Phase 2" pipeline above.

---

# Summary

- `services/refinement.py` implements robust, two-phase dictation transcript refinement: artifact collapse (always on) and optional LLM-based cleanup.
- A bounded timeout mechanism ensures no UI blocking from slow or failing LLMs.
- The Electron desktop application calls the backend refinement and, via the `native/desktop-bridge` Rust helper, injects refined text into the OS in real-time.
- The native bridge also handles global hotkeys registration and simulated typing/pasting commands to provide a rich dictation experience.
- LLM provider configuration and secure transport adapters underpin the refinement pipeline's extensibility and security.

This architecture optimizes real-time dictation quality without compromising responsiveness or cross-platform compatibility.

---

Sources:  
`backend/services/refinement.py:1-167`  
`backend/api/routers/capture_ws.py:1-162`  
`backend/api/routers/capture.py:1-154`  
`backend/services/llm_providers.py:1-134` (partial)  
`backend/services/llm_transport.py:1-122` (partial)  
`docs/electron-llm-providers.md:1-107`(partial)  
`backend/core/prefs.py:1-170`

---

# Page: Frontend Application (Electron Renderer)

# Frontend Application (Electron Renderer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/electron-macos-shell.md](docs/electron-macos-shell.md)
- [electron/src/renderer/src/components/app-shell/app-shell.test.tsx](electron/src/renderer/src/components/app-shell/app-shell.test.tsx)
- [electron/src/renderer/src/components/app-shell/app-shell.tsx](electron/src/renderer/src/components/app-shell/app-shell.tsx)
- [electron/src/renderer/src/components/app-shell/sidebar-toggle.tsx](electron/src/renderer/src/components/app-shell/sidebar-toggle.tsx)
- [electron/src/renderer/src/components/app-shell/system-notifications.test.tsx](electron/src/renderer/src/components/app-shell/system-notifications.test.tsx)
- [electron/src/renderer/src/components/app-shell/system-notifications.tsx](electron/src/renderer/src/components/app-shell/system-notifications.tsx)
- [electron/src/renderer/src/components/app-shell/use-workspace-sidebar.ts](electron/src/renderer/src/components/app-shell/use-workspace-sidebar.ts)
- [electron/src/renderer/src/components/app-shell/workspace-header.tsx](electron/src/renderer/src/components/app-shell/workspace-header.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-rail.test.tsx](electron/src/renderer/src/components/app-shell/workspace-rail.test.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-sidebar.test.tsx](electron/src/renderer/src/components/app-shell/workspace-sidebar.test.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx](electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx)
- [electron/src/renderer/src/components/backend-gate.test.tsx](electron/src/renderer/src/components/backend-gate.test.tsx)
- [electron/src/renderer/src/components/backend-gate.tsx](electron/src/renderer/src/components/backend-gate.tsx)
- [electron/src/renderer/src/components/setup-gate.test.tsx](electron/src/renderer/src/components/setup-gate.test.tsx)
- [electron/src/renderer/src/components/setup-gate.tsx](electron/src/renderer/src/components/setup-gate.tsx)
- [electron/src/renderer/src/features/settings/settings-page.tsx](electron/src/renderer/src/features/settings/settings-page.tsx)
- [electron/src/renderer/src/styles/globals.css](electron/src/renderer/src/styles/globals.css)
- [electron/tests/fixtures/native-bell-host.cjs](electron/tests/fixtures/native-bell-host.cjs)
- [electron/tests/fixtures/native-click.swift](electron/tests/fixtures/native-click.swift)
- [electron/tests/native-bell-repro.mjs](electron/tests/native-bell-repro.mjs)
- [electron/tests/sidebar-layout-smoke.mjs](electron/tests/sidebar-layout-smoke.mjs)
- [tests/test_system_notifications_storage.py](tests/test_system_notifications_storage.py)

</details>



The VoiceStudio frontend runs as a **React 19** Single Page Application (SPA) within the Electron renderer process. It provides a rich local-first interface for audio and video editing workflows, communicating with the Python backend via a shared API client. The React renderer implements the app shell, feature pages, design system, internationalization, and connection gating logic for backend readiness.

This page gives a high-level overview of the main frontend architecture and runtime components: the app shell with routing and workspace UI; the shared API client and authentication session; primary feature workflows; settings and performance panels; and internationalization (i18n) support.

More technical details are documented in the corresponding child pages linked below.

---

## App Shell, Routing & State

The React app shell establishes the main UI layout and routing. It includes workspace sidebars/rails, the status bar, system notifications, global command palette, and repair-agent docks for error handling. The app shell delays rendering feature workflows behind a **BackendGate** component that waits for the local backend to be ready or enters a setup flow if installation is required.

Routing uses TanStack Router and React Query to manage asynchronous data dependencies and URL state. Workspace sidebar state (expanded/compact views, resizing) is managed with custom hooks and Zustand stores to unify UI state.

The backend gate handles backend lifecycle stages such as setup, installing, restarting, failure, and busy states, showing appropriate UI feedback and recovery options.

For a comprehensive explanation of app shell components, routing patterns, backend gating, and workspace UI state management, see [App Shell, Routing & State](#7.1).

```mermaid
flowchart TD
    subgraph "Electron Renderer (React 19 SPA)"
        AppShell["AppShell Component [app-shell/app-shell.tsx]"]
        BackendGate["BackendGate (wait for backend readiness) [components/backend-gate.tsx]"]
        WorkspaceSidebar["WorkspaceSidebar (sidebars & rails) [app-shell/workspace-sidebar.tsx]"]
        StatusBar["StatusBar (bottom bar) [app-shell/status-bar.tsx]"]
        SystemNotifications["SystemNotifications (popups) [app-shell/system-notifications.tsx]"]

        CommandPalette["CommandPalette (global command UI) [components/command-palette.tsx]"]
        RepairAgentDock["RepairAgentDock (error recovery UI) [app-shell/repair-agent-dock.tsx]"]

        FeaturePages["<Outlet> - Routed Feature Pages"]
    end

    AppShell --> BackendGate
    BackendGate --> FeaturePages
    AppShell --> WorkspaceSidebar
    AppShell --> StatusBar
    AppShell --> SystemNotifications
    AppShell --> CommandPalette
    AppShell --> RepairAgentDock
```

**Sources:** [electron/src/renderer/src/components/app-shell/app-shell.tsx:13-75](), [electron/src/renderer/src/components/backend-gate.tsx:91-153](), [electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx:18-163](), [electron/src/renderer/src/components/app-shell/system-notifications.tsx:83-188]()

---

## API Client & Auth Session

The frontend shares a centralized API client module responsible for network communication with the backend REST API. This client manages authentication session state, including tokens and retries.

It probes remote backend availability and performs automatic recovery/retry logic. API requests incorporate auth headers with token handling and manage request lifecycle with TanStack Query for caching and background refetching.

Typed API modules provide structured client interfaces for generation workflows, profile management, and typed data models. This modular API client supports RESTful fetches and WebSocket streaming where appropriate.

For an in-depth discussion of the API client architecture, auth session lifecycle, header management, and typed API modules, see [API Client & Auth Session](#7.2).

---

## Feature Pages & Workflows

The renderer hosts a rich collection of feature pages implemented as separate routes and components. These include:

- Home/launchpad with quick access
- Clone workflows with voice quality controls and language selectors
- Dubbing pages featuring live previews and segment editing
- Longform editors for audiobook/story synthesis with durable caching
- Project management and asset workflows
- Settings UI with multiple tabs
- Integrations directory
- Workflows automation builder for custom pipeline orchestration

Each feature page encapsulates its own logic and state, using React hooks and API client calls. The combined navigation tree is exposed via the workspace sidebar.

For full details and deep dives into the individual feature pages and their flows, see [Feature Pages & Workflows](#7.3).

---

## Settings UI & Performance Controls

Settings are organized into tabs such as engines, models, storage, network, LLM providers, performance tuning, privacy, and logs.

Settings components use a `use-settings-action` pattern for state updates, enabling atomic and consistent UI changes.

Compute target selection (local vs remote GPU) is handled here, alongside the RemoteBackendPanel that manages remote backend settings and status.

For details on the design and behavior of the settings UI and performance controls, see [Settings UI & Performance Controls](#7.4).

---

## Internationalization (i18n)

VoiceStudio supports approximately 21 locales, handled via nested-key locale JSON files under the renderer and shared i18n layers.

The locale files are loaded asynchronously and allow dynamic switching. The system includes parity ratchet tests to ensure translation completeness and guards against hardcoded CJK text in locales.

Language naming conventions and locale keys follow standard BCP 47 tags with adaptations for UI display.

For an explanation of the i18n architecture, JSON structures, locale parity tests, and relevant guards, see [Internationalization (i18n)](#7.5).

---

## Relationship Diagram: Natural Language Concepts to Code Entities

This diagram highlights how loosely described user-facing concepts map to concrete React components and modules in the renderer.

```mermaid
graph TD
    NLWorkspace["\"Workspace UI\" (sidebars, rails, nav)"]
    NLBackendGate["\"Backend Gate\" (wait for backend readiness / setup)"]
    NLAPIClient["\"API Client\" (network requests & auth)"]
    NLFeaturePages["\"Feature Pages\" (home, clone, dub, longform, settings)"]
    NLi18n["\"Internationalization\" (locale support & switching)"]

    CodeAppShell["AppShell [app-shell/app-shell.tsx]"]
    CodeBackendGate["BackendGate [components/backend-gate.tsx]"]
    CodeAPIClient["apiClient module [lib/api/client.ts]"]
    CodeFeatureOutlet["<Outlet> feature pages via router"]
    CodeSettingsUI["SettingsPage [features/settings/settings-page.tsx]"]
    CodeI18nModule["i18n setup [i18n/index.ts] and locale JSON"]

    NLWorkspace --> CodeAppShell
    NLBackendGate --> CodeBackendGate
    NLAPIClient --> CodeAPIClient
    NLFeaturePages --> CodeFeatureOutlet
    NLFeaturePages --> CodeSettingsUI
    NLi18n --> CodeI18nModule
```

**Sources:** Composite interpretation of above files and package structure.

---

## Summary

The Electron renderer for VoiceStudio uses React 19 for performant and modular UI composition. It centrally manages backend connection gating and setup flows, global sidebar/workspace UI, rich feature pages, a unified API client with auth session, a tailored settings UI, and comprehensive internationalization support.

This modular architecture enables extensible user experiences that connect seamlessly to the local Python backend and optional remote compute workers.

---

## Child Pages

- [App Shell, Routing & State](#7.1) — app shell layout, backend gate, workspace sidebar/rail, status bar, system notifications, routing with TanStack Router, query management, and realtime hooks.
- [API Client & Auth Session](#7.2) — shared API client details, auth token/session lifecycle, backend probing and recovery, headers and retries, typed API modules.
- [Feature Pages & Workflows](#7.3) — detailed tour of core renderer features and workflows: launchpad, voice cloning, dubbing preview, longform editors, projects, settings, integrations, and automation.
- [Settings UI & Performance Controls](#7.4) — settings page tab patterns, use-settings-action updates, compute target selection, RemoteBackendPanel.
- [Internationalization (i18n)](#7.5) — locale JSON structure, supported languages, parity ratchets, no-hardcoded-CJK guard, language naming conventions.

---

**Sources:**  
- [electron/src/renderer/src/components/backend-gate.tsx:91-153]()  
- [electron/src/renderer/src/components/app-shell/app-shell.tsx:13-75]()  
- [electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx:18-163]()  
- [electron/src/renderer/src/components/app-shell/system-notifications.tsx:83-188]()  
- [electron/src/renderer/src/components/setup-gate.tsx:1-154]()

---

# Page: App Shell, Routing & State

# App Shell, Routing & State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/performance_budget.py](backend/services/performance_budget.py)
- [docs/electron-macos-shell.md](docs/electron-macos-shell.md)
- [electron/src/renderer/src/components/app-shell/app-shell.test.tsx](electron/src/renderer/src/components/app-shell/app-shell.test.tsx)
- [electron/src/renderer/src/components/app-shell/app-shell.tsx](electron/src/renderer/src/components/app-shell/app-shell.tsx)
- [electron/src/renderer/src/components/app-shell/engine-row.test.tsx](electron/src/renderer/src/components/app-shell/engine-row.test.tsx)
- [electron/src/renderer/src/components/app-shell/engine-row.tsx](electron/src/renderer/src/components/app-shell/engine-row.tsx)
- [electron/src/renderer/src/components/app-shell/preset-engine-feedback.test.ts](electron/src/renderer/src/components/app-shell/preset-engine-feedback.test.ts)
- [electron/src/renderer/src/components/app-shell/preset-engine-feedback.ts](electron/src/renderer/src/components/app-shell/preset-engine-feedback.ts)
- [electron/src/renderer/src/components/app-shell/sidebar-toggle.tsx](electron/src/renderer/src/components/app-shell/sidebar-toggle.tsx)
- [electron/src/renderer/src/components/app-shell/status-bar.tsx](electron/src/renderer/src/components/app-shell/status-bar.tsx)
- [electron/src/renderer/src/components/app-shell/system-notifications.test.tsx](electron/src/renderer/src/components/app-shell/system-notifications.test.tsx)
- [electron/src/renderer/src/components/app-shell/system-notifications.tsx](electron/src/renderer/src/components/app-shell/system-notifications.tsx)
- [electron/src/renderer/src/components/app-shell/use-workspace-sidebar.ts](electron/src/renderer/src/components/app-shell/use-workspace-sidebar.ts)
- [electron/src/renderer/src/components/app-shell/workspace-header.tsx](electron/src/renderer/src/components/app-shell/workspace-header.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-rail.test.tsx](electron/src/renderer/src/components/app-shell/workspace-rail.test.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-sidebar.test.tsx](electron/src/renderer/src/components/app-shell/workspace-sidebar.test.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx](electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx)
- [electron/src/renderer/src/components/backend-gate.test.tsx](electron/src/renderer/src/components/backend-gate.test.tsx)
- [electron/src/renderer/src/components/backend-gate.tsx](electron/src/renderer/src/components/backend-gate.tsx)
- [electron/src/renderer/src/components/setup-gate.test.tsx](electron/src/renderer/src/components/setup-gate.test.tsx)
- [electron/src/renderer/src/components/setup-gate.tsx](electron/src/renderer/src/components/setup-gate.tsx)
- [electron/src/renderer/src/features/settings/settings-page.tsx](electron/src/renderer/src/features/settings/settings-page.tsx)
- [electron/src/renderer/src/styles/globals.css](electron/src/renderer/src/styles/globals.css)
- [electron/tests/fixtures/native-bell-host.cjs](electron/tests/fixtures/native-bell-host.cjs)
- [electron/tests/fixtures/native-click.swift](electron/tests/fixtures/native-click.swift)
- [electron/tests/native-bell-repro.mjs](electron/tests/native-bell-repro.mjs)
- [electron/tests/sidebar-layout-smoke.mjs](electron/tests/sidebar-layout-smoke.mjs)
- [tests/test_performance_budget.py](tests/test_performance_budget.py)
- [tests/test_system_notifications_storage.py](tests/test_system_notifications_storage.py)

</details>



This page details the implementation of the VoiceStudio frontend application shell, its routing mechanism, state management, integration with backend readiness gates, workspace UI components, system notifications, and realtime event hooks using TanStack Router and React Query. It explains the application’s core structure in the Electron renderer, its coordinated startup/provisioning flows, and continuous backend connection monitoring.

---

## 1. App Shell Overview

The app shell defines the persistent UI chrome and workspace layout that wraps feature page content. It includes:

- The **workspace sidebar/rail** which hosts navigation and voice library panels.
- The **status bar** showing backend and engine details.
- The **system notifications** overlay providing update and health messages.
- Backend and setup gating flows that hold the interface behind startup readiness states.

The root shell is implemented in `electron/src/renderer/src/components/app-shell/app-shell.tsx`. It renders different UI compositions based on the current route and backend state:

- Routes under `/settings` or `/pro` render a simplified "shell-only" mode without backend gating.
- Other routes are guarded by the `BackendGate`, which ensures that the backend service is running and ready before allowing access.
- The shell renders persistent UI subcomponents: `CommandPalette`, `WorkspaceSidebar`, `SponsorFooter`, and `RepairAgentDock` [app-shell.tsx:12-74]().

The shell also carefully manages macOS-specific UI accommodations, such as safe areas for notifications and traffic light clearance [app-shell.tsx:65-72]().

---

## 2. Backend & Setup Gates

VoiceStudio incorporates two gating components to restrict UI access until backend readiness and system setup are complete:

### BackendGate

- Located in `electron/src/renderer/src/components/backend-gate.tsx`.
- Monitors backend launch, installation, and error states via `useBackendStatus()` hook [backend-gate.tsx:91-151]().
- Blocks main workspace rendering until the backend reaches `ready` state or is alive but busy.
- Shows status and retry UI for failure stages like `failed`, `crashed`, or `port_in_use`.
- Handles setup phases such as downloading dependencies and verifying installation.
- Supports repair agent dock rendering for backend crash diagnostics and repair actions.
- Displays progress, elapsed time and provides retry/repair buttons [backend-gate.tsx:107-160]().

The gate avoids blocking during backend busy states (`unresponsive`), allowing uninterrupted generation or tasks despite a schedule lag [backend-gate.tsx:131-137]().

### SetupGate

- Located in `electron/src/renderer/src/components/setup-gate.tsx`.
- Presents a multi-step setup wizard to complete system checks, model downloads, privacy consent, and onboarding.
- Wraps the content inside the backend gate once the backend is ready.
- Polls setup status and preflight system checks using React Query to present progress and enable the final "Enter Studio" button [setup-gate.tsx:30-150]().

---

## 3. Workspace Sidebar and Status Bar

The workspace sidebar (`WorkspaceSidebar` in `app-shell/workspace-sidebar.tsx`) manages navigation, content tabs, and related UI:

- Supports compact rail or expanded sidebar modes with responsive resizing.
- Renders primary navigation via `WorkspaceNavigation` and voice library panels `VoicesSidebar`.
- Hosts the `StatusBar` component as a footer or inline display for backend and engine health [workspace-sidebar.tsx:18-160]().

The `StatusBar` component (file `app-shell/status-bar.tsx`) tracks multiple system metrics and engine states:

- Uses hooks like `useBackendStatus`, `useEngines`, `useDeviceUsage` for live data.
- Shows performance profiles, model memory usage, and device CPU/GPU usage with dynamic progress bars and icons.
- Displays backend states as colored status dots (ready, busy, errored).
- Provides detailed toggles for engine runtime states and model loaded status [status-bar.tsx:40-170]().

---

## 4. System Notifications

System notifications component (`SystemNotifications` in `app-shell/system-notifications.tsx`) shows alerts such as software updates and storage warnings:

- Subscribes to native update state events via Electron bridge APIs.
- Supports interactive elements to open update settings or storage tab.
- When backend is offline, still surfaces update notifications to the user with actionable controls [system-notifications.test.tsx:45-125]().

---

## 5. Routing, Navigation & TanStack Router

VoiceStudio uses TanStack Router for declarative client-side routing inside the Electron Renderer:

- Routes are laid out in `src/routes/*` (not shown here).
- The `AppShell` uses the `<Outlet />` component from TanStack Router to render child route content.
- It retrieves current pathname state with `useRouterState` and performs route-based conditional rendering for workspace modes or settings shell-only views [app-shell.tsx:13-75]().

Navigation links such as the workspace sidebar menu use `Link` components from TanStack Router for declarative navigation [workspace-sidebar.tsx:1-163]().

---

## 6. Real-time Event Hooks & Data Flow

VoiceStudio maintains state synchronization with the backend using React Query and dedicated realtime event hooks:

- The custom hook `useBackendStatus` watches backend health and lifecycle from the Electron preload API.
- Other hooks (not detailed here) watch engine events, generation progress, and dictation states.
- These hook states propagate into components like `BackendGate`, `StatusBar`, and `SystemNotifications` to trigger UI updates and gate transitions.

---

## 7. Data Flow & Key Components Diagram

This diagram bridges the natural-language system components to their code entities and interactions in the renderer.

```mermaid
graph TD
  subgraph "App Shell & UI"
    AppShell["AppShell (app-shell.tsx)"]
    BackendGate["BackendGate (backend-gate.tsx)"]
    SetupGate["SetupGate (setup-gate.tsx)"]
    WorkspaceSidebar["WorkspaceSidebar (workspace-sidebar.tsx)"]
    StatusBar["StatusBar (status-bar.tsx)"]
    SystemNotifications["SystemNotifications (system-notifications.tsx)"]
    RepairAgentDock["RepairAgentDock (app-shell/repair-agent-dock.tsx)"]
    CommandPalette["CommandPalette (command-palette.tsx)"]
  end

  subgraph "Routing"
    TanStackRouter["TanStack Router"]
    Outlet["<Outlet /> component"]
  end

  subgraph "Backend State & Events"
    useBackendStatus["useBackendStatus() hook"]
    BackendAPI["FastAPI backend (port 3900)"]
    ElectronBridge["Electron preload bridge API"]
  end

  AppShell -->|renders| BackendGate
  BackendGate -->|wraps| SetupGate
  SetupGate -->|wraps| Outlet
  Outlet -->|renders| WorkspaceSidebar
  WorkspaceSidebar --> StatusBar
  WorkspaceSidebar --> SystemNotifications
  BackendGate --> RepairAgentDock
  AppShell --> CommandPalette
  AppShell --> Outlet
  BackendGate --> useBackendStatus
  StatusBar --> useBackendStatus
  SystemNotifications --> useBackendStatus
  useBackendStatus --> ElectronBridge
  ElectronBridge --> BackendAPI
  Outlet --> TanStackRouter
```

---

## 8. BackendGate Internal Logic

- Uses `useBackendStatus` to get the backend stage (`ready`, `failed`, `setup_required`, `installing`, etc.).
- Holds internal local state for elapsed time counter ticking during setup/install phases.
- Shows retry buttons and repair agent control on failure stages.
- Allows bypassing the gate if backend is online but marked busy (`unresponsive`), keeping the workspace accessible.
- Handles download progress percentage and package counts during installation.
- Repairs payload strings use `delimitedDiagnostic()` to capture backend logs in a scrubbed and delimited format, safe for repair agent consumption [backend-gate.tsx:45-85, 91-160]().

---

## 9. Workspace Sidebar Details

- Shows a toggleable compact rail or full sidebar with voice profile listings and navigation.
- Implements resizing with `usePaneResize` hook remembering user width preferences.
- Integrates feature navigation via `WorkspaceNavigation` and voice lists through `VoicesSidebar`.
- Includes settings shortcut button.
- Conditionally shows system notifications when backend is reachable.
- Uses platform detection (macOS vs. Windows/Linux) to adjust width values and UI style [workspace-sidebar.tsx:18-163]().

---

## 10. Status Bar Components & Metrics

The `StatusBar` displays:

- Backend state dot indicators with animations for transient states.
- Engine-specific icons (TTS, ASR, LLM).
- Dynamic resource usage bars for CPU, GPU VRAM, and memory.
- Performance profiles with controls accessible via popovers.
- Links to open detailed engine information.
- Uses React Query `useQuery` hooks for polling engines, device usage, and batch job statuses.
- Polling frequency constants are defined and configurable (e.g., `IDLE_STATUS_POLL_MS`) [status-bar.tsx:20-177]().

---

## Summary

The VoiceStudio Electron Renderer app shell orchestrates the foundational UI layout, routing, and backend readiness gating via:

- The `AppShell` root composition that controls workspace sidebar, command palette, status bar, and notifications.
- The `BackendGate` component, which ensures backend availability before exposing the workspace.
- The `SetupGate` onboarding and setup flow.
- Integration of TanStack Router for SPA navigation and React Query for data fetching and realtime event updates.
- Workspace components like the sidebar and status bar that reflect live backend and device state.

This layered and reactive structure ensures a robust, user-friendly desktop application that responds fluidly to backend lifecycle events and system conditions.

---

**Sources:**  
- `electron/src/renderer/src/components/app-shell/app-shell.tsx:1-75`  
- `electron/src/renderer/src/components/backend-gate.tsx:1-160`  
- `electron/src/renderer/src/components/setup-gate.tsx:1-154`  
- `electron/src/renderer/src/components/app-shell/workspace-sidebar.tsx:1-163`  
- `electron/src/renderer/src/components/app-shell/status-bar.tsx:1-178`  
- `electron/src/renderer/src/components/app-shell/system-notifications.tsx (tests):1-125`

---

# Page: API Client & Auth Session

# 7.2 API Client & Auth Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/profiles.py](backend/api/routers/profiles.py)
- [docs/electron-repair.md](docs/electron-repair.md)
- [docs/profile-portraits.md](docs/profile-portraits.md)
- [docs/specs/2026-08-13-remote-admin-session-hardening.md](docs/specs/2026-08-13-remote-admin-session-hardening.md)
- [electron/src/renderer/src/components/app-shell/voice-studio-agent.test.tsx](electron/src/renderer/src/components/app-shell/voice-studio-agent.test.tsx)
- [electron/src/renderer/src/components/app-shell/voice-studio-agent.tsx](electron/src/renderer/src/components/app-shell/voice-studio-agent.tsx)
- [electron/src/renderer/src/hooks/use-profiles.test.tsx](electron/src/renderer/src/hooks/use-profiles.test.tsx)
- [electron/src/renderer/src/hooks/use-profiles.ts](electron/src/renderer/src/hooks/use-profiles.ts)
- [electron/src/renderer/src/lib/api/generate.test.ts](electron/src/renderer/src/lib/api/generate.test.ts)
- [electron/src/renderer/src/lib/api/generate.ts](electron/src/renderer/src/lib/api/generate.ts)
- [electron/src/renderer/src/lib/api/profiles-transport.test.ts](electron/src/renderer/src/lib/api/profiles-transport.test.ts)
- [electron/src/renderer/src/lib/api/profiles.ts](electron/src/renderer/src/lib/api/profiles.ts)
- [electron/src/shared/api/authSession.test.ts](electron/src/shared/api/authSession.test.ts)
- [electron/src/shared/api/authSession.ts](electron/src/shared/api/authSession.ts)
- [electron/src/shared/api/authSessionWsTransport.test.ts](electron/src/shared/api/authSessionWsTransport.test.ts)
- [electron/src/shared/api/client.test.ts](electron/src/shared/api/client.test.ts)
- [electron/src/shared/components/RemoteBackendRecovery.test.jsx](electron/src/shared/components/RemoteBackendRecovery.test.jsx)
- [electron/src/shared/components/settings/RemoteBackendPanel.test.jsx](electron/src/shared/components/settings/RemoteBackendPanel.test.jsx)
- [electron/src/shared/test/backendCrash.http.test.ts](electron/src/shared/test/backendCrash.http.test.ts)
- [electron/src/shared/utils/prefKeys.js](electron/src/shared/utils/prefKeys.js)
- [electron/src/shared/utils/remoteBackendProbe.test.ts](electron/src/shared/utils/remoteBackendProbe.test.ts)
- [electron/src/shared/utils/remoteBackendProbe.ts](electron/src/shared/utils/remoteBackendProbe.ts)
- [tests/test_delete_after_commit_regression.py](tests/test_delete_after_commit_regression.py)
- [tests/test_profile_delete_regression.py](tests/test_profile_delete_regression.py)

</details>



This section provides a detailed technical overview of the shared API client and authentication session management within the VoiceStudio frontend renderer. It explains how the system handles authentication tokens and sessions (`authSession`), coordinates with the remote backend through probing and recovery mechanisms, manages request headers and retry behaviors, and organizes typed API modules such as `generate`, `profiles`, and related types.

---

## Purpose and Scope

The API client & auth session subsystem provides unified, typed access for the frontend React renderer (Electron) to the backend REST API. It ensures secure authenticated calls through short-lived backend-bound sessions and supports seamless backend failover and remote GPU worker integration.

Key responsibilities include:

- Secure session management with backend-bound short-lived tokens.
- Transparent token storage and refresh, supporting same-origin cookie or bearer token transports.
- Remote backend health probing, classification of backend reachability/failure modes, and recovery including logout and reload.
- Enforcement of request headers such as CSRF tokens and auth credentials.
- Retry and restart behavior on network or backend failures.
- Typed API client modules for voice generation, profile management, and related data structures.

---

## Auth Session Management

Authentication centers around a short-lived `authSession` token that the backend issues after exchanging a master API key. This token is securely stored and used for authenticated API requests.

### Session Types and Storage

VoiceStudio supports two primary authentication transport modes:

- **Cookie Transport**: For backend APIs on the same origin as the frontend page, an HttpOnly cookie is set by the backend during authentication. Clients send this cookie automatically; JavaScript cannot access the token.

- **Bearer Token Transport**: For cross-origin remote backends, the backend issues a bearer token (`authSession`) which the client stores encrypted and attaches as an `Authorization: Bearer` header on each request.

The token/session object saved in browser storage (`localStorage`) has this shape:

```ts
type StoredAdminSession = {
  token: string;      // The issued backend bearer token
  expiresAt: number;  // Expiry time in Unix seconds
  apiBase: string;    // Backend base URL to which session applies
};
```

To avoid accidental leakage, the original master key:

- Is accepted **only once** via the `exchangeApiKey` function.
- Is never persisted to storage or included in any WebSocket URL.
- Is removed from legacy storage on a successful session exchange.

Multiple utility functions manage the session storage lifecycle:

- `getAdminSession(apiBase, options)`: Retrieves and validates session from storage, returning null if expired.
- `clearAdminSession()`: Removes the stored session and advances an epoch to invalidate usages.
- `exchangeApiKey(master, options)`: Securely exchanges a master API key for a short-lived backend session. Handles cookie vs bearer token selection based on same-origin check.
- `revokeAdminSession(apiBase)`: Requests server to revoke the stored session, supporting logout.
- `requestWebSocketTicket()`: Obtains a temporary ticket token for authenticating WebSocket connections.

Session expiry is guarded by both server enforcement and client-side checks based on stored expiry timestamp.

### Same-Origin Detection

A utility `isSameOriginApi(apiBase, windowLike)` determines if the backend URL is same-origin as the page:

- Allows using cookie transport for enhanced security.
- Enforces normalized backend URLs without username/password or query parameters.

This check is critical to selecting authentication transport securely.

### Storage and Local Epoch

An epoch counter stored alongside the session token tracks session updates and prevents stale session races during concurrent tabs or reloads. The epoch increments on each session change to allow clients to ignore invalidated tokens promptly.

---

## Remote Backend Probing and Recovery

The API client includes logic to detect and handle remote backend availability, classify failures, and recover gracefully:

- Detects configured remote backend URLs stored in `localStorage` under `ov_backend_url`.
- Probes backends by sending an unauthenticated GET to `/health`.
- Classifies backend failures into kinds such as TLS failures, CORS errors, network errors, timeouts, HTTP errors, and "wrong port" signatures.
- Handles oversized or malformed health responses by rejecting the backend as invalid.
- On disabling the remote backend (e.g., user action or catastrophic failure), clears configuration, revokes stored sessions, and triggers app reload.

The health probe uses a bounded body size (16 KiB) and a timeout (default 5 seconds). It explicitly does **not** send any credentials with the unauthenticated health check, preventing leakage of secrets.

#### RemoteProbeResult Types

```ts
type RemoteProbeResult =
  | { ok: true; detail: string; target: string }
  | { ok: false; kind: RemoteProbeKind; status?: number; target: string };
```

Where `RemoteProbeKind` includes `"tls"`, `"cors"`, `"network"`, `"timeout"`, `"http"`, and `"wrong_port"`.

---

## API Client: Request Headers and Retry Behavior

The shared API client:

- Injects the current session token or cookie credentials in request headers depending on the transport mode.
- Attaches the CSRF token header `X-VoiceStudio-CSRF` if available.
- Handles retries conservatively, avoiding key leakage or replay.
- When network or backend errors occur, triggers recovery flows such as:

  - Removing invalid or expired sessions.
  - Disabling remote backends on fatal errors.
  - Forcing reloads or authentication retries.

The client is designed to be resilient for both local and remote backend operation modes.

---

## Typed API Modules

Several typed API interfaces encapsulate request/response schemas and client-side hooks, notably:

### Generate API

Located in `electron/src/renderer/src/lib/api/generate.ts` (not shown in full here), this module provides:

- Typed functions to call the `/generate` endpoint.
- Supports parameters for chunked TTS, voice design, and generation options.
- Handles streaming WebSocket generation.

### Profiles API

The API for voice profile operations (`/profiles`) includes:

- Listing profiles.
- Creating new voice clone or design profiles.
- Deleting profiles with clean backend asset removal.
- Replacing profile audio clips atomically.
- Managing portrait images.
- Hooks for React Query integration with optimistic updates and retry handling.

The renderer uses hooks like `useProfiles()`, `useCreateCloneProfile()`, `useReplaceProfileAudio()`, and `useDeleteProfile()` that internally call API functions and manage the React Query cache and UI notifications.

---

## Data Flow Overview

```mermaid
flowchart TB
  subgraph Frontend Renderer (Electron)
    direction TB
    UI[User Interface Components] --> Hooks[React Query Hooks: useProfiles, useGenerate]
    Hooks --> APIClient[Shared API Client - inject auth]
    APIClient --> AuthSession[Auth Session Handling]
  end

  subgraph Backend API (FastAPI)
    direction TB
    APIEndPoints[/profiles, /generate, /auth/session, /health/]
    AuthDB[Auth Tokens & Sessions]
    ProfileDB[Voice Profiles & Media files]
  end

  AuthSession <--> APIEndPoints
  APIClient --> APIEndPoints
  APIEndPoints --> AuthDB
  APIEndPoints --> ProfileDB
```

- The UI triggers hooks in the renderer that call specific API client functions.
- The shared API client attaches auth session tokens and headers.
- Auth session manages token retrieval from localStorage and refresh via key exchange.
- Backend API endpoints validate tokens and perform actions on profile or generation data.
- Backend health endpoints allow probing without authentication.
- On backend errors or auth failures, the API client triggers session revocation and recovery.

Sources:  
- `electron/src/shared/api/authSession.ts:1-222`  
- `electron/src/shared/utils/remoteBackendProbe.ts:1-164`  
- `electron/src/renderer/src/hooks/use-profiles.ts:1-179`  
- `backend/api/routers/profiles.py:1-155`  

---

## Code Entity Association Diagram: Natural Language to Code

```mermaid
graph LR
  UI["User Interface Components (Electron React)"] -->|calls| Hooks["React Query Hooks (useProfiles, useCreateCloneProfile, useDeleteProfile)"]
  Hooks -->|calls| API["TypeScript API Client modules"]
  API -->|uses| Auth["authSession Management (authSession.ts)"]
  API -->|calls HTTP endpoints| BackendAPI["FastAPI Backend endpoints (/profiles, /generate, /auth/session)"]
  BackendAPI -->|manages| DB["SQLite Database"]
  BackendAPI -->|accesses| MediaFiles["Profile media (audio, portraits)"]
  BackendAPI -->|issues| Sessions["Short-lived auth sessions and tokens"]

  subgraph Frontend Code Entities
    Hooks
    API
    Auth
  end

  subgraph Backend Code Entities
    BackendAPI
    DB
    MediaFiles
    Sessions
  end
```

This diagram shows how frontend UI components use hooks, which rely on typed API client modules and auth session management to communicate securely with backend REST API endpoints managing profiles, generation, and auth.

Sources:  
- `electron/src/renderer/src/hooks/use-profiles.ts:1-179`  
- `electron/src/shared/api/authSession.ts:1-222`  
- `backend/api/routers/profiles.py:1-155`  

---

## Request Lifecycle for Authenticated Calls

1. The API client attempts to get a valid stored auth session (`getAdminSession`).
2. If a session does not exist or is expired, the client can exchange a stored master key for a short-lived bearer token (`exchangeApiKey`).
3. The token is saved in localStorage with expiry metadata but never exposing the master key again.
4. For same-origin backends, cookie transport is preferred: the backend sets an HttpOnly cookie for the session.
5. API requests add headers:
   - `Authorization: Bearer <token>` for bearer transport.
   - `X-VoiceStudio-CSRF: <csrf-token>` when applicable.
6. When an API request fails with 401/403 or network errors, recovery logic:
   - Clears stored session.
   - If remote backend, may disable it and trigger reload.
   - Prompts user to re-authenticate if needed.
7. Requests retry on transient failures but do not re-send master keys.

---

## Key Classes and Functions

| Name                      | Location                                      | Role                                                                                               |
|---------------------------|-----------------------------------------------|--------------------------------------------------------------------------------------------------|
| `AuthSessionError`        | `electron/src/shared/api/authSession.ts`      | Custom error class for auth session failures.                                                    |
| `exchangeApiKey(master)`  | `electron/src/shared/api/authSession.ts`      | Exchanges master API key for short-lived backend session token; handles cookie vs bearer token.  |
| `getAdminSession(apiBase)`| `electron/src/shared/api/authSession.ts`      | Retrieves valid stored admin session from storage, or null if none/expired.                       |
| `clearAdminSession()`     | `electron/src/shared/api/authSession.ts`      | Clears the stored admin session from localStorage/epoch tracking.                                |
| `probeRemoteBackend(url)` | `electron/src/shared/utils/remoteBackendProbe.ts` | Probes a configured remote backend `/health` endpoint, classifies failure kinds.                  |
| `useProfiles()`           | `electron/src/renderer/src/hooks/use-profiles.ts` | React hook to query voice profiles with React Query and retry logic.                              |
| `useCreateCloneProfile()` | `electron/src/renderer/src/hooks/use-profiles.ts` | Hook for creating a new voice clone profile with optimistic cache updates and toast notifications.|
| `useDeleteProfile()`      | `electron/src/renderer/src/hooks/use-profiles.ts` | Deletes a profile with cache invalidation, deletion confirmation timeout, and error handling.    |

Sources:  
- `electron/src/shared/api/authSession.ts:1-222`  
- `electron/src/shared/utils/remoteBackendProbe.ts:1-164`  
- `electron/src/renderer/src/hooks/use-profiles.ts:1-179`  

---

## Summary

The API client and authentication session subsystem in VoiceStudio plays a vital role in securely managing communication between the Electron frontend and FastAPI backend. It leverages short-lived tokens with strict storage policies, safe synchronous cookie handling on same-origin, and robust remote backend probing and recovery.

By exposing typed API modules and React hooks, this layer abstracts authentication concerns and backend availability, enabling feature pages to request generation, profile management, and more with seamless error recovery, ensuring smooth user experience regardless of local or remote backend deployment.

---

# References

- `electron/src/shared/api/authSession.ts:1-222`  
- `electron/src/shared/utils/remoteBackendProbe.ts:1-164`  
- `electron/src/renderer/src/hooks/use-profiles.ts:1-179`  
- `backend/api/routers/profiles.py:1-155`

---

# Page: Feature Pages & Workflows

# Feature Pages & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/branding.md](docs/branding.md)
- [docs/calls.md](docs/calls.md)
- [docs/integration-directory.md](docs/integration-directory.md)
- [docs/production-private-api.md](docs/production-private-api.md)
- [electron/src/main/crash-journal.test.ts](electron/src/main/crash-journal.test.ts)
- [electron/src/main/crash-journal.ts](electron/src/main/crash-journal.ts)
- [electron/src/main/crash-report.test.ts](electron/src/main/crash-report.test.ts)
- [electron/src/main/pro-license.test.ts](electron/src/main/pro-license.test.ts)
- [electron/src/main/pro-license.ts](electron/src/main/pro-license.ts)
- [electron/src/renderer/src/features/clone/engine-language-picker.test.tsx](electron/src/renderer/src/features/clone/engine-language-picker.test.tsx)
- [electron/src/renderer/src/features/clone/engine-language-picker.tsx](electron/src/renderer/src/features/clone/engine-language-picker.tsx)
- [electron/src/renderer/src/features/clone/language-picker.test.tsx](electron/src/renderer/src/features/clone/language-picker.test.tsx)
- [electron/src/renderer/src/features/clone/language-picker.tsx](electron/src/renderer/src/features/clone/language-picker.tsx)
- [electron/src/renderer/src/features/dub/use-dub-live-preview-playback.test.tsx](electron/src/renderer/src/features/dub/use-dub-live-preview-playback.test.tsx)
- [electron/src/renderer/src/features/dub/use-dub-live-preview.test.tsx](electron/src/renderer/src/features/dub/use-dub-live-preview.test.tsx)
- [electron/src/renderer/src/features/dub/use-dub-live-preview.ts](electron/src/renderer/src/features/dub/use-dub-live-preview.ts)
- [electron/src/renderer/src/features/home/home-contributors.tsx](electron/src/renderer/src/features/home/home-contributors.tsx)
- [electron/src/renderer/src/features/home/home-page.test.tsx](electron/src/renderer/src/features/home/home-page.test.tsx)
- [electron/src/renderer/src/features/integrations/integration-detail-page.test.tsx](electron/src/renderer/src/features/integrations/integration-detail-page.test.tsx)
- [electron/src/renderer/src/features/integrations/integration-detail-page.tsx](electron/src/renderer/src/features/integrations/integration-detail-page.tsx)
- [electron/src/renderer/src/features/integrations/integration-setup.test.ts](electron/src/renderer/src/features/integrations/integration-setup.test.ts)
- [electron/src/renderer/src/features/integrations/mcp-setup.ts](electron/src/renderer/src/features/integrations/mcp-setup.ts)
- [electron/src/renderer/src/features/integrations/setup-registry.ts](electron/src/renderer/src/features/integrations/setup-registry.ts)
- [electron/src/renderer/src/features/longform/longform-page.tsx](electron/src/renderer/src/features/longform/longform-page.tsx)
- [electron/src/renderer/src/features/workflows/workflow-inputs.tsx](electron/src/renderer/src/features/workflows/workflow-inputs.tsx)
- [electron/src/renderer/src/features/workflows/workflow-model.test.ts](electron/src/renderer/src/features/workflows/workflow-model.test.ts)
- [electron/src/renderer/src/features/workflows/workflow-model.ts](electron/src/renderer/src/features/workflows/workflow-model.ts)
- [electron/src/renderer/src/features/workflows/workflow-operations.test.ts](electron/src/renderer/src/features/workflows/workflow-operations.test.ts)
- [electron/src/renderer/src/features/workflows/workflow-operations.ts](electron/src/renderer/src/features/workflows/workflow-operations.ts)
- [electron/src/renderer/src/features/workflows/workflow-run-store.ts](electron/src/renderer/src/features/workflows/workflow-run-store.ts)
- [electron/src/renderer/src/features/workflows/workflow-runner.tsx](electron/src/renderer/src/features/workflows/workflow-runner.tsx)
- [electron/src/renderer/src/features/workflows/workflow-runtime.ts](electron/src/renderer/src/features/workflows/workflow-runtime.ts)
- [electron/src/renderer/src/features/workflows/workflows-page.tsx](electron/src/renderer/src/features/workflows/workflows-page.tsx)
- [electron/tests/workflow-execution-smoke.mjs](electron/tests/workflow-execution-smoke.mjs)
- [tests/test_engine_language_options.py](tests/test_engine_language_options.py)
- [tests/test_perf_operation_budgets.py](tests/test_perf_operation_budgets.py)

</details>



This section provides an in-depth technical tour of the primary feature pages and workflows implemented in the VoiceStudio Electron renderer. It covers the home/launchpad, clone page with quality controls and language pickers, dubbing workspace with live preview synthesis, longform editors for audiobooks and stories, project and settings pages, the integrations directory, and the sophisticated Workflows automation builder.

---

## 1. Home & Launchpad

The home page serves as the user's launchpad for major features and displays contributor credits.

### Implementation Details

- **Component:** `HomePage` in `electron/src/renderer/src/features/home/home-page.tsx` (not provided in snippet but inferred)
- **Contributors grid:** Implemented in `HomeContributors` (`electron/src/renderer/src/features/home/home-contributors.tsx`)
  - Displays avatars arranged in three tapered rows with the "All Contributors" link at the end.
  - Uses grid styling to position contributors.
  - Clicking on a contributor or the "All" link opens their GitHub or project contributing page externally through Electron's bridge (`getBridge().files.openExternal()`).

### Data Flow

- Contributors info are sourced from a local module `homeContributors` providing an array of contributor objects.
- Clicking results in Electron shell's external open command via bridge.

```mermaid
flowchart LR
  subgraph Renderer [Electron Renderer]
    HomePage --> HomeContributors["HomeContributors Component"]
    HomeContributors --> GitHubLink["External URL (GitHub Profile)"]
    HomeContributors --> Bridge[getBridge() - Electron IPC]
  end
  subgraph ElectronShell
    Bridge --> OS["OS: open external URL"]
  end
```

Sources: `electron/src/renderer/src/features/home/home-contributors.tsx:1-128` and `electron/src/renderer/src/features/home/home-page.test.tsx:1-122`

---

## 2. Clone Page — Quality Controls & Language Pickers

The clone feature allows voice cloning with user-adjustable quality controls and language selections.

### Implementation Details

- **Language Picker Component:** `LanguagePicker` (`electron/src/renderer/src/features/clone/language-picker.tsx`)
  - Provides searchable dropdown with language flags and native names.
  - Supports disabling unsupported languages depending on the active TTS engine capabilities.
  - Supports multi-language selection via `MultiLanguagePicker` wrapper.
  - Updates global clone settings or passes changes up via callback.

- **Test Coverage:** `language-picker.test.tsx` extensively tests features like filtering options, keyboard navigation, propagating supported languages, and debounced behavior.

### Data Flow

- Language options originate from a shared list `LANGUAGES` and filtered/generated by supporting engine language capabilities.
- Changing language triggers a callback or sets global clone settings store.
- Capability state and model labels are used to display UI hints.

```mermaid
flowchart TD
  LanguagePicker --> LANGUAGES["LANGUAGES constant"]
  LanguagePicker --> CloneSettingsStore["useCloneSetting / setCloneSetting"]
  LanguagePicker --> UI["SearchableSelect UI / LanguageFlag Components"]
  LanguagePicker -.-> SupportedLanguages["supportedOptions prop"]
  LanguagePicker -.-> onValueChange["onValueChange callback"]
```

Sources: `electron/src/renderer/src/features/clone/language-picker.tsx:1-189`, `electron/src/renderer/src/features/clone/language-picker.test.tsx:1-131`

---

## 3. Dubbing Workspace & Live Preview

The dubbing page supports end-to-end video dubbing workflows with live preview audio playback of generated speech synthesis segments.

### Live Preview Hook

- **Hook:** `useDubLivePreview` (`electron/src/renderer/src/features/dub/use-dub-live-preview.ts`)
  - Manages WebSocket connection to TTS backend streaming `/ws/tts` for live text-to-audio synthesis.
  - Starts streaming only if enabled, the segment text is non-empty, and streaming is supported.
  - Handles playing and stopping streaming audio via `createStreamingPreview`.
  - Throttles notification errors with Sonner toast.
  - Provides debounced live text preview with intent cancellation to avoid race conditions.

### Playback Management

- Playback and synthesis locks are coordinated via `acquireSynthesis` and `claimPlayback` to avoid resource conflicts.
- Graceful cleanup with release of synthesis slots and WebSocket closure on toggle, errors, or component unmount.

```mermaid
flowchart LR
  DubPage["Dub Page"]
  useDubLivePreview --> WebSocket["Connect to backend /ws/tts"]
  WebSocket --> TTSBackend["FastAPI TTS streaming endpoint"]
  TTSBackend --> WebSocket
  useDubLivePreview --> createStreamingPreview["Audio Playback via createStreamingPreview"]
  useDubLivePreview --> SynthesisLock["acquireSynthesis / release synthesis lock"]
  useDubLivePreview --> AppActivity["beginAppActivity synthesis state"]
  DubPage --> useDubLivePreview
```

Sources: `electron/src/renderer/src/features/dub/use-dub-live-preview.ts:1-189`, `electron/src/renderer/src/features/dub/use-dub-live-preview-playback.test.tsx:1-132`

---

## 4. Longform Editors — Stories & Audiobooks

Longform synthesis is supported by editing interfaces including script import, cast mapping, caching, and export functionalities.

### Implementation Details

- **Editors:** Implemented in components such as `longform-page.tsx` (not shown but referenced).
- Parsing and rendering of chapters and spans transform uploaded EPUB, plain text, or PDFs into chapters for audiobook generation.
- Cache keys and manifests support durable resume and incremental synthesis.
- Output formats include standard audiobook containers like M4B with chapter markers.

This area is a complex feature encapsulated as part of the frontend that coordinates with backend services for chapter parsing and rendering audio.

Sources: Inferred from repo structure (`electron/src/renderer/src/features/longform`), covered in other detailed sections.

---

## 5. Projects, Settings Page & System Preferences

### Projects

- Project support is likely provided as workspace/tab management, handled by app shell and state management layers.

### Settings Page

- Settings UI offers multiple tabs (engines, models, storage, network, LLM providers, privacy, logs).
- Uses a modular pattern with "use-settings-action" to bind controls to store updates.
- Allows compute device targeting and remote backend selection via `RemoteBackendPanel`.

Sources: Referenced in roadmap, detailed in section 7.4 (not included here).

---

## 6. Integration Directory

Integration is managed as a directory offering plug-ins, automation connectors, and API configuration presets.

### Implementation Details

- **Catalog & Registry:** `INTEGRATION_CATALOG` and `INTEGRATION_CATEGORIES` define structured metadata.
- Supports extensible "Works with VoiceStudio" badges linking to external docs and setup instructions.
- Integration cards offer runnable snippets or manual configuration blocks for various automation platforms like n8n and MCP server.
- MCP setup files are generated dynamically with safe URL verification and credential redaction.

This integration system facilitates seamless third-party extensions like telephony, agents SDK, and remote GPU workers.

Sources: `electron/src/renderer/src/features/integrations/setup-registry.ts` (partial), tests in `integration-setup.test.ts`

---

## 7. Workflows Automation Builder

VoiceStudio features a graphical automation builder enabling users to create workflows comprising synthesis steps, conditionals, agents, and external calls.

### Data Model

- **Workflow Step Kinds:** Defined in `workflow-model.ts` as `StepKind` with types such as `'start'`, `'agent'`, `'speak'`, `'condition'`, `'call'`, `'normalize'`, `'audio'`, `'transcribe'`, `'translate'`, `'convert'`, `'end'`.
- **WorkflowStep interface:** Holds fields like id, kind, position (canvas coordinates), step-specific text, voiceId, language, phone number, etc.
- **Connections:** Modeled as graph edges referencing step IDs.
- **WorkflowDocument:** Encapsulates a full workflow graph with metadata, steps, and connections.
- **WorkflowLibrary:** Manages multiple workflows with an activeId and cleanup hints.

### Workflow Factory Functions

- `makeStep(kind, position)`: constructs a new step with unique ID.
- `makeWorkflow(name, autoNamed)`: creates a workflow with a default linear start → speak → end chain.
- `makeCallWorkflow(name, brief)`: variant that uses call steps instead of speech steps.

### Validation & Parsing

- `parseWorkflowLibrary(raw, untitled)`: Safely parses JSON from storage, validates structure, enforces schema per field, sanitizes length limits and types.
- Also repairs and duplicates names avoiding conflicts.

### Workflow Editing & Execution

- Workflows are rendered graphically using a canvas system (not detailed here).
- Execution is handled separately, with `workflow-runner.tsx` and `workflow-runtime.ts` controlling step action dispatch and asynchronous APIs.

### Mermaid Diagram: Natural Language to Code Entities (Workflows)

```mermaid
flowchart TD
  subgraph Natural Language
    NL_Workflows["Workflow Automation Builder"]
    NL_Steps["Workflow Feature: Steps, Conditions, Calls"]
    NL_Editor["Canvas Editor UI"]
  end
  subgraph Code Entities
    Model_TS["workflow-model.ts: WorkflowStep, WorkflowDocument"]
    Parse_Func["workflow-model.ts: parseWorkflowLibrary()"]
    Maker_Funcs["workflow-model.ts: makeStep(), makeWorkflow()"]
    Runner_TSX["workflow-runner.tsx: UI Execution Interfaces"]
    Runtime_TS["workflow-runtime.ts: Step Execution Engine"]
  end
  NL_Workflows --> NL_Steps
  NL_Steps --> NL_Editor
  NL_Editor --> Model_TS
  Model_TS --> Parse_Func
  Model_TS --> Maker_Funcs
  NL_Editor --> Runner_TSX
  Runner_TSX --> Runtime_TS
```

This diagram shows how the abstract "Workflow" concept maps to concrete TS interfaces and functions implementing the data model, parsing, creation, and running in the renderer.

Sources: `electron/src/renderer/src/features/workflows/workflow-model.ts:1-149`, inferred surrounding files for runner and runtime.

---

## Summary Table of Main Feature Code Locations

| Feature/Component           | Primary File(s) & Lines                           | Brief Description                                       |
|-----------------------------|-------------------------------------------------|---------------------------------------------------------|
| Home Page & Contributors     | `features/home/home-contributors.tsx:1-128`     | Contributor avatars grid, external profile open handlers |
| Clone Language Picker        | `features/clone/language-picker.tsx:1-189`      | Searchable multi-language selection with support guards  |
| Dub Live Preview Hook        | `features/dub/use-dub-live-preview.ts:1-189`    | Streaming TTS playback over WebSocket, synthesis lock    |
| Workflow Data Model & Parse  | `features/workflows/workflow-model.ts:1-149`    | Structured workflow document types, parsing, factory     |
| Integrations & Setup         | `features/integrations/setup-registry.ts` (partial) | Integration metadata, MCP/n8n setup exports               |

---

## Additional Technical Notes on Workflows

- Workflow conditions support different string matches: `'contains'`, `'equals'`, `'starts'`, `'ends'`.
- Step texts are truncated and sanitized from storage to prevent corruption or abuse.
- Supported providers for translation steps are `'argos'` and `'nllb'`.
- Each step stores a 2D position used for graphical representation.

---

# Diagrams Bridging Natural Language Concept to Code Entities

### Diagram 1: Feature Pages Mapping to Renderer Components & Files

```mermaid
flowchart TB
  "Home/Landing Page" --> "HomeContributors [home-contributors.tsx]"
  "Clone Page" --> "LanguagePicker [clone/language-picker.tsx]"
  "Dubbing Workspace" --> "useDubLivePreview Hook [dub/use-dub-live-preview.ts]"
  "Longform Editors" --> "LongformPage & Related Components [longform/longform-page.tsx]"
  "Settings Page" --> "Settings UI & RemoteBackendPanel (7.4)"
  "Integrations Directory" --> "Integration Setup & Catalog [integrations/setup-registry.ts]"
  "Workflows Builder" --> "Workflow Model & Runner [workflows/workflow-model.ts]"
```

### Diagram 2: Workflow Automation Stack

```mermaid
flowchart TD
  UserUI["Workflow Builder Canvas UI"] --> WorkflowModel["Workflow Data Model (workflow-model.ts)"]
  WorkflowModel --> WorkflowParse["parseWorkflowLibrary()"]
  WorkflowModel --> WorkflowExec["workflow-runner.tsx / workflow-runtime.ts"]
  WorkflowExec --> BackendAPI["Backend calls (e.g. speech synthesis)"]
  WorkflowExec --> AudioSystem["Audio Playback"]
```

---

# Summary

This page detailed the renderer's major feature pages and their implementation approach.

From the home page launchpad, clone page's advanced language picker, to the live dubbing preview with streaming synthesis, the frontend tightly integrates user interactions with backend services.

The workflows automation builder stands out as a powerful graphical tool, enabling users to assemble multi-step automation graphs with conditional logic and synthesis steps, underpinned by rich type-safe models and resilient parsing.

Each feature's components and hooks are carefully designed for robust state, resource, and async flow management, achieving responsive and user-friendly UI experiences.

---

# Sources

- `electron/src/renderer/src/features/home/home-contributors.tsx:1-128`
- `electron/src/renderer/src/features/home/home-page.test.tsx:1-122`
- `electron/src/renderer/src/features/clone/language-picker.tsx:1-189`
- `electron/src/renderer/src/features/clone/language-picker.test.tsx:1-131`
- `electron/src/renderer/src/features/dub/use-dub-live-preview.ts:1-189`
- `electron/src/renderer/src/features/dub/use-dub-live-preview-playback.test.tsx:1-132`
- `electron/src/renderer/src/features/workflows/workflow-model.ts:1-149`
- `electron/src/renderer/src/features/integrations/setup-registry.ts` (partial references)
- Additional inferred from repo structure and roadmap documents

---

# Page: Settings UI & Performance Controls

# Settings UI & Performance Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/settings.py](backend/api/routers/settings.py)
- [backend/api/routers/system.py](backend/api/routers/system.py)
- [backend/api/schemas.py](backend/api/schemas.py)
- [backend/core/nvidia_smi.py](backend/core/nvidia_smi.py)
- [docs/STRUCTURE.md](docs/STRUCTURE.md)
- [docs/electron-performance.md](docs/electron-performance.md)
- [docs/specs/2026-08-13-remote-admin-session-hardening.md](docs/specs/2026-08-13-remote-admin-session-hardening.md)
- [electron/src/renderer/src/features/settings/performance-settings.test.tsx](electron/src/renderer/src/features/settings/performance-settings.test.tsx)
- [electron/src/renderer/src/features/settings/performance-settings.tsx](electron/src/renderer/src/features/settings/performance-settings.tsx)
- [electron/src/renderer/src/features/settings/use-settings-action.test.ts](electron/src/renderer/src/features/settings/use-settings-action.test.ts)
- [electron/src/renderer/src/features/settings/use-settings-action.ts](electron/src/renderer/src/features/settings/use-settings-action.ts)
- [electron/src/shared/api/authSession.test.ts](electron/src/shared/api/authSession.test.ts)
- [electron/src/shared/api/authSession.ts](electron/src/shared/api/authSession.ts)
- [electron/src/shared/api/authSessionWsTransport.test.ts](electron/src/shared/api/authSessionWsTransport.test.ts)
- [electron/src/shared/api/client.test.ts](electron/src/shared/api/client.test.ts)
- [electron/src/shared/components/RemoteBackendRecovery.test.jsx](electron/src/shared/components/RemoteBackendRecovery.test.jsx)
- [electron/src/shared/components/settings/RemoteBackendPanel.test.jsx](electron/src/shared/components/settings/RemoteBackendPanel.test.jsx)
- [electron/src/shared/test/backendCrash.http.test.ts](electron/src/shared/test/backendCrash.http.test.ts)
- [electron/src/shared/utils/prefKeys.js](electron/src/shared/utils/prefKeys.js)
- [electron/src/shared/utils/remoteBackendProbe.test.ts](electron/src/shared/utils/remoteBackendProbe.test.ts)
- [electron/src/shared/utils/remoteBackendProbe.ts](electron/src/shared/utils/remoteBackendProbe.ts)
- [tests/backend/test_compute_device_settings.py](tests/backend/test_compute_device_settings.py)
- [tests/fixtures/api_routes.txt](tests/fixtures/api_routes.txt)
- [tests/test_hf_mirror_settings.py](tests/test_hf_mirror_settings.py)
- [tests/test_llm_providers_router.py](tests/test_llm_providers_router.py)
- [tests/test_nvidia_gpu_selection.py](tests/test_nvidia_gpu_selection.py)
- [tests/test_router_smoke.py](tests/test_router_smoke.py)
- [tests/test_sidecar_stdout_isolation_1428.py](tests/test_sidecar_stdout_isolation_1428.py)
- [tests/test_structure_doc.py](tests/test_structure_doc.py)

</details>



This page details the **Settings** user interface (UI) in VoiceStudio, focusing on the architecture and implementation of the settings page tabs, the pattern used to apply and persist settings (`use-settings-action`), compute target selection logic, and the `RemoteBackendPanel` that enables remote GPU compute integration. It covers the structure of both frontend and backend components, data flow, and relevant APIs supporting performance controls and privacy/logging panels.

VoiceStudio's settings page groups configuration areas under several tab categories: Engines, Models, Storage, Network, LLM Providers, Performance, Privacy, and Logs. Each tab panel manages domain-specific settings or diagnostics and interacts with the backend through a centralized settings router.

---

## Settings Page Tabs Overview

The Settings UI is divided into multiple tab panels that encapsulate discrete configuration areas:

- **Engines**: Selection and configuration of TTS and ASR engines.
- **Models**: Management of downloaded models, installation progress, unloading, and cache cleanup.
- **Storage**: Disk usage, pruning policies for history and temporary files.
- **Network**: Settings related to network sharing, Tailscale integration, and proxy.
- **LLM Providers**: Management of Large Language Model backends for translation and text rewriting.
- **Performance**: Hardware detection, compute device selection (CPU/GPU), performance profiles, and runtime tuning.
- **Privacy**: Configuration of data retention and handling policies.
- **Logs**: Aggregated logs from backend, frontend, and native components with clear/reset options.

These tab panels are orchestrated in the React frontend and backed by REST endpoints in the FastAPI backend, specifically under the `/api/settings` router scope.

**Sources:**  
[frontend/src/pages/Settings.jsx:69-85]()  
[frontend/src/components/settings/settingsCategories.jsx:1-16]()  
[backend/api/routers/settings.py:27-31]()

---

## use-settings-action Pattern

VoiceStudio follows a compositional hook pattern for manipulating settings called `use-settings-action` implemented in React hooks. This pattern abstracts the repeated boilerplate of:

- Initiating API calls for settings mutations or queries.
- Handling loading, success, error states.
- Dispatching local store updates or cache invalidation.
- Providing optimized state selectors for react components to reduce unnecessary re-renders.

This pattern enables tab panels and individual controls to declaratively call backend APIs (for example, saving an HF token or changing a performance profile) with standard lifecycle management, improving consistency and robustness of the UI.

The hooks integrate tightly with TanStack Query for remote data fetching and mutation, providing automatic retries and cache synchronization aligned with the backend's state.

**Sources:**  
[frontend/src/renderer/src/features/settings/use-settings-action.ts:1-70]()  
[frontend/src/renderer/src/features/settings/use-settings-action.test.ts:1-50]()

---

## Compute Target Selection

VoiceStudio supports multi-GPU NVIDIA hosts and diverse hardware by allowing users to specify the compute device used for generation:

- On machines with multiple GPUs, a user can override the default device visibility by setting the `CUDA_VISIBLE_DEVICES` environment variable.
- The backend exposes validated endpoints `/api/settings/cuda-device` and `/api/settings/compute-device` to query and apply this selection.
- If the user disables GPUs explicitly or if GPUs are unavailable, the app falls back to CPU.
- A "Torch Compile" toggle is exposed to disable PyTorch's torch.compile feature, which circumvents known out-of-memory issues on Windows and other platforms.
- The UI shows hardware readouts such as GPU / VRAM usage, model loading progress, and actual execution device per active engine.

The backend module `backend/api/routers/system.py` handles underlying device detection and GPU reporting:
- It tries to detect NVIDIA CUDA GPUs, Apple Silicon MPS, or Intel XPU devices.
- Provides VRAM and GPU name info for reporting to the UI.
  
Users' compute preferences persist via the settings store but require app restart to activate.

### Diagram: Compute Device Selection Flow

```mermaid
flowchart TD
    subgraph Frontend
        User["User selects Compute Device in UI"]
        SelectCompute["ComputeDeviceSelector UI"]
        SettingsPanel["Performance Tab Panel"]
        User --> SelectCompute --> SettingsPanel --> |API PUT| APIClient["client.ts API Client"]
    end

    subgraph Backend
        APIClient --> SettingsAPI["/api/settings/cuda-device (PUT)"]
        SettingsAPI --> Prefs["core/prefs.py: store CUDA_VISIBLE_DEVICES"]
        Prefs --> ProcessEnv["Process environment on next restart"]
        BackendDetect["backend/api/routers/system.py: GPU & device detection"] --> GPUInfo["GPU Name, VRAM info"]
        APIClient --> BackendDetect
    end
```

**Sources:**  
[backend/api/routers/system.py:30-170]()  
[backend/api/routers/settings.py:101-166]()  
[electron/src/renderer/src/features/settings/performance-settings.tsx:1-90]()  
[docs/electron-performance.md:1-39]()

---

## RemoteBackendPanel

This panel allows the VoiceStudio frontend to connect transparently to a remote backend instance (e.g., a dedicated GPU server). It alters the API base URL and maintains short-lived authenticated admin sessions.

Key points:

- Uses `localStorage` keys `ov_backend_url` and `ov_api_key` to persist remote backend URL and legacy master key.
- Migrates legacy master keys to short-lived bearer `admin sessions` handled by the `authSession` module.
- Probes the remote backend health endpoint (`/health`) unauthenticated for connection validation.
- Supports revoking and disabling remote sessions, reverting to the local backend.
- Implements strict guardrails to avoid leaking credentials in fetch requests.
- The remote admin session protocol ensures tokens are stored securely and expires within hours.
- The UI exposes controls to test, enable, or disable remote backend use, showing reachability and version info.

### Diagram: Remote Backend Configuration & Probe

```mermaid
flowchart TD
    subgraph RemoteBackendPanel (Frontend)
        UI["RemoteBackendPanel UI"]
        LocalStorage["Browser LocalStorage\n(ov_backend_url, ov_api_key)"]
        AuthSession["authSession.ts\nAdmin session management"]
        Fetch["fetch()"]
        UI --> LocalStorage
        UI --> AuthSession
        AuthSession --> Fetch
    end

    subgraph Remote Backend (VoiceStudio Server)
        HealthEndpoint["GET /health\nPublic unauthenticated"]
        AuthLogin["POST /api/auth/session\nSession exchange"]
        AuthLogout["POST /api/auth/session/revoke"]
        HealthEndpoint --> AuthLogin --> AuthLogout
    end

    Fetch --> HealthEndpoint
```

**Sources:**  
[electron/src/shared/components/settings/RemoteBackendPanel.jsx:1-50]()  
[electron/src/shared/utils/remoteBackendProbe.ts:1-163]()  
[electron/src/shared/api/authSession.ts:1-211]()  
[electron/src/shared/api/authSession.test.ts:1-189]()

---

## Backend Settings Router (API)

The FastAPI `settings` router (`backend/api/routers/settings.py`) manages REST endpoints for settings persistence and query. It is protected by an administrative guard (`require_admin`) to ensure only authenticated local or API key-authorized access.

Important endpoints include:

- HF Token management (`/hf-token`): Save, clear, and query Hugging Face API tokens securely [lines 53-94].
- Performance Profile (`/performance-profile`): Get and set speed/quality presets globally or per engine family [lines 110-166].
- Torch Compile toggle (`/perf/torch-compile-disabled`): Enable/disable the PyTorch compile workaround [around lines 96-116].
- Storage and log cleanup: Clear temporary files and logs [later in the file].
  
The router delegates persistence to the `core.prefs` and `services.settings_store` modules, with concurrency protections against changing settings during active jobs.

### High-Level Setting Update Flow

```mermaid
sequenceDiagram
    participant FE as Frontend UI
    participant API as /api/settings (FastAPI)
    participant PREFS as core.prefs
    participant JOBS as core.job_store

    FE->>API: PUT /performance-profile {tier, family}
    API->>JOBS: Check active jobs
    JOBS-->>API: No active jobs?
    API->>PREFS: Update settings atomically
    PREFS-->>API: Persist state
    API-->>FE: Return updated profile state
```

**Sources:**  
[backend/api/routers/settings.py:53-166]()  
[backend/api/routers/settings.py:96-117]()  
[tests/fixtures/api_routes.txt:5-49]()

---

## Performance Profiles & Hardware Detection

VoiceStudio supports multiple performance profiles that balance speed and quality. These profiles (fast, balanced, quality, max, auto) can be assigned globally or per engine family. The backend applies compatible model selections and manages budgets according to these profiles.

Hardware detection is done at startup and periodically:

- CPU model, physical/logical core count, frequency.
- GPU presence, type (NVIDIA/AMD/Apple Silicon), VRAM.
- CUDA availability and selected device.
- Total RAM and disk availability.

The frontend displays these readings under the Performance tab and uses them to guide user choices and warn about unavailable options.

The backend uses `torch.cuda` and platform-specific utilities to detect devices (`backend/api/routers/system.py`), caching results for performance.

---

## Privacy and Logs Panels

The logs tabs aggregate and display various logs with options to clear them safely:

- Backend Python logs.
- Frontend Console logs.
- Native Tauri process logs.

The Privacy tab exposes data retention controls that prune old database rows and historical audio assets via backend endpoints.

Clear log actions invoke controlled APIs to remove or truncate stored log files; these actions are guarded by the same admin privilege layer.

---

## Summary Diagram: Settings UI to Backend Persistence Architecture

```mermaid
graph TD
    subgraph "Frontend (React)"
        SettingsSidebar["SettingsSidebar.jsx"]
        SettingsRoot["Settings.jsx"]
        Tabs["Individual Tab Panels"]
        Actions["use-settings-action hooks"]
        APIClient["client.ts Axios API Client"]
        SettingsSidebar --> SettingsRoot --> Tabs --> Actions --> APIClient
    end

    subgraph "Backend (FastAPI)"
        SettingsRouter["/api/settings\n(APIRouter, require_admin)"]
        Preferences["core.prefs.py\nencrypted prefs layer"]
        SettingsStore["services/settings_store.py\nSettings persistence"]
        JobStore["core.job_store.py\nActive jobs guard"]
        SettingsRouter --> Preferences
        SettingsRouter --> SettingsStore
        SettingsRouter -.-> JobStore
    end
```

---

## Recommended Source Files

| Purpose | Location |
|---------|----------|
| Settings API routes including HF tokens and performance profiles | `backend/api/routers/settings.py` |
| System capability and device detection | `backend/api/routers/system.py` |
| React settings UI orchestration | `frontend/src/pages/Settings.jsx` |
| Settings sidebar category declarations | `frontend/src/components/settings/settingsCategories.jsx` |
| API client and auth session helpers | `electron/src/shared/api/client.ts`, `electron/src/shared/api/authSession.ts` |
| Remote backend probe and session management | `electron/src/shared/utils/remoteBackendProbe.ts`, `electron/src/shared/api/authSession.ts` |
| Performance settings UI components and hooks | `electron/src/renderer/src/features/settings/performance-settings.tsx` and `use-settings-action.ts` |

---

# Appendix: Glossary of Relevant Terms

| Term | Description |
|------|-------------|
| **use-settings-action** | React hook pattern used to alter settings with full lifecycle and error management. |
| **performance profile** | User-configured preset controlling speed and quality trade-offs for engines on given hardware. |
| **compute device** | Backend execution target, typically CPU or a selected CUDA GPU. |
| **Torch Compile toggle** | Boolean flag to disable PyTorch's torch.compile feature to evade platform-specific bugs. |
| **RemoteBackendPanel** | React panel to configure the frontend to use a remote VoiceStudio backend. |
| **admin session** | Short-lived authentication token exchanged from legacy API key for remote admin operations. |
| **HF token** | Hugging Face authentication token persisted securely for accessing model repositories. |


---

# References

- `backend/api/routers/settings.py` (lines 1-169)  
- `backend/api/routers/system.py` (lines 1-170)  
- `frontend/src/pages/Settings.jsx` (lines 60-95, 140-160)  
- `frontend/src/components/settings/settingsCategories.jsx` (lines 1-16, 40-100)  
- `electron/src/shared/utils/remoteBackendProbe.ts` (lines 1-164)  
- `electron/src/shared/api/authSession.ts` (lines 1-211)  
- `electron/src/renderer/src/features/settings/performance-settings.tsx` (partial)  
- `electron/src/renderer/src/features/settings/use-settings-action.ts` (partial)  
- Related test files and documentation notes for context and validation.

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/src/renderer/src/i18n/locales/ar.json](electron/src/renderer/src/i18n/locales/ar.json)
- [electron/src/renderer/src/i18n/locales/de.json](electron/src/renderer/src/i18n/locales/de.json)
- [electron/src/renderer/src/i18n/locales/en.json](electron/src/renderer/src/i18n/locales/en.json)
- [electron/src/renderer/src/i18n/locales/es.json](electron/src/renderer/src/i18n/locales/es.json)
- [electron/src/renderer/src/i18n/locales/fr.json](electron/src/renderer/src/i18n/locales/fr.json)
- [electron/src/renderer/src/i18n/locales/hi.json](electron/src/renderer/src/i18n/locales/hi.json)
- [electron/src/renderer/src/i18n/locales/id.json](electron/src/renderer/src/i18n/locales/id.json)
- [electron/src/renderer/src/i18n/locales/it.json](electron/src/renderer/src/i18n/locales/it.json)
- [electron/src/renderer/src/i18n/locales/ja.json](electron/src/renderer/src/i18n/locales/ja.json)
- [electron/src/renderer/src/i18n/locales/ko.json](electron/src/renderer/src/i18n/locales/ko.json)
- [electron/src/renderer/src/i18n/locales/nl.json](electron/src/renderer/src/i18n/locales/nl.json)
- [electron/src/renderer/src/i18n/locales/pl.json](electron/src/renderer/src/i18n/locales/pl.json)
- [electron/src/renderer/src/i18n/locales/pt.json](electron/src/renderer/src/i18n/locales/pt.json)
- [electron/src/renderer/src/i18n/locales/ru.json](electron/src/renderer/src/i18n/locales/ru.json)
- [electron/src/renderer/src/i18n/locales/sv.json](electron/src/renderer/src/i18n/locales/sv.json)
- [electron/src/renderer/src/i18n/locales/th.json](electron/src/renderer/src/i18n/locales/th.json)
- [electron/src/renderer/src/i18n/locales/tr.json](electron/src/renderer/src/i18n/locales/tr.json)
- [electron/src/renderer/src/i18n/locales/uk.json](electron/src/renderer/src/i18n/locales/uk.json)
- [electron/src/renderer/src/i18n/locales/vi.json](electron/src/renderer/src/i18n/locales/vi.json)
- [electron/src/renderer/src/i18n/locales/zh-CN.json](electron/src/renderer/src/i18n/locales/zh-CN.json)
- [electron/src/renderer/src/i18n/locales/zh-TW.json](electron/src/renderer/src/i18n/locales/zh-TW.json)
- [electron/src/shared/i18n/locales/de.json](electron/src/shared/i18n/locales/de.json)
- [electron/src/shared/i18n/locales/es.json](electron/src/shared/i18n/locales/es.json)
- [electron/src/shared/i18n/locales/fr.json](electron/src/shared/i18n/locales/fr.json)
- [electron/src/shared/i18n/locales/pl.json](electron/src/shared/i18n/locales/pl.json)

</details>



VoiceStudio's internationalization (i18n) framework supports a multilingual user experience with around 21 language locales. This page provides a comprehensive technical overview of the locale JSON structure used in the renderer and shared `i18n`, the parity ratchet testing mechanism for locale consistency, the enforcement guard against hardcoded Chinese/Japanese/Korean (CJK) characters, and the naming conventions applied to language identifiers.

---

## Purpose and Scope

This document details the implementation and management of i18n in the VoiceStudio frontend application:

- Explains the nested key locale JSON file structure.
- Lists the supported locales and their categorization.
- Describes the parity ratchet tests that ensure translation completeness.
- Describes the "no-hardcoded-CJK" guard preventing hardcoded CJK text in English files.
- Details the language naming conventions used across the codebase and UI.

---

## Locale JSON Structure

The core of VoiceStudio's i18n system is a nested key-value JSON object structure stored in the Electron renderer at:

```
electron/src/renderer/src/i18n/locales/
```

Each supported locale corresponds to one JSON file (e.g., `en.json`, `de.json`, `fr.json`), containing deeply nested key-value pairs. These keys represent UI string sets grouped by functional namespaces.

### Nesting and Namespaces

Locale JSON files organize translations hierarchically into namespaces, for clear structure and modularity. For example, keys for clone quality settings, audio quality messages, agent workspace UI, site browser strings, sidebar tools, and home UI are grouped respectively:

```json
{
  "cloneQuality": {
    "title": "Audio Quality",
    "precision": "WAV Precision",
    "size": "About {{size}} MB per minute; varies by engine."
    /* ... */
  },
  "audioQuality": {
    "check": "Check audio",
    "failed": "Audio analysis unavailable."
    /* ... */
  },
  /* More namespaces follow */
}
```

This structure allows components to fetch localized strings with a path like `cloneQuality.title` or `audioQuality.failed`.

### Renderer and Shared `i18n` Locales

- **Renderer locales:** Used primarily within the React frontend UI shell, these are detailed translations for buttons, labels, tooltips, error messages, and functional UI terminology. They are the large, rich JSON files in `electron/src/renderer/src/i18n/locales/*.json`.

- **Shared locales:** A smaller subset of locales also exists under `electron/src/shared/i18n/locales/`. These serve components or modules shared between the frontend and backend or utilities that require common localization.

---

## Supported Locales (~21 languages)

VoiceStudio supports approximately 21 locales, reflecting a global user base and facilitating voice cloning and dubbing in diverse languages.

| Locale | Code       | Description                          | File Path Example                                    |
|--------|------------|------------------------------------|----------------------------------------------------|
| English| `en`       | English (default/source of truth)  | `electron/src/renderer/src/i18n/locales/en.json`   |
| Chinese (Simplified) | `zh-CN` | Simplified Chinese                  | `.../zh-CN.json`                                    |
| Chinese (Traditional) | `zh-TW` | Traditional Chinese                | `.../zh-TW.json`                                    |
| Japanese | `ja`      | Japanese                           | `.../ja.json`                                       |
| Korean  | `ko`       | Korean                            | `.../ko.json`                                       |
| German  | `de`       | German                            | `.../de.json`                                       |
| French  | `fr`       | French                            | `.../fr.json`                                       |
| Spanish | `es`       | Spanish                          | `.../es.json`                                       |
| Hindi   | `hi`       | Hindi                            | `.../hi.json`                                       |
| Russian | `ru`       | Russian                          | `.../ru.json`                                       |
| Arabic  | `ar`       | Arabic                           | `.../ar.json`                                       |
| Portuguese | `pt`     | Portuguese                      | `.../pt.json`                                       |
| Italian | `it`       | Italian                         | `.../it.json`                                       |
| Dutch   | `nl`       | Dutch                           | `.../nl.json`                                       |
| Swedish | `sv`       | Swedish                         | `.../sv.json`                                       |
| Turkish | `tr`       | Turkish                        | `.../tr.json`                                       |
| Thai    | `th`       | Thai                            | `.../th.json`                                       |
| Indonesian | `id`     | Indonesian                    | `.../id.json`                                       |
| Polish  | `pl`       | Polish                         | `.../pl.json`                                       |
| Ukrainian | `uk`      | Ukrainian                     | `.../uk.json`                                       |
| Vietnamese | `vi`     | Vietnamese                   | `.../vi.json`                                       |

Each locale file follows the same nested keys pattern and aims to provide translation for every UI string. This ensures consistent application behavior across languages.

**Sources:**  
`electron/src/renderer/src/i18n/locales/en.json:1-38`(),  
`electron/src/renderer/src/i18n/locales/hi.json:1-154`(),  
`electron/src/renderer/src/i18n/locales/de.json:1-146`(),  
`electron/src/renderer/src/i18n/locales/pt.json:1-149`(),  
and others similarly.

---

## Data Flow in Locale Resolution

The UI reacts to user language selections by loading the appropriate locale JSON file and resolving UI string keys dynamically.

### Process

1. User selects a language in the Settings UI (`Settings > General > Language`).
2. The global state store (`zustand prefsSlice`) updates the current locale code.
3. The i18n module loads the corresponding locale JSON file.
4. UI components request strings via keys (e.g., `sidebarTools.engineLabel`).
5. The i18n system resolves keys in the loaded JSON and injects translations dynamically.
6. Dynamic templates (e.g., `{{size}}`, `{{rate}}`) are interpolated by i18n utilities at runtime.
7. The localized string is rendered in the component.

### Diagram: Locale Translation Resolution Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserLanguage["User sets language preference"]
    UIRequest["UI requests translation key"]
  end

  subgraph "Code Entity Space"
    Store["Zustand prefsSlice - locale state"]
    LocaleJSON["Loaded JSON file (e.g. 'pt.json')"]
    KeyLookup["Key path resolution"]
    TemplateInterp["Variable substitution ({{var}})"]
  end

  UserLanguage -->|update| Store
  UIRequest -->|fetch key| Store
  Store -->|load locale| LocaleJSON
  LocaleJSON -->|resolve key| KeyLookup
  KeyLookup --> TemplateInterp
  TemplateInterp --> UIRequest
```

**Sources:**  
`electron/src/renderer/src/i18n/locales/hi.json:10-11`(),  
`electron/src/renderer/src/i18n/locales/en.json:145-148`().

---

## Locale Parity and Ratchet Testing

### Motivation

To maintain UI consistency and prevent translation drift over time, VoiceStudio implements a **Locale Parity Ratchet Test** during continuous integration:

- The English locale file (`en.json`) is the **source of truth** schema.
- All other locale files are compared against the English keys.
- The test fails if any locale is missing keys present in English.
- Extra keys in other locales do not cause failure but may be flagged.

### Implementation

- A script iterates over the nested keys from `en.json`.
- Recursively verifies presence in each other locale.
- Missing keys are reported with detailed messages for contributors to fix.
- This keeps all translations in sync with new UI changes.

---

## No Hardcoded CJK Guard

Chinese, Japanese, and Korean characters (CJK ideographs) must **not be hardcoded in the English locale (`en.json`)** to preserve internationalization correctness.

### Purpose

- Prevent errors where UI strings contain embedded CJK characters only in English.
- Encourages proper translation segregation.
- Enforces cleaner, language-agnostic English source strings.

### Guarding Mechanism

- A lint or test step scans `en.json` strings for Unicode ranges corresponding to CJK ideographs.
- If detected, reports as violation in CI.
- Developers must move such strings to corresponding CJK locale files or use English fallback text only.

---

## Language Naming Conventions

VoiceStudio uses standard BCP-47 style locale codes but adapts to particular conventions as needed:

### Code Usage

- Locale codes are lowercase (e.g., `"en"`, `"fr"`).
- Chinese variants use region subtags: `"zh-CN"` (Simplified), `"zh-TW"` (Traditional).
- Language codes correspond to files and internal settings.

### Internal References

- Keys and constants referring to languages use these codes verbatim.
- UI dropdowns and detection logic use friendly language names mapped from codes.
- Variable placeholders in localization strings maintain consistent casing as per locale code.

This scheme simplifies extension and integration with external language detection and translation systems.

---

## Summary Table: Key i18n Concepts

| Concept                       | Role / Description                                    | File/Location Example                      |
|------------------------------|-----------------------------------------------------|-------------------------------------------|
| Nested-key Locale JSON        | Main structure for UI strings per locale            | `electron/src/renderer/src/i18n/locales/` |
| Supported Locales (~21)       | Languages supported with full translations           | Multiple JSON files (e.g. `en.json`, `pt.json`) |
| Locale Parity Ratchet         | CI test enforcing translation completeness           | Test scripts invoking key diffing        |
| No-hardcoded-CJK Guard        | Prevent CJK characters in English locale strings     | i18n lint or test CI step                  |
| Language Naming Conventions  | Consistent locale codes used across the app          | `en`, `zh-CN`, `zh-TW`, `ja` etc.        |

---

# Diagrams Connecting Natural Language to Code

### Diagram 1: Language Selection to Locale JSON Resolution

```mermaid
graph LR
    subgraph User Interaction
        Setting["User selects language in Settings UI"] 
    end

    subgraph Renderer State
        PrefsSlice["prefsSlice (zustand store)"]
        LocaleLoader["Locale JSON Loader"]
    end

    subgraph Localization Data
        LocaleJSON["Locale JSON file (e.g., 'fr.json')"]
        KeyValue["Nested Key Access (e.g., 'cloneQuality.title')"]
        UIRender["UI components render localized string"]
    end

    Setting --> PrefsSlice
    PrefsSlice --> LocaleLoader
    LocaleLoader --> LocaleJSON
    UIRender -->|request| KeyValue
    KeyValue --> LocaleJSON
    LocaleJSON --> UIRender
```

---

### Diagram 2: Parity Ratchet and No-hardcoded-CJK Guard in CI Pipeline

```mermaid
graph TD
    subgraph CI Pipeline
        EnglishKeys["Parse 'en.json' keys (Master Schema)"]
        OtherLocales["Load other locale JSONs"]
        CompareKeys["Compare keys for completeness"]
        HardcodedCJKGuard["Scan 'en.json' for CJK chars"]
        TestFail["Fail test if keys missing or CJK found"]
        TestPass["Pass test if all OK"]
    end

    EnglishKeys --> OtherLocales
    OtherLocales --> CompareKeys
    CompareKeys --> TestFail
    EnglishKeys --> HardcodedCJKGuard
    HardcodedCJKGuard --> TestFail
    TestFail -->|if any errors| Failure["CI Failure Report"]
    TestFail -->|if no errors| TestPass
```

---

## References & Source Locations

- Locale JSON example files:  
  `electron/src/renderer/src/i18n/locales/en.json:1-161`(),  
  `electron/src/renderer/src/i18n/locales/pt.json:1-149`(),  
  `electron/src/renderer/src/i18n/locales/de.json:1-146`(),  
  plus files from many other locales in the same directory.

- Shared locale resources:  
  `electron/src/shared/i18n/locales/pl.json`(),  
  `electron/src/shared/i18n/locales/fr.json`(),  
  and related paths.

- Parity ratchet tests: Implemented as CI step scanning keys in the locale directories.  
- No-hardcoded-CJK guard: Part of CI pre-lint or test process checking `en.json` content.

---

End of i18n page.

---

# Page: Electron Desktop Shell

# Electron Desktop Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/electron-migration.md](docs/electron-migration.md)
- [docs/electron-runtime.md](docs/electron-runtime.md)
- [electron/CONTRACT.md](electron/CONTRACT.md)
- [electron/README.md](electron/README.md)
- [electron/src/main/backend-launch.test.ts](electron/src/main/backend-launch.test.ts)
- [electron/src/main/backend-port.test.ts](electron/src/main/backend-port.test.ts)
- [electron/src/main/backend-port.ts](electron/src/main/backend-port.ts)
- [electron/src/main/backend-setup.test.ts](electron/src/main/backend-setup.test.ts)
- [electron/src/main/backend-startup-budget.test.ts](electron/src/main/backend-startup-budget.test.ts)
- [electron/src/main/backend.ts](electron/src/main/backend.ts)
- [electron/src/main/proxy-env.test.ts](electron/src/main/proxy-env.test.ts)
- [electron/src/main/proxy-env.ts](electron/src/main/proxy-env.ts)
- [electron/src/main/runtime-dependencies.test.ts](electron/src/main/runtime-dependencies.test.ts)
- [electron/src/main/runtime-project.test.ts](electron/src/main/runtime-project.test.ts)
- [electron/src/main/runtime-project.ts](electron/src/main/runtime-project.ts)
- [electron/src/main/runtime-torch-variant.test.ts](electron/src/main/runtime-torch-variant.test.ts)
- [electron/src/preload/index.d.ts](electron/src/preload/index.d.ts)
- [electron/src/renderer/src/components/app-shell/github-star.test.tsx](electron/src/renderer/src/components/app-shell/github-star.test.tsx)
- [electron/src/renderer/src/components/app-shell/github-star.tsx](electron/src/renderer/src/components/app-shell/github-star.tsx)

</details>



The Electron Desktop Shell is the current, actively maintained host environment for VoiceStudio on desktop platforms, fully replacing the former Tauri shell which is now deprecated and removed. It manages the lifecycle and runtime provisioning of the local Python FastAPI backend, orchestrates native integrations, and controls desktop packaging and updates. This shell provides a robust supervisory layer over the backend process including startup orchestration, health monitoring, environment setup via an embedded Python runtime, and seamless embedding of the React renderer with native APIs exposed.

## Purpose and Scope

This page gives a high-level overview of the Electron main process responsibilities:

- **Backend Supervision & Startup:** Detects and attaches to an existing backend if present or spawns a managed process with guarded startup budgets, port probing, fallback, and crash journaling.
- **Python Runtime Provisioning & Repair:** Uses `uv` (a minimal Python environment builder) to create and maintain a compatible virtual environment with proper dependency variants (CUDA/ROCm/CPU), interruption recovery, and regional proxy handling.
- **Native Integrations & Packaging:** Manages IPC contracts, application identity, packaged resource paths and naming, update mechanisms, and desktop-platform-specific behaviors (macOS/Windows), including a Rust native helper binary.

The Electron shell integrates these core subsystems cohesively to ensure local voice generation and auxiliary workflows operate reliably and transparently to the user. Each of these major topics is documented in depth on their respective child pages:

- See [Backend Supervision & Startup](#8.1) for lifecycle states, spawn and attach strategies, port handling, and probe logic.
- See [Python Runtime Provisioning & Repair](#8.2) for runtime venv creation, variant selection, dependency checks, interrupted install markers, and runtime repair.
- See [Native Integrations & Packaging](#8.3) for IPC contracts, native helper usage, electron-builder config, packaging filename conventions, and updater.

---

## Backend Supervision & Startup

At the heart of the Electron main process is a `BackendSupervisor` class which monitors and controls the local FastAPI backend process lifecycle. It attempts to **attach** to an already running backend on the configured port (default 3900) to enable reuse when the user runs the backend externally, and otherwise **spawns** a new process managed internally.

The startup procedure involves:

- Selecting a suitable port with fallback probing (`availableBackendPort`).
- Determining the spawn command (`resolveSpawnPlan`) using environment overrides or the prepared `.venv` Python interpreter and the bundled `uvicorn` app.
- Supervising backend process `stdout` and `stderr` streams for health and progress reports.
- Managing startup budgets for readiness probes, with more generous timeouts on low-resource hosts.
- Detecting and reacting to crashes, exit codes (e.g., 78 for port in use), and unresponsive states.
- Recording crash logs in a `CrashJournal` ring buffer and surface relevant diagnostics.
- Attaching to remote backends or starting a local “managed” backend as appropriate.

The supervisor ensures robust automated healing and transparent runtime recovery aligned with user actions and system conditions.

```mermaid
%% Backend Lifecycle Overview
graph TD
    BackendSupervisor["BackendSupervisor (backend.ts)"]
    PortProbe["availableBackendPort(port)"]
    SpawnPlan["resolveSpawnPlan(port)"]
    ManagedSpawn["spawnBackendProcess"]
    HealthProbe["/health endpoint polling"]
    CrashLog["CrashJournal (crash-journal.ts)"]

    BackendSupervisor -->|probe ports| PortProbe
    BackendSupervisor -->|decide spawn or attach| SpawnPlan
    SpawnPlan --> ManagedSpawn
    ManagedSpawn --> HealthProbe
    HealthProbe -->|monitor alive & ready| BackendSupervisor
    ManagedSpawn -->|log output| CrashLog

    style BackendSupervisor fill:#f9f,stroke:#333,stroke-width:1px
```

For details, see [Backend Supervision & Startup](#8.1).

Sources:  
- electron/src/main/backend.ts:1-183()  
- electron/src/main/backend-launch.test.ts:30-160()  
- electron/src/main/backend-port.ts:1-48()  

---

## Python Runtime Provisioning & Repair

The Electron shell embeds Python runtime provisioning logic rooted in the `runtime-project.ts` module. This subsystem is responsible for creating and maintaining a fully functional Python virtual environment using the Astral `uv` runtime tool. It supports:

- Copying bundled source files (`backend`, `frontend`, `omnivoice`, etc.) into a user-writable runtime directory.
- Creating and repairing `.venv` interpreters with managed Python distributions suitable for the platform.
- Selecting the proper PyTorch variant based on GPU presence and user preference: CUDA, CPU-only, or ROCm when available.
- Probing dependency readiness through isolated Python invocation to verify all imports (FastAPI, Torch, torchaudio, etc.) succeed without environmental contamination.
- Handling interrupted installs with explicit markers to allow resuming or forced cleanup.
- Supporting platform-specific quirks such as Windows on ARM using x64 emulation runtimes.
- Proxy environment variable propagation during downloads and installations.
- Regional network optimizations for mirrors when running in China or restricted zones.

This provisioning guarantees backend startup robustness by requiring the runtime and dependencies to fully validate before allowing process spawn.

```mermaid
%% Runtime Provisioning Dataflow
graph LR
    RuntimeProject["runtime-project.ts"]
    UV["uv runtime installer & sync"]
    PythonVenv[".venv Python interpreter"]
    DependencyProbe["runtimeDependenciesReady()"]
    RepairAgent["runtime repair & .pth ASCII correction"]
    ProxyEnv["Proxy Env Injection"]
    RegionDetection["runtime region (auto/global/china)"]

    RuntimeProject --> UV
    UV --> PythonVenv
    PythonVenv --> DependencyProbe
    DependencyProbe --> RepairAgent
    RegionDetection -.-> ProxyEnv
    ProxyEnv --> UV

    style RuntimeProject fill:#bbf,stroke:#333,stroke-width:1px
```

For details, see [Python Runtime Provisioning & Repair](#8.2).

Sources:  
- electron/src/main/runtime-project.ts:1-180()  
- electron/src/main/runtime-project.test.ts:1-174()  
- electron/src/main/runtime-dependencies.test.ts:1-116()  
- docs/electron-runtime.md:1-33()  

---

## Native Integrations & Packaging

The Electron shell layer handles the native desktop platform integration and packaging concerns. Major areas include:

- **Application Identity:** Setting app IDs and branding to integrate correctly with the OS.
- **Development vs Production Mode:** Resolving resource paths differently when packaged.
- **IPC Contract:** Typed preload scripts expose a strongly typed API between the main process and the renderer for backend commands and status.
- **Electron-Builder Configuration:** Electron build metadata, native helpers, platform-specific packaging scripts, and updater support.
- **Rust Native Helper:** An auxiliary binary that provides native system functionality like simulating paste/type events for dictation, global hotkeys, and clipboard monitoring.
- **Packaging Filenames and Portable Paths:** Deterministic naming for bundled runtime, uv tool, and native helpers across platforms.
- **Updater Integration:** Supporting seamless software updates with <= semantic version locking and channels.
- **Platform-Specific Shell Behaviors:** macOS hardened runtime entitlements, Windows window styles, tray menu, and notification integration.

These native aspects ensure a polished desktop experience that feels like a first-class app and tightly integrates with the OS environment.

```mermaid
%% Native Integrations and Packaging
graph TB
    ElectronMain["electron main process (backend.ts)"]
    PreloadAPI["preload IPC (preload/index.d.ts)"]
    NativeHelper["Rust native/desktop-bridge"]
    BuilderConfig["electron-builder.config.mjs"]
    Updater["Updater logic & auto-update"]
    Packaging["Resource paths & portable filenames"]

    ElectronMain --> PreloadAPI
    ElectronMain --> NativeHelper
    NativeHelper -.-> BuilderConfig
    BuilderConfig --> Packaging
    BuilderConfig --> Updater
    ElectronMain --> Updater

    style ElectronMain fill:#fea,stroke:#333,stroke-width:1px
```

For details, see [Native Integrations & Packaging](#8.3).

Sources:  
- electron/src/main/backend.ts:1-183() (native helpers triggered)  
- electron/README.md:1-131()  
- docs/electron-runtime.md:1-33()  

---

# Summary Diagram: Electron Shell Subsystems to Code Entities

```mermaid
graph LR
    BackendSupervisor["BackendSupervisor (backend.ts)"]
    RuntimeProject["runtime-project.ts"]
    NativeHelper["native/desktop-bridge (Rust)"]
    ElectronMain["electron/src/main/backend.ts"]
    SpawnPlan["resolveSpawnPlan() (backend.ts)"]
    DependencyReady["runtimeDependenciesReady() (runtime-project.ts)"]
    CrashJournal["CrashJournal (crash-journal.ts)"]
    PackagingConfig["electron-builder.config.mjs"]
    IPCContract["CONTRACT.md / preload/index.d.ts"]

    ElectronMain --> BackendSupervisor
    ElectronMain --> RuntimeProject
    ElectronMain --> NativeHelper
    BackendSupervisor --> SpawnPlan
    RuntimeProject --> DependencyReady
    BackendSupervisor --> CrashJournal
    ElectronMain --> IPCContract
    ElectronMain --> PackagingConfig
```

This diagram relates the main process modules and subsystems with the underlying technical implementations for runtime setup, backend supervision, and native platform integrations.

---

# Further Reading (Child Pages)

- [Backend Supervision & Startup](#8.1) — Detailed backend lifecycle, attach vs spawn, spawn plans and environment, port probing fallback, health probes, startup budgets, crash journaling, remote backend attach.  
- [Python Runtime Provisioning & Repair](#8.2) — Runtime project packaging, uv-based venv creation, torch variant selection, dependency readiness probes, interrupted install markers, proxy env handling, runtime regions, reinstall and repair agent.  
- [Native Integrations & Packaging](#8.3) — App identity, dev bundle, portable filenames, IPC contract, native/desktop-bridge Rust helper, electron-builder configuration, updater, macOS/Windows shell specifics.

---

# Historical Note: Tauri Shell Deprecated

The legacy Tauri native shell has been fully replaced by the Electron shell for continued maintenance and broader platform compatibility. Tauri is archived at v0.5.3. Migration instructions and legacy notes remain available in the repository documentation for users transitioning from Tauri.

Sources:  
- docs/electron-migration.md:1-40()  

---

This page has been prepared using latest information from the codebase at electron/src/main/backend.ts and related test and runtime files. For implementation details and API contracts, please review the linked child pages.

# End of Electron Desktop Shell Page (Section 8)

---

# Page: Backend Supervision & Startup

# Backend Supervision & Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/electron-migration.md](docs/electron-migration.md)
- [electron/CONTRACT.md](electron/CONTRACT.md)
- [electron/README.md](electron/README.md)
- [electron/src/main/backend-launch.test.ts](electron/src/main/backend-launch.test.ts)
- [electron/src/main/backend-port.test.ts](electron/src/main/backend-port.test.ts)
- [electron/src/main/backend-port.ts](electron/src/main/backend-port.ts)
- [electron/src/main/backend-setup.test.ts](electron/src/main/backend-setup.test.ts)
- [electron/src/main/backend-startup-budget.test.ts](electron/src/main/backend-startup-budget.test.ts)
- [electron/src/main/backend.ts](electron/src/main/backend.ts)
- [electron/src/main/runtime-dependencies.test.ts](electron/src/main/runtime-dependencies.test.ts)
- [electron/src/preload/index.d.ts](electron/src/preload/index.d.ts)
- [electron/src/renderer/src/components/app-shell/sidebar-toggle.tsx](electron/src/renderer/src/components/app-shell/sidebar-toggle.tsx)
- [electron/src/renderer/src/components/app-shell/workspace-header.tsx](electron/src/renderer/src/components/app-shell/workspace-header.tsx)
- [electron/src/renderer/src/components/backend-gate.test.tsx](electron/src/renderer/src/components/backend-gate.test.tsx)
- [electron/src/renderer/src/components/backend-gate.tsx](electron/src/renderer/src/components/backend-gate.tsx)
- [electron/src/renderer/src/components/setup-gate.test.tsx](electron/src/renderer/src/components/setup-gate.test.tsx)
- [electron/src/renderer/src/components/setup-gate.tsx](electron/src/renderer/src/components/setup-gate.tsx)
- [electron/tests/sidebar-layout-smoke.mjs](electron/tests/sidebar-layout-smoke.mjs)

</details>



This section details the **BackendSupervisor** lifecycle, the **BackendStage** state machine, spawn planning and environment configuration, port probing and fallback strategies, health probes, startup budgets, crash journaling, and remote backend attach logic within the Electron desktop shell. It illustrates how the Electron main process manages the FastAPI backend: attaching to existing processes or spawning new ones with robust error handling and health supervision.

---

## 1. BackendSupervisor Lifecycle: Attach vs Spawn

The `BackendSupervisor` class encapsulates the lifecycle of the local backend Python FastAPI process. It attempts to:

- **Attach**: Probe the configured port (default 3900) for an already running backend by issuing HTTP `/system/info` requests. If a compatible backend answers, attach to it without spawning a new process.

- **Spawn**: If no existing backend is responsive or compatible, resolve the runtime environment and spawn a new backend Python subprocess, supervising it continuously.

### Key Behavior

- **Attach Mode (managed = false):**  
  The supervisor sets its state to `attaching`. If the backend responds on the port and reports the expected app version, the supervisor adopts a "hot attach" mode. It will not spawn or restart the backend, and marks `managed = false` on its status.

- **Spawn Mode (managed = true):**  
  The supervisor resolves the Python interpreter and dependencies, selects a free port using a probe-and-fallback strategy, sets up environment variables, and spawns the backend subprocess. It records this child process for liveness tracking and output capturing. Restart attempts on crashes or exits trigger a restart loop controlled by limits.

- **Port Resolution:**  
  The supervisor uses `availableBackendPort()` to find a candidate port near the preferred port (default 3900), probing for bind permissions and existing backend listeners, with retries on denial and fallback to offset ports at 1000 increments.

- **Health Probes:**  
  After spawn, the supervisor polls the backend `/health` endpoint every 500 ms to confirm responsiveness up to a total startup budget (default 300 seconds).

- **Shutdown:**  
  On app exit or shutdown requests, the supervisor kills the managed backend process cleanly by closing stdin (the liveness pipe), sending termination signals (SIGTERM / Windows taskkill), and finally SIGKILL if needed.

### Core Class

```typescript
class BackendSupervisor extends EventEmitter {
  status: BackendStatus;
  child: ChildProcess | null;
  baseUrl: string;
  managed: boolean;

  async start(): Promise<void>; // Attempt attach, then spawn
  async shutdown(): Promise<void>; // Clean kill backend
  private spawnBackend(port: number): Promise<void>;
  private attachBackend(port: number): Promise<void>;
  private pollHealth(): Promise<void>;
  // ... other internal methods for restarts, logging, budgeting
}
```

This lifecycle is implemented primarily in `electron/src/main/backend.ts` in the `BackendSupervisor` class spanning lines 200-1300 (not fully shown here, but see [electron/src/main/backend.ts:80-600]()).

---

## 2. BackendStage State Machine

The supervisor's current backend state is tracked through the **BackendStage** enum, reflecting phases of backend readiness and failure handling:

| Stage           | Meaning                                                                                     |
|-----------------|---------------------------------------------------------------------------------------------|
| `idle`          | Initial pre-start state                                                                     |
| `attaching`     | Attempting to connect to an existing backend                                                |
| `starting`      | Spawned backend is starting up, health checks pending                                      |
| `ready`         | Backend answered health probes, ready                                                     |
| `unresponsive`  | Backend alive but unresponsive to health probes (busy or blocked)                          |
| `failed`        | Startup or runtime failure, unrecoverable error indicated                                  |
| `port_in_use`   | Spawn failed due to port already in use (exit code 78)                                    |
| `setup_required`| Backend dependencies are missing or environment incomplete, requires setup/install        |
| `installing`    | Running setup/install, dependencies being installed/dowloaded                              |
| `crashed`       | The backend process exited unexpectedly                                                   |

### Recoverable stages

`RECOVERABLE_STAGES` is a set consisting of:

- `'failed'`
- `'unresponsive'`

These indicate transient failures or busy backend conditions that the supervisor may clear and retry.

### Diagram: BackendStage Lifecycle

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> attaching : probing existing backend
    attaching --> ready : successful attach
    attaching --> starting : spawn backend
    starting --> ready : health probe success
    starting --> failed : timeout or error
    ready --> unresponsive : health probe failure
    unresponsive --> ready : recovered
    ready --> crashed : unexpected exit
    crashed --> starting : restart loop
    starting --> port_in_use : exit code 78
    port_in_use --> failed
    failed --> setup_required : env broken
    setup_required --> installing : user action
    installing --> starting : done
```

**Sources:** [`electron/src/main/backend.ts:49-159, 200-600`]()

---

## 3. Spawn Plans, Environment Variables, and Port Probing

### Spawn Plan Resolution

The supervisor resolves how to spawn the backend subprocess by:

- Checking the user environment variable `OMNIVOICE_BACKEND_CMD`. If set, it parses it as a JSON array or whitespace-split command with arguments. This overrides default spawning.

- Otherwise, it determines if code is running in development (checked by presence of `backend/main.py` in repo), and forms the spawn command accordingly.

- The Python interpreter path is resolved from the runtime venv location or fallback.

- The spawn arguments are constructed to invoke `uvicorn main:app` with appropriate `--app-dir`, `--host 127.0.0.1`, and `--port` flags.

If the runtime environment is missing or dependencies are not ready (determined by `runtimeDependenciesReady()`), it returns an error, requiring the user to run setup/install commands (`bun run setup:api` or similar).

See the function `resolveSpawnPlan(port: number)` for details [electron/src/main/backend.ts:30-90]().

### Environment Variables for Spawn

The supervisor prepares the child process environment with key variables:

- `PYTHONUNBUFFERED=1`, `PYTHONUTF8=1`: enforce unbuffered text streams and UTF-8 mode.
- `OMNIVOICE_DESKTOP_CONTAINED=1`: indicates the backend is contained/supervised.
- `OMNIVOICE_PORT`: the selected TCP port.
- Proxy variables, Torch environment disables (`TORCHDYNAMO_DISABLE=1` on Windows).
- Legacy storage environment variables for backward compatibility.
- Removal of `PYTHONPATH` and `PYTHONHOME` to isolate environment.

This logic is implemented in `managedBackendSpawnOptions(port, runtimeRegion, platform)` [electron/src/main/backend.ts:110-180]().

### Backend Port Probing & Fallback

`availableBackendPort(preferredPort, isBackend)` tries to find an available port near the preferred port. It attempts the preferred port first, then increments offset ports (`+1000`, `+2000`, etc.) up to 16 times. It performs:

- **Bind Permission Check**: attempts to open an exclusive TCP listener on the port.
- **Port In Use Check**: if `EADDRINUSE`, probes the existing process on that port with `isBackend(port)` to see if it is an active VoiceStudio backend.
- **Fallback**: skips ports where bind permissions are denied (`EACCES`).

Only ports with valid bind permissions or running backend listeners are considered available.

This port probing and fallback logic ensures friendly coexistence with other instances or processes occupying common VoiceStudio TCP ports.

### Diagram: Port Probe and Spawn Decision Flow

```mermaid
graph TD
  checkPort[["Probe preferred port 3900"]]
  bindFailBind[/"Bind failed - EACCES or other"/]
  bindFailInUse[/"Port in use - EADDRINUSE"/]
  isRunningBackend{Is backend on port?}
  usePort["Use port for spawn"]
  tryNextPort["Try next offset port (+1000)"]
  failAllPorts["Fail: no available port"]
  
  checkPort -->|Success| usePort
  checkPort -->|EACCES bind denied| bindFailBind
  checkPort -->|EADDRINUSE| bindFailInUse
  
  bindFailBind --> tryNextPort
  bindFailInUse --> isRunningBackend
  isRunningBackend -->|Yes| usePort
  isRunningBackend -->|No| tryNextPort
  
  tryNextPort --> checkPort
  tryNextPort -->|Port > max| failAllPorts
```

**Sources:** [`electron/src/main/backend.ts:21-60`()], [`electron/src/main/backend-port.ts:1-47`()].

---

## 4. Health Probes & Startup Budgets

After backend spawn, the supervisor polls the `/health` HTTP endpoint every 500 ms (constant `READY_POLL_MS`). The initial timeout budget (`startupBudgetMs`) defaults to 300 seconds, doubled on low-spec hosts (4 or fewer CPU cores or 8GB RAM) to 600 seconds. This can be overridden by environment variable `OMNIVOICE_STARTUP_BUDGET_S`.

The readiness deadline is adaptive and extended if the backend continues to print log output, but never beyond three times the base budget (`MAX_BUDGET_EXTENSIONS` = 3).

If `/health` returns success with expected headers within the deadline, the backend is marked `ready`. Otherwise, it is marked `failed` on timeout.

Shutdown and restart policies ensure repeated crashes do not cause infinite loops.

### Startup Budget Calculation

```typescript
function defaultStartupBudgetS(cores = cpus().length, memoryBytes = totalmem()): number {
  const isLowSpec = cores <= 4 || memoryBytes <= 8 * 1024 ** 3;
  return isLowSpec ? 300 * 2 : 300;
}

function startupBudgetMs(): number {
  const envBudget = Number(process.env.OMNIVOICE_STARTUP_BUDGET_S);
  return (Number.isFinite(envBudget) && envBudget >= 0 ? envBudget : defaultStartupBudgetS()) * 1000;
}
```

The function `readinessDeadline(startedAt, budgetMs, lastOutputAt)` adapts the deadline based on recent backend stdout/stderr output [electron/src/main/backend.ts:133-160]().

---

## 5. Crash Journaling & Log Management

To aid diagnostics, the supervisor maintains a rolling log ring buffer capped at 200 lines (constant `LOG_RING_LINES`) of backend stdout/stderr interleaved output. Native crash frames and Python traceback lines are preserved conservatively.

When the backend crashes or fails startup, the last 40 lines (`LOG_TAIL_LINES`) of output are included in the reported status for display and bug reports.

`CrashJournal` records crash signal/type, timestamp, and log excerpts in memory, enabling the frontend to show crash details or surface repair hints.

Logs are parsed to detect known failure patterns (e.g., port-in-use errors, import failures, or segmentation faults).

**Sources:** [`electron/src/main/crash-journal.ts` (not shown)], [`electron/src/main/backend.ts:60-90, 85-180`](), tests at [`electron/src/main/backend-launch.test.ts:80-111`]().

---

## 6. Remote Backend Attach

VoiceStudio supports attaching to a **remote backend** instead of spawning locally, configured through a JSON-stored `RemoteBackendProbe` from previous sessions and a `RemoteSession` connection.

The supervisor calls `probeRemoteBackend()` on startup to detect a remote backend's health on a configured URL. If successful, the frontend switches to proxy requests over WebSocket or HTTP via the remote backend's address.

Remote backend attach influences the `managed` flag in status (`managed = false` since it is not spawned locally) and reuses the same state transitions and health checks as a local backend.

Remote backend state persistence, manual selection, and reconnection are managed in the `remote-backend.ts` module.

---

## 7. BackendStatus & Key Interfaces

`BackendStatus` is the central interface describing backend state (used by the preload bridge and renderer):

```typescript
interface BackendStatus {
  stage: BackendStage;
  baseUrl: string;
  port: number;
  managed: boolean;           // True if supervisor spawned this backend
  remote: boolean;            // True if attached to remote backend
  elapsedMs: number;          // Milliseconds since start or attach
  logTail: string[];          // Last ~40 lines of backend output
  message?: string;           // Error or informational message
  runtimePath?: string;       // Python runtime root path if spawned
  runtimeInterrupted?: boolean; // True if a prior install was interrupted
  runtimeRegion?: RuntimeRegion; // Region setting for runtime environment
  setupPhase?: string;        // Phase during setup/install (downloading, installing)
  setupProgress?: {           // Download/install progress during setup
    totalBytes: number;
    downloadedBytes: number;
    downloadsComplete: boolean;
    installedPackages?: number;
    preparedPackages?: number;
    resolvedPackages?: number;
    transferUpdatedAt?: number;
  };
  portProbeFailureHost?: string; // Hostname that failed port probe (for remote attach)
}
```

**Sources:** [`electron/src/main/backend.ts:30-160`](https://github.com/debpalash/VoiceStudio/blob/main/electron/src/main/backend.ts).

---

## 8. Mermaid Diagram: Entire Backend Supervision Flow

This diagram bridges natural language concepts with code entities and shows their interactions during backend startup and supervision.

```mermaid
graph TD
  subgraph "Natural Language Space"
    UI["Electron Desktop Shell UI"]
    UserAction["User starts app / requests restart"]
    Env["Python Runtime Environment"]
    PortProbe["Port Probing (port 3900 & fallbacks)"]
    BackendProcess["Python FastAPI Backend Process"]
    RemoteAttach["Remote Backend Attach"]
    HealthSys["Health Probes / Startup Budget"]
  end

  subgraph "Code Entity Space"
    BS["BackendSupervisor (class)"]
    BSP["resolveSpawnPlan()"]
    MBSO["managedBackendSpawnOptions()"]
    AB["attachBackend(port)"]
    SB["spawnBackend(port)"]
    PORT["availableBackendPort(port)"]
    HP["pollHealth()/readinessDeadline()"]
    CJ["CrashJournal"]
    RBA["probeRemoteBackend(), loadRemoteBackend()"]
  end

  UserAction --> BS
  BS -->|Probes port| PORT
  PORT -->|Checks bind + backend presence| PortProbe
  PortProbe -->|Is backend live? No| BSP
  BSP -->|Runtime resolves, cmd line, env vars| MBSO
  MBSO --> SB
  SB -->|Spawns child process| BackendProcess
  BS -->|Attach to existing backend| AB
  BackendProcess --> HP
  HP --> BS
  BackendProcess --> CJ
  UserAction -->|Remote configured| RBA
  RBA --> RemoteAttach
  RemoteAttach --> BS
  BS --> UI
```

---

## Summary

- The **BackendSupervisor** attempts to attach to an existing backend; if none is found, resolves runtime and spawns a new child.
- Port probing ensures the backend binds to an available address or attaches to a pre-existing backend.
- Health probes with configurable startup budgets detect readiness or failure, allowing for retry or bailout.
- Crash journaling captures diagnostic logs for user-facing bug reports.
- Remote backends may be attached transparently, allowing full UI functionality without a local backend.
- The environment for spawning removes user-modified PYTHONPATH/PYTHONHOME and injects critical variables for stable backend operation.
- User and system environment variables (`OMNIVOICE_PORT`, `OMNIVOICE_BACKEND_CMD`, `OMNIVOICE_STARTUP_BUDGET_S`) influence startup behavior.
- The `BackendStage` state machine guides UI transitions and error recovery.

---

## References and Sources

- `electron/src/main/backend.ts:1-183, 200-600`  
- `electron/src/main/backend-port.ts:1-47`  
- `electron/src/main/remote-backend.ts` (related remote backend attach)  
- `electron/src/main/crash-journal.ts` (crash logging, partially)  
- `electron/src/renderer/src/components/backend-gate.tsx` (frontend status consuming backend stages)  
- [Backend supervisor unit tests](electron/src/main/backend-launch.test.ts) for lifecycle behaviors  
- [Port probe tests](electron/src/main/backend-port.test.ts)  
- Relevant constants, utilities from `electron/src/main/backend.ts`  

This page is a leaf and contains no child sections. It provides a comprehensive reference for the backend process supervision and startup management implemented in the Electron desktop shell.

---

# Page: Python Runtime Provisioning & Repair

# 8.2 Python Runtime Provisioning & Repair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/core/db_backup.py](backend/core/db_backup.py)
- [backend/core/path_security.py](backend/core/path_security.py)
- [backend/services/segmented_download.py](backend/services/segmented_download.py)
- [backend/services/storage_report.py](backend/services/storage_report.py)
- [docs/electron-repair.md](docs/electron-repair.md)
- [docs/electron-runtime.md](docs/electron-runtime.md)
- [docs/electron-storage.md](docs/electron-storage.md)
- [electron/src/main/portable-filename.test.ts](electron/src/main/portable-filename.test.ts)
- [electron/src/main/portable-filename.ts](electron/src/main/portable-filename.ts)
- [electron/src/main/proxy-env.test.ts](electron/src/main/proxy-env.test.ts)
- [electron/src/main/proxy-env.ts](electron/src/main/proxy-env.ts)
- [electron/src/main/runtime-project.test.ts](electron/src/main/runtime-project.test.ts)
- [electron/src/main/runtime-project.ts](electron/src/main/runtime-project.ts)
- [electron/src/main/runtime-torch-variant.test.ts](electron/src/main/runtime-torch-variant.test.ts)
- [electron/src/renderer/src/components/app-shell/github-star.test.tsx](electron/src/renderer/src/components/app-shell/github-star.test.tsx)
- [electron/src/renderer/src/components/app-shell/github-star.tsx](electron/src/renderer/src/components/app-shell/github-star.tsx)
- [electron/src/renderer/src/components/app-shell/voice-studio-agent.test.tsx](electron/src/renderer/src/components/app-shell/voice-studio-agent.test.tsx)
- [electron/src/renderer/src/components/app-shell/voice-studio-agent.tsx](electron/src/renderer/src/components/app-shell/voice-studio-agent.tsx)
- [electron/src/renderer/src/lib/api/generate.test.ts](electron/src/renderer/src/lib/api/generate.test.ts)
- [electron/src/renderer/src/lib/api/generate.ts](electron/src/renderer/src/lib/api/generate.ts)
- [tests/test_db_backup_concurrent_slots.py](tests/test_db_backup_concurrent_slots.py)
- [tests/test_download_resume_evidence.py](tests/test_download_resume_evidence.py)
- [tests/test_install_disk_full.py](tests/test_install_disk_full.py)
- [tests/test_portable_filename.py](tests/test_portable_filename.py)
- [tests/test_storage_partials_regression.py](tests/test_storage_partials_regression.py)

</details>



This page describes the implementation details of Python runtime provisioning and repair within the Electron Desktop Shell of VoiceStudio. This subsystem manages the preparation, verification, and repair of the Python virtual environment (venv) used by the backend, ensuring consistent dependency installation, proper PyTorch variant selection, and seamless recovery from interrupted or faulty installs. It leverages the `runtime-project.ts` module, which uses the `uv` package for environment creation, probes runtime readiness, handles platform-specific quirks, and manages network proxy environments. Repair features include clean reinstall strategies and a dedicated repair agent to orchestrate runtime fixes.

---

## Overview and Purpose

VoiceStudio's desktop shell requires a reliable local Python runtime environment to execute the FastAPI backend and various TTS and ASR engines. Because the environment may become corrupted, incomplete, or incompatible due to interrupted installs, dependency changes, or platform differences, the Electron main process manages the runtime lifecycle to provide:

- Cross-platform Python venv creation using `uv` (Astral's Universal Virtualenv).
- Adaptive PyTorch variant selection (CUDA, CPU, ROCm) based on detected hardware and explicit user environment variables.
- Dependency readiness probes that verify required packages and native wheels.
- Handling of proxy environment variables during network operations.
- Markers to detect interrupted installs and prevent invalid reuse.
- Regional runtime configuration to optimize download sources and latency.
- A repair agent interface enabling interactive or automatic runtime fix workflows.
- Clean reinstall support for full environment reset and recovery.

The key interface functions and constants enable the Electron main process to safely bootstrap, verify, and maintain a curated runtime environment for the backend.

---

## Runtime Project Module Architecture (`electron/src/main/runtime-project.ts`)

`runtime-project.ts` is the core file implementing Python runtime provisioning and repair logic using Node.js APIs alongside Astral `uv`. It orchestrates the following phases:

- Copy source files (`SOURCES` list) to the project directory.
- Create/repair a Python virtual environment using uv-based sync operations.
- Pick the correct PyTorch variant based on GPU presence and platform.
- Probe the runtime for required binary size and dependency import verification.
- Download and install installers with proxy environment forwarding.
- Manage installation markers: `.runtime-ready`, `.install-interrupted`.
- Support regional optimization for download mirrors.

### Key Data and Constants

- `SOURCES` — list of file and directory names to stage from the bundled runtime into the user project folder (`backend`, `frontend`, `omnivoice`, lock files, docs).
- `UV_VERSION` — pinned version of the Astral uv tool used to manage virtual environments.
- `RUNTIME_SCHEMA` — identifies the runtime environment version and cudnn8 compatibility.
- PyTorch variant pins:
  - `CUDNN8_COMPAT_PIN` — cuDNN8 compatibility wheel required on CUDA hosts.
  - `ROCM_TORCH_INDEX`, `ROCM_TORCH_PINS` — pinned wheels for ROCm (AMD GPU) on supported Linux distros.
  - `CPU_TORCH_PINS` and `CPU_TORCH_INDEX` — CPU-only PyTorch for hosts with no NVIDIA driver.
- Environment variable names for torch variant selection (`OMNIVOICE_TORCH_VARIANT`) with values like `'cuda'`, `'cpu'`, `'rocm'`.

### Torch Variant Selection Logic

- `rocmTorchApplies(platform)` returns true if ROCm is supported (Linux, not Windows/macOS).
- `rocmTorchOptIn(platform)` returns true if explicit ROCm opt-in env var is set and supported.
- `cpuTorchApplies(platform, arch)` detects platforms where CPU-only torch is pinned (e.g., Linux/x64, Windows x64/arm64).
- `nvidiaDriverPresent()` detects NVIDIA driver presence by checking OS files or environment cues.

The final torch choice is calculated prioritizing:

- Explicit environment variable overrides.
- If none provided, auto-detection with fallback: CPU torch if no NVIDIA driver, default CUDA wheels if found.
- Windows on ARM special case always uses CPU.

### Environment Preparation and Verification

- `runtimePython(root, platform)` returns the OS-specific path to the python interpreter in the `.venv`.
- `installRuntime(bundle, project, uvVariant, run, signal, torchVariant, region)` handles the entire installation:

  1. Validates that the host platform is supported (Intel Macs rejected explicitly).
  2. Copies sources from bundle to project folder.
  3. If installed interpreter exists, attempts import verification with a defined probe string `RUNTIME_IMPORT_PROBE`.
  4. If no ready environment exists or probe fails, runs the uv-managed installation script with appropriate environment config, including torch variant pins.
  5. Marks `.runtime-ready` file on success.
  6. Writes `.install-interrupted` markers on failure or cancellation to prevent reuse of partial installs.
  7. Supports proxy environment variables propagated to download and install commands.
  8. Supports `RuntimeRegion` for mirror selection optimizing download latency: 'auto', 'global', 'china', 'russia', or 'restricted'.

- `runtimeReady(bundle, project)` returns true if `.runtime-ready` exists and imports succeed.
- `runtimeCompatible(bundle, project)` checks if an environment is valid and imports its dependencies.

### Interrupted Install Marker Use

A file `.install-interrupted` is written at the start of installation and deleted only on successful completion. Its presence signals to repair logic that an interrupted install exists and the environment must not be trusted or reused.

---

## Data Flow in Runtime Provisioning

The following diagram connects the high-level provisioning phases to code entities and data flow in `runtime-project.ts`:

```mermaid
flowchart TD
  A["Electron Main Process"] --> B["installRuntime()"]
  B --> C["Stage Sources (SOURCES)"]
  B --> D["Check Existing Interpreter & Imports (runtimeCompatible)"]
  B -->|Fail| E["uv sync --managed-python Install"]
  E --> F["Torch Variant Selection (cpu/cuda/rocm)"]
  E --> G["Proxy Environment (downloadProxyEnv)"]
  E --> H["RuntimeRegion & download mirrors"]
  E --> I["Install Runtime Dependencies"]
  I --> J["Mark .runtime-ready"]
  E --> K["Create .install-interrupted"]
  E -->|Success| J
  E -->|Failure| K
  B --> L["runtimeReady() Import Probe Verification"]
```

**Legend:**

- `installRuntime()` manages the entire runtime install lifecycle.
- `runtimeCompatible()` and `runtimeReady()` perform import readiness probes.
- PyTorch variant pins are selected based on `nvidiaDriverPresent()` and process env.
- Proxy environment variables flow through `downloadProxyEnv()` to installer and download commands.
- `RuntimeRegion` controls mirror URLs to optimize latency and availability.
- Interrupt markers `.install-interrupted` guard against partial installs.

Sources: `electron/src/main/runtime-project.ts:1-180`, `electron/src/main/runtime-project.test.ts:1-174`()

---

## Torch Variant Selection and Handling

PyTorch wheels shipped by the app are platform and hardware specific, requiring dynamic selection:

- CUDA wheels (including cuDNN8 compatibility) are preferred on hosts with NVIDIA drivers detected via file system or environment checks (`nvidiaDriverPresent()`).
- If no driver is found but the lockfile pins CUDA wheels, the installer enforces a CPU-only install to prevent huge, unused CUDA wheel downloads and runtime errors.
- ROCm wheels are installed only on non-Windows platforms that opt-in explicitly by setting the environment variable `OMNIVOICE_TORCH_VARIANT=rocm`.
- Windows on ARM hosts use the x64 Python interpreter with CPU PyTorch wheels, as no ARM PyTorch wheels exist for Windows.
- The runtime install uses specific pinned versions for each variant to ensure reproducibility.

This logic is encapsulated in the functions and constants around lines 30-180 in `runtime-project.ts`.

---

## Dependency Readiness Probes

To verify that all required dependencies are available and functional, the runtime performs import probes by launching Python subprocesses that execute short inline import statements and exit:

- `RUNTIME_IMPORT_PROBE` (fastapi, uvicorn, omnivoice, faster_whisper, sentencepiece, torch, torchaudio, torchvision)
- `RUNTIME_NATIVE_IMPORT_PROBE` (torch, torchaudio, torchvision) - used to verify native wheel dependencies.

If probes fail, the runtime triggers a repair or full reinstall phase.

---

## Proxy Environment Propagation

Networking behind proxies requires environment variables (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY` etc.) to propagate into the runtime installer and runtime itself:

- `downloadProxyEnv()` exports typical proxy environment variables from the main process.
- These variables are passed to `uv sync` and related download commands invoked by the runtime installer.
- During testing, proxy env passthrough is verified to ensure that downloads leverage local proxy settings effectively.

---

## Runtime Regions and Download Mirrors

To optimize setup speed and reliability, `runtime-project.ts` supports detecting the user's network region and choosing mirrors:

- `RuntimeRegion` type includes `'auto'`, `'global'`, `'china'`, `'russia'`, `'restricted'`.
- `effectiveRegion()` tests latency to GitHub and a Chinese mirror proxy (`ghproxy.net`) to choose the optimal mirror.
- Environment variables like `UV_INDEX_URL` and `UV_PYTHON_INSTALL_MIRROR` are set accordingly.
- This region logic helps work around blocked or slow hosts and choose appropriate installation/mirror URLs by region.

---

## Interrupted-Install Markers and Clean Reinstall

- `.install-interrupted` file indicates that the last environment install was aborted.
- Presence of this flag prevents reusing partial or corrupted environments.
- The install logic creates and deletes this marker atomically around install steps.
- The repair agent can detect this marker and trigger a clean reinstall.
- Explicit clean reinstall actions remove the runtime folder and trigger a fresh install from sources.
- Repair actions also verify and evict broken native dependency packages (`torch` stack) selectively to speed retry.

---

## Repair Agent and Runtime Maintenance

The Electron shell exposes runtime repair actions for:

- Checking runtime health and readiness.
- Restarting or re-provisioning the runtime environment.
- Triggering dependency evictions and refreshes.
- Handling Windows on ARM and Intel Mac unsupported platform notifications.
- Managing runtime environment adjustments (e.g., torch variant switching).
- Providing isolated network environment for installer to avoid conflicts (proxy vars, mirrors).
- Integrating with the Electron UI to display install progress and error codes.

---

## Runtime Provisioning Sequence Diagram

```mermaid
sequenceDiagram
  participant ElectronMain as Electron Main Process
  participant RuntimeProject as runtime-project.ts
  participant UV as 'uv (Astral Universal Virtualenv)'
  participant Python as Python Interpreter
  participant ProxyEnv as Proxy Environment

  ElectronMain->>RuntimeProject: call installRuntime(bundle, project)
  RuntimeProject->>RuntimeProject: check existing interpreter & imports
  RuntimeProject-->>ElectronMain: imports ready? (runtimeCompatible)
  alt Imports ready
    RuntimeProject->>ElectronMain: mark .runtime-ready
  else Imports fail
    RuntimeProject->>RuntimeProject: copy source files (SOURCES)
    RuntimeProject->>ProxyEnv: fetch proxy variables
    RuntimeProject->>UV: run 'uv sync --managed-python' with env + torch variant pins
    UV-->>RuntimeProject: install result
    RuntimeProject->>Python: probe import (RUNTIME_IMPORT_PROBE)
    alt Probe success
      RuntimeProject->>ElectronMain: mark .runtime-ready
    else Probe fail
      RuntimeProject->>ElectronMain: mark interrupted_install
      RuntimeProject->>ElectronMain: throw install failure
    end
  end
```

---

## Summary Table of Key Functions & Constants

| Name                    | Type                   | Description                                                                                         | Location                         |
|-------------------------|------------------------|-------------------------------------------------------------------------------------------------|---------------------------------|
| `installRuntime`         | async function         | Core runtime environment installer, handles copy, uv install, import probing, torch variant.    | `runtime-project.ts:9-180`       |
| `runtimePython`          | function               | Returns path to python interpreter inside `.venv` for a given platform/project root             | `runtime-project.ts:145-149`     |
| `runtimeReady`           | async function         | Checks if `.runtime-ready` file exists and runtime import probe succeeds                         | `runtime-project.ts:214-233`     |
| `runtimeCompatible`      | async function         | Verifies if runtime is compatible by checking interpreter presence and import success           | `runtime-project.ts:234-279`     |
| `rocmTorchApplies`       | function               | Returns true if ROCm torch variant applies for platform                                       | `runtime-project.ts:48-50`       |
| `rocmTorchOptIn`         | function               | Returns true if ROCm torch is opted-in via env and platform supports it                      | `runtime-project.ts:52-57`       |
| `nvidiaDriverPresent`    | function               | Detects presence of NVIDIA driver by platform-specific file checks                              | `runtime-project.ts:171-190`     |
| `RUNTIME_IMPORT_PROBE`   | string constant        | Python import probe command string for verifying dependencies                                  | `runtime-project.ts:82-83`       |
| `RUNTIME_NATIVE_IMPORT_PROBE` | string constant  | Python import probe of only native torch packages                                              | `runtime-project.ts:81`          |
| `.install-interrupted`   | File marker            | Created at install start, deleted only on successful install to detect interrupted installs    | Implementation detail            |
| `downloadProxyEnv`       | function               | Extracts proxy env vars from main environment for download/install commands                      | `proxy-env.ts`                   |
| `RuntimeRegion`          | Union type             | Enum of runtime regions: 'auto', 'global', 'china', 'russia', 'restricted'                      | `runtime-project.ts`             |

---

## Integration in Electron Desktop Shell

In the Electron desktop shell's startup and repair workflows (`electron/src/main/backend-supervisor.ts` and repair agent), this runtime provisioning module is invoked when:

- No backend python interpreter is found.
- Existing environment is incompatible (missing dependencies/imports).
- Installation was interrupted.
- The user explicitly requests a repair or clean reinstall.
- The shell handles UI progress & error reporting based on `RuntimePhase`.

The setup interface shows first-run runtime bootstrap and exposes controls tied to these repair and provisioning actions.

---

## References and Sources

This documentation was derived from:

- `electron/src/main/runtime-project.ts` (main implementation, lines 1-180, 145-279)  
- `electron/src/main/runtime-project.test.ts` (test coverage and behavior validation)  
- `docs/electron-runtime.md` (runtime setup overview, rationale, platform-specific notes)  
- `electron/src/main/proxy-env.ts` (proxy environment capture and proxy support)  
- `electron/src/main/runtime-download.ts` (runtime installer downloader integration)  

Sources:  
`electron/src/main/runtime-project.ts:1-180,145-279`  
`electron/src/main/runtime-project.test.ts:1-174`  
`docs/electron-runtime.md:1-33`  
`electron/src/main/proxy-env.ts`  
`electron/src/main/runtime-download.ts`

---

---

# Page: Native Integrations & Packaging

# Native Integrations & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/electron-migration.md](docs/electron-migration.md)
- [docs/install/script.md](docs/install/script.md)
- [electron/CONTRACT.md](electron/CONTRACT.md)
- [electron/README.md](electron/README.md)
- [electron/electron-builder.config.mjs](electron/electron-builder.config.mjs)
- [electron/scripts/dev.mjs](electron/scripts/dev.mjs)
- [electron/src/main/app-identity.test.ts](electron/src/main/app-identity.test.ts)
- [electron/src/main/app-identity.ts](electron/src/main/app-identity.ts)
- [electron/src/main/backend-launch.test.ts](electron/src/main/backend-launch.test.ts)
- [electron/src/main/backend-port.test.ts](electron/src/main/backend-port.test.ts)
- [electron/src/main/backend-port.ts](electron/src/main/backend-port.ts)
- [electron/src/main/backend-setup.test.ts](electron/src/main/backend-setup.test.ts)
- [electron/src/main/backend-startup-budget.test.ts](electron/src/main/backend-startup-budget.test.ts)
- [electron/src/main/backend.ts](electron/src/main/backend.ts)
- [electron/src/main/dev-bundle.test.ts](electron/src/main/dev-bundle.test.ts)
- [electron/src/main/index.ts](electron/src/main/index.ts)
- [electron/src/main/runtime-dependencies.test.ts](electron/src/main/runtime-dependencies.test.ts)
- [electron/src/preload/index.d.ts](electron/src/preload/index.d.ts)
- [electron/tests/powershell-installer.ps1](electron/tests/powershell-installer.ps1)
- [scripts/check_electron_release_assets.py](scripts/check_electron_release_assets.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/prepare_electron_release.py](scripts/prepare_electron_release.py)
- [tests/test_electron_rehearsal_runtime.py](tests/test_electron_rehearsal_runtime.py)
- [tests/test_electron_release_assets.py](tests/test_electron_release_assets.py)
- [tests/test_electron_transition.py](tests/test_electron_transition.py)

</details>



This page describes the native desktop integration layer and packaging strategy for VoiceStudio’s Electron shell. It covers core app identity, developer bundle conventions, portable resource naming, the IPC contract linking renderer and main processes, the Rust-based native helper bridge, electron-builder configuration, release automation, updater mechanics, and platform-specific shell behaviors on macOS and Windows.

---

## 1. App Identity & Portable Filenames

VoiceStudio’s Electron shell establishes a consistent identity and resource layout across platforms:

- **App ID and product name** are defined in `electron-builder.config.mjs` (line 55–56) as:

  ```js
  appId: 'com.voicestudio.desktop',
  productName: 'VoiceStudio',
  ```

- **Artifact naming follows a stable pattern:**  
  `VoiceStudio-Electron-${version}-${os}-${arch}.${ext}`, ensuring clear platform and version traceability in packaged installers or archives.

- **Resource layout** bundles backend, frontend, and the OmniVoice model sources into a common `extraResources` folder (lines 66–93). These include compiled icons, Python backend code, React frontend build output, and metadata files like `pyproject.toml`, `README.md`, and license.

- To ensure filesystem portability, ASCII-safe filename constraints are applied via utility code in `pth-ascii.ts`, protecting against encoding or shell incompatibility issues.

This uniform identity setup enables stable cross-platform release workflows and supports installer signing and notarization.

**Sources:** electron/electron-builder.config.mjs:1-140, electron/src/main/pth-ascii.ts:1-40 (not shown but referenced).

---

## 2. Development Bundle & IPC Contract

### Dev Bundle

Development builds run from the `electron/` checkout with source code hot-reloading and direct node module resolution, differing from production bundles that package prebuilt assets.

- The runtime provisioning, backend launching, and spawn command are resolved dynamically in `backend.ts` using `resolveSpawnPlan` [electron/src/main/backend-launch.test.ts:45-72](). This function handles whether the local Python venv is ready or user needs setup.

### IPC Contract

Communication between the Electron renderer (frontend React) and main (Node/Electron) process is defined in two principal ways:

1. **CONTRACT.md:**  
   This markdown file outlines the API surface available via Electron IPC channels to guarantee that both sides share a consistent method contract, types, request/response formats, and event subscriptions.

2. **Preload Typings:**  
   TypeScript declaration files under `electron/src/preload/index.d.ts` formalize the types and interfaces exposed to the renderer, enabling typed IPC calls and event streams, enhancing static checking and editor experience.

This contract ensures that frontend-to-backend commands, status messages, configuration updates, and event streams remain compatible and robust against code changes.

**Sources:** electron/src/main/backend-launch.test.ts:45-72, electron/CONTRACT.md, electron/src/preload/index.d.ts (referenced).

---

## 3. The Native Desktop-Bridge Helper (Rust)

VoiceStudio includes a Rust-based native helper crate located under `native/desktop-bridge`.

This helper acts as a bridge for native operating system features that Electron alone cannot access or that require performant or secure native code, including:

- **Simulated typing and paste input:**  
  Implements OS-specific keyboard event injection required for dictation "simulate_paste" and live "simulate_type" functionality. It uses crates like `enigo` for cross-platform input synthesis.

- **Global hotkey registration:**  
  Manages system-wide shortcuts to toggle dictation or activate commands without focus.

- **Crash and error reporting:**  
  Hooks into OS signals to capture native crash frames and send them back to the Electron app for diagnostics.

The Rust helper compiles into a native binary packaged alongside the Electron shell, and its lifecycle is managed by the main Electron process.

**Sources:** electron/src/main/backend.ts (imports and references to native bridge), electron/README.md (implied), tests and workflow references for native builds [tests/test_electron_rehearsal_runtime.py:7-58](), [electron/electron-builder.config.mjs:10-44]().

---

## 4. Electron Builder Configuration & Release Pipeline

### Configuration

The file `electron/electron-builder.config.mjs` sets all packaging-related configuration:

- App ID, product name, versions, resource files, and native helper packaging.

- Platform-specific targets:

  - **Windows:** NSIS installer targeting x64 by default (lines 97–102).  
  - **macOS:** dmg and zip artifacts with mandatory entitlements and notarization (lines 108–125).  
  - **Linux:** `AppImage` and `.deb` packages with explicit icon and category metadata (lines 126–133).

- Includes an update feed configuration pointing to GitHub releases, with channels named by platform and arch, e.g., `electron-stable-win32-x64` (lines 134–139).

- Bundles statically-pinned `uv` binary helpers by arch (lines 35–44), supporting runtime sync and repair.

### Release Automation

- The GitHub Actions workflow `electron-release.yml` automates release builds for five platforms and archs: Linux x64, Windows x64, Windows ARM64 (experimental), macOS arm64, and macOS x64.

- Validates strict version tag matches before tagging to ensure single source of truth versioning across package.json, Python, and backend metadata.

- Publisher credentials for code signing and notarization are injected via GitHub secrets (`ELECTRON_MACOS_CSC_LINK`, `APPLE_ID`, `ELECTRON_WINDOWS_CSC_LINK`, etc.).

- The workflow builds installers, uploader release assets, retains immutable Tauri v0.5.3 feeds for backward compatibility with legacy clients, and triggers downstream Docker releases on publish.

**Sources:** electron/electron-builder.config.mjs:1-140, .github/workflows/electron-release.yml:1-157, docs/RELEASING.md:1-132.

---

## 5. Updater & Auto-Update Mechanism

VoiceStudio employs Electron's built-in auto-update functionality configured via electron-builder with:

- **Generic provider update feed** pointing at the GitHub release assets URL (see `publish` section in electron-builder.config.mjs at lines 134–138).

- **Stable channels only:** No preview or canary channels exist; all updates are published under platform and arch-specific stable feeds like `electron-stable-win32-x64`.

- Updater manifests (`electron-stable-*.yml`) are uploaded as release assets and indexed by the updater.

- The application checks these feeds at startup and prompts users to install updates.

This setup leverages GitHub Release infrastructure and official Electron updater APIs for seamless application upgrades.

**Sources:** electron/electron-builder.config.mjs:134-139, .github/workflows/electron-release.yml:84-90.

---

## 6. macOS Specifics

macOS packaging includes:

- Hardened runtime and code signing enforced via environment variables and secrets (lines 45–51 in electron-builder.config.mjs).

- Required entitlements are injected from `build/entitlements.mac.plist`.

- The microphone usage string for app privacy prompts is extracted from `build/Info.plist` at build time.

- Target architectures include arm64 and x64 with `.dmg` and `.zip` distributables.

- Advanced notarization and stapling are performed post-build using the Apple notarization pipeline with credentials (`APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`).

**Sources:** electron/electron-builder.config.mjs:45-51, 108-125, docs/RELEASING.md:6-25.

---

## 7. Windows Specifics

Windows packaging details:

- Uses NSIS installer configured for either x64 or ARM64 builds.

- Windows ARM64 builds are native Electron shells with a note that the Python runtime runs as an x64 emulated build (see docs/install/windows.md referenced in RELEASING.md).

- Code signing uses Authenticode certificates supplied through GitHub Secrets (`ELECTRON_WINDOWS_CSC_LINK`, `ELECTRON_WINDOWS_CSC_KEY_PASSWORD`).

- The release pipeline automatically builds and publishes installers and updater manifests with proper code signatures.

- Windows specifics also include environment variable handling to preserve legacy storage paths for `OMNIVOICE_DATA_DIR` and `OMNIVOICE_CACHE_DIR` to migrate old installs safely.

**Sources:** electron/electron-builder.config.mjs:97-102, docs/RELEASING.md:9-25, electron/src/main/backend-launch.test.ts:110-131.

---

## 8. IPC and Backend Contract Details

The Electron main process manages the lifecycle of the Python backend and manages IPC:

- `BackendSupervisor` class in `backend.ts` is responsible for spawning the backend process, handling ports, probing health endpoints, and reporting status to the renderer.

- Readiness budgets and retry logic are implemented to handle slow startups or backend crashes.

- The IPC contract ensures typed communication through preload scripts, with defined channels documented in `CONTRACT.md`.

- Environment variable overrides such as `OMNIVOICE_BACKEND_CMD` allow for custom backend launch commands during development or testing.

- The `asciiSafePthFiles` utility helps ensure portable importability of Python paths inside the Electron app's embedded environment.

**Diagram: Backend supervision and IPC contract**

```mermaid
graph TD
  Renderer["React Renderer"]
  Preload["Preload Scripts (TypeScript definitions)"]
  MainProcess["Electron Main Process"]
  Backend["Python Backend (FastAPI)"]

  Renderer -->|IPC Commands/Events| Preload
  Preload -->|Typed IPC calls| MainProcess
  MainProcess -->|HTTP/REST / SSE / WebSocket| Backend
  Backend -->|Status updates & responses| MainProcess
  MainProcess -->|Status events| Preload
  Preload -->|React hooks| Renderer
```

**Sources:** electron/src/main/backend.ts:1-183, electron/CONTRACT.md, electron/src/preload/index.d.ts.

---

## Summary of Native Integration Artifacts

| Aspect                     | Implementation / Location                   | Notes                            |
|----------------------------|--------------------------------------------|---------------------------------|
| App identity & metadata    | `electron-builder.config.mjs`              | Single source of truth version  |
| IPC contract & preload typings | `CONTRACT.md`, `electron/src/preload/index.d.ts` | Secures communication           |
| Native helper bridge       | `native/desktop-bridge` Rust crate         | Typing simulation, hotkeys      |
| Backend supervision        | `electron/src/main/backend.ts`             | Managed Python FastAPI backend  |
| Electron release pipeline  | `.github/workflows/electron-release.yml`   | Multi-platform packaging & signing |
| Runtime provisioning       | `electron/src/main/runtime-project.ts`     | venv creation & repair          |
| macOS entitlements & signing | `build/entitlements.mac.plist`, GitHub secrets | Privacy compliance, notarize    |
| Windows NSIS installer & signing | NSIS config in builder + GitHub secrets | Native installer generation     |

---

# Diagrams Bridging Natural Language Space to Code Entity Space

### Diagram 1: Native Integrations Cluster

```mermaid
graph TD
  UserInteraction["User Input / Hotkeys (Natural Language)"]
  ElectronShell["Electron Main Process"]
  RustHelper["native/desktop-bridge (Rust)"]
  BackendProcess["backend/main.py (FastAPI)"]
  Renderer["renderer React App"]
  IPCContract["CONTRACT.md + preload typing"]

  UserInteraction -->|Global hotkey| RustHelper
  RustHelper -->|Native key/mouse events| OS
  Renderer -->|IPC call| ElectronShell
  ElectronShell -->|Spawns + supervises| BackendProcess
  ElectronShell -->|IPC event| Renderer
  Renderer -- Contract --> IPCContract
  ElectronShell -- Contract --> IPCContract
```

### Diagram 2: Packaging & Release Workflow

```mermaid
graph TD
  SourceCode["github.com/debpalash/VoiceStudio"]
  CI["GitHub Actions: electron-release.yml"]
  ElectronBuilder["electron-builder.config.mjs"]
  Artifacts["Release Artifacts: EXE, DMG, AppImage"]
  Releases["GitHub Releases + Updater Feeds"]
  Users["End Users"]

  SourceCode --> CI
  CI -->|Builds per platform| ElectronBuilder
  ElectronBuilder --> Artifacts
  Artifacts --> Releases
  Users -->|Download & Auto-Update| Releases
```

---

# References

- electron/src/main/backend.ts  
- electron/src/main/backend-launch.test.ts  
- electron/electron-builder.config.mjs  
- .github/workflows/electron-release.yml  
- docs/RELEASING.md  
- electron/CONTRACT.md  
- native/desktop-bridge (Rust helper)  
- electron/src/preload/index.d.ts  
- tests/test_electron_rehearsal_runtime.py  

---

This concludes the detailed technical overview of VoiceStudio's native integration and packaging subsystems.

---

# Page: OmniVoice Model & Training

# OmniVoice Model & Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/telephony/agent.py](backend/services/telephony/agent.py)
- [docs/engines/omnivoice.md](docs/engines/omnivoice.md)
- [docs/integrations/calls.md](docs/integrations/calls.md)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [tests/test_call_agent.py](tests/test_call_agent.py)
- [tests/test_clone_long_reference.py](tests/test_clone_long_reference.py)
- [tests/test_clone_reference_resolution.py](tests/test_clone_reference_resolution.py)
- [tests/test_omnivoice_reference_bound.py](tests/test_omnivoice_reference_bound.py)
- [tests/test_reference_asr_offline.py](tests/test_reference_asr_offline.py)

</details>



OmniVoice is the core text-to-speech (TTS) model powering VoiceStudio’s advanced synthesis capabilities. It supports zero-shot voice cloning and natural language driven voice design across 646+ languages with high-fidelity 24 kHz output. This section provides a high-level overview of the OmniVoice model package, including its architecture, inference modes, voice design taxonomy, and the training and evaluation pipeline. Detailed technical descriptions and code-level insights are available in the linked child pages.

---

### Purpose and Scope

The OmniVoice model package is the primary synthesis backend within VoiceStudio. It consists of:

- A multi-codebook, transformer-based diffusion model for speech generation.
- Flexible inference interfaces allowing voice cloning from a reference audio clip, voice design from natural language instructions, or fully automated voice creation.
- A robust training pipeline using Accelerate + DeepSpeed for efficient multi-GPU scaling.
- An evaluation suite with metrics like Word Error Rate (WER), Mean Opinion Score (MOS), and speaker similarity.

While this page outlines the big picture, the details of architecture, CLI tools, data handling, and training workflows are covered in the child pages:

- **[Model Architecture & Inference](#9.1)** — Model class, generation logic, inference CLI tools, voice design validation, and GGUF runtime binary.
- **[Training Pipeline & Evaluation](#9.2)** — Training scripts, config, data loaders, checkpointing, and evaluation metrics.

---

### System Architecture Overview

The OmniVoice model bridges inputs in natural language and reference audio spaces into discrete codebooks enabling speech synthesis through diffusion.

The core code entities relate as follows:

```mermaid
graph TD
    subgraph "Model Core"
        OV["class OmniVoice"]
        OVC["OmniVoiceConfig (dataclass)"]
        OVG["OmniVoiceGenerationConfig (dataclass)"]
    end

    subgraph "Generation Pipeline"
        TASK["GenerationTask (dataclass)"]
        VCP["VoiceClonePrompt (audio tokens, transcript, RMS)"]
        RDE["RuleDurationEstimator (predict speech duration)"]
    end

    subgraph "Utility Modules"
        AUDIO["audio.py (audio DSP utilities)"]
        VOICEDESIGN["voice_design.py (instruct validation & taxonomy)"]
        LANGMAP["lang_map.py (language identifiers and names)"]
    end

    OV --> OVC
    OVG --> OV
    TASK --> OV
    OV --> AUDIO
    OV --> VOICEDESIGN
    OV --> LANGMAP
    OV --> RDE
    VCP --> TASK
```

This design supports dynamic generation with extensible parameters and multi-modal input (text, audio).

**Sources:** [omnivoice/models/omnivoice.py:18-183]()

---

### Model Architecture & Inference

The OmniVoice model features:

- A transformer backbone with multiple audio codebooks (typically 8) representing discrete audio tokens. This enables high-quality speech generation via diffusion sampling.
- Three main inference modes:
  1. **Voice Cloning:** Uses a reference audio clip (~3–15 seconds) optionally paired with a transcript to replicate speaker characteristics.
  2. **Voice Design:** Generates voices from linguistic and paralinguistic parameters described in natural language instruct strings (attributes like gender, age, accent, whisper).
  3. **Auto Voice:** Automated procedural voice creation without external reference.

Inference occurs through the model’s `generate()` method, which performs text splitting, duration estimation, conditioning with the reference clip or style instruct, and diffusion sampling. The generation config controls parameters such as number of diffusion steps, guidance scale, temperature, and denoising [omnivoice/models/omnivoice.py:24-28, 160-178]().

Reference audio prompts are stored as `VoiceClonePrompt` bundles containing processed audio tokens and metadata to speed up repeated uses and persist across sessions.

The model lazily loads heavy dependencies like `torch`, `torchaudio`, and the speech recognizer to minimize startup overhead [omnivoice/__init__.py:24-38]().

For comprehensive details on:
- Inference modes and text chunking strategy,
- Generation parameters and their tuning,
- Reference binding and offline ASR fallback handling, and
- The `omnivoice-infer`, `omnivoice-demo`, and `omnivoice-dub` CLI tools plus the GGUF runtime binary in `bin/`,

please see the **[Model Architecture & Inference](#9.1)** child page.

**Sources:** [omnivoice/models/omnivoice.py:20-28, 160-178](), [omnivoice/__init__.py:24-38](), [docs/engines/omnivoice.md:1-122]()

---

### Voice-Design Taxonomy

OmniVoice supports voice design using a fixed vocabulary of style attributes expressing speaker identity and prosody, e.g., gender, age, pitch, whisper, English accents, and Chinese dialects. This vocabulary is rigorously validated for mutual exclusivity and language-specific constraints during inference [omnivoice/models/omnivoice.py:72-80]().

This taxonomy enables:
- Consistent voice attribute conditioning without needing a reference audio clip,
- Stylized natural language instruct strings parsed by the model at inference,
- Cross-lingual voice adaptations by combining instructions with reference audio.

Voice design naturally complements voice cloning allowing attribute overrides or pure instruct-based generation.

---

### Training Pipeline & Evaluation

The training pipeline leverages:

- The `OmniTrainer` and associated scripts that utilize HuggingFace Accelerate with DeepSpeed ZeRO-2 optimization for efficient multi-GPU distributed training.
- Large-scale pretraining on curated datasets (e.g., the Emilia dataset) and flexible fine-tuning on user data.
- Checkpoint saving and `.ovsvoice` bundle exports preserving model weights and metadata for reloading and sharing.

The pipeline is tightly integrated with data loaders, config files, and scripts in `omnivoice/training` and `omnivoice/data`. Evaluation is performed with metrics such as:

- Word Error Rate (WER) for transcription accuracy,
- Mean Opinion Score (MOS) for perceptual quality,
- Speaker similarity scoring to quantify voice clone fidelity.

For a detailed look at training orchestration, evaluation suite, and experiment management, please see the **[Training Pipeline & Evaluation](#9.2)** child page.

```mermaid
flowchart LR
    subgraph "Data Preparation"
        DS["Emilia Dataset"]
        TX["Transcripts"]
        AUD["Clean Audio"]
    end

    subgraph "Training Infrastructure"
        OT["OmniTrainer (Accelerate + DeepSpeed)"]
        CKP["Checkpoint (.pt files)"]
    end

    subgraph "Artifacts"
        OVS[".ovsvoice model bundle"]
    end

    DS --> OT
    TX --> OT
    AUD --> OT
    OT --> CKP
    CKP --> OVS
```

**Sources:** [omnivoice/models/omnivoice.py:25-27](), [docs/migration/real-time-voice-cloning.md:130-133]()

---

### Summary of Key Code Entities

| Component                   | Responsibility                                                     | Location/Reference                     |
|----------------------------|------------------------------------------------------------------|--------------------------------------|
| `OmniVoice`                | Core model class: forward, generate, cloning, and design modes  | `omnivoice/models/omnivoice.py`      |
| `OmniVoiceConfig`          | Model hyperparameters and architecture specification            | `omnivoice/models/omnivoice.py`      |
| `OmniVoiceGenerationConfig`| Controls inference parameters (steps, scale, temperature, etc.) | `omnivoice/models/omnivoice.py`      |
| `VoiceClonePrompt`         | Container for cached reference audio tokens + transcript + RMS  | `omnivoice/models/omnivoice.py`      |
| `GenerationTask`            | Batches generation requests with inputs, language, and refs     | `omnivoice/models/omnivoice.py`      |
| `RuleDurationEstimator`    | Predicts optimal speech duration from input text                | `omnivoice/utils/duration.py` (imported) |
| Voice design utilities      | Validate and interpret voice design instruct strings            | `omnivoice/utils/voice_design.py`    |

---

### Next Steps

To explore the OmniVoice system in depth, consult the following child pages:

- **[Model Architecture & Inference](#9.1):** Comprehensive technical details on model class implementation, generation algorithms, inference CLI tools, voice design taxonomy enforcement, and runtime binaries.
- **[Training Pipeline & Evaluation](#9.2):** Full training pipeline including distributed training setup, data loading, hyperparameter configuration, checkpoint management, and evaluation metrics.

These pages will provide the code-level insights necessary to understand or extend the OmniVoice package.

---

**Sources for this page:**  
[omnivoice/models/omnivoice.py:1-200](), [tests/test_reference_asr_offline.py:1-151](), [tests/test_omnivoice_reference_bound.py:1-189](), [docs/engines/omnivoice.md:1-122](), [tests/test_clone_long_reference.py:1-195](), [tests/test_clone_reference_resolution.py:1-195]()

---

# Page: Model Architecture & Inference

# Model Architecture & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/engines.py](backend/api/routers/engines.py)
- [backend/api/routers/setup/models.py](backend/api/routers/setup/models.py)
- [backend/config/models.yaml](backend/config/models.yaml)
- [backend/engines/omnivoice_subprocess/main.py](backend/engines/omnivoice_subprocess/main.py)
- [backend/migrations/versions/0007_rebuild_poisoned_design_instruct.py](backend/migrations/versions/0007_rebuild_poisoned_design_instruct.py)
- [backend/services/telephony/agent.py](backend/services/telephony/agent.py)
- [backend/tests/test_model_load_shutdown.py](backend/tests/test_model_load_shutdown.py)
- [docs/engines/omnivoice.md](docs/engines/omnivoice.md)
- [docs/integrations/calls.md](docs/integrations/calls.md)
- [omnivoice/cli/demo.py](omnivoice/cli/demo.py)
- [omnivoice/cli/infer.py](omnivoice/cli/infer.py)
- [omnivoice/cli/infer_batch.py](omnivoice/cli/infer_batch.py)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [omnivoice/utils/voice_design.py](omnivoice/utils/voice_design.py)
- [tests/backend/api/test_engines_route_shape.py](tests/backend/api/test_engines_route_shape.py)
- [tests/backend/services/test_tts_backend_registry.py](tests/backend/services/test_tts_backend_registry.py)
- [tests/test_call_agent.py](tests/test_call_agent.py)
- [tests/test_clone_long_reference.py](tests/test_clone_long_reference.py)
- [tests/test_clone_reference_resolution.py](tests/test_clone_reference_resolution.py)
- [tests/test_cpu_arm_hosts.py](tests/test_cpu_arm_hosts.py)
- [tests/test_hf_mirror_error_class.py](tests/test_hf_mirror_error_class.py)
- [tests/test_migration_0007_instruct_rebuild.py](tests/test_migration_0007_instruct_rebuild.py)
- [tests/test_omnivoice_reference_bound.py](tests/test_omnivoice_reference_bound.py)
- [tests/test_reference_asr_offline.py](tests/test_reference_asr_offline.py)
- [tests/test_voice_design_instruct_heal.py](tests/test_voice_design_instruct_heal.py)

</details>



This page details the **OmniVoice** model, the core diffusion-based text-to-speech model powering VoiceStudio. It covers the Python model implementation, the inference pipeline, supported inference modes including cloning and voice design, generation parameters, reference binding using offline ASR, voice design taxonomy validation, and the CLI interfaces including the GGUF CPU runtime in `bin/`.

---

## OmniVoice Model Architecture

The OmniVoice model is implemented mainly in the `OmniVoice` class, which inherits from `transformers.PreTrainedModel` and encapsulates all components needed for both inference and training. This core model is located in `omnivoice/models/omnivoice.py`.

### Core Implementation Highlights

- **`OmniVoice` Class**: The main model class with methods for loading a pretrained checkpoint (`from_pretrained`) and running generation (`generate`) [omnivoice/models/omnivoice.py:20-27, 41-52]().
- **Configuration**: Parameters for model size, codebook weights, diffusion steps, and tokenization details are handled in associated dataclasses like `OmniVoiceGenerationConfig` [omnivoice/models/omnivoice.py:160-177]().
- **Audio Tokenization**: Uses a specialized `audio_tokenizer` (HiggsAudioV2 transformer tokenizer) loaded lazily to avoid heavy imports and failures on systems missing `torchaudio` or similar dependencies [omnivoice/models/omnivoice.py:85-90, 185-200]().
- **Prompt Classes**: 
  - `VoiceClonePrompt` encapsulates reference audio tokens, reference transcript, and RMS energy values, supporting serialization to/from disk for reuse [omnivoice/models/omnivoice.py:108-156]().
  - `GenerationTask` bundles synthesis requests including input texts, target lengths, languages, instructions, and references [omnivoice/models/omnivoice.py:180-200]().

### Diffusion Model Architecture
The OmniVoice model applies a diffusion-based generation paradigm optimized for speech audio tokens, conditioned on text and reference prompts for voice cloning or voice design.

---

## Inference Pipeline & Modes

The `generate()` method in `OmniVoice` supports several synthesis modes:

### 1. Voice Cloning Mode
- Accepts a short audio sample and an optional reference transcript to clone the speaker's voice.
- The `VoiceClonePrompt` is created by encoding the reference audio clip into audio tokens.
- If no transcript is provided, an offline ASR model (like a cached Whisper variant) is optionally used to generate the transcript for conditioning.
- Reference audio is trimmed to a maximum safe window length (~15 sec) and cleansed of silence to ensure stable cloning [omnivoice/models/omnivoice.py:20-30, 102-160]().

### 2. Voice Design Mode
- Speech synthesis based on natural language instruct strings describing voice attributes (e.g., "female, British accent, soft-spoken").
- The instruct strings are validated against a taxonomy defined in `omnivoice/utils/voice_design.py` which provides valid tags and bans mutually exclusive combinations.
- This mode does not require a reference audio sample; it uses learned attribute embeddings to guide generation [omnivoice/models/omnivoice.py:70-85](), [omnivoice/utils/voice_design.py]().

### 3. Auto Voice Mode
- Uses default voice attributes and no reference.
- Acts as a fallback or simple TTS mode without speaker-cloning or style transfer.

### Generation Parameters

Generation parameters are encapsulated in `OmniVoiceGenerationConfig` with fields such as:
- `num_step`: Number of diffusion steps.
- `guidance_scale`: CFG scale controlling how closely the model follows conditioning prompts.
- `t_shift`: Scheduler time shift.
- `layer_penalty_factor`: Penalty for overused layers to improve diversity.
- `position_temperature`, `class_temperature`: Temperature controls for variability.
- `denoise`: Whether to apply denoising postprocessing.
- Chunking parameters for streaming and long audio [omnivoice/models/omnivoice.py:160-177]().

---

## Reference Binding & Offline ASR

Cloning can optionally rely on a speech recognizer to obtain the reference transcript from the clone audio when none is supplied. This offline ASR is done without network access by requiring the ASR models to be installed locally beforehand.

- The model first attempts to use an installed catalogue recognizer (e.g., Whisper variants).
- If no ASR model is found locally, cloning without a transcript is rejected.
- Transcription is done with local models only to avoid implicit large downloads during generation or cloning [tests/test_reference_asr_offline.py:1-150]().

---

## Voice Design Taxonomy Validation

Instruct strings used for voice design are checked for:
- Valid tags from predefined English and Chinese tag sets.
- Non-conflicting categories (for example, only one gender tag allowed).
- Mappings and language-specific translations for tags.
  
This validation ensures only supported attribute combinations reach the model.

The frontend builds safe instruct strings via `buildDesignInstruct`, applying the same filtering logic and mutually exclusive tag normalization [omnivoice/utils/voice_design.py](), [frontend/src/utils/voiceInstruct.js:33-67]().

---

## Isolation & Inference Interfaces

OmniVoice supports three primary CLI interfaces, each representing different isolation and runtime environments:

### 1. `omnivoice-infer` CLI
- Python-based CLI that loads the `OmniVoice` Python class.
- Suitable for interactive use or integration with backend services [omnivoice/cli/infer.py]().

### 2. `omnivoice-tts` GGUF binary
- A highly optimized CPU runtime implemented in C++ using the GGML library.
- Supports inference with the same OmniVoice model weights in quantized GGUF format.
- Located in the `bin/` directory with platform-specific binaries (`omnivoice-tts-linux-x86_64`, `omnivoice-tts-windows-x86_64.exe`, `omnivoice-tts-darwin-arm64`).
- The Python backend spawns this binary as a subprocess via the `OmniVoiceGGUFBackend` class, which communicates with it using pipes [backend/engines/omnivoice_gguf/backend.py:1-62]().

### 3. Sidecar subprocess `omnivoice-subprocess`
- A Python subprocess sidecar launched by the backend for isolating GPU inference.
- Implements a protocol with length-prefixed JSON messages over stdin/stdout for commands like `synthesize` and status messages.
- Supports heartbeat progress updates during model loading for UI feedback.
- Shares the parent's Python environment and model loading code for consistent results.
- Can be hard-killed if wedged during generation [backend/engines/omnivoice_subprocess/main.py:1-182]().

---

## Data Flow: Natural Language to Code Entities

```mermaid
graph TD
  subgraph "User Intents & Inputs"
    UText["Input Text"]
    URefAudio["Reference Audio (optional)"]
    URefText["Reference Transcript (optional)"]
    UInstruct["Voice Design Instructions (optional)"]
    ULang["Target Language (optional)"]
  end

  subgraph "OmniVoice Model (omnivoice/models/omnivoice.py)"
    OM["OmniVoice.from_pretrained()"]
    GEN["model.generate()"]
    PROMPT["VoiceClonePrompt / GenerationTask"]
    ASR["Offline ASR Transcriber (optional)"]
    DESIGN["Voice Design Taxonomy Validation"]
    CONFIG["OmniVoiceGenerationConfig"]
  end

  UText --> GEN
  URefAudio --> PROMPT
  URefText --> PROMPT
  PROMPT --> GEN
  UInstruct --> DESIGN
  DESIGN --> GEN
  ULang --> GEN
  OM --> GEN
  ASR -.-> PROMPT
  PROMPT --> GEN --> "Audio Output"
  
  classDef code fill:#fff,stroke:#000,stroke-width:1px;
  class OM,GEN,PROMPT,ASR,DESIGN,CONFIG code;
  
  %% Add legends
  NL[/"Natural Language Space"/]
  CE[/"Code Entity Space"/]
  NL --> UText
  CE --> OM
```

---

## Engines & Backend Interaction

VoiceStudio backend exposes information and controls over installed TTS engines including OmniVoice. The `backend/api/routers/engines.py` router:

- Enumerates all TTS, ASR, and LLM backends with their status and capabilities.
- Reports whether engines are pinned by environment variables.
- Exposes backend metadata including sample rates and language support.
- Handles health checks for in-process and subprocess engines [backend/api/routers/engines.py:1-169]().

The OmniVoice backend is identifiable by IDs `"omnivoice"` or `"omnivoice-subprocess"` depending on runtime isolation mode.

---

## CLI & Binary Runtime Details

### GGUF Runtime in `bin/`

The GGUF runtime is a native binary implementing OmniVoice TTS with GGML quantized weights. It is used mainly for CPU inference outside Python.

- Loaded and invoked by the `OmniVoiceGGUFBackend` Python class.
- Supports multiple platforms with appropriate shared libraries linked dynamically.
- Model weights are converted to GGUF before use.
- Provides a production-worthy CPU fallback with small memory footprint and acceptable latency.

### Sidecar Subprocess

The sidecar is a Python subprocess launched by the backend to isolate GPU VRAM usage and recover from wedged states safely.

- Communicates via a defined JSON frame protocol.
- Loads the same checkpoint and model as the in-process backend.
- Supports progress reporting and model-loading heartbeats.
- Receives synthesize commands with options for cloning and voice design.

---

## Summary Table: OmniVoice Inference Interfaces

| Interface              | Description                                  | Isolation        | Runtime         | Typical Use Case                  |
|------------------------|----------------------------------------------|------------------|-----------------|---------------------------------|
| Python Model (`generate`)   | Direct Python API method                    | In-process       | Python          | Fast development, services      |
| `omnivoice-subprocess`      | Python subprocess sidecar for safety        | Subprocess       | Python child    | GPU inference isolation         |
| `omnivoice-tts` GGUF Binary | Native CPU runtime via GGUF quantized model | Out-of-process   | C++ GGML binary | Lightweight CPU inference       |

---

## Sources

- `omnivoice/models/omnivoice.py:1-200` (core model, dataclasses, generate method)  
- `backend/api/routers/engines.py:1-169` (engine registry API)  
- `backend/engines/omnivoice_subprocess/main.py:1-182` (sidecar subprocess implementation)  
- `omnivoice/utils/voice_design.py` (voice design taxonomy validation)  
- `tests/test_reference_asr_offline.py:1-150` (offline ASR cloning considerations)  
- `backend/engines/omnivoice_gguf/backend.py:1-62` (GGUF backend integration)  
- `docs/engines/omnivoice.md` (high-level engine notes and usage)  

---

This section is a leaf page with no child pages. It forms the core technical documentation on the OmniVoice model and its runtime components within VoiceStudio.

---

# Page: Training Pipeline & Evaluation

# Training Pipeline & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/setup/models.py](backend/api/routers/setup/models.py)
- [backend/config/models.yaml](backend/config/models.yaml)
- [backend/engines/omnivoice_subprocess/main.py](backend/engines/omnivoice_subprocess/main.py)
- [backend/services/telephony/agent.py](backend/services/telephony/agent.py)
- [backend/tests/test_model_load_shutdown.py](backend/tests/test_model_load_shutdown.py)
- [docs/engines/omnivoice.md](docs/engines/omnivoice.md)
- [docs/integrations/calls.md](docs/integrations/calls.md)
- [omnivoice/cli/demo.py](omnivoice/cli/demo.py)
- [omnivoice/cli/infer.py](omnivoice/cli/infer.py)
- [omnivoice/cli/infer_batch.py](omnivoice/cli/infer_batch.py)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [tests/test_call_agent.py](tests/test_call_agent.py)
- [tests/test_clone_long_reference.py](tests/test_clone_long_reference.py)
- [tests/test_clone_reference_resolution.py](tests/test_clone_reference_resolution.py)
- [tests/test_cpu_arm_hosts.py](tests/test_cpu_arm_hosts.py)
- [tests/test_hf_mirror_error_class.py](tests/test_hf_mirror_error_class.py)
- [tests/test_omnivoice_reference_bound.py](tests/test_omnivoice_reference_bound.py)
- [tests/test_reference_asr_offline.py](tests/test_reference_asr_offline.py)

</details>



The training pipeline and evaluation suite in VoiceStudio are focused on fine-tuning and assessing the **OmniVoice** text-to-speech (TTS) model. This section covers how training is orchestrated using advanced distributed technologies (HuggingFace Accelerate and DeepSpeed), the handling of data through loaders and configurations, the checkpointing mechanism, as well as evaluation metrics implemented under the `omnivoice/eval/` directory. The purpose is to explain the architecture, data flow, key classes and CLI scripts, and to illustrate the evaluation loop, bridging conceptual understanding and code entities.

---

## Scope and Overview

The training subsystem lives primarily under the `omnivoice/training` package and interacts closely with the core `OmniVoice` model class defined in `omnivoice/models/omnivoice.py`. Training leverages distributed training frameworks — **HuggingFace Accelerate** for multi-GPU orchestration and **DeepSpeed ZeRO-2** to optimize memory usage, enabling large-scale training on datasets such as Emilia. For evaluation, the repository provides an extensive suite supporting Word Error Rate (WER), Mean Opinion Score (MOS) proxies, and speaker similarity, implemented in `omnivoice/eval`.

---

## Training Pipeline

### 1. Model: OmniVoice and Loss Computation

- The **OmniVoice** class is the core model that supports inference (`generate()`) and training (`forward()`), with training losses computed internally. The model accepts audio tokens and other conditioning features to learn voice cloning capabilities across numerous languages. The training loss guides the optimization process.

- The main class and its training-relevant methods are implemented in `omnivoice/models/omnivoice.py`, lines 1-200 (and beyond) provide the full model and related dataclasses such as `OmniVoiceGenerationConfig` and `GenerationTask` which support batching and configuration of training parameters.

### 2. Distributed Training Orchestration: Accelerate + DeepSpeed

- The training harness uses **HuggingFace Accelerate** to distribute training across multiple GPUs transparently, managing device placement, gradient synchronization, and mixed precision.

- **DeepSpeed ZeRO-2** is employed for memory optimization, partitioning optimizer states and gradients, crucial for the large dimensionality of diffusion TTS models like OmniVoice.

- These technologies are wired together in `omnivoice/training/trainer.py` and `omnivoice/training/builder.py` (not fully shown here but indicated by references in the model source), facilitating initialization, config parsing, and lifecycle management of training.

### 3. Data Loading

- Data loaders prepared under `omnivoice/data/` handle datasets such as the Emilia multilingual corpus. The loaders transform raw audio and text into tokenized batches for training, supporting dynamic padding and distributed sampling.

- They ensure efficient feeding of data into the training loop with appropriate transformations to audio token embeddings and text conditioning.

### 4. Training Control & CLI

- The training pipeline is exposed via command-line scripts under `omnivoice/scripts/` which wrap the builder and trainer logic, configuring hyperparameters and dataset paths.

- Checkpointing, early stopping, profiling, and logging are integrated through the trainer CLI and configuration files, following best practices for reproducibility and robustness.

### Diagram: Training Pipeline and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Architecture (Diffusion TTS)"]
        B["Distributed Training Orchestration"]
        C["Data Loading & Preprocessing"]
        D["Training CLI (configuration, logging)"]
        E["Checkpointing & Resume"]
    end

    subgraph "Code Entity Space"
        A --> F["OmniVoice.forward()"]
        B --> G["omnivoice.training.trainer/ builder + Accelerate + DeepSpeed"]
        C --> H["omnivoice.data loaders (Emilia, etc.)"]
        D --> I["omnivoice.scripts CLI wrappers"]
        E --> J["Checkpoint logic in trainer + disk snapshots"]
    end

    F --- [omnivoice/models/omnivoice.py:21-200]()
    G --- [omnivoice/training/trainer.py:full]()
    H --- [omnivoice/data/loaders.py:full]()
    I --- [omnivoice/scripts/train.py]()
    J --- [omnivoice/training/trainer.py:checkpointing section]()
```

**Sources:** [omnivoice/models/omnivoice.py:21-200](), [omnivoice/training/trainer.py](), [omnivoice/training/builder.py](), [omnivoice/data/loaders.py](), [omnivoice/scripts/train.py]()

---

## Configuration & Data Flow Details

### Core Dataclasses for Training Config

- `OmniVoiceGenerationConfig` encapsulates generation-related parameters such as `num_step`, `guidance_scale`, `denoise`, and chunk duration thresholds. These influence how audio and conditioning signals are sampled and processed during training and evaluation.

- `GenerationTask` structures a training batch, holding lists of texts, target audio lengths, language info, reference audio tokens, and speed modifiers.

Both classes live in `omnivoice/models/omnivoice.py` lines 160-200 and facilitate organized batch construction.

### Data Flow through Training Loop

1. Raw audio and texts → Tokenized batches by DataLoader.
2. Batch passed to `OmniVoice.forward()` → computes diffusion loss.
3. Loss reduction → gradient calculation.
4. Gradients synchronized across devices by Accelerate/DeepSpeed.
5. Optimizer steps update model parameters.
6. Periodic checkpoint save triggered.
7. Logging hooks report metrics.

### Checkpointing

- Model, optimizer, and training state are saved at regular intervals to disk.

- The design supports process interruption and restart, essential for long-running training sessions on large datasets.

- Checkpoints facilitate resuming training seamlessly and provide snapshots for evaluation.

---

## Evaluation Suite

Located under `omnivoice/eval/`, the evaluation suite measures TTS model quality on key metrics used in speech synthesis research.

### Metrics Covered

| Metric                 | Description                                                      | Implementation Notes                            |
|------------------------|------------------------------------------------------------------|------------------------------------------------|
| Word Error Rate (WER)   | Compare ASR transcripts of generated audio vs input text.        | Uses WhisperX or other ASR backends.            |
| Mean Opinion Score (MOS) Proxy | Automated estimation of naturalness and audio quality.         | Proxy scoring models correlate with human MOS. |
| Speaker Similarity     | Cosine similarity of speaker embeddings between references and output. | Verifies identity preservation, key in cloning.|

### Data Flow for Evaluation

- The evaluation generally follows:

    1. Input text + reference audio → model generate audio.
    2. Generated audio → ASR engine generates hypothesis transcript.
    3. Compute WER against original text.
    4. Compute speaker embedding similarity between generated and reference audio.
    5. Calculate MOS proxy scores on audio artifacts.

### Diagram: Evaluation Flow with Code Components

```mermaid
sequenceDiagram
    participant CLI as omnivoice-train CLI
    participant Model as OmniVoice
    participant Eval as omnivoice.eval.suite
    participant ASR as WhisperX ASR Engine

    CLI->>Model: .generate(text, ref_audio, config)
    Model-->>Eval: Generated audio tensor
    Eval->>ASR: Transcribe(generated_audio)
    ASR-->>Eval: Hypothesis text
    Eval->>Eval: Compute WER(hypothesis, reference)
    Eval->>Eval: Compute Speaker Similarity
    Eval->>Eval: Compute MOS Proxy Scores
    Eval-->>CLI: Evaluation Metrics Report
```

---

## Summary

- The **Training Pipeline** wraps the core `OmniVoice` model with distributed training powered by HuggingFace Accelerate and DeepSpeed.

- Model configuration and data loaders enable flexible input batching and multimodal conditioning.

- Robust checkpoint mechanisms support training resilience.

- The **Evaluation Suite** under `omnivoice/eval` provides objective quantitative metrics (WER, MOS proxies, speaker similarity) crucial for model benchmarking and quality assurance.

This system integrates deeply with the VoiceStudio backend to provide extensible, modular training and evaluation infrastructure for research and production deployment.

---

**Sources:**  
- `omnivoice/models/omnivoice.py:1-200`  
- `omnivoice/training/trainer.py` (implied)  
- `omnivoice/training/builder.py` (implied)  
- `omnivoice/data/loaders.py` (implied)  
- `omnivoice/scripts/` (CLI wrappers implied)  
- `omnivoice/eval/` (suite implementation implied)  
- `docs/engines/omnivoice.md:1-122` (background info)

---

# Page: APIs, Integrations & Remote Compute

# APIs, Integrations & Remote Compute

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/dependencies.py](backend/api/dependencies.py)
- [backend/api/routers/media_tools.py](backend/api/routers/media_tools.py)
- [backend/core/path_authorization.py](backend/core/path_authorization.py)
- [backend/mcp_server.py](backend/mcp_server.py)
- [backend/services/media_tools.py](backend/services/media_tools.py)
- [docs/api-auth.md](docs/api-auth.md)
- [docs/electron-tools.md](docs/electron-tools.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/remote-gpu.md](docs/remote-gpu.md)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_ffmpeg_filter_file_2236.py](tests/test_ffmpeg_filter_file_2236.py)
- [tests/test_loopback_server_mode.py](tests/test_loopback_server_mode.py)
- [tests/test_mcp_mount.py](tests/test_mcp_mount.py)
- [tests/test_mcp_timeouts_2040.py](tests/test_mcp_timeouts_2040.py)
- [tests/test_media_tools.py](tests/test_media_tools.py)
- [tests/test_models_dir_setting.py](tests/test_models_dir_setting.py)
- [tests/test_network_middleware.py](tests/test_network_middleware.py)
- [tests/test_network_share_lifecycle.py](tests/test_network_share_lifecycle.py)
- [tests/test_port_in_use_exit.py](tests/test_port_in_use_exit.py)

</details>



This section provides a high-level overview of VoiceStudio's external-facing APIs, integration points, and support for distributed remote computation. VoiceStudio is built around a powerful local-first desktop application but also exposes its core voice synthesis, transcription, and agentic interaction capabilities through multiple protocols and networking layers. The backend supports both local and remote clients with flexible authentication and extensibility.

VoiceStudio offers a rich integration surface supporting legacy compatibility (OpenAI-compatible REST), modern AI agent protocols (MCP), telephony voice agents, remote GPU compute workers, and network sharing facilities for accessing remote LLM providers. This page links to detailed child pages for each sub-topic.

---

## External APIs & Protocols Overview

VoiceStudio's backend runs a FastAPI server that exposes:

- **OpenAI-compatible REST API:** Endpoints like `/v1/audio/speech`, `/v1/audio/transcriptions`, `/v1/audio/voices` allow clients written for OpenAI to operate unchanged against local or remote voice models.

- **Model Context Protocol (MCP) server:** Exposes a `/mcp` endpoint for AI agents (Claude Code, Cursor, etc) to request voice cloning, speech synthesis, and transcription using a JSON-RPC-over-HTTP or stdio model context protocol.

- **WebSocket streaming:** Ultra-low-latency TTS audio streaming via a `/ws/tts` WebSocket route enables interactive agent scenarios.

- **Batch queue and dubbing pipeline:** Sequential job orchestration endpoint `/batch/enqueue` supports scalable video dubbing workflows controlled via persisted SQLite state.

All of these interfaces atop the same voice synthesis, ASR, and model management core services in the backend.

```mermaid
graph TD
    subgraph "External Clients"
        A["OpenAI SDK / LangChain"]
        B["AI Agents (Claude, Cursor)"]
        C["Remote Web UI / Browser"]
    end

    subgraph "VoiceStudio Backend (FastAPI)"
        direction TB
        D["backend/api/routers/openai_compat.py"]
        E["backend/mcp_server.py"]
        F["backend/api/routers/tts_stream.py"]
        G["backend/api/routers/batch.py"]
        H["backend/main.py (middleware, auth)"]
    end

    subgraph "Core Service Layer"
        I["backend/services/model_manager.py"]
        J["backend/services/mcp_bindings.py"]
        K["backend/tts_backend.py"]
        L["backend/asr_backend.py"]
    end

    A -- "POST /v1/audio/*" --> D
    B -- "JSON-RPC /mcp (stdio/HTTP/SSE)" --> E
    C -- "Bearer/PIN Auth, HTTP & WebSocket" --> H
    D --> K
    D --> L
    E --> K
    E --> J
    F --> K
    G --> I
```

**Sources:** [backend/api/routers/openai_compat.py:1-20](), [backend/mcp_server.py:1-20](), [backend/api/routers/tts_stream.py:1-17](), [backend/api/routers/batch.py:7-17](), [backend/api/dependencies.py:1-161]().

---

## OpenAI-Compatible REST API

VoiceStudio provides a fully OpenAI-compatible audio synthesis and transcription REST API to allow seamless substitution in existing OpenAI-based tooling:

- **Speech synthesis (`POST /v1/audio/speech`):** Supports core OpenAI parameters (`model`, `voice`, `input`) plus extensions for fine voice design and prosody control.

- **Transcriptions (`POST /v1/audio/transcriptions`):** Uses WhisperX or other ASR backends to decode audio into text, supporting multiple languages with optional timestamps.

- **Voice & model querying (`GET /v1/audio/voices`, `/v1/models`):** Enumerate locally saved voice profiles or available TTS models.

- **Authentication & Authorization:** Loopback (localhost) access is open by default; remote calls require an API key or a session authenticated via a lightweight PIN. Two-tier credentialing ensures admin operations remain protected.

For full details on request parameters, routes, and security, see the child page [OpenAI-Compatible REST API & Auth](#10.1).

```mermaid
graph LR
    subgraph "OpenAI-Compatible API Endpoints"
        V1Speak["POST /v1/audio/speech"]
        V1Transcribe["POST /v1/audio/transcriptions"]
        V1Voices["GET /v1/audio/voices"]
        V1Models["GET /v1/models"]
    end

    subgraph "Implementation Files"
        OA["backend/api/routers/openai_compat.py"]
        Auth["backend/api/dependencies.py"]
        Models["backend/services/model_manager.py"]
        TTS["backend/tts_backend.py"]
        ASR["backend/asr_backend.py"]
    end

    V1Speak --> OA
    V1Speak --> TTS
    V1Transcribe --> OA
    V1Transcribe --> ASR
    V1Voices --> OA
    V1Models --> Models
    OA --> Auth
```

**Sources:** [backend/api/routers/openai_compat.py:1-150](), [backend/api/dependencies.py:1-161](), [docs/api-auth.md:1-155]().

---

## MCP Server & Agent Integrations

The Model Context Protocol (MCP) server enables external AI agents (such as Claude Code, Cursor) to integrate deeply with VoiceStudio via a standardized language-agnostic JSON-RPC interface:

- **MCP Mount:** The MCP server is **mounted within the main backend** at `/mcp`. It requires no additional processes—opening VoiceStudio exposes it automatically.

- **Agent Tools:** Key tools exposed include `generate_speech` (text-to-audio), `clone_voice` (audio-to-profile), `transcribe` (speech-to-text), plus listing tools for voices and languages.

- **Per-Agent Voice Bindings:** You can bind a unique voice profile for each agent `client_id`, allowing personalities or agents to speak in custom voices.

- **Transport Modes:** Supports HTTP/SSE for remote agents and a `mcp_shim` for stdio transport compatibility.

- **Security Boundary:** A base directory limits file access; output modes allow inline base64 WAV or filesystem URLs to avoid bloat in LLM context sizes.

For detailed usage, configuration, and the full tool list, see [MCP Server & Agent Integrations](#10.2).

```mermaid
graph LR
    subgraph "MCP Client (Agents)"
        Agent1["Claude Code"]
        Agent2["Cursor"]
    end

    subgraph "VoiceStudio Backend MCP Server"
        MCP["backend/mcp_server.py"]
        MBindings["backend/services/mcp_bindings.py"]
    end

    subgraph "Voice Profiles & Core"
        Profiles["backend/api/routers/profiles.py"]
        TTS["backend/tts_backend.py"]
        ASR["backend/asr_backend.py"]
    end

    Agent1 -->|JSON-RPC /mcp| MCP
    Agent2 -->|JSON-RPC /mcp| MCP
    MCP --> MBindings
    MCP --> TTS
    MCP --> ASR
    MBindings --> Profiles
```

**Sources:** [docs/mcp.md:1-102](), [backend/mcp_server.py:1-168](), [tests/test_mcp_mount.py:1-175]().

---

## Telephony & Voice Agents

VoiceStudio can integrate with telephony systems by managing inbound call answering and AI voice agents:

- The backend service in `backend/services/telephony` manages the call agent loop, personas, and conversation state.

- This integration enables agentic scenarios such as answering inbound calls with custom voice personalities and dynamic speech generation.

- See the dedicated child page [Telephony & Voice Agents](#10.3) for examples and documentation.

**Sources:** (not in provided docs for full details, see child page).

---

## Remote GPU Workers

For scenarios needing scaled compute beyond the local desktop, VoiceStudio supports distributed remote GPU workers:

- The remote workers connect over gRPC and use a custom worker_v1 protocol for voice synthesis, transcribing, and voice conversion.

- They manage TLS-secured transports, key management, job scheduling, capacity/deadline tracking, and artifact upload/download.

- The desktop/backend can route and migrate jobs to the remote pool, allowing the main UI to remain responsive while heavy inference runs elsewhere.

- See [Remote GPU Workers](#10.4) for full protocol and configuration details.

```mermaid
graph TD
    VS["VoiceStudio Backend"]
    RemoteWorker["backend/worker/worker_v1.py"]
    GRPCTransport["gRPC transport, security, TLS"]
    Scheduler["Job scheduler, pool, backend executor"]
    VoiceConvert["voice_convert module"]

    VS --> Scheduler
    Scheduler --> RemoteWorker
    RemoteWorker --> GRPCTransport
    Scheduler --> VoiceConvert
```

**Sources:** [docs/remote-gpu.md:1-145]().

---

## Network Sharing & LLM Providers

VoiceStudio enables sharing voices and access over networks securely:

- Supports **Network Share** lifecycle with PIN and API key controls for casual versus durable sharing.

- Integrates with Tailscale for secure MagicDNS and zero-config encrypted networking.

- Manages LLM provider registry with configurable transports and routing for OpenAI, Ollama, LM Studio, Cloudflare, etc.

- The system applies outbound HTTP guards to control traffic, skill-based routing, and translation API integration.

See the child page [Network Sharing & LLM Providers](#10.5) for full walkthroughs and security considerations.

---

# Summary

VoiceStudio exposes a multifaceted external API surface supporting open standard integrations and modern AI agent protocols. The system balances ease of out-of-the-box local use with scalable remote GPU inference and network sharing capabilities. Authentication options range from loopback openness to API keys and PINs, ensuring security in multi-user and public network deployments.

For detailed technical integration, authentication schemes, and protocol specifications, see the individual child pages:

- [OpenAI-Compatible REST API & Auth](#10.1)
- [MCP Server & Agent Integrations](#10.2)
- [Telephony & Voice Agents](#10.3)
- [Remote GPU Workers](#10.4)
- [Network Sharing & LLM Providers](#10.5)

---

**Sources:**
- backend/api/routers/openai_compat.py
- backend/mcp_server.py
- backend/api/dependencies.py
- backend/api/routers/tts_stream.py
- backend/api/routers/batch.py
- docs/api-auth.md
- docs/mcp.md
- docs/remote-gpu.md
- tests/test_mcp_mount.py

---

# Page: OpenAI-Compatible REST API & Auth

# 10.1 OpenAI-Compatible REST API & Auth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/dependencies.py](backend/api/dependencies.py)
- [backend/api/routers/archetypes.py](backend/api/routers/archetypes.py)
- [backend/api/routers/batch.py](backend/api/routers/batch.py)
- [backend/api/routers/dub_export.py](backend/api/routers/dub_export.py)
- [backend/api/routers/dub_generate.py](backend/api/routers/dub_generate.py)
- [backend/api/routers/media_tools.py](backend/api/routers/media_tools.py)
- [backend/api/routers/openai_compat.py](backend/api/routers/openai_compat.py)
- [backend/api/routers/tts_stream.py](backend/api/routers/tts_stream.py)
- [backend/core/path_authorization.py](backend/core/path_authorization.py)
- [backend/services/media_tools.py](backend/services/media_tools.py)
- [docs/api-auth.md](docs/api-auth.md)
- [docs/electron-tools.md](docs/electron-tools.md)
- [docs/remote-gpu.md](docs/remote-gpu.md)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_dub_export_unique.py](tests/test_dub_export_unique.py)
- [tests/test_ffmpeg_filter_file_2236.py](tests/test_ffmpeg_filter_file_2236.py)
- [tests/test_filesystem_boundaries.py](tests/test_filesystem_boundaries.py)
- [tests/test_loopback_server_mode.py](tests/test_loopback_server_mode.py)
- [tests/test_media_tools.py](tests/test_media_tools.py)
- [tests/test_models_dir_setting.py](tests/test_models_dir_setting.py)
- [tests/test_text_normalization_routes.py](tests/test_text_normalization_routes.py)

</details>



VoiceStudio implements a **drop-in OpenAI-compatible REST API** for audio synthesis and transcription services, enabling seamless interoperability with any client or SDK designed for the OpenAI Audio API. This includes endpoints for speech synthesis, transcription, translation, voice listing, and model discovery. Authentication uses a dual-gate approach—loopback for local calls, and API key / PIN gating for remote clients—with special considerations for server mode and path authorization.

---

## Purpose and Scope

This page documents the internal design, implementation, and authentication model of the OpenAI-compatible REST API in VoiceStudio, covering:

- The core endpoints: `/v1/audio/speech`, `/v1/audio/transcriptions`, `/v1/audio/translations`, `/v1/models`, and `/v1/audio/voices`
- API extensions in request parameters beyond vanilla OpenAI
- Authentication and gating mechanisms for local vs remote access including API key, loopback, PIN, server mode, and trusted networks
- Path authorization and resource access controls
- Integration with the GPU worker pool and TTS/ASR backends
- Developer-facing documentation and OpenAPI / Scalar docs exposure

This page is a leaf node with no child sections.

---

## 1. API Overview

VoiceStudio implements an OpenAI-compatible audio API as a FastAPI router exposing `/v1` prefixed endpoints. The goal is zero code changes for clients built on the official OpenAI Audio spec or similarly compatible SDKs and tools.

The supported endpoints and their primary functions are:

| Endpoint                           | Description                                                                                   |
|----------------------------------|-----------------------------------------------------------------------------------------------|
| `POST /v1/audio/speech`           | Text-to-Speech synthesis, producing audio in requested format                                 |
| `POST /v1/audio/transcriptions`   | Speech-to-Text transcription for uploaded audio files                                        |
| `POST /v1/audio/translations`     | Speech-to-Text transcription plus translation to English (uses Whisper engines)              |
| `GET /v1/models`                  | List OpenAI-style models combined with VoiceStudio installed engine IDs                      |
| `GET /v1/models/{id}`             | Get detailed info for one model                                                              |
| `GET /v1/audio/voices`            | VoiceStudio extension: list available voice profiles with metadata                            |

Error responses use the OpenAI error shape:

```json
{
  "error": {
    "message": "<string>",
    "type": "<error_type>",
    "param": "<parameter>",
    "code": "<error_code>"
  },
  "detail": "<legacy_detail_message>"
}
```

This allows SDKs to raise typed OpenAI errors while remaining compatible with legacy VoiceStudio client code.

Sources: [backend/api/routers/openai_compat.py:1-172]()

---

## 2. Request Flow & Implementation Details

### 2.1 Request Lifecycle

1. **Entry point:**
   Requests arrive at `openai_compat.py` router under `/v1` prefix.
   
2. **Authentication:**
   Authorization is enforced via imported middleware and dependencies checking:
   - Loopback origin required by default
   - API key required when configured (`OMNIVOICE_API_KEY`)
   - PIN used for casual LAN sharing (see Auth section)
   
3. **Model and engine resolution:**
   The requested `model` or voice alias is mapped to a VoiceStudio engine backend (e.g., `omnivoice`), leveraging aliases like `tts-1` or matching regexes for GPT-style mini models.

4. **Async GPU pool admission:**
   Heavy GPU operations are gated asynchronously through the shared `_gpu_pool` in `services.model_manager` to prevent VRAM exhaustion.

5. **Backend synthesis / recognition:**
   The designated TTS or ASR backend performs generation or transcription:
   - TTS requests handled by `OmniVoiceBackend` or others
   - ASR requests handled by Whisper or aligned backends

6. **Post-processing:**
   For TTS, outputs are normalized and optionally watermarked for synthetic provenance.

7. **Response:**
   Media is streamed or returned in the requested `response_format` (wav, mp3, opus, etc.) compliant with OpenAI spec.

---

### 2.2 Key FastAPI Router Implementation

- The router uses a custom route class `OpenAIErrorRoute` which captures all exceptions and reformats error responses in OpenAI's error shape.

- The TTS endpoint extracts parameters such as `model`, `voice`, `input` text, and extension parameters like `num_step` and `guidance_scale`.

- The transcription and translation endpoints accept audio file uploads as `UploadFile` instances and return the recognized or translated text.

- Voice listing queries the backend SQLite `voice_profiles` table and returns enriched metadata about available voices.

- Model listing merges VoiceStudio engine aliases with OpenAI model names for compatibility.

---

### 2.3 VoiceStudio Extensions

The API adds extra parameters that extend OpenAI's base Audio API:

| Parameter         | Description                                          |
|-------------------|------------------------------------------------------|
| `num_step`        | Number of diffusion steps (1-128, default 16).       |
| `guidance_scale`  | Classifier-free guidance weight (0-20, default 2.0). |
| `instruct`        | Textual style or emotion instruction for TTS engine.|

It also supports VoiceStudio-specific voice aliases and metadata handling such as locked voice references and profile instruct overrides.

Sources: [backend/api/routers/openai_compat.py:20-130](), [backend/api/routers/openai_compat.py:150-172]()

---

## 3. Authentication & Authorization Model

### 3.1 Multi-Layer Security Gates

VoiceStudio distinguishes **consumption** APIs (TTS, ASR, voices) from **admin** APIs (`/system/*`, `/api/settings/*`).

| Gate                   | Activation                         | Applies to                     | Notes                                |
| ---------------------- | -------------------------------- | ----------------------------- | ----------------------------------- |
| **Loopback Gate**       | Always active unless in server mode | Default for local-only access  | Localhost traffic always allowed    |
| **API Key (`Bearer`)**  | `OMNIVOICE_API_KEY` environment  | Remote HTTP & WebSocket clients| Required for remote admin and consumption if configured |
| **Share PIN**           | In-app Network share toggle      | Non-loopback HTTP consumption  | Lightweight gate for casual LAN sharing |
| **Trusted Networks**    | `OMNIVOICE_TRUSTED_NETWORKS` env| Consumption APIs (non-admin)   | CIDR ranges trusted, admin routes still require loopback or API key |
| **Server Mode**         | `OMNIVOICE_SERVER_MODE` env       | Overrides loopback gate        | For Docker/Headless deployments where loopback detection fails |

---

### 3.2 Authentication Dependencies

The core HTTP request authentication checks happen in `api.dependencies` module:

- `require_loopback`: Allows only localhost requests unless in server mode, then allows credentials.
- `require_admin`: Requires API key or admin session with strict CSRF checks.
- Check for API key in `Authorization: Bearer <key>` header, legacy cookies, or query param (deprecated).
- Share PIN can be supplied via `X-OmniVoice-Pin` header, `ov_pin` cookie, or `?pin=` query param (HTTP only).
- WebSocket endpoints validate keys via `ws_remote_authorized` dependency (PIN does not authorize WS).
- Native access (filesystem) routes further restrict to true loopback, never bypassed by server mode.

---

### 3.3 Security Entity & Flow Diagram

```mermaid
graph TD
    REQ["fastapi.Request"]
    IP["request.client.host"]
    IS_LOOPBACK["is_loopback(host)"]
    IS_LOCALHOST["is_local_host(host)"]
    PIN["Share PIN (session)"]
    API_KEY["API Key (OMNIVOICE_API_KEY)"]
    SERVER_MODE["OMNIVOICE_SERVER_MODE"]
    TRUST_NETS["OMNIVOICE_TRUSTED_NETWORKS"]
    REQ_LOOPBACK["require_loopback()"]
    REQ_ADMIN["require_admin()"]

    REQ --> IP
    IP --> IS_LOOPBACK
    IP --> IS_LOCALHOST
    TRUST_NETS --> IS_LOCALHOST
    IS_LOOPBACK --> REQ_LOOPBACK
    SERVER_MODE --> REQ_LOOPBACK
    API_KEY --> REQ_ADMIN
    PIN --> REQ_ADMIN
    REQ --> REQ_ADMIN
```

- The request's client IP is evaluated for loopback or trusted network membership.
- Loopback gate permits requests without credentials locally.
- Remote requests must provide valid API key or PIN for consumption APIs.
- Admin routes require API key only.
- Server mode disables strict loopback gating but still requires API key for admin.

Sources: [backend/api/dependencies.py:20-161](), [docs/api-auth.md:1-155](), [backend/api/routers/openai_compat.py:1-80]()

---

## 4. Extension Parameters

VoiceStudio enhances the OpenAI audio API by accepting additional TTS parameters:

| Parameter         | Default | Description                             |
|-------------------|---------|---------------------------------------|
| `num_step`        | 16      | Number of iterative diffusion steps for generation (1-128) |
| `guidance_scale`  | 2.0     | Classifier-Free Guidance weight (0-20) |
| `instruct`        | None    | Text instruction for style or emotion control |
| `voice`           | None    | Voice Profile ID or alias (also handles locked voice audio references) |

These parameters are passed through and interpreted by the TTS backend adapters, allowing fine-grained voice style control.

Sources: [backend/api/routers/openai_compat.py:95-130]()

---

## 5. API Key / Loopback Gating Details

- **Loopback origin** (`127.0.0.1`, `::1`, `localhost`) is always allowed without credentials.
- If backend environment variable `OMNIVOICE_API_KEY` is set, all non-loopback requests require a valid API key.
- The **Share PIN** mechanism is a short-lived 6-digit numeric code generated per session, toggled in-app for LAN sharing, and only protects HTTP requests (not WebSocket).
- **Trusted networks** are CIDR ranges configured in `OMNIVOICE_TRUSTED_NETWORKS`, exempting these IPs from PIN/API key gating on consumption routes.
- In **server mode** (typically Docker deployments with `OMNIVOICE_SERVER_MODE=1`), the loopback gating is relaxed because origin IPs appear remote; thus API key authentication applies instead.
- Admin routes (`/system/*`, `/api/settings/*`) always require API key or admin session credentials, never accessible by PIN or trusted networks alone.
- CSRF protections are enforced on side-effectful requests for cookie-bound credentials.

Sources: [docs/api-auth.md:1-155](), [backend/api/dependencies.py:130-160]()

---

## 6. Server Mode and Path Authorization

### 6.1 Server Mode Behavior

- The environment variable `OMNIVOICE_SERVER_MODE` signals that the backend is running in a headless or containerized environment.
- Loopback origin checks become ineffective due to Docker network address rewriting (NAT).
- As a result, read-only APIs allow unauthenticated access if no admin credential is configured, but all mutations require presenting an API key.
- This prevents accidental exposure of privileged admin routes on network-mapped ports without keys.

### 6.2 Path & File Access Controls

- Path resolution helpers ensure that any requested file paths belong strictly inside configured data directories like `VOICES_DIR` or `DUB_DIR`.
- Symlinks and traversal outside allowed roots are rejected.
- This access boundary protects against path traversal attacks and file system escapes.
- Only requests with native access granted (loopback + admin scopes) can modify host files or request sensitive paths.

Sources: [backend/api/dependencies.py:30-54](), [backend/core/path_authorization.py:10-50]() (inferred), [tests/test_filesystem_boundaries.py:1-180]().

---

## 7. OpenAPI & Scalar Documentation

- The `/docs` endpoint exposes the interactive Swagger UI including the OpenAI-compatible routes.
- The API router for OpenAI compatibility uses a specialized `OpenAIErrorRoute` to deliver standard OpenAI error shapes, improving client experience.
- This router declares its endpoints with tags `["OpenAI-Compatible Audio API"]`.
- The verification of request and response schemas is aligned with the OpenAI spec but extends it smoothly with VoiceStudio parameters.
- Advanced tools like Scalar use this OpenAPI spec for dynamic API exploration and integration.

Sources: [backend/api/routers/openai_compat.py:130-150](), [docs/remote-gpu.md:88-89]().

---

## 8. Summary Diagram: OpenAI API Request to Backend Components

```mermaid
graph LR
    Client["Client (OpenAI SDK, curl, pipecat)"]
    OpenAICompat["openai_compat.py (API router)"]
    AuthDeps["api.dependencies (API key, PIN, loopback)"]
    GPU_Pool["services.model_manager._gpu_pool (GPU task queue)"]
    TTS_Backend["services.tts_backend (OmniVoice, other engines)"]
    ASR_Backend["services.asr_backend (Whisper, WhisperX)"]
    Watermarker["services.watermark (AudioSeal)"]
    DB["SQLite voice_profiles, models tables"]

    Client --> |POST /v1/audio/speech| OpenAICompat
    OpenAICompat --> AuthDeps
    AuthDeps --> |validated| OpenAICompat
    OpenAICompat --> GPU_Pool
    GPU_Pool --> TTS_Backend
    TTS_Backend --> GPU_Pool
    GPU_Pool --> OpenAICompat
    OpenAICompat --> Watermarker
    Watermarker --> OpenAICompat
    OpenAICompat --> Client

    Client --> |POST /v1/audio/transcriptions| OpenAICompat
    OpenAICompat --> GPU_Pool
    GPU_Pool --> ASR_Backend
    ASR_Backend --> GPU_Pool
    GPU_Pool --> OpenAICompat
    OpenAICompat --> Client

    OpenAICompat --> DB
```

This diagram illustrates the primary flow of an OpenAI-compatible request:

- Incoming requests hit the `openai_compat.py` router.
- Authentication dependencies verify the client credentials.
- Calls are routed to the GPU-pooled backend engines.
- Results are optionally watermarked and returned to the client.
- Voice and model metadata is read from the SQLite database.

Sources: [backend/api/routers/openai_compat.py:1-172](), [backend/api/dependencies.py:1-161](), [backend/services/model_manager.py:10-40](referenced).

---

# References

- Main API router: `backend/api/routers/openai_compat.py` [1-172]()
- Authentication dependencies: `backend/api/dependencies.py` [1-161]()
- Batch dubbing queue (usage example): `backend/api/routers/batch.py` [1-180]()
- Auth documentation: `docs/api-auth.md` [1-155]()
- Tests on authentication and path security: `tests/test_loopback_server_mode.py`, `tests/test_filesystem_boundaries.py`

---

This completes the detailed technical documentation for the VoiceStudio OpenAI-compatible REST API and its authentication model.

---

# Page: MCP Server & Agent Integrations

# MCP Server & Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/mcp_server.py](backend/mcp_server.py)
- [backend/plugins/__init__.py](backend/plugins/__init__.py)
- [backend/services/audio_io.py](backend/services/audio_io.py)
- [backend/services/gpu_sandbox.py](backend/services/gpu_sandbox.py)
- [backend/services/plugin_sdk.py](backend/services/plugin_sdk.py)
- [docs/branding.md](docs/branding.md)
- [docs/integration-directory.md](docs/integration-directory.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/production-private-api.md](docs/production-private-api.md)
- [electron/src/renderer/src/features/integrations/integration-detail-page.test.tsx](electron/src/renderer/src/features/integrations/integration-detail-page.test.tsx)
- [electron/src/renderer/src/features/integrations/integration-detail-page.tsx](electron/src/renderer/src/features/integrations/integration-detail-page.tsx)
- [electron/src/renderer/src/features/integrations/integration-setup.test.ts](electron/src/renderer/src/features/integrations/integration-setup.test.ts)
- [electron/src/renderer/src/features/integrations/mcp-setup.ts](electron/src/renderer/src/features/integrations/mcp-setup.ts)
- [electron/src/renderer/src/features/integrations/setup-registry.ts](electron/src/renderer/src/features/integrations/setup-registry.ts)
- [tests/backend/services/test_audio_io.py](tests/backend/services/test_audio_io.py)
- [tests/test_mcp_client_setup.py](tests/test_mcp_client_setup.py)
- [tests/test_mcp_mount.py](tests/test_mcp_mount.py)
- [tests/test_mcp_output_mode.py](tests/test_mcp_output_mode.py)
- [tests/test_mcp_timeouts_2040.py](tests/test_mcp_timeouts_2040.py)
- [tests/test_network_middleware.py](tests/test_network_middleware.py)
- [tests/test_network_share_lifecycle.py](tests/test_network_share_lifecycle.py)
- [tests/test_port_in_use_exit.py](tests/test_port_in_use_exit.py)
- [tests/test_synth_error_classes.py](tests/test_synth_error_classes.py)
- [tests/test_torchaudio_io_gate.py](tests/test_torchaudio_io_gate.py)

</details>



VoiceStudio exposes its core voice synthesis, cloning, transcription, and voice listing capabilities to AI agents through the **Model Context Protocol (MCP)** framework. This integration empowers AI agents such as Claude Code, Cursor, local OpenAI-compatible agents, and many others to synthesize speech locally, clone voices, transcribe, and access personal voice profiles seamlessly.

The MCP server is implemented as a **FastMCP** server instance that mounts directly onto the running VoiceStudio backend FastAPI server under the `/mcp` path. This server shares the backend's GPU worker pool and voice profile database, ensuring consistent state and efficient resource usage.

---

## Architecture & Transport

VoiceStudio supports two main transport modalities for the MCP server:

1. **Streamable HTTP (SSE) Transport - `/mcp` endpoint**  
   The default and primary server interface. Remote agents and Dockerized clients connect over HTTP(S). This is implemented as a FastAPI mount exposing MCP tools as Streamable HTTP methods at `/mcp/` [docs/mcp.md:1-7](), [backend/mcp_server.py:166-208]().

2. **Stdio Proxy (mcp_shim)**  
   For legacy or local clients supporting only stdio JSON-RPC (e.g., Claude Desktop), a bundled shim (`backend.mcp_shim`) proxies RPC calls to the HTTP `/mcp` endpoint [docs/mcp.md:44-57]().

### MCP Server Creation & Lazy Initialization

The MCP server is created via the `create_mcp_server` factory function that can optionally take a FastAPI app instance to mount on [backend/mcp_server.py:98-134](). This pattern allows lazy import of the third-party MCP library and shields users without the MCP needs from loading unnecessary dependencies or incurring startup penalties [backend/mcp_server.py:75-95]().  

Upon creation, the MCP server exposes a set of tools that are wrappers around backend API calls, performing voice synthesis, cloning, transcription, voice listing, etc.

---

## Data and Control Flow

Below is a diagram that traces how a natural language agent request ("Speak in my voice") becomes a voice synthesis operation routed through the MCP layer into the core backend services:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent (e.g. Claude, Cursor)"]
    end

    subgraph "MCP Layer (backend/mcp_server.py)"
        Tool["generate_speech tool"]
        ClientId["_current_client_id()"]
        ApiCall["_api_post_form()"]
    end

    subgraph "Core Backend (backend/main.py)"
        Generate["/generate endpoint"]
        TTSBackend["services.tts_backend.TTSBackend"]
        GpuPool["ResilientGpuPool"]
    end

    Agent --> Tool
    Tool --> ClientId
    Tool -- "calls internal HTTP POST /generate" --> ApiCall
    ApiCall --> Generate
    Generate --> TTSBackend
    TTSBackend --> GpuPool
    GpuPool -- "PCM WAV audio" --> Tool
```

This sequence ensures voice bindings per agent are respected (`_current_client_id`), and backend timeouts and queueing are integrated seamlessly. The audio is delivered back inline as WAV base64 or as a file URL depending on configured output mode (see below).

**Sources:** [backend/mcp_server.py:75-179](), [docs/mcp.md:1-20]()

---

## Exposed MCP Tools

VoiceStudio's MCP server exposes the following primary tools (each mapped to backend operations):

| Tool Name          | Purpose                                                      | Description & Notes                                                                                                                                                   |
|--------------------|--------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `generate_speech`   | Synthesize speech to audio                                   | Converts input text into WAV (default), Ogg, or Opus (via FFmpeg). Uses bound voice profile unless `profile_id` explicitly supplied. Supports speed, language, style [backend/mcp_server.py:602-700](). |
| `clone_voice`       | Create a new voice profile from reference audio               | Accepts base64-encoded audio or file path (inside allowed base path) to create a new voice profile. Returns profile ID [backend/mcp_server.py:450-485]().            |
| `design_voice`      | Create a new design voice by description                      | Uses voice design taxonomy to produce a stable synthetic voice identity from textual traits. Returns profile ID.                                                    |
| `transcribe`        | Audio → text transcription                                   | Uses backend ASR engines to transcribe base64 audio or file path audio inputs. Supports 646+ languages [backend/mcp_server.py:530-595]().                              |
| `list_voices`       | List all available voice profiles                            | Returns JSON-encoded voice profile metadata, including readiness and voice type [backend/mcp_server.py:710-745]().                                                  |
| `list_personalities` | List voice personality presets                              | Enumerates preset "personalities" for voice style instruct strings.                                                                                                 |
| `list_languages`    | List all supported TTS languages                            | Returns all languages supported for generation.                                                                                                                   |
| `check_health`      | Check backend and GPU health                                | Reports backend readiness and active GPU device info for client monitoring [backend/mcp_server.py:164-167]().                                                      |

**Important:** `generate_speech` can return audio either inline base64 (`resources` mode), or serve audio as file URLs (`files` mode) stored under a shared base directory for large data efficiency and external player usage [docs/mcp.md:30-70]().  

---

## Per-Agent Voice Bindings

VoiceStudio maintains bindings of client identity strings (from `X-OmniVoice-Client-Id` HTTP header) to voice profile IDs, stored in the SQLite `mcp_client_bindings` table. This allows different agents or integrations to speak using distinct voices automatically.

### Voice Resolution Order

When an agent invokes `generate_speech`, the voice is resolved in this priority:

1.   Explicit `profile_id` argument in the tool call.
2.   Voice associated with the `X-OmniVoice-Client-Id` header via the bindings.
3.   Default global voice profile set in the backend.

This allows flexible customization per agent while preserving backward compatibility.

### Management UI and APIs

The **MCP Bindings Panel** in the frontend (`MCPBindingsPanel.jsx`) provides the UI to assign and remove client ID to voice profile mappings. It interacts with loopback-only backend APIs:

| HTTP Method | Endpoint              | Description                         |
|-------------|-----------------------|-----------------------------------|
| GET         | `/api/mcp/bindings`   | List all client ID to profile bindings |
| PUT         | `/api/mcp/bindings`   | Create or update a binding         |
| DELETE      | `/api/mcp/bindings/{client_id}` | Remove a binding                   |

This feature enables users to customize voices per integrated agent without manual per-request voice selections.

---

## MCP Output Modes and Audio File Handling

### Output Modes

MCP audio output can be configured via the `OMNIVOICE_MCP_OUTPUT_MODE` environment variable:

| Mode       | Description                                                  |
|------------|--------------------------------------------------------------|
| `resources` (default) | Audio is returned inline as base64-encoded WAV in the JSON response payload.     |
| `files`    | Audio is saved under a shared base directory and returned as an HTTP URL to the audio file (WAV or encoded Opus/Ogg).      |
| `both`     | Returns both inline WAV and file URL for maximum compatibility.              |

The `OMNIVOICE_MCP_BASE_PATH` environment variable sets the shared base directory for file inputs and audio file outputs in `files`/`both` modes. It is a security boundary confining file access and write operations. If unset, file-shaped inputs are rejected to prevent directory traversal or unauthorized access.

### Audio File Format and Extensions

The server inspects uploaded reference audio bytes to infer the correct file extension for storage by examining "magic bytes" signatures of popular audio containers (WAV, FLAC, MP3, OGG, M4A) [backend/mcp_server.py:63-83]().

FFmpeg is utilized by the backend to transcode WAV to Ogg/Opus as requested. This transcoding also supports caching of encoded audio to reduce latency on repeated client fetches.

---

## Security and Network Configuration Guardrails

### DNS-Rebinding and Allowed Hosts

By default, the MCP server enforces a strict allowlist that permits only `localhost` connections over the transport to prevent DNS rebinding attacks. For legitimate scenarios like Docker containers (`host.containers.internal`) or LAN access, the allowlist can be extended via the `OMNIVOICE_MCP_ALLOWED_HOSTS` environment variable [backend/mcp_server.py:117-133]().  

This allows safe multi-host access while maintaining security safeguards.

### Input Audio Safety

To prevent unauthorized access via path traversal, the server:

- Confines all audio file inputs to the configured `OMNIVOICE_MCP_BASE_PATH`.
- Resolves all paths to absolute canonical form and checks containment.
- Opens files with no symbolic link following to prevent symlink escape.
- Rejects inputs larger than 200 MB to enforce resource limits.

Additionally, the server decodes base64 inputs leniently; handling common agents prepending `data:audio/wav;base64,` metadata URIs [backend/mcp_server.py:33-60]().

---

## MCP Timeouts and Backend Budget Coordination

The MCP server enforces request timeouts per tool to avoid wasted agent wait times and to allow early client-side timeout detection. Timeout values respect environment variables:

| Env Variable                       | Applies To       | Default (s)               |
|----------------------------------|------------------|--------------------------|
| `OMNIVOICE_MCP_TIMEOUT_S`         | All MCP tools    | Backend default + grace   |
| `OMNIVOICE_ASR_TRANSCRIBE_TIMEOUT_S` | Transcribe tool | 300 s                    |
| `OMNIVOICE_GPU_QUEUE_TIMEOUT_S`    | generate_speech   | 1800 s (GPU queue wait)  |
| `OMNIVOICE_GENERATE_TIMEOUT_S`     | generate_speech   | 600 s CPU-based gen timeout |
| `OMNIVOICE_CPU_GENERATE_TIMEOUT_S` | generate_speech   | 600 s CPU-based gen timeout |

`generate_speech` timeouts scale with input text length and cover queue wait plus generation time, ensuring a consistent client experience [tests/test_mcp_timeouts_2040.py:1-88]().

---

## Integration Directory and Setup Registry

VoiceStudio ships with an **Integration Directory** that catalogs supported MCP clients and automation tools. Each entry defines:

- A stable "slug" and category (agents, automation, API clients).
- Client-specific configuration snippets (e.g., `.mcp.json` for Claude, `.cursor/mcp.json` for Cursor, `config.toml` for Codex CLI).
- Blocks of runnable snippets or interactive panels (e.g., N8N workflows).
- Links to documentation.

The integration setup registry (`integration-setup.ts`) manages these and ensures exported snippets reference the correct backend URL and port dynamically [electron/src/renderer/src/features/integrations/integration-setup.test.ts:1-158]().

---

## MCP Shim: stdio JSON-RPC Proxy

For clients limited to stdio-based JSON-RPC MCP transport, the `backend.mcp_shim` component proxies MCP calls over HTTP to `/mcp`. This allows legacy agents to work transparently with the modern backend without native HTTP transport support [docs/mcp.md:40-57]().

---

## Plugin SDK

VoiceStudio's **plugin SDK** is designed to facilitate new MCP tool integrations and extensions in the backend via a pluggable registry system. This modular design encourages external developers to extend MCP capabilities as reusable plugins [backend/services/plugin_sdk.py]().

---

# Summary Diagrams

### MCP Server Components — Bridging Natural Language Requests to Code Entities

```mermaid
graph LR
    NL["Natural Language: 'Speak in Morgan's voice'"]
    MCP["MCP Server (backend/mcp_server.py)"]
    Tool["Tool Handler: generate_speech"]
    ClientBind["Client Voice Binding (_current_client_id)"]
    APICall["_api_post_form → Internal POST /generate"]
    Backend["Backend API (/generate endpoint)"]
    TTS["TTSBackend.generate()"]
    GpuPool["ResilientGpuPool"]
    Audio["WAV audio output"]

    NL --> MCP
    MCP --> Tool
    Tool --> ClientBind
    Tool --> APICall
    APICall --> Backend
    Backend --> TTS
    TTS --> GpuPool
    GpuPool --> Audio
    Audio --> Tool
```

### MCP Integration Ecosystem: Components and Configurations

```mermaid
graph TD
    BackendAPI["FastAPI Backend (port 3900)"]
    MCPMount["MCP Server mounted at /mcp"]
    MCPTools["MCP Tools (generate_speech, clone_voice, transcribe, list_* , check_health)"]
    BindingDB["SQLite DB 'mcp_client_bindings'"]
    Agents["AI Agents (Claude, Cursor, Pipecat)"]
    MCPShim["mcp_shim stdio proxy"]
    ClientConfigs["Integration Directory + Setup Registry"]
    EnvVars["Environment variables (OMNIVOICE_MCP_*)"]

    BackendAPI -->|mount| MCPMount
    MCPMount --> MCPTools
    MCPTools --> BackendAPI
    MCPTools -->|voice bindings| BindingDB
    Agents -->|Streamable HTTP / SSE| MCPMount
    Agents -->|Stdio JSON-RPC| MCPShim
    MCPShim --> MCPMount
    ClientConfigs --> Agents
    EnvVars --> MCPTools
```

---

# References

- **MCP Server Implementation & Transport**: `backend/mcp_server.py` [1-168, 450-745]()
- **MCP Tools**: `backend/mcp_server.py` [8-20, 450-745]()
- **Voice Bindings & APIs**: Frontend `MCPBindingsPanel.jsx` [frontend/src/components/settings/MCPBindingsPanel.jsx:1-24](), `backend/mcp_server.py` [156-169]()
- **Audio I/O and transcoding**: `services/audio_io.py` [1-141]()
- **Timeout handling**: `tests/test_mcp_timeouts_2040.py` [1-89]()
- **Integration directory and setup registry**: Frontend integration setup tests [electron/src/renderer/src/features/integrations/integration-setup.test.ts:1-158]()
- **Stdio MCP shim and proxy**: `docs/mcp.md` [41-57]()
- **Plugin SDK**: `backend/services/plugin_sdk.py` (overview not shown, confirmed presence)

---

This page details the full technical overview of VoiceStudio’s MCP server and agent integration architecture, data flow, and key implementation details for developers and integrators working with VoiceStudio's agent ecosystem.

---

# Page: Telephony & Voice Agents

# Telephony & Voice Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/personas.py](backend/api/routers/personas.py)
- [backend/services/model_lifecycle.py](backend/services/model_lifecycle.py)
- [backend/services/network_share.py](backend/services/network_share.py)
- [backend/services/tailscale.py](backend/services/tailscale.py)
- [backend/services/telephony/agent.py](backend/services/telephony/agent.py)
- [backend/tests/test_personas_api.py](backend/tests/test_personas_api.py)
- [docs/calls.md](docs/calls.md)
- [docs/engines/omnivoice.md](docs/engines/omnivoice.md)
- [docs/integrations/calls.md](docs/integrations/calls.md)
- [docs/sharing.md](docs/sharing.md)
- [electron/src/main/pro-license.test.ts](electron/src/main/pro-license.test.ts)
- [electron/src/main/pro-license.ts](electron/src/main/pro-license.ts)
- [electron/src/renderer/src/features/workflows/workflow-inputs.tsx](electron/src/renderer/src/features/workflows/workflow-inputs.tsx)
- [electron/src/renderer/src/features/workflows/workflow-model.test.ts](electron/src/renderer/src/features/workflows/workflow-model.test.ts)
- [electron/src/renderer/src/features/workflows/workflow-model.ts](electron/src/renderer/src/features/workflows/workflow-model.ts)
- [electron/src/renderer/src/features/workflows/workflow-operations.test.ts](electron/src/renderer/src/features/workflows/workflow-operations.test.ts)
- [electron/src/renderer/src/features/workflows/workflow-operations.ts](electron/src/renderer/src/features/workflows/workflow-operations.ts)
- [electron/src/renderer/src/features/workflows/workflow-run-store.ts](electron/src/renderer/src/features/workflows/workflow-run-store.ts)
- [electron/src/renderer/src/features/workflows/workflow-runner.tsx](electron/src/renderer/src/features/workflows/workflow-runner.tsx)
- [electron/src/renderer/src/features/workflows/workflow-runtime.ts](electron/src/renderer/src/features/workflows/workflow-runtime.ts)
- [electron/src/renderer/src/features/workflows/workflows-page.tsx](electron/src/renderer/src/features/workflows/workflows-page.tsx)
- [electron/tests/workflow-execution-smoke.mjs](electron/tests/workflow-execution-smoke.mjs)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [tests/test_call_agent.py](tests/test_call_agent.py)
- [tests/test_clone_long_reference.py](tests/test_clone_long_reference.py)
- [tests/test_clone_reference_resolution.py](tests/test_clone_reference_resolution.py)
- [tests/test_mm2_lifecycle.py](tests/test_mm2_lifecycle.py)
- [tests/test_network_share.py](tests/test_network_share.py)
- [tests/test_omnivoice_reference_bound.py](tests/test_omnivoice_reference_bound.py)
- [tests/test_packaged_lan_frontend.py](tests/test_packaged_lan_frontend.py)
- [tests/test_reference_asr_offline.py](tests/test_reference_asr_offline.py)
- [tests/test_tailscale_service.py](tests/test_tailscale_service.py)
- [tests/test_truthful_degraded_state.py](tests/test_truthful_degraded_state.py)

</details>



This page covers the backend telephony service implementation within VoiceStudio. It focuses on the inbound call answering logic, the call agent's conversation loop, voice personas, and the integrations and examples related to agentic calls. The core code resides in `backend/services/telephony` and its submodules, leveraging injected LLM, ASR, and TTS components to hold natural, task-driven phone conversations in the user’s voice.

---

## 1. Purpose and Scope

The telephony service enables VoiceStudio to act as an intelligent phone agent capable of:

- Receiving inbound calls via telephony providers (e.g., Twilio).
- Running a conversation loop for dialog turns: capturing caller speech, transcribing it, generating responses with an LLM, and speaking back with TTS.
- Managing voice personas and user profiles to clone and render the user’s voice naturally.
- Integrating tightly with the backend session management and media stream handling.
- Providing deterministic guards and filters for sensitive content.
- Supporting agent customization and escalation.
  
The design abstracts away provider-specific details (like Twilio REST or WebSocket semantics) behind pluggable call agent implementations.

---

## 2. Implementation Overview

### 2.1 Call Agent Loop (`CallAgent` class)

The core actor is the `CallAgent` class defined in `backend/services/telephony/agent.py`. It implements the logic for handling a single call session as a `Responder` that interacts with the media provider session loop.

**Call flow:**

- Incoming μ-law 8 kHz PCM frames from caller → passed to an energy-based voice activity detector: `Endpointer`.
- `Endpointer` emits speech events:
  - `"start"` when speech starts,
  - `"barge"` when caller has spoken enough to barge-in,
  - `("end", pcm_data)` when utterance ends or silence is reached.
- The utterance audio segment is resampled to 16 kHz for ASR (automatic speech recognition).
- The ASR engine transcribes utterance audio to text.
- The transcribed text is fed to a language model (LLM) turn generator that streams back intermediate utterance responses.
- Response text is filtered deterministically for sensitive info (like credit card numbers) using `guard_sensitive`.
- The approved text is converted to speech using TTS, streaming μ-law audio back to the caller.
- The agent supports barge-in: if the caller interrupts while the agent speaks, current TTS turns are cancelled immediately.
- Turns continue until a final disposition is reached (`booked`, `done`, `escalated`, etc.)

**Key attributes:**

- `OUTCOMES` and `ACTIONS` enumerate valid call results and agent behaviors.
- States include `"listening"`, `"thinking"`, and `"speaking"` for turn management.
- Constants like `FRAME_SAMPLES` define audio frame sizes for timing (20 ms frames at 8 kHz).
- Guard phrases like `REFUSAL` and `APOLOGY` are voiced when content filtering is triggered or errors occur.
- LLM failure thresholds cause polite termination after repeated issues.

**Voice Activity Detection (`Endpointer`):**

- Uses frame counts and energy thresholds to trigger start/end of speech.
- Maintains adaptive noise floor estimates for robust detection.
- Emits "barge" events when caller has spoken enough for interruption.

**Sensitive Content Guard:**

- Uses regex and Luhn checksum to detect and block payment card numbers or long digit sequences.
- Replaces guarded outputs with refusal phrases.

---

### 2.2 Dependency Injection and Extensibility

The LLM, ASR, and TTS components are injected through an `AgentDeps` structure, enabling:

- Test fakes and mocks (see `tests/test_call_agent.py`).
- Provider-agnostic media handling and session interactions.
- Replaceability of backend components without changing agent logic.

---

### 2.3 Voice Personas and Cloning

Voice personas are managed elsewhere in the system but referenced in the telephony agent to load user voices for TTS. The agent can:

- Use `OmniVoice` (default TTS engine) for cloning user voices from short reference audio clips.
- Leverage the ASR models to obtain transcripts from reference audio if not supplied.
- Cache and reuse voice clone prompts for efficient run-time synthesis.
  
The cloning mechanisms are described in great detail in the OmniVoice engine docs and implemented in `omnivoice/models/omnivoice.py`.

---

## 3. Data Flow and System Integration

The following diagram maps the natural language and telephony subsystem concepts to code entities in VoiceStudio's backend:

```mermaid
title "Telephony Call Flow and Backend Entity Mapping"

graph TD
  subgraph Natural Language Space
    CallerSpeech["Caller Speech (8 kHz μ-law PCM Frames)"]
    ASRText["ASR Transcript Text"]
    LLMResponse["LLM Response Stream"]
    TTSOutput["TTS Audio (μ-law PCM Frames)"]
  end

  subgraph Telephony Backend - Code Entity Space
    EP["Endpointer\n(class Endpointer)"]
    AGENT["CallAgent\n(class CallAgent)"]
    DEPS["AgentDeps\n(Injected LLM, ASR, TTS)"]
    ASR["ASR Engine\n(e.g. omnivoice.models.omnivoice.OmniVoice)"]
    LLM["LLM Model\n(streaming turn generator)"]
    TTS["TTS Engine\n(e.g. OmniVoice TTS backend)"]
    SESSION["Session Manager\n(services.telephony.session)"]

  end

  CallerSpeech --> EP
  EP -->|Speech Segment| ASR
  ASR --> ASRText
  ASRText --> LLM
  LLM --> LLMResponse
  LLMResponse --> TTS
  TTS --> TTSOutput

  AGENT --> EP
  AGENT --> DEPS
  DEPS --> ASR
  DEPS --> LLM
  DEPS --> TTS
  AGENT --> SESSION

  noteRight[Note: AgentDeps abstracts the dependency injection of LLM, ASR, TTS engines for testability and provider-agnostic usage.]
```

Sources: `backend/services/telephony/agent.py:1-173`(), `tests/test_call_agent.py:1-196`(), `omnivoice/models/omnivoice.py:1-200`()

---

## 4. Key Classes and Functions

### 4.1 `CallAgent` (backend/services/telephony/agent.py)

- Implements incoming call state machine.
- Manages the turn-taking loop between caller speech, ASR, LLM response, and TTS delivery.
- Uses `Endpointer` to detect utterance boundaries.
- Supports barge-in logic to interrupt TTS playback.
- Invokes `guard_sensitive()` to sanitize output text.
- Tracks failures and outcomes for graceful call termination.
- Runs asynchronously inside the telephony session event loop.

### 4.2 `Endpointer` (backend/services/telephony/agent.py)

- Detects voice activity from 8 kHz PCM frames.
- Maintains adaptive noise floor using RMS measures.
- Uses frame count thresholds for speech start/end/barge events.
- Buffers audio frames for utterance assembly to pass to ASR.

### 4.3 `guard_sensitive(sentence: str, brief: str) -> str` (backend/services/telephony/agent.py)

- Inspects sentences for digit sequences resembling secure data.
- Applies Luhn checksum validation to avoid masking common unrelated numbers.
- Replaces detected sensitive numbers with a polite refusal phrase.

---

## 5. Inbound Call Handling and Greetings

Inbound calls are answered by routes such as the Twilio-compatible provider in `api.routers.telephony_twilio`. This provider integrates with the `CallAgent` and session system to:

- Validate incoming requests using Twilio signatures.
- Manage call lifecycle signaling and updates.
- Start the agent conversation loop when the call connects.
- Connect media streams over WebSocket following the provider protocol.

The greeting flow also runs in the same media loop, playing an initial message before handing off control to the `CallAgent`.

---

## 6. Persona and Voice Profile Integration

Voice personas are persisted and managed in the database and through REST APIs (`api.routers.personas`). The telephony call agent queries voice profiles to:

- Clone user voice from reference audio segments.
- Use saved or generated transcripts to condition the cloning.
- Select attributes or instruct prompts for voice style.
- Cache and reuse voice cloning prompts on disk or in memory, improving call startup times.

This supports full identity preservation for user calls and advanced agentic voice capabilities.

---

## 7. Calls Integration and Agentic Examples

- The telephony service is integrated into the broader VoiceStudio backend, sharing database schema, model lifecycle management (`backend/services/model_lifecycle.py`), and settings (`services.settings_store`).
- Tests such as `tests/test_call_agent.py` exercise the inbound call flow with faked LLM, ASR, TTS dependencies and simulate Twilio REST API interactions, verifying behavior without real network calls.
- The call agent logic is designed for extensibility to support outbound calls, multi-turn conversations, and upgrades to add AI agent features like booking or escalation.

---

## 8. System Architecture Diagram (Natural Language Interface to Telephony Services)

```mermaid
title "Natural Language to Telephony & Voice Agent Code Mapping"

graph TD
  NL1["Inbound Phone Call (Caller Voice)"]
  NL2["Speech Activity Detection"]
  NL3["ASR Transcription"]
  NL4["LLM Conversational AI"]
  NL5["TTS Speech Synthesis"]
  NL6["Call Audio Output"]

  subgraph Backend Telephony Service Code
    TS1["class CallAgent\n(backend/services/telephony/agent.py)"]
    TS2["class Endpointer\n(backend/services/telephony/agent.py)"]
    TS3["AgentDeps Structure\n(LLM, ASR, TTS injection)"]
    TS4["ASR Engines\n(e.g. OmniVoice ASR in omnivoice/models/omnivoice.py)"]
    TS5["LLM Streaming Generator\n(custom backend or integrated LLM)"]
    TS6["TTS Engines\n(e.g. OmniVoice TTS backend)"]
    TS7["Telephony Session Manager\n(services.telephony.session)"]
  end

  NL1 --> TS1
  TS1 --> TS2
  TS2 --> TS4
  TS4 --> NL3
  NL3 --> TS5
  TS5 --> NL4
  NL4 --> TS6
  TS6 --> NL5
  TS6 --> TS1
  TS1 --> NL6
  TS1 --> TS7

  noteRight[Voice cloning and persona lookup occur in the TTS Engines with OmniVoice.]
```

Sources: `backend/services/telephony/agent.py:1-173`(), `omnivoice/models/omnivoice.py:1-200`(), `tests/test_call_agent.py:1-196`()

---

## 9. Summary

The telephony & voice agents subsystem in VoiceStudio provides a sophisticated backend service for intelligent phone conversations in cloned voices. It uses finely tuned voice activity detection, integrates ASR and LLM in streaming loops, applies content guards, and streams TTS audio in real time over telephony provider channels. The modular architecture with dependency injection allows extensive testing and provider flexibility. Voice personas and cloning are tightly integrated, enabling personalized user experiences.

This module connects several domains: telephony protocols, real-time speech processing, and AI-driven conversational interfaces, representing a key feature area in VoiceStudio’s backend.

---

# References

- `backend/services/telephony/agent.py:1-173`  
- `tests/test_call_agent.py:1-196`  
- `omnivoice/models/omnivoice.py:1-200`  
- `docs/engines/omnivoice.md:1-122`  
- `tests/test_clone_long_reference.py:1-195`

---

# Page: Remote GPU Workers

# Remote GPU Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/voice_convert.py](backend/api/routers/voice_convert.py)
- [backend/api/routers/workers.py](backend/api/routers/workers.py)
- [backend/migrations/versions/0011_remote_attempt_deadlines.py](backend/migrations/versions/0011_remote_attempt_deadlines.py)
- [backend/worker/agent.py](backend/worker/agent.py)
- [backend/worker/capabilities.py](backend/worker/capabilities.py)
- [backend/worker/capacity.py](backend/worker/capacity.py)
- [backend/worker/deadlines.py](backend/worker/deadlines.py)
- [backend/worker/executor.py](backend/worker/executor.py)
- [backend/worker/inbound/artifacts.py](backend/worker/inbound/artifacts.py)
- [backend/worker/inbound/connector.py](backend/worker/inbound/connector.py)
- [backend/worker/inbound/keys.py](backend/worker/inbound/keys.py)
- [backend/worker/inbound/listener.py](backend/worker/inbound/listener.py)
- [backend/worker/inbound/service.py](backend/worker/inbound/service.py)
- [backend/worker/lifecycle.py](backend/worker/lifecycle.py)
- [backend/worker/pool.py](backend/worker/pool.py)
- [backend/worker/protocol/gen/worker_v1_pb2.py](backend/worker/protocol/gen/worker_v1_pb2.py)
- [backend/worker/protocol/gen/worker_v1_pb2.pyi](backend/worker/protocol/gen/worker_v1_pb2.pyi)
- [backend/worker/protocol/gen/worker_v1_pb2_grpc.py](backend/worker/protocol/gen/worker_v1_pb2_grpc.py)
- [backend/worker/protocol/worker_v1.proto](backend/worker/protocol/worker_v1.proto)
- [backend/worker/registry.py](backend/worker/registry.py)
- [backend/worker/routing.py](backend/worker/routing.py)
- [backend/worker/scheduler.py](backend/worker/scheduler.py)
- [backend/worker/service.py](backend/worker/service.py)
- [backend/worker/task_store.py](backend/worker/task_store.py)
- [backend/worker/tls.py](backend/worker/tls.py)
- [backend/worker/transport/client.py](backend/worker/transport/client.py)
- [backend/worker/transport/codec.py](backend/worker/transport/codec.py)
- [backend/worker/transport/server.py](backend/worker/transport/server.py)
- [docs/engines/omnivoice-subprocess.md](docs/engines/omnivoice-subprocess.md)
- [docs/remote-workers.md](docs/remote-workers.md)
- [electron/src/renderer/src/hooks/use-compute-target.ts](electron/src/renderer/src/hooks/use-compute-target.ts)
- [tests/test_audiobook_remote.py](tests/test_audiobook_remote.py)
- [tests/test_low_vram_advisory.py](tests/test_low_vram_advisory.py)
- [tests/test_worker_agent.py](tests/test_worker_agent.py)
- [tests/test_worker_capability_refresh.py](tests/test_worker_capability_refresh.py)
- [tests/test_worker_client_liveness.py](tests/test_worker_client_liveness.py)
- [tests/test_worker_deadlines.py](tests/test_worker_deadlines.py)
- [tests/test_worker_executor_residency.py](tests/test_worker_executor_residency.py)
- [tests/test_worker_inbound_keys.py](tests/test_worker_inbound_keys.py)
- [tests/test_worker_inbound_transport.py](tests/test_worker_inbound_transport.py)
- [tests/test_worker_inputs.py](tests/test_worker_inputs.py)
- [tests/test_worker_join_api.py](tests/test_worker_join_api.py)
- [tests/test_worker_protocol_contract.py](tests/test_worker_protocol_contract.py)
- [tests/test_worker_remote_migration.py](tests/test_worker_remote_migration.py)
- [tests/test_worker_routing.py](tests/test_worker_routing.py)
- [tests/test_worker_scheduler.py](tests/test_worker_scheduler.py)
- [tests/test_worker_security_boundaries.py](tests/test_worker_security_boundaries.py)
- [tests/test_worker_server_integrity.py](tests/test_worker_server_integrity.py)
- [tests/test_worker_service_api.py](tests/test_worker_service_api.py)
- [tests/test_worker_task_store.py](tests/test_worker_task_store.py)
- [tests/test_worker_transport.py](tests/test_worker_transport.py)
- [tests/test_worker_tts_parity.py](tests/test_worker_tts_parity.py)
- [tests/test_worker_upload_client.py](tests/test_worker_upload_client.py)
- [tests/test_worker_upload_server.py](tests/test_worker_upload_server.py)

</details>



This section covers the architecture and implementation details of the **Remote GPU Workers** subsystem in VoiceStudio (`backend/worker/`). Remote GPU workers enable running computationally expensive tasks on separate GPU-equipped machines, offloading work from the user’s desktop and allowing distributed voice synthesis and related compute jobs via a secure gRPC protocol.

Remote workers communicate with the main application over a resilient and TLS-secured gRPC protocol named `worker_v1`. This subsystem spans the worker client running on GPU hosts, the control-plane gRPC server on the panel, and includes authentication, encryption, scheduling, artifact transport, and task routing.

---

## Overview & Purpose

Remote GPU workers allow VoiceStudio to:
- Offload voice synthesis and related operations to one or more dedicated GPU servers.
- Maintain local-first control plane logic with optional remote execution.
- Ensure secure mutual authentication and encrypted communication.
- Manage worker capacity, scheduling, and result delivery robustly.
- Support inbound (worker listens) and outbound (worker dials) connection modes.
- Coordinate deadlines, progress leases, and error handling comprehensively.

The control plane lives on the desktop app (panel), and GPU workers run a client that registers and stays connected, reporting capabilities and executing assigned tasks.

---

## Worker Protocol & Codec

Communication uses a bidirectional streaming gRPC protocol defined in `backend/worker/protocol/worker_v1.proto`. Both sides exchange **WorkerMessage**s carrying nested fields for registration, task assignment, progress updates, results, heartbeats, and artifact references.

The protocol version is explicitly negotiated and enforced for compatibility. Messages are encoded and decoded transparently by generated protobuf bindings (`worker_v1_pb2` and `worker_v1_pb2_grpc`) and wrapped by custom codec utilities to manage buffer sizes and message boundaries relieving application logic concerns.

### Key Features
- **Certificate Pinning:** The enrollment token used during worker registration includes a fingerprint of the control plane's self-signed TLS certificate. The worker validates this on every connection as the trust root to prevent man-in-the-middle attacks [backend/worker/transport/client.py:1-165]() .
- **Message Framing:** Upper limit on message size is 8 MiB (`MAX_MESSAGE_BYTES`) to avoid head-of-line blocking of heartbeats and ensure responsive liveness checks [backend/worker/transport/client.py:73-76]().

---

## Authentication, Key Management & TLS

### KeyStore & Keypair

- Each worker and panel have cryptographic key pairs for identification and authentication.
- Keys are managed via the `KeyStore` and `WorkerKeypair` abstractions.
- Worker enrollment uses tokens encoding cert fingerprints and ephemeral challenges to establish trust.
- Panel-side inbound connections also employ per-panel API keys hashed and stored securely, never revealing plaintext secrets [backend/worker/inbound/keys.py](), [tests/test_worker_inbound_keys.py]().

### TLS Credentials

- The control plane creates and persists a self-signed certificate.
- Workers use TLS channels trusting exactly the pinned certificate fingerprint.
- Certificate regeneration and recovery handle corrupt or interrupted writes safely, ensuring durable identity [backend/worker/tls.py]().

---

## Transports: Listener & Connector

### WorkerClient (Worker Side)

The client runs on the GPU machine:
- Connects to the control plane with retries and backoff jitter.
- Attests capabilities including installed engines and available VRAM.
- Maintains a bidirectional control stream delivering task status, heartbeats, and results.
- Uploads large payloads (artifacts) separately from control stream, using chunked transfer and resumable uploads.

Resilience and liveness are part of the worker client implementation: heartbeat messages renew progress leases so the server knows the worker is alive and making progress [backend/worker/transport/client.py:1-165]().

### NodeListener & NodeServicer (Panel Side)

The panel runs a gRPC server listening for inbound worker or peer connections:
- Binds to a configurable port and host (default 127.0.0.1:7444).
- Supports **inbound node mode** where remote panels or workers dial in.
- Validates incoming keys and manages session lifecycle transparently.
- Controls attached clients and sessions, handling revocation, disconnection, and retention of artifacts [backend/worker/inbound/listener.py:1-172]().

---

## Registry, Scheduler, Pool & Capacity

- **Registry** manages durable enrollment tokens and worker metadata including capabilities (installed engines, VRAM, operations supported).
- **Scheduler** matches queued tasks to worker capacity and schedules execution with an eye on concurrency and capability compatibility.
- **WorkerPool** holds connected workers, tracking availability and load.
- **Capacity** is clamped based on discovered hardware specs to avoid overload and ensure smooth concurrency [backend/worker/registry.py](), [backend/worker/scheduler.py](), [backend/worker/pool.py]().

Deadline and progress lease policies allow very long-running jobs (minutes to hours) to remain healthily tracked without premature cancellation [backend/worker/deadlines.py](). 

---

## Executor & Artifact Upload

The **Executor** drives the actual task execution on the worker:
- Handles task lifecycle including acceptance, progress reporting, cancellation, and result upload.
- Uploads results as artifacts for large payloads, chunked and verified by digest.
- Supports durable resumption of interrupted artifact uploads.
- Result delivery is decoupled from control stream to ensure heartbeats don't stall.

Artifacts are persisted under a controlled directory tree with disk space quotas to prevent resource exhaustion [backend/worker/executor.py](), [backend/worker/inbound/artifacts.py]().

---

## Routing & Migration

Tasks are routed to the appropriate worker based on their capabilities and load. Migration and failover ensure orphaned or disconnected tasks are retried or rescheduled respecting their deadlines and grace periods [backend/worker/routing.py](), [backend/worker/lifecycle.py]().

---

## voice_convert Integration

The voice conversion capability is integrated with the worker system to allow offloading voice cloning and transformation inference to remote GPU workers [backend/api/routers/voice_convert.py]().

---

## Data Flow Summary Diagram

```mermaid
flowchart TB
    subgraph PanelControlPlane["Panel Control Plane (desktop app)"]
        WorkerRegistry["registry.py: Worker Registry"]
        WorkerPool["pool.py: WorkerPool"]
        Scheduler["scheduler.py: Scheduler"]
        Servicer["transport/server.py: WorkerServicer (gRPC Server)"]
        Executor["executor.py: Executor"]
        ArtifactStore["inbound/artifacts.py: ArtifactStore"]
        
        ClientSessions["Inbound Connections<br/>NodeListener + NodeServicer"]
    end

    subgraph GpuWorker["GPU Worker Machine"]
        WorkerClient["transport/client.py: WorkerClient"]
        ExecutorClient["executor.py: Executor (worker side)"]
        KeyPair["identity.py: WorkerKeypair"]
        TLSCert["tls.py: TLS Credentials"]
        ArtifactTransport["Artifact Transport"]
    end

    PanelControlPlane -- "Accept inbound connection\n(with KeyStore auth and TLS)" --> ClientSessions
    ClientSessions -- "Track sessions\nand capabilities" --> WorkerPool
    WorkerPool -- "Schedule tasks\nbased on capability" --> Scheduler
    Scheduler -- "Assign tasks\nvia gRPC stream" --> Servicer
    Servicer -- "Call executor\nto run task" --> Executor
    Executor -- "Stage outputs\nand upload artifacts" --> ArtifactStore

    WorkerClient -- "Dial control plane\ngRPC with certificate pinning" --> Servicer
    WorkerClient -- "Heartbeat, progress,\ncapabilities" --> Scheduler
    WorkerClient -- "Receive assignments\nand execute" --> ExecutorClient
    ExecutorClient -- "Upload large artifacts\nvia ArtifactTransport" --> ArtifactStore
```

_Sources: backend/worker/transport/client.py (1-165), backend/worker/transport/server.py (1-153), backend/worker/inbound/listener.py (1-172), backend/worker/registry.py, backend/worker/scheduler.py, backend/worker/pool.py, backend/worker/executor.py, backend/worker/inbound/artifacts.py, backend/worker/deadlines.py, backend/api/routers/voice_convert.py_

---

## Code Entity to Feature Mapping Diagram

```mermaid
graph TD
    WorkerClient["WorkerClient\n(backend/worker/transport/client.py)"]
    NodeListener["NodeListener\n(backend/worker/inbound/listener.py)"]
    WorkerServicer["WorkerServicer\n(backend/worker/transport/server.py)"]
    KeyStore["KeyStore\n(backend/worker/inbound/keys.py)"]
    TLS["TLS Management\n(backend/worker/tls.py)"]
    Scheduler["Scheduler\n(backend/worker/scheduler.py)"]
    WorkerPool["WorkerPool\n(backend/worker/pool.py)"]
    Executor["Executor\n(backend/worker/executor.py)"]
    ArtifactStore["ArtifactStore\n(backend/worker/inbound/artifacts.py)"]
    Registry["Registry\n(backend/worker/registry.py)"]

    WorkerClient --> TLS
    WorkerClient --> Scheduler
    WorkerClient --> Executor
    WorkerClient --> ArtifactStore

    NodeListener --> KeyStore
    NodeListener --> WorkerServicer
    NodeListener --> ArtifactStore

    WorkerServicer --> Scheduler
    WorkerServicer --> WorkerPool
    WorkerServicer --> Executor
    WorkerServicer --> Registry

    Scheduler --> WorkerPool
    Executor --> ArtifactStore
```

_Sources: backend/worker/transport/client.py, backend/worker/inbound/listener.py, backend/worker/transport/server.py, backend/worker/inbound/keys.py, backend/worker/tls.py, backend/worker/scheduler.py, backend/worker/pool.py, backend/worker/executor.py, backend/worker/inbound/artifacts.py, backend/worker/registry.py_

---

## Detailed Subsystem Breakdown

### 1. Worker Enrollment & Authentication

- Enrollment tokens encode the control plane TLS certificate fingerprint.
- On first connection, the worker presents the enrollment token; the server verifies it and registers the worker permanently.
- Subsequent sessions prove possession of the generated long-term keys.
- Key revocation support allows disabling workers or control panel connections cleanly [backend/worker/inbound/keys.py](), [backend/worker/inbound/listener.py:131-167]().

### 2. gRPC Control Stream

- Bi-directional streaming RPC: the panel and worker exchange `WorkerMessage` protobuf messages asynchronously.
- Heartbeats every ~20s with active slot and progress data.
- Task assignment messages deliver task metadata and inputs with deadlines and operations.
- Task progress messages include model loading, execution progress, and error reports.
- Result messages may inline small payloads or reference artifacts if payload is large.
- Artifact upload/download is chunked with resumable support to handle intermittent networks [backend/worker/transport/server.py](), [backend/worker/transport/client.py]().

### 3. Scheduler and Capacity Management

- Scheduler enqueues incoming tasks and matches to workers by capabilities and host resource status.
- Capacity clamps and slot reservation prevent worker overload.
- Deadlines and lease duration per task are dynamically calculated, supporting very long inference jobs (audiobook rendering, dubbing).
- Grace periods handle transient worker disconnections gracefully [backend/worker/scheduler.py](), [backend/worker/deadlines.py]().

### 4. Artifact Management

- Artifacts are result audio blobs, model files, or intermediate files staged for tasks.
- Artifact stores ensure data integrity with SHA256 digests; oversized artifacts are rejected.
- Uploaded chunks are buffered as `.part` files before commit.
- Retention policies limit total retained artifact size and evict old orphaned files [backend/worker/inbound/artifacts.py](), [backend/worker/transport/server.py:# artifact size limits]()

---

## Common Operations and APIs

| Operation | Location | Description |
|-|-|-|
| Worker-side connection and execution | `backend/worker/transport/client.py` | Runs on GPU machine to maintain connection, report telemetry, accept and execute tasks |
| Inbound listener and key management | `backend/worker/inbound/listener.py` and `backend/worker/inbound/keys.py` | Listens for worker connections, authenticates keys, manages revocation and session lifecycle |
| gRPC control plane server | `backend/worker/transport/server.py` | Maps gRPC wire messages to scheduler and executor domain calls |
| Task scheduling and routing | `backend/worker/scheduler.py` and `backend/worker/routing.py` | Assigns tasks to workers by capability and load |
| Worker pool and concurrency | `backend/worker/pool.py` | Tracks active workers and concurrency constraints |
| Executor and artifact upload | `backend/worker/executor.py` and `backend/worker/inbound/artifacts.py` | Handles task execution and artifact transfer |
| Deadline policies | `backend/worker/deadlines.py` | Defines time budgets and lease policies for tasks |

---

## References in Unit Tests

Extensive tests in the repository provide integration and behavior coverage:
- `tests/test_worker_inbound_transport.py` demonstrates real inbound listener and panel dialing, covering listener, connector, scheduler, and artifacts.
- `tests/test_worker_transport.py` covers TLS handshake, certificate pinning, and real end-to-end client-server roundtrips.
- `tests/test_worker_inbound_keys.py` ensures key issuance, storage, revocation, and access control.
- `tests/test_worker_upload_server.py` tests artifact upload edge cases and resume correctness.
- `tests/test_worker_capability_refresh.py` tests heartbeat telemetry and capability probing by the worker client.

These tests validate the subsystems working cohesively to deliver robust remote GPU compute in VoiceStudio.

---

# Summary

The Remote GPU Workers subsystem in VoiceStudio provides a secure, reliable, and extensible foundation for distributed voice inference and workload offloading. It features:

- Mutual TLS and certificate pinning for secure connections.
- Durable enrollment and key management with revocation support.
- Asynchronous gRPC streams separating control, heartbeat, and artifact channels.
- Sophisticated scheduler and capacity manager to efficiently utilize worker GPUs.
- Artifact transfer with chunked, resumable uploads and integrity verification.
- Long-running deadline and progress lease policies enabling minutes-to-hours jobs.
- Support for both inbound (node listens) and outbound (worker dials) connection modes.

Together, these building blocks enable VoiceStudio to transparently expand from a local-first desktop app to a powerful distributed voice workstation.

---

Sources:  
- `backend/worker/transport/client.py:1-165`  
- `backend/worker/transport/server.py:1-153`  
- `backend/worker/inbound/listener.py:1-172`  
- `backend/worker/inbound/keys.py`  
- `backend/worker/inbound/artifacts.py`  
- `backend/worker/executor.py`  
- `backend/worker/scheduler.py`  
- `backend/worker/pool.py`  
- `backend/worker/deadlines.py`  
- `backend/worker/registry.py`  
- `backend/worker/routing.py`  
- `backend/api/routers/voice_convert.py`  
- `tests/test_worker_inbound_transport.py`  
- `tests/test_worker_transport.py`  
- `tests/test_worker_inbound_keys.py`  
- `tests/test_worker_upload_server.py`  
- `tests/test_worker_capability_refresh.py`

---

# Page: Network Sharing & LLM Providers

# Network Sharing & LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/personas.py](backend/api/routers/personas.py)
- [backend/core/prefs.py](backend/core/prefs.py)
- [backend/services/llm_providers.py](backend/services/llm_providers.py)
- [backend/services/llm_transport.py](backend/services/llm_transport.py)
- [backend/services/model_lifecycle.py](backend/services/model_lifecycle.py)
- [backend/services/network_share.py](backend/services/network_share.py)
- [backend/services/tailscale.py](backend/services/tailscale.py)
- [backend/services/translation_apis.py](backend/services/translation_apis.py)
- [backend/tests/test_personas_api.py](backend/tests/test_personas_api.py)
- [docs/electron-llm-providers.md](docs/electron-llm-providers.md)
- [docs/sharing.md](docs/sharing.md)
- [tests/test_llm_providers.py](tests/test_llm_providers.py)
- [tests/test_llm_transports.py](tests/test_llm_transports.py)
- [tests/test_lmstudio_model_discovery.py](tests/test_lmstudio_model_discovery.py)
- [tests/test_mm2_lifecycle.py](tests/test_mm2_lifecycle.py)
- [tests/test_network_share.py](tests/test_network_share.py)
- [tests/test_packaged_lan_frontend.py](tests/test_packaged_lan_frontend.py)
- [tests/test_tailscale_service.py](tests/test_tailscale_service.py)
- [tests/test_translation_apis.py](tests/test_translation_apis.py)
- [tests/test_truthful_degraded_state.py](tests/test_truthful_degraded_state.py)
- [tests/test_watermark_sample_rates.py](tests/test_watermark_sample_rates.py)

</details>



This page documents the **network sharing lifecycle and Tailscale integration** for LAN access, usage of share PINs and API keys for access control, outbound HTTP guards for network requests, and the registry of LLM providers integrated into VoiceStudio. It covers provider transports (OpenAI-compatible, native SDK, CLI), skills routing, and external translation APIs (Google, Amazon, DeepL, Microsoft, etc.).



---

## 1. Network Sharing Lifecycle & Tailscale Integration

VoiceStudio supports LAN sharing of the FastAPI backend by running a secondary **uvicorn server bound to `0.0.0.0`** on a dedicated port simultaneously with the main loopback instance. This enables LAN access without restarting or reloading the backend state or models.

- The secondary server shares the **same FastAPI app instance**, so all loaded models and jobs remain active and consistent.
- By default, the main backend listens only on the loopback interface (`127.0.0.1`).
- LAN sharing can be **enabled** (starts the secondary server) and **disabled** (stops the secondary server).
- The share port defaults to backend_port + 1 (typically 3901) but is configurable via the `OMNIVOICE_SHARE_PORT` environment variable.
- LAN IP addresses are dynamically enumerated to allow connection filtering.
- A **six-digit PIN** is generated on enable to secure access.
- Access control uses the PIN or API Key authentication, with explicit guards ensuring remote callers present valid credentials.

Tailscale integration extends this concept by exposing the VOICESTUDIO backend over a secure, private Tailscale VPN, allowing remote access with identity-based authorization. Functions and APIs for Tailscale control are part of the same lifecycle management.

### Key classes and lifecycle logic

- `ShareState` holds the current sharing state:
  - `enabled: bool` – whether sharing is active
  - `share_port: Optional[int]` – the external listening port if enabled
  - `pin: Optional[str]` – the access PIN
  - `lan_addresses: list[str]` – active LAN IP addresses of the host

- `_ShareRuntime` maintains internal runtime state:
  - The `uvicorn.Server` instance for the LAN server
  - An asyncio Task that runs the server loop
  - A lock to serialize enable/disable lifecycle operations
  - MCP allowed hosts and origins (for integration with MCP server)

- The function `enable()` starts the LAN sharing server:
  - Selects an available port starting from `share_port_base()`
  - Generates a new PIN
  - Updates MCP security allowlists to permit connections from LAN addresses
  - Runs the secondary Uvicorn server in an asyncio task
  - Updates state accordingly

- The function `disable()` stops the LAN share server:
  - Sets server shutdown flags
  - Waits for shutdown task completion
  - Removes allowed hosts from MCP security
  - Resets state to disabled

- Helper functions:
  - `backend_port()` – returns the main backend port (from `OMNIVOICE_PORT` or default 3900)
  - `backend_self_url()` – returns the main backend URL for loopback clients (respects `OMNIVOICE_API_URL`)
  - `share_port_base()` – starting port for LAN sharing (from `OMNIVOICE_SHARE_PORT` or `backend_port()+1`)
  - `lan_ipv4_addresses()` – enumerates non-loopback, non-link-local IPv4 addresses on local machine.
  - `_gen_pin()` – generates a random 6-digit numeric PIN for access control.
  - `_set_mcp_lan_hosts()` – manages MCP transport security’s allowed_hosts and allowed_origins lists based on the share state.

### Access Control & PIN Usage

- The share PIN or API key must be supplied as Bearer token in HTTP requests to share-enabled endpoints.
- Requests without valid credentials or not originating from loopback will be rejected.
- When run in server mode, the share PIN is never exposed remotely.
- Clients on LAN must supply the PIN or valid API key to authenticate.

---

### Network Sharing Dataflow Mermaid Diagram

```mermaid
flowchart LR
    subgraph "Main Backend (loopback)"
        A[FastAPI app (port backend_port)]
        M[Loaded Models & Jobs State]
    end

    subgraph "LAN Share Server"
        B[Secondary uvicorn.Server\n(port share_port)]
    end

    subgraph "Network Clients"
        C[LAN Clients\n(e.g. Browser, API users)]
        D[Loopback Clients\n(Local UI, Electron)]
    end

    A --> M
    A -->|Shared app instance| B
    C -->|HTTP(S) requests + PIN or API key| B
    D -->|Local IPC / HTTP| A

    B -.->|MCP Allowed Hosts updated| MCP[FastMCP Transport Security]

    classDef backend fill:#fefefe,stroke:#333,stroke-width:1px
    class A,B,M MCP backend
```

---

### Network Sharing Code Locations

- Core lifecycle management: `backend/services/network_share.py` [backend/services/network_share.py:1-184]()
- LAN IP addresses discovered via `psutil.net_if_addrs()` filtering loopbacks and link-local addresses.
- Share port and backend port read from environment keys:
  - `OMNIVOICE_PORT` (backend port, default 3900)
  - `OMNIVOICE_SHARE_PORT` (base share port, default backend_port + 1)
- `ShareState` manages state; `_ShareRuntime` holds server and asyncio task handles.
- MCP security list management integrated into sharing lifecycle for allowed_hosts and allowed_origins.

---

## 2. Outbound_HTTP Guards

Though not extensively detailed in the provided sources, outbound HTTP requests to LLM providers and translation APIs are carefully guarded:

- API keys (`OMNIVOICE_API_KEY`, provider keys) are only sent over HTTPS or loopback transports.
- The backend services, such as those in `llm_transport.py`, enforce checks that remote endpoints are HTTPS.
- Loosely, requests do not expose credentials over unsecured HTTP or non-loopback connections.
- Redirects that leak credentials are prevented on providers like Anthropic.
- Public environment variables govern the bindings and access credentials, with priority given to environment overrides for security.

---

## 3. LLM Provider Registry

VoiceStudio integrates multiple Large Language Model (LLM) providers via a unified registry that supports several transports:

- **OpenAI-compatible SDK**: the canonical standard for most cloud providers (OpenAI, OpenRouter, Mistral, Cohere, etc.). Uses typical OpenAI REST-ish API.
- **Native LiteLLM SDK**: specialized for providers like Anthropic, Amazon Bedrock, and Google Vertex AI using their official SDKs via LiteLLM library.
- **Installed CLI Backends**: local desktop CLI agents like Claude Code, Codex, Pi, OpenCode, managed externally but callable via IPC bridge.
- **Local Offline Providers**: Ollama, LM Studio hosting local models accessible without keys (local sentinel key used).
- **Cloudflare Workers AI** with special cases for account-scoped URLs and keys.

### Provider Resolution Precedence

When VoiceStudio resolves which provider to use and what credentials:

1. Environment variables win (`OPENAI_API_KEY`, `OLLAMA_API_KEY`, etc.)
2. Encrypted settings store overrides from user UI input (keys stored encrypted via `settings_store.get_secret`)
3. Built-in defaults in the registry

Local providers marked with `local=True` need no keys and keep the local-first, offline mode fully isolated unless remote access is enabled by the user.

### Provider Definition

Providers are defined as dataclass instances with the following key attributes:

- `id` – unique id string
- `display_name` – friendly name shown in UI
- `default_base_url` – default HTTP(S) endpoint for API
- `default_model` – default model name or ID
- `key_envs` – tuple of environment variable names for the API key, first set wins
- `base_url_env` – optional environment override for URL
- `model_env` – optional environment override for model selection
- `local` – whether provider is local-only (no key needed)
- `key_optional` – allows key to be omitted if base_url is set (used in custom hosts)
- `model_is_placeholder` – some providers have dynamic models loaded by user, so default model is placeholder
- `needs_account` and `account_env` – for providers like Cloudflare needing account id in URL
- `signup_url` and `notes` – UI hints for user to get API keys or usage notes
- `transport` – transport type, e.g. "openai", "cli", "sdk"
- `sdk_provider` – prefix used by native SDK clients

The registry includes providers such as:

- OpenAI
- OpenRouter
- OrcaRouter
- Cheaper Inference
- Groq
- Cerebras
- Google AI (Gemini via OpenAI-compatible)
- Mistral
- Cohere
- NVIDIA NIM
- GitHub Models
- Cloudflare Workers AI
- Ollama (local)
- LM Studio (local)
- Custom (user-defined host and model)

---

### Transport and SDK Handling

- The `create_client(provider)` factory instantiates an LLM client according to the provider transport type.
- For `"openai"` transport, it wraps OpenAI's Python SDK with resolved API Key and Base URL.
- For `"cli"` transport, it invokes local CLI runner via the backend's loopback bridge.
- For `"sdk"`, it calls LiteLLM completion directly after setting environment flags disabling telemetry.
- Requests use a shared HTTP client that disables cookies and validates URLs to ensure encryption and proxy safety.

---

### LLM Provider Registry Data Flow Diagram

```mermaid
flowchart LR
    UI[User selects provider & enters key in UI]
    SettingsStore[(Encrypted settings_store)]
    EnvVars[(Environment Variables)]

    subgraph Registry Logic
      direction TB
      Registry["llm_providers.py\n- Providers dataclass\n- Resolution precedence\n- resolve_api_key()\n- resolve_base_url()\n- resolve_model()"]
      Transport["llm_transport.py\n- create_client(provider)\n- sdk_completion()\n- _check_sdk_request()"]
      CLIAdapter["llm_cli.py\n- CLI process runner (e.g. Claude, Codex)"]
    end

    EnvVars -->|Highest precedence| Registry
    SettingsStore -->|Encrypted overrides| Registry
    UI --> Registry

    Registry --> Transport
    Registry --> CLIAdapter

    Transport --> OpenAI_SDK[OpenAI-compatible SDK]
    CLIAdapter --> CLI_apps[Local CLIs (Claude, Codex, Pi)]

    subgraph External APIs
      OpenAICluster["OpenAI, OpenRouter, Mistral, Cohere,\nGoogle AI, Cloudflare, Custom"]
      LocalServer["Local Ollama\nLM Studio"]
    end

    OpenAI_SDK --> OpenAICluster
    CLI_apps --> LocalServer

    classDef code fill:#fefefe,stroke:#222;
    class Registry,Transport,CLIAdapter code;
```

---

## 4. LLM Skills & Translation APIs Integration

VoiceStudio applies LLM providers not only for completion tasks like dictation cleanup or conversational agents but also drives **translation workflows** for dubbing.

- Several translation services (Google Cloud Translation, Amazon Translate, DeepL, Microsoft Translator, MyMemory) are integrated.
- Credentials (API keys, regions) for translation APIs are saved encrypted and managed by the settings system.
- Translation services are selected and configured by the user, with failure conditions (bad or missing keys) gracefully handled.
- Amazon Translate integration uses the standard AWS credential provider chain and boto3 client management.
- Translation API calls perform bounded connection/read timeouts, require HTTPS, and avoid unsafe redirects or credential leaks.
- Both paid and free tiers are supported, e.g., DeepL Free keys end with `:fx` and route to the free APIs.

---

## 5. Share PIN and API Key Access Control

- LAN sharing uses a **randomly generated 6-digit share PIN** to guard access.
- The PIN is generated at sharing enable time (`_gen_pin()`), stored in `ShareState`.
- Clients connecting remotely over LAN must include the PIN as part of the authorized header (`Authorization: Bearer <pin>`).
- API key authentication (via `OMNIVOICE_API_KEY`) is also recognized and subject to HTTPS enforcement.
- The backend middleware implements strict checking of incoming requests to allow only:
  - Loopback clients (no authentication required)
  - LAN clients with valid PIN or API key
- In server mode, the PIN is hidden from remote clients and only accessible locally.
- The MCP (Multi-Channel Proxy) integration dynamically updates allowed hosts and origins according to IP enumeration while sharing is active.

---

## Summary Table: Key Network Sharing and LLM Providers Components

| Subsystem / Feature           | Description                                                                                              | Key Files/Functions                                  |
|------------------------------|----------------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| Network Share Lifecycle       | Starts/stops secondary uvicorn server for LAN sharing, manages share PIN, updates MCP host allowlists    | `backend/services/network_share.py`, `enable()`, `disable()` |
| Port Configuration            | Environment variables `OMNIVOICE_PORT`, `OMNIVOICE_SHARE_PORT` govern backend and LAN ports               | `network_share.backend_port()`, `share_port_base()` |
| LAN IP Address Discovery      | Enumerates non-loopback, non-link local IPv4 addresses from system interfaces                             | `network_share.lan_ipv4_addresses()`                |
| PIN Generation & Access       | Generates a 6-digit numeric PIN used in bearer tokens for LAN access control                             | `network_share._gen_pin()`                           |
| MCP Allowed Hosts Management  | Restricts DNS-rebinding attacks by dynamically adding/removing allowed hosts and origins                 | `network_share._set_mcp_lan_hosts()`                 |
| LLM Provider Registry         | Central registry of LLM providers supporting multiple transports and resolution policies                 | `backend/services/llm_providers.py`                  |
| LLM Provider Dataclass        | Provider info: id, key env vars, URLs, model defaults, transport type, local or cloud, notes             | `Provider` class in `llm_providers.py`              |
| LLM Transport Adapters        | Factory functions creating API/SDK/CLI clients for provider communication                                | `backend/services/llm_transport.py:create_client()` |
| Translation API Integrations  | Multi-provider translation support: Google, Amazon, DeepL, Microsoft, MyMemory, including credentials storage | `backend/services/translation_apis.py` (partial)   |
| Outbound HTTP Guards          | Enforce HTTPS and loopback-only policy for requests with sensitive credentials                           | `llm_transport.py:_check_sdk_request()`             |

---

## References and Source Files

- `backend/services/network_share.py:1-184`
- `backend/services/llm_providers.py:1-134`
- `backend/services/llm_transport.py:1-122`
- `docs/electron-llm-providers.md:1-107`
- `tests/test_llm_providers.py:1-157`
- `tests/test_network_share.py:1-184`
- `tests/test_translation_apis.py:1-136`

---

This page provides the comprehensive technical foundation for VoiceStudio's LAN sharing mechanics, key-based access controls, and the extensible LLM provider ecosystem that enables flexible usage of local and cloud LLMs, CLI agents, and translation services via a common registry and transport interface.

---

# Page: Infrastructure, CI/CD & Release

# Infrastructure, CI/CD & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-omnivoice-tts.yml](.github/workflows/build-omnivoice-tts.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [backend/engines/omnivoice_gguf/README.md](backend/engines/omnivoice_gguf/README.md)
- [backend/engines/omnivoice_gguf/__init__.py](backend/engines/omnivoice_gguf/__init__.py)
- [backend/engines/omnivoice_gguf/hardware_probe.py](backend/engines/omnivoice_gguf/hardware_probe.py)
- [backend/engines/omnivoice_gguf/quant_map.json](backend/engines/omnivoice_gguf/quant_map.json)
- [bin/README.md](bin/README.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/adr/SPIKE-01-gguf-research.md](docs/adr/SPIKE-01-gguf-research.md)
- [docs/adr/SPIKE-01-gguf.md](docs/adr/SPIKE-01-gguf.md)
- [docs/engines/omnivoice-gguf.md](docs/engines/omnivoice-gguf.md)
- [docs/install/script.md](docs/install/script.md)
- [electron/electron-builder.config.mjs](electron/electron-builder.config.mjs)
- [electron/tests/powershell-installer.ps1](electron/tests/powershell-installer.ps1)
- [scripts/build-omnivoice-tts.sh](scripts/build-omnivoice-tts.sh)
- [scripts/check_electron_release_assets.py](scripts/check_electron_release_assets.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/prepare_electron_release.py](scripts/prepare_electron_release.py)
- [tests/test_electron_rehearsal_runtime.py](tests/test_electron_rehearsal_runtime.py)
- [tests/test_electron_release_assets.py](tests/test_electron_release_assets.py)
- [tests/test_electron_transition.py](tests/test_electron_transition.py)
- [tests/test_gguf_source_build_runtime_1348.py](tests/test_gguf_source_build_runtime_1348.py)

</details>



This section provides a technical overview of the VoiceStudio build, test, and release infrastructure. The system is designed to maintain high quality across multiple desktop platforms (macOS ARM/Intel, Windows, Linux) and headless Docker environments while ensuring a reliable and smooth "first-run that actually works" experience [CLAUDE.md:8-10]().

---

## System Overview

The VoiceStudio infrastructure connects source code to user-ready artifacts through a structured multi-stage pipeline:

- **Backend Freezing:** The Python backend is packaged using PyInstaller into a standalone executable [backend.spec:1-7]().
- **Frontend:** Bundled into an Electron desktop shell with React renderer and Rust native helpers, coordinated through `electron-builder` [electron/electron-builder.config.mjs:1-139]().
- **Release Channels:** Stable releases are tagged and published as multi-platform installers, while preview builds track the `main` branch.
- **Docker Images:** Headless deployment images are provided supporting CPU, NVIDIA CUDA, and AMD ROCm hardware profiles, optimized via multi-stage Docker builds [deploy/Dockerfile]().

### Infrastructure Entity Map

This diagram bridges high-level infrastructure components and their respective code entities, enabling easy lookup for developers:

```mermaid
graph TD
    subgraph "CI & Quality"
        CI_WORKFLOW[".github/workflows/ci.yml"]
        PYTEST["pytest tests/"]
        VITEST["bun run test (frontend)"]
        ELECTRON_SMOKE["electron/tests/packaged-smoke.mjs"]
    end

    subgraph "Release & Packaging"
        ELECTRON_RELEASE[".github/workflows/electron-release.yml"]
        PYINSTALLER["backend.spec"]
        ELECTRON_BUILDER_CONFIG["electron/electron-builder.config.mjs"]
        INSTALL_SCRIPTS["scripts/install.sh / install.ps1"]
    end

    subgraph "Docker Deployment"
        DOCKER_RELEASE[".github/workflows/docker.yml"]
        DOCKERFILE["deploy/Dockerfile"]
        DOCKER_COMPOSE["deploy/docker-compose.yml"]
    end

    CI_WORKFLOW --> PYTEST
    CI_WORKFLOW --> VITEST
    CI_WORKFLOW --> ELECTRON_SMOKE

    ELECTRON_RELEASE --> PYINSTALLER
    ELECTRON_RELEASE --> ELECTRON_BUILDER_CONFIG
    ELECTRON_RELEASE --> INSTALL_SCRIPTS

    DOCKER_RELEASE --> DOCKERFILE
    DOCKER_RELEASE --> DOCKER_COMPOSE
```

**Sources:**  
[.github/workflows/ci.yml:1-162](), [.github/workflows/electron-release.yml:1-157](), [backend.spec:1-7](), [electron/electron-builder.config.mjs:1-139](), [scripts/install.ps1:1-115](), [deploy/Dockerfile](), [.github/workflows/docker.yml]() 

---

## CI Pipeline & Testing Overview

Every Pull Request to `main` is gated by an extensive Continuous Integration (CI) pipeline defined in `.github/workflows/ci.yml`. It covers backend API, frontend unit and smoke tests, and power shell installer validation. Key highlights:

- **Backend Testing:**  
  Uses `pytest` with dependencies installed via `uv` package manager. The environment variable `HF_HUB_OFFLINE=1` prevents silent model downloads during test runs, ensuring hermetic execution [`.github/workflows/ci.yml`:72-125]().

- **Frontend Testing:**  
  Uses `bun` and `Vitest` to run unit tests on React and frontend modules. Smoke tests launch the Electron packaged app to verify that the production build mounts in the DOM and displays the expected elements, catching regressions like "blank screens" early [`.github/workflows/ci.yml`:142-165]().

- **Shell Installer Tests:**  
  PowerShell scripts (`electron/tests/powershell-installer.ps1`) mock download and build flows to verify Windows installer integrity without launching actual setups [electron/tests/powershell-installer.ps1:1-123]().

- **Drift & Security Checks:**  
  Automated `docs-drift` tests reconcile installation docs (`scripts/install.sh`) with actual scripts and binaries to prevent user-facing drift. Gitleaks and CLA checks enforce contributor compliance [`.github/workflows/ci.yml`:36-60]().

For full technical details, see the child page [CI Pipeline & Testing Strategy](#11.1).

**Sources:**  
[.github/workflows/ci.yml:36-165](), [electron/tests/powershell-installer.ps1:1-123]()  

---

## Desktop Release Pipeline Summary

The release pipeline is orchestrated through `.github/workflows/electron-release.yml` and produces multi-platform installers for macOS (arm64 and x64), Windows (x64 and arm64 experimental), and Linux x64.

- **Versioning Single Source of Truth (SSOT):**  
  The root `package.json` defines the app version which electron-builder consumes. Backend version mirrors and metadata keep all components aligned. Manual version bumps are gatekept to prevent drift [docs/RELEASING.md:30-44]().

- **Build Steps:**  
  Electron shell and native helpers are compiled with pinned rust toolchain targets matching their platforms; `bun` builds frontend assets; native dependencies for Linux are installed on runners [`.github/workflows/electron-build.yml:1-148`](), [electron/electron-builder.config.mjs:1-139]().

- **Signing and Notarization:**  
  macOS and Windows installers are signed using stored credentials (certificate links and passwords in GitHub secrets). macOS builds are notarized and stapled before upload. A strict gate verifies that only the repo owner can opt-out of signing [docs/RELEASING.md:6-28](), [.github/workflows/electron-release.yml:40-150]().

- **Release Validation:**  
  After uploading, a Python script (`scripts/check_electron_release_assets.py`) validates that all platform-specific manifests and installers are present, correctly sized, and properly signed to avoid broken update channels [scripts/check_electron_release_assets.py:1-148]().

- **Packaging:**  
  The PyInstaller frozen Python backend is included as a resource. The Linux AppImage uses a custom `AppRun` script that detects host WebKitGTK versions and applies compatibility fixups [frontend/src-tauri/appimage/AppRun:4-16]().

- **Installers and Uninstallers:**  
  Official install scripts (`scripts/install.sh` for Unix, `install.ps1` for Windows) manage installations, including fallbacks on ARM64 Windows devices and preserve user data on uninstall [scripts/install.ps1:1-115](), [docs/install/script.md:1-137]().

For detailed technicalities, see [Desktop Release Pipeline](#11.2).

**Sources:**  
[.github/workflows/electron-release.yml:1-157](), [.github/workflows/electron-build.yml:1-147](), [docs/RELEASING.md:1-132](), [scripts/check_electron_release_assets.py:1-148](), [scripts/install.ps1:1-115]()

---

## Docker & Headless Deployment

VoiceStudio offers official Docker images optimized for different compute hardware supporting CPU-only, NVIDIA CUDA GPUs, and AMD ROCm GPUs:

- **Multi-Stage Dockerfile:**  
  The `deploy/Dockerfile` builds frontend assets and backend dependencies separately to produce minimal runtime images. This improves caching and reduces image size [deploy/Dockerfile]().

- **Profiles & Variants:**  
  Docker Compose files define profiles for GPU types (`cpu`, `gpu`, and `rocm`) to facilitate selective deployment and environment setup [deploy/docker-compose.yml]().

- **Torch Version Pinning:**  
  The images pin PyTorch and related dependencies to specific compatible versions for stability across GPU architectures [docs/install/docker.md:143-146]().

- **Server Mode:**  
  When running in server mode (`OMNIVOICE_SERVER_MODE=1`), security gate checks are relaxed to allow UI access from other machines on the network, which is often necessary inside Docker containers [docs/install/docker.md:143-146]().

- **Publishing:**  
  Docker images are published to GitHub Container Registry (GHCR) and mirrored on Docker Hub with tags matching application versions and hardware variants [.github/workflows/docker.yml]().

For a full description, see [Docker & Headless Deployment](#11.3).

**Sources:**  
[deploy/Dockerfile](), [deploy/docker-compose.yml](), [.github/workflows/docker.yml](), [docs/install/docker.md:143-146]()

---

## Scripts, Tools & Analytics

VoiceStudio's `scripts/` directory contains tooling to support automation, release preparation, and developer productivity:

- **Setup & Build Scripts:**  
  Scripts like `setup.py`, `dev-backend.mjs`, and `build-omnivoice-tts.sh` provide local development environment provisioning, native runtime building, and model compilation automation.

- **Release Prep:**  
  Automation scripts verify changelog style, contributor license agreements, and generate prepared release notes [scripts/prepare_electron_release.py]().

- **Agents & Skills:**  
  Custom agent scripts in `.claude` and `.agents` extend the interaction model with additional capabilities.

- **Bundled Binaries:**  
  The `bin/` directory includes prebuilt runtime binaries including the OmniVoice GGUF binary built separately by dedicated workflows.

- **Logging Utilities and Analytics:**  
  Logging_utils help maintain consistent runtime logging; opt-in PostHog analytics track lifecycle events in a privacy-conscious manner [docs/RELEASING.md:18-21]().

For more, see the detailed Scripts, Tooling & Analytics page [Scripts, Tooling & Analytics](#11.4).

---

## Hardware Compatibility Gating

Hardware capability detection is centralized in the module responsible for probing GPU and CPU features, which informs routing and model loading decisions:

```mermaid
graph LR
    subgraph "Hardware Detection"
        DEVICE_PROBE["backend/core/device_caps.py"]
        CUDA_CHECK["cuda_build_covers()"]
        ROCM_OVERRIDES["ROCM_GFX_OVERRIDES"]
    end

    subgraph "Engine Routing & Loading"
        ENGINE_ROUTER["backend/core/engine_routing.py"]
        MODEL_MANAGER["backend/services/model_manager.py"]
    end

    DEVICE_PROBE -->|Host capabilities| ENGINE_ROUTER
    DEVICE_PROBE -->|Compute Capability / VRAM| MODEL_MANAGER
    CUDA_CHECK --> DEVICE_PROBE
    ROCM_OVERRIDES --> DEVICE_PROBE
```

This ensures that the GPU is only utilized if it is supported by the installed version of PyTorch and hardware capabilities match, preventing kernel launch failures and runtime crashes [backend/core/device_caps.py:118-135](), [backend/core/device_caps.py:57-79]().

---

# Summary

VoiceStudio’s build, test, and release infrastructure is designed for platform consistency, strict gating, and deployment flexibility. It spans:

- Thorough CI for code quality and cross-platform correctness.
- Multi-platform Electron desktop packaging with signing and notarization.
- Dedicated Docker builds for headless environments supporting complex hardware variants.
- Installer scripting supporting automated installs and uninstalls on Windows, macOS, and Linux.
- Automated release validation to ensure seamless updater experience.
- Hardware-aware backend routing for robust performance.

For detailed technical guidance, see the linked child pages:

- [CI Pipeline & Testing Strategy](#11.1)  
- [Desktop Release Pipeline](#11.2)  
- [Docker & Headless Deployment](#11.3)  
- [Scripts, Tooling & Analytics](#11.4)  

**Sources:**  
[.github/workflows/ci.yml:1-162](), [.github/workflows/electron-release.yml:1-157](), [.github/workflows/electron-build.yml:1-147](), [docs/RELEASING.md:1-132](), [scripts/install.ps1:1-115](), [electron/electron-builder.config.mjs:1-139](), [scripts/check_electron_release_assets.py:1-148](), [deploy/Dockerfile](), [.github/workflows/docker.yml](), [electron/tests/powershell-installer.ps1:1-123](), [backend/core/device_caps.py:1-135]()

---

# Page: CI Pipeline & Testing Strategy

# CI Pipeline & Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/workflows/build-omnivoice-tts.yml](.github/workflows/build-omnivoice-tts.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [backend/core/analytics.py](backend/core/analytics.py)
- [backend/engines/omnivoice_gguf/README.md](backend/engines/omnivoice_gguf/README.md)
- [backend/engines/omnivoice_gguf/__init__.py](backend/engines/omnivoice_gguf/__init__.py)
- [backend/engines/omnivoice_gguf/hardware_probe.py](backend/engines/omnivoice_gguf/hardware_probe.py)
- [backend/engines/omnivoice_gguf/quant_map.json](backend/engines/omnivoice_gguf/quant_map.json)
- [backend/tests/test_asr_deep_import_fallback.py](backend/tests/test_asr_deep_import_fallback.py)
- [bin/README.md](bin/README.md)
- [docs/adr/SPIKE-01-gguf-research.md](docs/adr/SPIKE-01-gguf-research.md)
- [docs/adr/SPIKE-01-gguf.md](docs/adr/SPIKE-01-gguf.md)
- [docs/engines/omnivoice-gguf.md](docs/engines/omnivoice-gguf.md)
- [docs/feature-catalog.md](docs/feature-catalog.md)
- [docs/specs/2026-05-29-v0.3.0-stabilization-sweep.md](docs/specs/2026-05-29-v0.3.0-stabilization-sweep.md)
- [electron/src/renderer/src/components/video-player.tsx](electron/src/renderer/src/components/video-player.tsx)
- [electron/src/renderer/src/components/workspace-sidebar.test.tsx](electron/src/renderer/src/components/workspace-sidebar.test.tsx)
- [electron/src/renderer/src/components/workspace-sidebar.tsx](electron/src/renderer/src/components/workspace-sidebar.tsx)
- [electron/src/renderer/src/features/longform/generate-blocker.test.ts](electron/src/renderer/src/features/longform/generate-blocker.test.ts)
- [electron/src/renderer/src/features/longform/generate-blocker.ts](electron/src/renderer/src/features/longform/generate-blocker.ts)
- [electron/src/renderer/src/features/longform/generate-panel.test.tsx](electron/src/renderer/src/features/longform/generate-panel.test.tsx)
- [electron/src/renderer/src/features/longform/generate-panel.tsx](electron/src/renderer/src/features/longform/generate-panel.tsx)
- [electron/tests/dub-smoke.mjs](electron/tests/dub-smoke.mjs)
- [electron/tests/live-route-health.mjs](electron/tests/live-route-health.mjs)
- [electron/tests/route-layout-smoke.mjs](electron/tests/route-layout-smoke.mjs)
- [electron/tests/secondary-sidebar-smoke.mjs](electron/tests/secondary-sidebar-smoke.mjs)
- [greptile.json](greptile.json)
- [scripts/build-omnivoice-tts.sh](scripts/build-omnivoice-tts.sh)
- [scripts/check-docs-drift.py](scripts/check-docs-drift.py)
- [tests/scripts/test_check_docs_drift.py](tests/scripts/test_check_docs_drift.py)
- [tests/test_analytics_lifecycle.py](tests/test_analytics_lifecycle.py)
- [tests/test_analytics_optin.py](tests/test_analytics_optin.py)
- [tests/test_changelog_style.py](tests/test_changelog_style.py)
- [tests/test_dub_batch_engine_selection.py](tests/test_dub_batch_engine_selection.py)
- [tests/test_dub_duration_plan_api.py](tests/test_dub_duration_plan_api.py)
- [tests/test_dub_multispeaker_voice_486.py](tests/test_dub_multispeaker_voice_486.py)
- [tests/test_gguf_source_build_runtime_1348.py](tests/test_gguf_source_build_runtime_1348.py)
- [tests/test_gitleaks_allowlist.py](tests/test_gitleaks_allowlist.py)
- [tests/test_smart_fit_generate.py](tests/test_smart_fit_generate.py)
- [tests/test_task_stream_failure.py](tests/test_task_stream_failure.py)

</details>



This section describes the Continuous Integration (CI) workflows and testing strategies in VoiceStudio. It covers the main CI workflow (`ci.yml`) and its sibling routines, the organization of tests in multiple directories to isolate layers, specialized fixtures supporting test hermeticity, ratchet-style documentation and API route checks, Electron smoke tests, secret scanning and CLA automation.

---

## CI Pipeline Overview (`.github/workflows/ci.yml`)

The core CI workflow is defined in `.github/workflows/ci.yml`, which runs on every pull request and push to the `main` branch, as well as manually via workflow dispatch [.github/workflows/ci.yml:6-11](). It executes validation steps on the backend code, frontend code, shell scripts, documentation, and the Electron renderer.

### CI Job Breakdown

| Job Name | Purpose | Environment | Description |
|---|---|---|---|
| **installer** | Shell installers and PowerShell script static checks | ubuntu-24.04 | Validates Bash and PowerShell scripts related to Electron installers without running full builds [.github/workflows/ci.yml:21-55]() |
| **test** | Backend + frontend tests and linting | ubuntu-22.04 | Runs Python backend unit tests (isolated and full), installs frontend dependencies, runs Vitest for frontend, typechecks Electron code, and performs Electron smoke tests [.github/workflows/ci.yml:48-162]() |

### Key Features

- Python dependencies are installed using `uv` with caching for speed [.github/workflows/ci.yml:65-72]().
- Frontend dependencies are installed with `bun` and cached to accelerate repeat runs [.github/workflows/ci.yml:126-141]().
- System dependencies like `ffmpeg` are installed and cached to speed up environment setup [.github/workflows/ci.yml:85-91]().
- Backend tests use `pytest` with `HF_HUB_OFFLINE=1` to prevent unexpected downloads during tests [.github/workflows/ci.yml:112-116]().
- Frontend tests include `bun run test:frontend` which runs `Vitest`-based React unit tests [.github/workflows/ci.yml:143-146]().
- Electron renderer is typechecked, tested, and validated for production contract correctness [.github/workflows/ci.yml:147-152]().
- Playwright-based smoke tests run a minimal Electron production bundle to verify the UI mounts correctly in headless Chromium [.github/workflows/ci.yml:153-162]().

> Note: The CI avoids the heavy multi-platform packaging steps reserved for release pipelines, focusing on fast gating tests.

---

## Test Directory Layout

To maintain clear separation and performance, VoiceStudio organizes test code in distinct directories:

| Directory | Purpose |
|---|---|
| `tests/` | Full functional and integration tests exercising the entire backend and some frontend components, often booting the full FastAPI app [.github/workflows/ci.yml:113-115]() |
| `backend/tests/` | Backend router-specific tests mounting minimal FastAPI apps for isolated testing with hermetic temporary data dirs [.github/workflows/ci.yml:121-125]() |
| `tests/probe/` | Contains hardware and system capability probes like CUDA checks, isolated from main tests. |
| `tests/evals/` | Evaluation suites, including scoring and benchmarking (not detailed here). |
| `tests/frontend/` | Node-based unit tests for shared renderer modules with Vitest and node:test. |

This layout enables layered testing strategies from isolated unit tests to full integration, improving CI speed and clarity.

---

## Conftest Fixtures and Test Isolation

VoiceStudio uses `pytest` fixtures in `conftest.py` files to enforce test hermeticity, avoiding side effects that can cause flaky or polluted runs.

### Data Directory Isolation

Both [`tests/conftest.py`](tests/conftest.py:10-40) and [`backend/tests/conftest.py`](backend/tests/conftest.py:35-40) pre-set the environment variable `OMNIVOICE_DATA_DIR` to a temporary path **before** importing any app modules. This prevents tests from reading or writing to the user’s real prefs or database files, guarding personal data and ensuring clean state.

### Torch Default Dtype Guard

A key flake source was leaking `torch`'s default dtype setting (e.g., float16) across tests. The fixture `_torch_default_dtype_guard` defined in [`tests/conftest.py`](tests/conftest.py:70-160) tracks any `torch.set_default_dtype` calls with stack traces, resetting dtype to `float32` after each test, preventing subtle errors.

### Model Manager Shutdown Reset

Backend tests sometimes crashed due to leftover shutdown state. Fixture `_clean_model_manager_shutdown_state` in [`backend/tests/conftest.py`](backend/tests/conftest.py:115-151) resets the global shutdown event `_shutting_down` in `model_manager` between tests, avoiding `cannot schedule new futures after shutdown` errors.

---

## API Structure & Documentation Drift Checks

VoiceStudio employs a specialized documentation drift checker implemented in `scripts/check-docs-drift.py`. It verifies consistency between:

- The canonical `docs/features.yaml` inventory of features and engines
- The README and linked catalogs (e.g., `docs/catalog.md`)
- The actual FastAPI backend route registries (`_REGISTRY` dictionaries found in `backend/services/tts_backend.py` and similar)
- Required docs files presence

The tool reads source code without importing backend modules (to avoid heavy dependencies) and extracts the registry keys via pattern matching [.github/workflows/ci.yml:78-82]().

If inconsistencies ("drift") are found, a Markdown report is generated and surfaced as a rolling issue in GitHub.

---

## Electron Renderer Smoke Tests

Ensuring Electron UI stability in production builds is critical.

- The CI builds a production renderer bundle using `bun run check:electron` [.github/workflows/ci.yml:147-153]().

- The job `Electron renderer workflow smokes` installs Playwright chromium and launches a headless browser to open the app.

- It runs a scripted user interaction and uses DOM queries to assert the main `#root` element mounts and renders content, catching blank-screen regressions [.github/workflows/ci.yml:156-162]().

- This smoke test is essential due to past issues with minified builds breaking the UI.

A TypeScript Playwright test (`electron/tests/dub-smoke.mjs`) simulates various UI scenarios for video dubbing workflows to catch integration-level UI bugs.

---

## Security Scanning & Secret Controls

VoiceStudio’s security CI is configured in `.github/workflows/security.yml` (referenced but not detailed here). It includes:

- **Gitleaks** secret scanning configured with `.gitleaks.toml` to block accidental credential commits. The allowlist is carefully scoped to immutable or public tokens (e.g., PostHog public project token) and enforced by `[tests/test_gitleaks_allowlist.py]` which checks exact allowlist values [.gitleaks.toml:1-32](), [tests/test_gitleaks_allowlist.py:1-47]().

- **CodeQL** static analysis for Python and JS/TS.

- **Bandit** security linting for Python with Medium+ severity reports.

- **pip-audit** dependency vulnerability auditing.

Secret scanning is enforced as a hard gating CI step preventing secrets from entering the repo history.

---

## CLA & Contribution Automation

Automation gates including CLA signing checks and commit message linting (e.g. `tests/test_changelog_style.py`) run in CI to ensure contribution quality and licensing compliance. The changelog style linter enforces a strict one-liner bullet format with issue references and contribution credits [.github/workflows/ci.yml:70-130](), [tests/test_changelog_style.py:1-151]().

---

## Summary Diagram: CI Pipeline to Code Entities

```mermaid
graph TD
  subgraph "CI Workflow (ci.yml)"
    Installer["installer job (shell & PowerShell script checks)"]
    TestJob["test job (backend + frontend)"]
    DocsDrift["docs-drift script (scripts/check-docs-drift.py)"]
    ElectronSmoke["Electron renderer smoke test (Playwright)"]
    Gitleaks["gitleaks secret scan"]
    CLA["CLA and changelog linting"]
  end

  subgraph "Backend Code"
    ModelManager["services/model_manager.py"]
    TTSBackend["services/tts_backend.py"]
    ASRBackend["services/asr_backend.py"]
    EngineEnv["services/engine_env.py"]
  end

  subgraph "Frontend Code"
    ElectronAPI["electron/src/shared/api"]
    ReactComponents["electron/src/renderer/components"]
    VitestTests["tests/frontend/*.test.mjs"]
  end

  Installer -->|Static parses| ShellScripts["electron/scripts/install.sh/uninstall.sh"]
  DocsDrift -->|Inventory vs backend sources| TTSBackend
  DocsDrift --> ASRBackend
  TestJob -->|Python pytest tests| ModelManager
  TestJob --> EngineEnv
  TestJob -->|Pytest backend/tests| ASRBackend
  TestJob -->|Bun install + Vitest| VitestTests
  TestJob -->|Electron typecheck + tests| ElectronAPI
  ElectronSmoke --> ReactComponents

  Gitleaks -->|Secret scan| ModelManager
  CLA -->|Commit & changelog linting| ModelManager
```

---

## Summary

VoiceStudio's CI pipeling is a comprehensive, multi-stage validation system with the following pillars:

- Fast iteration on core backend and frontend code,
- Isolation for backend routers and hardware probes,
- Hermetic fixtures preserving clean test state,
- Rigorous API and documentation drift checking for consistency,
- Electron renderer production smoke tests catching UI regressions,
- Security-enhanced secret scanning and CLA enforcement.

These elements work together to maintain the quality and reliability of VoiceStudio’s complex multi-layer architecture.

---

# Appendix: Key Files Cited

- `.github/workflows/ci.yml:1-162`  
- `tests/conftest.py:10-160`  
- `backend/tests/conftest.py:35-151`  
- `scripts/check-docs-drift.py:1-163`  
- `electron/tests/dub-smoke.mjs:1-184`  
- `.gitleaks.toml:1-33`  
- `tests/test_gitleaks_allowlist.py:1-48`  
- `tests/test_changelog_style.py:1-151`  

**Sources:** `.github/workflows/ci.yml`, `tests/conftest.py`, `backend/tests/conftest.py`, `scripts/check-docs-drift.py`, `electron/tests/dub-smoke.mjs`, `.gitleaks.toml`, `tests/test_gitleaks_allowlist.py`, `tests/test_changelog_style.py`

---

# Page: Desktop Release Pipeline

# Desktop Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.github/workflows/install-smoke.yml](.github/workflows/install-smoke.yml)
- [backend/core/torch_indexes.py](backend/core/torch_indexes.py)
- [backend/core/version.py](backend/core/version.py)
- [bun.lock](bun.lock)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/install/script.md](docs/install/script.md)
- [docs/install/uninstall.md](docs/install/uninstall.md)
- [docs/screenshot-launchpad.png](docs/screenshot-launchpad.png)
- [electron/electron-builder.config.mjs](electron/electron-builder.config.mjs)
- [electron/package.json](electron/package.json)
- [electron/tests/powershell-installer.ps1](electron/tests/powershell-installer.ps1)
- [electron/tests/shell-installer.test.mjs](electron/tests/shell-installer.test.mjs)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [scripts/check_electron_release_assets.py](scripts/check_electron_release_assets.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/prepare_electron_release.py](scripts/prepare_electron_release.py)
- [scripts/uninstall.ps1](scripts/uninstall.ps1)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [tests/scripts/test_uninstall_ping.py](tests/scripts/test_uninstall_ping.py)
- [tests/test_asr_gpu_compat.py](tests/test_asr_gpu_compat.py)
- [tests/test_electron_only_ui.py](tests/test_electron_only_ui.py)
- [tests/test_electron_rehearsal_runtime.py](tests/test_electron_rehearsal_runtime.py)
- [tests/test_electron_release_assets.py](tests/test_electron_release_assets.py)
- [tests/test_electron_transition.py](tests/test_electron_transition.py)
- [tests/test_rocm_torch_pins_match_pyproject.py](tests/test_rocm_torch_pins_match_pyproject.py)
- [tests/test_voicestudio_branding.py](tests/test_voicestudio_branding.py)
- [uv.lock](uv.lock)

</details>



The VoiceStudio Desktop Release Pipeline is a robust CI/CD system designed to build, test, sign, and publish multi-platform desktop installers and update assets for macOS (Intel & Apple Silicon), Windows (x64 & ARM64), and Linux. It centers around packaging the Electron wrapper and its bundled Python backend with platform-specific signing and updater manifest preparation. This page provides a detailed technical breakdown of the pipeline’s workflows, configurations, scripting tools, testing strategies, release asset validations, and versioning controls.

---

## 1. Pipeline Purpose and Scope

The desktop release pipeline exclusively covers the Electron shell packaging process and its associated installation workflows. It:

- Builds frozen Python backend bundles with PyInstaller.
- Packages Electron-based UIs with `electron-builder`.
- Supports code signing for macOS (Apple Developer ID notarization) and Windows (Authenticode).
- Manages release channels and updater feed manifests (`latest.json`).
- Automates install and uninstall scripts on all OSes.
- Runs smoke tests on installers.
- Ensures version coherence via a Single Source of Truth (SSOT).
- Enforces branding and versioning gates in CI.
- Publishes to GitHub Releases and container registries.

It complements but is distinct from the Docker deployment pipeline and backend-only builds.

---

## 2. Electron Build and Release Workflows

### 2.1. Workflow Files

Two primary GitHub Actions workflows orchestrate the desktop pipeline:

- **`electron-build.yml`** (artifact-only rehearsal build):

  - Triggered manually (`workflow_dispatch`).
  - Runs build matrix for Linux x64, Windows x64/ARM64, macOS ARM64/x64.
  - Installs locked node dependencies via Bun, sets up Rust toolchains, and delegates to `electron-builder` with platform flags.
  - Performs packaged runtime smoke tests and local runtime installs.
  - Bundles native ELF libraries and `uv` (native env tool).
  - Uploads artifacts for later inspection but does NOT publish releases.

- **`electron-release.yml`** (complete release packaging):

  - Triggered on exact git tag pushes (`refs/tags/v*`) or manual dispatch with tag override.
  - Includes validation steps to enforce exact version tag matching against `package.json`.
  - Uses matrix builds across platforms similarly to rehearsal build.
  - Packages signed installers and upload assets.
  - Publishes signed GitHub Release assets, updater manifests, checksums, and notarization staples.
  - Supports flags for unsigned builds for owner override on risk acceptance.
  - Windows ARM64 is marked experimental and allowed to fail without blocking.
  - Utilizes secrets for macOS and Windows code signing certificates and passwords.

**Build Matrix Highlights:**

| Platform        | Runner          | Architectures          | Build Targets                   |
|-----------------|-----------------|-----------------------|--------------------------------|
| Linux           | ubuntu-24.04    | x64                   | `.AppImage`, `.deb`, `.tar.gz` |
| Windows         | windows-2022    | x64                   | `.exe`, `.msi`, `.nsis.zip`    |
| Windows ARM64   | windows-11-arm  | ARM64                 | `.exe`, `.msi` (experimental)  |
| macOS ARM64     | macos-15        | ARM64                 | `.dmg`, `.app.tar.gz`           |
| macOS Intel     | macos-15-intel  | x64                   | `.dmg`, `.app.tar.gz`           |

The matrix expands coverage while isolating experimental ARM64 Windows.

### 2.2. Packaging Steps

- Electron shell build commands use `bun x electron-builder` with explicit platform flags [`.github/workflows/electron-build.yml:85-115`()] .
- Backend is frozen with PyInstaller using the `backend.spec` configuration, incorporating complex binary dependencies and platform gating [`backend.spec:50-150`()] .
- On Linux builds, extra native dependencies like ALSA dev libraries and Wayland headers are installed before building [`.github/workflows/electron-build.yml:83-87`()] .
- Packaged builds embed platform-specific native `uv` tools used for internal runtime environment management [`.github/workflows/electron-build.yml:88-103`()] .
- Post-packaging, smoke tests launch the packaged app in a headless environment (using `xvfb-run` on Linux) to validate startup and backend attachment [`.github/workflows/electron-build.yml:117-138`()] .

**Key Screenshot of workflow orchestration:**

```mermaid
flowchart TD
    A[GitHub Action: electron-build.yml or electron-release.yml] --> B[Setup Node 22, Bun 1.4.2, Rust toolchain]
    B --> C[Install native dependencies (Linux)]
    C --> D[Run bun install --frozen-lockfile in electron/]
    D --> E[Execute electron-builder with platform-specific flags]
    E --> F[PyInstaller backend freeze via backend.spec]
    F --> G[Code signing and notarization (macOS/Windows)]
    G --> H[Smoke tests on packaged binaries]
    H --> I[Upload artifacts & (release workflow only) Publish GitHub release assets]
```
**Sources:** [.github/workflows/electron-build.yml:1-147](), [.github/workflows/electron-release.yml:1-155](), [backend.spec:30-150]()

---

## 3. Electron-Builder Configuration

The electron build uses a dedicated configuration file:

- **`electron/electron-builder.config.mjs`** exports the key electron-builder configuration object.
- Defines app identity, CSRs and cert handling, artifact naming, output directories, files to bundle, and platform-specific installer options.
- Specifies targets for each platform (NSIS/EXE for Windows, DMG for macOS, AppImage etc. for Linux).
- Defines update URL endpoints used by the built-in auto-updater.

This config is passed directly when invoking electron-builder from the pipeline commands.

---

## 4. Install and Uninstall Scripts

### 4.1. Script Details

Two install scripts exist to support manual installs locally or in CI:

- **`scripts/install.sh`** - Unix shell for macOS/Linux automated install and uninstall.
- **`scripts/install.ps1`** - PowerShell script for Windows installs, uninstall, silent mode, version pinning.

Both scripts support parameters to install latest release, a specific version, or build from source (`main` branch). They enforce safe usage (e.g., no combined uninstall+install modes) and verify system CPU architecture (x64, arm64).

The install commands download platform-appropriate Electron installers from GitHub Releases, verify checksums, and run the installers. The scripts also include first-run runtime bootstrap steps and preserve user data and settings across upgrades.

Uninstall commands trigger the bundled NSIS uninstaller to clean installed files but preserve user storage. Safety checks require apps to be completely closed before install or uninstall proceed.

### 4.2. Test Coverage and CI Integration

- The **`.github/workflows/install-smoke.yml`** triggers on installer script or relevant test file changes.
- Runs on macOS, Linux, and Windows runners.
- Executes scripted install and uninstall flows using both shell and PowerShell scripts.
- Ensures silent install/uninstall flows function.
- Tests ARM64 Windows selective fallback behavior and checksum validation.
- Verifies uninstaller status in Windows registry keys (`HKCU/HKLM`).

### 4.3. Developer Manual Builds

Developers can clone the repository and build locally with the `-Main` flag invoking a source build using the install script:

```powershell
# Windows example
.\scripts\install.ps1 -Main
```

The script checks for build prerequisites (Git, Node.js >=22, Bun, Rust, MSVC) and then:

- Clones main branch.
- Installs electron dependencies via Bun.
- Builds the Electron app and runs packaging.
- Runs packaging contract tests and updates package metadata.

---

## 5. Release Asset Checks and Signature Verification

### 5.1. Signature and Checksum Validation

The release pipeline ensures all artifacts have valid cryptographic signatures via `minisign`. The pipeline signs packaged binaries and updater manifests.

The artifacts uploaded to GitHub Releases must have:

- Corresponding `.sig` files for each platform binary.
- Matching platform-specific updater feeds (`latest.json`) that reference only released versions.
- Checksums matching file content, preventing silent tampering.

### 5.2. Preview Channel Manifest Regeneration

The `scripts/build_preview_manifest.py` script regenerates the Preview channel’s `latest.json` manifest ensuring:

- AppImage and MSI assets correspond to the same CI run.
- macOS tarballs are fresh-bound to CI run timestamps since these artifacts are version-less.
- Valid `.sig` files exist per artifact.
  
This avoids broken Preview channel updater feeds and ensures upstream consistency in artifacts.

### 5.3. CI Contract Tests

- `tests/test_electron_release_assets.py` validates release manifest correctness.
- `tests/test_release_preview_manifest_rebuild.py` verifies manifest regeneration logic.
- `tests/test_app_version.py` ensures version synchronization across frontend/backends/packaging metadata.

---

## 6. Version SSOT (Single Source of Truth) and Branding Gates

### 6.1. Version Sources

VoiceStudio enforces strict versioning to prevent mismatches:

- The root `package.json` contains the canonical version string. Electron builder reads versions from here for app metadata and package naming.
- The `backend/core/version.py` exposes `APP_VERSION` at runtime by:
  1. Reading installed package metadata (via `importlib.metadata.version`).
  2. Falling back to scanning the `pyproject.toml` file if metadata unavailable.
  3. Returning a last-resort fallback version string defined as `_FALLBACK_VERSION`.
- CI validates this version consistency across frontend, backend, and build files with automated tests checking version mirrors.

### 6.2. Branding and Update Channels

- Release gating ensures only properly tagged versions deploy to Stable channels.
- Preview channels build automatically from the `main` branch optionally.
- Branding tests (`tests/test_voicestudio_branding.py`) verify app names, icons, and naming conventions remain consistent before releasing.

---

## 7. Release Asset Publication Data Flow

The following diagram illustrates the build and release asset generation and signing flow across the pipeline:

```mermaid
graph TD
    subgraph "Source Repository"
        PJ["package.json"]
        BS["backend.spec"]
        RW["electron-release.yml"]
    end

    subgraph "Build Environment (GitHub Runners)"
        DEP["Bun & Node Dependencies"]
        PI["PyInstaller Backend Freeze"]
        EB["electron-builder Packaging"]
        SIGN["Code Signing & Notarization"]
        SMOKE["Installer Smoke Tests"]
    end

    subgraph "Release Artifacts & Distribution"
        GHREL["GitHub Release (Stable / Preview)"]
        FEED["Updater Manifests latest.json"]
        SIGS["Minisign Signatures & Checksums"]
    end

    PJ --> RW
    BS --> PI
    DEP --> PI
    PI --> EB
    EB --> SIGN
    SIGN --> SMOKE
    SMOKE --> GHREL
    SIGN --> SIGS
    SIGS --> FEED
    FEED --> GHREL
```

**Sources:** [backend.spec:3-33](), [.github/workflows/electron-release.yml:3-120](), [.github/workflows/electron-build.yml:1-147](), [docs/RELEASING.md:1-132]()

---

## 8. Developer Command: `desktop-prod.sh` Helper Script

Within the `scripts/desktop-prod.sh` script, a local emulation of the release environment is provided. Key features:

- Wipes runtime and backend user data to simulate fresh installs.
- Can keep data with `--keep-data` to test upgrades.
- Kills existing running instances using platform-appropriate process detection to avoid conflicts with dev builds, integrating with the `tauri_plugin_single_instance` Rust helper.
- Runs packaged Electron app production-mode with environment flags mimicking real release conditions.

This aids developer testing without requiring full CI releases.

---

## 9. Entity Mapping: From Natural Language Pipeline Concepts to Code Entities

### 9.1. Release Pipeline Logic to Code

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        VS["Version SSOT"]
        BF["Backend Freezing"]
        MS["Manifest Signing & Verification"]
        PM["Preview Manifest Regeneration"]
        INST["Installation & Uninstallation Scripts"]
        SMOKE["Installer Smoke Tests"]
    end

    subgraph "Key Code and Config Artifacts"
        PJ["Root package.json (Version)"]
        BS["backend.spec (PyInstaller config)"]
        EB["electron-builder.config.mjs"]
        RW[".github/workflows/electron-release.yml"]
        BPM["scripts/build_preview_manifest.py"]
        ISH["scripts/install.sh and install.ps1"]
        SMOKE_T["electron/tests/*installer*/powershell-installer.ps1"]
    end

    VS --- PJ
    BF --- BS
    MS --- RW
    MS --- EB
    PM --- BPM
    INST --- ISH
    SMOKE --- SMOKE_T
```

### 9.2. GitHub Workflow and Build Orchestration

```mermaid
flowchart TD
    CHECKOUT["actions/checkout"] --> SETUP_NODE["actions/setup-node (Node 22)"]
    SETUP_NODE --> SETUP_BUN["oven-sh/setup-bun (Bun 1.4.2)"]
    SETUP_BUN --> SETUP_RUST["dtolnay/rust-toolchain (Rust targets)"]
    SETUP_RUST --> INSTALL_DEPS["Install Native deps (Linux)"]
    INSTALL_DEPS --> BUN_INSTALL["bun install --frozen-lockfile in electron"]
    BUN_INSTALL --> BUILD_ELECTRON["bun x electron-builder"]
    BUILD_ELECTRON --> PYINSTALLER["PyInstaller backend freeze"]
    PYINSTALLER --> SIGNING["Code signing & notarization"]
    SIGNING --> SMOKE_TEST["Installer smoke tests"]
    SMOKE_TEST --> UPLOAD_ARTIFACTS["Upload artifacts & Publish GitHub Release"]
```

---

## 10. Summary

The VoiceStudio Desktop Release Pipeline tightly integrates frozen Python backend packaging, Electron UI bundling, multi-platform code signing, and release automation through dedicated GitHub workflows. It manages multiple channels, validates installer health, assures versioning coherence, and supports developer convenience for build and install steps. This infrastructure enables reliable, secure, and reproducible desktop distribution of VoiceStudio.

---

# References and Sources

- `.github/workflows/electron-release.yml` [1-157]()
- `.github/workflows/electron-build.yml` [1-148]()
- `backend.spec` [30-150]()
- `backend/core/version.py` [1-52]()
- `package.json` [1-47]()
- `scripts/install.ps1` [1-115]()
- `scripts/install.sh` [1-152]()
- `electron/tests/powershell-installer.ps1` [1-123]()
- `docs/RELEASING.md` [1-132]()
- `scripts/build_preview_manifest.py` [1-160]() (referenced snippets)
- `tests/test_app_version.py` (referenced in `docs/RELEASING.md`)
- `tests/test_electron_release_assets.py`, `tests/test_release_preview_manifest_rebuild.py` (referenced as test coverage)

---

This completes the detailed technical documentation of the VoiceStudio Desktop Release Pipeline.

---

# Page: Docker & Headless Deployment

# Docker & Headless Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [backend/api/dependencies.py](backend/api/dependencies.py)
- [backend/api/routers/media_tools.py](backend/api/routers/media_tools.py)
- [backend/core/path_authorization.py](backend/core/path_authorization.py)
- [backend/services/media_tools.py](backend/services/media_tools.py)
- [deploy/Dockerfile](deploy/Dockerfile)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [deploy/dockerhub-overview.md](deploy/dockerhub-overview.md)
- [deploy/torch-constraints.txt](deploy/torch-constraints.txt)
- [docs/api-auth.md](docs/api-auth.md)
- [docs/electron-tools.md](docs/electron-tools.md)
- [docs/install/docker.md](docs/install/docker.md)
- [docs/remote-gpu.md](docs/remote-gpu.md)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_docker_admin_auth_docs.py](tests/test_docker_admin_auth_docs.py)
- [tests/test_ffmpeg_filter_file_2236.py](tests/test_ffmpeg_filter_file_2236.py)
- [tests/test_loopback_server_mode.py](tests/test_loopback_server_mode.py)
- [tests/test_media_tools.py](tests/test_media_tools.py)
- [tests/test_models_dir_setting.py](tests/test_models_dir_setting.py)
- [tests/test_published_image_path_is_pinned.py](tests/test_published_image_path_is_pinned.py)
- [tests/test_torch_constraints_are_applied.py](tests/test_torch_constraints_are_applied.py)

</details>



This section details VoiceStudio's Docker-based headless deployment options, covering the multi-stage build, docker-compose profiles for different compute backends (CPU, NVIDIA GPU, AMD ROCm GPU), torch-constraints pinning to preserve GPU ABI compatibility, server-mode admin authentication behavior, official image publishing policies, and worker install assets. It focuses on the implementation details, configuration architecture, secure access controls, and continuous integration flow supporting these deployments.

---

## Multi-Stage Deploy / Dockerfile

VoiceStudio’s `deploy/Dockerfile` implements a two-stage multi-stage build process that produces an optimized headless container image bundling the FastAPI backend and the static React frontend for browser access. The build supports CUDA and ROCm GPU variants via build-time arguments.

### Builder stage (`frontend-builder`)
- Based on `oven/bun:1.4.2-alpine`, it installs monorepo dependencies from `package.json` and `bun.lock`, then builds the maintained Electron renderer in web mode producing static assets under `/app/frontend/dist`. [deploy/Dockerfile:12-28]()

### Runtime stage (`runtime`)
- Based on a PyTorch official image (default CUDA: `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime`).
- Supports overriding with ROCm base (`rocm/pytorch:rocm7.2.4_ubuntu24.04_py3.12_pytorch_release_2.8.0`), controlled by `BASE_IMAGE` and `GPU_FLAVOR` args.
- Installs native dependencies (`ffmpeg`, `libsndfile1`) necessary for audio processing.
- Sets environment variables:
  - `OMNIVOICE_SERVER_MODE=1` to relax desktop-only loopback origin restrictions for Docker NAT situations.
  - `PYTHONPATH=/app/backend` so backend modules resolve correctly.
- Uses `uv` instead of `pip` for faster and reliable dependency installs.
- Installs the main Python project with dependency constraints specified in `deploy/torch-constraints.txt` to ensure torch ecosystem ABI compliance.
- Includes a build-time Python script asserting that the GPU variant of torch (`torch.version.cuda`/`torch.version.hip`) remains intact and is not overwritten by PyPI wheels, preventing silent ABI incompatibilities.
- Installs `nvidia-cudnn-cu12` in CUDA cases to support WhisperX and faster-whisper ASR engines due to cuDNN version mismatches in the base images.
- Copies the backend code, omnivoice model, Alembic migration config, and static frontend built in stage one. [deploy/Dockerfile:1-137]()

#### Dockerfile Build Flow

```mermaid
graph TD
    subgraph BuilderStage["Builder Stage: Bun/Alpine"]
        A[package.json + bun.lock] --> B[bun install --frozen-lockfile]
        C[frontend/, electron/] --> D[bun run --cwd electron build:web]
        D --> E[/app/frontend/dist (static web assets)]
    end

    subgraph RuntimeStage["Runtime Stage: PyTorch Image"]
        F[Python project specs] --> G[uv pip install --constraint torch-constraints.txt]
        H[backend/, omnivoice/] --> I[/app/backend + model code]
        E -- Copy from builder --> J[/app/frontend/dist]
        G --> K[FastAPI Uvicorn server]
    end

    K --> L[Expose port 3900 (API + UI)]
```

**Sources:** [deploy/Dockerfile:1-137](), [deploy/docker-compose.yml:1-153]()

---

## Docker Compose Profiles (cpu/gpu/rocm + workers)

The `deploy/docker-compose.yml` file defines profiles for CPU-only, NVIDIA GPU, AMD GPU (ROCm), and headless GPU workers. Each profile configures container images, devices, environment variables, port mappings, and runtime constraints for the specific compute target.

### CPU Profile
- Service: `omnivoice`
- Image: official stable release tag `ghcr.io/debpalash/voicestudio:stable`
- Ports: loopback-only binding to `127.0.0.1:3900` for browser UI/API access.
- Volume mount for persistent data: `/app/omnivoice_data`.
- Environment: `OMNIVOICE_SERVER_MODE=1` relaxes loopback origin checks (Docker NAT).
- Requires a long `OMNIVOICE_API_KEY` environment variable exported on the host for admin authentication.
- Worker service port `7443` also exposed on loopback for worker coordination. [deploy/docker-compose.yml:28-72]()

### NVIDIA GPU Profile
- Service: `omnivoice-gpu`
- Same image and mounts as CPU profile.
- Adds `deploy.resources.reservations.devices` specifying `nvidia` driver with `gpu` capability, reserving one GPU for the container.
- Runs container with `--gpus all` option.
- Same port and environment settings as CPU.
- Requires NVIDIA Container Toolkit on host for GPU pass-through. [deploy/docker-compose.yml:73-115]()

### AMD GPU ROCm Profile
- Service: `omnivoice-rocm`
- Uses the `:stable-rocm` image variant: `ghcr.io/debpalash/voicestudio:stable-rocm`
- Passes through `/dev/kfd` and `/dev/dri` device nodes for GPU access (no container toolkit needed).
- Requires host to have AMD's `amdgpu` kernel driver installed.
- Environment variables and port configuration as above.
- Podman users may require the same device flags with Quadlet syntax.
- Compatible with AMD RDNA3 consumer cards with optional override environment variables for graphics version. [deploy/docker-compose.yml:117-153]()

### GPU Worker Profiles
- Additional profiles `worker-gpu` and `worker-rocm` run headless GPU workers without exposing the web UI port.
- Used to farm out GPU inference tasks from a lightweight host or remote backend setups. [deploy/docker-compose.yml:7-9]()

---

## Torch Constraints Pinning

To maintain ABI compatibility between preinstalled GPU-enabled torch packages in the base images and additional Python dependencies, the image installs packages using `uv pip install` with the `--constraint deploy/torch-constraints.txt` flag:

- This constraints file pins `torch`, `torchaudio`, `torchvision` versions, preventing automatic upgrades that could replace the base image’s GPU-optimized versions with incompatible PyPI wheels.
- This mechanism also prevents ABI mismatches between the main torch library and native extensions like those in torchvision C++ operators.
- The Dockerfile uses a runtime Python assertion step to confirm the GPU variant remains intact by checking `torch.version.cuda` or `torch.version.hip`, depending on GPU flavor. [deploy/Dockerfile:87-102]()

---

## Server-Mode Admin Authentication Behavior

In Docker, the usual desktop constraint gating admin and system routes to true loopback origins is invalidated by Docker NAT remapping:

- Requests from a browser on the host routed through the container appear `172.17.0.1` (Docker bridge gateway), a non-loopback address.
- As a result, the default strict loopback origin check would lock out admin access from the UI.
- VoiceStudio uses the environment variable `OMNIVOICE_SERVER_MODE=1` in the Docker image to **relax** this origin gate.
- In server mode, the admin surface (`/system/*` and `/api/settings/*`) requires presenting a long random **OMNIVOICE_API_KEY** credential for authorization, even on loopback.
- Loopback-only access is replaced by an authentication model using this API key for all sensitive operations.
- The API key must be exported as an environment variable before container startup and passed into the container (`-e OMNIVOICE_API_KEY=…`).
- The UI uses this key to bootstrap a short-lived admin session and communicates it securely to the backend.
- The 6-digit LAN-share PIN remains a weaker consumption-only credential and does not gate admin routes.
- This model preserves two-tier privilege: consumption APIs vs. administration.
- The key is never persisted in browser storage or URLs, and WebSocket endpoints require the key or trusted networks.
- Kubernetes or reverse proxy access should rely on TLS / IP filtering combined with this key for security on exposed ports. [backend/api/dependencies.py:20-161](), [docs/api-auth.md:1-161](), [docs/remote-gpu.md:1-145](), [deploy/Dockerfile:42-47](), [deploy/docker-compose.yml:50-55]()

### Server-Mode Loopback Relaxation Logic

```mermaid
graph LR
    Request["Incoming HTTP Request"]
    CheckServerMode["Check OMNIVOICE_SERVER_MODE"]

    Request --> CheckServerMode
    CheckServerMode -- "Yes (1/true/y)" --> RequiresAPIKey["Require valid OMNIVOICE_API_KEY"]
    CheckServerMode -- "No or unset" --> LoopbackCheck["Require client IP loopback"]

    LoopbackCheck -- "Is loopback?" --> AdminAccess["Allow admin routes"]
    LoopbackCheck -- "Not loopback" --> DenyAccess["403 Forbidden"]

    RequiresAPIKey -- "Valid key presented?" --> AdminAccess
    RequiresAPIKey -- "Invalid or missing key" --> DenyAccess
```

---

## Official Image Tags & Publishing

VoiceStudio maintains official container images on **GitHub Container Registry (GHCR)** and **Docker Hub**:

- **Registries:**
  - `ghcr.io/debpalash/voicestudio` (primary)
  - `palashdeb/omnivoice-studio` (Docker Hub mirror)
  - The older alias `ghcr.io/debpalash/omnivoice-studio` remains compatible.

- **Image tags:**
  | Tag                 | Description                                                  |
  |---------------------|--------------------------------------------------------------|
  | `:latest`, `:main`  | Rolling preview builds from the latest commit on `main`. Do not correspond to releases. |
  | `:stable`            | Most recent stable release — updated on GitHub Release publishes. |
  | `:X.Y.Z`, `:X.Y`    | Version-tagged releases, matching semantic versions.         |
  | `:sha-xxxxxxx`       | Exact commit hashes produced by every build.                 |
  | `:rocm`, `:stable-rocm` | ROCm AMD GPU variants of the above tags, built from the ROCm base image. |

- Image sizes vary between CPU/CUDA (~5 GB compressed) and ROCm variants (~15 GB compressed).

- The auto-updater and native desktop shell features do **not** apply in Docker. Updates require pulling newer tags and recreating containers.

- The image supports only `linux/amd64`; for ARM64 hosts, emulated `linux/amd64` runs are potentially slow but possible if Docker QEMU support and platform flags are used.

- The first startup downloads ~2.4 GB of model weights into the persistent volume mounted at `/app/omnivoice_data` by default (volume named `omnivoice-data`).

- Set `-e OMNIVOICE_ANALYTICS_DISABLED=1` if you want to disable PostHog analytics entirely.

**Sources:** [docs/install/docker.md:1-152](), [.github/workflows/docker.yml:1-155](), [deploy/dockerhub-overview.md:1-138]()

---

## Worker Install Assets & GPU Remote Workers

VoiceStudio supports optional distributed GPU workers with gRPC control protocol (`worker_v1`) to offload TTS/Aggregation workloads.

- Compose profiles `worker-gpu` and `worker-rocm` are for launching GPU workers without the UI.
- Workers listen on port `7443` by default, communicating securely with the frontend and backend processes.
- They share the same persistent volume for model weights and cache to avoid duplicate downloads.
- Use workers to build scalable multi-node GPU inference farms or to isolate GPU compute from desktop UI logic.

---

## Summary Mermaid Diagram: Natural Language "Docker & Headless Deployment" to Code Entity Space

```mermaid
graph LR
    UI_Browsers["Browser UI (React in /frontend/dist)"]
    Backend_API["FastAPI backend (backend/main.py)"]
    Dockerfile["deploy/Dockerfile"]
    DockerCompose["deploy/docker-compose.yml"]
    TorchConstraints["deploy/torch-constraints.txt"]
    AuthDeps["backend/api/dependencies.py"]
    GHCR_CI[".github/workflows/docker.yml"]
    MediaTools["services/media_tools.py"]
    WorkerSvc["backend/worker (gRPC workers)"]

    UI_Browsers -->|served by| Backend_API
    Dockerfile -->|builds multi-stage image| Backend_API
    Dockerfile -->|copies| UI_Browsers
    DockerCompose --> Dockerfile
    DockerCompose --> Backend_API
    DockerCompose --> WorkerSvc
    TorchConstraints --> Dockerfile
    AuthDeps --> Backend_API
    GHCR_CI -->|publishes images| Dockerfile
    MediaTools --> Backend_API
    WorkerSvc --> Backend_API
```

---

# Appendices

### Environment Variables Summary for Docker Deployment

| Variable               | Purpose                                      | Required in Docker? | Default/Notes                                         |
|------------------------|----------------------------------------------|--------------------|------------------------------------------------------|
| `OMNIVOICE_SERVER_MODE` | Toggles relaxed loopback in Docker NAT mode | Yes (set to `1`)    | Default unset disables server mode (desktop)         |
| `OMNIVOICE_API_KEY`     | Long random admin API key                     | Yes                 | Must be generated and passed in `docker run -e`       |
| `HF_TOKEN`             | Hugging Face token for private model access  | Optional             | Passed through environment for model downloads        |
| `OMNIVOICE_WORKER_PORT` | Port for GRPC workers (default: 7443)        | Optional             | Exposed via compose ports                              |
| `OMNIVOICE_ANALYTICS_DISABLED` | Disables PostHog opt-in analytics        | Optional            | `1` to disable                                       |

---

**Additional References:**  
- Docker install details and runtime guidance: [docs/install/docker.md]()  
- Production API key and authentication middleware: [docs/api-auth.md]()  
- Remote worker configuration and client-server interactions: [docs/remote-gpu.md]()  
- CI/CD publishing actions: [.github/workflows/docker.yml]()  

---

**Sources:**  
[deploy/Dockerfile:1-137](), [deploy/docker-compose.yml:1-153](), [docs/install/docker.md:1-152](), [backend/api/dependencies.py:20-161](), [docs/api-auth.md:1-161](), [.github/workflows/docker.yml:1-155](), [deploy/dockerhub-overview.md:1-138](), [docs/remote-gpu.md:1-145]()

---

# Page: Scripts, Tooling & Analytics

# Scripts, Tooling & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [backend/core/analytics.py](backend/core/analytics.py)
- [backend/engines/omnivoice_gguf/backend.py](backend/engines/omnivoice_gguf/backend.py)
- [backend/services/settings_store.py](backend/services/settings_store.py)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [scripts/dev-backend.mjs](scripts/dev-backend.mjs)
- [scripts/setup.py](scripts/setup.py)
- [tests/backend/engines/test_omnivoice_gguf.py](tests/backend/engines/test_omnivoice_gguf.py)
- [tests/backend/services/test_settings_store.py](tests/backend/services/test_settings_store.py)
- [tests/frontend/devBackend.test.mjs](tests/frontend/devBackend.test.mjs)
- [tests/test_analytics_lifecycle.py](tests/test_analytics_lifecycle.py)
- [tests/test_analytics_optin.py](tests/test_analytics_optin.py)
- [tests/test_app_version.py](tests/test_app_version.py)
- [tests/test_gitleaks_allowlist.py](tests/test_gitleaks_allowlist.py)
- [tests/test_logging_utils.py](tests/test_logging_utils.py)
- [tests/test_repo_data_locale_decoding.py](tests/test_repo_data_locale_decoding.py)
- [tests/test_setup_rocm_variant.py](tests/test_setup_rocm_variant.py)

</details>



This section covers the core scripts, tooling, bundled binaries, and analytics infrastructure that support the development, release, runtime behavior, and diagnostics of VoiceStudio. It explains the implementation details and data flows of:

- The top-level `scripts/` directory tools for setup, development, build, and maintenance tasks.
- The `.claude/` and `.agents/` directories that pin AI agent skills used for repository issue tracking and triage.
- The `bin/` directory with bundled native binaries essential for runtime TTS engines.
- The `logging_utils` module utilities for safe logging of untrusted data to protect the system integrity.
- The opt-in PostHog analytics lifecycle, including data collection scope, lifecycle hooks, and privacy features.

This is a leaf-level documentation page with no child pages.

---

## 1. `scripts/` Directory

The `scripts/` directory contains Python and JavaScript/Node scripts that manage post-install setup, development server supervision, build orchestration, port clearing, release preparation, and documentation drift detection.

### 1.1. Setup Script (`scripts/setup.py`)

The `setup.py` script is a post-install routine to ensure platform-specific runtime dependencies are correctly installed and configured before VoiceStudio runs its Python backend and TTS engines.

**Implementation and Responsibilities:**

- **Windows VC++ Redistributable**: Detects if the Visual C++ 2015-2022 Redistributable is present, which is required by PyTorch native DLLs. If missing, it downloads and installs the redistributable silently.
- **CUDA cuDNN 8 Compatibility**: Ensures compatibility libraries for cuDNN 8 are present alongside PyTorch's cuDNN 9 for GPU acceleration support in some CTranslate2-based ASR components.
- **AMD ROCm Torch Variant (Opt-in)**: Detects environment variable `OMNIVOICE_TORCH_VARIANT=rocm` and replaces the locked CUDA-based PyTorch build with the AMD ROCm build. This allows AMD GPU acceleration on supported hardware. The swap is done by re-installing PyTorch packages from the ROCm wheels index.

The script uses subprocess calls to run pip installs and also employs platform-specific detection (using `sys.platform`) and ctypes library loading attempts for runtime dependency validation.

It also carefully manages output encoding to UTF-8 on Windows to avoid UnicodeEncodeErrors during logging.

This script runs automatically as part of `bun run setup:api` without manual user invocation.

```mermaid
flowchart TD
    A[Post-install setup.py run]
    A --> B{Platform}
    B -->|Windows| C[Check vcruntime140.dll presence]
    C -->|Missing| D[Download + Silent install VC++ Redistributable]
    B -->|Linux| E[Validate cuDNN8 compatibility]
    B -->|macOS| F[Skip (no CUDA)]
    A --> G{Environment variable}
    G -->|OMNIVOICE_TORCH_VARIANT=rocm| H[Reinstall ROCm torch wheels]
    G -->|Else| I[Keep default PyTorch build]
```

Sources: `scripts/setup.py:1-175`()

---

### 1.2. Development Backend Supervisor (`scripts/dev-backend.mjs`)

This Node.js script wraps the Python `uvicorn` backend process launched in development mode (via `bun run dev:api`). It replaces the direct uvicorn reload to provide:

- Controlled backend process lifecycle with restart on crash (bounded backoff and restart limits).
- Clear and detailed crash diagnostics when uvicorn dies, including:
  - Exit code and signal information.
  - Logs tail from the latest `omnivoice.log`.
  - Environment-specific hints (like Linux OOM killer checks).
  - A pointer message about the crash notice logged by the next backend start run sentinel.
- Ensures the backend binds to the correct interface (default loopback `127.0.0.1`) and port (default 3900), configurable via environment variables.

The script supports both Bun and Node runtimes and handles peculiarities on Windows, like cleaning up orphaned grandchild processes using `taskkill` to avoid port bind failures.

```mermaid
flowchart TD
    A[dev-backend.mjs start]
    A --> B[Spawn uvicorn ("uv run uvicorn main:app")]
    B --> C{uvicorn terminates?}
    C -->|Crash| D[Log exit banner with last 20 lines of omnivoice.log]
    D --> E[Check OOM hints (Linux)]
    E --> F[Restart uvicorn with backoff (up to limit)]
    C -->|Runs normally| G[Wait for exit or source code changes]
    G --> H[On file change (.py), restart uvicorn]
```

Key functions:

- `backendPort()` - parses backend port with sanity checks.
- `bindHost()` - determines the bind hostname.
- `killProcessTree()` - kills the entire uvicorn process tree reliably.
- `buildExitBanner()` - assembles the crash diagnostic banner.

Sources: `scripts/dev-backend.mjs:1-167`()

---

### 1.3. Other Scripts in the Directory

Though explicit content is not included here, the directory includes scripts like:

- `build-omnivoice-tts` for building the OmniVoice TTS binaries.
- Port clearing utilities that free used ports (for example, port 3900).
- Release preparation scripts to automate version bumping, changelog formatting, and artifact packaging.
- Documentation drift detection utilities that verify Markdown docs keep in sync with source code (such as inline code references).

---

## 2. `.claude/` and `.agents/` Skills

### 2.1. Project AI Agents and Skills

VoiceStudio pins project development AI assistants ("agents") in the `.claude/` and `.agents/skills/` directories, specified by versioned manifest files.

- These agents help triage GitHub issues, label bug reports, and provide review automation.
- Skills such as Vite and FastAPI are installed and pinned for deterministic environment builds.
- The agents abide by strict token economy rules (minimal verbosity), cross-platform parity requirements (default behavior homogeneity), and local-first privacy guarantees (no unauthorized cloud calls).
- The rulebook and policies for agent behavior and merge protocols are codified explicitly in `AGENTS.md` and `CLAUDE.md`.

The agents operate out-of-band from runtime code but are vital to developer tooling and CI workflows.

Sources: `CLAUDE.md:1-41`(), `AGENTS.md:1-70`()

---

## 3. Bundled Binaries in `bin/`

### 3.1. OmniVoice GGUF Backend Binary

The `bin/` directory bundles native executables, notably the `omnivoice-tts-*` binaries for the platform-specific OmniVoice GGUF TTS backend.

**Design:**
- The backend is a subprocess host model that spawns the `omnivoice-tts` CLI binary freshly for each generation request.
- No persistent sidecar process; text is streamed to the binary's stdin, output WAV is read from a temporary file.
- Binaries statically link core GGML libraries; environment variables for `LD_LIBRARY_PATH` or `DYLD_FALLBACK_LIBRARY_PATH` are set to ensure dynamic linkage works at runtime.
- Binary integrity is checked on each invocation by verifying SHA-256 checksums against `bin/checksums.sha256` manifest to protect against tampering.
- Platform target slugs include `darwin-arm64`, `windows-x86_64`, `linux-x86_64`, and `linux-aarch64`.
- Hard timeouts are enforced for probe and generation calls to prevent hangs and denial of service.
- Subprocess stderr output is scrubbed to mask any included HuggingFace tokens.
- Quantized model artifact filenames and allowed quant override paths are validated against `quant_map.json` pinned manifests.

```mermaid
flowchart TD
    subgraph "omnivoice_gguf backend flow"
        A[OmniVoiceGGUFBackend class]
        B[Spawns omnivoice-tts binary once per generate()]
        B --> C[Passes text on stdin]
        B --> D[Receives .wav output file at temp path]
        C & D --> E[Reads WAV via soundfile module]
        A --> F[Binary SHA-256 integrity checked]
        F --> G[Check bin/checksums.sha256]
        A --> H[Timeouts & HF token redaction applied]
    end
```

Sources: `backend/engines/omnivoice_gguf/backend.py:1-171`(), `tests/backend/engines/test_omnivoice_gguf.py:1-173`()

---

## 4. Logging Utilities (`logging_utils`)

To protect from logging injection and to secure sensitive data, `logging_utils.py` defines `log_safe()` and related helpers with the following properties:

- It escapes or strips control characters (e.g., newlines, carriage returns, ANSI escape sequences) to prevent forged multiline log injections.
- It enforces a length limit on logged string data to avoid log flooding.
- If passed a value that raises exceptions during string conversion, it falls back to a safe placeholder (`"<Broken>"`) without crashing the logger.
- This safe logging seam is used across backend components where untrusted user inputs or external data appear in logs.
- Logging at sensitive sites avoids including full paths, keys, or tracebacks in error messages, instead emitting metadata-only notices.

```mermaid
flowchart TD
    A[Untrusted input for logging]
    A --> B[log_safe(value)]
    B --> C{Has control chars / too long?}
    C -->|Yes| D[Escape controls + truncate]
    C -->|No| E[Render raw]
    B --> F{str() raises?}
    F -->|Yes| G[Return "<Broken>"]
    F -->|No| E
    D & E & G --> H[Safe one-line log message]
```

Sources: `tests/test_logging_utils.py:1-87`()

---

## 5. Analytics Integration: Opt-in PostHog Lifecycle

VoiceStudio embeds an opt-in product analytics system based on PostHog to collect non-identifiable telemetry for product improvement while preserving user privacy and local-first ethos.

**Key Features:**

- **Opt-in Consent Prompt**: The first run presents a two-button equal weight choice for users to consent or decline analytics collection. Consent is false by default.
- **Write-Only Public Token**: Analytics are sent via a write-only project token (`phc_...`) embedded in the repo and build artifacts. The token cannot read any user data from PostHog.
- **No Personal Data Collection**: The telemetry strictly includes allowed metadata — it excludes sensitive user inputs, private keys, or audio data.
- **Consistency Across Install Types**: The analytics token and invite prompt appear identically in installer builds, Docker containers, and source runs.
- **Consent Status Caching**: The user's decision is stored locally and respected on subsequent runs, allowing toggling via settings.
- **Sanctioned Cloud Calls Only**: Explicit owner-approved calls listed in the repository contribute data: first-run ffmpeg downloader, hf-mirror probes, model downloads, community gallery fetches, update checks, license key validations.
- **Non-blocking Offline Use**: Analytics operations do not impede app functionality and are fully disabled if consent is denied.

```mermaid
flowchart TD
    A[App first run]
    A --> B{Has user consented?}
    B -->|No| C[Analytics disabled]
    B -->|Yes| D[Send allowed metadata via PostHog phc token]
    C & D --> E[Local store consent status]
    E --> F[Subsequent runs use cached consent]
    D --> G[Only pre-approved network calls included]
```

The relevant low-level analytics code lives in `backend/core/analytics.py` and is guarded by strict access and masking rules. The inclusion of the token in the `.gitleaks.toml` allowlist signifies the project's explicit security review of public exposure.

Sources: `CLAUDE.md:18-28`(), `.gitleaks.toml:1-33`(), `tests/test_analytics_optin.py` (implied), `backend/core/analytics.py` (referenced but not quoted) 

---

# Diagrams Bridging Natural Language Concepts to Code Entities

### Diagram 1: Scripts and Dev Tooling

```mermaid
flowchart TD
    subgraph "Setup & Development"
        U[User runs `bun run setup:api`]
        U --> S[Python `scripts/setup.py`]
        S -->|Ensures| VC[Windows VC++ Redistributable]
        S -->|Ensures| Torch[PyTorch (CUDA or ROCm variant)]
        U --> D[Node `scripts/dev-backend.mjs`]
        D -->|Spawns| B[Uvicorn backend (Python, FastAPI)]
        D -->|Reads logs| L[omnivoice.log file]
    end
```

### Diagram 2: OmniVoice GGUF Binary Usage

```mermaid
flowchart TD
    subgraph "OmniVoice GGUF Backend"
        C[OmniVoiceGGUFBackend class]
        C --> P[subprocess.Popen binary from bin/omnivoice-tts-*]
        P --> STDIN[stdin: text input]
        P --> WAV[Output .wav at temp path]
        C --> READ[Reads WAV with soundfile.read()]
        C --> CHECK[SHA-256 checksum against bin/checksums.sha256]
        C --> MASK[Subprocess stderr masked for HF Tokens]
    end
```

---

# Summary Table: Key Scripts and Utilities

| Component               | Purpose                                   | Location           | Key Exports / Classes                     |
|-------------------------|-------------------------------------------|--------------------|-------------------------------------------|
| `setup.py`              | Post-install platform setup (VC++, ROCm) | `scripts/setup.py`  | `_ensure_vcredist_windows()`, `_ensure_rocm_torch()` |
| `dev-backend.mjs`       | Dev backend supervisor & crash logger     | `scripts/dev-backend.mjs` | `createBackendSupervisor()`               |
| AI Agent Skills         | GitHub issue triage and repo automation   | `.claude/`, `.agents/skills/` | Pinned skill versions                    |
| OmniVoice GGUF Backend  | Native TTS subprocess invoker & verifier  | `backend/engines/omnivoice_gguf/backend.py` | `OmniVoiceGGUFBackend`                   |
| Logging Utilities       | Safe log message rendering                 | `core/logging_utils.py` | `log_safe()`                              |
| PostHog Analytics       | Opt-in telemetry                            | `backend/core/analytics.py` (implied) | Consent flow and event dispatch          |

---

# References

- `scripts/setup.py:1-175` — setup and platform dependency installation.
- `scripts/dev-backend.mjs:1-167` — development backend lifecycle supervisor.
- `CLAUDE.md:1-41` — project policy and agent rules.
- `AGENTS.md:1-70` — AI agent skills and token economy.
- `backend/engines/omnivoice_gguf/backend.py:1-171` — OmniVoice GGUF backend native binary details.
- `tests/backend/engines/test_omnivoice_gguf.py:1-173` — coverage on binary presence, checksum, timeouts.
- `.gitleaks.toml:1-33` — allowlist of public tokens including PostHog project token.
- `tests/test_logging_utils.py:1-87` — tests on logging safety and control character escaping.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/core/archetypes.py](backend/core/archetypes.py)
- [backend/core/error_journal.py](backend/core/error_journal.py)
- [backend/core/failure.py](backend/core/failure.py)
- [backend/main.py](backend/main.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [backend/tests/test_archetypes.py](backend/tests/test_archetypes.py)
- [docs/engines/openai-compatible-asr.md](docs/engines/openai-compatible-asr.md)
- [docs/features.yaml](docs/features.yaml)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [docs/superpowers/specs/2026-05-31-voice-gallery-design.md](docs/superpowers/specs/2026-05-31-voice-gallery-design.md)
- [notebooks/OmniVoice_Studio_Colab.ipynb](notebooks/OmniVoice_Studio_Colab.ipynb)
- [tests/test_asr_openai_compat_877.py](tests/test_asr_openai_compat_877.py)
- [tests/test_colab_asr_setup.py](tests/test_colab_asr_setup.py)
- [tests/test_cold_load_exclusion_2394.py](tests/test_cold_load_exclusion_2394.py)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_failure_classify.py](tests/test_failure_classify.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_host_memory_failure_2462.py](tests/test_host_memory_failure_2462.py)
- [tests/test_model_load_extends_generate_budget.py](tests/test_model_load_extends_generate_budget.py)
- [tests/test_no_hardcoded_cjk.py](tests/test_no_hardcoded_cjk.py)

</details>



This page defines the core technical domain, architectural terms, and codebase-specific concepts used within VoiceStudio. It serves as a detailed reference to understand how high-level features map to internal implementations, including engines, sidecars, dub jobs, spans, archetypes, instruct strings, GPU pool, worker protocol, failure classes, and more.

---

## 1. Core Architecture Terms

### Sidecar Engines
VoiceStudio uses a **sidecar architecture** where TTS or ASR engines that require isolation or have native dependencies run as separate subprocesses ("sidecars") supervised by the FastAPI backend. This prevents a native crash or hang in one engine from taking down the whole system.

- Sidecars run in isolated Python virtual environments, often provisioned via `sidecar_install.py` which creates venvs, manages weights, and persists state for each engine [backend/services/model_manager.py:1-152](), [backend/services/tts_backend.py:1-162]().

- Engines like OmniVoice can run in-process or as sidecars. Sidecars communicate with the backend via JSON-based wire protocols over local sockets or stdio.

---

### GPU Pool (_ResilientGpuPool)
A specialized thread pool that controls concurrent GPU TTS tasks safely by budgeting ~5GB VRAM per job to avoid illegal memory access and CUDA crashes. This VRAM-aware admission control serializes tasks when VRAM is insufficient.

- Configured to limit up to 4 simultaneous workers, with dynamic self-healing and timeout detection [backend/services/model_manager.py:97-151]().
- Jobs submitted to the GPU pool execute synthesizer calls guarded to catch bare `StopIteration` exceptions, translating silent hangs into reconstructible errors [backend/services/model_manager.py:112-146]().

---

### Worker Protocol & Remote GPU Workers
- The **worker protocol** uses gRPC for communication between the backend and remote GPU workers, managing routing, TLS, key management, capacity, and scheduling [docs/feature-catalog.md:52]().

- The remote workers support execution, artifact upload, voice conversion, and migration of jobs transparently across machines [backend/worker: omitted here but referenced in docs/feature-catalog.md]()

---

### Dub Jobs & Spans

- A **dub job** represents a single dubbing task that converts a source video/audio into a new language's voiced-over audio track. It includes ingestion, transcription, translation, segment generation, and export [docs/feature-catalog.md: various dubbing routes].

- **Spans** represent atomic time-aligned text regions within dubbing or audiobook segments, often linked to speaker diarization or voice profile bindings [docs/feature-catalog.md:5.1]()

---

### Archetypes
- Archetypes are predefined voice templates or personas based on the voice-design taxonomy. They serve as the base for voice design and cloning, available via `/archetypes` API and the Voice Gallery UI [docs/feature-catalog.md:4.4](), [backend/core/archetypes.py: omitted].

---

### Instruct Strings & Voice Design States
- **Instruct strings** encode a voice description for the OmniVoice backend. They drive zero-shot cloning or voice design by specifying parameters like age, gender, style, and tone [backend/api/routers/generation.py:38-46](), [backend/services/tts_backend.py:1-62]()

- **VD States** (voice design states) are serialized models or parameter sets capturing voice design information.

---

## 2. TTS Engine Adapter Layer

- `TTSBackend` (Abstract Base Class) defines the interface for all TTS engines. Implementations include:

  - `OmniVoiceBackend`: Wraps the default OmniVoice synthesis model, supporting cloning and design modes with a 24 kHz sample rate [backend/services/tts_backend.py:10-160]().

  - `VoxCPM2Backend`: A placeholder engine that is disabled until user installs proper dependencies [tests/test_engines.py:30-50]().

  - Others include `MossTTSNanoBackend`, `KittenTTSBackend`, `MLXAudioBackend`.

- Callers should use `get_active_tts_backend()` to obtain the configured engine instead of importing engine classes directly [backend/services/tts_backend.py:1-162]().

- Engines expose `generate(text, voice_profile)` methods returning a 1-channel audio tensor.

---

## 3. GPU Pool and Job Execution

A VoiceStudio TTS generation request passes through these stages:

```mermaid
flowchart TD
  FE["Frontend / Renderer (Electron)"]
  BE["FastAPI Backend (generation.py)"]
  GPU["_ResilientGpuPool (model_manager.py)"]
  TTS["TTSBackend (tts_backend.py)"]
  HW["GPU Device (CUDA/MPS)"]

  FE -->|POST /generate| BE
  BE -->|run_on_gpu_pool_guarded()| GPU
  GPU -->|calls generate()| TTS
  TTS -->|uses PyTorch and GPU| HW
  GPU -->|returns audio tensor| BE
  BE -->|send WAV bytes| FE
```

- `run_on_gpu_pool_guarded()` wraps execution to guard against silent `StopIteration` errors from engines that use generators internally, preventing app hangs [backend/services/model_manager.py:135-146]().

- The GPU pool tracks VRAM usage and serializes jobs to prevent crashes on GPUs with limited memory (~5GB per job) [backend/services/model_manager.py:97-113]().

---

## 4. Failure Classification & Diagnostics

- Failures across the pipeline return structured, sanitized failure objects with guaranteed non-empty explanations, sanitized to remove tokens, keys, and home directory paths [backend/core/failure.py:1-135]()

- There are error "classes" identified by code strings like `GPU_OOM`, `NO_AUDIO_TRACK`, `MODEL_NOT_INSTALLED`, which map to user-visible hints in the UI [backend/core/failure.py:112-125]().

- Examples:

  - `NoAudioTrackError`: Raised if media input has no audio stream, e.g. silent videos [backend/core/failure.py:64-73]().

  - `InvalidMediaFileError`: Indicates corrupted or incomplete media preventing extraction [backend/core/failure.py:80-88]().

- The error classifier distinguishes OOM from network failures or missing files, ensuring proper user remediation [tests/test_generation_audio_guard.py:1-173]().

---

## 5. Additional Domain Terms

| Term                  | Description                                                                                                              | Code Reference                                    |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------|
| **Span**              | Time-aligned chunk of text in dubbing/audiobook pipelines, often linked to speaker diarization or voice tokens.          | longform_import.py, dub routes                    |
| **Voice Profile**     | A user-defined or cloned voice with associated metadata encoded as instruct strings and voice design states.             | generation.py:34-46, voice_profiles DB table     |
| **Archetype**          | Pre-generated voice design profile template, exposed via `/archetypes` API for user selection and modification.          | core/archetypes.py                                |
| **Instruct String**    | Text-based descriptor used to condition TTS engines to produce a certain voice style or identity.                         | omnivoice/utils/voice_design.py                   |
| **Worker**             | A remote or local computational node that executes TTS or ASR jobs, supports a capacity, deadlines, and failure reporting.| backend/worker/ (gRPC protocol)                   |
| **GPU Pool Slot**      | A reservation of VRAM for a GPU TTS job to prevent overcommit on a multijob GPU.                                           | services/model_manager.py:85-110                  |
| **Failure Class**      | Error code representing common failure causes with standardized remediation hints.                                        | core/failure.py:10-135                             |

---

## 6. Entity Mapping: Natural Language Terms to Code

### Voice Synthesis Components to Code Entities

```mermaid
graph TD
  VoiceProfile["Voice Profile (voice_profiles DB table)"]
  VDState["Voice Design State (vd_states, instruct strings)"]
  Archetype["Archetypes (core/archetypes.py)"]
  TTSBackend["TTS Backend (abstract base, services/tts_backend.py)"]
  GpuPool["GPU Pool (_ResilientGpuPool, model_manager.py)"]
  GenerateAPI["Generation API (generation.py)"]
  Failures["Failure classes (core/failure.py)"]

  "GenerateAPI" --> "GpuPool"
  "GenerateAPI" --> "TTSBackend"
  "TTSBackend" --> "VoiceProfile"
  "VoiceProfile" --> "VDState"
  "VoiceProfile" --> "Archetype"
  "GenerateAPI" --> "Failures"
```

### Worker & Remote Compute Components

```mermaid
graph TD
  Backend["FastAPI backend (backend/main.py)"]
  WorkerPool["Worker Pool (backend/worker with gRPC)"]
  RemoteWorker["Remote GPU Worker (gRPC worker_v1)"]
  Sidecar["Engine Sidecar Process"]
  TTSBackend["TTS Backend Adapter (services/tts_backend.py)"]
  
  Backend --> WorkerPool
  WorkerPool --> RemoteWorker
  Backend --> Sidecar
  Sidecar --> TTSBackend
```

---

# Summary

This glossary documents key domain concepts and their concrete implementations in the VoiceStudio codebase. The system balances modularity (sidecar engines, worker pool), robustness (failure classification), and flexibility (voice profiles, archetypes, instruct strings). The GPU pool and worker infrastructure ensure stable and scalable synthesis across a range of hardware setups.

---

## Sources

- [backend/services/model_manager.py:1-152]()
- [backend/services/tts_backend.py:1-162]()
- [backend/api/routers/generation.py:20-181]()
- [backend/core/failure.py:1-135]()
- [tests/test_generation_audio_guard.py:1-173]()
- [docs/features.yaml:1-100]()
- [CHANGELOG.md:11-64]()
- [README.md:1-137]()