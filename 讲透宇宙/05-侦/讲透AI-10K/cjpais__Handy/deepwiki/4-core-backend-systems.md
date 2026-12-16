<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 4 Core Backend Systems · fetched 2026-11-19 -->

# Core Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/managers/mod.rs](src-tauri/src/managers/mod.rs)

</details>



This page provides a high-level overview of Handy's core backend architecture, built around the **Manager Pattern**. The backend organizes subsystem logic into specialized managers that encapsulate distinct domains: audio recording, model management, transcription execution, and history persistence. Each manager is initialized during application startup [src-tauri/src/lib.rs:186-188](), wrapped in `Arc` for thread-safe shared ownership, stored in Tauri's managed state, and exposed to the frontend via Tauri commands.

For detailed documentation, refer to the child pages:
- **Manager Architecture**: [Manager Architecture](#4.1) — Details the Manager Pattern, `Arc`-wrapped state, and Tauri dependency injection.
- **Audio Recording Manager**: [Audio Recording Manager](#4.2) — Documents `AudioRecordingManager`, microphone streams, VAD, state machine, and system mute control.
- **Model Manager**: [Model Manager](#4.3) — Explains model discovery, catalog seeding, download with resume, and custom models via `ModelManager`.
- **Transcription Manager**: [Transcription Manager](#4.4) — Details engine orchestration, streaming vs batch inference, and the idle watcher thread.
- **History Manager**: [History Manager](#4.5) — Documents SQLite-based history storage in `HistoryManager`, audio/transcript persistence, and retention policies.

Sources: [src-tauri/src/lib.rs:1-188](), [src-tauri/src/managers/mod.rs:1-7]()

---

## Manager Pattern Overview

Handy encapsulates major subsystems within self-contained manager structs located under `src-tauri/src/managers/`. These structs share common architectural traits:
- **`Arc`-Wrapped**: Wrapped in atomic reference counting (`Arc`) to allow concurrent access across worker threads, async tasks, and command handlers [src-tauri/src/lib.rs:35-40]().
- **Tauri State Integration**: Injected into Tauri's state container using `app.manage(Arc::new(...))` during application setup [src-tauri/src/lib.rs:186-188]().
- **Command Dispatch**: Commands defined in Tauri modules access managers via `app_handle.state::<Arc<ModelManager>>()` or similar state declarations [src-tauri/src/lib.rs:164-182]().

### Initialization Sequence

Core managers are instantiated and registered in `initialize_core_logic` or directly within the Tauri setup hook in `src-tauri/src/lib.rs` [src-tauri/src/lib.rs:186-188]().

| Step | Manager Struct | Module Path | Responsibility |
|------|----------------|-------------|----------------|
| 1 | `ModelManager` | `crate::managers::model::ModelManager` | Discovers local models, seeds model catalog, manages storage paths [src-tauri/src/lib.rs:37]() |
| 2 | `TranscriptionManager` | `crate::managers::transcription::TranscriptionManager` | Orchestrates inference engines, accelerators, and idle unloading [src-tauri/src/lib.rs:38]() |
| 3 | `AudioRecordingManager` | `crate::managers::audio::AudioRecordingManager` | Controls input stream capture, VAD pipeline, and recording states [src-tauri/src/lib.rs:35]() |
| 4 | `HistoryManager` | `crate::managers::history::HistoryManager` | Manages SQLite database connections, transcript logs, and retention policies [src-tauri/src/lib.rs:36]() |

Sources: [src-tauri/src/lib.rs:35-40](), [src-tauri/src/managers/mod.rs:1-7]()

---

## Core Managers Summary

### Audio Recording Manager
The `AudioRecordingManager` struct handles audio capture via underlying device streams, running Voice Activity Detection (VAD) to segment user speech and routing audio blocks into the transcription pipeline. For full details, see [Audio Recording Manager](#4.2).

Sources: [src-tauri/src/managers/audio::AudioRecordingManager]()

### Model Manager
The `ModelManager` struct controls the lifecycle of GGUF and Whisper/ORT model binaries. It handles catalog synchronization, download queues with resume capabilities, extraction, and verification. For full details, see [Model Manager](#4.3).

Sources: [src-tauri/src/managers/model::ModelManager]()

### Transcription Manager
The `TranscriptionManager` struct manages speech-to-text inference backends. It handles model loading/unloading based on `ModelUnloadTimeout` settings [src-tauri/src/settings.rs:135-145](), executes batch or streaming inference, and coordinates post-processing. For full details, see [Transcription Manager](#4.4).

Sources: [src-tauri/src/managers/transcription::TranscriptionManager]()

### History Manager
The `HistoryManager` struct provides SQLite persistence for recorded audio paths, raw transcript strings, and metadata, enforcing retention policies like `RecordingRetentionPeriod` [src-tauri/src/settings.rs:193-199](). For full details, see [History Manager](#4.5).

Sources: [src-tauri/src/managers/history::HistoryManager]()

---

## System Interaction Diagrams

### Code Entity Space: Initialization and State Flow
This diagram maps backend initialization functions to their respective `tauri::State` containers, illustrating how `Arc`-wrapped managers are exposed across the application.

```mermaid
graph TD
    subgraph Initialization["Initialization src-tauri/src/lib.rs"]
        Init[ "initialize_core_logic(app_handle)" ]
        MM[ "ModelManager::new()" ]
        TM[ "TranscriptionManager::new()" ]
        ARM[ "AudioRecordingManager::new()" ]
        HM[ "HistoryManager::new()" ]
        Manage[ "app_handle.manage(Arc::new(...))" ]
    end

    subgraph TauriState["Tauri Managed State Container"]
        S_MM[ "State<Arc<ModelManager>>" ]
        S_TM[ "State<Arc<TranscriptionManager>>" ]
        S_ARM[ "State<Arc<AudioRecordingManager>>" ]
        S_HM[ "State<Arc<HistoryManager>>" ]
    end

    Init --> MM
    Init --> TM
    Init --> ARM
    Init --> HM

    MM --> Manage
    TM --> Manage
    ARM --> Manage
    HM --> Manage

    Manage --> S_MM
    Manage --> S_TM
    Manage --> S_ARM
    Manage --> S_HM
```
Sources: [src-tauri/src/lib.rs:35-40]()

### Code Entity Space: Frontend-to-Backend Command Routing
This diagram traces invocation paths from the TypeScript frontend bindings to Rust backend command handlers and their underlying manager targets.

```mermaid
graph LR
    subgraph Frontend["Frontend Bindings src/bindings.ts"]
        Cmd[ "commands.changeShortcutActivationSetting()" ]
    end

    subgraph TauriCommand["Tauri Command Layer src-tauri/src/shortcut/mod.rs"]
        RustCmd[ "change_shortcut_activation_setting()" ]
    end

    subgraph SettingsLayer["State and Settings src-tauri/src/settings.rs"]
        Settings[ "settings::get_settings()" ]
    end

    Cmd -- "TAURI_INVOKE" --> RustCmd
    RustCmd --> Settings
```
Sources: [src/bindings.ts:24-30](), [src-tauri/src/shortcut/mod.rs:111-173]()

---

## Settings Integration

Backend managers rely on persistent user configurations managed by `src-tauri/src/settings.rs` and synchronized with the frontend via `src/stores/settingsStore.ts`.

| Setting Field | Type / Enum | Consuming Manager / Subsystem |
|---------------|-------------|-------------------------------|
| `model_unload_timeout` | `ModelUnloadTimeout` [src-tauri/src/settings.rs:136-146]() | `TranscriptionManager` [src-tauri/src/managers/transcription::TranscriptionManager]() |
| `recording_retention_period`| `RecordingRetentionPeriod` [src-tauri/src/settings.rs:193-199]() | `HistoryManager` [src-tauri/src/managers/history::HistoryManager]() |
| `selected_microphone` | `String` | `AudioRecordingManager` [src-tauri/src/managers/audio::AudioRecordingManager]() |
| `keyboard_implementation` | `KeyboardImplementation` [src-tauri/src/settings.rs:203-206]() | `shortcut::init_shortcuts()` [src-tauri/src/shortcut/mod.rs:33-56]() |

Sources: [src-tauri/src/settings.rs:135-207](), [src/stores/settingsStore.ts:85-165]()

---

