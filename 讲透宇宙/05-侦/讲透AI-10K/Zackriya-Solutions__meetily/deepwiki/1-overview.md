<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/BUILDING.md](docs/BUILDING.md)
- [docs/Diagram-High level architecture diagram.jpg](docs/Diagram-High level architecture diagram.jpg)
- [docs/GPU_ACCELERATION.md](docs/GPU_ACCELERATION.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/building_in_linux.md](docs/building_in_linux.md)
- [docs/custom.png](docs/custom.png)
- [docs/device_selection.png](docs/device_selection.png)
- [docs/local.png](docs/local.png)
- [docs/transcription.png](docs/transcription.png)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [frontend/src/components/About.tsx](frontend/src/components/About.tsx)
- [frontend/src/components/AnalyticsConsentSwitch.tsx](frontend/src/components/AnalyticsConsentSwitch.tsx)
- [frontend/src/components/AnalyticsDataModal.tsx](frontend/src/components/AnalyticsDataModal.tsx)
- [frontend/src/components/AnalyticsProvider.tsx](frontend/src/components/AnalyticsProvider.tsx)
- [frontend/src/components/Sidebar/index.tsx](frontend/src/components/Sidebar/index.tsx)

</details>



This page describes Meetily's purpose, its two deployment targets, and the major subsystems that make up the codebase. It is intended as the entry point for navigating this wiki. For details on any individual subsystem, follow the links to the relevant child pages.

---

## What Meetily Is

Meetily is a privacy-first AI meeting assistant that runs entirely on the user's local machine [README.md:67-70](). It captures microphone and system audio during a meeting, transcribes it in real-time, and generates structured AI summaries — all without sending audio or transcript data to any external cloud provider [README.md:33-35]().

The core design constraints are:

| Constraint | Implementation |
|---|---|
| **No audio leaves the machine** | Transcription runs via embedded Whisper or Parakeet ONNX models [README.md:136-138]() |
| **No transcript leaves the machine** | Summaries can use a local LLM (Ollama, built-in llama-helper) or a user-chosen external API [README.md:102-102]() |
| **No cloud storage** | All persistent state lives in a local SQLite database [frontend/src-tauri/Cargo.toml:147-147]() |
| **Cross-platform** | Tauri targets macOS, Windows, and Linux [README.md:100-100]() |

Sources: [README.md:33-35](), [README.md:67-70](), [README.md:100-102](), [README.md:136-138](), [frontend/src-tauri/Cargo.toml:147-147]()

---

## Two Deployment Targets

The repository contains two independent applications:

### 1. Tauri Desktop Application (primary)

