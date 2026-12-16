<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · page 9 Studio Backend · fetched 2026-11-19 -->

# Studio Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [studio/backend/auth/__init__.py](studio/backend/auth/__init__.py)
- [studio/backend/auth/authentication.py](studio/backend/auth/authentication.py)
- [studio/backend/auth/hashing.py](studio/backend/auth/hashing.py)
- [studio/backend/auth/storage.py](studio/backend/auth/storage.py)
- [studio/backend/main.py](studio/backend/main.py)
- [studio/backend/models/__init__.py](studio/backend/models/__init__.py)
- [studio/backend/models/auth.py](studio/backend/models/auth.py)
- [studio/backend/models/users.py](studio/backend/models/users.py)
- [studio/backend/routes/__init__.py](studio/backend/routes/__init__.py)
- [studio/backend/routes/auth.py](studio/backend/routes/auth.py)
- [studio/backend/routes/llama_compat.py](studio/backend/routes/llama_compat.py)
- [studio/backend/tests/test_desktop_auth.py](studio/backend/tests/test_desktop_auth.py)
- [studio/backend/tests/test_keyless_admission_fast_path.py](studio/backend/tests/test_keyless_admission_fast_path.py)
- [studio/backend/tests/test_keyless_api_access.py](studio/backend/tests/test_keyless_api_access.py)
- [studio/backend/tests/test_llama_compat_routes.py](studio/backend/tests/test_llama_compat_routes.py)
- [studio/backend/tests/test_middleware.py](studio/backend/tests/test_middleware.py)
- [studio/backend/tests/test_mlx_completions_apple.py](studio/backend/tests/test_mlx_completions_apple.py)
- [studio/backend/utils/keyless_api_access.py](studio/backend/utils/keyless_api_access.py)
- [studio/backend/utils/upload_limits.py](studio/backend/utils/upload_limits.py)

</details>



The Studio Backend is the AGPLv3-licensed web service layer of Unsloth Studio, providing a FastAPI server (`studio/backend/main.py`) with subprocess-based orchestration for training, inference, and export operations [studio/backend/main.py:1-3](). This architecture isolates heavy machine learning workloads into dedicated Python interpreters to guarantee transformers version isolation, fault tolerance, and GPU memory safety.

