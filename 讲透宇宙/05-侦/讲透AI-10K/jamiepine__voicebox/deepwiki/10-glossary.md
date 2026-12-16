<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [app/src/components/ServerSettings/ModelManagement.tsx](app/src/components/ServerSettings/ModelManagement.tsx)
- [app/src/lib/api/client.ts](app/src/lib/api/client.ts)
- [app/src/lib/api/types.ts](app/src/lib/api/types.ts)
- [backend/app.py](backend/app.py)
- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/server.py](backend/server.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/cache.py](backend/utils/cache.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)
- [docs/content/docs/overview/quick-start.mdx](docs/content/docs/overview/quick-start.mdx)
- [landing/src/app/download/[platform]/route.ts](landing/src/app/download/[platform]/route.ts)
- [landing/src/app/download/page.tsx](landing/src/app/download/page.tsx)
- [tauri/src-tauri/Cargo.lock](tauri/src-tauri/Cargo.lock)
- [tauri/src-tauri/src/main.rs](tauri/src-tauri/src/main.rs)

</details>



This page provides a comprehensive reference for the domain-specific terminology, technical jargon, and architectural concepts used within the Voicebox codebase. It serves as a bridge between high-level synthesis concepts and the specific implementation details found in the Rust, Python, and TypeScript layers.

## System Architecture Overview

Voicebox operates as a multi-process desktop application. The frontend (React) communicates with a local backend (FastAPI) via a REST API and Server-Sent Events (SSE). The backend is managed as a sidecar by Tauri.

### Component Mapping

The following diagram bridges natural language concepts to their specific code entities.

**Diagram: "System Entity Mapping"**
```mermaid
graph TD
    subgraph "Frontend_(@voicebox/app)"
        A["UI State"] -- "Zustand" --> B["generationStore"]
        C["API Calls"] -- "Fetch" --> D["apiClient"]
        J["Form Logic"] -- "Hook" --> K["useGenerationForm"]
    end

    subgraph "Backend_(FastAPI)"
        D -- "HTTP/SSE" --> E["FastAPI_App"]
        E -- "Task Queue" --> F["run_generation"]
        F -- "Protocol" --> G["TTSBackend"]
    end

    subgraph "Storage_&_Sidecars"
        E -- "SQLAlchemy" --> H["SQLite_database"]
        F -- "File System" --> I["Audio Cache / Data Dir"]
        L["Tauri Shell"] -- "Spawn" --> M["voicebox-server binary"]
    end

    B["app/src/stores/generationStore.ts"]
    D["app/src/lib/api/client.ts"]
    E["backend/app.py"]
    G["backend/backends/base.py"]
    H["backend/database.py"]
    K["app/src/lib/hooks/useGenerationForm.ts"]
    M["tauri/src-tauri/src/main.rs"]
```
Sources: [app/src/lib/api/client.ts:73-77](), [backend/main.py:10-12](), [tauri/src-tauri/src/main.rs:124-125](), [backend/database.py:1-20]()

---

## Core Domain Terms

### TTS Engine / Backend
A "Backend" in Voicebox refers to a specific implementation of a Text-to-Speech model. All engines must implement the `TTSBackend` protocol.
*   **Implementation:** Backends are located in `backend/backends/` [backend/backends/__init__.py:1-10]().
*   **Examples:** `MLXTTSBackend` for Apple Silicon [backend/backends/mlx_backend.py:25-27](), `PyTorchTTSBackend` for CUDA/CPU [backend/backends/pytorch_backend.py:26-28](), and `QwenCustomVoiceBackend` for preset speakers [backend/backends/qwen_custom_voice_backend.py:1-15]().

### Voice Profile
A user-defined identity used for synthesis. It encapsulates reference audio (samples), engine-specific settings, and default effects.
*   **Data Model:** Defined in `VoiceProfile` and `VoiceProfileCreate` models [backend/models.py:15-54]().
*   **Components:** Includes `ProfileSample` objects which are the raw WAV files used for zero-shot cloning [backend/models.py:55-78]().

### Generation & Versioning
A "Generation" represents a single request to synthesize text. To support non-destructive editing and "re-rolling," each Generation can have multiple versions.
*   **Workflow:** When a user clicks "Regenerate," the system creates a new version while maintaining the history [backend/models.py:105-128]().
*   **Storage:** The `GenerationResponse` model tracks metadata, while `GenerationVersionResponse` links to the specific audio file and settings used [backend/models.py:91-100]().