Located in `frontend/`. This is the actively developed product. It is a [Tauri](https://tauri.app/) application where:

- The **frontend** is a Next.js/React application [frontend/package.json:77-79]()
- The **backend** is a Rust library crate named `app_lib` [frontend/src-tauri/Cargo.toml:14-14]()
- A **sidecar binary** (`llama-helper`) handles GPU-accelerated built-in AI inference [frontend/src-tauri/tauri.conf.json:101-101]()

The application is identified as `com.meetily.ai` [frontend/src-tauri/tauri.conf.json:5-5]().

### 2. Legacy FastAPI Server (secondary)

Located in `backend/`. This is an older Python server that provides a REST API for meeting transcription and analysis. It is designed for standalone deployment and utilizes a separate service architecture for AI tasks.

Sources: [frontend/src-tauri/Cargo.toml:14-14](), [frontend/src-tauri/tauri.conf.json:5-5](), [frontend/src-tauri/tauri.conf.json:101-101](), [frontend/package.json:77-79]()

---

## High-Level System Topology

**Diagram: Deployment targets and their major subsystems**

```mermaid
graph TD
    subgraph "TauriApp [frontend/]"
        subgraph "NextJS [frontend/src/]"
            FE_Pages["Pages\n(Home, MeetingDetails, Settings)"]
            FE_Contexts["React Contexts\n(RecordingStateContext, SidebarProvider, AnalyticsContext)"]
            FE_Components["Components\n(Sidebar, AnalyticsConsentSwitch, About)"]
        end
        subgraph "RustBackend [frontend/src-tauri/src/]"
            lib_rs["lib.rs\n(Tauri app entry, invoke_handler)"]
            audio["audio/\n(pipeline, recording_commands, VAD, saver)"]
            whisper_engine["whisper_engine/\n(WhisperEngine, model mgmt)"]
            parakeet_engine["parakeet_engine/\n(ParakeetEngine, ONNX)"]
            summary["summary/\n(SummaryProcessor, LLM clients)"]
            database["database/\n(DatabaseManager, repositories)"]
        end
        subgraph "Sidecar [llama-helper/]"
            LlamaHelper["llama-helper binary\n(GPU inference)"]
        end
        NextJS -- "invoke() / emit()" --> RustBackend
        RustBackend -- "spawn sidecar" --> LlamaHelper
    end

    subgraph "LegacyBackend [backend/]"
        FastAPI["FastAPI app"]
        WhisperServer["Whisper server"]
        FastAPI --> WhisperServer
    end

    subgraph "ExternalLLMs"
        Ollama["Ollama (local)"]
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Groq["Groq"]
        OpenRouter["OpenRouter"]
    end

    RustBackend --> ExternalLLMs
    FastAPI --> ExternalLLMs
```

Sources: [frontend/src-tauri/tauri.conf.json:100-103](), [frontend/src/components/Sidebar/index.tsx:42-58](), [README.md:102-102](), [frontend/src/components/AnalyticsProvider.tsx:18-21]()

---

## Major Subsystems

The Tauri application is divided into the following subsystems. Each corresponds to one or more Rust modules in `frontend/src-tauri/src/` and a set of React components in `frontend/src/`.

**Diagram: Rust module map with Tauri command prefixes**

```mermaid
graph LR
    subgraph "lib.rs [entry point]"
        run["run()"]
        invoke_handler["generate_handler![]"]
    end

    subgraph "audio/"
        AudioPipeline["pipeline.rs\nAudioPipeline"]
        RecordingCmds["recording_commands.rs\nstart_recording, stop_recording"]
    end

    subgraph "whisper_engine/"
        WhisperEngine["commands.rs\nwhisper_init, whisper_transcribe"]
    end

    subgraph "parakeet_engine/"
        ParakeetEngine["commands.rs\nparakeet_init, parakeet_transcribe"]
    end

    subgraph "summary/"
        SummaryCmds["mod.rs\napi_process_transcript"]
        LLMClients["ollama/, openai/, anthropic/"]
    end

    subgraph "database/"
        DBSetup["setup.rs\ninitialize_database_on_startup"]
        Repos["repositories/\nMeetingsRepository, TranscriptsRepository"]
    end

    subgraph "notifications/"
        NotifMgr["manager.rs\nNotificationManager"]
    end

    subgraph "tray/"
        TrayModule["mod.rs\ncreate_tray"]
    end

    run --> invoke_handler
    invoke_handler --> audio/
    invoke_handler --> whisper_engine/
    invoke_handler --> parakeet_engine/
    invoke_handler --> summary/
    invoke_handler --> database/
    invoke_handler --> notifications/
    invoke_handler --> tray/
```

Sources: [frontend/src-tauri/Cargo.toml:64-155](), [frontend/src/components/Sidebar/index.tsx:110-161]()

---

The table below maps each subsystem to its wiki page, key Rust modules, and key React components. For details, see the child pages.

| Subsystem | Wiki Page | Rust Module(s) | Frontend |
|---|---|---|---|
| Frontend shell & onboarding | [2.1](#) | `onboarding/` | `AnalyticsProvider`, `AnalyticsConsentSwitch` |
| Home / recording UI | [2.2](#) | — | `Home`, `RecordingControls` |
| Sidebar & navigation | [2.3](#) | — | `Sidebar`, `SidebarProvider` |
| Meeting details page | [2.4](#) | — | `MeetingDetails`, `SummaryPanel` |
| Settings page | [2.5](#) | — | `Settings`, `ModelSettingsModal` |
| Audio recording | [3](#) | `audio/` | `useRecordingState` |
| Transcription engines | [4](#) | `whisper_engine/`, `parakeet_engine/` | `TranscriptSettings` |
| AI summary system | [5](#) | `summary/` | `useSummaryGeneration` |
| Data layer | [6](#) | `database/` | `tauri-plugin-store` |
| System integration | [7](#) | `tray/`, `notifications/` | `SystemTray` |
| Build & deployment | [8](#) | `build.rs`, `tauri.conf.json` | `scripts/tauri-auto.js` |
| Legacy FastAPI backend | [9](#) | `backend/` | — |

Sources: [frontend/src/components/Sidebar/index.tsx:42-78](), [frontend/src/components/AnalyticsProvider.tsx:22-49](), [frontend/src/components/AnalyticsConsentSwitch.tsx:13-18](), [frontend/src-tauri/Cargo.toml:147-157]()

---

## Repository Layout

The top-level directory structure separates the primary Tauri app from the legacy backend and shared AI utilities. For details, see [Repository Structure](#1.1).

```
meetily/
├── frontend/                   # Tauri desktop application (primary product)
│   ├── src/                    # Next.js / React frontend [frontend/package.json:77-79]
│   ├── src-tauri/              # Rust backend [frontend/src-tauri/Cargo.toml:1-9]
│   └── scripts/                # Build and GPU detection helpers [frontend/package.json:12-13]
├── llama-helper/               # Built-in AI sidecar (GPU inference) [frontend/src-tauri/tauri.conf.json:101]
├── backend/                    # Legacy FastAPI server (Python)
└── .github/                    # CI/CD workflows [frontend/src-tauri/tauri.conf.json:110]
```

Sources: [frontend/package.json:12-13](), [frontend/package.json:77-79](), [frontend/src-tauri/Cargo.toml:1-9](), [frontend/src-tauri/tauri.conf.json:101-101]()

---

## IPC Boundary

The frontend communicates with the Rust backend through Tauri's `invoke()` mechanism.

**Common Tauri Commands:**

| Prefix | Subsystem |
|---|---|
| `api_get_model_config` | Summary LLM configuration [frontend/src/components/Sidebar/index.tsx:118-118]() |
| `api_save_model_config` | Persisting LLM settings [frontend/src/components/Sidebar/index.tsx:188-188]() |
| `api_get_transcript_config` | Transcription engine settings [frontend/src/components/Sidebar/index.tsx:152-152]() |
| `open_external_url` | OS-level URL handling [frontend/src/components/AnalyticsConsentSwitch.tsx:149-149]() |

Sources: [frontend/src/components/Sidebar/index.tsx:118-188](), [frontend/src/components/AnalyticsConsentSwitch.tsx:149-149]()

---