For details on the core Unsloth library (Apache 2.0 license), see [Core Library Architecture](#3). For CLI integration, see [CLI Commands](#10.1). For frontend client integration, see [Frontend Architecture](#10.2).

---

## Architecture Overview

The backend is built around a FastAPI application assembled in `studio/backend/main.py`. At startup, the server configures critical environment variables, suppresses non-critical python warnings, enforces `CUDA_DEVICE_ORDER=PCI_BUS_ID` so torch indices match `nvidia-smi`, and sets up ROCm environment experimental flags [studio/backend/main.py:14-22](). It normalizes PyTorch allocator configurations via `utils.allocator_conf` and manages Windows code page re-encoding for safe terminal output [studio/backend/main.py:33-52]().

On Windows systems, the backend injects ROCm binary directories using `os.add_dll_directory()` before any PyTorch imports to locate `amdhip64.dll` and configures `PATH` for `hipinfo.exe` [studio/backend/main.py:130-183](). State persistence, authentication credentials, and training/chat histories are managed through SQLite databases [studio/backend/auth/storage.py:27]().

### Diagram: Studio Backend System Architecture

```mermaid
graph TB
    subgraph "FastAPI_Main_Process"
        API["FastAPIApp studio/backend/main.py"]
        AuthRouter["AuthRouter studio/backend/routes/auth.py"]
        InferenceRouter["InferenceRouter studio/backend/routes/inference.py"]
        TrainingRouter["TrainingRouter studio/backend/routes/training.py"]
        ExportRouter["ExportRouter studio/backend/routes/export.py"]
    end

    subgraph "Storage_And_Security_Layer"
        AuthStorage["StorageLayer studio/backend/auth/storage.py"]
        AuthModule["Authentication studio/backend/auth/authentication.py"]
        KeylessPolicy["KeylessPolicy studio/backend/utils/keyless_api_access.py"]
    end

    API --> AuthRouter
    API --> InferenceRouter
    API --> TrainingRouter
    API --> ExportRouter
    AuthRouter --> AuthStorage
    AuthRouter --> AuthModule
    InferenceRouter --> KeylessPolicy
```

**Figure:** FastAPI routing assembly and security integration across backend modules.

Sources:
[studio/backend/main.py:14-52](),
[studio/backend/main.py:130-183](),
[studio/backend/auth/storage.py:27]()

---

## Subprocess Orchestration Pattern

Long-running or memory-intensive tasks (such as model training, heavy GGUF conversion, or worker serving) are offloaded to dedicated subprocesses spawned with `mp.get_context("spawn")`. This ensures that CUDA contexts are not shared across incompatible frameworks and memory leaks are mitigated by process termination.

### Diagram: Subprocess Orchestration Workflow

```mermaid
sequenceDiagram
    participant API as "FastAPIRoute studio/backend/routes/"
    participant Main as "StudioBackend main.py"
    participant Worker as "WorkerSubprocess studio/backend/worker.py"

    API->>Main: "Trigger task execution request"
    Main->>Worker: "Spawn process (multiprocessing.spawn)"
    Worker->>Worker: "Initialize environment & allocator config"
    Worker->>Worker: "Load model weights & run ML task"
    Worker->>Main: "Stream progress and events via mp.Queue"
    Main->>API: "Return execution status / SSE stream"
```

**Figure:** Subprocess orchestration life cycle between FastAPI routes and isolated workers.

Sources:
[studio/backend/main.py:14-79]()

---

## Authentication, Security, and Middleware

Studio provides a local-first authentication system backed by SQLite credential storage [studio/backend/auth/storage.py:27](), PBKDF2 hashing, and JWT session management [studio/backend/auth/authentication.py:31-33](). The application enforces strict request body size limits via `MaxBodyMiddleware` [studio/backend/tests/test_middleware.py:41-56]() and supports keyless API access modes (`inference` or `full`) governed by `utils.keyless_api_access` [studio/backend/utils/keyless_api_access.py:16-23]().

First-boot scenarios generate a bootstrap password using `diceware` passphrases persisted in `.bootstrap_password` [studio/backend/auth/storage.py:34-135](), which is automatically cleared upon successful password updates.

Sources:
[studio/backend/auth/storage.py:27-135](),
[studio/backend/auth/authentication.py:31-33](),
[studio/backend/tests/test_middleware.py:41-56](),
[studio/backend/utils/keyless_api_access.py:16-23]()

---

## Child Pages

For detailed, component-level documentation of the Studio Backend, see the following child pages:

- [Backend Architecture Overview](#9.1) — Subprocess isolation, FastAPI app assembly (`main.py`/`run.py`), middleware, `mp.Queue` orchestration, storage roots, SQLite storage and logging
- [Training Backend and Orchestration](#9.2) — `TrainingBackend`, worker subprocess, event queue streaming, dataset preprocessing, resume, training history persistence, diffusion LoRA/DiT training services
- [Inference Backend (Transformers, MLX and GGUF)](#9.3) — `InferenceOrchestrator`/worker, MLX backend, `LlamaCppBackend` and llama server args, GPU placement, admission control, context compaction, grammar constraints, Anthropic/OpenAI compatibility
- [Export Backend](#9.4) — `ExportBackend` and `ExportOrchestrator`, GGUF conversion subprocess, merged/LoRA export modes, hub upload
- [Model Configuration and Detection](#9.5) — `model_config.py` utilities, VLM/audio/embedding detection, GGUF variant selection and metadata, canonical name mapping, hardware probing and VRAM estimation
- [Authentication and Security](#9.6) — SQLite credential storage, JWT sessions, PBKDF2 hashing, bootstrap/terminal password flow, keyless API access, Cloudflare tunnel gating
- [Speech-to-Text and Audio Features](#9.7) — Whisper-based dictation sidecars (transformers, whisper.cpp, mtmd), `audio.cpp` TTS/music models, audio gallery, STT model management and update pipeline
- [Image and Video Generation Backend](#9.8) — Overview of the Studio diffusion/video inference system and engine routing; links to child pages on memory planning, acceleration, and quantization
- [Tool Calling, Sandboxing and Agentic Loops](#9.9) — Backend tool registry (web search, Python, terminal), `tool_loop_controller` and `studio_tool_loop`, safetensors agentic loop, tool call parsing/healing, OS sandbox (Linux/macOS/Windows) and permission gates
- [External Providers and Web Fetching](#9.10) — `external_provider.py` and providers registry, provider capabilities and allowlists, API-key storage, OpenAI/Anthropic/Gemini passthrough, HTML-to-Markdown web fetch, API monitor
- [Decision Models and SystemOne Runtime](#9.11) — laya/clef runtimes, unsloth decision model (`decision.py`, `decision_mlx`), decision trainer, native worker and serving routes

---

