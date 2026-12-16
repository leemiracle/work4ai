<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/actions.rs](src-tauri/src/actions.rs)
- [src-tauri/src/clipboard.rs](src-tauri/src/clipboard.rs)
- [src-tauri/src/input.rs](src-tauri/src/input.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/managers/audio.rs](src-tauri/src/managers/audio.rs)
- [src-tauri/src/managers/transcription.rs](src-tauri/src/managers/transcription.rs)
- [src-tauri/src/paste_tx/macos.rs](src-tauri/src/paste_tx/macos.rs)
- [src-tauri/src/paste_tx/mod.rs](src-tauri/src/paste_tx/mod.rs)
- [src-tauri/src/paste_tx/windows.rs](src-tauri/src/paste_tx/windows.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src/components/settings/PasteMethod.tsx](src/components/settings/PasteMethod.tsx)
- [src/i18n/locales/de/translation.json](src/i18n/locales/de/translation.json)
- [src/i18n/locales/fr/translation.json](src/i18n/locales/fr/translation.json)
- [src/i18n/locales/it/translation.json](src/i18n/locales/it/translation.json)

</details>



This page defines codebase-specific terms, architectural patterns, abbreviations, and domain concepts used across the Handy project. It bridges natural language descriptions to specific Rust and TypeScript implementations.

## Core Architectural Terms

### Manager Pattern
The primary structural pattern used in the Rust backend to encapsulate state and logic for specific functional domains. Managers are wrapped in `Arc<T>` and registered as Tauri managed state during application bootstrap [src-tauri/src/lib.rs:35-38]().

*   `AudioRecordingManager`: Manages microphone streams, device selection, and VAD integration [src-tauri/src/managers/audio.rs:164-167]().
*   `TranscriptionManager`: Orchestrates speech-to-text engines, model loading, and the `StreamRouter` for live transcription output [src-tauri/src/managers/transcription.rs:179-180](), [src-tauri/src/managers/transcription.rs:121-127]().
*   `ModelManager`: Handles model discovery, catalog parsing, and resumable downloads from Hugging Face or direct URLs [src-tauri/src/managers/model.rs:61-82]().
*   `HistoryManager`: Manages SQLite database persistence for past transcripts and audio recordings [src-tauri/src/managers/history.rs:168-170]().

### Transcription Coordinator
A central orchestrating struct (`TranscriptionCoordinator`) that manages the high-level lifecycle of a transcription request, linking hardware shortcut triggers with audio processing and UI states [src-tauri/src/transcription_coordinator.rs](), [src-tauri/src/lib.rs:42-42](). It ensures coherence during cancellations and rapid session toggling via `notify_cancel` and `notify_processing_finished` [src-tauri/src/utils.rs:109-111](), [src-tauri/src/actions.rs:35-44]().

Sources: [src-tauri/src/lib.rs:35-38](), [src-tauri/src/managers/audio.rs:164-167](), [src-tauri/src/managers/transcription.rs:179-180](), [src-tauri/src/managers/transcription.rs:121-127](), [src-tauri/src/managers/model.rs:61-82](), [src-tauri/src/managers/history.rs:168-170](), [src-tauri/src/transcription_coordinator.rs](), [src-tauri/src/lib.rs:42-42](), [src-tauri/src/utils.rs:109-111](), [src-tauri/src/actions.rs:35-44]()

---

## Domain Concepts

### VAD (Voice Activity Detection)
Technology used to detect the presence or absence of human speech in an audio stream. Handy utilizes Silero VAD integrated via `vad-rs` to filter out background silence [src-tauri/src/managers/audio.rs:7-7](). 

*   Wrapped in `SmoothedVad` to provide debounce logic (onset and hangover padding) preventing premature cut-offs [src-tauri/src/managers/audio.rs:3-8]().
*   Distinguishes between offline and streaming hangover thresholds (`VAD_OFFLINE_HANGOVER_MS` and `VAD_STREAMING_HANGOVER_MS`) [src-tauri/src/managers/audio.rs:4-6]().

