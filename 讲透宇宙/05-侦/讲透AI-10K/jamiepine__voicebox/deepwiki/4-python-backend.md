<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 4 Python Backend · fetched 2026-11-19 -->

# Python Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/ServerSettings/ModelManagement.tsx](app/src/components/ServerSettings/ModelManagement.tsx)
- [app/src/lib/api/client.ts](app/src/lib/api/client.ts)
- [app/src/lib/api/types.ts](app/src/lib/api/types.ts)
- [backend/README.md](backend/README.md)
- [backend/STYLE_GUIDE.md](backend/STYLE_GUIDE.md)
- [backend/app.py](backend/app.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/services/__init__.py](backend/services/__init__.py)
- [backend/utils/cache.py](backend/utils/cache.py)

</details>



The Voicebox backend is a high-performance **FastAPI** application designed to orchestrate local inference for multiple Text-to-Speech (TTS) and Speech-to-Text (STT) engines. It manages the lifecycle of heavy machine learning models, handles concurrent generation requests via a serialized task queue, and provides a persistent storage layer for voice profiles and generation history. It is designed to run either as a standalone server or as a sidecar managed by the Tauri desktop application [backend/main.py:1-5]().

## Architecture Overview

The backend follows a service-oriented architecture where the FastAPI routes act as a thin interface over a dedicated service layer. This separation ensures that complex logic—such as GPU memory management and audio post-processing—is isolated from the HTTP request handling [backend/app.py:111-116]().

### System Map: Request to Code Entity
The following diagram maps high-level system components to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "API Layer (FastAPI)"
        A["app_factory [backend/app.py]"] --> B["register_routers [backend/routes/__init__.py]"]
        B --> C["Pydantic_Models [backend/models.py]"]
    end

    subgraph "Service Layer"
        B --> D["tts_service [backend/services/tts.py]"]
        B --> E["profile_service [backend/services/profiles.py]"]
        B --> F["task_queue [backend/services/task_queue.py]"]
        B --> LLM["llm_service [backend/services/llm.py]"]
    end

    subgraph "Infrastructure"
        D --> G["TTSBackend_Protocol [backend/backends/__init__.py]"]
        E --> H["SQLAlchemy_ORM [backend/database.py]"]
        F --> I["asyncio_worker_loop"]
    end

    subgraph "Storage Space"
        H --> J[("voicebox.db SQLite")]
        G --> K["HF_HUB_CACHE"]
        D --> L["generations_dir"]
        LLM --> M["llm_cache"]
    end