### Sidecar
In the context of Tauri, the "Sidecar" is the standalone Python server binary (`voicebox-server`).
*   **Lifecycle:** Tauri manages the startup and shutdown of these processes, including a watchdog mechanism to ensure the server dies if the parent app crashes [backend/server.py:114-125]().
*   **Build:** Created using PyInstaller via `build_binary.py` [backend/server.py:1-6]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events. Used to stream real-time generation progress from Python to React. | `backend/routes/generations.py` |
| **Zero-Shot** | Cloning a voice using a reference sample it has never seen before, without specific fine-tuning. | `backend/backends/mlx_backend.py:115-120` |
| **MLX** | Apple's machine learning framework optimized for Silicon (M1/M2/M3) chips. | `backend/backends/mlx_backend.py:2-3` |
| **CUDA** | NVIDIA's parallel computing platform. Used for GPU acceleration on Windows/Linux. | `backend/backends/pytorch_backend.py:35-37` |
| **ROCm** | AMD's open-source software platform for GPU computing. | `backend/server.py:54-55` |
| **MCP** | Model Context Protocol. A standard for connecting AI agents to Voicebox tools. | `app/src/lib/api/types.ts:51-53` |
| **Paralinguistic** | Non-verbal vocalizations like `[laugh]` or `[sigh]` supported by Chatterbox Turbo. | `app/src/components/ServerSettings/ModelManagement.tsx:64-65` |
| **Pill** | The floating overlay UI (Dictate window) that appears during voice input or agent speech. | `tauri/src-tauri/src/main.rs:23-25` |

---

## Audio Data Flow

The following diagram traces the path of a text string from the UI to a playable audio file.

**Diagram: "Text-to-Audio Pipeline"**
```mermaid
sequenceDiagram
    participant UI as "FloatingGenerateBox"
    participant Form as "useGenerationForm"
    participant API as "apiClient"
    participant Srv as "FastAPI_(run_generation)"
    participant Eng as "TTS_Engine_(TTSBackend)"
    participant DB as "SQLAlchemy_Models"

    UI->>Form: "Submit(text, profile_id)"
    Form->>API: "POST /generations"
    API->>Srv: "Trigger Task Queue"
    Srv->>DB: "Create Generation Record"
    Srv->>Eng: "Synthesize(text, samples)"
    Eng-->>Srv: "WAV file path"
    Srv->>DB: "Update Status: completed"
    Srv->>API: "SSE: complete"
    API->>UI: "Toast: Success"
```
Sources: [app/src/lib/api/client.ts:254-257](), [backend/models.py:79-103](), [backend/main.py:10-12](), [app/src/lib/api/types.ts:68-89]()

---

## Build & Distribution Terms

### PyInstaller Bundling
The process of turning the Python backend into a native executable.
*   **Frozen Build:** The backend detects if it is running in a frozen state to adjust paths for espeak-ng data [backend/server.py:38-42]().
*   **Watchdog:** A thread that monitors the parent process ID (PID) and shuts down the server if the parent is no longer alive [backend/server.py:176-181]().

### Data Directory
The local folder where Voicebox stores the SQLite database, downloaded models, and generated WAV files.
*   **Config:** Managed via `backend/config.py` and passed as an argument to the server [backend/main.py:28-32]().

### Offline Patch
A mechanism to prevent HuggingFace Transformers from attempting to reach the internet when models are already cached, ensuring "local-first" privacy.
*   **Implementation:** Found in `backend/utils/hf_offline_patch.py` and applied during backend initialization [backend/backends/mlx_backend.py:13-19]().

### Chord
A key combination (e.g., a combination of modifiers) used to trigger global dictation or other system-wide shortcuts.
*   **Monitoring:** Rust handles global hotkey monitoring [tauri/src-tauri/src/main.rs:10-11]().
*   **Defaults:** Default chords are defined for push-to-talk and toggle-to-talk in the Pydantic models [backend/models.py:9-12]().

Sources: [backend/main.py:1-45](), [backend/server.py:1-120](), [backend/models.py:1-224](), [tauri/src-tauri/src/main.rs:1-125](), [app/src/lib/api/client.ts:1-100]()