### Post-Processing
An optional pipeline phase where raw transcription text is refined, formatted, or translated using a Large Language Model (LLM) [src-tauri/src/actions.rs:121-205]().

*   Supports OpenAI-compatible endpoints, custom providers, and native Apple Intelligence on macOS (`aarch64`) [src-tauri/src/actions.rs:1-2](), [src-tauri/src/settings.rs:11-12]().
*   Enforces structured output parsing using a JSON schema field named `TRANSCRIPTION_FIELD` [src-tauri/src/actions.rs:113-113]().

### Model Unload Timeout
A resource management mechanism that automatically unloads heavy speech-to-text models from system memory and VRAM after a specified period of user inactivity.

*   Implemented via an idle watcher background thread inside `TranscriptionManager` [src-tauri/src/managers/transcription.rs:222-240]().
*   Configured through the `ModelUnloadTimeout` setting enum ranging from immediate unloading to one-hour delays [src-tauri/src/settings.rs:20-21]().

Sources: [src-tauri/src/managers/audio.rs:3-8](), [src-tauri/src/managers/audio.rs:4-6](), [src-tauri/src/managers/audio.rs:7-7](), [src-tauri/src/actions.rs:1-2](), [src-tauri/src/actions.rs:113-113](), [src-tauri/src/actions.rs:121-205](), [src-tauri/src/settings.rs:11-12](), [src-tauri/src/settings.rs:20-21](), [src-tauri/src/managers/transcription.rs:222-240]()

---

## System Integration Terms

### Input Simulation
The mechanism by which Handy simulates keystrokes to "type" processed transcripts into the frontmost active application.

*   Handled via the `EnigoState` abstraction running on the main thread to satisfy platform window server requirements [src-tauri/src/clipboard.rs:24-48]().
*   Supports multiple `PasteMethod` configurations including `CtrlV`, `CtrlShiftV`, `ShiftInsert`, and direct typing [src-tauri/src/clipboard.rs:110-116](), [src-tauri/src/settings.rs:4-4]().
*   On Linux Wayland environments, detects protocol sessions via `is_wayland()` and delegates input to utilities like `wtype`, `dotool`, or `ydotool` [src-tauri/src/clipboard.rs:144-163](), [src-tauri/src/utils.rs:136-143]().

### Recording Overlay
An always-on-top window providing visual indicators during recording and transcription states.

*   Implemented using platform-native overlay mechanisms (`tauri-nspanel` on macOS and `gtk-layer-shell` on Linux) [src-tauri/src/utils.rs:12-12]().
*   Supports `Minimal` and `Live` (streaming text) visual styles [src-tauri/src/settings.rs:12-12]().

Sources: [src-tauri/src/clipboard.rs:24-48](), [src-tauri/src/clipboard.rs:110-116](), [src-tauri/src/clipboard.rs:144-163](), [src-tauri/src/utils.rs:12-12](), [src-tauri/src/utils.rs:136-143](), [src-tauri/src/settings.rs:4-4](), [src-tauri/src/settings.rs:12-12]()

---

## Data Flow Diagrams

### Transcription Pipeline Architecture
This diagram traces the flow of audio from hardware microphone input through voice activity detection and model inference to text output.