```
**Sources:** [backend/app.py:130-174](), [backend/main.py:38-45](), [backend/models.py:1-13]()

---

## Core Subsystems

### FastAPI Application and Routes
The application is initialized via a factory function `create_app` in `backend/app.py`. It includes comprehensive CORS configuration to support both local development and native Tauri environments [backend/app.py:177-181](). The server exposes a REST API surface for all core features including generation, profiles, and hardware management.

Key route modules include:
*   `generations`: Orchestrates TTS requests using `GenerationRequest` [backend/models.py:79-102]().
*   `profiles`: Manages voice identities via `VoiceProfileCreate` [backend/models.py:15-29]().
*   `models`: Handles HuggingFace model downloads and status monitoring [app/src/components/ServerSettings/ModelManagement.tsx:154-161]().
*   `health`: Provides detailed hardware telemetry and server status [backend/routes/health.py:56-191]().

For details, see [FastAPI Application and Routes](#4.1).

### Generation Service and Task Queue
To prevent VRAM exhaustion and race conditions on the GPU, Voicebox uses a serial asyncio task queue. All generation requests are wrapped in a task and executed one-by-one [backend/app.py:115-115](). The service supports real-time status updates and handles complex long-form text splitting with crossfading between chunks [backend/models.py:93-98]().

For details, see [Generation Service and Task Queue](#4.2).

### Voice Profile Service
Voice profiles are the central entity for managing "who" is speaking. This service manages the association between a profile and its reference audio samples, custom effects chains, and engine-specific metadata [backend/models.py:31-52](). It handles the logic for `cloned`, `preset`, and `designed` voice types [backend/models.py:23-23]().

For details, see [Voice Profile Service](#4.3).

### Database Layer
Voicebox uses **SQLAlchemy** with a SQLite backend for persistence [backend/main.py:38-45](). The schema includes models for voice profiles, generations, and story timelines. Database initialization and migrations are handled at startup [backend/main.py:38-38]().

For details, see [Database Layer](#4.4).

### Audio Utilities and Effects
The backend includes a robust audio processing pipeline. This includes:
*   **Preprocessing**: Resampling and normalizing reference audio for cloning [backend/backends/base.py:203-218]().
*   **Post-processing**: Applying user-defined `EffectConfig` chains (reverb, EQ, compression) to generated speech [backend/models.py:100-102]().
*   **Caching**: Aggressive caching of encoded voice prompts to speed up repeated generations [backend/utils/cache.py:77-93]().

For details, see [Audio Utilities and Effects Service](#4.5).

### MCP Server
Voicebox implements a **FastMCP** server mounted at `/mcp` [backend/app.py:170-171](). This allows external tools to consume Voicebox capabilities like `voicebox.speak` and `voicebox.transcribe`. It binds clients via `ClientIdMiddleware` [backend/app.py:168-168]().

For details, see [MCP Server](#4.6).

### LLM Service and Personality Engine
The backend integrates a local LLM (Qwen3) to handle personality-driven text rewriting and STT refinement [backend/models.py:185-191](). This service allows profiles to "compose" text in-character or "refine" messy transcripts into clean prose [app/src/lib/api/client.ts:142-146]().

For details, see [LLM Service and Personality Engine](#4.7).

---

## Hardware and Backend Detection

Voicebox automatically detects the best available hardware accelerator at runtime. It specifically handles environment configuration for AMD GPUs (ROCm) by detecting `gfx` versions via `rocminfo` to set `HSA_OVERRIDE_GFX_VERSION` where necessary [backend/app.py:45-94]().

### Backend Compatibility Matrix
| Platform | Detection Mechanism | Primary Device |
| :--- | :--- | :--- |
| **macOS (Apple Silicon)** | `backend_type == "mlx"` | Metal [backend/routes/health.py:112-113]() |
| **Windows / Linux (NVIDIA)** | `torch.cuda.is_available()` | CUDA [backend/routes/health.py:105-109]() |
| **Windows / Linux (AMD)** | `torch.version.hip` | ROCm [backend/routes/health.py:106-107]() |
| **Intel Arc** | `ipex.xpu.is_available()` | XPU [backend/routes/health.py:114-115]() |
| **Windows (Universal)** | `torch_directml` | DirectML [backend/routes/health.py:116-117]() |

**Sources:** [backend/app.py:45-105](), [backend/routes/health.py:62-118](), [backend/backends/base.py:80-126]()

---

## Data Management

The backend requires a data directory to store its SQLite database, generated audio files, and voice profile avatars. This path is configured via the `--data-dir` CLI argument [backend/main.py:28-32]().

```mermaid
graph LR
    subgraph "Data Directory [VOICEBOX_DATA_DIR]"
        DB["voicebox.db"]
        P["/profiles"]
        G["/generations"]
        C["/cache"]
        CAP["/captures"]
    end
    
    P --> P1["avatars/"]
    P --> P2["samples/"]
    G --> G1["*.wav"]
    C --> C1["*.prompt"]
    CAP --> CAP1["*.wav"]
```

| Component | Purpose |
| :--- | :--- |
| `voicebox.db` | Primary SQLite persistence [backend/main.py:38-38](). |
| `/profiles` | Storage for voice reference samples and profile avatars [backend/routes/health.py:202-202](). |
| `/generations` | Output directory for all synthesized audio [backend/routes/health.py:200-200](). |
| `/cache` | Persistent disk cache for encoded voice prompts [backend/utils/cache.py:92-93](). |
| `/captures` | Storage for system audio recordings and dictation [backend/routes/health.py:201-201](). |

**Sources:** [backend/main.py:28-37](), [backend/routes/health.py:199-204](), [backend/utils/cache.py:64-67]()

---

