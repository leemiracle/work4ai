<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 3 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



## Purpose and Scope

This page provides a high-level view of Handy's architecture, including Tauri integration, frontend-backend communication, and major system components. As a parent architecture page, it outlines the broad structure of the application and links to detailed child pages for specific subsystems.

For detailed technical breakdowns of individual subsystems, refer to the following child pages:
- **Application Initialization and Lifecycle**: Citing startup sequences, CLI parsing, plugin registration, and shutdown handling in [Application Entry Point and Lifecycle](#3.1).
- **Frontend Architecture**: Detailing the React/TypeScript structure, Vite bundling, Zustand state management, and Tauri plugin integration in [Frontend Architecture](#3.2).
- **Backend Architecture**: Describing the Rust backend organization, the Manager Pattern, Tauri command systems, capabilities, and the engine supervisor in [Backend Architecture](#3.3).
- **Audio Processing Pipeline**: Documenting microphone input capture, Voice Activity Detection (VAD), transcription inference, and `audio_toolkit` modules in [Audio Processing Pipeline](#3.4).
- **Platform-Specific Features**: Explaining OS-specific implementations for macOS, Linux, and Windows, including overlay windows, secure input, clamshell mode, WebKit rendering policies, and code signing in [Platform-Specific Features](#3.5).

Sources: [src-tauri/src/lib.rs:1-35](), [README.md:1-32]()

## Technology Stack

Handy combines a native Rust asynchronous backend with a modern web-based frontend via Tauri 2.x. 

| Layer | Technologies / Libraries | Code Reference / Role |
|-------|-------------------------|------------------------|
| **Frontend UI** | React 18, TypeScript, Tailwind CSS 4, Vite 6 | User interface, settings views, and onboarding flows [AGENTS.md:76-85]() |
| **State & i18n** | Zustand, react-i18next | Client-side reactive state synchronization [src/stores/settingsStore.ts:1-30]() |
| **IPC Bridge** | Tauri 2.x, tauri-specta | Type-safe inter-process communication bindings [src/bindings.ts:1-15]() |
| **Backend Core** | Rust (stable), Tokio async runtime | System orchestration, background workers, and thread management [src-tauri/src/main.rs:21-30]() |
| **Audio & VAD** | cpal, handy-recorder, vad-rs (Silero VAD) | Hardware microphone capture, resampling, and activity filtering [AGENTS.md:107-114]() |
| **ML Inference** | transcribe-cpp, transcribe-rs | Local speech-to-text execution (Whisper, Parakeet) via GGUF/GGML [AGENTS.md:107-114]() |
| **Persistence** | tauri-plugin-store, SQLite | Settings configuration persistence and transcription history storage [src-tauri/src/lib.rs:43-47]() |

Sources: [AGENTS.md:54-114](), [src-tauri/src/main.rs:21-30]()

## System Architecture Layers

The diagram below bridges natural language subsystem descriptions to exact code entities within the repository, illustrating how user-facing interfaces and backend managers interact across the Tauri IPC boundary.

```mermaid
graph TB
    subgraph "FrontendSpace"
        AppTSX["App.tsx"]
        SettingsStore["src/stores/settingsStore.ts"]
        Bindings["src/bindings.ts"]
    end
    
    subgraph "IpcBridgeSpace"
        TauriInvoke["TAURI_INVOKE"]
        TauriEvents["tauri::Emitter"]
    end
    
    subgraph "BackendCoreSpace"
        LibRS["src-tauri/src/lib.rs"]
        AudioMgr["AudioRecordingManager<br/>managers/audio.rs"]
        ModelMgr["ModelManager<br/>managers/model.rs"]
        TransMgr["TranscriptionManager<br/>managers/transcription.rs"]
        HistoryMgr["HistoryManager<br/>managers/history.rs"]
        SettingsRs["src-tauri/src/settings.rs"]
    end
    
    AppTSX --> SettingsStore
    SettingsStore --> Bindings
    Bindings --> TauriInvoke
    TauriInvoke --> LibRS
    LibRS --> TauriEvents
    TauriEvents --> AppTSX
    
    LibRS --> AudioMgr
    LibRS --> ModelMgr
    LibRS --> TransMgr
    LibRS --> HistoryMgr
    LibRS --> SettingsRs
```

Sources: [src-tauri/src/lib.rs:1-50](), [src/stores/settingsStore.ts:1-40](), [src/bindings.ts:7-25]()

## Inter-Process Communication (IPC) and Type Safety

Frontend-backend communication relies on Tauri's IPC subsystem. Commands invoked from the React frontend are routed to Rust command handlers registered in the backend, while asynchronous events flow from backend managers back to webview listeners.

To maintain strict type safety across the IPC boundary, Handy uses `tauri-specta`. Command signatures defined in Rust are automatically compiled into TypeScript definitions (`src/bindings.ts`), ensuring compile-time checking for frontend state setters and command parameters [src/bindings.ts:1-15](). Persistent configuration and state modifications flow reactively through Zustand stores, invoking backend commands that update Tauri managed states and write to disk via `tauri-plugin-store` [src/stores/settingsStore.ts:30-45]().

Sources: [src-tauri/src/lib.rs:35-45](), [src/bindings.ts:1-25](), [src/stores/settingsStore.ts:1-45]()

## Core Backend Systems and the Manager Pattern

The Rust backend is structured around the **Manager Pattern**, where distinct domains of responsibility are encapsulated in dedicated structs wrapped in `Arc` and managed via Tauri's managed state system (`app.manage()`) [AGENTS.md:95-97]().

The following diagram maps backend system concepts to their respective code entities and initialization flow within the codebase:

```mermaid
graph TB
    subgraph "EntrypointSpace"
        MainRs["src-tauri/main.rs"]
        LibRsSetup["src-tauri/src/lib.rs"]
    end
    
    subgraph "ManagerContainerSpace"
        AudioRecordingManager["AudioRecordingManager<br/>managers/audio.rs"]
        ModelManager["ModelManager<br/>managers/model.rs"]
        TranscriptionManager["TranscriptionManager<br/>managers/transcription.rs"]
        HistoryManager["HistoryManager<br/>managers/history.rs"]
        TranscriptionJobManager["TranscriptionJobManager<br/>managers/transcription_jobs.rs"]
    end
    
    subgraph "WorkerSupervisorSpace"
        EngineSupervisor["src-tauri/src/engine_supervisor.rs"]
    end
    
    MainRs --> LibRsSetup
    LibRsSetup --> AudioRecordingManager
    LibRsSetup --> ModelManager
    LibRsSetup --> TranscriptionManager
    LibRsSetup --> HistoryManager
    LibRsSetup --> TranscriptionJobManager
    
    TranscriptionManager --> EngineSupervisor
```

Sources: [src-tauri/src/main.rs:21-30](), [src-tauri/src/lib.rs:43-47](), [AGENTS.md:56-63]()

### Overview of Core Managers

- **Audio Recording Manager (`AudioRecordingManager`)**: Manages microphone input streams, CPAL integration, buffer sizing, and Voice Activity Detection (VAD) streaming feeds [src-tauri/src/lib.rs:43]().
- **Model Manager (`ModelManager`)**: Handles model discovery, catalog parsing, resumable downloads, and local model file verification [src-tauri/src/lib.rs:45]().
- **Transcription Manager (`TranscriptionManager`)**: Orchestrates speech-to-text engines, handles model loading/unloading timeouts, and coordinates batch or streaming inference [src-tauri/src/lib.rs:46]().
- **History Manager (`HistoryManager`)**: Interfaces with SQLite to persist transcriptions, audio payloads, and manage retention policies [src-tauri/src/lib.rs:44]().

Sources: [src-tauri/src/lib.rs:43-47](), [AGENTS.md:59-63]()

## Summary of Subsystems

For deeper technical implementation details, continue to the child pages:
1. **[Application Entry Point and Lifecycle](#3.1)**: [src-tauri/src/main.rs:1-30](), [src-tauri/src/lib.rs:100-167]()
2. **[Frontend Architecture](#3.2)**: [src/stores/settingsStore.ts:1-40](), [src/bindings.ts:7-30]()
3. **[Backend Architecture](#3.3)**: [src-tauri/src/lib.rs:43-47](), [src-tauri/src/shortcut/mod.rs:34-61]()
4. **[Audio Processing Pipeline](#3.4)**: [AGENTS.md:64-67](), [src-tauri/src/lib.rs:5]()
5. **[Platform-Specific Features](#3.5)**: [src-tauri/src/webkit_renderer.rs:20-50](), [src-tauri/build.rs:18-28]()

Sources: [src-tauri/src/lib.rs:1-35](), [AGENTS.md:54-114]()

---