```mermaid
graph TD
    User["User speaks into Mic"] -- "Audio Stream" --> ARM["AudioRecordingManager (src-tauri/src/managers/audio.rs)"]
    ARM -- "PCM Frames" --> VAD["SmoothedVad (src-tauri/src/managers/audio.rs)"]
    VAD -- "Speech Activity" --> TC["TranscriptionCoordinator (src-tauri/src/transcription_coordinator.rs)"]
    TC -- "Orchestrate" --> TM["TranscriptionManager (src-tauri/src/managers/transcription.rs)"]
    TM -- "Inference Execution" --> ES["EngineSupervisor (src-tauri/src/engine_supervisor.rs)"]
    ES -- "Transcript Text" --> ACT["TranscribeAction (src-tauri/src/actions.rs)"]
    ACT -- "Optional LLM" --> PP["post_process_transcription (src-tauri/src/actions.rs)"]
    PP -- "Final Text" --> CLIP["clipboard system (src-tauri/src/clipboard.rs)"]

    subgraph "Audio Pipeline"
        ARM
        VAD
    end

    subgraph "Engine Space"
        TM
        ES
    end
```
Sources: [src-tauri/src/managers/audio.rs:164-167](), [src-tauri/src/managers/audio.rs:3-8](), [src-tauri/src/transcription_coordinator.rs](), [src-tauri/src/managers/transcription.rs:179-180](), [src-tauri/src/engine_supervisor.rs](), [src-tauri/src/actions.rs:108-110](), [src-tauri/src/clipboard.rs:50-61]()

### Frontend-to-Backend Settings Synchronization
This diagram demonstrates how user configurations made in the React frontend update persistent storage and backend managers via Tauri commands.

```mermaid
graph LR
    UI["Settings UI (React)"] -- "useSettingsStore (src/stores/settingsStore.ts)" --> BIND["Generated Bindings (src/bindings.ts)"]
    BIND -- "Tauri Command" --> CMD["Tauri Commands (src-tauri/src/commands.rs)"]
    CMD -- "Update Store" --> STORE["tauri-plugin-store (src-tauri/src/settings.rs)"]
    CMD -- "Update State" --> MM["ModelManager (src-tauri/src/managers/model.rs)"]
    CMD -- "Update State" --> TM["TranscriptionManager (src-tauri/src/managers/transcription.rs)"]
    CMD -- "Update State" --> ARM["AudioRecordingManager (src-tauri/src/managers/audio.rs)"]

    subgraph "Frontend Layer"
        UI
        BIND
    end

    subgraph "Backend Layer"
        CMD
        STORE
        MM
        TM
        ARM
    end
```
Sources: [src/stores/settingsStore.ts](), [src/bindings.ts](), [src-tauri/src/commands.rs](), [src-tauri/src/settings.rs:8-9](), [src-tauri/src/managers/model.rs:61-82](), [src-tauri/src/managers/transcription.rs:179-180](), [src-tauri/src/managers/audio.rs:164-167]()

---

## Abbreviations Table

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **VAD** | Voice Activity Detection | Identifies human speech segments within incoming audio buffers. | [src-tauri/src/managers/audio.rs:3-8]() |
| **PCM** | Pulse Code Modulation | Uncompressed digital audio representation used across processing pipelines. | [src-tauri/src/actions.rs:56-62]() |
| **PTT** | Push-To-Talk | Recording trigger mode where recording is active only while holding a key. | [src-tauri/src/settings.rs:20-21]() |
| **LLM** | Large Language Model | External or local intelligence provider used for post-processing text output. | [src-tauri/src/actions.rs:121-205]() |
| **RAII** | Resource Acquisition Is Initialization | Idiomatic pattern used via `FinishGuard` to safely release transient buffers and GPU state. | [src-tauri/src/actions.rs:87-99]() |
| **ASR** | Automatic Speech Recognition | Core capability converting spoken audio streams into written text. | [README.md:27-31]() |
| **GGUF** | GPT-Generated Unified Format | Binary model file format utilized by local inference engines. | [README.md:27-31]() |
| **HF** | Hugging Face | Model repository network leveraged for model discovery and downloads. | [src-tauri/src/managers/model.rs:61-82]() |

Sources: [src-tauri/src/managers/audio.rs:3-8](), [src-tauri/src/actions.rs:56-62](), [src-tauri/src/actions.rs:87-99](), [src-tauri/src/actions.rs:121-205](), [src-tauri/src/settings.rs:20-21](), [README.md:27-31](), [src-tauri/src/managers/model.rs:61-82]()