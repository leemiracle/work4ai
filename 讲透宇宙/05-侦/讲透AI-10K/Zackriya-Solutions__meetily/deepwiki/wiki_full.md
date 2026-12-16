# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [backend/API_DOCUMENTATION.md](backend/API_DOCUMENTATION.md)
- [backend/README.md](backend/README.md)
- [backend/SCRIPTS_DOCUMENTATION.md](backend/SCRIPTS_DOCUMENTATION.md)
- [docs/custom.png](docs/custom.png)
- [docs/demo_small.gif](docs/demo_small.gif)
- [frontend/.env.example](frontend/.env.example)
- [frontend/.gitignore](frontend/.gitignore)
- [frontend/API.md](frontend/API.md)
- [frontend/README.md](frontend/README.md)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/src/summary/summary_engine/mod.rs](frontend/src-tauri/src/summary/summary_engine/mod.rs)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [frontend/src/components/About.tsx](frontend/src/components/About.tsx)
- [frontend/src/components/AnalyticsConsentSwitch.tsx](frontend/src/components/AnalyticsConsentSwitch.tsx)
- [frontend/src/components/AnalyticsDataModal.tsx](frontend/src/components/AnalyticsDataModal.tsx)
- [frontend/src/components/AnalyticsProvider.tsx](frontend/src/components/AnalyticsProvider.tsx)
- [frontend/src/components/Sidebar/index.tsx](frontend/src/components/Sidebar/index.tsx)

</details>



This page describes the physical layout of the Meetily repository — which directories exist, what each contains, and how the pieces fit together at a technical and file-system level.

---

## Top-level Layout

The repository contains two primary deployment targets and a shared AI sidecar, split across four principal directories.

| Directory | Role |
|-----------|------|
| `frontend/` | Primary product: the Tauri desktop application (Next.js UI + Rust backend). [frontend/package.json:1-112]() |
| `backend/` | Legacy standalone FastAPI server (older Python-based variant). [backend/README.md:1-15]() |
| `llama-helper/` | Separate Rust crate that compiles into the `llama-helper` sidecar binary for built-in AI inference. [frontend/src-tauri/tauri.conf.json:101-101]() |
| `.github/` | GitHub Actions CI/CD workflow definitions. [README.md:520-530]() |
| `docs/` | Documentation assets (images, build guides, architecture notes). [README.md:1-40]() |

**Top-level repository tree:**

```
meetily/
├── frontend/
│   ├── src/                   # Next.js React source
│   ├── src-tauri/             # Rust Tauri backend
│   ├── package.json
│   └── ...
├── backend/                   # Legacy FastAPI implementation
│   ├── app/
│   │   ├── main.py
│   │   ├── db.py
│   │   └── transcript_processor.py
│   └── ...
├── llama-helper/              # llama-cpp-2 inference sidecar source
├── docs/                      # Images and build guides
├── .github/
│   └── workflows/
└── README.md
```

Sources: [README.md:1-50](), [frontend/src-tauri/tauri.conf.json:1-121](), [backend/README.md:1-32]()

---

## `frontend/` — Tauri Desktop Application

This is the primary product. It is a [Tauri v2](https://tauri.app/) application that bundles a Next.js frontend and a Rust backend into a single distributable binary. [frontend/src-tauri/Cargo.toml:150-157]()

### `frontend/src/` — Next.js React Frontend

| Path | Contents |
|------|----------|
| `src/app/` | Next.js App Router pages (`page.tsx`, `layout.tsx`, `meeting-details/`, `settings/`). |
| `src/components/` | All React UI components (Sidebar, recording controls, transcript views, settings panels, etc.). [frontend/src/components/Sidebar/index.tsx:42-58]() |
| `src/contexts/` | React context providers (`RecordingStateContext`, `AnalyticsProvider`, `ConfigContext`). [frontend/src/components/AnalyticsProvider.tsx:23-151]() |
| `src/lib/` | Client-side utilities (`analytics.ts`). [frontend/src/components/AnalyticsConsentSwitch.tsx:8-8]() |
| `src/services/` | Service helpers (`updateService`). [frontend/src/components/About.tsx:7-7]() |

The Next.js app is configured to run on port `3118` in development (`pnpm dev`) and to emit a static export (`next build`) consumed by Tauri. [frontend/package.json:7-10](), [frontend/src-tauri/tauri.conf.json:8-11]()

Sources: [frontend/package.json:1-112](), [frontend/src-tauri/tauri.conf.json:6-11]()

### `frontend/src-tauri/` — Rust Backend

This directory is the Tauri Rust crate. It compiles to the native binary that hosts the WebView and manages low-level system access.

| Path | Contents |
|------|----------|
| `src/lib.rs` | Crate root: registers Tauri commands and contains the `run()` entry point. |
| `src/audio/` | Audio capture, mixing, VAD, and incremental saving. |
| `src/whisper_engine/` | Whisper GGML transcription engine. [frontend/src-tauri/Cargo.toml:178-178]() |
| `src/parakeet_engine/` | Parakeet ONNX transcription engine. [frontend/src-tauri/Cargo.toml:105-107]() |
| `src/summary/` | Summary generation orchestrator and `llama-helper` sidecar management. [frontend/src-tauri/src/summary/summary_engine/mod.rs:1-27]() |
| `src/database/` | SQLite pool (`DatabaseManager`) and repository logic. [frontend/src-tauri/Cargo.toml:147-147]() |
| `src/api.rs` | Core Tauri commands (CRUD for meetings and transcripts). |
| `Cargo.toml` | Rust dependencies and hardware acceleration features (Metal, CUDA, Vulkan). [frontend/src-tauri/Cargo.toml:38-54]() |
| `tauri.conf.json` | Tauri build configuration, including `externalBin` for sidecars. [frontend/src-tauri/tauri.conf.json:100-103]() |
| `migrations/` | Numbered SQLite migration SQL files applied on startup. |
| `binaries/` | Target for pre-compiled sidecar binaries: `llama-helper` and `ffmpeg`. [frontend/src-tauri/tauri.conf.json:101-102]() |

Sources: [frontend/src-tauri/Cargo.toml:1-210](), [frontend/src-tauri/tauri.conf.json:80-120](), [frontend/src-tauri/src/summary/summary_engine/mod.rs:1-28]()

**Diagram: `frontend/src-tauri/src/` module map**

```mermaid
graph TD
    librs["lib.rs\n(Tauri builder,\ncommand registry)"]

    subgraph "Audio subsystem (src/audio/)"
        pipeline["pipeline.rs\n(AudioPipeline)"]
        rec_mgmt["recording_manager.rs\n(RecordingManager)"]
        inc_saver["incremental_saver.rs\n(IncrementalAudioSaver)"]
    end

    subgraph "Transcription engines"
        whisper["whisper_engine/\n(WhisperEngine)"]
        parakeet["parakeet_engine/\n(ParakeetEngine)"]
    end

    subgraph "Summary subsystem (src/summary/)"
        summary_mod["mod.rs\n(api_process_transcript)"]
        sum_engine["summary_engine/\n(SidecarManager,\nModelManager)"]
    end

    subgraph "Data layer"
        api_rs["api.rs\n(CRUD commands)"]
        db["database/\n(DatabaseManager)"]
    end

    librs --> pipeline
    librs --> whisper
    librs --> parakeet
    librs --> summary_mod
    librs --> api_rs
    librs --> db
    summary_mod --> sum_engine
```

Sources: [frontend/src-tauri/src/summary/summary_engine/mod.rs:1-28](), [frontend/src-tauri/Cargo.toml:145-157]()

---

## `backend/` — Legacy FastAPI Server

This is an older, standalone Python backend. It implements equivalent functionality to the Rust backend but is deployed as a separate HTTP server. It is **not** used by the current Tauri application and is kept for historical reference. [backend/README.md:1-10]()

| Path | Contents |
|------|----------|
| `backend/app/main.py` | FastAPI application and HTTP endpoints. |
| `backend/app/db.py` | `DatabaseManager` class — SQLite access. |
| `backend/app/transcript_processor.py` | Chunk-based LLM summarization logic. |

The FastAPI server listens on port `5167`. [frontend/src-tauri/tauri.conf.json:30-30]()

**Diagram: Legacy Backend Flow**

```mermaid
graph LR
    subgraph "backend/ process"
        fastapi["FastAPI app\n(main.py, port 5167)"]
        dbmgr["DatabaseManager\n(db.py)"]
        txproc["TranscriptProcessor\n(transcript_processor.py)"]
    end
    llmproviders["LLM providers\n(Ollama / OpenAI / Groq)"]

    fastapi --> dbmgr
    fastapi --> txproc
    txproc --> llmproviders
```

Sources: [backend/README.md:1-32](), [frontend/src-tauri/tauri.conf.json:30-30]()

---

## `llama-helper/` — Built-in AI Inference Sidecar

This is a separate Rust crate that compiles to a standalone binary (`llama-helper`). At runtime, it is spawned as a child process by the Tauri app to handle local LLM inference for summaries. [frontend/src-tauri/src/summary/summary_engine/mod.rs:8-11](), [frontend/src-tauri/tauri.conf.json:101-101]()

The compiled binary is copied into `frontend/src-tauri/binaries/` and declared in `tauri.conf.json` as an `externalBin`. [frontend/src-tauri/tauri.conf.json:100-103]()

Communication between the Tauri process and `llama-helper` is over stdin/stdout using a JSON protocol defined in `sidecar.rs`. [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:1-10]()

Sources: [frontend/src-tauri/tauri.conf.json:100-103](), [frontend/src-tauri/src/summary/summary_engine/mod.rs:1-28]()

---

## `.github/` — CI/CD Workflows

Contains GitHub Actions workflow files for building and releasing the desktop application on macOS, Windows, and Linux. [README.md:520-530]()

| File | Purpose |
|------|---------|
| `.github/workflows/build-macos.yml` | macOS build with Apple notarization. |
| `.github/workflows/build-windows.yml` | Windows build with DigiCert code signing. |
| `.github/workflows/build-linux.yml` | Linux build (`.deb`, `.AppImage`). |

Sources: [README.md:520-530]()

---

## How the Pieces Relate

The following diagram shows the build-time and runtime relationships between the top-level directories and the artifacts they produce.

**Diagram: Build-time artifact flow**

```mermaid
flowchart TD
    llamasrc["llama-helper/\n(Rust source)"]
    backendsrc["backend/\n(Python source)"]
    frontendsrc["frontend/src/\n(Next.js source)"]
    taurisrc["frontend/src-tauri/\n(Rust source)"]

    llamabinary["llama-helper binary\n→ frontend/src-tauri/binaries/"]
    nextjsout["Next.js static export\n→ frontend/out/"]
    tauriapp["Tauri Bundle\n(.app / .exe / .deb)"]
    backendserver["Standalone FastAPI server\n(Legacy)"]

    llamasrc -->|"cargo build"| llamabinary
    frontendsrc -->|"pnpm build"| nextjsout
    taurisrc -->|"tauri build"| tauriapp
    llamabinary -->|bundled as externalBin| tauriapp
    nextjsout -->|embedded in bundle| tauriapp
    backendsrc -->|"uvicorn"| backendserver
```

Sources: [frontend/src-tauri/tauri.conf.json:80-110](), [frontend/package.json:6-29]()

---

## Key Configuration Files

| File | Role |
|------|------|
| `frontend/package.json` | Node.js scripts (`tauri:dev`, `tauri:build`) and dependencies. [frontend/package.json:1-112]() |
| `frontend/src-tauri/Cargo.toml` | Rust crate manifest: feature flags for GPU acceleration. [frontend/src-tauri/Cargo.toml:38-54]() |
| `frontend/src-tauri/tauri.conf.json` | Tauri app configuration: window settings, CSP, and bundled resources. [frontend/src-tauri/tauri.conf.json:1-121]() |

Sources: [frontend/package.json:1-112](), [frontend/src-tauri/Cargo.toml:1-210](), [frontend/src-tauri/tauri.conf.json:1-121]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/common.rs](frontend/src-tauri/src/audio/common.rs)
- [frontend/src-tauri/src/audio/decoder.rs](frontend/src-tauri/src/audio/decoder.rs)
- [frontend/src-tauri/src/audio/import.rs](frontend/src-tauri/src/audio/import.rs)
- [frontend/src-tauri/src/audio/mod.rs](frontend/src-tauri/src/audio/mod.rs)
- [frontend/src-tauri/src/audio/retranscription.rs](frontend/src-tauri/src/audio/retranscription.rs)
- [frontend/src/app/layout.tsx](frontend/src/app/layout.tsx)
- [frontend/src/components/ImportAudio/ImportAudioDialog.tsx](frontend/src/components/ImportAudio/ImportAudioDialog.tsx)
- [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx](frontend/src/components/MeetingDetails/RetranscribeDialog.tsx)
- [frontend/src/contexts/ConfigContext.tsx](frontend/src/contexts/ConfigContext.tsx)
- [frontend/src/contexts/RecordingPostProcessingProvider.tsx](frontend/src/contexts/RecordingPostProcessingProvider.tsx)
- [frontend/src/contexts/RecordingStateContext.tsx](frontend/src/contexts/RecordingStateContext.tsx)
- [frontend/src/contexts/TranscriptContext.tsx](frontend/src/contexts/TranscriptContext.tsx)
- [frontend/src/hooks/useRecordingStart.ts](frontend/src/hooks/useRecordingStart.ts)
- [frontend/src/services/configService.ts](frontend/src/services/configService.ts)
- [frontend/src/services/recordingService.ts](frontend/src/services/recordingService.ts)
- [frontend/src/services/storageService.ts](frontend/src/services/storageService.ts)
- [frontend/src/services/transcriptService.ts](frontend/src/services/transcriptService.ts)
- [frontend/src/types/betaFeatures.ts](frontend/src/types/betaFeatures.ts)

</details>



This page describes the Next.js/React frontend that ships as part of the Meetily Tauri desktop application. It covers the page routing structure, the React context-provider stack, how Tauri IPC connects the UI to the Rust backend, and the major UI sections visible to the user.

For details about the Rust backend that the frontend calls into, see the Audio Recording System (page [Audio Recording System](#3)), Transcription Engines (page [Transcription Engines](#4)), AI Summary System (page [AI Summary System](#5)), and Data Layer (page [Data Layer](#6)).

---

## Technology Stack

The frontend lives in the `frontend/` directory. It is a **Next.js 14** application (static export mode) embedded inside a **Tauri 2** shell. The Tauri CLI compiles the Next.js output and bundles it with the Rust backend into a native desktop application.

| Concern | Library |
|---|---|
| Framework | Next.js 14, React 18 |
| Styling | Tailwind CSS, Radix UI primitives |
| Rich text editor | BlockNote 0.36 |
| Animations | Framer Motion |
| Toast notifications | Sonner |
| List virtualization | TanStack Virtual |
| Form validation | React Hook Form + Zod |
| Tauri JS API | `@tauri-apps/api` v2 |

Key scripts defined in `package.json`:

| Script | Purpose |
|---|---|
| `pnpm dev` | Start Next.js dev server on port 3118 |
| `pnpm tauri:dev` | Auto-detect GPU and launch Tauri dev mode |
| `pnpm tauri:build` | Auto-detect GPU and produce a signed bundle |

Sources: [frontend/package.json:1-103]()

---

## Application Shell

`RootLayout` in [frontend/src/app/layout.tsx:66-70]() is the entry point for the entire UI. On mount, it calls the `get_onboarding_status` Tauri command [frontend/src/app/layout.tsx:81-82](). If onboarding has not been completed, it renders `OnboardingFlow` [frontend/src/app/layout.tsx:88-97](); otherwise, it renders the main application shell consisting of `Sidebar` + `MainContent`.

**Application shell initialization diagram**

```mermaid
flowchart TD
    RootLayout["RootLayout (layout.tsx)"]
    invoke1["invoke('get_onboarding_status')"]
    RootLayout --> invoke1
    invoke1 -->|"completed = false"| OnboardingFlow["OnboardingFlow"]
    invoke1 -->|"completed = true"| MainApp["Sidebar + MainContent"]
    MainApp --> Pages["Next.js pages\n/ | /meeting-details | /settings"]
    
    subgraph "Global Features"
        DragDrop["tauri://drag-drop listener"]
        TrayListener["request-recording-toggle listener"]
    end
    
    MainApp --- GlobalFeatures
```

Sources: [frontend/src/app/layout.tsx:79-128](), [frontend/src/app/layout.tsx:160-200]()

---

## Context Provider Stack

`RootLayout` wraps the entire tree in a fixed nesting order of React context providers. Components anywhere in the tree consume these contexts via their custom hooks.

**Provider nesting order (outermost → innermost)**

```mermaid
graph TD
    AP["AnalyticsProvider"]
    RSP["RecordingStateProvider"]
    TP["TranscriptProvider"]
    CP["ConfigProvider"]
    ODP["OllamaDownloadProvider"]
    OP["OnboardingProvider"]
    UCP["UpdateCheckProvider"]
    SP["SidebarProvider"]
    TTP["TooltipProvider"]
    RPPP["RecordingPostProcessingProvider"]
    DPTP["DownloadProgressToastProvider"]
    IDP["ImportDialogProvider"]

    AP --> RSP --> TP --> CP --> ODP --> OP --> UCP --> SP --> TTP --> RPPP --> DPTP --> IDP
```

| Provider | Consumed via hook | Primary state |
|---|---|---|
| `RecordingStateProvider` | `useRecordingState()` | `isRecording`, `isPaused`, `status` |
| `ConfigProvider` | `useConfig()` | `transcriptModelConfig`, `selectedDevices`, `betaFeatures` |
| `ImportDialogProvider` | `useImportDialog()` | Controls visibility of `ImportAudioDialog` |
| `SidebarProvider` | `useSidebar()` | `meetings[]`, `searchResults`, collapse state |
| `RecordingPostProcessingProvider` | internal | post-stop processing orchestration |

For details, see [Application Shell and Onboarding](#2.1).

Sources: [frontend/src/app/layout.tsx:15-26](), [frontend/src/contexts/ConfigContext.tsx:99-178](), [frontend/src/contexts/TranscriptContext.tsx:27-40]()

---

## Page Routing

Next.js file-system routing maps URL paths to page components under `frontend/src/app/`.

**Page component to route mapping**

```mermaid
graph LR
    Root["/  →  page.tsx\nHome"] -->|"recording active"| HC["RecordingControls\nTranscriptPanel\nTranscriptRecovery"]
    MD["/meeting-details  →  page\nMeeting Details"] --> MDP["TranscriptPanel (VirtualizedTranscriptView)\nSummaryPanel (BlockNote)\nRetranscribeDialog"]
    ST["/settings  →  page\nSettings"] --> STP["TranscriptSettings\nModelSettingsModal\nRecordingSettings\nPreferenceSettings"]
```

The sidebar's `renderItem` function constructs these routes dynamically.
- `/` — home / new recording. For details, see [Home Page and Recording UI](#2.2).
- `/meeting-details?id=<uuid>` — existing meeting. For details, see [Meeting Details Page](#2.4).
- `/settings` — application settings. For details, see [Settings Page](#2.5).

Sources: [frontend/src/components/Sidebar/index.tsx:5-6]()

---

## Tauri IPC Bridge

The frontend communicates with the Rust backend through two Tauri primitives:

- **`invoke(command, args?)`** — calls a `#[tauri::command]` function and returns a `Promise`.
- **`listen(event, handler)`** — subscribes to events emitted by Rust via `app_handle.emit(...)`.

### Key `invoke` calls

| JS call site | Tauri command | Purpose |
|---|---|---|
| `ConfigService` | `api_get_model_config` | Load saved LLM provider config |
| `RetranscribeDialog` | `start_retranscription_command` | Reprocess meeting audio with new settings |
| `useImportAudio` | `validate_audio_file` | Check file size/format before import |
| `layout.tsx` | `get_onboarding_status` | First-launch check |
| `Analytics` | `track_event` | PostHog analytics |

Sources: [frontend/src/services/configService.ts:61-63](), [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx:217-223](), [frontend/src/app/layout.tsx:81-82]()

### Key Tauri events received by the frontend

| Event name | Producer (Rust side) | Consumer (JS side) |
|---|---|---|
| `retranscription-progress` | `retranscription.rs` | `RetranscribeDialog` |
| `retranscription-complete` | `retranscription.rs` | `RetranscribeDialog` |
| `import-progress` | `import.rs` | `useImportAudio` hook |
| `request-recording-toggle` | System tray menu | `layout.tsx` |

Sources: [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx:130-188](), [frontend/src-tauri/src/audio/import.rs:73-79](), [frontend/src/app/layout.tsx:111-123]()

---

## Major UI Sections

### Home Page and Recording
The primary recording interface. Includes `RecordingControls` and live `TranscriptView`. Supports `TranscriptRecovery` for interrupted sessions.
For details, see [Home Page and Recording UI](#2.2).

### Sidebar and Navigation
Manages the meeting list, full-text search across transcripts, and global navigation.
For details, see [Sidebar and Meeting Navigation](#2.3).

### Meeting Details
View for past meetings. Features a virtualized transcript list and an AI-generated summary in a BlockNote editor.
For details, see [Meeting Details Page](#2.4).

### Audio Import and Retranscription
A beta feature [frontend/src/types/betaFeatures.ts:24]() allowing users to import external audio files (`.mp4`, `.m4a`, `.wav`, etc.) or re-process existing recordings with different transcription models.
- **`ImportAudioDialog`**: Handles file selection, validation, and metadata extraction [frontend/src/components/ImportAudio/ImportAudioDialog.tsx:67-72]().
- **`RetranscribeDialog`**: Allows re-running transcription on an existing meeting folder [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx:54-60]().

Sources: [frontend/src-tauri/src/audio/import.rs:1-120](), [frontend/src-tauri/src/audio/retranscription.rs:1-137](), [frontend/src/components/ImportAudio/ImportAudioDialog.tsx:187-197]()

### Settings
Centralized configuration for transcription engines (Whisper/Parakeet), LLM providers (OpenAI/Ollama/Anthropic), and audio devices.
For details, see [Settings Page](#2.5).

---

## Analytics and Privacy

Meetily uses anonymous usage analytics via PostHog.
- **`AnalyticsProvider`**: Initializes the analytics session.
- **`AnalyticsConsentSwitch`**: Allows users to opt-in or out of data collection.
- **Data Policy**: No personal content (transcripts, audio, or notes) is ever collected; only anonymous usage patterns are tracked to improve the app.

Sources: [frontend/src/contexts/ConfigContext.tsx:8-9](), [frontend/src/app/layout.tsx:8]()

---

# Page: Application Shell and Onboarding

# Application Shell and Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/common.rs](frontend/src-tauri/src/audio/common.rs)
- [frontend/src-tauri/src/audio/decoder.rs](frontend/src-tauri/src/audio/decoder.rs)
- [frontend/src-tauri/src/audio/import.rs](frontend/src-tauri/src/audio/import.rs)
- [frontend/src-tauri/src/audio/mod.rs](frontend/src-tauri/src/audio/mod.rs)
- [frontend/src-tauri/src/audio/retranscription.rs](frontend/src-tauri/src/audio/retranscription.rs)
- [frontend/src-tauri/src/summary/summary_engine/models.rs](frontend/src-tauri/src/summary/summary_engine/models.rs)
- [frontend/src/app/layout.tsx](frontend/src/app/layout.tsx)
- [frontend/src/components/ImportAudio/ImportAudioDialog.tsx](frontend/src/components/ImportAudio/ImportAudioDialog.tsx)
- [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx](frontend/src/components/MeetingDetails/RetranscribeDialog.tsx)
- [frontend/src/components/onboarding/OnboardingContainer.tsx](frontend/src/components/onboarding/OnboardingContainer.tsx)
- [frontend/src/components/onboarding/OnboardingFlow.tsx](frontend/src/components/onboarding/OnboardingFlow.tsx)
- [frontend/src/components/onboarding/shared/PermissionRow.tsx](frontend/src/components/onboarding/shared/PermissionRow.tsx)
- [frontend/src/components/onboarding/shared/ProgressIndicator.tsx](frontend/src/components/onboarding/shared/ProgressIndicator.tsx)
- [frontend/src/components/onboarding/shared/StatusIndicator.tsx](frontend/src/components/onboarding/shared/StatusIndicator.tsx)
- [frontend/src/components/onboarding/shared/index.ts](frontend/src/components/onboarding/shared/index.ts)
- [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx](frontend/src/components/onboarding/steps/DownloadProgressStep.tsx)
- [frontend/src/components/onboarding/steps/PermissionsStep.tsx](frontend/src/components/onboarding/steps/PermissionsStep.tsx)
- [frontend/src/components/onboarding/steps/SetupOverviewStep.tsx](frontend/src/components/onboarding/steps/SetupOverviewStep.tsx)
- [frontend/src/components/onboarding/steps/WelcomeStep.tsx](frontend/src/components/onboarding/steps/WelcomeStep.tsx)
- [frontend/src/components/onboarding/steps/index.ts](frontend/src/components/onboarding/steps/index.ts)
- [frontend/src/components/shared/DownloadProgressToast.tsx](frontend/src/components/shared/DownloadProgressToast.tsx)
- [frontend/src/contexts/OnboardingContext.tsx](frontend/src/contexts/OnboardingContext.tsx)
- [frontend/src/lib/onboarding-summary-model.ts](frontend/src/lib/onboarding-summary-model.ts)
- [frontend/src/types/onboarding.ts](frontend/src/types/onboarding.ts)
- [frontend/tests/lib/onboarding-summary-model.test.mjs](frontend/tests/lib/onboarding-summary-model.test.mjs)

</details>



This page covers the outermost layer of the Meetily frontend: the `RootLayout` component that mounts the React context provider stack, the first-launch detection logic that decides whether to show onboarding or the main application, and the four-step `OnboardingFlow` that handles model downloads and system permission requests on a fresh install.

For the individual pages rendered inside the main application once onboarding is complete, see the Home Page ([2.2]()), Sidebar ([2.3]()), Meeting Details ([2.4]()), and Settings ([2.5()]) pages. For the Rust-side database initialization that is triggered during onboarding, see the Database Manager ([6.1]()). For model download state machine internals, see Model Download and Status Management ([4.3]()).

---

## Application Shell — `RootLayout`

`RootLayout` in [frontend/src/app/layout.tsx:66-70]() is the single React root rendered for the entire application. It has two primary responsibilities:

1.  **Mounting the context provider hierarchy** that every child component depends on.
2.  **Gating the UI**: on mount, it queries the Rust backend for onboarding status and renders either `OnboardingFlow` or the main application shell (`Sidebar` + `MainContent`).

### Provider Stack

The providers are nested in a fixed order. Inner providers can consume contexts from outer ones; the order is critical for dependency management.

**Provider nesting order (outermost → innermost):**

| Layer | Provider | Purpose | File Reference |
| :--- | :--- | :--- | :--- |
| 1 | `AnalyticsProvider` | Telemetry / analytics tracking | [frontend/src/app/layout.tsx:8]() |
| 2 | `RecordingStateProvider` | Global recording flag and audio level state | [frontend/src/app/layout.tsx:15]() |
| 3 | `TranscriptProvider` | Live transcript segment management | [frontend/src/app/layout.tsx:17]() |
| 4 | `ConfigProvider` | LLM, model, and feature flag configuration | [frontend/src/app/layout.tsx:18]() |
| 5 | `OllamaDownloadProvider` | External Ollama model pull progress | [frontend/src/app/layout.tsx:16]() |
| 6 | `OnboardingProvider` | Onboarding step and model download state | [frontend/src/app/layout.tsx:19]() |
| 7 | `UpdateCheckProvider` | App update check on launch | [frontend/src/app/layout.tsx:23]() |
| 8 | `SidebarProvider` | Meeting list and search state | [frontend/src/app/layout.tsx:6]() |
| 9 | `TooltipProvider` | Radix UI tooltip root | [frontend/src/app/layout.tsx:14]() |
| 10 | `ImportDialogProvider` | Audio file import modal state | [frontend/src/app/layout.tsx:26]() |
| 11 | `RecordingPostProcessingProvider` | Post-stop processing (recovery, etc.) | [frontend/src/app/layout.tsx:24]() |

`DownloadProgressToastProvider` is rendered as a leaf inside the stack to manage background download notifications [frontend/src/app/layout.tsx:22]().

Sources: [frontend/src/app/layout.tsx:1-34](), [frontend/src/app/layout.tsx:66-70]()

---

### First-Launch Detection

**Provider stack and gate diagram:**

```mermaid
flowchart TD
    A["RootLayout mounts"] --> B["invoke('get_onboarding_status')"]
    B --> C{"status?.completed"}
    C -- "false or null" --> D["setShowOnboarding(true)"]
    C -- "true" --> E["setOnboardingCompleted(true)"]
    D --> F["<OnboardingFlow/>"]
    E --> G["<Sidebar/> + <MainContent/>"]
    F --> H["onboardingComplete event\nwindow.location.reload()"]
    H --> G
```

On mount, `RootLayout` calls `invoke('get_onboarding_status')` [frontend/src/app/layout.tsx:81](). If the call fails or returns a status where `completed` is false, `showOnboarding` is set to `true` [frontend/src/app/layout.tsx:88](). Once onboarding finishes, the app typically reloads to ensure all providers (especially those relying on the SQLite database) are initialized with fresh state.

Sources: [frontend/src/app/layout.tsx:79-99]()

---

## Onboarding Flow

### Step Structure

`OnboardingFlow` reads `currentStep` from `OnboardingContext` and renders one of four step components. Step 3 (`DownloadProgressStep`) handles the critical path of model acquisition.

| Step | Component | Key Action |
| :--- | :--- | :--- |
| 1 | `WelcomeStep` | Product introduction |
| 2 | `SetupOverviewStep` | Database initialization and model selection |
| 3 | `DownloadProgressStep` | Parallel download of Parakeet and LLM models |
| 4 | `PermissionsStep` | macOS-only: Microphone and System Audio requests |

Sources: [frontend/src/contexts/OnboardingContext.tsx:77-106](), [frontend/src/components/onboarding/OnboardingFlow.tsx]()

---

### `OnboardingProvider` and `OnboardingContext`

`OnboardingProvider` in [frontend/src/contexts/OnboardingContext.tsx]() manages the state machine for the flow, including model progress and database status.

**State held by `OnboardingContext`:**

| State field | Type | Description |
| :--- | :--- | :--- |
| `currentStep` | `number` | Active step (1–4) |
| `parakeetProgress` | `number` | 0–100 download percentage |
| `summaryModelProgress`| `number` | 0–100 download percentage for built-in AI |
| `selectedSummaryModel`| `string` | The LLM chosen for summaries (e.g., `qwen3.5:2b`) |
| `databaseExists` | `boolean` | Whether the SQLite DB is ready |

Sources: [frontend/src/contexts/OnboardingContext.tsx:77-106]()

---

### Initialization Sequence

On mount, `OnboardingProvider` runs several async operations to prepare the environment.

```mermaid
sequenceDiagram
    participant OP as "OnboardingProvider"
    participant RS as "Rust (onboarding.rs)"
    participant MM as "Rust (summary/commands.rs)"
    participant DB as "Rust (DatabaseManager)"

    OP->>RS: "invoke('get_onboarding_status')"
    RS-->>OP: "OnboardingStatus"
    OP->>MM: "invoke('builtin_ai_get_recommended_model')"
    MM-->>OP: "model_name (e.g. qwen3.5:2b)"
    OP->>DB: "invoke('check_first_launch')"
    DB-->>OP: "boolean"
    Note over OP, DB: If first launch, run performAutoDetection()
```

The recommended model is determined by hardware capability via `builtin_ai_get_recommended_model` [frontend/src/contexts/OnboardingContext.tsx:112]().

Sources: [frontend/src/contexts/OnboardingContext.tsx:110-136](), [frontend/src/contexts/OnboardingContext.tsx:150-174]()

---

### Model Download — Step 3 (`DownloadProgressStep`)

`DownloadProgressStep` triggers the local AI engine downloads. It uses `invoke('parakeet_download_model')` for transcription and `invoke('builtin_ai_download_model')` for summaries [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:176-193]().

Progress is tracked via Tauri event listeners:
- `parakeet-model-download-progress`: Updates `parakeetState` [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:198-221]().
- `builtin-ai-download-progress`: Updates `summaryState` [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:223-247]().

**Download Status Management:**
The UI uses `DownloadProgressToast` to show progress even if the user navigates away from the specific step [frontend/src/components/shared/DownloadProgressToast.tsx:51-123]().

Sources: [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:40-54](), [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:198-247]()

---

### Permissions — Step 4 (`PermissionsStep`)

On macOS, the app requests Microphone and System Audio permissions. 
- **Microphone**: Triggered via `trigger_microphone_permission` which attempts to open a CPAL audio stream.
- **System Audio**: Checked via `check_system_audio_permissions_command`.

`PermissionsStep` uses `PermissionRow` to display the status of each request.

Sources: [frontend/src/contexts/OnboardingContext.tsx:101-106](), [frontend/src/components/onboarding/steps/PermissionsStep.tsx]()

---

### Onboarding Completion

The final step calls `completeOnboarding()` in [frontend/src/contexts/OnboardingContext.tsx:63](). This function:
1.  Persists the selected models to the backend.
2.  Marks the onboarding as `completed: true`.
3.  The `RootLayout` then triggers a transition to the main application [frontend/src/app/layout.tsx:84-91]().

Sources: [frontend/src/contexts/OnboardingContext.tsx:63](), [frontend/src/app/layout.tsx:79-99]()

---

# Page: Home Page and Recording UI

# Home Page and Recording UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/database/repositories/meeting.rs](frontend/src-tauri/src/database/repositories/meeting.rs)
- [frontend/src-tauri/src/database/repositories/transcript.rs](frontend/src-tauri/src/database/repositories/transcript.rs)
- [frontend/src-tauri/src/tray.rs](frontend/src-tauri/src/tray.rs)
- [frontend/src/app/_components/SettingsModal.tsx](frontend/src/app/_components/SettingsModal.tsx)
- [frontend/src/app/_components/StatusOverlays.tsx](frontend/src/app/_components/StatusOverlays.tsx)
- [frontend/src/app/_components/TranscriptPanel.tsx](frontend/src/app/_components/TranscriptPanel.tsx)
- [frontend/src/app/page.tsx](frontend/src/app/page.tsx)
- [frontend/src/components/AudioPlayer.tsx](frontend/src/components/AudioPlayer.tsx)
- [frontend/src/components/PermissionWarning.tsx](frontend/src/components/PermissionWarning.tsx)
- [frontend/src/components/RecordingControls.tsx](frontend/src/components/RecordingControls.tsx)
- [frontend/src/components/TranscriptRecovery/TranscriptRecovery.tsx](frontend/src/components/TranscriptRecovery/TranscriptRecovery.tsx)
- [frontend/src/components/TranscriptRecovery/index.ts](frontend/src/components/TranscriptRecovery/index.ts)
- [frontend/src/components/TranscriptView.tsx](frontend/src/components/TranscriptView.tsx)
- [frontend/src/hooks/useAudioPlayer.ts](frontend/src/hooks/useAudioPlayer.ts)
- [frontend/src/hooks/useModalState.ts](frontend/src/hooks/useModalState.ts)
- [frontend/src/hooks/useNavigation.ts](frontend/src/hooks/useNavigation.ts)
- [frontend/src/hooks/usePlatform.ts](frontend/src/hooks/usePlatform.ts)
- [frontend/src/hooks/useRecordingStateSync.ts](frontend/src/hooks/useRecordingStateSync.ts)
- [frontend/src/hooks/useTranscriptStreaming.ts](frontend/src/hooks/useTranscriptStreaming.ts)
- [frontend/src/services/indexedDBService.ts](frontend/src/services/indexedDBService.ts)

</details>



This page documents the Home page of the Meetily desktop application — the primary interface for starting, pausing, and stopping recordings, and for viewing live transcription output. It covers the `Home` page component, the `RecordingControls` bar, the `TranscriptView` live display, the bar-height animation, and the `TranscriptRecovery` dialog for restoring interrupted sessions.

---

## Overview

The Home page ([frontend/src/app/page.tsx]()) is the default route (`/`). It composes several independent subsystems to provide a real-time recording experience:

1.  **Recording controls** — a floating pill bar at the bottom of the screen for start/pause/resume/stop actions.
2.  **Live transcript panel** — a scrollable area that accumulates transcript segments as they arrive from the Rust backend via `TranscriptContext`.
3.  **Recovery dialog** — a modal that appears at startup when `indexedDBService` contains unsaved transcripts from a crashed or interrupted session.

The page's own state is intentionally thin, delegating heavy lifting to shared contexts (`RecordingStateContext`, `TranscriptContext`) and purpose-built hooks (`useRecordingStart`, `useRecordingStop`, `useTranscriptRecovery`).

Sources: [frontend/src/app/page.tsx:1-63]()

---

## Component Tree

**Diagram: Home page component hierarchy with file associations**

```mermaid
graph TD
    Home["Home\n(app/page.tsx)"]

    Home --> SettingsModals["SettingsModals\n(_components/SettingsModal)"]
    Home --> TranscriptRecovery["TranscriptRecovery\n(components/TranscriptRecovery)"]
    Home --> TranscriptPanel["TranscriptPanel\n(_components/TranscriptPanel)"]
    Home --> RecordingControls["RecordingControls\n(components/RecordingControls.tsx)"]
    Home --> StatusOverlays["StatusOverlays\n(_components/StatusOverlays)"]

    TranscriptPanel --> VirtualizedTranscriptView["VirtualizedTranscriptView\n(components/VirtualizedTranscriptView)"]
    TranscriptPanel --> PermissionWarning["PermissionWarning\n(components/PermissionWarning.tsx)"]
    
    VirtualizedTranscriptView --> TranscriptView["TranscriptView\n(components/TranscriptView.tsx)"]
    TranscriptView --> RecordingStatusBar["RecordingStatusBar\n(components/RecordingStatusBar)"]
    TranscriptView --> ConfidenceIndicator["ConfidenceIndicator\n(components/ConfidenceIndicator)"]
```

Sources: [frontend/src/app/page.tsx:5-20](), [frontend/src/app/_components/TranscriptPanel.tsx:1-12](), [frontend/src/components/TranscriptView.tsx:1-9]()

---

## Page-Level State and Hooks

The `Home` function owns a small amount of local state:

| Local state variable | Type | Purpose |
|---|---|---|
| `isRecording` | `boolean` | Local shadow of global recording state used for UI transitions. |
| `barHeights` | `string[]` | Three bar heights (e.g., `['58%', '76%', '58%']`) driving the audio animation. |
| `showRecoveryDialog` | `boolean` | Controls visibility of the `TranscriptRecovery` modal. |

Everything else is sourced from contexts and hooks:

| Symbol | Source | What it provides |
|---|---|---|
| `recordingState` | `useRecordingState()` | Global status (`IDLE`, `RECORDING`, `STOPPING`, etc.) and flags (`isPaused`, `isStopping`). |
| `transcriptModelConfig` | `useConfig()` | Configuration for the transcription engine (e.g., local Whisper vs Parakeet). |
| `hasMicrophone` | `usePermissionCheck()` | Boolean status of system microphone permissions. |
| `handleRecordingStart` | `useRecordingStart` | Logic for initializing models and calling the backend `start_recording` command. |
| `handleRecordingStop` | `useRecordingStop` | Logic for stopping the backend, waiting for final transcripts, and saving to SQLite. |
| `recoverMeeting` | `useTranscriptRecovery` | Logic to restore transcripts and audio from IndexedDB/checkpoints. |

Sources: [frontend/src/app/page.tsx:26-63]()

---

## RecordingControls Component

`RecordingControls` ([frontend/src/components/RecordingControls.tsx]()) is a floating pill rendered at the bottom of the viewport. It handles the immediate interaction for the recording state machine.

### Button States and Logic

The component monitors `recordingState.isPaused` to sync with tray operations and internal state [frontend/src/components/RecordingControls.tsx:44-46]().

| Condition | Buttons shown |
|---|---|
| Not recording | Red microphone button (triggers `handleStartRecording`) |
| Recording, not paused | Pause button (triggers `pause_recording`) + Stop button |
| Recording, paused | Resume button (Play icon, triggers `resume_recording`) + Stop button |
| Processing | All controls disabled; "Processing..." label shown |

### Bar-Height Animation

While `recordingState.isRecording` is true, an interval in the `Home` component updates `barHeights` every **300ms** with random values between 10px and 30px [frontend/src/app/page.tsx:173-187]().
- **Recording**: Bars are red (`bg-red-500`) and animated.
- **Paused**: Bars turn orange (`bg-orange-500`) and collapse to `4px`.
- **Stopped**: Bars are grey/collapsed.

### Tauri Command Interface

The component interacts directly with the Rust backend using `invoke`:
- `is_recording`: Called on mount to sync state [frontend/src/components/RecordingControls.tsx:74-84]().
- `stop_recording`: Called with a `save_path` to finalize the WAV file [frontend/src/components/RecordingControls.tsx:140-160]().
- `pause_recording` / `resume_recording`: Toggles the audio capture pipeline.

Sources: [frontend/src/components/RecordingControls.tsx:140-160](), [frontend/src/app/page.tsx:173-187]()

---

## TranscriptView and Text Cleaning

`TranscriptView` ([frontend/src/components/TranscriptView.tsx]()) renders the live stream of `Transcript` objects. It includes a sophisticated cleaning pipeline to improve readability of live ASR output.

### Repetition and Filler Cleaning

Before rendering, text is processed through two helper functions:
1.  **`cleanRepetitions(text)`**: Aggressively removes consecutive word repetitions. For words $\le 2$ letters (e.g., "I I"), it keeps only one if repeated 2+ times. For longer words, it keeps one if repeated 3+ times [frontend/src/components/TranscriptView.tsx:35-79]().
2.  **`cleanStopWords(text)`**: Removes common fillers such as `uh`, `um`, `er`, `ah`, `hmm`, `hm`, `eh`, `oh` using case-insensitive regex with word boundaries [frontend/src/components/TranscriptView.tsx:82-105]().

### Streaming (Typewriter) Effect

New transcripts are revealed character-by-character to provide a "snappy" UX [frontend/src/components/TranscriptView.tsx:174-250]():
- **Duration**: Completes in **800ms**.
- **Mechanism**: Calculates `charsPerTick` based on total length to ensure the 800ms timing is met regardless of segment length.
- **Deduplication**: Uses `lastStreamedIdRef` to ensure each segment only animates once even if the component re-renders [frontend/src/components/TranscriptView.tsx:194-202]().

### Audio Player Integration

While the Home page primarily shows live text, it can also render an `AudioPlayer` if a `recordingPath` is available after a stop [frontend/src/components/RecordingControls.tsx:48-50](). The `useAudioPlayer` hook manages the `AudioContext` lifecycle, decoding raw bytes from `read_audio_file` Tauri command into an `AudioBuffer` for playback [frontend/src/hooks/useAudioPlayer.ts:76-115]().

Sources: [frontend/src/components/TranscriptView.tsx:35-105](), [frontend/src/hooks/useAudioPlayer.ts:76-115]()

---

## TranscriptRecovery and Crash Resilience

Meetily implements a robust recovery system for sessions interrupted by app crashes or power loss.

### Startup Checks

On mount, the `Home` component performs three cleanup and check tasks [frontend/src/app/page.tsx:71-107]():
1.  **Retention Cleanup**: `indexedDBService.deleteOldMeetings(7)` removes metadata older than a week.
2.  **Post-Save Cleanup**: `indexedDBService.deleteSavedMeetings(24)` removes IndexedDB copies of meetings successfully moved to SQLite.
3.  **Recovery Detection**: `checkForRecoverableTranscripts()` scans IndexedDB for meetings that were never marked as "saved".

### The Recovery Flow

If recoverable meetings are found, the `TranscriptRecovery` dialog is shown once per session [frontend/src/app/page.tsx:110-119]().

**Diagram: Data flow for meeting recovery**

```mermaid
sequenceDiagram
    participant UI as "TranscriptRecovery UI"
    participant Hook as "useTranscriptRecovery"
    participant IDB as "IndexedDB Service"
    participant Rust as "Rust Backend"
    participant SQLite as "MeetingsRepository"

    UI->>Hook: "recoverMeeting(meetingId)"
    Hook->>IDB: "getTranscripts(meetingId)"
    Hook->>Rust: "invoke('recover_audio_from_checkpoints')"
    Rust-->>Hook: "success (WAV merged from .cap files)"
    Hook->>SQLite: "save_transcript (via storageService)"
    SQLite-->>Hook: "new_meeting_id"
    Hook->>IDB: "deleteRecoverableMeeting(meetingId)"
    Hook->>UI: "Toast: Recovery Successful"
```

Sources: [frontend/src/app/page.tsx:122-161](), [frontend/src/hooks/useTranscriptRecovery.ts:39-61](), [frontend/src-tauri/src/database/repositories/meeting.rs:10-109]()

---

## Permission Handling

The Home page integrates `PermissionWarning` ([frontend/src/components/PermissionWarning.tsx]()) to ensure the environment is ready for recording.
- **Microphone**: Checks if any input device is available.
- **System Audio (macOS)**: Checks for screen recording permissions and virtual audio devices (e.g., BlackHole).
- **Settings Shortcuts**: Provides direct buttons to open `Privacy_Microphone` and `Privacy_ScreenCapture` system panes via the `open_system_settings` Tauri command [frontend/src/components/PermissionWarning.tsx:34-52]().
- **Linux Bypass**: Permissions are automatically considered granted on Linux as the OS does not require the same TCC prompts as macOS [frontend/src/components/PermissionWarning.tsx:20-25]().

Sources: [frontend/src/components/PermissionWarning.tsx:34-52](), [frontend/src/app/_components/TranscriptPanel.tsx:93-102]()

---

# Page: Sidebar and Meeting Navigation

# Sidebar and Meeting Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/src/summary/summary_engine/client.rs](frontend/src-tauri/src/summary/summary_engine/client.rs)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [frontend/src/app/globals.css](frontend/src/app/globals.css)
- [frontend/src/components/About.tsx](frontend/src/components/About.tsx)
- [frontend/src/components/MainContent/index.tsx](frontend/src/components/MainContent/index.tsx)
- [frontend/src/components/Sidebar/SidebarProvider.tsx](frontend/src/components/Sidebar/SidebarProvider.tsx)
- [frontend/src/components/Sidebar/index.tsx](frontend/src/components/Sidebar/index.tsx)
- [frontend/src/contexts/OllamaDownloadContext.tsx](frontend/src/contexts/OllamaDownloadContext.tsx)
- [llama-helper/Cargo.toml](llama-helper/Cargo.toml)
- [llama-helper/src/main.rs](llama-helper/src/main.rs)

</details>



## Purpose and Scope

This page documents the `Sidebar` component and `SidebarProvider` context that form the persistent navigation shell of the Meetily desktop application. It covers meeting list display, transcript search across the SQLite database, meeting rename and deletion, summary status polling, and the recording toggle integration that bridges the sidebar to the Home page.

For the recording controls themselves (start/stop/pause), see [2.2](). For the Meeting Details page that the sidebar navigates into, see [2.4](). For the Settings page reached via the sidebar footer, see [2.5](). For the system tray interaction that also triggers recording, see [7.1]().

---

## Component and Context Overview

The sidebar architecture is split between a logic-heavy context provider and a presentational UI component:

| File | Role |
|------|------|
| `frontend/src/components/Sidebar/SidebarProvider.tsx` | React context provider; owns meeting state, search logic, and summary polling. [frontend/src/components/Sidebar/SidebarProvider.tsx:57-65]() |
| `frontend/src/components/Sidebar/index.tsx` | Presentational component; renders the sidebar UI, handles animations, and manages local UI states like edit modals. [frontend/src/components/Sidebar/index.tsx:42-87]() |

`SidebarProvider` wraps the entire main application. The `Sidebar` component is always mounted and visible, reacting to changes in the global recording state and meeting repository.

**Figure 1 — Sidebar Navigation Logic and Data Flow**

```mermaid
graph TD
    subgraph "SidebarProvider (Context)"
        CTX["SidebarContext"]
        STATE_MEETINGS["meetings: CurrentMeeting[]"]
        STATE_SEARCH["searchResults: TranscriptSearchResult[]"]
        STATE_POLLS["activeSummaryPolls: Map<string, Timeout>"]
        
        FN_FETCH["fetchMeetings()"]
        FN_SEARCH["searchTranscripts(query)"]
        FN_POLL["startSummaryPolling(meetingId, ...)"]
    end

    subgraph "Sidebar UI Component"
        UI_RENDER["Sidebar Render Loop"]
        UI_SEARCH["setSearchQuery(query)"]
        UI_RENAME["handleEditConfirm()"]
        UI_DELETE["handleDelete()"]
    end

    subgraph "Rust Backend (Tauri)"
        CMD_MEETINGS["api_get_meetings"]
        CMD_SEARCH["api_search_transcripts"]
        CMD_RENAME["api_save_meeting_title"]
        CMD_DELETE["api_delete_meeting"]
    end

    UI_RENDER -- "consumes" --> CTX
    UI_SEARCH -- "calls" --> FN_SEARCH
    FN_SEARCH -- "invokes" --> CMD_SEARCH
    FN_FETCH -- "invokes" --> CMD_MEETINGS
    UI_RENAME -- "invokes" --> CMD_RENAME
    UI_DELETE -- "invokes" --> CMD_DELETE
```

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:30-55](), [frontend/src/components/Sidebar/index.tsx:45-58]()

---

## Data Types

The sidebar uses standardized types to represent the meeting hierarchy and search results:

```typescript
// SidebarItem used for rendering the tree
interface SidebarItem {
  id: string;
  title: string;
  type: 'folder' | 'file';
  children?: SidebarItem[];
}

// TranscriptSearchResult for content hits
interface TranscriptSearchResult {
  id: string;
  title: string;
  matchContext: string;
  timestamp: string;
}
```

The sidebar tree is structured as a single `'folder'` item with `id='meetings'` and `title='Meeting Notes'`, containing one `'file'` child per meeting retrieved from the database.

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:10-28](), [frontend/src/components/Sidebar/SidebarProvider.tsx:116-125]()

---

## State Initialization and Meeting Loading

On mount, `SidebarProvider` initializes the backend addresses and triggers an initial fetch of all meetings from the SQLite database.

**Figure 2 — Meeting List Initialization Sequence**

```mermaid
sequenceDiagram
    participant SP as "SidebarProvider"
    participant TC as "Tauri Core (invoke)"
    participant RB as "Rust Backend (api_get_meetings)"

    SP->>SP: "setServerAddress('http://localhost:5167')"
    SP->>TC: "invoke('api_get_meetings')"
    TC->>RB: "MeetingsRepository::get_all()"
    RB-->>TC: "Vec<Meeting>"
    TC-->>SP: "transformedMeetings"
    SP->>SP: "setMeetings(transformedMeetings)"
    Note over SP: "useEffect updates sidebarItems"
```

The `fetchMeetings` function invokes the `api_get_meetings` Tauri command and maps the result into `CurrentMeeting` objects for the UI.

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:86-102](), [frontend/src/components/Sidebar/SidebarProvider.tsx:109-114]()

---

## Transcript Search

Search functionality allows users to find meetings based on content within the transcripts, not just meeting titles.

1. **Input Handling**: The `Sidebar` component manages a `searchQuery` state. When it changes, it calls `searchTranscripts`. [frontend/src/components/Sidebar/index.tsx:237-250]()
2. **Backend Search**: `searchTranscripts` invokes `api_search_transcripts`, which performs a text search across the `transcripts` table in SQLite. [frontend/src/components/Sidebar/SidebarProvider.tsx:167-185]()
3. **UI Filtering**: The component calculates `filteredSidebarItems` by checking if the search query is present in the meeting title or if the backend returned transcript hits in `searchResults`. [frontend/src/components/Sidebar/index.tsx:254-280]()

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:167-185](), [frontend/src/components/Sidebar/index.tsx:237-314]()

---

## Meeting Management

The sidebar provides CRUD operations for meetings via the following mechanisms:

### Rename (Update)
Users can rename meetings via a pencil icon. This triggers `handleEditConfirm`, which calls `invoke('api_save_meeting_title', { meetingId, title: editingTitle })`. [frontend/src/components/Sidebar/index.tsx:317-347]()

### Delete
Deletion is handled via `handleDelete`, which calls `invoke('api_delete_meeting', { meetingId })`. If the deleted meeting is the one currently being viewed, the application automatically navigates back to the Home page (`/`). [frontend/src/components/Sidebar/index.tsx:370-413]()

| Operation | Tauri Command | Context Update |
|-----------|---------------|----------------|
| **Rename** | `api_save_meeting_title` | `setMeetings` with updated title |
| **Delete** | `api_delete_meeting` | `setMeetings` (filter out ID) |

Sources: [frontend/src/components/Sidebar/index.tsx:317-413](), [frontend/src/components/Sidebar/index.tsx:791-847]()

---

## Summary Status Polling

`SidebarProvider` manages background polling for AI summary generation. This ensures that even if a user navigates away from a meeting details page, the application continues to track the generation status.

### Polling Lifecycle
- **Start**: `startSummaryPolling` creates a `setInterval` (5 seconds) that calls `api_get_summary`. [frontend/src/components/Sidebar/SidebarProvider.tsx:188-215]()
- **Update**: The provided `onUpdate` callback is executed with the latest status.
- **Termination**: Polling stops automatically if the status reaches a terminal state (`completed`, `error`, `failed`, `cancelled`) or hits a timeout of 200 iterations (~16.5 minutes). [frontend/src/components/Sidebar/SidebarProvider.tsx:220-250]()

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:188-280]()

---

## Recording Toggle Integration

The sidebar includes a global recording toggle that interacts with the `RecordingStateContext`.

- **On Home Page**: If the user is on `/`, the sidebar dispatches a `CustomEvent('start-recording-from-sidebar')`. The `Home` component listens for this to trigger the `AudioPipeline`. [frontend/src/components/Sidebar/SidebarProvider.tsx:146-153]()
- **Off Home Page**: If the user is elsewhere, the sidebar sets `sessionStorage.setItem('autoStartRecording', 'true')` and navigates to `/`. [frontend/src/components/Sidebar/SidebarProvider.tsx:154-158]()

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:146-164](), [frontend/src/components/Sidebar/index.tsx:431-441]()

---

## Sidebar Collapse and Navigation

The sidebar supports a collapsed state (`isCollapsed: boolean`) for maximizing screen real estate.

- **Collapsed Mode**: Renders `renderCollapsedIcons()`, showing only tooltips and icons for Home, Meetings, and Settings. [frontend/src/components/Sidebar/index.tsx:443-526]()
- **Navigation Logic**:
    - Clicking "New Call" or the Logo navigates to `/`. [frontend/src/components/Sidebar/SidebarProvider.tsx:133-138]()
    - Clicking a meeting file navigates to `/meeting-details?id={id}`. [frontend/src/components/Sidebar/index.tsx:556-565]()

Sources: [frontend/src/components/Sidebar/SidebarProvider.tsx:69](), [frontend/src/components/Sidebar/index.tsx:128-129](), [frontend/src/components/Sidebar/index.tsx:556-565]()

---

# Page: Meeting Details Page

# Meeting Details Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/clean_build.sh](frontend/clean_build.sh)
- [frontend/next.config.js](frontend/next.config.js)
- [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql](frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql)
- [frontend/src-tauri/src/database/repositories/summary.rs](frontend/src-tauri/src/database/repositories/summary.rs)
- [frontend/src/app/meeting-details/page-content.tsx](frontend/src/app/meeting-details/page-content.tsx)
- [frontend/src/app/meeting-details/page.tsx](frontend/src/app/meeting-details/page.tsx)
- [frontend/src/components/AISummary/Block.tsx](frontend/src/components/AISummary/Block.tsx)
- [frontend/src/components/AISummary/BlockNoteSummaryView.tsx](frontend/src/components/AISummary/BlockNoteSummaryView.tsx)
- [frontend/src/components/AISummary/Section.tsx](frontend/src/components/AISummary/Section.tsx)
- [frontend/src/components/AISummary/index.tsx](frontend/src/components/AISummary/index.tsx)
- [frontend/src/components/BlockNoteEditor/Editor.tsx](frontend/src/components/BlockNoteEditor/Editor.tsx)
- [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx](frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx)
- [frontend/src/components/MeetingDetails/SummaryUpdaterButtonGroup.tsx](frontend/src/components/MeetingDetails/SummaryUpdaterButtonGroup.tsx)
- [frontend/src/components/MeetingDetails/TranscriptButtonGroup.tsx](frontend/src/components/MeetingDetails/TranscriptButtonGroup.tsx)
- [frontend/src/components/MeetingDetails/TranscriptPanel.tsx](frontend/src/components/MeetingDetails/TranscriptPanel.tsx)
- [frontend/src/components/ModelSettingsModal.tsx](frontend/src/components/ModelSettingsModal.tsx)
- [frontend/src/components/VirtualizedTranscriptView.tsx](frontend/src/components/VirtualizedTranscriptView.tsx)
- [frontend/src/hooks/meeting-details/useCopyOperations.ts](frontend/src/hooks/meeting-details/useCopyOperations.ts)
- [frontend/src/hooks/meeting-details/useMeetingData.ts](frontend/src/hooks/meeting-details/useMeetingData.ts)
- [frontend/src/hooks/meeting-details/useModelConfiguration.ts](frontend/src/hooks/meeting-details/useModelConfiguration.ts)
- [frontend/src/hooks/meeting-details/useTemplates.ts](frontend/src/hooks/meeting-details/useTemplates.ts)
- [frontend/src/hooks/useAutoScroll.ts](frontend/src/hooks/useAutoScroll.ts)
- [frontend/src/hooks/useImportAudio.ts](frontend/src/hooks/useImportAudio.ts)
- [frontend/src/hooks/usePaginatedTranscripts.ts](frontend/src/hooks/usePaginatedTranscripts.ts)
- [frontend/src/lib/blocknote-markdown.ts](frontend/src/lib/blocknote-markdown.ts)
- [frontend/src/types/index.ts](frontend/src/types/index.ts)
- [frontend/tests/lib/blocknote-markdown.test.ts](frontend/tests/lib/blocknote-markdown.test.ts)

</details>



This page documents the Meeting Details view — the primary post-recording screen in Meetily where users review paginated transcripts and generate or edit AI summaries. It covers the page component, all constituent hooks, the transcript and summary panels, and the Tauri command surface those panels depend on.

For AI summary generation internals (LLM providers, background task lifecycle, prompt templates), see [AI Summary System](#5). For the sidebar that links into this page, see [Sidebar and Meeting Navigation](#2.3). For the Settings page where the LLM model is configured, see [Settings Page](#2.5).

---

## Page Entry Point

The page lives at `frontend/src/app/meeting-details/page.tsx` and is routed via Next.js App Router. It wraps the real content component in a `<Suspense>` boundary so that `useSearchParams()` does not block the initial render [frontend/src/app/meeting-details/page.tsx:1-255]().

```
/meeting-details?id=<meetingId>&source=<"recording"|undefined>
```

| URL parameter | Purpose |
|---|---|
| `id` | UUID of the meeting to display |
| `source` | When `"recording"`, enables the auto-summary trigger after a fresh recording |

The exported default `MeetingDetails` function renders a `<Suspense>` fallback spinner while `MeetingDetailsContent` loads [frontend/src/app/meeting-details/page.tsx:250-255]().

---

## Component Hierarchy

**Figure: Component tree for the Meeting Details Page**

```mermaid
graph TD
    MeetingDetails["MeetingDetails\n(page.tsx default export)"]
    Suspense["Suspense\n(fallback spinner)"]
    MDC["MeetingDetailsContent\n(data orchestrator)"]
    PC["PageContent\n(page-content.tsx)"]

    TP["TranscriptPanel\n(MeetingDetails/TranscriptPanel.tsx)"]
    SP["SummaryPanel\n(MeetingDetails/SummaryPanel.tsx)"]

    VTV["VirtualizedTranscriptView"]
    TBG["TranscriptButtonGroup"]
    SGBG["SummaryGeneratorButtonGroup"]
    SUBG["SummaryUpdaterButtonGroup"]
    BNSV["BlockNoteSummaryView\n(AISummary/BlockNoteSummaryView.tsx)"]
    MSM["ModelSettingsModal"]

    MeetingDetails --> Suspense --> MDC --> PC
    PC --> TP
    PC --> SP
    TP --> VTV
    TP --> TBG
    SP --> SGBG
    SP --> SUBG
    SP --> BNSV
    SGBG --> MSM
```

Sources: [frontend/src/app/meeting-details/page.tsx:1-255](), [frontend/src/app/meeting-details/page-content.tsx:1-250](), [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:1-114](), [frontend/src/components/MeetingDetails/SummaryPanel.tsx:1-276](), [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:1-353]()

---

## MeetingDetailsContent: Data Orchestration

`MeetingDetailsContent` is responsible for all data fetching and owns the state passed into `PageContent`. It does **not** render any visible UI itself other than loading/error fallback states.

### Transcript Loading — `usePaginatedTranscripts`

Transcripts are loaded incrementally via the `usePaginatedTranscripts` hook, invoked with the current `meetingId` [frontend/src/app/meeting-details/page.tsx:37-49]().

The hook returns:

| Field | Type | Description |
|---|---|---|
| `metadata` | `MeetingMetadata \| null` | Meeting title, timestamps [frontend/src/hooks/usePaginatedTranscripts.ts:47]() |
| `segments` | `TranscriptSegmentData[]` | Flat segments for `VirtualizedTranscriptView` [frontend/src/hooks/usePaginatedTranscripts.ts:196-199]() |
| `transcripts` | `Transcript[]` | Full `Transcript` objects for summary generation [frontend/src/hooks/usePaginatedTranscripts.ts:48]() |
| `isLoading` | `boolean` | Initial load in progress [frontend/src/hooks/usePaginatedTranscripts.ts:50]() |
| `isLoadingMore` | `boolean` | Subsequent page fetch in progress [frontend/src/hooks/usePaginatedTranscripts.ts:51]() |
| `hasMore` | `boolean` | More segments available in DB [frontend/src/hooks/usePaginatedTranscripts.ts:52]() |
| `totalCount` | `number` | Total transcript rows in DB [frontend/src/hooks/usePaginatedTranscripts.ts:49]() |
| `loadedCount` | `number` | Segments loaded so far [frontend/src/hooks/usePaginatedTranscripts.ts:209]() |
| `loadMore` | `() => Promise<void>` | Trigger next page load [frontend/src/hooks/usePaginatedTranscripts.ts:135-153]() |

The Tauri command backing pagination is `api_get_meeting_transcripts` with `limit` and `offset` parameters [frontend/src/hooks/usePaginatedTranscripts.ts:97-104]().

### Summary Loading

Summaries are fetched independently with a direct `invoke('api_get_summary', { meetingId })` call [frontend/src/app/meeting-details/page.tsx:202-214](). The response may be in one of three formats that the page normalises before storing in `meetingSummary` state:

| Format | Detection | Handling |
|---|---|---|
| **BlockNote JSON** | `parsedData.summary_json` exists | Stored as-is |
| **Markdown** | `parsedData.markdown` exists | Stored as-is |
| **Legacy sections** | Neither of the above | Mapped into `Summary` keyed object with `_section_order` preserved |

### Auto-Summary on Navigation from Recording

When `source === 'recording'` and the user's `isAutoSummary` setting is enabled, `setupAutoGeneration` runs once [frontend/src/app/meeting-details/page.tsx:65-117]():

1. Calls `invoke('api_get_model_config')` — if a model is already in the database, sets `shouldAutoGenerate = true` [frontend/src/app/meeting-details/page.tsx:84-92]().
2. If no model is configured, calls `get_ollama_models` to check whether `gemma3:1b` is available locally [frontend/src/app/meeting-details/page.tsx:52-62]().
3. If `gemma3:1b` is found, saves it as the default via `invoke('api_save_model_config')`, then sets `shouldAutoGenerate = true` [frontend/src/app/meeting-details/page.tsx:97-108]().

`shouldAutoGenerate` is forwarded as a prop to `PageContent`, which triggers `handleGenerateSummary` automatically once the meeting loads [frontend/src/app/meeting-details/page-content.tsx:143-164]().

### State Reset on Meeting Change

When `meetingId` changes (user navigates to a different meeting), all state — including `meetingDetails`, `meetingSummary`, and the auto-generation flags — is reset to prevent stale data from the previous meeting displaying [frontend/src/app/meeting-details/page.tsx:164-172]().

Sources: [frontend/src/app/meeting-details/page.tsx:1-255](), [frontend/src/hooks/usePaginatedTranscripts.ts:1-216]()

---

## Hooks

`PageContent` consumes specialized hooks to manage meeting data, summary generation, and copy operations.

**Figure: Hook responsibilities and their Tauri command bindings**

```mermaid
graph LR
    subgraph "Hooks (frontend/src/hooks/meeting-details/)"
        uMD["useMeetingData"]
        uSG["useSummaryGeneration"]
        uCO["useCopyOperations"]
        uMC["useModelConfiguration"]
    end

    subgraph "Tauri Commands"
        cmd1["api_save_meeting_title"]
        cmd2["api_save_meeting_summary"]
        cmd4["api_process_transcript"]
        cmd5["api_get_summary"]
        cmd6["api_get_meeting_transcripts"]
        cmd7["api_get_model_config"]
        cmd8["api_save_model_config"]
    end

    uMD --> cmd1
    uMD --> cmd2
    uSG --> cmd4
    uSG --> cmd5
    uCO --> cmd6
    uMC --> cmd7
    uMC --> cmd8
```

Sources: [frontend/src/hooks/meeting-details/useMeetingData.ts:1-179](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:1-617](), [frontend/src/hooks/meeting-details/useCopyOperations.ts:1-196](), [frontend/src/hooks/meeting-details/useModelConfiguration.ts:1-169]()

### `useMeetingData`

Manages the mutable local state for the page, including the meeting title and AI summary content [frontend/src/hooks/meeting-details/useMeetingData.ts:14-179]().

| Exported item | Description |
|---|---|
| `meetingTitle` | Editable title with dirty tracking [frontend/src/hooks/meeting-details/useMeetingData.ts:18-20]() |
| `aiSummary` | Local summary state (syncs from `summaryData` prop) [frontend/src/hooks/meeting-details/useMeetingData.ts:21]() |
| `saveAllChanges` | Persists title and BlockNote editor state together [frontend/src/hooks/meeting-details/useMeetingData.ts:119-142]() |
| `handleSaveSummary` | Calls `api_save_meeting_summary`; handles both new (`markdown`/`summary_json`) and legacy formats [frontend/src/hooks/meeting-details/useMeetingData.ts:76-117]() |
| `blockNoteSummaryRef` | `RefObject<BlockNoteSummaryViewRef>` wired to `BlockNoteSummaryView` [frontend/src/hooks/meeting-details/useMeetingData.ts:27]() |

### `useSummaryGeneration`

Encapsulates the full summary generation lifecycle, including polling and error handling [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:25-35]().

**Summary status values:**

| Status | Meaning |
|---|---|
| `idle` | No generation in progress |
| `processing` | Transcript submitted to backend, awaiting start [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:70]() |
| `summarizing` | LLM actively streaming output |
| `regenerating` | Re-generation requested (previous summary preserved as backup) [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:70]() |
| `completed` | Summary available [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:138]() |
| `error` | Generation failed [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:190]() |

Key function: **`processSummary`** [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:61-326](). It invokes `api_process_transcript` and starts global polling via `startSummaryPolling`. It handles cancellation by reloading the summary from the database (which the backend restores from backup) [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:131-137]().

### `useCopyOperations`

Provides clipboard copy for both transcript and summary [frontend/src/hooks/meeting-details/useCopyOperations.ts:16-22]().

- **`handleCopyTranscript`** — Fetches the complete transcript from the database via `fetchAllTranscripts` (bypassing the paginated view), formats each segment as `[MM:SS] text`, and writes to the clipboard [frontend/src/hooks/meeting-details/useCopyOperations.ts:60-105]().
- **`handleCopySummary`** — Attempts to get markdown via `blockNoteSummaryRef.current.getMarkdown()` first, falls back to `aiSummary.markdown`, then falls back to converting legacy formats [frontend/src/hooks/meeting-details/useCopyOperations.ts:108-185]().

### `useModelConfiguration`

Loads and persists LLM provider configuration [frontend/src/hooks/meeting-details/useModelConfiguration.ts:11-169](). On mount, it calls `api_get_model_config`. It also listens for the `model-config-updated` Tauri event so the meeting page reacts when the user changes settings from the Settings page [frontend/src/hooks/meeting-details/useModelConfiguration.ts:89-106]().

---

## TranscriptPanel

`TranscriptPanel` (in `frontend/src/components/MeetingDetails/TranscriptPanel.tsx`) is rendered as a sidebar at `md:w-1/4 lg:w-1/3` width [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:68]().

It passes pagination props directly to `VirtualizedTranscriptView`:

```
TranscriptPanel
  └─ VirtualizedTranscriptView
       ├─ @tanstack/react-virtual  (virtualization)
       └─ IntersectionObserver     (infinite-scroll trigger)
```

A custom prompt `<textarea>` is shown at the bottom when there are segments, allowing the user to provide context for the AI summary [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:101-111]().

### VirtualizedTranscriptView

`VirtualizedTranscriptView` renders large transcript lists efficiently.

| Prop | Relevant to Meeting Details |
|---|---|
| `segments` | Converted from paginated transcript hook [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:53-65]() |
| `disableAutoScroll` | Set to `true` for static review [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:91]() |
| `hasMore`, `isLoadingMore`, `onLoadMore` | Infinite-scroll pagination support [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:92-96]() |

Sources: [frontend/src/components/MeetingDetails/TranscriptPanel.tsx:1-114](), [frontend/src/components/VirtualizedTranscriptView.tsx:1-394]()

---

## SummaryPanel

`SummaryPanel` (in `frontend/src/components/MeetingDetails/SummaryPanel.tsx`) renders the AI summary content and control groups [frontend/src/components/MeetingDetails/SummaryPanel.tsx:91]().

### SummaryGeneratorButtonGroup

Located at `frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx`.

Contains controls for starting generation and configuring models:
- **Pre-flight checks**: `checkOllamaModelsAndGenerate` [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:183-237]() and `checkBuiltInAIModelsAndGenerate` [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:86-181]() verify model availability before invoking generation.
- **Model Selection**: Opens `ModelSettingsModal` via a Dialog [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:66-79]().
- **Template Selection**: Allows choosing between different prompt templates [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:51-55]().

### SummaryUpdaterButtonGroup

Located at `frontend/src/components/MeetingDetails/SummaryUpdaterButtonGroup.tsx`. Shown only when a summary exists [frontend/src/components/MeetingDetails/SummaryPanel.tsx:126-138]().

| Button | Action |
|---|---|
| **Save** | `onSave()` — triggers `saveAllChanges` [frontend/src/components/MeetingDetails/SummaryUpdaterButtonGroup.tsx:30-52]() |
| **Copy** | `onCopy()` — triggers `handleCopySummary` [frontend/src/components/MeetingDetails/SummaryUpdaterButtonGroup.tsx:55-68]() |

### BlockNoteSummaryView

The primary summary display and editing surface using the BlockNote editor [frontend/src/components/AISummary/BlockNoteSummaryView.tsx:68-77](). It handles both markdown and JSON formats for the summary content. It uses a dynamic import for the `Editor` to avoid SSR issues [frontend/src/components/AISummary/BlockNoteSummaryView.tsx:14]().

- **Format Detection**: Detects if input is BlockNote JSON, Markdown, or Legacy JSON [frontend/src/components/AISummary/BlockNoteSummaryView.tsx:38-66]().
- **Markdown Support**: Uses `editor.tryParseMarkdownToBlocks` to convert markdown to the BlockNote structure [frontend/src/components/AISummary/BlockNoteSummaryView.tsx:91-108]().
- **Persistence**: Generates markdown from current blocks using `blocksToMarkdownSafely` when saving [frontend/src/components/AISummary/BlockNoteSummaryView.tsx:144-156]().

Sources: [frontend/src/components/MeetingDetails/SummaryPanel.tsx:1-276](), [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:1-353](), [frontend/src/components/MeetingDetails/SummaryUpdaterButtonGroup.tsx:1-89](), [frontend/src/components/AISummary/BlockNoteSummaryView.tsx:1-240]()

---

## Data Flow Diagram

**Figure: End-to-end data flow from URL to rendered Meeting Details page**

```mermaid
sequenceDiagram
    participant URL as "URL (?id=X&source=recording)"
    participant MDC as "MeetingDetailsContent"
    participant uPT as "usePaginatedTranscripts"
    participant uSG as "useSummaryGeneration"
    participant Tauri as "Tauri invoke()"
    participant DB as "SQLite (summary_processes / transcripts)"

    URL->>MDC: "meetingId, source"
    MDC->>uPT: "{ meetingId }"
    uPT->>Tauri: "api_get_meeting_transcripts(limit, offset)"
    Tauri->>DB: "SELECT transcripts"
    DB-->>uPT: "PaginatedTranscriptsResponse"
    uPT-->>MDC: "segments, transcripts, loadMore"

    MDC->>Tauri: "api_get_summary(meetingId)"
    Tauri->>DB: "SELECT summary_processes"
    DB-->>MDC: "SummaryResponse"

    Note over MDC: "Auto-summary check"
    MDC->>uSG: "handleGenerateSummary"
    uSG->>Tauri: "api_process_transcript(meetingId, ...)"
    Tauri-->>uSG: "{ process_id }"
    
    loop "Polling via SidebarProvider"
        uSG->>Tauri: "api_get_summary(meetingId)"
        Tauri-->>uSG: "status: completed"
    end
```

Sources: [frontend/src/app/meeting-details/page.tsx:1-255](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:61-326](), [frontend/src/hooks/usePaginatedTranscripts.ts:90-132]()

---

## Tauri Command Surface

The following Tauri commands are directly invoked from this page and its hooks.

| Command | Direction | Purpose |
|---|---|---|
| `api_get_meeting_transcripts` | → Rust | Paginated transcript rows [frontend/src/hooks/usePaginatedTranscripts.ts:97]() |
| `api_get_summary` | → Rust | Retrieve current summary [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:131]() |
| `api_process_transcript` | → Rust | Start summary generation [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:107]() |
| `api_save_meeting_summary` | → Rust | Persist edited summary [frontend/src/hooks/meeting-details/useMeetingData.ts:103]() |
| `api_save_meeting_title` | → Rust | Update meeting title [frontend/src/hooks/meeting-details/useMeetingData.ts:50]() |
| `api_get_model_config` | → Rust | Load LLM provider config [frontend/src/hooks/meeting-details/useModelConfiguration.ts:27]() |
| `api_save_model_config` | → Rust | Persist LLM provider config [frontend/src/hooks/meeting-details/useModelConfiguration.ts:134]() |
| `builtin_ai_is_model_ready` | → Rust | Check built-in model status [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:102]() |

Sources: [frontend/src/hooks/meeting-details/useMeetingData.ts:1-179](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:1-617](), [frontend/src/hooks/meeting-details/useModelConfiguration.ts:1-169](), [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx:1-353]()

---

# Page: Settings Page

# Settings Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/api/api.rs](frontend/src-tauri/src/api/api.rs)
- [frontend/src-tauri/src/database/models.rs](frontend/src-tauri/src/database/models.rs)
- [frontend/src-tauri/src/database/repositories/setting.rs](frontend/src-tauri/src/database/repositories/setting.rs)
- [frontend/src-tauri/src/summary/llm_client.rs](frontend/src-tauri/src/summary/llm_client.rs)
- [frontend/src/app/settings/page.tsx](frontend/src/app/settings/page.tsx)
- [frontend/src/components/BetaSettings.tsx](frontend/src/components/BetaSettings.tsx)
- [frontend/src/components/LanguageSelection.tsx](frontend/src/components/LanguageSelection.tsx)
- [frontend/src/components/ModelDownloadProgress.tsx](frontend/src/components/ModelDownloadProgress.tsx)
- [frontend/src/components/ParakeetModelManager.tsx](frontend/src/components/ParakeetModelManager.tsx)
- [frontend/src/components/PreferenceSettings.tsx](frontend/src/components/PreferenceSettings.tsx)
- [frontend/src/components/RecordingSettings.tsx](frontend/src/components/RecordingSettings.tsx)
- [frontend/src/components/SettingTabs.tsx](frontend/src/components/SettingTabs.tsx)
- [frontend/src/components/SummaryModelSettings.tsx](frontend/src/components/SummaryModelSettings.tsx)
- [frontend/src/components/TranscriptSettings.tsx](frontend/src/components/TranscriptSettings.tsx)
- [frontend/src/components/WhisperModelManager.tsx](frontend/src/components/WhisperModelManager.tsx)
- [frontend/src/lib/parakeet.ts](frontend/src/lib/parakeet.ts)
- [frontend/src/lib/recordingNotification.tsx](frontend/src/lib/recordingNotification.tsx)
- [frontend/src/lib/whisper.ts](frontend/src/lib/whisper.ts)

</details>



This page documents the Settings page of the Meetily Tauri desktop application: its tabbed layout, the child components that compose each section, the Tauri commands each component invokes, and how settings are persisted. The Settings page is a dedicated route (`/settings`) accessible from the main application shell.

For the recording controls and live transcript UI, see page [2.2](). For the Meeting Details page and its inline model settings modal, see page [2.4](). For the AI summary pipeline that consumes the model configuration set here, see page [5](). For the transcription engines whose models are selected here, see page [4]().

---

## Page Structure

The Settings page is implemented in [frontend/src/app/settings/page.tsx]() as the `SettingsPage` default export. It renders a fixed header with a back button and a scrollable content area containing a `Tabs` component from shadcn/ui.

**Tabs defined in `TABS` constant:**

| Tab value | Label | Icon | Child Component |
|---|---|---|---|
| `general` | General | `Settings2` | `PreferenceSettings` |
| `recording` | Recordings | `Mic` | `RecordingSettings` |
| `Transcriptionmodels` | Transcription | `DatabaseIcon` | `TranscriptSettings` |
| `summaryModels` | Summary | `SparkleIcon` | `SummaryModelSettings` |
| `beta` | Beta | `FlaskConical` | `BetaSettings` |

[frontend/src/app/settings/page.tsx:17-23]()

An animated underline indicator tracks the active tab using `framer-motion` with `layoutId="underline"`. The tab position is calculated via `useLayoutEffect` measuring `offsetLeft` and `offsetWidth` of the active `TabsTrigger` element.

[frontend/src/app/settings/page.tsx:55-63]()

On mount, the page loads the saved transcript configuration from the backend via `invoke('api_get_transcript_config')` and syncs it to `ConfigContext` via `setTranscriptModelConfig`.

[frontend/src/app/settings/page.tsx:35-52]()

**Component tree diagram:**

```mermaid
graph TD
  SP["SettingsPage\n(settings/page.tsx)"]
  SP --> Tabs["Tabs\n(shadcn/ui)"]
  Tabs --> T1["TabsContent: general\n→ PreferenceSettings"]
  Tabs --> T2["TabsContent: recording\n→ RecordingSettings"]
  Tabs --> T3["TabsContent: Transcriptionmodels\n→ TranscriptSettings"]
  Tabs --> T4["TabsContent: summaryModels\n→ SummaryModelSettings"]
  Tabs --> T5["TabsContent: beta\n→ BetaSettings"]
  T2 --> DS["DeviceSelection"]
  T3 --> LS["LanguageSelection"]
  T3 --> WMM["ModelManager\n(WhisperModelManager.tsx)"]
  T3 --> PMM["ParakeetModelManager"]
  T4 --> MSM["ModelSettingsModal"]
  T4 --> SMS["SummaryLanguageSettings"]
```

Sources: [frontend/src/app/settings/page.tsx:65-135](), [frontend/src/components/TranscriptSettings.tsx:8-9](), [frontend/src/components/SummaryModelSettings.tsx:6-7]()

---

## General Tab — `PreferenceSettings`

The `PreferenceSettings` component ([frontend/src/components/PreferenceSettings.tsx]()) handles application-wide preferences. It relies on lazy-loaded data from `useConfig` hook.

[frontend/src/components/PreferenceSettings.tsx:11-18]()

### Sections

**Notifications**
A `Switch` that controls meeting start/stop notifications. On change, it updates `notification_preferences.show_recording_started` and `show_recording_stopped` via `updateNotificationSettings` in the config context.

[frontend/src/components/PreferenceSettings.tsx:82-104]()

**Data Storage Locations**
Displays and provides access to Meetily's storage directories. It allows opening the folders via Tauri commands:
- `open_database_folder`: Access the SQLite `meeting_minutes.db`.
- `open_models_folder`: Access downloaded Whisper/Parakeet models.
- `open_recordings_folder`: Access raw audio files.

[frontend/src/components/PreferenceSettings.tsx:113-134]()

**Analytics Consent**
Renders `AnalyticsConsentSwitch` to manage telemetry settings, which are tracked via the `Analytics.track` utility.

[frontend/src/components/PreferenceSettings.tsx:102-104]()

Sources: [frontend/src/components/PreferenceSettings.tsx:1-190]()

---

## Recordings Tab — `RecordingSettings`

`RecordingSettings` ([frontend/src/components/RecordingSettings.tsx]()) manages audio recording preferences, stored via the Rust backend's `RecordingPreferences` struct.

[frontend/src/components/RecordingSettings.tsx:9-15]()

### Sections

**Save Audio Recordings** (`auto_save` toggle)
Controls whether audio files are automatically persisted. Persisted via `invoke('set_recording_preferences', { preferences })`.

[frontend/src/components/RecordingSettings.tsx:124-128]()

**Default Audio Devices**
Renders the `DeviceSelection` component, which manages preferred input (microphone) and system audio devices.

[frontend/src/components/RecordingSettings.tsx:82-97]()

### Tauri commands used

| Command | Purpose |
|---|---|
| `get_recording_preferences` | Load `RecordingPreferences` struct from Rust backend |
| `set_recording_preferences` | Save updated `RecordingPreferences` |
| `get_default_recordings_folder_path` | Retrieve the standard OS path for recordings |

Sources: [frontend/src/components/RecordingSettings.tsx:34-54](), [frontend/src/components/RecordingSettings.tsx:124-144]()

---

## Transcription Tab — `TranscriptSettings`

`TranscriptSettings` ([frontend/src/components/TranscriptSettings.tsx]()) manages the speech-to-text engine selection and model management.

### Engine Selection
Users can choose between:
- **⚡ Parakeet**: Real-time ONNX-based engine. Managed by `ParakeetModelManager`.
- **🏠 Local Whisper**: High-accuracy GGML engine. Managed by `ModelManager` (Whisper).

[frontend/src/components/TranscriptSettings.tsx:124-125]()

### `WhisperModelManager` Implementation
The `ModelManager` ([frontend/src/components/WhisperModelManager.tsx]()) handles the lifecycle of GGML models. It uses `listen` to monitor `model-download-progress` and `model-download-complete` events from the Rust backend.

[frontend/src/components/WhisperModelManager.tsx:132-157](), [frontend/src/components/WhisperModelManager.tsx:160-197]()

### `LanguageSelection`
The `LanguageSelection` component ([frontend/src/components/LanguageSelection.tsx]()) allows setting the transcription language. It supports 100+ languages but restricts `parakeet` to `auto` or `auto-translate` modes.

[frontend/src/components/LanguageSelection.tsx:133-137]()

Sources: [frontend/src/components/TranscriptSettings.tsx:1-132](), [frontend/src/components/WhisperModelManager.tsx:1-200](), [frontend/src/components/LanguageSelection.tsx:1-170]()

---

## Summary Tab — `SummaryModelSettings`

`SummaryModelSettings` ([frontend/src/components/SummaryModelSettings.tsx]()) handles LLM configuration and the **Auto Summary** toggle.

### LLM Configuration
It uses `ModelSettingsModal` to configure providers like `ollama`, `openai`, `anthropic`, `groq`, `openrouter`, or `builtin-ai`.

[frontend/src/components/SummaryModelSettings.tsx:145-151]()

### Persistence Flow
When a user saves LLM settings, the component calls `api_save_model_config` and emits a `model-config-updated` event to sync other UI parts (like the Meeting Details sidebar).

[frontend/src/components/SummaryModelSettings.tsx:102-123]()

**Diagram: Model Config Data Flow**

```mermaid
sequenceDiagram
    participant UI as ModelSettingsModal
    participant API as Tauri Commands (api.rs)
    participant Repo as SettingsRepository
    participant DB as SQLite (settings table)

    UI->>API: invoke("api_save_model_config", config)
    API->>Repo: SettingsRepository::save_model_config(pool, ...)
    Repo->>DB: INSERT INTO settings ... ON CONFLICT UPDATE
    DB-->>Repo: OK
    Repo-->>API: OK
    API-->>UI: Success Toast
```

Sources: [frontend/src-tauri/src/database/repositories/setting.rs:41-68](), [frontend/src/components/SummaryModelSettings.tsx:102-123]()

---

## Tauri Command Reference Summary

| Command | File Path | Purpose |
|---|---|---|
| `api_get_transcript_config` | [frontend/src-tauri/src/api/api.rs:1145]() | Load STT engine and model from `transcript_settings` table. |
| `api_save_transcript_config` | [frontend/src-tauri/src/api/api.rs:1159]() | Save STT engine/model. |
| `api_get_model_config` | [frontend/src-tauri/src/api/api.rs:1043]() | Load LLM provider config from `settings` table. |
| `api_save_model_config` | [frontend/src-tauri/src/api/api.rs:1071]() | Save LLM provider, model, and endpoint. |
| `api_get_api_key` | [frontend/src-tauri/src/api/api.rs:1094]() | Retrieve encrypted API keys for providers. |
| `api_save_api_key` | [frontend/src-tauri/src/api/api.rs:1106]() | Persist provider API keys. |

Sources: [frontend/src-tauri/src/api/api.rs:1040-1200](), [frontend/src-tauri/src/database/repositories/setting.rs:1-220]()

---

# Page: Audio Recording System

# Audio Recording System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/audio_processing.rs](frontend/src-tauri/src/audio/audio_processing.rs)
- [frontend/src-tauri/src/audio/pipeline.rs](frontend/src-tauri/src/audio/pipeline.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs](frontend/src-tauri/src/audio/recording_commands.rs)
- [frontend/src-tauri/src/audio/recording_manager.rs](frontend/src-tauri/src/audio/recording_manager.rs)
- [frontend/src-tauri/src/audio/recording_saver.rs](frontend/src-tauri/src/audio/recording_saver.rs)
- [frontend/src-tauri/src/audio/recording_state.rs](frontend/src-tauri/src/audio/recording_state.rs)
- [frontend/src-tauri/src/audio/stream.rs](frontend/src-tauri/src/audio/stream.rs)
- [frontend/src-tauri/src/audio/system_detector.rs](frontend/src-tauri/src/audio/system_detector.rs)
- [frontend/src-tauri/src/audio/transcription/worker.rs](frontend/src-tauri/src/audio/transcription/worker.rs)
- [frontend/src/components/ConfidenceIndicator.tsx](frontend/src/components/ConfidenceIndicator.tsx)

</details>



This page covers the Rust audio recording subsystem: its major components, how they are composed, what audio processing occurs in the capture pipeline, and which Tauri commands expose the system to the frontend.

For incremental audio saving and crash recovery, see [Incremental Saving and Crash Recovery](#3.3). For platform-specific system audio capture backends (CoreAudio, ScreenCaptureKit), see [Audio Capture Backends](#3.2). For real-time audio level monitoring and device selection UI, see [Device Selection and Audio Level Monitoring](#3.4). For transcription engines that consume the VAD output, see [Transcription Engines](#4).

---

## Component Overview

The audio recording subsystem is entirely implemented in Rust under `frontend/src-tauri/src/audio/`.

The primary types and their responsibilities:

| Type | File | Responsibility |
|---|---|---|
| `RecordingManager` | `recording_manager.rs` | Top-level coordinator; owns all sub-components [frontend/src-tauri/src/audio/recording_manager.rs:25-32]() |
| `RecordingState` | `recording_state.rs` | Shared atomic state, error tracking, and buffer pool [frontend/src-tauri/src/audio/recording_state.rs:95-127]() |
| `AudioStreamManager` | `stream.rs` | Orchestrates the lifecycle of per-device audio streams [frontend/src-tauri/src/audio/recording_manager.rs:27]() |
| `AudioCapture` | `pipeline.rs` | Per-device processor; handles resampling and enhancement [frontend/src-tauri/src/audio/pipeline.rs:193-214]() |
| `AudioMixerRingBuffer` | `pipeline.rs` | Synchronized accumulation of mic + system samples [frontend/src-tauri/src/audio/pipeline.rs:18-23]() |
| `ProfessionalAudioMixer` | `pipeline.rs` | Combines mic and system windows into a single mixed stream [frontend/src-tauri/src/audio/pipeline.rs:147-149]() |
| `AudioPipelineManager` | `pipeline.rs` | Drives the background mixing and VAD loop [frontend/src-tauri/src/audio/recording_manager.rs:28]() |
| `ContinuousVadProcessor` | `vad.rs` | Silero-based speech segmentation at 16 kHz [frontend/src-tauri/src/audio/pipeline.rs:14]() |
| `RecordingSaver` | `recording_saver.rs` | Receives mixed audio chunks; manages `IncrementalAudioSaver` [frontend/src-tauri/src/audio/recording_saver.rs:50-58]() |
| `AudioDeviceMonitor` | `device_monitor.rs` | Detects device disconnect/reconnect events [frontend/src-tauri/src/audio/recording_manager.rs:30]() |

Global singleton state in `recording_commands.rs`:
- `IS_RECORDING: AtomicBool` — Canonical recording flag [frontend/src-tauri/src/audio/recording_commands.rs:39]()
- `RECORDING_MANAGER: Mutex<Option<RecordingManager>>` — Keeps manager alive during recording [frontend/src-tauri/src/audio/recording_commands.rs:42]()
- `TRANSCRIPTION_TASK: Mutex<Option<JoinHandle<()>>>` — Holds the async transcription worker [frontend/src-tauri/src/audio/recording_commands.rs:43]()

---

**Component Composition**

```mermaid
graph TD
    RC["\"recording_commands.rs\nstart_recording_with_meeting_name()\""]
    RM["\"RecordingManager\nrecording_manager.rs\""]
    RS["\"RecordingState\nrecording_state.rs\""]
    ASM["\"AudioStreamManager\nstream.rs\""]
    APM["\"AudioPipelineManager\npipeline.rs\""]
    RSAVER["\"RecordingSaver\nrecording_saver.rs\""]
    ADM["\"AudioDeviceMonitor\ndevice_monitor.rs\""]
    AS_MIC["\"AudioStream (Microphone)\nStreamBackend::Cpal\""]
    AS_SYS["\"AudioStream (System)\nStreamBackend::Cpal or CoreAudio\""]
    AP["\"AudioPipeline\npipeline.rs\""]
    AMRB["\"AudioMixerRingBuffer\""]
    PAM["\"ProfessionalAudioMixer\""]
    VAD["\"ContinuousVadProcessor\nvad.rs\""]
    INCS["\"IncrementalAudioSaver\nincremental_saver.rs\""]

    RC -->|"new() + start_recording()"| RM
    RM --> RS
    RM --> ASM
    RM --> APM
    RM --> RSAVER
    RM --> ADM
    ASM --> AS_MIC
    ASM --> AS_SYS
    APM --> AP
    AP --> AMRB
    AP --> PAM
    AP --> VAD
    RSAVER --> INCS
```

Sources: [frontend/src-tauri/src/audio/recording_manager.rs:25-52](), [frontend/src-tauri/src/audio/recording_commands.rs:38-46]()

---

## Audio Data Flow

Audio travels from hardware capture callbacks through a chain of processing stages before reaching the transcription engines and the audio file on disk.

**End-to-End Data Flow**

```mermaid
flowchart TD
    subgraph Capture["\"Capture Layer (stream.rs)\""]
        MIC["\"Microphone\n(CPAL build_input_stream)\""]
        SYS["\"System Audio\n(ScreenCaptureKit / CoreAudio)\""]
    end

    subgraph Processing["\"Per-Device Processing (AudioCapture - pipeline.rs)\""]
        AC["\"AudioCapture::process_audio_data()\n1. audio_to_mono()\n2. resample to 48 kHz\n3. HighPassFilter (80 Hz)\n4. NoiseSuppressionProcessor (RNNoise)\n5. LoudnessNormalizer (EBU R128)\""]
        NOTE["\"Steps 3-5 applied to\nmicrophone ONLY\""]
    end

    subgraph State["\"Shared Channel (recording_state.rs)\""]
        CHAN["\"RecordingState::send_audio_chunk()\nmpsc::UnboundedSender<AudioChunk>\""]
    end

    subgraph Pipeline["\"Mixing Pipeline (pipeline.rs / AudioPipeline)\""]
        RING["\"AudioMixerRingBuffer\n.add_samples()\n600ms window, 400ms max buffer\""]
        EXTRACT["\"AudioMixerRingBuffer::extract_window()\nzero-pad if one stream is silent\""]
        MIX["\"ProfessionalAudioMixer::mix_window()\nsum + soft clip at ±1.0\""]
    end

    subgraph Sinks["\"Output Sinks\""]
        VAD["\"ContinuousVadProcessor::process_audio()\nresample to 16 kHz\nSilero VAD (VadSession)\""]
        SEG["\"SpeechSegment\nsamples + timestamps\""]
        TRANS["\"transcription_sender\n(mpsc channel to Whisper/Parakeet)\""]
        SAVER["\"RecordingSaver / IncrementalAudioSaver\n30s checkpoint files → audio.mp4\""]
    end

    MIC --> AC
    SYS --> AC
    AC --> CHAN
    CHAN --> RING
    RING --> EXTRACT
    EXTRACT --> MIX
    MIX --> VAD
    MIX --> SAVER
    VAD --> SEG
    SEG --> TRANS
```

Sources: [frontend/src-tauri/src/audio/pipeline.rs:216-383](), [frontend/src-tauri/src/audio/pipeline.rs:18-143](), [frontend/src-tauri/src/audio/vad.rs:87-110]()

---

## Audio Capture and Per-Device Processing

### AudioCapture

`AudioCapture` [frontend/src-tauri/src/audio/pipeline.rs:193-214]() is created once per device. It runs inside the audio callback (CPAL or Core Audio polling) and is cloned cheaply via `Arc`. The key entry point is `process_audio_data(&self, data: &[f32])`.

**Processing steps in `process_audio_data`:**

1. **Mono conversion** — `audio_to_mono()` averages stereo to mono [frontend/src-tauri/src/audio/pipeline.rs:242]().
2. **Resampling to 48 kHz** — Uses a `SincFixedIn<f32>` resampler [frontend/src-tauri/src/audio/pipeline.rs:271](). 
3. **High-pass filter** (`HighPassFilter`, cutoff 80 Hz) — First-order IIR filter, microphone only [frontend/src-tauri/src/audio/pipeline.rs:319]().
4. **Noise suppression** (`NoiseSuppressionProcessor`, RNNoise) — Microphone only [frontend/src-tauri/src/audio/pipeline.rs:327]().
5. **Loudness normalization** (`LoudnessNormalizer`, EBU R128) — Targets −23 LUFS. Microphone only [frontend/src-tauri/src/audio/pipeline.rs:335]().

The processed `AudioChunk` is sent via `RecordingState::send_audio_chunk()` [frontend/src-tauri/src/audio/pipeline.rs:366]().

Sources: [frontend/src-tauri/src/audio/pipeline.rs:216-383](), [frontend/src-tauri/src/audio/audio_processing.rs:147-341]()

### AudioStream and Stream Backends

`AudioStream` [frontend/src-tauri/src/audio/stream.rs:32-35]() wraps a `StreamBackend` enum supporting CPAL and macOS Core Audio [frontend/src-tauri/src/audio/stream.rs:17-25](). Microphone always uses CPAL, while system audio uses the backend selected in global configuration [frontend/src-tauri/src/audio/stream.rs:65-68]().

Sources: [frontend/src-tauri/src/audio/stream.rs:41-103](), [frontend/src-tauri/src/audio/stream.rs:143-234]()

---

## Mixing: AudioMixerRingBuffer and ProfessionalAudioMixer

`AudioMixerRingBuffer` [frontend/src-tauri/src/audio/pipeline.rs:18-23]() maintains two `VecDeque<f32>` buffers. It uses 600ms windows for mixing with a 400ms max buffer safety limit to handle system audio jitter [frontend/src-tauri/src/audio/pipeline.rs:28-35]().

`ProfessionalAudioMixer::mix_window()` [frontend/src-tauri/src/audio/pipeline.rs:154-190]() combines mic and system audio. It pre-scales system audio to 70% to leave headroom for the microphone [frontend/src-tauri/src/audio/pipeline.rs:165]().

Sources: [frontend/src-tauri/src/audio/pipeline.rs:18-143](), [frontend/src-tauri/src/audio/pipeline.rs:146-190]()

---

## Voice Activity Detection

`ContinuousVadProcessor` [frontend/src-tauri/src/audio/vad.rs:17-29]() wraps `VadSession` from `silero_rs`.

**Configuration:**

| Parameter | Value |
|---|---|
| VAD internal sample rate | 16 kHz [frontend/src-tauri/src/audio/vad.rs:34]() |
| Positive speech threshold | 0.50 [frontend/src-tauri/src/audio/vad.rs:43]() |
| Redemption time | Configurable (default 2000 ms) [frontend/src-tauri/src/audio/vad.rs:49]() |
| Minimum speech time | 250 ms [frontend/src-tauri/src/audio/vad.rs:56]() |

`process_audio()` resamples 48 kHz mixed audio to 16 kHz with anti-aliasing before VAD processing [frontend/src-tauri/src/audio/vad.rs:114-160]().

Sources: [frontend/src-tauri/src/audio/vad.rs:31-83](), [frontend/src-tauri/src/audio/vad.rs:87-160]()

---

## RecordingManager State Machine

`RecordingManager` [frontend/src-tauri/src/audio/recording_manager.rs:25-32]() coordinates all audio components. It is created fresh at the start of each session via `RecordingManager::new()` [frontend/src-tauri/src/audio/recording_manager.rs:39]().

**Recording lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Recording: "start_recording()\nRecordingState::start_recording()"
    Recording --> Paused: "pause_recording()\nRecordingState::pause_recording()"
    Paused --> Recording: "resume_recording()\nRecordingState::resume_recording()"
    Recording --> Stopping: "stop_recording()\nRecordingState::stop_recording()"
    Stopping --> Idle: "RecordingSaver::finalize()"
```

Sources: [frontend/src-tauri/src/audio/recording_manager.rs:63-142](), [frontend/src-tauri/src/audio/recording_state.rs:151-175]()

---

## Recording Saver and Incremental Checkpoints

`RecordingSaver` [frontend/src-tauri/src/audio/recording_saver.rs:50-58]() manages audio persistence. If `auto_save` is enabled, it initializes an `IncrementalAudioSaver` [frontend/src-tauri/src/audio/recording_saver.rs:152]().

- **Incremental Checkpoints**: `IncrementalAudioSaver` writes 30-second checkpoint files [frontend/src-tauri/src/audio/incremental_saver.rs:21]().
- **Finalization**: `finalize()` merges checkpoints into `audio.mp4` using FFmpeg's concat demuxer [frontend/src-tauri/src/audio/incremental_saver.rs:132-133]().
- **Transcripts**: `TranscriptSegment` records are written to `transcripts.json` incrementally [frontend/src-tauri/src/audio/recording_saver.rs:114-118]().

Sources: [frontend/src-tauri/src/audio/recording_saver.rs:140-223](), [frontend/src-tauri/src/audio/incremental_saver.rs:17-50](), [frontend/src-tauri/src/audio/audio_processing.rs:35-58]()

---

## Tauri Command Surface

Commands are registered in `lib.rs` and exposed to the frontend.

**Recording Control**

| Command | Rust Handler | Notes |
|---|---|---|
| `start_recording` | `recording_commands.rs` | Starts with default devices [frontend/src-tauri/src/audio/recording_commands.rs:69]() |
| `stop_recording` | `recording_commands.rs` | Finalizes saving and stops streams [frontend/src-tauri/src/audio/recording_commands.rs:207]() |
| `pause_recording` | `recording_commands.rs` | Sets pause flag in `RecordingState` [frontend/src-tauri/src/audio/recording_commands.rs:277]() |
| `resume_recording` | `recording_commands.rs` | Resumes audio flow [frontend/src-tauri/src/audio/recording_commands.rs:290]() |

**Checkpoint Recovery**

| Command | Rust Handler | Notes |
|---|---|---|
| `recover_audio_from_checkpoints` | `incremental_saver.rs` | Merges orphaned checkpoints after a crash [frontend/src-tauri/src/audio/incremental_saver.rs:117]() |
| `has_audio_checkpoints` | `incremental_saver.rs` | Checks for existing `.checkpoints/` directory [frontend/src-tauri/src/audio/incremental_saver.rs:140]() |

Sources: [frontend/src-tauri/src/audio/recording_commands.rs:65-303](), [frontend/src-tauri/src/audio/incremental_saver.rs:117-145]()

---

# Page: Audio Pipeline and Recording Manager

# Audio Pipeline and Recording Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/audio_processing.rs](frontend/src-tauri/src/audio/audio_processing.rs)
- [frontend/src-tauri/src/audio/device_detection.rs](frontend/src-tauri/src/audio/device_detection.rs)
- [frontend/src-tauri/src/audio/pipeline.rs](frontend/src-tauri/src/audio/pipeline.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs](frontend/src-tauri/src/audio/recording_commands.rs)
- [frontend/src-tauri/src/audio/recording_manager.rs](frontend/src-tauri/src/audio/recording_manager.rs)
- [frontend/src-tauri/src/audio/recording_saver.rs](frontend/src-tauri/src/audio/recording_saver.rs)
- [frontend/src-tauri/src/audio/recording_state.rs](frontend/src-tauri/src/audio/recording_state.rs)
- [frontend/src-tauri/src/audio/stream.rs](frontend/src-tauri/src/audio/stream.rs)
- [frontend/src-tauri/src/audio/system_detector.rs](frontend/src-tauri/src/audio/system_detector.rs)
- [frontend/src-tauri/src/audio/transcription/mod.rs](frontend/src-tauri/src/audio/transcription/mod.rs)
- [frontend/src-tauri/src/audio/transcription/parakeet_provider.rs](frontend/src-tauri/src/audio/transcription/parakeet_provider.rs)
- [frontend/src-tauri/src/audio/transcription/provider.rs](frontend/src-tauri/src/audio/transcription/provider.rs)
- [frontend/src-tauri/src/audio/transcription/whisper_provider.rs](frontend/src-tauri/src/audio/transcription/whisper_provider.rs)
- [frontend/src-tauri/src/audio/transcription/worker.rs](frontend/src-tauri/src/audio/transcription/worker.rs)
- [frontend/src-tauri/src/audio/vad.rs](frontend/src-tauri/src/audio/vad.rs)
- [frontend/src/components/ConfidenceIndicator.tsx](frontend/src/components/ConfidenceIndicator.tsx)

</details>



## Purpose and Scope

This page documents the Rust audio recording subsystem: the `RecordingManager` orchestration layer, the `AudioPipeline` mixing and buffering logic, the per-device `AudioCapture` processing chain, the `ContinuousVadProcessor` for speech segmentation, and the Tauri command surface for recording lifecycle control.

The system is designed for high-fidelity, low-latency capture of both microphone and system audio (e.g., Zoom/Teams calls) with real-time speech-to-text integration.

---

## Component Map

The diagram below bridges descriptive system names to the actual Rust structs and the source files they live in.

**Component hierarchy mapped to source files**

```mermaid
graph TD
  subgraph "recording_commands.rs"
    IS_RECORDING["IS_RECORDING\n(AtomicBool)"]
    RECORDING_MANAGER["RECORDING_MANAGER\n(Mutex<Option<RecordingManager>>)"]
    TRANSCRIPTION_TASK["TRANSCRIPTION_TASK\n(Mutex<Option<JoinHandle>>)"]
    TRANSCRIPT_LISTENER_ID["TRANSCRIPT_LISTENER_ID\n(Mutex<Option<tauri::EventId>>)"]
  end

  subgraph "recording_manager.rs"
    RecordingManager["RecordingManager"]
  end

  subgraph "recording_state.rs"
    RecordingState["RecordingState (Arc)"]
  end

  subgraph "stream.rs"
    AudioStreamManager["AudioStreamManager"]
    AudioStream_M["AudioStream\n(Microphone)"]
    AudioStream_S["AudioStream\n(System)"]
  end

  subgraph "pipeline.rs"
    AudioPipelineManager["AudioPipelineManager"]
    AudioPipeline["AudioPipeline\n(background task)"]
    AudioCapture["AudioCapture\n(per-device)"]
    AudioMixerRingBuffer["AudioMixerRingBuffer"]
    ProfessionalAudioMixer["ProfessionalAudioMixer"]
  end

  subgraph "vad.rs"
    ContinuousVadProcessor["ContinuousVadProcessor"]
  end

  subgraph "recording_saver.rs"
    RecordingSaver["RecordingSaver"]
  end

  RECORDING_MANAGER --> RecordingManager
  RecordingManager --> RecordingState
  RecordingManager --> AudioStreamManager
  RecordingManager --> AudioPipelineManager
  RecordingManager --> RecordingSaver

  AudioStreamManager --> AudioStream_M
  AudioStreamManager --> AudioStream_S
  AudioStream_M --> AudioCapture
  AudioStream_S --> AudioCapture

  AudioPipelineManager --> AudioPipeline
  AudioPipeline --> AudioMixerRingBuffer
  AudioPipeline --> ProfessionalAudioMixer
  AudioPipeline --> ContinuousVadProcessor
```

Sources: [frontend/src-tauri/src/audio/recording_manager.rs:25-53](), [frontend/src-tauri/src/audio/pipeline.rs:680-697](), [frontend/src-tauri/src/audio/recording_commands.rs:39-46]()

---

## Audio Data Flow

The diagram below maps each data channel to its Rust type, connecting capture callbacks through mixing and VAD to the two consumers: the audio saver and the transcription task.

**Audio data flow — channel types and code entry points**

```mermaid
flowchart LR
  subgraph "CPAL / CoreAudio callbacks"
    CB_MIC["mic callback\nf32 samples"]
    CB_SYS["sys callback\nf32 samples"]
  end

  subgraph "AudioCapture (pipeline.rs)"
    PROC_MIC["process_audio_data()\nmono + resample + enhance\nAudioChunk Microphone"]
    PROC_SYS["process_audio_data()\nmono + resample\nAudioChunk System"]
  end

  subgraph "RecordingState (recording_state.rs)"
    AUDIO_SENDER["audio_sender\nUnboundedSender-AudioChunk"]
  end

  subgraph "AudioPipeline (pipeline.rs)"
    RING_BUF["AudioMixerRingBuffer\nadd_samples()"]
    MIXER["ProfessionalAudioMixer\nmix_window()"]
    VAD_PROC["ContinuousVadProcessor\nprocess_audio()"]
    REC_CH["recording_sender_for_mixed\nUnboundedSender-AudioChunk"]
    XSCR_CH["transcription_sender\nUnboundedSender-AudioChunk"]
  end

  subgraph "RecordingSaver (recording_saver.rs)"
    INCR_SAVE["IncrementalAudioSaver\nadd_chunk()"]
  end

  subgraph "worker.rs"
    XSCR_TASK["start_transcription_task()"]
  end

  CB_MIC --> PROC_MIC --> AUDIO_SENDER
  CB_SYS --> PROC_SYS --> AUDIO_SENDER
  AUDIO_SENDER --> RING_BUF --> MIXER
  MIXER --> REC_CH --> INCR_SAVE
  MIXER --> VAD_PROC
  VAD_PROC -->|"SpeechSegment"| XSCR_CH --> XSCR_TASK
```

Sources: [frontend/src-tauri/src/audio/pipeline.rs:609-644](), [frontend/src-tauri/src/audio/recording_manager.rs:70-141](), [frontend/src-tauri/src/audio/transcription/worker.rs:45-50]()

---

## RecordingManager

`RecordingManager` ([frontend/src-tauri/src/audio/recording_manager.rs:25-52]()) is the top-level coordinator for one recording session. A fresh instance is created for each recording by `recording_commands.rs` and kept alive in the `RECORDING_MANAGER` static for the duration of the session.

### Fields

| Field | Type | Role |
|---|---|---|
| `state` | `Arc<RecordingState>` | Shared atomic flags and the pipeline channel |
| `stream_manager` | `AudioStreamManager` | Owns active CPAL/CoreAudio streams |
| `pipeline_manager` | `AudioPipelineManager` | Owns the background mixing task |
| `recording_saver` | `RecordingSaver` | Accumulates mixed audio, writes checkpoints |
| `device_monitor` | `Option<AudioDeviceMonitor>` | Watches for device disconnect events |
| `device_event_receiver` | `Option<mpsc::UnboundedReceiver<DeviceEvent>>` | Receives device-related status updates |

### Start sequence

`start_recording()` ([frontend/src-tauri/src/audio/recording_manager.rs:63-141]()) runs the following steps:

1. Creates `(transcription_sender, transcription_receiver)` unbounded channel pair.
2. Calls `recording_saver.start_accumulation(auto_save)` to create the mixed-audio channel and get a `recording_sender` ([frontend/src-tauri/src/audio/recording_saver.rs:140-148]()).
3. Calls `state.start_recording()` — sets `is_recording = true`, captures the wall-clock start time ([frontend/src-tauri/src/audio/recording_state.rs:152-159]()).
4. Calls `pipeline_manager.start(...)` passing both senders, spawning the `AudioPipeline` background task.
5. Sleeps 50ms to allow the pipeline to fully initialize.
6. Calls `stream_manager.start_streams(...)` to start CPAL or CoreAudio callbacks ([frontend/src-tauri/src/audio/recording_manager.rs:126]()).
7. Starts `AudioDeviceMonitor` to detect disconnects.
8. Returns `transcription_receiver` to the caller.

---

## RecordingState

`RecordingState` ([frontend/src-tauri/src/audio/recording_state.rs:95-127]()) is a lock-minimal, `Arc`-shared structure holding all per-session flags and the channel into the pipeline.

### Key fields

| Field | Type | Purpose |
|---|---|---|
| `is_recording` | `AtomicBool` | Primary recording flag |
| `is_paused` | `AtomicBool` | Set during pause; causes `send_audio_chunk` to discard chunks |
| `is_reconnecting` | `AtomicBool` | Set while attempting Bluetooth device reconnection |
| `audio_sender` | `Mutex<Option<UnboundedSender<AudioChunk>>>` | Pipeline input; cleared on `stop_recording()` to close channel |
| `recording_start` | `Mutex<Option<Instant>>` | Timestamp for duration and `AudioChunk.timestamp` calculation |
| `total_pause_duration` | `Mutex<Duration>` | Accumulated pause time; subtracted when computing active duration |

### State machine

**RecordingState lifecycle transitions**

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Recording: "start_recording()"
  Recording --> Paused: "pause_recording()"
  Paused --> Recording: "resume_recording()"
  Recording --> Idle: "stop_recording()"
  Paused --> Idle: "stop_recording()"
```

Sources: [frontend/src-tauri/src/audio/recording_state.rs:152-211]()

---

## AudioCapture (Per-Device Processing)

`AudioCapture` ([frontend/src-tauri/src/audio/pipeline.rs:193-214]()) is instantiated once per device inside the stream creation path. It handles raw sample ingestion, resampling, and enhancement.

### Processing chain

**Per-device processing steps in process_audio_data()**

```mermaid
flowchart TD
  A["raw f32 samples\n(CPAL/CoreAudio callback)"] --> B["audio_to_mono()\nfirst 2 channels only\nif channels > 1"]
  B --> C{"needs_resampling?"}
  C -->|"yes"| D["SincFixedIn resampler\npersistent buffering\noutput: 48000 Hz"]
  C -->|"no"| E{"DeviceType?"}
  D --> E
  E -->|"Microphone"| F["HighPassFilter.process()\ncutoff 80 Hz"]
  F --> G{"RNNOISE_APPLY_ENABLED?"}
  G -->|"true"| H["NoiseSuppressionProcessor.process()\nRNNoise 480-sample frames"]
  G -->|"false"| I
  H --> I["LoudnessNormalizer.normalize_loudness()\nEBU R128 target -23 LUFS"]
  E -->|"System"| J["no enhancement"]
  I --> K["AudioChunk\ndata, sample_rate=48000\ntimestamp, chunk_id, device_type"]
  J --> K
  K --> L["RecordingState.send_audio_chunk()"]
```

### Resampling and Enhancement

The system uses `SincFixedIn` for high-quality resampling to 48kHz ([frontend/src-tauri/src/audio/pipeline.rs:320-364]()). Microphone audio undergoes a professional enhancement chain ([frontend/src-tauri/src/audio/pipeline.rs:514-572]()):
1. **High-pass filter**: Removes sub-80Hz rumble.
2. **Noise suppression**: RNNoise implementation for background noise removal.
3. **Loudness normalization**: Stateful EBU R128 normalizer targeting -23 LUFS ([frontend/src-tauri/src/audio/audio_processing.rs:147-186]()).

Sources: [frontend/src-tauri/src/audio/pipeline.rs:386-645]()

---

## AudioPipeline: Ring Buffer and Mixing

`AudioPipeline` runs in a background task, receiving `AudioChunk` objects from the `audio_sender` channel.

### AudioMixerRingBuffer

`AudioMixerRingBuffer` ([frontend/src-tauri/src/audio/pipeline.rs:18-47]()) maintains separate queues for mic and system audio to align them temporally before mixing.

| Property | Value | Purpose |
|---|---|---|
| Window size | 600ms | Fixed mixing window ([frontend/src-tauri/src/audio/pipeline.rs:28-29]()) |
| Max buffer size | 400ms | Safety limit to handle jitter/latency ([frontend/src-tauri/src/audio/pipeline.rs:35]()) |

### ProfessionalAudioMixer

The `ProfessionalAudioMixer` ([frontend/src-tauri/src/audio/pipeline.rs:147-152]()) combines streams with soft scaling. System audio is pre-scaled to 70% to ensure microphone clarity ([frontend/src-tauri/src/audio/pipeline.rs:165-166]()).

---

## ContinuousVadProcessor

`ContinuousVadProcessor` ([frontend/src-tauri/src/audio/vad.rs:17-29]()) manages speech segmentation using Silero VAD.

### Configuration

| Parameter | Value | Note |
|---|---|---|
| VAD Sample Rate | 16,000 Hz | Hard requirement for Silero ([frontend/src-tauri/src/audio/vad.rs:34]()) |
| Redemption Time | Variable | Bridges natural pauses; defaults to 2000ms ([frontend/src-tauri/src/audio/vad.rs:49]()) |
| Min Speech Time | 250ms | Prevents tiny fragments Whisper might reject ([frontend/src-tauri/src/audio/vad.rs:56]()) |

`process_audio()` resamples the 48kHz mixed stream to 16kHz before VAD analysis ([frontend/src-tauri/src/audio/vad.rs:87-93]()).

---

## Tauri Command Surface

Commands are registered to bridge the frontend to the Rust audio backend.

### Recording lifecycle

| Tauri command | Rust handler | Notes |
|---|---|---|
| `start_recording` | `recording_commands.rs::start_recording` | Validates model availability first; emits `transcription-error` if models are missing ([frontend/src-tauri/src/audio/recording_commands.rs:94-106]()). |
| `stop_recording` | `recording_commands.rs::stop_recording` | Gracefully stops streams, flushes pipeline, and finalizes audio encoding. |
| `is_recording` | `recording_commands.rs::is_recording` | Returns the state of `IS_RECORDING` atomic ([frontend/src-tauri/src/audio/recording_commands.rs:39]()). |

Sources: [frontend/src-tauri/src/audio/recording_commands.rs:68-106]()

---

# Page: Audio Capture Backends

# Audio Capture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/Info.plist](frontend/src-tauri/Info.plist)
- [frontend/src-tauri/src/audio/capture/backend_config.rs](frontend/src-tauri/src/audio/capture/backend_config.rs)
- [frontend/src-tauri/src/audio/capture/core_audio.rs](frontend/src-tauri/src/audio/capture/core_audio.rs)
- [frontend/src-tauri/src/audio/capture/system.rs](frontend/src-tauri/src/audio/capture/system.rs)
- [frontend/src-tauri/src/audio/devices/configuration.rs](frontend/src-tauri/src/audio/devices/configuration.rs)
- [frontend/src-tauri/src/audio/devices/fallback.rs](frontend/src-tauri/src/audio/devices/fallback.rs)
- [frontend/src-tauri/src/audio/devices/microphone.rs](frontend/src-tauri/src/audio/devices/microphone.rs)
- [frontend/src-tauri/src/audio/devices/mod.rs](frontend/src-tauri/src/audio/devices/mod.rs)
- [frontend/src-tauri/src/audio/devices/platform/macos.rs](frontend/src-tauri/src/audio/devices/platform/macos.rs)
- [frontend/src-tauri/src/audio/devices/platform/windows.rs](frontend/src-tauri/src/audio/devices/platform/windows.rs)
- [frontend/src-tauri/src/audio/devices/speakers.rs](frontend/src-tauri/src/audio/devices/speakers.rs)
- [frontend/src-tauri/src/audio/diagnostics.rs](frontend/src-tauri/src/audio/diagnostics.rs)
- [frontend/src-tauri/src/audio/ffmpeg_mixer.rs](frontend/src-tauri/src/audio/ffmpeg_mixer.rs)
- [frontend/src-tauri/src/audio/hardware_detector.rs](frontend/src-tauri/src/audio/hardware_detector.rs)
- [frontend/src-tauri/src/audio/permissions.rs](frontend/src-tauri/src/audio/permissions.rs)
- [frontend/src-tauri/src/audio/recording_preferences.rs](frontend/src-tauri/src/audio/recording_preferences.rs)
- [frontend/src-tauri/src/whisper_engine/_stderr_suppressor.rs](frontend/src-tauri/src/whisper_engine/_stderr_suppressor.rs)
- [frontend/src-tauri/src/whisper_engine/acceleration.rs](frontend/src-tauri/src/whisper_engine/acceleration.rs)
- [frontend/src-tauri/src/whisper_engine/mod.rs](frontend/src-tauri/src/whisper_engine/mod.rs)
- [frontend/src/components/AudioBackendSelector.tsx](frontend/src/components/AudioBackendSelector.tsx)

</details>



This page documents the platform-specific system audio capture backends used in Meetily's Rust audio layer. It covers the `AudioCaptureBackend` enum and `BackendConfig` global, the CoreAudio and ScreenCaptureKit backend implementations, device discovery helpers, and the Bluetooth microphone fallback strategy on macOS.

For higher-level information about how these backends are composed into the full recording pipeline, see [Audio Pipeline and Recording Manager](#3.1). For device selection UI and audio level monitoring, see [3.4 Device Selection and Audio Level Monitoring]().

---

## Backend Selection

System audio capture on macOS can be performed using one of two backends. The `AudioCaptureBackend` enum in [frontend/src-tauri/src/audio/capture/backend_config.rs:10-19]() defines both variants:

| Variant | Platform | Description |
|---|---|---|
| `ScreenCaptureKit` | macOS, others | CPAL with ScreenCaptureKit host. Higher-level Apple API, good compatibility. |
| `CoreAudio` | macOS only | Direct Core Audio API. Uses aggregate device + process tap. Lower latency. |

The **default backend on macOS is `CoreAudio`** [frontend/src-tauri/src/audio/capture/backend_config.rs:78-79](). On all other platforms, `ScreenCaptureKit` is the only available option [frontend/src-tauri/src/audio/capture/backend_config.rs:70-74]().

Sources: [frontend/src-tauri/src/audio/capture/backend_config.rs:10-84]()

### BackendConfig Global

A process-wide singleton `BACKEND_CONFIG` of type `Arc<BackendConfig>` is declared in [frontend/src-tauri/src/audio/capture/backend_config.rs:133-135](). It wraps a `RwLock<AudioCaptureBackend>` to allow safe concurrent reads and exclusive writes.

The public API exposed by this module:

| Function | Description |
|---|---|
| `get_current_backend()` | Returns the active `AudioCaptureBackend` [frontend/src-tauri/src/audio/capture/backend_config.rs:138-140]() |
| `set_current_backend(backend)` | Switches the active backend [frontend/src-tauri/src/audio/capture/backend_config.rs:143-145]() |
| `get_available_backends()` | Lists all backends valid for the current platform [frontend/src-tauri/src/audio/capture/backend_config.rs:148-150]() |

`BackendConfig::reset()` reverts to `AudioCaptureBackend::default()`, which resolves to `CoreAudio` on macOS.

Sources: [frontend/src-tauri/src/audio/capture/backend_config.rs:98-150]()

**Backend selection flow:**

```mermaid
flowchart TD
    BACKEND_CONFIG["BACKEND_CONFIG: Lazy<Arc<BackendConfig>>"]
    get_current_backend["get_current_backend()"]
    set_current_backend["set_current_backend(backend)"]
    RwLock["RwLock<AudioCaptureBackend>"]
    ScreenCaptureKit["AudioCaptureBackend::ScreenCaptureKit"]
    CoreAudio["AudioCaptureBackend::CoreAudio (macOS only)"]
    default_fn["AudioCaptureBackend::default() -> CoreAudio (macOS)"]

    BACKEND_CONFIG --> RwLock
    get_current_backend --> BACKEND_CONFIG
    set_current_backend --> BACKEND_CONFIG
    RwLock --> ScreenCaptureKit
    RwLock --> CoreAudio
    default_fn --> CoreAudio
```

Sources: [frontend/src-tauri/src/audio/capture/backend_config.rs:98-150]()

---

## CoreAudio Backend (macOS)

The CoreAudio backend is implemented in [frontend/src-tauri/src/audio/capture/core_audio.rs](). It captures system audio by creating a **process tap** on the default output device and routing it through a **private aggregate device**.

### Key Types

| Type | Role |
|---|---|
| `CoreAudioCapture` | Entry point. Owns `ca::TapGuard` and aggregate device descriptor. Created via `CoreAudioCapture::new()`. [frontend/src-tauri/src/audio/capture/core_audio.rs:27-30]() |
| `CoreAudioStream` | Async `Stream<Item = f32>` produced after calling `CoreAudioCapture::stream()`. Implements `futures_util::Stream`. [frontend/src-tauri/src/audio/capture/core_audio.rs:34-41]() |
| `AudioContext` | Internal C-compatible struct passed to the CoreAudio IO proc callback. Holds ring buffer producer and waker state. [frontend/src-tauri/src/audio/capture/core_audio.rs:45-52]() |

Sources: [frontend/src-tauri/src/audio/capture/core_audio.rs:27-52]()

### Initialization Sequence

`CoreAudioCapture::new()` performs the following steps:

1. Retrieves the default output device via `ca::System::default_output_device()` [frontend/src-tauri/src/audio/capture/core_audio.rs:66-70]().
2. Creates a **global mono process tap** via `ca::TapDesc::with_mono_global_tap_excluding_processes()` [frontend/src-tauri/src/audio/capture/core_audio.rs:91](). This tap captures all system audio output.
3. Builds a **private aggregate device descriptor** containing only the tap [frontend/src-tauri/src/audio/capture/core_audio.rs:124-145](). Including both the tap and the output device would cause duplicate audio (echo) [frontend/src-tauri/src/audio/capture/core_audio.rs:120-123]().
4. Stores the tap and descriptor. The aggregate device itself is not created until `stream()` is called.

Sources: [frontend/src-tauri/src/audio/capture/core_audio.rs:55-151]()

### Stream Creation

`CoreAudioCapture::stream()` creates the `CoreAudioStream`:

1. Reads the tap's `AudioStreamBasicDescription` (ASBD) to determine format and sample rate [frontend/src-tauri/src/audio/capture/core_audio.rs:100-106]().
2. Allocates a `HeapRb::<f32>` ring buffer split into `producer` (for the IO proc callback) and `consumer` (for the `Stream` poller).
3. Calls `start_device()`, which:
   - Creates a `ca::AggregateDevice` from the stored descriptor.
   - Registers `audio_proc` as the IO proc callback via `create_io_proc_id`.
   - Starts the device with `ca::device_start`.
4. Returns a `CoreAudioStream` holding the consumer end, the started device handle, and the `AudioContext`.

Sources: [frontend/src-tauri/src/audio/capture/core_audio.rs:242-295]()

### IO Proc Callback

`audio_proc` is a C-compatible `extern "C"` function [frontend/src-tauri/src/audio/capture/core_audio.rs:158-200](). It runs on Core Audio's real-time thread and:

- Detects sample rate changes by comparing `device.nominal_sample_rate()` against the stored atomic value [frontend/src-tauri/src/audio/capture/core_audio.rs:170-177]().
- Extracts PCM f32 samples from `input_data`.
- Calls `process_audio_data()` which pushes samples into the ring buffer producer.
- Wakes the async `Stream` consumer via `Waker` when new data is available.

Consecutive ring buffer drops beyond 10 set `should_terminate`, causing `CoreAudioStream::poll_next` to return `Poll::Ready(None)`.

Sources: [frontend/src-tauri/src/audio/capture/core_audio.rs:298-332]()

**CoreAudio data path:**

```mermaid
flowchart LR
    SystemAudio["System Audio Output"]
    Tap["ca::TapGuard (global mono tap)"]
    AggDev["ca::AggregateDevice"]
    audio_proc["audio_proc() extern C callback"]
    AudioContext["AudioContext.producer (HeapProd<f32>)"]
    HeapRb["HeapRb<f32> ring buffer"]
    CoreAudioStream["CoreAudioStream.consumer (HeapCons<f32>)"]
    StreamPoll["Stream::poll_next()"]
    Waker["WakerState / Waker::wake()"]

    SystemAudio --> Tap
    Tap --> AggDev
    AggDev --> audio_proc
    audio_proc --> AudioContext
    AudioContext --> HeapRb
    HeapRb --> CoreAudioStream
    CoreAudioStream --> StreamPoll
    audio_proc --> Waker
    Waker --> StreamPoll
```

Sources: [frontend/src-tauri/src/audio/capture/core_audio.rs:155-380]()

### macOS Permissions

The CoreAudio tap approach requires `NSAudioCaptureUsageDescription` in the app's `Info.plist` [frontend/src-tauri/Info.plist:9-10](). The macOS permission dialog is triggered automatically when the tap is created [frontend/src-tauri/src/audio/permissions.rs:98-102](). If permission is denied, the tap returns silence. The relevant `Info.plist` entries are:

```xml
<key>NSAudioCaptureUsageDescription</key>
<key>NSScreenCaptureUsageDescription</key>
<key>com.apple.security.device.audio-input</key>
```

Sources: [frontend/src-tauri/Info.plist:1-14](), [frontend/src-tauri/src/audio/permissions.rs:95-125]()

---

## ScreenCaptureKit Backend (macOS) and SystemAudioCapture

`SystemAudioCapture` in [frontend/src-tauri/src/audio/capture/system.rs]() is the intermediate abstraction that routes to the appropriate backend.

`SystemAudioCapture::start_system_audio_capture()` branches at compile time:

- **macOS**: Creates a `CoreAudioCapture` [frontend/src-tauri/src/audio/capture/system.rs:46](), calls `.stream()`, then spawns a Tokio task that drains `CoreAudioStream` and forwards them over a `futures_channel::mpsc::unbounded` channel [frontend/src-tauri/src/audio/capture/system.rs:55-86]().
- **non-macOS**: Returns an error — system audio capture is not yet implemented for Windows or Linux [frontend/src-tauri/src/audio/capture/system.rs:102]().

`SystemAudioStream` is a `Pin<Box<dyn Stream<Item = f32>>>` [frontend/src-tauri/src/audio/capture/system.rs:118](). It holds a `std::sync::mpsc::Sender<()>` drop channel; when `SystemAudioStream` drops, it signals the Tokio forwarding task to stop [frontend/src-tauri/src/audio/capture/system.rs:121-125]().

Sources: [frontend/src-tauri/src/audio/capture/system.rs:41-139]()

**SystemAudioCapture dispatch:**

```mermaid
flowchart TD
    caller["Caller: start_system_audio_capture()"]
    macos{"#[cfg(target_os = macos)]"}
    CoreAudioCapture["CoreAudioCapture::new()"]
    stream_fn["CoreAudioCapture::stream() -> CoreAudioStream"]
    tokio_spawn["tokio::spawn (forwarding task)"]
    mpsc_channel["futures_channel::mpsc::unbounded"]
    SystemAudioStream["SystemAudioStream (Pin<Box<dyn Stream>>)"]
    non_macos["bail! (not implemented)"]

    caller --> macos
    macos -->|"macOS"| CoreAudioCapture
    CoreAudioCapture --> stream_fn
    stream_fn --> tokio_spawn
    tokio_spawn --> mpsc_channel
    mpsc_channel --> SystemAudioStream
    macos -->|"other platforms"| non_macos
```

Sources: [frontend/src-tauri/src/audio/capture/system.rs:41-97]()

---

## Device Discovery

Device discovery is split across several files under `frontend/src-tauri/src/audio/devices/`.

### Module Structure

```mermaid
flowchart TD
    mod_rs["devices/mod.rs"]
    discovery["discovery.rs: list_audio_devices(), trigger_audio_permission()"]
    microphone["microphone.rs: default_input_device(), find_builtin_input_device()"]
    speakers["speakers.rs: default_output_device(), find_builtin_output_device()"]
    configuration["configuration.rs: AudioDevice, DeviceType, parse_audio_device(), get_device_and_config()"]
    platform["platform/macos.rs: configure_macos_audio()"]
    fallback["fallback.rs: get_safe_recording_devices_macos()"]

    mod_rs --> discovery
    mod_rs --> microphone
    mod_rs --> speakers
    mod_rs --> configuration
    mod_rs --> platform
    mod_rs --> fallback
```

Sources: [frontend/src-tauri/src/audio/devices/mod.rs:1-22]()

### Core Types

`AudioDevice` [frontend/src-tauri/src/audio/devices/configuration.rs:55-88]() holds a device name and a `DeviceType` (`Input` or `Output`). Its `Display` impl formats as `"<name> (input)"` or `"<name> (output)"`.

`AudioDevice::from_name()` parses device strings that end with `(input)` or `(output)` — this is how device names are passed as Tauri command arguments.

`get_device_and_config()` [frontend/src-tauri/src/audio/devices/configuration.rs:111-175]() looks up a `cpal::Device` by `AudioDevice` name and returns its default stream config. On macOS output devices, it uses the default CPAL host [frontend/src-tauri/src/audio/devices/speakers.rs:13-18]().

### macOS Device Filtering

`configure_macos_audio()` in [frontend/src-tauri/src/audio/devices/platform/macos.rs:7-34]() enumerates all CPAL input and output devices, excluding output devices whose name contains `"speakers"` [frontend/src-tauri/src/audio/devices/platform/macos.rs:19-22]().

### Built-in Device Discovery

`find_builtin_input_device()` and `find_builtin_output_device()` [frontend/src-tauri/src/audio/devices/speakers.rs:61-115]() scan all CPAL devices for name patterns that indicate built-in hardware (e.g. `"macbook"`, `"built-in microphone"`, `"internal speakers"`), explicitly excluding names containing `"bluetooth"`, `"airpods"`, `"wireless"`, and virtual audio driver names such as `"blackhole"`, `"vb-audio"`, `"loopback"`.

---

## Bluetooth Fallback Strategy (macOS)

The function `get_safe_recording_devices_macos()` in [frontend/src-tauri/src/audio/devices/fallback.rs:64-153]() is called by the pipeline when starting a recording on macOS. It implements a per-device Bluetooth detection and override strategy.

### Rationale

Bluetooth devices on macOS can dynamically change sample rates as the Core Audio and Bluetooth stacks resample in real time. When system audio and microphone streams are mixed, a variable sample rate on either source causes sync drift. Built-in (wired) devices have fixed, consistent sample rates.

### Logic

The function evaluates the microphone and speaker **independently**:

**Microphone:**
- Gets the system default input device via `default_input_device()`.
- Runs `InputDeviceKind::detect()` on the device name.
- If Bluetooth: calls `find_builtin_input_device()` and substitutes it [frontend/src-tauri/src/audio/devices/fallback.rs:94-110](). If no built-in mic is found, logs a warning and uses the Bluetooth device anyway.
- If not Bluetooth: uses the default directly.

**Speaker (system audio device):**
- Gets the system default output device.
- If Bluetooth: **keeps it as-is** [frontend/src-tauri/src/audio/devices/fallback.rs:133-138](). The reason: CoreAudio taps the digital audio stream before Bluetooth encoding occurs. Overriding to built-in speakers when audio is actually playing through Bluetooth would result in the tap capturing silence.
- If not Bluetooth: uses the default directly.

```mermaid
flowchart TD
    start["get_safe_recording_devices_macos()"]

    default_mic["default_input_device()"]
    detect_mic["InputDeviceKind::detect(mic.name)"]
    mic_bt{"is_bluetooth()?"}
    find_builtin_mic["find_builtin_input_device()"]
    builtin_found{"builtin found?"}
    use_builtin_mic["Use built-in mic"]
    warn_bt_mic["Warn + use Bluetooth mic"]
    use_default_mic["Use default mic"]

    default_spk["default_output_device()"]
    detect_spk["InputDeviceKind::detect(speaker.name)"]
    spk_bt{"is_bluetooth()?"}
    keep_bt_spk["Keep Bluetooth speaker\n(CoreAudio taps pre-BT stream)"]
    use_default_spk["Use default speaker"]

    result["Return (Option<AudioDevice>, Option<AudioDevice>)"]

    start --> default_mic --> detect_mic --> mic_bt
    mic_bt -->|"yes"| find_builtin_mic --> builtin_found
    builtin_found -->|"yes"| use_builtin_mic --> result
    builtin_found -->|"no"| warn_bt_mic --> result
    mic_bt -->|"no"| use_default_mic --> result

    start --> default_spk --> detect_spk --> spk_bt
    spk_bt -->|"yes"| keep_bt_spk --> result
    spk_bt -->|"no"| use_default_spk --> result
```

Sources: [frontend/src-tauri/src/audio/devices/fallback.rs:64-153]()

On non-macOS platforms, `get_safe_recording_devices()` [frontend/src-tauri/src/audio/devices/fallback.rs:157-164]() simply returns the system defaults with no Bluetooth override.

---

## Frontend: AudioBackendSelector

The `AudioBackendSelector` component in [frontend/src/components/AudioBackendSelector.tsx]() allows users to switch between available backends. It uses the following Tauri commands:

| Command | Purpose |
|---|---|
| `get_audio_backend_info` | Retrieves available backend names and descriptions [frontend/src/components/AudioBackendSelector.tsx:36]() |
| `get_current_audio_backend` | Retrieves the active backend ID [frontend/src/components/AudioBackendSelector.tsx:41]() |
| `set_audio_backend` | Updates the global backend configuration [frontend/src/components/AudioBackendSelector.tsx:61]() |

The UI displays different options based on the `BackendInfo` returned from the Rust layer [frontend/src/components/AudioBackendSelector.tsx:131-174](). Note that `screencapturekit` is explicitly disabled in the UI logic for macOS when `coreaudio` is the primary target [frontend/src/components/AudioBackendSelector.tsx:133-134]().

Sources: [frontend/src/components/AudioBackendSelector.tsx:1-184]()

---

## Summary: Backend and Device Entity Map

```mermaid
flowchart LR
    subgraph "backend_config.rs"
        AudioCaptureBackend["AudioCaptureBackend (enum)"]
        BackendConfig["BackendConfig (struct)"]
        BACKEND_CONFIG["BACKEND_CONFIG: Lazy<Arc<BackendConfig>>"]
    end

    subgraph "core_audio.rs"
        CoreAudioCapture["CoreAudioCapture"]
        CoreAudioStream["CoreAudioStream: Stream<Item=f32>"]
        AudioContext["AudioContext"]
        audio_proc["audio_proc() extern C"]
    end

    subgraph "system.rs"
        SystemAudioCapture["SystemAudioCapture"]
        SystemAudioStream["SystemAudioStream: Stream<Item=f32>"]
        start_sys["start_system_audio_capture()"]
    end

    subgraph "fallback.rs"
        get_safe["get_safe_recording_devices_macos()"]
        InputDeviceKind["InputDeviceKind::detect()"]
    end

    subgraph "configuration.rs"
        AudioDevice["AudioDevice"]
        DeviceType["DeviceType (Input/Output)"]
    end

    BACKEND_CONFIG --> BackendConfig --> AudioCaptureBackend
    SystemAudioCapture --> CoreAudioCapture
    CoreAudioCapture --> CoreAudioStream
    CoreAudioStream --> AudioContext
    AudioContext --> audio_proc
    start_sys --> SystemAudioCapture --> SystemAudioStream
    get_safe --> InputDeviceKind
    get_safe --> AudioDevice
    AudioDevice --> DeviceType
```

Sources: [frontend/src-tauri/src/audio/capture/backend_config.rs:10-150](), [frontend/src-tauri/src/audio/capture/core_audio.rs:27-380](), [frontend/src-tauri/src/audio/capture/system.rs:16-145](), [frontend/src-tauri/src/audio/devices/fallback.rs:64-164](), [frontend/src-tauri/src/audio/devices/configuration.rs:55-175]()

---

# Page: Incremental Saving and Crash Recovery

# Incremental Saving and Crash Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/build.rs](frontend/src-tauri/build.rs)
- [frontend/src-tauri/build/ffmpeg.rs](frontend/src-tauri/build/ffmpeg.rs)
- [frontend/src-tauri/src/audio/encode.rs](frontend/src-tauri/src/audio/encode.rs)
- [frontend/src-tauri/src/audio/ffmpeg.rs](frontend/src-tauri/src/audio/ffmpeg.rs)
- [frontend/src-tauri/src/audio/incremental_saver.rs](frontend/src-tauri/src/audio/incremental_saver.rs)
- [frontend/src-tauri/src/summary/metadata.rs](frontend/src-tauri/src/summary/metadata.rs)
- [frontend/src/components/TranscriptRecovery/TranscriptRecovery.tsx](frontend/src/components/TranscriptRecovery/TranscriptRecovery.tsx)
- [frontend/src/components/TranscriptRecovery/index.ts](frontend/src/components/TranscriptRecovery/index.ts)
- [frontend/src/hooks/useRecordingStop.ts](frontend/src/hooks/useRecordingStop.ts)
- [frontend/src/hooks/useTranscriptRecovery.ts](frontend/src/hooks/useTranscriptRecovery.ts)
- [frontend/src/lib/summary-language-preferences.ts](frontend/src/lib/summary-language-preferences.ts)
- [frontend/src/services/indexedDBService.ts](frontend/src/services/indexedDBService.ts)
- [frontend/tests/lib/summary-language-preferences.test.js](frontend/tests/lib/summary-language-preferences.test.js)

</details>



This page documents the mechanisms Meetily uses to protect in-progress recording data against application crashes or unexpected closures. It details the `IncrementalAudioSaver` Rust implementation, the FFmpeg-based checkpointing system, and the browser-side `IndexedDBService` used for transcript metadata recovery.

---

## Overview

Meetily employs a dual-layer persistence strategy during active recordings to ensure data can be recovered even if the process terminates abruptly:

| Layer | Technology | Data Stored | Recovery Target |
|:---|:---|:---|:---|
| **Audio Checkpoints** | FFmpeg / MP4 (AAC) | Raw mixed audio in 30s segments | Final `audio.mp4` file |
| **Transcript Metadata** | IndexedDB (`MeetilyRecoveryDB`) | Text segments + Meeting metadata | SQLite `meetings` & `transcripts` tables |

These layers operate independently. The Rust backend manages the audio filesystem, while the React frontend manages the IndexedDB store.

---

## Audio Checkpoints — `IncrementalAudioSaver`

The `IncrementalAudioSaver` struct is responsible for buffering incoming audio chunks and flushing them to disk as small, independent MP4 files every 30 seconds.

**File:** [frontend/src-tauri/src/audio/incremental_saver.rs:19-26]()

### Implementation Details

```mermaid
classDiagram
    class IncrementalAudioSaver {
        +checkpoint_buffer: Vec<AudioData>
        +checkpoint_interval_samples: usize
        +checkpoint_count: u32
        +checkpoints_dir: PathBuf
        +meeting_folder: PathBuf
        +sample_rate: u32
        +new(meeting_folder, sample_rate)
        +add_chunk(chunk)
        +finalize()
        -save_checkpoint()
        -merge_checkpoints(output)
    }
    class AudioData {
        +data: Vec<f32>
    }
    IncrementalAudioSaver "1" *-- "many" AudioData
```
Sources: [frontend/src-tauri/src/audio/incremental_saver.rs:12-26]()

### The Write Path (`add_chunk`)

When `add_chunk` is called by the `AudioPipeline`, the saver appends the `f32` samples to its internal buffer. Once the buffer exceeds `checkpoint_interval_samples` (30 seconds of audio at 48kHz, approx 1,440,000 samples), `save_checkpoint` is triggered.

1.  **Concatenation**: All `AudioData` chunks in the buffer are flattened into a single `Vec<f32>`. [frontend/src-tauri/src/audio/incremental_saver.rs:80-84]()
2.  **Encoding**: The data is passed to `encode_single_audio`, which uses FFmpeg to encode the raw samples into an AAC-encoded MP4 file named `audio_chunk_NNN.mp4`. [frontend/src-tauri/src/audio/incremental_saver.rs:92-101]()
3.  **Reset**: The `checkpoint_count` is incremented, and the buffer is cleared. [frontend/src-tauri/src/audio/incremental_saver.rs:71-71](), [frontend/src-tauri/src/audio/incremental_saver.rs:104-104]()

---

## Finalization and FFmpeg Concat

When a recording stops normally, the `finalize()` method is called to produce the final `audio.mp4` file.

**File:** [frontend/src-tauri/src/audio/incremental_saver.rs:117-145]()

### Fast Merging via Concat Demuxer

Instead of re-encoding all audio (which is CPU-intensive), Meetily uses the FFmpeg **concat demuxer** with the `copy` codec. This performs a bitstream-level merge of the 30-second checkpoints.

1.  **List Generation**: A `concat_list.txt` file is created inside the `.checkpoints/` directory containing absolute paths to all `audio_chunk_*.mp4` files. [frontend/src-tauri/src/audio/incremental_saver.rs:153-170]()
2.  **FFmpeg Command**:
    ```bash
    ffmpeg -f concat -safe 0 -i concat_list.txt -c copy -y audio.mp4
    ```
    Sources: [frontend/src-tauri/src/audio/incremental_saver.rs:181-188]()
3.  **Cleanup**: Upon successful merge, the entire `.checkpoints/` directory is deleted. [frontend/src-tauri/src/audio/incremental_saver.rs:135-140]()

---

## Crash Recovery Logic

If the application crashes, the `.checkpoints/` directory remains on disk. Meetily provides Tauri commands to detect and recover these sessions.

### `recover_audio_from_checkpoints`

This command scans a meeting folder for an existing `.checkpoints/` directory. If found, it recreates the `concat_list.txt` based on the files present and runs the FFmpeg merge command to generate the final `audio.mp4`.

**Diagram: Recovery Logic Flow**

```mermaid
flowchart TD
    START["recover_audio_from_checkpoints"] --> DIR_EXISTS{"Checkpoints Dir\nExists?"}
    DIR_EXISTS -- "No" --> STATUS_NONE["Return Status: none"]
    DIR_EXISTS -- "Yes" --> SCAN["Scan for audio_chunk_*.mp4"]
    SCAN --> FILES_FOUND{"Files > 0?"}
    FILES_FOUND -- "No" --> STATUS_NONE
    FILES_FOUND -- "Yes" --> SORT["Sort chunks by index"]
    SORT --> MERGE["FFmpeg Concat (c:a copy)"]
    MERGE --> SUCCESS{"FFmpeg Success?"}
    SUCCESS -- "Yes" --> STATUS_SUCCESS["Return Status: success"]
    SUCCESS -- "No" --> STATUS_FAILED["Return Status: failed"]
```
Sources: [frontend/src-tauri/src/audio/incremental_saver.rs:240-371]()

---

## Frontend Metadata Recovery — `IndexedDBService`

While audio is saved to disk, transcript text is saved to browser **IndexedDB** to prevent loss if the backend SQLite database hasn't been updated yet.

**File:** [frontend/src/services/indexedDBService.ts]()

### IndexedDB Schema

*   **`meetings` store**: Stores `MeetingMetadata` (title, startTime, folderPath). The key field is `savedToSQLite`. If `false`, the meeting is considered "recoverable". [frontend/src/services/indexedDBService.ts:8-16](), [frontend/src/services/indexedDBService.ts:70-74]()
*   **`transcripts` store**: Stores `StoredTranscript` objects (text, timestamp, sequenceId) linked to a `meetingId`. [frontend/src/services/indexedDBService.ts:18-30](), [frontend/src/services/indexedDBService.ts:77-84]()

### `TranscriptRecovery` Component

The `TranscriptRecovery` React component provides a UI for users to manage these interrupted sessions. It uses `useTranscriptRecovery` hook to interface with the service.

**File:** [frontend/src/components/TranscriptRecovery/TranscriptRecovery.tsx]()

1.  **Detection**: `checkForRecoverableTranscripts` filters meetings in IndexedDB older than 2 seconds but newer than 7 days. [frontend/src/hooks/useTranscriptRecovery.ts:41-56]()
2.  **Preview**: The component allows users to preview the first 10 transcript segments of an interrupted meeting. [frontend/src/components/TranscriptRecovery/TranscriptRecovery.tsx:68-70]()
3.  **Recovery Action**:
    *   **Audio**: Calls `recover_audio_from_checkpoints` via Tauri IPC. [frontend/src/hooks/useTranscriptRecovery.ts:142-145]()
    *   **Metadata**: Re-inserts the transcript segments into the SQLite database via `storageService.saveMeeting`. [frontend/src/hooks/useTranscriptRecovery.ts:179-183]()
    *   **Finalize**: Calls `markMeetingSaved(meetingId)` in IndexedDB once recovery is confirmed. [frontend/src/services/indexedDBService.ts:171-197]()

---

## FFmpeg Binary Management

FFmpeg is a critical dependency for both incremental saving and recovery. Meetily manages this through a multi-stage discovery and bundling process.

### Build-Time Bundling
The `build/ffmpeg.rs` script runs during `cargo build`. It downloads the platform-specific FFmpeg binary (e.g., `ffmpeg-aarch64-apple-darwin.zip`) and places it in the `src-tauri/binaries` directory.

Sources: [frontend/src-tauri/build/ffmpeg.rs:8-60](), [frontend/src-tauri/build.rs:18-19]()

### Runtime Resolution (`find_ffmpeg_path`)
The application resolves the FFmpeg path using the following priority:
1.  **Bundled Binary**: Next to the application executable. [frontend/src-tauri/src/audio/ffmpeg.rs:30-38]()
2.  **System PATH**: Using the `which` crate. [frontend/src-tauri/src/audio/ffmpeg.rs:46-49]()
3.  **Platform Defaults**: `$HOME/.local/bin` (macOS) or `Resources` folder (macOS app bundle). [frontend/src-tauri/src/audio/ffmpeg.rs:53-65](), [frontend/src-tauri/src/audio/ffmpeg.rs:87-100]()
4.  **Auto-Download**: If all else fails, `ffmpeg_sidecar` attempts a runtime download. [frontend/src-tauri/src/audio/ffmpeg.rs:118-121]()

---

## Summary of Tauri Commands

| Command | File | Description |
|:---|:---|:---|
| `recover_audio_from_checkpoints` | `incremental_saver.rs` | Merges `.checkpoints/*.mp4` into `audio.mp4`. |
| `has_audio_checkpoints` | `incremental_saver.rs` | Returns true if the `.checkpoints` directory exists and is not empty. |
| `cleanup_checkpoints` | `incremental_saver.rs` | Manually deletes the `.checkpoints` directory. |

Sources: [frontend/src-tauri/src/audio/incremental_saver.rs:240-414]()

---

# Page: Device Selection and Audio Level Monitoring

# Device Selection and Audio Level Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BLUETOOTH_PLAYBACK_NOTICE.md](BLUETOOTH_PLAYBACK_NOTICE.md)
- [PRIVACY_POLICY.md](PRIVACY_POLICY.md)
- [frontend/src-tauri/Info.plist](frontend/src-tauri/Info.plist)
- [frontend/src-tauri/src/analytics/analytics.rs](frontend/src-tauri/src/analytics/analytics.rs)
- [frontend/src-tauri/src/analytics/commands.rs](frontend/src-tauri/src/analytics/commands.rs)
- [frontend/src-tauri/src/audio/capture/backend_config.rs](frontend/src-tauri/src/audio/capture/backend_config.rs)
- [frontend/src-tauri/src/audio/capture/system.rs](frontend/src-tauri/src/audio/capture/system.rs)
- [frontend/src-tauri/src/audio/devices/configuration.rs](frontend/src-tauri/src/audio/devices/configuration.rs)
- [frontend/src-tauri/src/audio/devices/discovery.rs](frontend/src-tauri/src/audio/devices/discovery.rs)
- [frontend/src-tauri/src/audio/devices/platform/macos.rs](frontend/src-tauri/src/audio/devices/platform/macos.rs)
- [frontend/src-tauri/src/audio/permissions.rs](frontend/src-tauri/src/audio/permissions.rs)
- [frontend/src-tauri/src/audio/recording_preferences.rs](frontend/src-tauri/src/audio/recording_preferences.rs)
- [frontend/src-tauri/src/lib_old_complex.rs](frontend/src-tauri/src/lib_old_complex.rs)
- [frontend/src/components/AudioLevelMeter.tsx](frontend/src/components/AudioLevelMeter.tsx)
- [frontend/src/components/BluetoothPlaybackWarning.tsx](frontend/src/components/BluetoothPlaybackWarning.tsx)
- [frontend/src/components/DeviceSelection.tsx](frontend/src/components/DeviceSelection.tsx)
- [frontend/src/components/onboarding/index.ts](frontend/src/components/onboarding/index.ts)
- [frontend/src/hooks/usePermissionCheck.ts](frontend/src/hooks/usePermissionCheck.ts)
- [frontend/src/lib/analytics.ts](frontend/src/lib/analytics.ts)

</details>



This page documents the audio device selection UI, real-time audio level monitoring, and recording preferences persistence. It covers the `DeviceSelection` and `AudioLevelMeter` React components, the `RecordingSettings` component that hosts them, and the Rust-side `recording_preferences` module that backs persistence.

For information about the platform-specific audio capture backends (ScreenCaptureKit, CoreAudio) that these devices map to, see [3.2](). For the audio pipeline that actually consumes the selected devices during recording, see [3.1]().

---

## Component Hierarchy

The device selection UI lives under the **Recordings** tab of the Settings page.

**Diagram: Component containment from Settings page to AudioLevelMeter**

```mermaid
graph TD
    SP["SettingsPage\n(settings/page.tsx)"]
    RS["RecordingSettings\n(RecordingSettings.tsx)"]
    DS["DeviceSelection\n(DeviceSelection.tsx)"]
    ABS["AudioBackendSelector\n(AudioBackendSelector.tsx)"]
    ALM["AudioLevelMeter\n(AudioLevelMeter.tsx)"]
    CALM["CompactAudioLevelMeter\n(AudioLevelMeter.tsx)"]

    SP -->|"Recordings tab"| RS
    RS -->|"Default Audio Devices section"| DS
    DS -->|"System Audio section"| ABS
    DS -->|"showLevels=true (monitoring active)"| ALM
    DS -->|"showLevels=true (monitoring active)"| CALM
```

Sources: [frontend/src/components/DeviceSelection.tsx:1-10](), [frontend/src/components/AudioLevelMeter.tsx:1-10]()

---

## DeviceSelection Component

`DeviceSelection` ([frontend/src/components/DeviceSelection.tsx:40-387]()) manages the complete device picker UI and coordinates with the backend for device discovery and monitoring.

### Props

| Prop | Type | Description |
|---|---|---|
| `selectedDevices` | `SelectedDevices` | Current mic and system device selections |
| `onDeviceChange` | `(devices: SelectedDevices) => void` | Called on any selection change |
| `disabled` | `boolean` | Disables all controls (e.g., while saving) |

### Key Interfaces

```typescript
export interface AudioDevice {
  name: string;
  device_type: 'Input' | 'Output';
}

export interface SelectedDevices {
  micDevice: string | null;
  systemDevice: string | null;
}

export interface AudioLevelData {
  device_name: string;
  device_type: string;
  rms_level: number;
  peak_level: number;
  is_active: boolean;
}

export interface AudioLevelUpdate {
  timestamp: number;
  levels: AudioLevelData[];
}
```

Sources: [frontend/src/components/DeviceSelection.tsx:11-32]()

### Device Loading

On mount, `DeviceSelection` calls `invoke('get_audio_devices')` ([frontend/src/components/DeviceSelection.tsx:57-59]()) and splits the result into `inputDevices` and `outputDevices` by the `device_type` field. A `RefreshCw` button triggers `handleRefresh`, which re-invokes `get_audio_devices`.

```typescript
const inputDevices = devices.filter(device => device.device_type === 'Input');
const outputDevices = devices.filter(device => device.device_type === 'Output');
```

Sources: [frontend/src/components/DeviceSelection.tsx:50-72]()

### Device Selection Handlers

| Handler | Invoke target | `null` when |
|---|---|---|
| `handleMicDeviceChange` | updates `selectedDevices.micDevice` | user selects `"default"` |
| `handleSystemDeviceChange` | updates `selectedDevices.systemDevice` | user selects `"default"` |

Both handlers call `onDeviceChange` with a new `SelectedDevices` object and fire analytics via `Analytics.track` ([frontend/src/components/DeviceSelection.tsx:149-153]()). Device metadata (Bluetooth detection: `isBluetooth`, category: `'airpods' | 'bluetooth' | 'wired' | 'default'`) is derived by `getDeviceMetadata` from the device name string [frontend/src/components/DeviceSelection.tsx:116-137]().

Sources: [frontend/src/components/DeviceSelection.tsx:140-173](), [frontend/src/lib/analytics.ts:78-89]()

---

## Audio Level Monitoring

Real-time microphone level monitoring allows users to verify their audio input before starting a meeting.

**Diagram: Audio level monitoring data flow**

```mermaid
sequenceDiagram
    participant UI as "DeviceSelection (React)"
    participant Tauri as "Tauri IPC"
    participant Rust as "Rust Audio Backend"

    UI->>Tauri: "invoke('start_audio_level_monitoring', { deviceNames })"
    Tauri->>Rust: "start_audio_level_monitoring command"
    Rust-->>Tauri: "emit 'audio-levels' event (AudioLevelUpdate)"
    Tauri-->>UI: "listen('audio-levels', handler)"
    UI->>UI: "setAudioLevels(new Map<device_name, AudioLevelData>)"
    UI->>UI: "render AudioLevelMeter per inputDevice"

    UI->>Tauri: "invoke('stop_audio_level_monitoring')"
    Tauri->>Rust: "stop_audio_level_monitoring command"
    UI->>UI: "setIsMonitoring(false), setAudioLevels(new Map())"
```

Sources: [frontend/src/components/DeviceSelection.tsx:75-107](), [frontend/src/components/DeviceSelection.tsx:176-214]()

### Monitoring State

`DeviceSelection` maintains local state for monitoring:
- `audioLevels`: A `Map<string, AudioLevelData>` keyed by `device_name` [frontend/src/components/DeviceSelection.tsx:45]().
- `isMonitoring`: Tracks if the backend is currently emitting events [frontend/src/components/DeviceSelection.tsx:46]().

`startAudioLevelMonitoring` collects all `inputDevices` names and passes them to the Tauri command `start_audio_level_monitoring` [frontend/src/components/DeviceSelection.tsx:179-185](). The Rust backend emits `audio-levels` events carrying an `AudioLevelUpdate` payload, which the frontend listens for using the `@tauri-apps/api/event` `listen` function [frontend/src/components/DeviceSelection.tsx:80-89]().

Sources: [frontend/src/components/DeviceSelection.tsx:41-47](), [frontend/src/components/DeviceSelection.tsx:176-205]()

---

## AudioLevelMeter Component

`AudioLevelMeter` and `CompactAudioLevelMeter` are display-only components in [frontend/src/components/AudioLevelMeter.tsx]().

### AudioLevelMeter

**Level scaling:** Raw linear 0–1 values are mapped through a logarithmic transform to match human hearing perception:
```javascript
const logRms = normalizedRms > 0 ? Math.log10(normalizedRms * 9 + 1) : 0;
```
Sources: [frontend/src/components/AudioLevelMeter.tsx:25-26]()

**Color coding:**
| Threshold (log-scaled) | Color |
|---|---|
| < 0.3 | Green (`bg-green-500`) |
| 0.3 – 0.7 | Yellow (`bg-yellow-500`) |
| ≥ 0.7 | Red (`bg-red-500`) |

Sources: [frontend/src/components/AudioLevelMeter.tsx:33-41]()

### CompactAudioLevelMeter

A minimal variant showing only the RMS level and an activity dot, used for inline display in dropdowns or lists [frontend/src/components/AudioLevelMeter.tsx:116-148]().

---

## Rust Preferences Backend

The Rust module is at [frontend/src-tauri/src/audio/recording_preferences.rs]().

**Diagram: Preferences persistence and Tauri command surface**

```mermaid
flowchart LR
    subgraph Frontend["React (TypeScript)"]
        RC["RecordingSettings\nonMount: invoke('get_recording_preferences')"]
        DS2["DeviceSelection\nonChange: invoke('set_recording_preferences')"]
    end

    subgraph TauriCommands["Tauri Commands (recording_preferences.rs)"]
        GRP["get_recording_preferences\n→ load_recording_preferences()"]
        SRP["set_recording_preferences\n→ save_recording_preferences()"]
        GDFP["get_default_recordings_folder_path\n→ get_default_recordings_folder()"]
        ORF["open_recordings_folder\n→ platform open command"]
    end

    subgraph Store["Tauri Plugin Store"]
        JSON["recording_preferences.json\nkey: 'preferences'"]
    end

    RC -->|"load on mount"| GRP
    DS2 -->|"save on change"| SRP
    GRP --> JSON
    SRP --> JSON
```

Sources: [frontend/src-tauri/src/audio/recording_preferences.rs:181-208]()

### `RecordingPreferences` Defaults

The `RecordingPreferences` struct ([frontend/src-tauri/src/audio/recording_preferences.rs:15-26]()) defines default paths per platform:

| Platform | `save_folder` |
|---|---|
| macOS | `~/Movies/meetily-recordings` |
| Windows | `%USERPROFILE%\Music\meetily-recordings` |
| Linux | `~/Documents/meetily-recordings` |

Sources: [frontend/src-tauri/src/audio/recording_preferences.rs:43-77]()

### Persistence Logic

- **Load**: `load_recording_preferences` reads from the `recording_preferences.json` Tauri store [frontend/src-tauri/src/audio/recording_preferences.rs:96-135]().
- **Save**: `save_recording_preferences` writes the JSON to the store and calls `store.save()` to flush to disk [frontend/src-tauri/src/audio/recording_preferences.rs:138-178](). It also ensures the `save_folder` directory exists [frontend/src-tauri/src/audio/recording_preferences.rs:175]().

---

## Permissions Handling

Permissions for audio capture are managed through platform-specific checks and UI triggers.

### macOS Audio Capture
On macOS 14.4+, Core Audio process taps require specific "Audio Capture" permissions [frontend/src-tauri/src/audio/permissions.rs:8-13](). The app triggers this by attempting to create a `CoreAudioCapture` instance [frontend/src-tauri/src/audio/permissions.rs:98-101]().

### Frontend Permission Hook
The `usePermissionCheck` hook ([frontend/src/hooks/usePermissionCheck.ts:11-86]()) provides a unified interface for the UI to check `hasMicrophone` and `hasSystemAudio` by invoking `get_audio_devices` and filtering the results [frontend/src/hooks/usePermissionCheck.ts:24-34]().

Sources: [frontend/src-tauri/src/audio/permissions.rs:8-25](), [frontend/src/hooks/usePermissionCheck.ts:11-60]()

---

# Page: Transcription Engines

# Transcription Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/constants.rs](frontend/src-tauri/src/audio/constants.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs.backup](frontend/src-tauri/src/audio/recording_commands.rs.backup)
- [frontend/src-tauri/src/audio/transcription/engine.rs](frontend/src-tauri/src/audio/transcription/engine.rs)
- [frontend/src-tauri/src/config.rs](frontend/src-tauri/src/config.rs)
- [frontend/src-tauri/src/parakeet_engine/commands.rs](frontend/src-tauri/src/parakeet_engine/commands.rs)
- [frontend/src-tauri/src/parakeet_engine/mod.rs](frontend/src-tauri/src/parakeet_engine/mod.rs)
- [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs](frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs)
- [frontend/src-tauri/src/whisper_engine/commands.rs](frontend/src-tauri/src/whisper_engine/commands.rs)
- [frontend/src-tauri/src/whisper_engine/whisper_engine.rs](frontend/src-tauri/src/whisper_engine/whisper_engine.rs)
- [frontend/src/components/RecordingStatusBar.tsx](frontend/src/components/RecordingStatusBar.tsx)
- [frontend/src/hooks/useTranscriptionModels.ts](frontend/src/hooks/useTranscriptionModels.ts)

</details>



This page covers the two local speech-to-text engines bundled with Meetily—**Whisper** (GGML-based) and **Parakeet** (ONNX Runtime-based)—along with the shared model lifecycle, Tauri command surfaces, and frontend components that manage them. Both engines run entirely on-device with no external API calls.

For details on how audio samples are captured and routed to these engines, see [Audio Recording System](#3). For model download UI and status state machine specifics, see [Model Download and Status Management](#4.3). For the Whisper engine in full detail, see [Whisper Engine](#4.1). For Parakeet in full detail, see [Parakeet Engine](#4.2).

---

## Engine Overview

Meetily ships two independent transcription engines. The user selects between them via the Settings page (`TranscriptSettings` component). The active engine and model are persisted in SQLite via `api_save_transcript_config`.

| Engine | Backend | Model Format | Quantization | Recommended Use |
|---|---|---|---|---|
| `localWhisper` | `whisper-rs` (whisper.cpp) | GGML `.bin` | f16, Q5_1, Q5_0 | Highest accuracy, multilingual |
| `parakeet` | ONNX Runtime | `.onnx` directory | FP32, Int8 | Real-time, recommended default |

The provider identifier strings `"localWhisper"` and `"parakeet"` are used throughout both Rust and TypeScript code as the canonical engine keys [frontend/src-tauri/src/audio/transcription/engine.rs:90-114]().

Sources: [frontend/src-tauri/src/audio/transcription/engine.rs:15-19](), [frontend/src-tauri/src/config.rs:6-12](), [frontend/src/hooks/useTranscriptionModels.ts:87-92]()

---

## Engine Selection

**Engine selection flow:**

```mermaid
flowchart TD
    TS["TranscriptSettings\n(TranscriptSettings.tsx)"]
    Select["provider Select dropdown\n'parakeet' | 'localWhisper'"]
    Save["invoke('api_save_transcript_config',\n{ provider, model, apiKey })"]
    DB["SQLite settings table"]

    TS --> Select
    Select --> Save
    Save --> DB

    DB --> RecordingStart["Recording start:\nvalidate_transcription_model_ready()"]
    RecordingStart --> EngineInvoke["invoke transcribe_audio\nper VAD speech segment"]
```

Sources: [frontend/src-tauri/src/audio/transcription/engine.rs:55-146](), [frontend/src/hooks/useTranscriptionModels.ts:44-106]()

At recording start, the pipeline calls `validate_transcription_model_ready` [frontend/src-tauri/src/audio/transcription/engine.rs:55-55](), which:
1. Checks the transcript configuration via `api_get_transcript_config` [frontend/src-tauri/src/audio/transcription/engine.rs:57-61]().
2. Ensures the appropriate engine is initialized (`whisper_init` or `parakeet_init`) [frontend/src-tauri/src/audio/transcription/engine.rs:94-117]().
3. Validates the model is ready, or triggers an automatic load of the default model [frontend/src-tauri/src/audio/transcription/engine.rs:103-127]().

---

## WhisperEngine

### Architecture

The `WhisperEngine` struct [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:36-50]() holds:

- `models_dir: PathBuf` — resolved from `app_data_dir/models` at startup.
- `current_context: Arc<RwLock<Option<WhisperContext>>>` — the loaded GGML context [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:38-38]().
- `current_model: Arc<RwLock<Option<String>>>` — name of the currently loaded model.
- `available_models: Arc<RwLock<HashMap<String, ModelInfo>>>` — in-memory discovery cache.
- `cancel_download_flag`, `active_downloads` — prevent concurrent downloads and support cancellation [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:47-49]().

A single global instance is held in `WHISPER_ENGINE: Mutex<Option<Arc<WhisperEngine>>>` [frontend/src-tauri/src/whisper_engine/commands.rs:8-8]().

**WhisperEngine internal structure:**

```mermaid
classDiagram
    class WhisperEngine {
        +models_dir: PathBuf
        +current_context: Arc~RwLock~Option~WhisperContext~~~
        +current_model: Arc~RwLock~Option~String~~~
        +available_models: Arc~RwLock~HashMap~String,ModelInfo~~~
        +cancel_download_flag: Arc~RwLock~Option~String~~~
        +active_downloads: Arc~RwLock~HashSet~String~~~
        +discover_models() Vec~ModelInfo~
        +load_model(model_name) Result
        +unload_model() bool
        +transcribe_audio(audio_data, language) Result~String~
    }
    class ModelInfo {
        +name: String
        +path: PathBuf
        +size_mb: u32
        +accuracy: String
        +speed: String
        +status: ModelStatus
        +description: String
    }
    class ModelStatus {
        Available
        Missing
        Downloading~progress:u8~
        Error~String~
        Corrupted~file_size,expected_min_size~
    }
    WhisperEngine --> ModelInfo
    ModelInfo --> ModelStatus
```

Sources: [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:17-50]()

### Model Variants

`discover_models()` enumerates model configurations from the `WHISPER_MODEL_CATALOG` [frontend/src-tauri/src/config.rs:18-36]():

| Model Name | File | Size | Accuracy | Speed |
|---|---|---|---|---|
| `tiny` | `ggml-tiny.bin` | 74 MB | Decent | Very Fast |
| `base` | `ggml-base.bin` | 142 MB | Good | Fast |
| `small` | `ggml-small.bin` | 466 MB | Good | Medium |
| `large-v3-turbo` | `ggml-large-v3-turbo.bin` | 1549 MB | High | Medium |

Quantized variants (e.g., `tiny-q5_1`, `large-v3-turbo-q5_0`) are also supported for lower memory usage and higher speed [frontend/src-tauri/src/config.rs:27-36]().

### GPU Acceleration

`detect_gpu_acceleration()` identifies hardware capabilities at engine creation [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:54-77]():

- **macOS (Metal)**: Detected via `WhisperCompiledBackend::Metal` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:56-59]().
- **CUDA**: Detected via `WhisperCompiledBackend::Cuda` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:60-63]().
- **Vulkan**: Detected via `WhisperCompiledBackend::Vulkan` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:64-67]().

---

## ParakeetEngine

### Architecture

The `ParakeetEngine` struct [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:114-122]() holds:

- `models_dir: PathBuf` — resolved to `app_data_dir/models/parakeet` [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:127-146]().
- `current_model: Arc<RwLock<Option<ParakeetModel>>>` — the loaded ONNX model wrapper.
- `current_model_name: Arc<RwLock<Option<String>>>`.
- `available_models: Arc<RwLock<HashMap<String, ModelInfo>>>`.

A single global instance: `PARAKEET_ENGINE: Mutex<Option<Arc<ParakeetEngine>>>` [frontend/src-tauri/src/parakeet_engine/commands.rs:8-8]().

**ParakeetEngine and ParakeetModel structure:**

```mermaid
classDiagram
    class ParakeetEngine {
        +models_dir: PathBuf
        +current_model: Arc~RwLock~Option~ParakeetModel~~~
        +current_model_name: Arc~RwLock~Option~String~~~
        +available_models: Arc~RwLock~HashMap~String,ModelInfo~~~
        +discover_models() Vec~ModelInfo~
        +load_model(model_name) Result
    }
    class ParakeetModel {
        +encoder_session Session
        +decoder_joint_session Session
        +preprocessor_session Session
        +vocab Vec~String~
    }
    class ModelInfo {
        +name: String
        +path: PathBuf
        +size_mb: u32
        +quantization: QuantizationType
        +status: ModelStatus
    }
    ParakeetEngine --> ParakeetModel
    ParakeetEngine --> ModelInfo
```

Sources: [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:114-122](), [frontend/src-tauri/src/parakeet_engine/mod.rs:24-25]()

### Model Variants

Parakeet models are optimized for real-time performance using ONNX Runtime [frontend/src-tauri/src/parakeet_engine/mod.rs:1-12]().

| Model Name | Size | Quantization | Speed Rating |
|---|---|---|---|
| `parakeet-tdt-0.6b-v3-int8` | 670 MB | Int8 | Ultra Fast (v3) |
| `parakeet-tdt-0.6b-v2-int8` | 661 MB | Int8 | Fast (v2) |

Sources: [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:174-177](), [frontend/src-tauri/src/config.rs:12-12]()

---

## Shared Model Lifecycle

Both engines use a consistent `ModelStatus` enum to manage model availability.

**ModelStatus state machine:**

```mermaid
stateDiagram-v2
    [*] --> "Missing": model file/dir absent
    "Missing" --> "Downloading": download_model() called
    "Downloading" --> "Available": download completes
    "Downloading" --> "Error": network/IO failure
    "Available" --> "Corrupted": file size mismatch
```

Sources: [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:17-23](), [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:27-34]()

### Frontend Event System

The Rust engines emit Tauri events to update the UI during downloads and model loading.

| Event | Payload | Engine |
|---|---|---|
| `model-loading-started` | `{ modelName }` | Whisper [frontend/src-tauri/src/whisper_engine/commands.rs:138-145]() |
| `parakeet-model-loading-started` | `{ modelName }` | Parakeet [frontend/src-tauri/src/parakeet_engine/commands.rs:83-90]() |

---

## Frontend Components

The frontend provides specialized managers for each engine, integrated into the `TranscriptSettings` page.

**Component-to-command mapping:**

```mermaid
flowchart TD
    subgraph "Settings Page"
        TS["TranscriptSettings"]
        TS -->|"provider === 'localWhisper'"| MM["WhisperModelManager"]
        TS -->|"provider === 'parakeet'"| PMM["ParakeetModelManager"]
    end

    MM -->|"invoke"| WI2["whisper_init"]
    MM -->|"invoke"| WGA2["whisper_get_available_models"]

    PMM -->|"invoke"| PI2["parakeet_init"]
    PMM -->|"invoke"| PGA2["parakeet_get_available_models"]
```

Sources: [frontend/src/hooks/useTranscriptionModels.ts:44-79](), [frontend/src-tauri/src/whisper_engine/commands.rs:40-71](), [frontend/src-tauri/src/parakeet_engine/commands.rs:40-69]()

### Model Discovery

The `useTranscriptionModels` hook [frontend/src/hooks/useTranscriptionModels.ts:31-31]() centralizes model fetching from both engines. It calls `whisper_get_available_models` [frontend/src/hooks/useTranscriptionModels.ts:50-50]() and `parakeet_get_available_models` [frontend/src/hooks/useTranscriptionModels.ts:66-66]() to populate the model selection interface.

Sources: [frontend/src/hooks/useTranscriptionModels.ts:44-80](), [frontend/src-tauri/src/audio/transcription/engine.rs:149-183]()

---

# Page: Whisper Engine

# Whisper Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/scripts/auto-detect-gpu.js](frontend/scripts/auto-detect-gpu.js)
- [frontend/src-tauri/src/audio/devices/platform/windows.rs](frontend/src-tauri/src/audio/devices/platform/windows.rs)
- [frontend/src-tauri/src/audio/hardware_detector.rs](frontend/src-tauri/src/audio/hardware_detector.rs)
- [frontend/src-tauri/src/config.rs](frontend/src-tauri/src/config.rs)
- [frontend/src-tauri/src/whisper_engine/_stderr_suppressor.rs](frontend/src-tauri/src/whisper_engine/_stderr_suppressor.rs)
- [frontend/src-tauri/src/whisper_engine/acceleration.rs](frontend/src-tauri/src/whisper_engine/acceleration.rs)
- [frontend/src-tauri/src/whisper_engine/commands.rs](frontend/src-tauri/src/whisper_engine/commands.rs)
- [frontend/src-tauri/src/whisper_engine/mod.rs](frontend/src-tauri/src/whisper_engine/mod.rs)
- [frontend/src-tauri/src/whisper_engine/parallel_processor.rs](frontend/src-tauri/src/whisper_engine/parallel_processor.rs)
- [frontend/src-tauri/src/whisper_engine/whisper_engine.rs](frontend/src-tauri/src/whisper_engine/whisper_engine.rs)
- [frontend/src/app/settings/page.tsx](frontend/src/app/settings/page.tsx)
- [frontend/src/components/ModelDownloadProgress.tsx](frontend/src/components/ModelDownloadProgress.tsx)
- [frontend/src/components/ParakeetModelManager.tsx](frontend/src/components/ParakeetModelManager.tsx)
- [frontend/src/components/SettingTabs.tsx](frontend/src/components/SettingTabs.tsx)
- [frontend/src/components/TranscriptSettings.tsx](frontend/src/components/TranscriptSettings.tsx)
- [frontend/src/components/WhisperModelManager.tsx](frontend/src/components/WhisperModelManager.tsx)
- [frontend/src/hooks/useTranscriptionModels.ts](frontend/src/hooks/useTranscriptionModels.ts)
- [frontend/src/lib/parakeet.ts](frontend/src/lib/parakeet.ts)
- [frontend/src/lib/whisper.ts](frontend/src/lib/whisper.ts)

</details>



This page documents the local Whisper speech-to-text engine bundled with the Meetily desktop app. It covers the Rust `WhisperEngine` struct, model discovery and validation (including GGML magic-byte checks), GPU acceleration detection, the `whisper_*` Tauri command surface, and the `ModelManager` React component.

For the parallel Parakeet engine and how the application chooses between the two, see [4.2](). For the shared model lifecycle state machine and download progress toasts, see [4.3]().

---

## System Overview

The Whisper engine is implemented across three layers:

| Layer | Location | Responsibility |
|---|---|---|
| Core engine | `frontend/src-tauri/src/whisper_engine/whisper_engine.rs` | Inference, model I/O, post-processing |
| Tauri command surface | `frontend/src-tauri/src/whisper_engine/commands.rs` | IPC bridge, event emission, global singleton |
| Frontend library | `frontend/src/lib/whisper.ts` | TypeScript types, `WhisperAPI` wrapper class |
| UI component | `frontend/src/components/WhisperModelManager.tsx` | Model selection, download management UI |

The engine wraps `whisper-rs`, which provides Rust bindings to OpenAI's `whisper.cpp` using GGML binary model files.

**Architecture diagram: Whisper Engine layers**

```mermaid
graph TD
  subgraph "React Frontend"
    MC["ModelManager\n(WhisperModelManager.tsx)"]
    WA["WhisperAPI\n(whisper.ts)"]
    TS["TranscriptSettings\n(TranscriptSettings.tsx)"]
    TS --> MC
    MC --> WA
  end

  subgraph "Tauri IPC"
    CMD["whisper_* commands\n(commands.rs)"]
    EVT["Events:\nmodel-download-progress\nmodel-download-complete\nmodel-download-error\nmodel-loading-started\nmodel-loading-completed\nmodel-loading-failed"]
  end

  WA -->|"invoke()"| CMD
  CMD -->|"emit()"| EVT
  EVT -->|"listen()"| MC

  subgraph "Rust Backend"
    SING["WHISPER_ENGINE\n(Mutex<Option<Arc<WhisperEngine>>>)"]
    WE["WhisperEngine\n(whisper_engine.rs)"]
    WRS["whisper-rs\n(WhisperContext, FullParams)"]
    SING --> WE
    WE --> WRS
  end

  CMD --> SING
```

Sources: [frontend/src-tauri/src/whisper_engine/commands.rs:1-50](), [frontend/src/lib/whisper.ts:1-15](), [frontend/src/components/WhisperModelManager.tsx:1-40]()

---

## WhisperEngine Struct

`WhisperEngine` is defined in [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:36-50](). It holds all inference state and is accessed through a global `Arc`-wrapped singleton.

```rust
pub struct WhisperEngine {
    models_dir: PathBuf,
    current_context: Arc<RwLock<Option<WhisperContext>>>,
    current_model: Arc<RwLock<Option<String>>>,
    available_models: Arc<RwLock<HashMap<String, ModelInfo>>>,
    // State tracking for smart logging
    last_transcription_was_short: Arc<RwLock<bool>>,
    short_audio_warning_logged: Arc<RwLock<bool>>,
    // Performance optimization: reduce logging frequency
    transcription_count: Arc<RwLock<u64>>,
    // Download cancellation tracking
    cancel_download_flag: Arc<RwLock<Option<String>>>, 
    // Active downloads tracking
    active_downloads: Arc<RwLock<HashSet<String>>>, 
}
```

The global singleton is declared in `commands.rs`:
```rust
pub static WHISPER_ENGINE: Mutex<Option<Arc<WhisperEngine>>> = Mutex::new(None);
```
[frontend/src-tauri/src/whisper_engine/commands.rs:8]()

### Initialization and Hardware Acceleration

`WhisperEngine::new_with_models_dir()` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:85-167]() suppresses noisy C library output by setting `GGML_METAL_LOG_LEVEL` and `WHISPER_LOG_LEVEL` to `1` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:89-90]().

Hardware acceleration is detected via `detect_gpu_acceleration()`:
- **macOS**: Prefers Metal GPU acceleration [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:56-59]().
- **NVIDIA/Linux**: Checks for `Cuda` or `Vulkan` feature flags [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:60-67]().

Adaptive configuration is also generated based on `HardwareProfile`, which detects CPU cores and memory to set optimal beam size and thread counts [frontend/src-tauri/src/audio/hardware_detector.rs:204-215]().

Sources: [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:53-167](), [frontend/src-tauri/src/whisper_engine/commands.rs:15-33](), [frontend/src-tauri/src/audio/hardware_detector.rs:53-75]()

---

## Model Discovery and Validation

The engine discovers models by scanning the directory for filenames defined in `WHISPER_MODEL_CATALOG` [frontend/src-tauri/src/config.rs:18-36]().

### Model Catalog

| Internal name | Filename | Size (MB) | Accuracy | Speed |
|---|---|---|---|---|
| `tiny` | `ggml-tiny.bin` | 74 | Decent | Very Fast |
| `base` | `ggml-base.bin` | 142 | Good | Fast |
| `small` | `ggml-small.bin` | 466 | Good | Medium |
| `medium` | `ggml-medium.bin` | 1463 | High | Slow |
| `large-v3-turbo` | `ggml-large-v3-turbo.bin` | 1549 | High | Medium |
| `large-v3` | `ggml-large-v3.bin` | 2951 | High | Slow |

The catalog also includes quantized versions (`-q5_1`, `-q5_0`) for balanced performance [frontend/src-tauri/src/config.rs:27-35]().

### Model Validation

When scanning, validation is performed:
1. **Metadata Check**: Verifies file exists and meets minimum size requirements (>= 1MB) [frontend/src-tauri/src/whisper_engine/commands.rs:94-101]().
2. **Standalone Fallback**: If the engine is not initialized (e.g., during startup or when using Parakeet), `discover_models_standalone()` scans the directory directly to allow UI population [frontend/src-tauri/src/whisper_engine/commands.rs:75-124]().

Sources: [frontend/src-tauri/src/config.rs:18-36](), [frontend/src-tauri/src/whisper_engine/commands.rs:75-124]()

---

## ModelStatus State Machine

The engine tracks model availability using a shared `ModelStatus` enum [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:17-23]().

**ModelStatus state machine diagram**

```mermaid
stateDiagram-v2
  [*] --> Missing: "file absent"
  Missing --> "Downloading{progress}" : "whisper_download_model invoked"
  "Downloading{progress}" --> Available : "download succeeds\n(model-download-complete event)"
  "Downloading{progress}" --> Missing : "cancel_download called"
  "Downloading{progress}" --> "Error(String)" : "network/IO failure"
  Available --> Missing : "delete_model called"
  Available --> "Corrupted" : "Size check fails (< 1MB)"
  "Corrupted" --> Missing : "manual deletion"
```

Sources: [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:17-23](), [frontend/src/lib/whisper.ts:15-20]()

---

## Tauri Command Surface

The engine is exposed to the frontend via Tauri commands in `frontend/src-tauri/src/whisper_engine/commands.rs`.

| Command | Role |
|---|---|
| `whisper_init` | Initializes the global `WHISPER_ENGINE` singleton [frontend/src-tauri/src/whisper_engine/commands.rs:41-52](). |
| `whisper_load_model` | Loads a GGML model into memory. Emits `model-loading-started` and `model-loading-completed` events [frontend/src-tauri/src/whisper_engine/commands.rs:127-178](). |
| `whisper_get_available_models` | Scans disk and returns `Vec<ModelInfo>` [frontend/src-tauri/src/whisper_engine/commands.rs:55-71](). |
| `whisper_get_current_model` | Returns the name of the currently loaded model [frontend/src-tauri/src/whisper_engine/commands.rs:181-192](). |
| `whisper_is_model_loaded` | Checks if a model context is active [frontend/src-tauri/src/whisper_engine/commands.rs:195-206](). |

Sources: [frontend/src-tauri/src/whisper_engine/commands.rs:1-206]()

---

## WhisperModelManager Component

`ModelManager` [frontend/src/components/WhisperModelManager.tsx:25]() is the primary UI for managing local Whisper models.

### Download Throttling and Events
To prevent UI lag during high-speed downloads, the component implements a throttle mechanism:
- **Throttling**: Progress updates are only applied if 300ms have passed since the last update OR progress has jumped by ≥ 5% [frontend/src/components/WhisperModelManager.tsx:140-143]().
- **Listeners**: Uses `@tauri-apps/api/event` to listen for `model-download-progress`, `model-download-complete`, and `model-download-error` [frontend/src/components/WhisperModelManager.tsx:132-215]().

### Initialization and State
The component loads persisted downloading states from `localStorage` on mount to maintain UI consistency if the app is refreshed [frontend/src/components/WhisperModelManager.tsx:52-68](). It also automatically selects a model after a successful download if `onModelSelect` is provided [frontend/src/components/WhisperModelManager.tsx:189-196]().

Sources: [frontend/src/components/WhisperModelManager.tsx:1-220](), [frontend/src/lib/whisper.ts:132-241]()

---

## Data Flow: Audio to Transcript

The following diagram traces the path from audio recording through the Whisper engine.

```mermaid
flowchart TD
  subgraph "Audio Pipeline"
    VAD["ContinuousVadProcessor\n(pipeline.rs)"]
    RM["RecordingManager\n(recording_manager.rs)"]
  end

  subgraph "Whisper Engine"
    CMD["whisper_transcribe_audio\n(commands.rs)"]
    WE["WhisperEngine::transcribe_audio\n(whisper_engine.rs)"]
    WRS["whisper-rs\n(Inference)"]
  end

  subgraph "Data Layer"
    TR["TranscriptsRepository\n(repository.rs)"]
    DB[("SQLite DB")]
  end

  VAD -->|"SpeechSegment"| RM
  RM -->|"invoke"| CMD
  CMD --> WE
  WE --> WRS
  WRS -->|"Text"| WE
  WE -->|"Cleaned Text"| CMD
  CMD --> TR
  TR --> DB
```

Sources: [frontend/src-tauri/src/whisper_engine/commands.rs:331-348](), [frontend/src-tauri/src/audio/hardware_detector.rs:204-215]()

---

# Page: Parakeet Engine

# Parakeet Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/build_backup.bat](frontend/build_backup.bat)
- [frontend/src-tauri/src/audio/constants.rs](frontend/src-tauri/src/audio/constants.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs.backup](frontend/src-tauri/src/audio/recording_commands.rs.backup)
- [frontend/src-tauri/src/audio/transcription/engine.rs](frontend/src-tauri/src/audio/transcription/engine.rs)
- [frontend/src-tauri/src/parakeet_engine/commands.rs](frontend/src-tauri/src/parakeet_engine/commands.rs)
- [frontend/src-tauri/src/parakeet_engine/mod.rs](frontend/src-tauri/src/parakeet_engine/mod.rs)
- [frontend/src-tauri/src/parakeet_engine/model.rs](frontend/src-tauri/src/parakeet_engine/model.rs)
- [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs](frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs)
- [frontend/src/app/settings/page.tsx](frontend/src/app/settings/page.tsx)
- [frontend/src/components/ModelDownloadProgress.tsx](frontend/src/components/ModelDownloadProgress.tsx)
- [frontend/src/components/ParakeetModelManager.tsx](frontend/src/components/ParakeetModelManager.tsx)
- [frontend/src/components/RecordingStatusBar.tsx](frontend/src/components/RecordingStatusBar.tsx)
- [frontend/src/components/SettingTabs.tsx](frontend/src/components/SettingTabs.tsx)
- [frontend/src/components/TranscriptSettings.tsx](frontend/src/components/TranscriptSettings.tsx)
- [frontend/src/components/WhisperModelManager.tsx](frontend/src/components/WhisperModelManager.tsx)
- [frontend/src/lib/parakeet.ts](frontend/src/lib/parakeet.ts)
- [frontend/src/lib/whisper.ts](frontend/src/lib/whisper.ts)

</details>



This page documents the Parakeet transcription engine: its Rust implementation, the ONNX inference model internals, the Tauri command surface, and the frontend components that manage model downloads and display progress. For general context on how Parakeet relates to the Whisper engine and how the active engine is selected, see [Transcription Engines (4)](). For the shared model status lifecycle and the `ModelDownloadProgress` UI component, see [Model Download and Status Management (4.3)]().

---

## Overview

Parakeet is a second local speech-to-text engine bundled with Meetily, offered as a faster alternative to Whisper. It is based on NVIDIA NeMo's `parakeet-tdt-0.6b` model, exported to ONNX format and run via the `ort` (ONNX Runtime) crate — meaning it runs entirely on-device without requiring GPU or network access during inference.

The engine is implemented in three Rust source files under `frontend/src-tauri/src/parakeet_engine/`:

| File | Role |
|---|---|
| `mod.rs` | Module declarations and re-exports [frontend/src-tauri/src/parakeet_engine/mod.rs:1-27]() |
| `parakeet_engine.rs` | `ParakeetEngine` orchestrator: model registry, download, lifecycle [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:114-122]() |
| `model.rs` | `ParakeetModel`: three ONNX sessions + inference logic [frontend/src-tauri/src/parakeet_engine/model.rs:46-53]() |
| `commands.rs` | Tauri command wrappers and global engine state [frontend/src-tauri/src/parakeet_engine/commands.rs:1-8]() |

Sources: [frontend/src-tauri/src/parakeet_engine/mod.rs:1-27](), [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:114-122]()

---

## Module Structure

**Module structure diagram: `parakeet_engine` crate**

```mermaid
graph TD
    mod["mod.rs (parakeet_engine module)"]
    mod --> pe["parakeet_engine.rs\nParakeetEngine struct"]
    mod --> m["model.rs\nParakeetModel struct"]
    mod --> cmd["commands.rs\nTauri command surface"]

    pe --> m
    cmd --> pe

    subgraph "Exported types"
        T1["ParakeetEngine"]
        T2["ParakeetEngineError"]
        T3["QuantizationType"]
        T4["ModelInfo"]
        T5["ModelStatus"]
        T6["DownloadProgress"]
        T7["ParakeetModel"]
        T8["ParakeetError"]
        T9["TimestampedResult"]
    end
    mod --> T1
    mod --> T2
    mod --> T3
    mod --> T4
    mod --> T5
    mod --> T6
    mod --> T7
    mod --> T8
    mod --> T9
```

Sources: [frontend/src-tauri/src/parakeet_engine/mod.rs:1-27]()

---

## Available Models

The engine registers several model variants at discovery time. While FP32 variants are supported via the `QuantizationType` enum [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:14-18](), the system defaults to **Int8** for optimal performance [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:20-24]().

| Model Name | Version | Quantization | Size (MB) | Speed Label |
|---|---|---|---|---|
| `parakeet-tdt-0.6b-v3-int8` | v3 | Int8 | 670 | Ultra Fast (v3) |
| `parakeet-tdt-0.6b-v2-int8` | v2 | Int8 | 661 | Fast (v2) |
| `parakeet-tdt-0.6b-v3-fp32` | v3 | FP32 | 2554 | Fast |

**Required files per model variant:**

| Session | Quantized Filename (Int8) | Regular Filename (FP32) |
|---|---|---|
| Encoder | `encoder-model.int8.onnx` | `encoder-model.onnx` |
| Decoder Joint | `decoder_joint-model.int8.onnx` | `decoder_joint-model.onnx` |
| Preprocessor | `nemo128.onnx` | `nemo128.onnx` |
| Vocabulary | `vocab.txt` | `vocab.txt` |

Sources: [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:174-177](), [frontend/src-tauri/src/parakeet_engine/model.rs:95-113](), [frontend/src/lib/parakeet.ts:65-87]()

---

## ParakeetEngine: Lifecycle and State

`ParakeetEngine` is the top-level orchestrator. It is stored as a global singleton in `commands.rs` [frontend/src-tauri/src/parakeet_engine/commands.rs:8]():

```rust
pub static PARAKEET_ENGINE: Mutex<Option<Arc<ParakeetEngine>>> = Mutex::new(None);
```

The engine holds the following shared state, protected by `tokio::sync::RwLock`:

| Field | Type | Purpose |
|---|---|---|
| `models_dir` | `PathBuf` | Root directory for model subdirectories [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:115]() |
| `current_model` | `Arc<RwLock<Option<ParakeetModel>>>` | The currently loaded ONNX model instance [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:116]() |
| `available_models` | `Arc<RwLock<HashMap<String, ModelInfo>>>` | Registry updated by `discover_models()` [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:118]() |
| `active_downloads` | `Arc<RwLock<HashSet<String>>>` | Prevents concurrent downloads of the same model [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:121]() |

### Model Directory Resolution

`ParakeetEngine::new_with_models_dir()` resolves the models path in this priority order:

1. Caller-provided path joined with `parakeet/` [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:128]()
2. Debug builds: `current_dir/models/parakeet` [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:136]()
3. Production builds: `{data_dir}/Meetily/models/parakeet` [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:139-145]()

Sources: [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:126-164](), [frontend/src-tauri/src/parakeet_engine/commands.rs:15-33]()

---

## ParakeetModel: ONNX Inference Internals

`ParakeetModel` (in `model.rs`) encapsulates three separate ONNX `Session` objects [frontend/src-tauri/src/parakeet_engine/model.rs:46-53]():

| Session Field | File loaded | Role |
|---|---|---|
| `preprocessor` | `nemo128.onnx` | Converts raw waveform to mel-filterbank features [frontend/src-tauri/src/parakeet_engine/model.rs:65]() |
| `encoder` | `encoder-model.onnx` | Encodes features into latent representations [frontend/src-tauri/src/parakeet_engine/model.rs:63]() |
| `decoder_joint` | `decoder_joint-model.onnx` | RNN-T joint decoder, produces token logits [frontend/src-tauri/src/parakeet_engine/model.rs:64]() |

### Inference Pipeline

The inference pipeline converts raw PCM samples into `TimestampedResult` objects containing text, tokens, and timing data [frontend/src-tauri/src/parakeet_engine/model.rs:24-28]().

**Inference data flow diagram**

```mermaid
flowchart LR
    A["transcribe_samples(Vec<f32>)"]
    B["recognize_batch(waveforms, waveforms_len)"]
    C["preprocess(waveforms, waveforms_lens)"]
    D["nemo128.onnx session\nOutputs: features, features_lens"]
    E["encode(audio_signal, length)"]
    F["encoder-model.onnx session\nOutputs: outputs, encoded_lengths"]
    G["decode_sequence(encodings, encodings_len)"]
    H["decode_step(prev_tokens, prev_state, encoder_step)"]
    I["decoder_joint-model.onnx session\nOutputs: outputs, output_states_1/2"]
    J["decode_tokens(tokens, timestamps)"]
    K["TimestampedResult\n{ text, timestamps, tokens }"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> H
    H --> J
    J --> K
```

Sources: [frontend/src-tauri/src/parakeet_engine/model.rs:178-224](), [frontend/src-tauri/src/parakeet_engine/model.rs:24-28]()

---

## Tauri Command Surface

The Parakeet engine is exposed to the frontend via several Tauri commands in `commands.rs`.

| Command | Purpose |
|---|---|
| `parakeet_init` | Initializes the global engine singleton [frontend/src-tauri/src/parakeet_engine/commands.rs:41]() |
| `parakeet_get_available_models` | Lists models found in the filesystem [frontend/src-tauri/src/parakeet_engine/commands.rs:55]() |
| `parakeet_load_model` | Loads a specific model into memory [frontend/src-tauri/src/parakeet_engine/commands.rs:72]() |
| `parakeet_validate_model_ready` | Ensures a model is loaded, auto-loading if necessary [frontend/src-tauri/src/parakeet_engine/commands.rs:179]() |
| `parakeet_download_model` | Triggers background model download [frontend/src-tauri/src/parakeet_engine/commands.rs:379]() |

### Model Loading Events
When `parakeet_load_model` is invoked, it emits status events to the frontend:
- `parakeet-model-loading-started` [frontend/src-tauri/src/parakeet_engine/commands.rs:83]()
- `parakeet-model-loading-completed` [frontend/src-tauri/src/parakeet_engine/commands.rs:99]()
- `parakeet-model-loading-failed` [frontend/src-tauri/src/parakeet_engine/commands.rs:108]()

Sources: [frontend/src-tauri/src/parakeet_engine/commands.rs:41-177]()

---

## ParakeetModelManager Component

The `ParakeetModelManager` React component provides the UI for selecting and downloading Parakeet models [frontend/src/components/ParakeetModelManager.tsx:22]().

### Download Progress Throttling
To prevent UI jank from high-frequency Tauri events, the component implements a throttling mechanism. It only updates the React state if 300ms have passed since the last update or if the progress has jumped by at least 5% [frontend/src/components/ParakeetModelManager.tsx:84-107]().

### Event Listeners
The component listens for the following backend events:
- `parakeet-model-download-progress`: Updates the progress bar [frontend/src/components/ParakeetModelManager.tsx:84]()
- `parakeet-model-download-complete`: Updates model status to "Available" and auto-selects the model [frontend/src/components/ParakeetModelManager.tsx:112]()
- `parakeet-model-download-error`: Displays a toast with a retry option [frontend/src/components/ParakeetModelManager.tsx:152]()

Sources: [frontend/src/components/ParakeetModelManager.tsx:1-196](), [frontend/src/lib/parakeet.ts:152-206]()

---

## Engine Selection

Users can switch between Whisper and Parakeet in the **Transcription Settings** [frontend/src/components/TranscriptSettings.tsx:124-125](). When Parakeet is selected, the `TranscriptSettings` component renders the `ParakeetModelManager` [frontend/src/components/TranscriptSettings.tsx:9]().

Before a recording starts, the `validate_transcription_model_ready` function in `engine.rs` checks the user's configuration and ensures the chosen engine (Whisper or Parakeet) is initialized and has a model loaded [frontend/src-tauri/src/audio/transcription/engine.rs:55-146]().

Sources: [frontend/src/components/TranscriptSettings.tsx:1-131](), [frontend/src-tauri/src/audio/transcription/engine.rs:55-146]()

---

# Page: Model Download and Status Management

# Model Download and Status Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/summary/summary_engine/models.rs](frontend/src-tauri/src/summary/summary_engine/models.rs)
- [frontend/src/app/settings/page.tsx](frontend/src/app/settings/page.tsx)
- [frontend/src/components/ModelDownloadProgress.tsx](frontend/src/components/ModelDownloadProgress.tsx)
- [frontend/src/components/ParakeetModelManager.tsx](frontend/src/components/ParakeetModelManager.tsx)
- [frontend/src/components/SettingTabs.tsx](frontend/src/components/SettingTabs.tsx)
- [frontend/src/components/TranscriptSettings.tsx](frontend/src/components/TranscriptSettings.tsx)
- [frontend/src/components/WhisperModelManager.tsx](frontend/src/components/WhisperModelManager.tsx)
- [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx](frontend/src/components/onboarding/steps/DownloadProgressStep.tsx)
- [frontend/src/components/shared/DownloadProgressToast.tsx](frontend/src/components/shared/DownloadProgressToast.tsx)
- [frontend/src/constants/modelDefaults.ts](frontend/src/constants/modelDefaults.ts)
- [frontend/src/contexts/OnboardingContext.tsx](frontend/src/contexts/OnboardingContext.tsx)
- [frontend/src/lib/onboarding-summary-model.ts](frontend/src/lib/onboarding-summary-model.ts)
- [frontend/src/lib/parakeet.ts](frontend/src/lib/parakeet.ts)
- [frontend/src/lib/whisper.ts](frontend/src/lib/whisper.ts)
- [frontend/tests/lib/onboarding-summary-model.test.mjs](frontend/tests/lib/onboarding-summary-model.test.mjs)

</details>



This page documents the shared model lifecycle infrastructure used by all engine types in Meetily: Whisper (transcription), Parakeet (transcription), and the built-in AI summary engine. It covers the `ModelStatus` state machine, the download pipeline (including resume and cancellation), the Tauri command surface, and the React components that render progress and manage user interaction.

For the Whisper engine's transcription logic and model-specific details, see [4.1](). For the Parakeet engine, see [4.2](). For the built-in AI sidecar and summary model selection, see [5.2]().

---

## ModelStatus State Machine

Each engine defines its own `ModelStatus` enum in Rust. The Whisper and Parakeet enums are structurally identical; the summary `ModelDef` used by the summary engine manages state via the `ModelManager` and associated Tauri commands.

### Enum Definitions

| Variant | Whisper / Parakeet | Summary Engine | Meaning |
|---|---|---|---|
| `Available` | ✓ | ✓ | File present and validated |
| `Missing` | ✓ | — | File absent |
| `NotDownloaded` | — | ✓ | File absent (summary engine) |
| `Downloading { progress: u8 }` | ✓ | ✓ | In-flight download, 0–100% |
| `Error(String)` | ✓ | ✓ | Last download attempt failed |
| `Corrupted { file_size, expected_min_size }` | ✓ | ✓ | File present but fails validation |

Sources: [frontend/src/lib/whisper.ts:15-20](), [frontend/src/lib/parakeet.ts:17-22](), [frontend/src-tauri/src/summary/summary_engine/models.rs:128-160]()

---

**Diagram: ModelStatus State Transitions**

```mermaid
stateDiagram-v2
    [*] --> "Missing/NotDownloaded": "Engine Init / Discovery"
    "Missing/NotDownloaded" --> "Downloading": "Invoke Download Command"
    "Downloading" --> "Available": "Validation Passes"
    "Downloading" --> "Error": "Network / IO Failure"
    "Downloading" --> "Cancelled": "Invoke Cancel Command"
    "Cancelled" --> "Missing/NotDownloaded": "Reset State"
    "Available" --> "Corrupted": "Validation Fails (Size/Magic Bytes)"
    "Corrupted" --> "Downloading": "Re-download / Retry"
    "Error" --> "Downloading": "Retry Download"
```

Sources: [frontend/src/components/WhisperModelManager.tsx:132-210](), [frontend/src/components/ParakeetModelManager.tsx:84-185](), [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:197-260]()

---

## Model Discovery and Validation

Each engine exposes discovery logic that scans the filesystem and returns available models. Validation ensures that files are not only present but structurally sound before being loaded for inference.

### Validation Strategies

| Engine | Method | Check |
|---|---|---|
| Whisper | `validate_model_file` | Reads GGML magic bytes to confirm file is a valid GGML model. |
| Parakeet | `validate_model_directory` | Checks for required ONNX files (encoder, decoder, preprocessor) and minimum file sizes. |
| Summary | `scan_models` | Validates GGUF file existence and compares file size against `ModelDef.size_mb`. |

A file that exists but fails validation transitions to `Corrupted`. This prevents the engine from attempting to load partial or invalid data, which would result in a process crash.

Sources: [frontend/src/lib/whisper.ts:20](), [frontend/src/lib/parakeet.ts:22](), [frontend/src-tauri/src/summary/summary_engine/models.rs:136-154]()

---

## Download Pipeline

All engines use a standardized download pipeline with progress reporting. The `DownloadProgress` interface is shared across the UI to provide a consistent experience.

### Progress and Metrics

The system tracks several metrics during a download to inform the user:
- **Progress Percentage**: 0-100% completion.
- **Downloaded MB**: Current amount of data written to disk.
- **Total MB**: Expected size of the model.
- **Speed**: Current download rate in Mbps or MB/s.

Sources: [frontend/src/contexts/OnboardingContext.tsx:23-35](), [frontend/src/components/shared/DownloadProgressToast.tsx:9-19]()

### Download Resume and Cancellation

The download implementation supports:
1. **Range-based Resume**: If a download is interrupted, the system checks the existing file size and requests only the remaining bytes from the server using HTTP `Range` headers.
2. **Cancellation**: Users can abort a download via the UI. This triggers a cancellation signal in the Rust backend, which stops the stream and cleans up partial files if necessary.

Sources: [frontend/src/components/ParakeetModelManager.tsx:210-230](), [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:63-103]()

---

## UI Components

### ModelDownloadProgress and Toast

Meetily uses two primary ways to show progress:
1. **In-place Progress**: Components like `WhisperModelManager` and `ParakeetModelManager` show progress bars directly next to the model entry.
2. **Global Toasts**: The `useDownloadProgressToast` hook and `DownloadProgressToast` component provide a non-intrusive way to monitor downloads while navigating other parts of the app.

```mermaid
flowchart TD
    subgraph UI["Frontend UI Space"]
        WMM["WhisperModelManager"]
        PMM["ParakeetModelManager"]
        DPT["DownloadProgressToast"]
    end

    subgraph Hooks["Logic Space"]
        UDP["useDownloadProgressToast"]
        OC["OnboardingContext"]
    end

    subgraph Backend["Tauri / Rust Space"]
        W_CMD["whisper_download_model"]
        P_CMD["parakeet_download_model"]
        S_CMD["builtin_ai_download_model"]
    end

    WMM -- "invoke" --> W_CMD
    PMM -- "invoke" --> P_CMD
    UDP -- "listen" --> W_CMD
    UDP -- "listen" --> P_CMD
    OC -- "listen" --> S_CMD
    DPT -- "renders" --> UDP
```

Sources: [frontend/src/components/shared/DownloadProgressToast.tsx:126-195](), [frontend/src/components/WhisperModelManager.tsx:132-157](), [frontend/src/components/ParakeetModelManager.tsx:85-109]()

### Error Handling and Categorization

The `DownloadProgressToast` categorizes backend errors into user-friendly messages:
- **Network Errors**: "Check your internet connection."
- **Storage Errors**: "Check available disk space."
- **Validation Errors**: "File validation failed - Please retry."

Sources: [frontend/src/components/shared/DownloadProgressToast.tsx:22-48]()

---

## Onboarding Integration

During the onboarding flow, model downloads are prioritized to ensure the app is ready for its first recording.

1. **Automatic Selection**: The app fetches a recommended summary model based on system hardware via `builtin_ai_get_recommended_model`.
2. **Background Downloading**: Downloads are started in the background while the user completes other onboarding steps (e.g., permissions).
3. **DownloadProgressStep**: A dedicated step in the onboarding wizard displays the status of the Parakeet and Summary models.

Sources: [frontend/src/contexts/OnboardingContext.tsx:110-136](), [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx:168-194]()

---

## TypeScript Type Definitions

The frontend mirrors the Rust state machine using TypeScript discriminated unions to handle the various states of a model.

```typescript
// Example from Whisper implementation
export type ModelStatus =
  | 'Available'
  | 'Missing'
  | { Downloading: number }
  | { Error: string }
  | { Corrupted: { file_size: number; expected_min_size: number } };
```

Sources: [frontend/src/lib/whisper.ts:15-20](), [frontend/src/lib/parakeet.ts:17-22]()

---

# Page: AI Summary System

# AI Summary System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/summary/commands.rs](frontend/src-tauri/src/summary/commands.rs)
- [frontend/src-tauri/src/summary/mod.rs](frontend/src-tauri/src/summary/mod.rs)
- [frontend/src-tauri/src/summary/processor.rs](frontend/src-tauri/src/summary/processor.rs)
- [frontend/src-tauri/src/summary/service.rs](frontend/src-tauri/src/summary/service.rs)
- [frontend/src/components/LanguagePickerPopover.tsx](frontend/src/components/LanguagePickerPopover.tsx)
- [frontend/src/components/MeetingDetails/SummaryPanel.tsx](frontend/src/components/MeetingDetails/SummaryPanel.tsx)
- [frontend/src/components/SummaryLanguageSettings.tsx](frontend/src/components/SummaryLanguageSettings.tsx)
- [frontend/src/hooks/meeting-details/useSummaryGeneration.ts](frontend/src/hooks/meeting-details/useSummaryGeneration.ts)
- [frontend/src/hooks/useRecentLanguages.ts](frontend/src/hooks/useRecentLanguages.ts)
- [frontend/src/lib/summary-languages.ts](frontend/src/lib/summary-languages.ts)

</details>



This page documents how Meetily converts a meeting transcript into a formatted AI summary: the processing pipeline, the supported LLM provider backends, the `SummaryProcess` lifecycle, and the mechanism by which the frontend drives and polls generation.

For the transcription system that produces the raw text fed into this pipeline, see [Transcription Engines](#4). For the database schema of the `summary_processes` table, see [Data Layer](#6). For the detailed summary generation flow from a frontend perspective, see [Summary Generation Flow](#5.1). For the built-in AI sidecar in depth, see [Built-in AI and llama-helper Sidecar](#5.2). For external provider configuration, see [LLM Provider Integrations](#5.3).

---

## Module Structure

All summary logic lives under `frontend/src-tauri/src/summary/`. The module is divided into focused sub-modules.

| Sub-module | File | Role |
|---|---|---|
| `commands` | `summary/commands.rs` | Tauri command handlers (`api_process_transcript`, `api_get_summary`, etc.) |
| `llm_client` | `summary/llm_client.rs` | Provider-agnostic `generate_summary` function and `LLMProvider` enum |
| `processor` | `summary/processor.rs` | Text chunking, multi-pass summarization, and English normalization |
| `service` | `summary/service.rs` | `SummaryService` — background task orchestration and result caching |
| `templates` | `summary/templates.rs` | Template loading, `to_markdown_structure`, `to_section_instructions` |
| `language_detection`| `summary/language_detection.rs` | Logic for detecting the dominant language of a transcript |
| `metadata` | `summary/metadata.rs` | Reading/writing language preferences to meeting `metadata.json` |

Sources: [frontend/src-tauri/src/summary/mod.rs:1-78](), [frontend/src-tauri/src/summary/commands.rs:1-65]()

---

## End-to-End Pipeline

The summary generation process is asynchronous. The frontend initiates the request via a Tauri command, which spawns a background task. The frontend then polls for status updates until completion.

**AI Summary Generation Pipeline**

```mermaid
flowchart TD
    FE["useSummaryGeneration.ts\n(Frontend Hook)"] -->|"invoke api_process_transcript"| CMD["commands::api_process_transcript\n(Tauri command)"]

    CMD --> RESET["SummaryProcessesRepository\ncreate_or_reset_process()\nstatus = 'PENDING'"]
    CMD --> SPAWN["tokio::spawn\nSummaryService::process_transcript_background()"]

    SPAWN --> LANG["resolve_summary_language()\n(Auto-detect or Metadata)"]
    SPAWN --> PROC["processor::generate_meeting_summary()"]
    
    PROC --> LLM["llm_client::generate_summary()\nroutes to provider"]
    
    LLM --> NORM["processor::resolve_final_language_action()\n(English Normalization or Translation)"]
    
    NORM --> RESULT["(final_markdown, english_cache)"]

    RESULT -->|"success"| COMPLETE["SummaryProcessesRepository\nupdate_process_completed()\nstatus = 'completed'"]
    RESULT -->|"cancelled"| CANCEL["update_process_cancelled()\nstatus = 'cancelled'"]
    RESULT -->|"error"| FAIL["update_process_failed()\nstatus = 'failed'"]

    COMPLETE --> DB[("SQLite\nsummary_processes table")]
    CANCEL --> DB
    FAIL --> DB

    DB -->|"frontend polls api_get_summary"| SIDEBAR["SidebarProvider.tsx\nstartSummaryPolling()"]
    SIDEBAR --> PANEL["SummaryPanel.tsx\n(BlockNote editor)"]
```

Sources: [frontend/src-tauri/src/summary/service.rs:192-358](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:100-160](), [frontend/src-tauri/src/summary/processor.rs:36-47]()

---

## LLM Provider Routing

The `LLMProvider` enum in `summary/llm_client.rs` is the central discriminator for routing generation requests. All providers share the same call signature through `generate_summary`.

**LLMProvider Routing and Data Structures**

```mermaid
flowchart LR
    GS["generate_summary()\nllm_client.rs"] --> ENUM{"LLMProvider\nenum"}

    ENUM -->|"BuiltInAI"| BIA["BuiltInAIClient\n→ llama-helper sidecar"]
    ENUM -->|"Ollama"| OLL["OllamaClient\n(OpenAI-compatible)"]
    ENUM -->|"OpenAI"| OAI["OpenAIClient\n(api.openai.com)"]
    ENUM -->|"Anthropic"| ANT["AnthropicClient\n(api.anthropic.com)"]
    ENUM -->|"CustomOpenAI"| CUS["CustomOpenAIClient\n(CustomOpenAIConfig)"]

    subgraph Config ["Code Entity Space"]
        direction TB
        COC["CustomOpenAIConfig struct"]
        MC["ModelConfig (Frontend)"]
    end

    CUS -.-> COC
    FE_UI["SummaryPanel.tsx"] -.-> MC
```

Sources: [frontend/src-tauri/src/summary/llm_client.rs:67-92](), [frontend/src-tauri/src/summary/mod.rs:15-31](), [frontend/src-tauri/src/summary/processor.rs:1-5]()

---

## Language Handling and English Normalization

Meetily implements a "English-first" internal pipeline. Summaries are initially generated in English to maximize LLM reasoning performance, then normalized or translated based on user preference.

| Action | Logic |
|---|---|
| **Auto-Detection** | `detect_summary_language` analyzes transcript chunks to determine the dominant language. |
| **English Normalization** | If the target is English, `english_normalization_system_prompt` is used to clean the Markdown. |
| **Translation Pass** | If a specific language is requested (e.g., Spanish), a second LLM pass uses `translation_system_prompt`. |
| **Caching** | `EnglishSummaryCache` stores the intermediate English version to allow instant translation switching without re-summarizing. |

Sources: [frontend/src-tauri/src/summary/processor.rs:49-58](), [frontend/src-tauri/src/summary/processor.rs:124-135](), [frontend/src-tauri/src/summary/service.rs:74-79](), [frontend/src-tauri/src/summary/language_detection.rs:10-25]()

---

## Text Chunking Strategy

The `processor::generate_meeting_summary` function manages context window limitations by chunking long transcripts.

| Strategy | Description |
|---|---|
| **Single-pass** | Entire transcript sent as one request. Used when transcript is below `token_threshold`. |
| **Recursive** | Transcript is split via `chunk_text`. Chunks are summarized via `build_chunk_summary_user_prompt`, then combined via `build_combine_summary_user_prompt`. |

Token estimation uses `rough_token_count` (character count based) to avoid the overhead of full BPE tokenization in the Rust core.

Sources: [frontend/src-tauri/src/summary/processor.rs:137-147](), [frontend/src-tauri/src/summary/processor.rs:175-177](), [frontend/src-tauri/src/summary/processor.rs:200-250]()

---

## Summary Process Lifecycle

Each summary generation creates or resets a row in the `summary_processes` table. The `SummaryProcess` database model tracks all state for a single generation attempt, including backups for regeneration safety.

**SummaryProcess Status Transitions**

```mermaid
stateDiagram-v2
    [*] --> PENDING : "api_process_transcript\nBacks up 'result' to 'result_backup'"
    PENDING --> completed : "SummaryService success\nClears backup"
    PENDING --> failed : "SummaryService error\nRestores from 'result_backup'"
    PENDING --> cancelled : "api_cancel_summary\nRestores from 'result_backup'"
    completed --> PENDING : "User triggers Regeneration"
```

Sources: [frontend/src-tauri/src/summary/service.rs:196-204](), [frontend/src-tauri/src/database/repositories/summary.rs:85-119](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:166-193]()

---

## Cancellation and Polling

`SummaryService` maintains a global `CANCELLATION_REGISTRY`. Each active generation is registered before the background task starts. 

1. **Cancellation**: `api_cancel_summary` signals the `CancellationToken`. The `processor` and `llm_client` check this token at chunk boundaries to halt execution immediately.
2. **Polling**: `useSummaryGeneration` utilizes `startSummaryPolling` from `SidebarProvider.tsx`. It invokes `api_get_summary` every 5 seconds until the status reaches a terminal state (`completed`, `failed`, or `cancelled`).

Sources: [frontend/src-tauri/src/summary/service.rs:29-30](), [frontend/src-tauri/src/summary/service.rs:207-215](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:166-170](), [frontend/src/components/Sidebar/SidebarProvider.tsx:188-267]()

---

## Output Post-Processing

After generation, the system performs cleanup to ensure the result is valid Markdown for the [BlockNote](https://www.blocknotejs.org/) editor:

- **Thinking Tags**: `THINKING_TAG_REGEX` strips `<think>` or `<thinking>` blocks often produced by "reasoning" models (e.g., DeepSeek).
- **Title Stripping**: `strip_title_if_present` removes the leading `# ` H1 if the frontend already displays the meeting title separately.
- **Meeting Name**: `extract_meeting_name_from_markdown` suggests a new meeting title based on the LLM's first H1.

Sources: [frontend/src-tauri/src/summary/processor.rs:11-13](), [frontend/src-tauri/src/summary/service.rs:33-54](), [frontend/src-tauri/src/summary/processor.rs:341-355]()

---

# Page: Summary Generation Flow

# Summary Generation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql](frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql)
- [frontend/src-tauri/src/database/repositories/summary.rs](frontend/src-tauri/src/database/repositories/summary.rs)
- [frontend/src-tauri/src/summary/language_detection.rs](frontend/src-tauri/src/summary/language_detection.rs)
- [frontend/src-tauri/src/summary/processor.rs](frontend/src-tauri/src/summary/processor.rs)
- [frontend/src-tauri/src/summary/service.rs](frontend/src-tauri/src/summary/service.rs)
- [frontend/src-tauri/src/summary/templates/defaults.rs](frontend/src-tauri/src/summary/templates/defaults.rs)
- [frontend/src-tauri/src/summary/templates/loader.rs](frontend/src-tauri/src/summary/templates/loader.rs)
- [frontend/src-tauri/src/summary/templates/mod.rs](frontend/src-tauri/src/summary/templates/mod.rs)
- [frontend/src-tauri/src/summary/templates/types.rs](frontend/src-tauri/src/summary/templates/types.rs)
- [frontend/src-tauri/templates/README.md](frontend/src-tauri/templates/README.md)
- [frontend/src-tauri/templates/daily_standup.json](frontend/src-tauri/templates/daily_standup.json)
- [frontend/src-tauri/templates/project_sync.json](frontend/src-tauri/templates/project_sync.json)
- [frontend/src-tauri/templates/psychatric_session.json](frontend/src-tauri/templates/psychatric_session.json)
- [frontend/src-tauri/templates/retrospective.json](frontend/src-tauri/templates/retrospective.json)
- [frontend/src-tauri/templates/sales_marketing_client_call.json](frontend/src-tauri/templates/sales_marketing_client_call.json)
- [frontend/src-tauri/templates/standard_meeting.json](frontend/src-tauri/templates/standard_meeting.json)
- [frontend/src/app/meeting-details/page-content.tsx](frontend/src/app/meeting-details/page-content.tsx)
- [frontend/src/app/meeting-details/page.tsx](frontend/src/app/meeting-details/page.tsx)
- [frontend/src/components/LanguagePickerPopover.tsx](frontend/src/components/LanguagePickerPopover.tsx)
- [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx](frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx)
- [frontend/src/components/MeetingDetails/SummaryPanel.tsx](frontend/src/components/MeetingDetails/SummaryPanel.tsx)
- [frontend/src/components/ModelSettingsModal.tsx](frontend/src/components/ModelSettingsModal.tsx)
- [frontend/src/components/SummaryLanguageSettings.tsx](frontend/src/components/SummaryLanguageSettings.tsx)
- [frontend/src/hooks/meeting-details/useSummaryGeneration.ts](frontend/src/hooks/meeting-details/useSummaryGeneration.ts)
- [frontend/src/hooks/useRecentLanguages.ts](frontend/src/hooks/useRecentLanguages.ts)
- [frontend/src/lib/summary-languages.ts](frontend/src/lib/summary-languages.ts)

</details>



This page documents the end-to-end pipeline that turns stored meeting transcripts into a formatted AI summary. It covers the frontend hook that initiates generation, the Tauri command surface, the Rust background task, all status transitions in the database, and how the frontend polls and displays the result.

For details on how specific LLM providers (Ollama, OpenAI, Anthropic, etc.) are configured and called, see **5.3 LLM Provider Integrations**. For the built-in llama-helper sidecar specifically, see **5.2 Built-in AI and llama-helper Sidecar**. For the database schema of the `summary_processes` table, see **6.2 Database Schema and Migrations**.

---

## Overview

Summary generation is an asynchronous, background operation. The frontend makes a single Tauri IPC call to kick off processing, then polls a separate endpoint until the result is ready. The database row in `summary_processes` is the authoritative source of truth for generation status at all times.

**Participants at a glance:**

| Layer | Key Symbol | File |
|---|---|---|
| Frontend hook | `useSummaryGeneration` | [frontend/src/hooks/meeting-details/useSummaryGeneration.ts]() |
| Tauri command (start) | `api_process_transcript` | [frontend/src-tauri/src/summary/commands.rs]() |
| Tauri command (poll) | `api_get_summary` | [frontend/src-tauri/src/summary/commands.rs]() |
| Tauri command (cancel) | `api_cancel_summary` | [frontend/src-tauri/src/summary/commands.rs]() |
| Rust background worker | `SummaryService::process_transcript_background` | [frontend/src-tauri/src/summary/service.rs]() |
| LLM routing + chunking | `generate_meeting_summary` | [frontend/src-tauri/src/summary/processor.rs]() |
| LLM HTTP dispatch | `generate_summary` | [frontend/src-tauri/src/summary/llm_client.rs]() |
| Database repository | `SummaryProcessesRepository` | [frontend/src-tauri/src/database/repositories/summary.rs]() |
| DB model | `SummaryProcess` | [frontend/src-tauri/src/database/models.rs]() |

---

## End-to-End Flow

**Diagram: Summary Generation Pipeline (Code Entity View)**

```mermaid
sequenceDiagram
    participant Hook as "useSummaryGeneration.ts"
    participant TauriStart as "api_process_transcript"
    participant Repo as "SummaryProcessesRepository"
    participant BG as "SummaryService::process_transcript_background"
    participant Proc as "generate_meeting_summary"
    participant LLM as "generate_summary"
    participant Poll as "startSummaryPolling (SidebarProvider)"
    participant TauriPoll as "api_get_summary"

    Hook->>TauriStart: "invoke api_process_transcript {text, model, meetingId, templateId}"
    TauriStart->>Repo: "create_or_reset_process() -> status='PENDING'"
    TauriStart->>BG: "tauri::async_runtime::spawn()"
    TauriStart-->>Hook: "ProcessTranscriptResponse { process_id }"
    Hook->>Poll: "startSummaryPolling(meeting.id, process_id, callback)"
    loop "Every N seconds"
        Poll->>TauriPoll: "invoke api_get_summary { meetingId }"
        TauriPoll->>Repo: "get_summary_data_for_meeting()"
        Repo-->>TauriPoll: "SummaryProcess row"
        TauriPoll-->>Poll: "SummaryResponse { status, data, error }"
        Poll-->>Hook: "callback(pollingResult)"
    end
    BG->>Proc: "generate_meeting_summary()"
    Proc->>LLM: "generate_summary() [one or more calls]"
    LLM-->>Proc: "raw markdown"
    Proc-->>BG: "(final_markdown, chunk_count)"
    BG->>Repo: "update_process_completed() -> status='completed'"
```

Sources: [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:100-162](), [frontend/src-tauri/src/summary/service.rs:193-350](), [frontend/src-tauri/src/summary/processor.rs:175-400]()

---

## Step 1 — Frontend: `useSummaryGeneration` Hook

The `useSummaryGeneration` hook is the primary entry point for initiating summary generation. It is consumed by the Meeting Details page.

### Language Resolution
Before starting generation, the hook resolves the target language via `resolveSummaryLanguage` [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:16-49](). It checks:
1. Per-meeting saved preference [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:21-22]().
2. Cached detected language from metadata [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:31-32]().
3. Real-time language detection on the transcript text [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:38-39]().

### `processSummary`
[frontend/src/hooks/meeting-details/useSummaryGeneration.ts:100-160]()

This function handles both initial generation and regeneration. It calls `invokeTauri('api_process_transcript', ...)` with the resolved `summaryLanguage` and `templateId` [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:150-160]().

### Polling Callback
The callback passed to `startSummaryPolling` handles terminal states:

| `pollingResult.status` | Action |
|---|---|
| `completed` | Parse result, call `setAiSummary`, set status to `completed` [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:220-225]() |
| `cancelled` | Re-fetch existing summary from DB via `api_get_summary`, restore it [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:175-185]() |
| `error` / `failed` | If regeneration, restore previous summary; otherwise set error state [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:203-210]() |

Sources: [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:100-240]()

---

## Step 2 — Tauri Command: `api_process_transcript`

This command runs synchronously on the Tauri command thread to initialize the process record.

**Sequence:**
1. Calls `SummaryProcessesRepository::create_or_reset_process` — inserts or updates the `summary_processes` row with `status = 'PENDING'`.
2. Spawns `SummaryService::process_transcript_background` via `tauri::async_runtime::spawn`.
3. Returns a process ID (usually the `meeting_id`) immediately.

---

## Step 3 — Background Task: `SummaryService::process_transcript_background`

[frontend/src-tauri/src/summary/service.rs:193-350]()

This async function runs in a Tokio task. It manages cancellation tokens and coordinates the LLM calls.

**Diagram: Background Task Internal Flow**

```mermaid
flowchart TD
    A["SummaryService::process_transcript_background()"] --> B["register_cancellation_token(meeting_id)"]
    B --> C["LLMProvider::from_str(model_provider)"]
    C -->|"parse error"| FAIL["update_process_failed()"]
    C --> D{"provider type?"}
    D -->|"Ollama"| E["SettingsRepository::get_model_config() -> ollama_endpoint"]
    D -->|"CustomOpenAI"| F["SettingsRepository::get_custom_openai_config()"]
    D -->|"OpenAI/Claude/Groq"| G["SettingsRepository::get_api_key()"]
    E --> H{"token_threshold"}
    F --> H
    G --> H
    H --> I["generate_meeting_summary()"]
    I -->|"Ok(markdown, chunks)"| M["extract_meeting_name_from_markdown()"]
    M --> N["MeetingsRepository::update_meeting_title()"]
    N --> O["SummaryProcessesRepository::update_process_completed()"]
    I -->|"Err: cancelled"| P["SummaryProcessesRepository::update_process_cancelled()"]
    I -->|"Err: other"| FAIL
```

Sources: [frontend/src-tauri/src/summary/service.rs:193-350](), [frontend/src-tauri/src/summary/processor.rs:175-400]()

---

## Step 4 — Transcript Processing and Language Normalization

The summary system includes a robust multi-pass language normalization flow to ensure the final report matches the user's requested language.

### Language Mapping
The system maps BCP-47 tags to English language names used in LLM prompts via `language_name_from_code` [frontend/src-tauri/src/summary/processor.rs:83-122](). This ensures prompts like "Translate into Spanish" are sent instead of "Translate into es".

### Multi-Pass Generation
[frontend/src-tauri/src/summary/processor.rs:29-47]()

The `resolve_final_language_action` determines the strategy:
1. **ReturnEnglish**: If target and source are English.
2. **NormalizeEnglish**: If source is non-English but target is English (Pass 1 generates, Pass 2 normalizes prose).
3. **Translate**: If target is non-English (Pass 1 generates English, Pass 2 translates the Markdown) [frontend/src-tauri/src/summary/processor.rs:124-135]().

### `clean_llm_markdown_output`
Strips `<think>` / `<thinking>` blocks using `THINKING_TAG_REGEX` and removes wrapping markdown code fences [frontend/src-tauri/src/summary/processor.rs:11-13]().

Sources: [frontend/src-tauri/src/summary/processor.rs:11-135](), [frontend/src-tauri/src/summary/service.rs:133-151]()

---

## Step 5 — Template System

Meetily uses a template-based approach to structure summaries. Templates are defined as JSON files (e.g., `standard_meeting.json`, `project_sync.json`) and loaded via `TemplateLoader`.

**Template Components:**
- **Markdown Structure**: The visual skeleton of the report [frontend/src-tauri/src/summary/service.rs:124-131]().
- **Section Instructions**: Specific guidance for the LLM on how to fill each part of the template [frontend/src-tauri/src/summary/processor.rs:149-172]().

Sources: [frontend/src-tauri/src/summary/processor.rs:149-172](), [frontend/src-tauri/src/summary/service.rs:124-131]()

---

## Step 6 — Database Status and Caching

The `summary_processes` table stores all state. A sophisticated English-language cache is used to avoid re-generating the base summary when only the translation language changes.

### English Summary Cache
[frontend/src-tauri/src/summary/service.rs:75-79]()

The `EnglishSummaryCache` stores:
- The generated English Markdown.
- A `SummaryCacheSource` fingerprint containing transcript hash, template ID, and model parameters [frontend/src-tauri/src/summary/service.rs:59-72]().

If a user requests a new language for the same transcript/template, `extract_cached_english_markdown` retrieves the English version from the `result` JSON blob and skips the expensive Pass 1 generation [frontend/src-tauri/src/summary/service.rs:156-190]().

### Backup/Restore Mechanism
If a previous result exists, it is saved to `result_backup`. If generation fails or is cancelled, the system restores the result using the backup to ensure the UI doesn't show a blank state [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:175-185]().

Sources: [frontend/src-tauri/src/summary/service.rs:58-190](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:170-193]()

---

## Step 7 — Frontend Display in BlockNote

Summaries are rendered using the **BlockNote** editor in the `SummaryPanel`.

1. **Title Sync**: The LLM often suggests a meeting title. `extract_meeting_name_from_markdown` pulls this from the first H1 tag [frontend/src-tauri/src/summary/service.rs:33-42](), which then updates the meeting record via `MeetingsRepository::update_meeting_title`.
2. **Editor Initialization**: The `BlockNoteSummaryView` receives the Markdown or JSON result and converts it into blocks for interactive editing [frontend/src/components/MeetingDetails/SummaryPanel.tsx:5-6]().

Sources: [frontend/src-tauri/src/summary/service.rs:33-54](), [frontend/src/components/MeetingDetails/SummaryPanel.tsx:65-100]()

---

# Page: Built-in AI and llama-helper Sidecar

# Built-in AI and llama-helper Sidecar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/demo_small.gif](docs/demo_small.gif)
- [frontend/.env.example](frontend/.env.example)
- [frontend/.gitignore](frontend/.gitignore)
- [frontend/build-gpu.sh](frontend/build-gpu.sh)
- [frontend/dev-gpu.sh](frontend/dev-gpu.sh)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/scripts/tauri-auto.js](frontend/scripts/tauri-auto.js)
- [frontend/src-tauri/src/database/commands.rs](frontend/src-tauri/src/database/commands.rs)
- [frontend/src-tauri/src/onboarding.rs](frontend/src-tauri/src/onboarding.rs)
- [frontend/src-tauri/src/summary/summary_engine/client.rs](frontend/src-tauri/src/summary/summary_engine/client.rs)
- [frontend/src-tauri/src/summary/summary_engine/commands.rs](frontend/src-tauri/src/summary/summary_engine/commands.rs)
- [frontend/src-tauri/src/summary/summary_engine/mod.rs](frontend/src-tauri/src/summary/summary_engine/mod.rs)
- [frontend/src-tauri/src/summary/summary_engine/model_manager.rs](frontend/src-tauri/src/summary/summary_engine/model_manager.rs)
- [frontend/src-tauri/src/summary/summary_engine/sidecar.rs](frontend/src-tauri/src/summary/summary_engine/sidecar.rs)
- [frontend/src/components/BuiltInModelManager.tsx](frontend/src/components/BuiltInModelManager.tsx)
- [frontend/src/components/Sidebar/SidebarProvider.tsx](frontend/src/components/Sidebar/SidebarProvider.tsx)
- [frontend/src/lib/builtin-ai.ts](frontend/src/lib/builtin-ai.ts)
- [llama-helper/Cargo.toml](llama-helper/Cargo.toml)
- [llama-helper/src/main.rs](llama-helper/src/main.rs)

</details>



This page documents the `builtin-ai` LLM backend used by Meetily: the `llama-helper` child process, the Rust-side `SidecarManager` that manages it, the `ModelManager` for model lifecycle, and the Tauri command surface. It covers the JSON wire protocol, GPU layer calculation, and the background management of the sidecar process.

For the end-to-end summary generation flow, see [Summary Generation Flow](). For external LLM providers, see [LLM Provider Integrations]().

---

## Overview

When the user selects `builtin-ai` (Local LLM), the Rust backend spawns `llama-helper` — a separate binary built with `llama-cpp-2`. This sidecar owns the loaded GGUF model and communicates with the parent process (`src-tauri`) via a JSON-over-stdin/stdout protocol managed by `SidecarManager`.

**Module layout** under `frontend/src-tauri/src/summary/summary_engine/`:

| File | Role |
|---|---|
| `mod.rs` | Module root, re-exports [frontend/src-tauri/src/summary/summary_engine/mod.rs:1-28]() |
| `models.rs` | Static `ModelDef` definitions and prompt templates [frontend/src-tauri/src/summary/summary_engine/models.rs:1-255]() |
| `model_manager.rs` | `ModelManager` — downloads and status tracking [frontend/src-tauri/src/summary/summary_engine/model_manager.rs:1-200]() |
| `sidecar.rs` | `SidecarManager` — process lifecycle and health monitoring [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:1-200]() |
| `client.rs` | High-level `generate_with_builtin` API and protocol types [frontend/src-tauri/src/summary/summary_engine/client.rs:1-237]() |
| `commands.rs` | Tauri command handlers and model recommendations [frontend/src-tauri/src/summary/summary_engine/commands.rs:1-204]() |

Sources: [frontend/src-tauri/src/summary/summary_engine/mod.rs:1-28]()

---

## System Architecture

**Diagram: Built-in AI Component Map**

```mermaid
graph TD
    subgraph "Tauri Frontend (React)"
        UI["BuiltInModelManager.tsx"]
    end

    subgraph "src-tauri Rust Backend"
        CMD["commands.rs\nbuiltin_ai_* commands"]
        MGR_STATE["ModelManagerState\nArc<Mutex<Option<Arc<ModelManager>>>>"]
        CLIENT["client.rs\ngenerate_with_builtin()"]
        SIDECAR_MGR["sidecar.rs\nSidecarManager"]
        MODEL_MGR["model_manager.rs\nModelManager"]
    end

    subgraph "llama-helper Process"
        MAIN["llama-helper/src/main.rs\nLlamaModel + Main Loop"]
        PROTO["JSON Protocol\nRequest::Generate / Response::Response"]
    end

    subgraph "Storage"
        GGUF["app_data_dir/models/summary/*.gguf"]
    end

    UI -->|"invoke()"| CMD
    CMD --> MGR_STATE
    CMD --> CLIENT
    CLIENT --> SIDECAR_MGR
    SIDECAR_MGR -->|"stdin/stdout"| PROTO
    PROTO --> MAIN
    MAIN --> GGUF
    MGR_STATE --> MODEL_MGR
    MODEL_MGR --> GGUF
```

Sources: [frontend/src-tauri/src/summary/summary_engine/commands.rs:49-64](), [frontend/src-tauri/src/summary/summary_engine/client.rs:161-172](), [llama-helper/src/main.rs:1-42]()

---

## llama-helper Sidecar

`llama-helper` is a standalone Rust binary that processes inference requests. It is designed to be ephemeral and managed by the parent application.

### JSON Protocol

Communication is newline-delimited JSON over pipes.

**Request Variants** ([llama-helper/src/main.rs:22-42]()):
- `Generate`: Includes `prompt`, `max_tokens`, `model_path`, and sampling parameters (`temperature`, `top_k`, `top_p`, etc.).
- `Ping`: Health check.
- `Shutdown`: Graceful exit signal.

**Response Variants** ([llama-helper/src/main.rs:44-51]()):
- `Response`: Returns generated `text` or an `error` string.
- `Pong`: Health check response.
- `Goodbye`: Acknowledgment of shutdown.
- `Error`: Critical process error message.

Sources: [llama-helper/src/main.rs:22-51](), [frontend/src-tauri/src/summary/summary_engine/client.rs:23-48]()

### GPU Layer Calculation

`llama-helper` attempts to maximize GPU utilization based on detected VRAM.

1. **VRAM Detection**: Uses `sysctl hw.memsize` (Metal/macOS) [llama-helper/src/main.rs:156-173]() or `nvidia-smi` (CUDA/Linux/Windows) [llama-helper/src/main.rs:175-189]().
2. **Layer Calculation**: `calculate_gpu_layers` [llama-helper/src/main.rs:192-237]() estimates the KV cache size based on context length and model size, applying a 500MB safety buffer for the OS.

Sources: [llama-helper/src/main.rs:131-237]()

---

## SidecarManager Lifecycle

The `SidecarManager` ([frontend/src-tauri/src/summary/summary_engine/sidecar.rs:25-55]()) handles the spawning and health of the helper process.

### Spawning and Health Checks
- **Binary Resolution**: `resolve_helper_binary` [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:108-176]() looks for triple-suffixed binaries (e.g., `llama-helper-aarch64-apple-darwin`) next to the executable or in bundled resources.
- **Health Loop**: A background task periodically sends `Ping` requests. If a ping fails or the process exits unexpectedly, `is_healthy` is set to `false` [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:98]().

### Idle Timeout and Draining
- **Idle Shutdown**: If no activity is detected for `idle_timeout_secs` (default 300s), the manager shuts down the process to free VRAM [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:82-90]().
- **Graceful Drain**: `active_request_count` (tracked via `RequestGuard` [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:59-74]()) prevents the manager from killing the process while a generation is in progress.

Sources: [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:25-105]()

---

## Model Management

The `ModelManager` handles GGUF file downloads and filesystem validation.

### Built-in Models

| Model Name | GGUF File | Recommended RAM |
|---|---|---|
| `gemma3:1b` | `gemma-3-1b-it-Q8_0.gguf` | 4 GB |
| `gemma3:4b` | `gemma-3-4b-it-Q4_K_M.gguf` | 8 GB |

Sources: [frontend/src-tauri/src/summary/summary_engine/models.rs:66-104]()

### Model Selection Logic
Meetily automatically recommends a model based on system RAM during initialization or onboarding:
- `qwen3.5:4b` is recommended for systems with $\ge$ 14GB RAM [frontend/src-tauri/src/summary/summary_engine/commands.rs:11-29]().
- Otherwise, `qwen3.5:2b` is suggested [frontend/src-tauri/src/summary/summary_engine/commands.rs:27]().

### Download Protocol
The frontend component `BuiltInModelManager.tsx` listens for the `builtin-ai-download-progress` event [frontend/src/components/BuiltInModelManager.tsx:81-189](), which provides:
- `progress`: Percentage (0-100).
- `downloaded_mb` / `total_mb`: Data volume.
- `speed_mbps`: Real-time transfer rate.
- `status`: `downloading`, `completed`, `cancelled`, or `error`.

Sources: [frontend/src/components/BuiltInModelManager.tsx:81-189](), [frontend/src-tauri/src/summary/summary_engine/commands.rs:158-170]()

---

## Summary Generation Flow (Built-in)

**Diagram: Local Generation Sequence**

```mermaid
sequenceDiagram
    participant FE as React Frontend
    participant RS as src-tauri (Rust)
    participant SM as SidecarManager
    participant LH as llama-helper

    FE->>RS: invoke("api_process_transcript")
    RS->>RS: generate_with_builtin()
    RS->>SM: ensure_running(model_path)
    alt Sidecar Not Running
        SM->>LH: spawn(llama-helper)
        LH-->>SM: Stdout Ready
    end
    RS->>SM: send_request(Request::Generate)
    SM->>LH: Stdin: {"type":"generate", ...}
    LH->>LH: Inference (llama.cpp)
    LH->>SM: Stdout: {"type":"response", "text":"..."}
    SM-->>RS: Result<String>
    RS-->>FE: Summary Content
```

Sources: [frontend/src-tauri/src/summary/summary_engine/client.rs:133-237](), [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:172-180]()

---

# Page: LLM Provider Integrations

# LLM Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql](frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql)
- [frontend/src-tauri/src/anthropic/anthropic.rs](frontend/src-tauri/src/anthropic/anthropic.rs)
- [frontend/src-tauri/src/anthropic/mod.rs](frontend/src-tauri/src/anthropic/mod.rs)
- [frontend/src-tauri/src/api/api.rs](frontend/src-tauri/src/api/api.rs)
- [frontend/src-tauri/src/database/models.rs](frontend/src-tauri/src/database/models.rs)
- [frontend/src-tauri/src/database/repositories/setting.rs](frontend/src-tauri/src/database/repositories/setting.rs)
- [frontend/src-tauri/src/database/repositories/summary.rs](frontend/src-tauri/src/database/repositories/summary.rs)
- [frontend/src-tauri/src/groq/groq.rs](frontend/src-tauri/src/groq/groq.rs)
- [frontend/src-tauri/src/groq/mod.rs](frontend/src-tauri/src/groq/mod.rs)
- [frontend/src-tauri/src/ollama/metadata.rs](frontend/src-tauri/src/ollama/metadata.rs)
- [frontend/src-tauri/src/ollama/mod.rs](frontend/src-tauri/src/ollama/mod.rs)
- [frontend/src-tauri/src/ollama/ollama.rs](frontend/src-tauri/src/ollama/ollama.rs)
- [frontend/src-tauri/src/openai/mod.rs](frontend/src-tauri/src/openai/mod.rs)
- [frontend/src-tauri/src/openai/openai.rs](frontend/src-tauri/src/openai/openai.rs)
- [frontend/src-tauri/src/summary/llm_client.rs](frontend/src-tauri/src/summary/llm_client.rs)
- [frontend/src-tauri/src/summary/template_commands.rs](frontend/src-tauri/src/summary/template_commands.rs)
- [frontend/src/app/meeting-details/page-content.tsx](frontend/src/app/meeting-details/page-content.tsx)
- [frontend/src/app/meeting-details/page.tsx](frontend/src/app/meeting-details/page.tsx)
- [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx](frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx)
- [frontend/src/components/ModelSettingsModal.tsx](frontend/src/components/ModelSettingsModal.tsx)
- [frontend/src/components/SummaryModelSettings.tsx](frontend/src/components/SummaryModelSettings.tsx)
- [frontend/src/components/ui/command.tsx](frontend/src/components/ui/command.tsx)
- [frontend/src/components/ui/popover.tsx](frontend/src/components/ui/popover.tsx)

</details>



This page documents the external LLM provider integrations in Meetily's Tauri backend, including the Custom OpenAI-compatible endpoint option. It covers how each provider is configured via `ModelConfig`, how API keys are stored and retrieved, how the summary processor selects the correct client at runtime, and the request/response structures used for each provider.

For the built-in AI sidecar (`builtin-ai`), which uses a local `llama-helper` process rather than an HTTP API, see [Built-in AI and llama-helper Sidecar](5.2). For the end-to-end summary generation flow that invokes these providers, see [Summary Generation Flow](5.1).

---

## Provider Overview

Meetily supports seven provider identifiers. The string value stored in the database `settings.provider` column maps to the `LLMProvider` enum variant used at runtime.

| Provider ID (DB string) | `LLMProvider` variant | API endpoint | Auth mechanism |
|---|---|---|---|
| `ollama` | `LLMProvider::Ollama` | `{ollamaEndpoint}/v1/chat/completions` | None (optional key) |
| `openai` | `LLMProvider::OpenAI` | `https://api.openai.com/v1/chat/completions` | Bearer token |
| `claude` | `LLMProvider::Claude` | `https://api.anthropic.com/v1/messages` | `x-api-key` header |
| `groq` | `LLMProvider::Groq` | `https://api.groq.com/openai/v1/chat/completions` | Bearer token |
| `openrouter` | `LLMProvider::OpenRouter` | `https://openrouter.ai/api/v1/chat/completions` | Bearer token |
| `custom-openai` | `LLMProvider::CustomOpenAI` | `{customOpenAIEndpoint}/chat/completions` | Optional Bearer token |
| `builtin-ai` | `LLMProvider::BuiltInAI` | Local sidecar (no HTTP) | None |

Sources: [frontend/src-tauri/src/summary/llm_client.rs:68-92](), [frontend/src-tauri/src/summary/llm_client.rs:151-201]()

---

## The `LLMProvider` Enum

`LLMProvider` is defined in `frontend/src-tauri/src/summary/llm_client.rs` and is the central discriminant used to branch all provider-specific behavior inside the HTTP client.

```rust
pub enum LLMProvider {
    OpenAI,
    Claude,
    Groq,
    Ollama,
    OpenRouter,
    BuiltInAI,
    CustomOpenAI,
}
```

The `from_str` method accepts the raw database string and handles aliases:
- `"builtin-ai"`, `"local-llama"`, and `"localllama"` all map to `LLMProvider::BuiltInAI` [frontend/src-tauri/src/summary/llm_client.rs:87]().

Sources: [frontend/src-tauri/src/summary/llm_client.rs:68-92]()

---

## Configuration Model

### Rust Side: `CustomOpenAIConfig`

For the `custom-openai` provider, configuration is stored as a JSON blob in the `settings.customOpenAIConfig` column. The struct is defined in `frontend/src-tauri/src/summary/mod.rs` and includes parameters for fine-tuning the request:

```rust
pub struct CustomOpenAIConfig {
    pub endpoint: String,
    pub api_key: Option<String>,
    pub model: String,
    pub max_tokens: Option<u32>,
    pub temperature: Option<f32>,
    pub top_p: Option<f32>,
}
```

Sources: [frontend/src-tauri/src/database/models.rs:95-99](), [frontend/src-tauri/src/summary/llm_client.rs:19-28]()

### TypeScript Side: `ModelConfig`

The frontend `ModelConfig` interface in `frontend/src/components/ModelSettingsModal.tsx` mirrors the backend and includes the Custom OpenAI fields:

```typescript
export interface ModelConfig {
  provider: 'ollama' | 'groq' | 'claude' | 'openai' | 'openrouter' | 'builtin-ai' | 'custom-openai';
  model: string;
  whisperModel: string;
  apiKey?: string | null;
  ollamaEndpoint?: string | null;
  customOpenAIEndpoint?: string | null;
  customOpenAIModel?: string | null;
  customOpenAIApiKey?: string | null;
  maxTokens?: number | null;
  temperature?: number | null;
  topP?: number | null;
}
```

Sources: [frontend/src/components/ModelSettingsModal.tsx:33-46]()

---

## API Key and Config Storage

API keys are stored in named columns on the single `settings` row in SQLite. The `SettingsRepository` manages these via `save_api_key` and `get_api_key` functions.

| Provider | Column in `settings` table | Repository Logic |
|---|---|---|
| `openai` | `openaiApiKey` | [frontend/src-tauri/src/database/repositories/setting.rs:83]() |
| `claude` | `anthropicApiKey` | [frontend/src-tauri/src/database/repositories/setting.rs:84]() |
| `groq` | `groqApiKey` | [frontend/src-tauri/src/database/repositories/setting.rs:86]() |
| `openrouter` | `openRouterApiKey` | [frontend/src-tauri/src/database/repositories/setting.rs:87]() |
| `ollama` | `ollamaApiKey` | [frontend/src-tauri/src/database/repositories/setting.rs:85]() |
| `custom-openai` | `customOpenAIConfig` (JSON) | [frontend/src-tauri/src/database/repositories/setting.rs:115]() |

Sources: [frontend/src-tauri/src/database/models.rs:70-99](), [frontend/src-tauri/src/database/repositories/setting.rs:70-108]()

---

## Provider Selection at Runtime

The summary processor selects the client based on the `provider` string stored in the `ModelConfig`.

**Natural Language to Code Entity Space: Provider Selection**

```mermaid
flowchart TD
    A["User clicks 'Generate Summary'"] --> B["useSummaryGeneration::handleGenerateSummary"]
    B --> C["api_process_transcript (Tauri Command)"]
    C --> D["LLMProvider::from_str()"]
    D --> E{"Provider Match"}
    
    E -->|"builtin-ai"| F["summary_engine::generate_with_builtin"]
    E -->|"ollama"| G["llm_client::generate_summary (Ollama Endpoint)"]
    E -->|"openai/groq/openrouter"| H["llm_client::generate_summary (OpenAI Standard)"]
    E -->|"claude"| I["llm_client::generate_summary (Anthropic Standard)"]
    E -->|"custom-openai"| J["llm_client::generate_summary (Custom Endpoint)"]

    subgraph "Code Entities"
        F
        G
        H
        I
        J
    end
```

Sources: [frontend/src-tauri/src/summary/llm_client.rs:135-201](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:100-150](), [frontend/src-tauri/src/summary/commands.rs:167-199]()

---

## HTTP Request Construction

The function `generate_summary` in `frontend/src-tauri/src/summary/llm_client.rs` handles all HTTP communication using `reqwest`. It applies a 300-second timeout [frontend/src-tauri/src/summary/llm_client.rs:8]().

**Request format by provider**

```mermaid
flowchart LR
    subgraph "OpenAI-compatible (ChatRequest)"
        OAI["OpenAI / Groq / Ollama / OpenRouter / CustomOpenAI"]
        OAI --> OAIReq["POST {url}\nAuthorization: Bearer {key}\nContent-Type: application/json\n\nmodel, messages[system+user]\noptional: max_tokens, temperature, top_p"]
        OAIReq --> OAIResp["ChatResponse\n.choices[0].message.content"]
    end

    subgraph "Claude-specific (ClaudeRequest)"
        CLA["Claude"]
        CLA --> CLAReq["POST https://api.anthropic.com/v1/messages\nx-api-key: {key}\nanthropic-version: 2023-06-01\n\nmodel, system, messages[user]\nmax_tokens: 2048"]
        CLAReq --> CLAResp["ClaudeChatResponse\n.content[0].text"]
    end
```

Sources: [frontend/src-tauri/src/summary/llm_client.rs:151-211](), [frontend/src-tauri/src/summary/llm_client.rs:244-253](), [frontend/src-tauri/src/summary/llm_client.rs:301-315]()

---

## Per-Provider Details

### Ollama

- **Endpoint**: Defaults to `http://localhost:11434/v1/chat/completions` [frontend/src-tauri/src/summary/llm_client.rs:169](). Overridden by `ollamaEndpoint` in settings.
- **Model listing**: The `get_ollama_models` Tauri command in `frontend/src-tauri/src/ollama/ollama.rs` fetches locally available models via HTTP with a fallback to the CLI `ollama list` command [frontend/src-tauri/src/ollama/ollama.rs:97-129]().
- **Validation**: Endpoint URLs must start with `http://` or `https://` [frontend/src-tauri/src/ollama/ollama.rs:87-91]().

Sources: [frontend/src-tauri/src/summary/llm_client.rs:164-172](), [frontend/src-tauri/src/ollama/ollama.rs:97-129]()

### OpenAI & Groq & OpenRouter

- **Request format**: Standard chat completions using `ChatRequest` [frontend/src-tauri/src/summary/llm_client.rs:152]().
- **Fallback models**: The frontend provides hardcoded lists for OpenAI (e.g., `gpt-4o`, `gpt-4o-mini`) and Groq (e.g., `llama-3.3-70b-versatile`) for cases where API fetch fails [frontend/src/components/ModelSettingsModal.tsx:78-102]().

Sources: [frontend/src-tauri/src/summary/llm_client.rs:152-163](), [frontend/src/components/ModelSettingsModal.tsx:78-102]()

### Anthropic (Claude)

- **Request format**: Uses `ClaudeRequest` struct with `system` instructions as a top-level field [frontend/src-tauri/src/summary/llm_client.rs:48-53]().
- **Headers**: Requires `x-api-key` and `anthropic-version` [frontend/src-tauri/src/summary/llm_client.rs:183-195]().

Sources: [frontend/src-tauri/src/summary/llm_client.rs:181-196](), [frontend/src/components/ModelSettingsModal.tsx:90-95]()

### Custom OpenAI-Compatible Endpoint

- **Configuration**: Managed via `SettingsRepository::save_custom_openai_config` which serializes the config to JSON [frontend/src-tauri/src/database/repositories/setting.rs:260-275]().
- **Parameters**: Supports optional `maxTokens`, `temperature`, and `topP` parameters which are forwarded in the `ChatRequest` [frontend/src-tauri/src/summary/llm_client.rs:105-107]().

Sources: [frontend/src-tauri/src/database/repositories/setting.rs:260-275](), [frontend/src-tauri/src/summary/llm_client.rs:173-180]()

---

## Frontend Configuration Sync

The `ModelSettingsModal` handles user input and persists settings via the `api_save_model_config` Tauri command. It emits a `model-config-updated` event to ensure all UI components stay in sync.

**Natural Language to Code Entity Space: Configuration Flow**

```mermaid
flowchart TD
    UI["ModelSettingsModal UI"] --> SAVE["handleSaveModelConfig"]
    SAVE --> CMD["api_save_model_config (Tauri Command)"]
    CMD --> REPO["SettingsRepository::save_model_config"]
    REPO --> DB["SQLite 'settings' table"]
    
    SAVE --> EVENT["emit('model-config-updated')"]
    EVENT --> LISTENER["SummaryModelSettings Listener"]
    LISTENER --> SYNC["Update Local React State"]

    subgraph "Code Entities"
        SAVE
        CMD
        REPO
        EVENT
        LISTENER
    end
```

Sources: [frontend/src/components/ModelSettingsModal.tsx:112-118](), [frontend/src/components/SummaryModelSettings.tsx:102-123](), [frontend/src/components/SummaryModelSettings.tsx:81-99](), [frontend/src-tauri/src/api/api.rs:91-111]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/migrations/20250916100000_initial_schema.sql](frontend/src-tauri/migrations/20250916100000_initial_schema.sql)
- [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql](frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql)
- [frontend/src-tauri/src/api/api.rs](frontend/src-tauri/src/api/api.rs)
- [frontend/src-tauri/src/database/manager.rs](frontend/src-tauri/src/database/manager.rs)
- [frontend/src-tauri/src/database/mod.rs](frontend/src-tauri/src/database/mod.rs)
- [frontend/src-tauri/src/database/models.rs](frontend/src-tauri/src/database/models.rs)
- [frontend/src-tauri/src/database/repositories/mod.rs](frontend/src-tauri/src/database/repositories/mod.rs)
- [frontend/src-tauri/src/database/repositories/setting.rs](frontend/src-tauri/src/database/repositories/setting.rs)
- [frontend/src-tauri/src/database/setup.rs](frontend/src-tauri/src/database/setup.rs)
- [frontend/src-tauri/src/summary/llm_client.rs](frontend/src-tauri/src/summary/llm_client.rs)
- [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx](frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx)
- [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx](frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx)
- [frontend/src/components/SummaryModelSettings.tsx](frontend/src/components/SummaryModelSettings.tsx)

</details>



This page covers all persistent and semi-persistent storage used by the Meetily Tauri desktop application: the primary SQLite database, the browser-side IndexedDB store used for crash recovery, and the Tauri plugin key-value store used for preferences and onboarding status. It describes the `DatabaseManager`, the full schema, the migration strategy, and the repository layer that abstracts SQL queries from the rest of the application.

For how the summary generation system reads and writes to the database, see the AI Summary System [AI Summary System](#5). For how audio transcript segments are written during a live recording, see the Audio Recording System [Audio Recording System](#3).

---

## Storage Mechanisms Overview

Meetily uses three distinct storage mechanisms, each serving a different purpose:

**Storage Mechanisms by Role**

```mermaid
graph TD
  subgraph "Rust / Tauri Backend [src-tauri/src/database]"
    SQLite["meeting_minutes.sqlite\n(sqlx::SqlitePool)"]
    WAL["*.sqlite-wal / *.sqlite-shm\n(WAL journal files)"]
    SQLite --- WAL
  end

  subgraph "Frontend (WebView) [frontend/src]"
    IndexedDB["IndexedDB\n(browser-native)"]
    TauriStore["store.json\n(tauri-plugin-store)"]
  end

  subgraph "Consumers"
    MeetingsRepo["MeetingsRepository"]
    TranscriptsRepo["TranscriptsRepository"]
    SummaryRepo["SummaryProcessesRepository"]
    SettingsRepo["SettingsRepository"]
    OnboardingCtx["OnboardingProvider"]
    RecoveryComp["TranscriptRecovery component"]
  end

  MeetingsRepo --> SQLite
  TranscriptsRepo --> SQLite
  SummaryRepo --> SQLite
  SettingsRepo --> SQLite
  OnboardingCtx --> TauriStore
  RecoveryComp --> IndexedDB
```

Sources: [frontend/src-tauri/src/database/manager.rs:7-9](), [frontend/src-tauri/src/database/mod.rs:1-6]()

| Storage | Technology | Location | Contents |
|---|---|---|---|
| Primary database | SQLite via `sqlx` | `<AppDataDir>/meeting_minutes.sqlite` | Meetings, transcripts, summaries, settings, licensing |
| Legacy database | SQLite (old format) | `<AppDataDir>/meeting_minutes.db` | Auto-migrated from Python backend on first run |
| Browser recovery store | IndexedDB | WebView process | In-progress transcript metadata for crash recovery |
| Preferences store | `tauri-plugin-store` | `store.json` | Auth tokens, onboarding status |

---

## SQLite Database

### DatabaseManager

`DatabaseManager` in [frontend/src-tauri/src/database/manager.rs]() is the central struct that owns the `sqlx::SqlitePool` and coordinates all database lifecycle operations. It is held in `AppState` and injected into every Tauri command via `tauri::State<'_, AppState>`.

**DatabaseManager Lifecycle**

```mermaid
flowchart TD
  AppStart["app startup\ninitialize_database_on_startup()"]
  FirstLaunch{"is_first_launch()\nmeeting_minutes.sqlite\nexists?"}
  EmitEvent["emit 'first-launch-detected'\n→ LegacyDatabaseImport modal"]
  NormalInit["DatabaseManager::\nnew_from_app_handle()"]
  LegacyExists{"meeting_minutes.db\nexists?"}
  CopyLegacy["fs::copy .db → .sqlite\nrun migrations"]
  CreateFresh["Sqlite::create_database()\nrun migrations"]
  WALCheck{"WAL error\non open?"}
  DeleteWAL["remove .sqlite-wal\nremove .sqlite-shm"]
  RetryOpen["retry SqlitePool::connect()"]
  Ready["AppState { db_manager }\npool ready for queries"]
  Shutdown["cleanup()\nPRAGMA wal_checkpoint(TRUNCATE)\npool.close()"]

  AppStart --> FirstLaunch
  FirstLaunch -- "yes (missing)" --> EmitEvent
  FirstLaunch -- "no (exists)" --> NormalInit
  NormalInit --> LegacyExists
  LegacyExists -- "yes" --> CopyLegacy
  LegacyExists -- "no" --> CreateFresh
  CopyLegacy --> WALCheck
  CreateFresh --> WALCheck
  WALCheck -- "yes" --> DeleteWAL --> RetryOpen --> Ready
  WALCheck -- "no" --> Ready
  Ready --> Shutdown
```

Sources: [frontend/src-tauri/src/database/manager.rs:12-118](), [frontend/src-tauri/src/database/setup.rs:9-38]()

Key methods on `DatabaseManager`:

| Method | Description |
|---|---|
| `new(tauri_db_path, backend_db_path)` | Opens or creates the `.sqlite` file; runs `sqlx::migrate!` [frontend/src-tauri/src/database/manager.rs:12-38]() |
| `new_from_app_handle(app_handle)` | Resolves `AppDataDir`, then calls `new()` with WAL recovery on error [frontend/src-tauri/src/database/manager.rs:44-118]() |
| `is_first_launch(app_handle)` | Returns `true` if `meeting_minutes.sqlite` does not exist [frontend/src-tauri/src/database/manager.rs:121-130]() |
| `import_legacy_database(app_handle, path)` | Copies external `.db` to `AppDataDir/meeting_minutes.db`, then calls `new_from_app_handle()` [frontend/src-tauri/src/database/manager.rs:133-158]() |
| `pool()` | Returns `&SqlitePool` for use by repositories [frontend/src-tauri/src/database/manager.rs:160-162]() |
| `with_transaction(f)` | Wraps an async closure in a `BEGIN`/`COMMIT`/`ROLLBACK` transaction [frontend/src-tauri/src/database/manager.rs:164-182]() |

---

### Schema and Models

All Rust-side table representations live in [frontend/src-tauri/src/database/models.rs](). Each struct derives `sqlx::FromRow`, `Serialize`, and `Deserialize`.

**Entity-Relationship Diagram**

```mermaid
erDiagram
  meetings {
    TEXT id PK
    TEXT title
    TEXT created_at
    TEXT updated_at
    TEXT folder_path
  }
  transcripts {
    TEXT id PK
    TEXT meeting_id FK
    TEXT transcript
    TEXT timestamp
    TEXT summary
    TEXT action_items
    TEXT key_points
    REAL audio_start_time
    REAL audio_end_time
    REAL duration
  }
  summary_processes {
    TEXT meeting_id PK_FK
    TEXT status
    TEXT created_at
    TEXT updated_at
    TEXT error
    TEXT result
    TEXT start_time
    TEXT end_time
    INTEGER chunk_count
    REAL processing_time
    TEXT metadata
    TEXT result_backup
    TEXT result_backup_timestamp
  }
  transcript_chunks {
    TEXT meeting_id FK
    TEXT meeting_name
    TEXT transcript_text
    TEXT model
    TEXT model_name
    INTEGER chunk_size
    INTEGER overlap
    TEXT created_at
  }
  settings {
    TEXT id PK
    TEXT provider
    TEXT model
    TEXT whisperModel
    TEXT groqApiKey
    TEXT openaiApiKey
    TEXT anthropicApiKey
    TEXT ollamaApiKey
    TEXT openRouterApiKey
    TEXT ollamaEndpoint
    TEXT customOpenAIConfig
  }
  transcript_settings {
    TEXT id PK
    TEXT provider
    TEXT model
    TEXT whisperApiKey
    TEXT deepgramApiKey
    TEXT elevenLabsApiKey
    TEXT groqApiKey
    TEXT openaiApiKey
  }

  meetings ||--o{ transcripts : "meeting_id"
  meetings ||--o| summary_processes : "meeting_id"
  meetings ||--o{ transcript_chunks : "meeting_id"
```

Sources: [frontend/src-tauri/src/database/models.rs:5-130](), [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql:5-15]()

**Rust model structs by table:**

| Table | Rust struct | Notable fields |
|---|---|---|
| `meetings` | `MeetingModel` | `folder_path: Option<String>` — path to recording directory [frontend/src-tauri/src/database/models.rs:11]() |
| `transcripts` | `Transcript` | Stores raw text and recording-relative timestamps [frontend/src-tauri/src/database/models.rs:26-38]() |
| `summary_processes` | `SummaryProcess` | `status` (`PENDING`/`COMPLETED`/`FAILED`/`CANCELLED`); `result_backup` for regeneration [frontend/src-tauri/src/database/models.rs:41-55]() |
| `settings` | `Setting` | Global LLM provider config; `customOpenAIConfig` holds JSON endpoint details [frontend/src-tauri/src/database/models.rs:70-99]() |
| `transcript_settings` | `TranscriptSetting` | Provider-specific API keys for transcription services [frontend/src-tauri/src/database/models.rs:111-130]() |

---

### Migrations

All schema migrations are SQL files under `frontend/src-tauri/migrations/`. They are applied automatically at startup via `sqlx::migrate!("./migrations")` inside `DatabaseManager::new()` [frontend/src-tauri/src/database/manager.rs:35]().

| Migration file | Effect |
|---|---|
| `20250916100000_initial_schema.sql` | Creates the base tables for meetings, transcripts, and settings. |
| `20250920155811_add_openrouter_api_key.sql` | Migrates the `settings` table to include `openRouterApiKey` [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql:5-15]() |

---

## Repository Pattern and Tauri Commands

All SQL queries are issued through repository structs in `frontend/src-tauri/src/database/repositories/`. These are unit structs with `async` methods that accept a `&SqlitePool`.

**Repository to Table Mapping**

```mermaid
graph LR
  subgraph "Repositories [src-tauri/src/database/repositories]"
    MR["MeetingsRepository"]
    TR["TranscriptsRepository"]
    SR["SummaryProcessesRepository"]
    SET["SettingsRepository"]
  end

  subgraph "Tables"
    MT["meetings"]
    TT["transcripts"]
    SPT["summary_processes"]
    ST["settings"]
    TST["transcript_settings"]
  end

  MR --> MT
  TR --> TT
  SR --> SPT
  SET --> ST
  SET --> TST
```

Sources: [frontend/src-tauri/src/database/repositories/setting.rs:25](), [frontend/src-tauri/src/database/repositories/mod.rs:1-6]()

### Database Commands Surface

The Tauri API in `api.rs` and `setting.rs` exposes CRUD operations to the frontend.

| Repository Method | Tauri Command (Partial) | Description |
|---|---|---|
| `SettingsRepository::get_model_config` | `api_get_model_config` | Retrieves current LLM provider and model [frontend/src-tauri/src/database/repositories/setting.rs:32-39]() |
| `SettingsRepository::save_api_key` | `api_save_api_key` | Persists provider API keys to `settings` table [frontend/src-tauri/src/database/repositories/setting.rs:70-108]() |
| `SettingsRepository::save_transcript_config` | `api_save_transcript_config` | Persists STT engine settings [frontend/src-tauri/src/database/repositories/setting.rs:153-173]() |

---

## First-Launch and Legacy Migration Flow

On first launch, Meetily detects the absence of a primary database and triggers the `LegacyDatabaseImport` wizard [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:17-126]().

**First-Launch Import Flow**

```mermaid
sequenceDiagram
  participant App as "app startup\nsetup.rs"
  participant FE as "React\nLegacyDatabaseImport"
  participant HBD as "HomebrewDatabaseDetector"
  participant Cmd as "database/commands.rs"
  participant DM as "DatabaseManager"

  App->>App: "is_first_launch()"
  App-->>FE: "emit 'first-launch-detected'"
  FE->>HBD: "mount"
  HBD->>Cmd: "check_homebrew_database(path)"
  alt "Homebrew DB found"
    HBD->>Cmd: "import_and_initialize_database(path)"
    Cmd->>DM: "import_legacy_database()"
    DM->>DM: "fs::copy .db → .sqlite\nrun migrations"
    Cmd-->>FE: "reload window"
  else "Manual Import"
    FE->>Cmd: "select_legacy_database_path()"
    FE->>Cmd: "import_and_initialize_database(dbPath)"
  end
```

Sources: [frontend/src-tauri/src/database/setup.rs:9-26](), [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:31-75](), [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:22-104]()

Homebrew paths checked by `HomebrewDatabaseDetector` [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:14-17]():
- `/opt/homebrew/var/meetily/meeting_minutes.db` (Apple Silicon)
- `/usr/local/var/meetily/meeting_minutes.db` (Intel Mac)

---

## Browser-Side IndexedDB and Tauri Store

*   **IndexedDB**: Used by the frontend for local transcript recovery if the application crashes during a recording.
*   **Tauri Plugin Store**: Stores lightweight preferences and authentication tokens in `store.json` [frontend/src-tauri/src/api/api.rs:208-230]().

For details, see [Database Manager and Setup](#6.1), [Database Schema and Migrations](#6.2), and [Repositories and Tauri API Commands](#6.3).

---

# Page: Database Manager and Setup

# Database Manager and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/migrations/20250916100000_initial_schema.sql](frontend/src-tauri/migrations/20250916100000_initial_schema.sql)
- [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql](frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql)
- [frontend/src-tauri/src/database/commands.rs](frontend/src-tauri/src/database/commands.rs)
- [frontend/src-tauri/src/database/manager.rs](frontend/src-tauri/src/database/manager.rs)
- [frontend/src-tauri/src/database/mod.rs](frontend/src-tauri/src/database/mod.rs)
- [frontend/src-tauri/src/database/repositories/mod.rs](frontend/src-tauri/src/database/repositories/mod.rs)
- [frontend/src-tauri/src/database/setup.rs](frontend/src-tauri/src/database/setup.rs)
- [frontend/src-tauri/src/onboarding.rs](frontend/src-tauri/src/onboarding.rs)
- [frontend/src-tauri/src/summary/summary_engine/commands.rs](frontend/src-tauri/src/summary/summary_engine/commands.rs)
- [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx](frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx)
- [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx](frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx)

</details>



This page covers the `DatabaseManager` struct, the startup initialization sequence, WAL checkpoint recovery, and the legacy database migration wizard. It focuses specifically on how the database is created, opened, recovered, and migrated during application startup.

For the full SQLite schema and migration files, see [Database Schema and Migrations](#6.2). For the repository pattern and Tauri API commands that read/write data at runtime, see [Repositories and Tauri API Commands](#6.3).

---

## Module Structure

The database subsystem is organized under `frontend/src-tauri/src/database/` with five submodules:

| File | Purpose |
|---|---|
| `manager.rs` | `DatabaseManager` struct — pool creation, migration, WAL recovery, cleanup |
| `setup.rs` | App startup entry point — first-launch detection and deferred init |
| `commands.rs` | Tauri commands exposed to the frontend for import wizard operations |
| `models.rs` | Rust structs that map to database rows |
| `repositories/` | Data access layer (covered in page [Repositories and Tauri API Commands](#6.3)) |

Sources: [frontend/src-tauri/src/database/mod.rs:1-6](), [frontend/src-tauri/src/database/repositories/mod.rs:1-6]()

---

## DatabaseManager

`DatabaseManager` is a `Clone`-able wrapper around an `sqlx::SqlitePool`. Every Tauri command that touches the database acquires a pool handle through it.

```rust
#[derive(Clone)]
pub struct DatabaseManager {
    pool: SqlitePool,
}
```
[frontend/src-tauri/src/database/manager.rs:6-9]()

### Construction

Two constructors exist:

| Constructor | When Used |
|---|---|
| `DatabaseManager::new(tauri_db_path, backend_db_path)` | Low-level; accepts explicit file paths [frontend/src-tauri/src/database/manager.rs:12-38]() |
| `DatabaseManager::new_from_app_handle(app_handle)` | High-level; resolves paths from Tauri's `app_data_dir` [frontend/src-tauri/src/database/manager.rs:44-118]() |

`new_from_app_handle` resolves two paths from `AppHandle::path().app_data_dir()`:

- **Primary DB**: `meeting_minutes.sqlite` [frontend/src-tauri/src/database/manager.rs:55-58]()
- **Legacy DB**: `meeting_minutes.db` [frontend/src-tauri/src/database/manager.rs:60-63]()

It then delegates to `new()` with those paths [frontend/src-tauri/src/database/manager.rs:73]().

### What `new()` Does

**Database initialization flow inside `new()`:**

```mermaid
flowchart TD
    A["new(tauri_db_path, backend_db_path)"]
    B{"meeting_minutes.sqlite\nexists?"}
    C{"meeting_minutes.db\nexists?"}
    D["fs::copy .db → .sqlite\n(legacy migration)"]
    E["Sqlite::create_database(tauri_db_path)\n(fresh create)"]
    F["SqlitePool::connect(tauri_db_path)"]
    G["sqlx::migrate!(./migrations).run(&pool)"]
    H["DatabaseManager { pool }"]

    A --> B
    B -->|"yes"| F
    B -->|"no"| C
    C -->|"yes"| D --> F
    C -->|"no"| E --> F
    F --> G --> H
```

Key behaviors:
- If `.sqlite` already exists, it is opened as-is and migrations are run (idempotently) [frontend/src-tauri/src/database/manager.rs:33-35]().
- If only `.db` exists (legacy FastAPI format), it is **copied** to `.sqlite` before opening [frontend/src-tauri/src/database/manager.rs:20-26]().
- If neither exists, a fresh `.sqlite` is created [frontend/src-tauri/src/database/manager.rs:28-30]().
- `sqlx::migrate!("./migrations")` always runs after opening; sqlx tracks applied migrations internally [frontend/src-tauri/src/database/manager.rs:35]().

Sources: [frontend/src-tauri/src/database/manager.rs:12-38]()

### `pool()` and `with_transaction()`

| Method | Description |
|---|---|
| `pool()` | Returns a reference to the `SqlitePool` [frontend/src-tauri/src/database/manager.rs:160-162]() |
| `with_transaction(f)` | Begins a transaction, runs closure `f`, commits or rolls back automatically [frontend/src-tauri/src/database/manager.rs:164-182]() |

---

## WAL Checkpoint Recovery

SQLite's Write-Ahead Logging (WAL) mode keeps a `.sqlite-wal` and `.sqlite-shm` sidecar file. If the app crashes, these files can be left in an inconsistent state and cause `malformed` or `corrupt` errors on the next open.

`new_from_app_handle` wraps `new()` in an error-recovery layer:

**WAL recovery sequence:**

```mermaid
flowchart TD
    A["new_from_app_handle(app_handle)"]
    B["Self::new(tauri_db_path, backend_db_path)"]
    C{"Ok?"}
    D["Return DatabaseManager"]
    E{"error contains\n'malformed' or 'corrupt'?"}
    F["fs::remove_file(.sqlite-wal)"]
    G["fs::remove_file(.sqlite-shm)"]
    H["Retry Self::new(...)"]
    I{"Ok?"}
    J["Return DatabaseManager\n(after WAL recovery)"]
    K["Propagate original error"]
    L["Propagate non-WAL error"]

    A --> B --> C
    C -->|"yes"| D
    C -->|"no"| E
    E -->|"yes"| F --> G --> H --> I
    I -->|"yes"| J
    I -->|"no"| K
    E -->|"no"| L
```

On **clean shutdown**, `cleanup()` forces a `PRAGMA wal_checkpoint(TRUNCATE)` which writes all WAL pages back to the main file and deletes the WAL/SHM files [frontend/src-tauri/src/database/manager.rs:189-207]().

Sources: [frontend/src-tauri/src/database/manager.rs:78-118](), [frontend/src-tauri/src/database/manager.rs:189-207]()

---

## Startup Initialization (`setup.rs`)

`initialize_database_on_startup` is the entry point called from the Tauri app startup sequence. It branches on whether the `.sqlite` file exists yet.

**Startup decision tree:**

```mermaid
flowchart TD
    S["initialize_database_on_startup(app)"]
    FL["DatabaseManager::is_first_launch(app)"]
    B{"first launch?"}
    SPAWN["Spawn async task\n(500ms delay)"]
    EMIT["app_handle.emit\n('first-launch-detected', ())"]
    INIT["DatabaseManager::new_from_app_handle(app)"]
    MANAGE["app.manage(AppState { db_manager })"]
    READY["Database ready for use"]
    UI["Frontend shows\nLegacyDatabaseImport wizard"]

    S --> FL --> B
    B -->|"yes"| SPAWN --> EMIT --> UI
    B -->|"no"| INIT --> MANAGE --> READY
```

The 500 ms delay before emitting `first-launch-detected` ensures the React listener tree in the frontend is fully mounted [frontend/src-tauri/src/database/setup.rs:20-25]().

Sources: [frontend/src-tauri/src/database/setup.rs:1-38](), [frontend/src-tauri/src/database/manager.rs:120-130]()

---

## Tauri Command Surface (`commands.rs`)

These commands are registered with Tauri and callable from the frontend via `invoke()`.

| Command | Signature | Purpose |
|---|---|---|
| `check_first_launch` | `(app) → bool` | Delegates to `DatabaseManager::is_first_launch` [frontend/src-tauri/src/database/commands.rs:17-21]() |
| `select_legacy_database_path` | `(app) → Option<String>` | Opens native file picker filtered to `.db` files [frontend/src-tauri/src/database/commands.rs:25-44]() |
| `detect_legacy_database` | `(selected_path) → Option<String>` | Resolves a `.db` path from a file or directory selection [frontend/src-tauri/src/database/commands.rs:48-83]() |
| `check_default_legacy_database` | `(app) → Option<String>` | Checks `<app_data_dir>/meeting_minutes.db` specifically [frontend/src-tauri/src/database/commands.rs:87-104]() |
| `check_homebrew_database` | `(path) → Option<DatabaseCheckResult>` | Checks a single Homebrew-convention path for a non-empty `.db` file [frontend/src-tauri/src/database/commands.rs:109-142]() |
| `import_and_initialize_database` | `(app, legacy_db_path) → ()` | Calls `DatabaseManager::import_legacy_database`, updates `AppState`, emits `database-initialized` [frontend/src-tauri/src/database/commands.rs:146-173]() |
| `initialize_fresh_database` | `(app) → ()` | Initializes a blank database, sets default model config, emits `database-initialized` [frontend/src-tauri/src/database/commands.rs:177-220]() |

Sources: [frontend/src-tauri/src/database/commands.rs:1-220]()

### `detect_legacy_database` Path Resolution

The command handles three input shapes from the user: pointing at the `.db` file directly, the directory containing it, or a root directory containing a `backend/` folder [frontend/src-tauri/src/database/commands.rs:54-79]().

Sources: [frontend/src-tauri/src/database/commands.rs:47-83]()

---

## Legacy Database Import (`import_legacy_database`)

`DatabaseManager::import_legacy_database` handles the case where the user provides a path to a `.db` file from a previous installation:

1. Copies the provided `.db` file to `<app_data_dir>/meeting_minutes.db` [frontend/src-tauri/src/database/manager.rs:147-154]().
2. Calls `new_from_app_handle`, which detects the `.db` and copies it into `.sqlite` before running migrations [frontend/src-tauri/src/database/manager.rs:157]().

Sources: [frontend/src-tauri/src/database/manager.rs:132-158]()

### `initialize_fresh_database` Default Settings

When starting without importing, `initialize_fresh_database` also writes default model configuration via `SettingsRepository`:

| Setting | Default Value |
|---|---|
| Summary provider | `builtin-ai` [frontend/src-tauri/src/database/commands.rs:199]() |
| Summary model | Recommended for system (e.g., `qwen3.5:2b` or `qwen3.5:4b`) [frontend/src-tauri/src/database/commands.rs:193-194]() |
| Transcription engine | `parakeet` [frontend/src-tauri/src/database/commands.rs:207]() |

Sources: [frontend/src-tauri/src/database/commands.rs:177-219](), [frontend/src-tauri/src/summary/summary_engine/commands.rs:23-29]()

---

## Frontend Import Wizard

### `LegacyDatabaseImport`

Displayed as a modal `Dialog` when the `first-launch-detected` event arrives. It manages an `ImportState` state machine [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:15-18]().

The component renders:
- `HomebrewDatabaseDetector` (auto-detection banner) [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:130-133]()
- A "Browse for Database" button (calls `select_legacy_database_path` then `detect_legacy_database`) [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:141-157]()
- An "Import Database" button (calls `import_and_initialize_database`) [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:187-204]()
- A "Start Fresh" button (calls `initialize_fresh_database`) [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:210-224]()

Sources: [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:1-231]()

### `HomebrewDatabaseDetector`

A sub-component that runs automatically on mount [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:27-29](). It checks two hardcoded Homebrew-convention paths for Apple Silicon and Intel Macs [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:14-17]().

It calls `check_homebrew_database` for each path in sequence [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:36-47](). If a database is found, it renders an informational banner. On confirmation it calls `import_and_initialize_database` and reloads the window [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:56-75]().

Sources: [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:1-151]()

---

## End-to-End First-Launch Flow

**From app open to database ready (first launch):**

```mermaid
sequenceDiagram
    participant Rust as "Rust (setup.rs)"
    participant Tauri as "Tauri Event Bus"
    participant React as "React (OnboardingProvider)"
    participant Wizard as "LegacyDatabaseImport"
    participant HBDetect as "HomebrewDatabaseDetector"
    participant Commands as "Rust (commands.rs)"
    participant Manager as "DatabaseManager"

    Rust->>Rust: "initialize_database_on_startup()"
    Rust->>Rust: "is_first_launch() → true"
    Rust->>Tauri: "emit('first-launch-detected')"
    Tauri->>React: "event received"
    React->>Wizard: "render LegacyDatabaseImport (isOpen=true)"
    Wizard->>HBDetect: "mount → checkHomebrewDatabase()"
    HBDetect->>Commands: "invoke('check_homebrew_database', path)"
    Commands-->>HBDetect: "DatabaseCheckResult or null"
    alt "Homebrew DB found"
        HBDetect->>Commands: "invoke('import_and_initialize_database')"
        Commands->>Manager: "import_legacy_database()"
        Manager->>Manager: "fs::copy .db → app_data_dir"
        Manager->>Manager: "new_from_app_handle() → migrate"
        Commands->>Tauri: "emit('database-initialized')"
    else "No Homebrew DB"
        Note over Wizard: "User browses or starts fresh"
        Wizard->>Commands: "invoke('initialize_fresh_database')"
        Commands->>Manager: "new_from_app_handle() → migrate"
        Commands->>Manager: "SettingsRepository: write default models"
        Commands->>Tauri: "emit('database-initialized')"
    end
    Tauri->>React: "database-initialized → resume app"
```

Sources: [frontend/src-tauri/src/database/setup.rs:1-38](), [frontend/src-tauri/src/database/commands.rs:146-220](), [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:1-231](), [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:1-151]()

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/migrations/20250916100000_initial_schema.sql](frontend/src-tauri/migrations/20250916100000_initial_schema.sql)
- [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql](frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql)
- [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql](frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql)
- [frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql](frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql)
- [frontend/src-tauri/migrations/20251110000000_add_grace_period_to_licensing.sql](frontend/src-tauri/migrations/20251110000000_add_grace_period_to_licensing.sql)
- [frontend/src-tauri/migrations/20251110000001_add_speaker_field.sql](frontend/src-tauri/migrations/20251110000001_add_speaker_field.sql)
- [frontend/src-tauri/migrations/20251223000000_add_meeting_notes.sql](frontend/src-tauri/migrations/20251223000000_add_meeting_notes.sql)
- [frontend/src-tauri/migrations/20251229000000_add_gemini_api_key.sql](frontend/src-tauri/migrations/20251229000000_add_gemini_api_key.sql)
- [frontend/src-tauri/src/database/manager.rs](frontend/src-tauri/src/database/manager.rs)
- [frontend/src-tauri/src/database/mod.rs](frontend/src-tauri/src/database/mod.rs)
- [frontend/src-tauri/src/database/repositories/mod.rs](frontend/src-tauri/src/database/repositories/mod.rs)
- [frontend/src-tauri/src/database/repositories/summary.rs](frontend/src-tauri/src/database/repositories/summary.rs)
- [frontend/src-tauri/src/database/setup.rs](frontend/src-tauri/src/database/setup.rs)
- [frontend/src/app/meeting-details/page-content.tsx](frontend/src/app/meeting-details/page-content.tsx)
- [frontend/src/app/meeting-details/page.tsx](frontend/src/app/meeting-details/page.tsx)
- [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx](frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx)
- [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx](frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx)
- [frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx](frontend/src/components/MeetingDetails/SummaryGeneratorButtonGroup.tsx)
- [frontend/src/components/ModelSettingsModal.tsx](frontend/src/components/ModelSettingsModal.tsx)

</details>



This page documents the SQLite schema used by the primary Tauri desktop application, the SQL migration system that evolves it, and the schema used by the legacy standalone FastAPI backend. It covers table definitions, column-level annotations, and the migration file naming convention.

For how the `DatabaseManager` struct initializes the database, runs migrations, and handles legacy database imports, see [6.1](). For the repository layer that queries these tables at runtime, see [6.3]().

---

## Tauri Application Database

The Tauri backend uses SQLite via `sqlx`. The database file is created in the application data directory on first launch. Schema evolution is handled by sequential `.sql` migration files located in `frontend/src-tauri/migrations/`.

### Entity-Relationship Overview

**Entity-relationship diagram of the Tauri SQLite schema**

```mermaid
erDiagram
    "meetings" {
        TEXT id PK
        TEXT title
        TEXT created_at
        TEXT updated_at
    }
    "transcripts" {
        TEXT id PK
        TEXT meeting_id FK
        TEXT text
        TEXT timestamp
        TEXT speaker
    }
    "summary_processes" {
        TEXT id PK
        TEXT meeting_id FK
        TEXT status
        TEXT result
        TEXT result_backup
        TEXT result_backup_timestamp
        TEXT error
        TEXT created_at
        TEXT updated_at
    }
    "transcript_chunks" {
        TEXT meeting_id PK
        TEXT meeting_name
        TEXT transcript_text
        TEXT model
        TEXT model_name
        INTEGER chunk_size
        INTEGER overlap
        TEXT created_at
    }
    "settings" {
        TEXT id PK
        TEXT provider
        TEXT model
        TEXT whisperModel
        TEXT groqApiKey
        TEXT openaiApiKey
        TEXT anthropicApiKey
        TEXT ollamaApiKey
        TEXT customOpenAIConfig
        TEXT geminiApiKey
    }
    "meeting_notes" {
        TEXT meeting_id PK
        TEXT notes_markdown
        TEXT notes_json
        TEXT created_at
        TEXT updated_at
    }
    "licensing" {
        TEXT license_key PK
        TEXT encrypted_key
        TEXT signature_hash
        TEXT activation_date
        TEXT expiry_date
        TEXT soft_expiry_date
        TEXT max_activation_time
        INTEGER duration
        TEXT generated_on
        INTEGER is_soft_expired
        INTEGER grace_period
    }

    "meetings" ||--o{ "transcripts" : "has"
    "meetings" ||--o| "summary_processes" : "has"
    "meetings" ||--o| "transcript_chunks" : "has"
    "meetings" ||--o| "meeting_notes" : "has"
```

Sources: [frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql:4-20](), [frontend/src-tauri/migrations/20251110000000_add_grace_period_to_licensing.sql:5](), [frontend/src-tauri/migrations/20251110000001_add_speaker_field.sql:5](), [frontend/src-tauri/migrations/20251223000000_add_meeting_notes.sql:2-9](), [frontend/src-tauri/migrations/20251229000000_add_gemini_api_key.sql:4](), [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql:1-10]()

---

### Table Reference

#### `meetings`

The root entity. Every recording session produces one row.

| Column | Type | Notes |
|--------|------|-------|
| `id` | `TEXT` | Primary key. Generated as a UUID or timestamp-based string. |
| `title` | `TEXT NOT NULL` | Display name shown in the sidebar. Updated by AI summary or user rename. |
| `created_at` | `TEXT NOT NULL` | ISO 8601 timestamp. |
| `updated_at` | `TEXT NOT NULL` | ISO 8601 timestamp. Updated on title or summary changes [frontend/src-tauri/src/database/repositories/summary.rs:58-62](). |

---

#### `transcripts`

One row per transcript segment produced by a transcription engine during a recording. Multiple rows share a `meeting_id`.

| Column | Type | Notes |
|--------|------|-------|
| `id` | `TEXT` | Primary key. |
| `meeting_id` | `TEXT NOT NULL` | Foreign key → `meetings.id`. |
| `text` | `TEXT NOT NULL` | The transcribed speech content. |
| `timestamp` | `TEXT NOT NULL` | Wall-clock time when the segment was captured. |
| `speaker` | `TEXT` | Audio source identifier. Values: `'mic'` (microphone) or `'system'` (system audio). Added by migration `20251110000001` [frontend/src-tauri/migrations/20251110000001_add_speaker_field.sql:5](). |

---

#### `summary_processes`

Tracks the lifecycle of an AI summary generation job. One row per meeting. The `SummaryProcessesRepository` manages these states [frontend/src-tauri/src/database/repositories/summary.rs:7-9]().

| Column | Type | Notes |
|--------|------|-------|
| `id` | `TEXT` | Primary key. |
| `meeting_id` | `TEXT NOT NULL` | Foreign key → `meetings.id`. |
| `status` | `TEXT NOT NULL` | One of `PENDING`, `completed`, `failed`, `cancelled`. |
| `result` | `TEXT` | JSON-serialized BlockNote summary content when status is `completed`. |
| `result_backup` | `TEXT` | Backup copy of the last successful `result` value, used to survive re-generation failures [frontend/src-tauri/src/database/repositories/summary.rs:102](). |
| `result_backup_timestamp` | `TEXT` | Timestamp when the backup was created. |
| `error` | `TEXT` | Error message string when status is `failed`. |
| `created_at` | `TEXT` | ISO 8601. |
| `updated_at` | `TEXT` | ISO 8601. |

Sources: [frontend/src-tauri/src/database/repositories/summary.rs:96-106](), [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql:1-10]()

---

#### `transcript_chunks`

Stores the full concatenated transcript text that was submitted for AI processing. One row per meeting. This is separate from `transcripts` (which stores per-segment rows) to avoid re-joining many rows when feeding the LLM.

| Column | Type | Notes |
|--------|------|-------|
| `meeting_id` | `TEXT` | Primary key. Foreign key → `meetings.id`. |
| `meeting_name` | `TEXT` | Optionally populated by the LLM after summarization. |
| `transcript_text` | `TEXT NOT NULL` | Full concatenated transcript. |
| `model` | `TEXT NOT NULL` | Provider identifier used for summarization (e.g. `ollama`, `openai`). |
| `model_name` | `TEXT NOT NULL` | Specific model name (e.g. `gemma3:4b`). |
| `chunk_size` | `INTEGER` | Chunk size used for splitting before LLM calls. |
| `overlap` | `INTEGER` | Overlap between chunks. |
| `created_at` | `TEXT NOT NULL` | ISO 8601. |

---

#### `settings`

A single-row configuration store (`id = '1'`). Holds LLM provider selection, API keys, and provider-specific configuration blobs. The `ModelConfig` interface in the frontend reflects these fields [frontend/src/components/ModelSettingsModal.tsx:33-46]().

| Column | Type | Notes |
|--------|------|-------|
| `id` | `TEXT` | Primary key. Always `'1'`. |
| `provider` | `TEXT NOT NULL` | Active LLM provider (e.g. `ollama`, `openai`, `anthropic`, `builtin-ai`). |
| `model` | `TEXT NOT NULL` | Active model identifier. |
| `whisperModel` | `TEXT NOT NULL` | Active Whisper model name. |
| `groqApiKey` | `TEXT` | API key for Groq. |
| `openaiApiKey` | `TEXT` | API key for OpenAI. |
| `anthropicApiKey` | `TEXT` | API key for Anthropic/Claude. |
| `ollamaApiKey` | `TEXT` | API key/token for Ollama (if applicable). |
| `customOpenAIConfig` | `TEXT` | JSON blob: `{endpoint, apiKey, model, maxTokens, temperature, topP}`. Added by migration `20251105120000` [frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql:4](). |
| `geminiApiKey` | `TEXT` | API key for Google Gemini. Added by migration `20251229000000` [frontend/src-tauri/migrations/20251229000000_add_gemini_api_key.sql:4](). |

Sources: [frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql:4](), [frontend/src-tauri/migrations/20251229000000_add_gemini_api_key.sql:4](), [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql:5-15]()

---

#### `meeting_notes`

Stores user-authored freeform notes associated with a meeting. Separate from the AI-generated `summary_processes` result.

| Column | Type | Notes |
|--------|------|-------|
| `meeting_id` | `TEXT` | Primary key. Foreign key → `meetings.id` with `ON DELETE CASCADE`. |
| `notes_markdown` | `TEXT` | Raw Markdown representation of user notes. |
| `notes_json` | `TEXT` | BlockNote JSON representation of user notes. |
| `created_at` | `TEXT NOT NULL` | ISO 8601. |
| `updated_at` | `TEXT NOT NULL` | ISO 8601. |

An index `idx_meeting_notes_meeting_id` is created on `meeting_id` for lookup performance [frontend/src-tauri/migrations/20251223000000_add_meeting_notes.sql:12]().

Sources: [frontend/src-tauri/migrations/20251223000000_add_meeting_notes.sql:2-12]()

---

#### `licensing`

Stores RSA-signed license records. The table was introduced and then replaced in a single migration to align with the RSA-based activation scheme.

| Column | Type | Notes |
|--------|------|-------|
| `license_key` | `TEXT` | Primary key. The decrypted license UUID. |
| `encrypted_key` | `TEXT NOT NULL` | The original RSA + Base64 encoded key provided by the user. |
| `signature_hash` | `TEXT NOT NULL` | SHA-256 of `encrypted_key` for integrity verification. |
| `activation_date` | `TEXT NOT NULL` | ISO 8601 timestamp of when the license was activated. |
| `expiry_date` | `TEXT NOT NULL` | Computed as `activation_date + duration`. |
| `soft_expiry_date` | `TEXT NOT NULL` | Computed as `expiry_date + grace_period`. |
| `max_activation_time` | `TEXT NOT NULL` | Maximum allowed activation time from the license payload. |
| `duration` | `INTEGER NOT NULL` | License duration in seconds. |
| `generated_on` | `TEXT NOT NULL` | ISO 8601 timestamp from the license payload. |
| `is_soft_expired` | `INTEGER DEFAULT 0` | `0` = active, `1` = soft expired, `2` = hard blocked. |
| `grace_period` | `INTEGER NOT NULL DEFAULT 604800` | Per-license grace period in seconds (default: 7 days). Added by migration `20251110000000` [frontend/src-tauri/migrations/20251110000000_add_grace_period_to_licensing.sql:5](). |

Sources: [frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql:9-20](), [frontend/src-tauri/migrations/20251110000000_add_grace_period_to_licensing.sql:5]()

---

## Migration System

### Naming Convention

All migration files follow the pattern: `YYYYMMDDHHMMSS_<description>.sql`. The timestamp prefix determines execution order. The `sqlx` migration runner in the Tauri `DatabaseManager` applies all unapplied migrations in ascending timestamp order on startup via `sqlx::migrate!("./migrations").run(&pool).await` [frontend/src-tauri/src/database/manager.rs:35]().

### Migration History

**Diagram showing migration file progression and what each modifies**

```mermaid
timeline
    title "Tauri SQLite Migration Timeline"
    section "Base Schema"
        "Initial migration" : "meetings" : "transcripts" : "summary_processes" : "transcript_chunks" : "settings"
    section "2025-11-01"
        "20251101000000_add_summary_backup" : "summary_processes.result_backup added"
    section "2025-11-05"
        "20251105120000_add_pro_license_custom_openai" : "settings.customOpenAIConfig added" : "licensing table created (RSA structure)"
    section "2025-11-10"
        "20251110000000_add_grace_period_to_licensing" : "licensing.grace_period added"
        "20251110000001_add_speaker_field" : "transcripts.speaker added"
    section "2025-12-23"
        "20251223000000_add_meeting_notes" : "meeting_notes table created"
    section "2025-12-29"
        "20251229000000_add_gemini_api_key" : "settings.geminiApiKey added"
```

| File | Table(s) Affected | Change |
|---|---|---|
| `20251101000000_add_summary_backup.sql` | `summary_processes` | Add `result_backup` and `result_backup_timestamp` |
| `20251105120000_add_pro_license_custom_openai.sql` | `settings`, `licensing` | Add `customOpenAIConfig` column; drop and recreate `licensing` with RSA structure |
| `20251110000000_add_grace_period_to_licensing.sql` | `licensing` | Add `grace_period INTEGER NOT NULL DEFAULT 604800` |
| `20251110000001_add_speaker_field.sql` | `transcripts` | Add `speaker TEXT` |
| `20251223000000_add_meeting_notes.sql` | `meeting_notes` | Create table with FK to `meetings`, add index |
| `20251229000000_add_gemini_api_key.sql` | `settings` | Add `geminiApiKey TEXT` |

Sources: [frontend/src-tauri/migrations/20251105120000_add_pro_license_custom_openai.sql:4-20](), [frontend/src-tauri/migrations/20251110000000_add_grace_period_to_licensing.sql:5](), [frontend/src-tauri/migrations/20251110000001_add_speaker_field.sql:5](), [frontend/src-tauri/migrations/20251223000000_add_meeting_notes.sql:2-12](), [frontend/src-tauri/migrations/20251229000000_add_gemini_api_key.sql:4](), [frontend/src-tauri/migrations/20251101000000_add_summary_backup.sql:1-10]()

---

## Data Flow and Import Logic

When the application starts, it checks for a legacy database to facilitate migration from the older Python-based backend.

**Diagram of Database Discovery and Import Flow**

```mermaid
graph TD
    "AppLaunch" --> "check_first_launch"
    "check_first_launch" -- "exists" --> "DatabaseManager::new_from_app_handle"
    "check_first_launch" -- "not_exists" --> "FirstLaunchUI"
    
    subgraph "Legacy Discovery Logic"
        "FirstLaunchUI" --> "HomebrewDatabaseDetector"
        "HomebrewDatabaseDetector" --> "check_homebrew_database"
        "FirstLaunchUI" --> "LegacyDatabaseImport"
        "LegacyDatabaseImport" --> "detect_legacy_database"
    end
    
    "check_homebrew_database" -- "found" --> "import_and_initialize_database"
    "detect_legacy_database" -- "found" --> "import_and_initialize_database"
    
    "import_and_initialize_database" --> "DatabaseManager::import_legacy_database"
    "DatabaseManager::import_legacy_database" --> "fs::copy"
    "fs::copy" --> "DatabaseManager::new"
    "DatabaseManager::new" --> "sqlx::migrate!"
```

Sources: [frontend/src-tauri/src/database/manager.rs:121-130](), [frontend/src-tauri/src/database/manager.rs:44-73](), [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:64-66](), [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:60-62](), [frontend/src-tauri/src/database/manager.rs:133-158](), [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:31-54]()

### Legacy Database Import
The system attempts to locate `meeting_minutes.db` in several locations to support users migrating from the Homebrew-installed Python version:
*   **Apple Silicon:** `/opt/homebrew/var/meetily/meeting_minutes.db`
*   **Intel Mac:** `/usr/local/var/meetily/meeting_minutes.db`
*   **App Data:** The standard application data directory [frontend/src-tauri/src/database/manager.rs:60-63]().

Sources: [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:14-17](), [frontend/src-tauri/src/database/manager.rs:147-151]()

---

# Page: Repositories and Tauri API Commands

# Repositories and Tauri API Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/api/api.rs](frontend/src-tauri/src/api/api.rs)
- [frontend/src-tauri/src/database/models.rs](frontend/src-tauri/src/database/models.rs)
- [frontend/src-tauri/src/database/repositories/meeting.rs](frontend/src-tauri/src/database/repositories/meeting.rs)
- [frontend/src-tauri/src/database/repositories/setting.rs](frontend/src-tauri/src/database/repositories/setting.rs)
- [frontend/src-tauri/src/database/repositories/transcript.rs](frontend/src-tauri/src/database/repositories/transcript.rs)
- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/summary/commands.rs](frontend/src-tauri/src/summary/commands.rs)
- [frontend/src-tauri/src/summary/llm_client.rs](frontend/src-tauri/src/summary/llm_client.rs)
- [frontend/src-tauri/src/summary/mod.rs](frontend/src-tauri/src/summary/mod.rs)
- [frontend/src/app/_components/TranscriptPanel.tsx](frontend/src/app/_components/TranscriptPanel.tsx)
- [frontend/src/components/PermissionWarning.tsx](frontend/src/components/PermissionWarning.tsx)
- [frontend/src/components/SummaryModelSettings.tsx](frontend/src/components/SummaryModelSettings.tsx)
- [frontend/src/hooks/useNavigation.ts](frontend/src/hooks/useNavigation.ts)
- [frontend/src/hooks/usePlatform.ts](frontend/src/hooks/usePlatform.ts)

</details>



## Purpose and Scope

This page documents the data access layer and the Tauri IPC (Inter-Process Communication) command surface of the Meetily desktop application. It covers the repository pattern used to abstract SQLite operations via `sqlx` and the comprehensive command surface exposed to the Next.js frontend.

Key components documented here include:
- The repository structs (`MeetingsRepository`, `SummaryProcessesRepository`, `SettingsRepository`, `TranscriptsRepository`) located in `src-tauri/src/database/repositories/`.
- The `#[tauri::command]` surface in `api/api.rs` and `summary/commands.rs`.
- The data transfer objects (DTOs) used for JSON serialization between Rust and TypeScript.

---

## Architecture Overview

Meetily employs a stateless Repository pattern to decouple the database schema from the application logic. Repositories are unit structs containing asynchronous methods that accept a reference to a `sqlx::SqlitePool` [frontend/src-tauri/src/database/repositories/setting.rs:25-31](). Tauri commands retrieve the database pool from the global `AppState` and delegate persistence tasks to these repositories [frontend/src-tauri/src/summary/commands.rs:87-89]().

**Diagram: Repository and Command Data Flow**

```mermaid
graph TD
    subgraph "Frontend Space (TypeScript)"
        UI["React Components"]
        Invoker["Tauri invoke()"]
    end

    subgraph "Tauri IPC Bridge"
        API["api.rs Commands"]
        SumCmd["summary/commands.rs"]
    end

    subgraph "Code Entity Space (Rust)"
        subgraph "Repositories"
            MR["MeetingsRepository"]
            SR["SummaryProcessesRepository"]
            SetR["SettingsRepository"]
            TR["TranscriptsRepository"]
        end

        subgraph "Persistence"
            DB[("SQLite (SqlitePool)")]
        end
    end

    UI --> Invoker
    Invoker -- "api_get_meetings" --> API
    Invoker -- "api_process_transcript" --> SumCmd
    API --> MR
    SumCmd --> SR
    SumCmd --> MR
    API --> SetR
    MR & SR & SetR & TR --> DB
```
Sources: [frontend/src-tauri/src/api/api.rs:7-17](), [frontend/src-tauri/src/summary/commands.rs:1-5](), [frontend/src-tauri/src/database/repositories/meeting.rs:7-9]()

---

## Repositories

### MeetingsRepository
Located in `meeting.rs`, this repository manages the `meetings` table. It handles complex operations like paginated transcript retrieval and transactional meeting deletion to ensure data integrity [frontend/src-tauri/src/database/repositories/meeting.rs:9-18]().

| Method | Description |
|---|---|
| `get_meetings` | Retrieves all meetings ordered by `created_at DESC` [frontend/src-tauri/src/database/repositories/meeting.rs:10-16](). |
| `get_meeting` | Fetches a full `MeetingDetails` object including all associated transcripts [frontend/src-tauri/src/database/repositories/meeting.rs:50-109](). |
| `get_meeting_transcripts_paginated` | Supports UI virtualization by fetching transcript slices with a total count [frontend/src-tauri/src/database/repositories/meeting.rs:132-166](). |
| `delete_meeting` | Executes a transaction to remove a meeting and its cascading data (transcripts, chunks, summaries) [frontend/src-tauri/src/database/repositories/meeting.rs:18-48](). |
| `update_meeting_title` | Updates the title and `updated_at` timestamp for a specific meeting [frontend/src-tauri/src/database/repositories/meeting.rs:168-197](). |

Sources: [frontend/src-tauri/src/database/repositories/meeting.rs:1-210]()

### SummaryProcessesRepository
Manages the lifecycle of AI summary generation stored in the `summary_processes` table. It tracks metadata such as chunk counts and processing time, alongside the generated result [frontend/src-tauri/src/database/models.rs:41-55]().

**Diagram: Summary Process State Transitions**

```mermaid
stateDiagram-v2
    [*] --> PENDING : "api_process_transcript"
    PENDING --> COMPLETED : "update_meeting_summary"
    PENDING --> FAILED : "Error during generation"
    PENDING --> CANCELLED : "api_cancel_summary"
    COMPLETED --> PENDING : "Regeneration requested"
```
Sources: [frontend/src-tauri/src/summary/commands.rs:89-108](), [frontend/src-tauri/src/database/models.rs:41-55]()

### SettingsRepository
Handles application-wide configuration including LLM providers, transcription engines, and API keys. It maps provider strings to specific database columns in the `settings` and `transcript_settings` tables [frontend/src-tauri/src/database/repositories/setting.rs:70-94]().

- **Custom OpenAI Config**: Unlike standard providers, `custom-openai` settings are stored as a JSON string in the `customOpenAIConfig` column [frontend/src-tauri/src/database/models.rs:95-99]().
- **Key Mapping**: Maps `"openai"` to `openaiApiKey`, `"claude"` to `anthropicApiKey`, and `"openrouter"` to `openRouterApiKey` [frontend/src-tauri/src/database/repositories/setting.rs:82-87]().
- **Transcript Config**: Manages settings for engines like `localWhisper`, `parakeet`, and `deepgram` [frontend/src-tauri/src/database/repositories/setting.rs:180-192]().

Sources: [frontend/src-tauri/src/database/repositories/setting.rs:1-212](), [frontend/src-tauri/src/database/models.rs:70-130]()

---

## Tauri Command Surface

### Meeting and Transcript Commands (`api/api.rs`)
These commands provide the CRUD interface for the frontend meeting list and detail views.

- `api_get_meetings`: Returns a list of all meetings [frontend/src-tauri/src/api/api.rs:322-330]().
- `api_get_meeting_transcripts`: Fetches paginated transcripts for the `VirtualizedTranscriptView` [frontend/src-tauri/src/api/api.rs:356-384]().
- `api_save_transcript`: Creates a new meeting record and persists transcript segments after a recording session [frontend/src-tauri/src/api/api.rs:717-740]().
- `api_search_transcripts`: Performs full-text search across all meeting transcripts [frontend/src-tauri/src/api/api.rs:742-760]().

Sources: [frontend/src-tauri/src/api/api.rs:322-760]()

### AI Summary Commands (`summary/commands.rs`)
These commands interface with the `SummaryService` to handle long-running LLM tasks and language metadata.

- `api_process_transcript`: Initiates background summary generation. It saves transcript chunks to the DB and spawns an async task [frontend/src-tauri/src/summary/commands.rs:32-115]().
- `api_save_meeting_summary`: Manually saves or updates the summary JSON (BlockNote format) for a meeting [frontend/src-tauri/src/summary/commands.rs:76-108]().
- `api_get_meeting_summary_language`: Retrieves the per-meeting summary language override from `metadata.json` [frontend/src-tauri/src/summary/commands.rs:112-128]().
- `api_save_meeting_summary_language`: Persists the preferred summary language to the meeting's folder [frontend/src-tauri/src/summary/commands.rs:132-154]().

Sources: [frontend/src-tauri/src/summary/commands.rs:1-200](), [frontend/src-tauri/src/summary/mod.rs:44-61]()

### Configuration and Audio Commands (`lib.rs`)
- `start_recording`: Orchestrates the audio pipeline and notifies the system tray [frontend/src-tauri/src/lib.rs:84-142]().
- `stop_recording`: Stops audio capture and triggers post-processing [frontend/src-tauri/src/lib.rs:145-206]().
- `api_get_model_config`: Retrieves current LLM provider settings from the DB [frontend/src-tauri/src/api/api.rs:467-512]().
- `api_save_model_config`: Persists new provider settings [frontend/src-tauri/src/api/api.rs:514-573]().

Sources: [frontend/src-tauri/src/lib.rs:84-211](), [frontend/src-tauri/src/api/api.rs:467-715]()

---

## Data Transfer Objects (DTOs)

Meetily uses specialized structs to pass data between Rust and TypeScript via JSON serialization.

| Struct | Purpose | Key Fields |
|---|---|---|
| `MeetingDetails` | Full meeting view | `id`, `title`, `transcripts: Vec<MeetingTranscript>` [frontend/src-tauri/src/api/api.rs:120-126]() |
| `ModelConfig` | LLM settings | `provider`, `model`, `apiKey`, `ollamaEndpoint` [frontend/src-tauri/src/api/api.rs:70-79]() |
| `CustomOpenAIConfig` | Custom LLM endpoints | `endpoint`, `model`, `maxTokens`, `temperature` [frontend/src-tauri/src/summary/mod.rs:15-31]() |
| `TranscriptSegment` | Recording output | `text`, `audio_start_time`, `audio_end_time` [frontend/src-tauri/src/api/api.rs:180-191]() |
| `ApiResponse<T>` | Generic wrapper | `success`, `data`, `error` [frontend/src-tauri/src/api/api.rs:22-27]() |

Sources: [frontend/src-tauri/src/api/api.rs:22-204](), [frontend/src-tauri/src/summary/mod.rs:10-31]()

---

# Page: System Integration

# System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/device_monitor.rs](frontend/src-tauri/src/audio/device_monitor.rs)
- [frontend/src-tauri/src/audio/playback_monitor.rs](frontend/src-tauri/src/audio/playback_monitor.rs)
- [frontend/src-tauri/src/notifications/commands.rs](frontend/src-tauri/src/notifications/commands.rs)
- [frontend/src-tauri/src/notifications/manager.rs](frontend/src-tauri/src/notifications/manager.rs)
- [frontend/src-tauri/src/notifications/mod.rs](frontend/src-tauri/src/notifications/mod.rs)
- [frontend/src-tauri/src/notifications/settings.rs](frontend/src-tauri/src/notifications/settings.rs)
- [frontend/src-tauri/src/notifications/system.rs](frontend/src-tauri/src/notifications/system.rs)
- [frontend/src-tauri/src/notifications/types.rs](frontend/src-tauri/src/notifications/types.rs)
- [frontend/src-tauri/src/tray.rs](frontend/src-tauri/src/tray.rs)
- [frontend/src/app/page.tsx](frontend/src/app/page.tsx)
- [frontend/src/components/RecordingControls.tsx](frontend/src/components/RecordingControls.tsx)
- [frontend/src/components/TranscriptView.tsx](frontend/src/components/TranscriptView.tsx)

</details>



This page describes how Meetily integrates with the host operating system: the **system tray** for persistent recording controls, the **notification system** for lifecycle events, and the **recording lifecycle hooks** that synchronize the Rust backend with the React frontend.

For audio capture hardware integration (microphone and system audio capture backends), see [Audio Recording System](#3). For macOS-specific audio permissions during onboarding, see [Application Shell and Onboarding](#2.1).

---

## System Tray

The system tray icon provides a persistent presence in the OS menu bar so users can control recording without the Meetily window being open or focused. All tray logic lives in [frontend/src-tauri/src/tray.rs]().

### Tray Initialization

`create_tray` is called once at app startup. It:
1. Builds the initial menu via `build_menu` (with `RecordingState::Stopped`) [frontend/src-tauri/src/tray.rs:22-22]().
2. Registers the `"main-tray"` tray icon using `TrayIconBuilder::with_id` [frontend/src-tauri/src/tray.rs:24-29]().
3. Attaches `handle_menu_event` as the event callback [frontend/src-tauri/src/tray.rs:28-28]().
4. Immediately calls `update_tray_menu` to sync the menu with actual backend state [frontend/src-tauri/src/tray.rs:32-32]().

### Recording State Machine

The tray menu is driven by a local `RecordingState` enum that tracks transient UI states (e.g., "starting", "pausing") in addition to stable backend states [frontend/src-tauri/src/tray.rs:8-17]().

**Tray menu item IDs and their handlers:**

| Item ID | Handler | Description |
|---|---|---|
| `toggle_recording` | `toggle_recording_handler` | Starts recording or stops it with path generation [frontend/src-tauri/src/tray.rs:55-115]() |
| `pause_recording` | `pause_recording_handler` | Calls Rust `pause_recording` command [frontend/src-tauri/src/tray.rs:117-132]() |
| `resume_recording` | `resume_recording_handler` | Calls Rust `resume_recording` command [frontend/src-tauri/src/tray.rs:134-150]() |
| `stop_recording` | `stop_recording_handler` | Generates `.wav` path and calls `stop_recording` [frontend/src-tauri/src/tray.rs:152-201]() |
| `settings` | — | Focuses main window and navigates to `/settings` [frontend/src-tauri/src/tray.rs:44-49]() |

**Sources:** [frontend/src-tauri/src/tray.rs:1-201]()

---

### Tray Stop Flow

When the user stops recording from the tray, the Rust side calls `stop_recording` directly, then emits `recording-stop-complete` to the frontend so the post-processing provider can handle transcript saving and navigation.

**Tray stop sequence diagram:**

```mermaid
sequenceDiagram
    participant "Tray Menu" as Tray
    participant "tray.rs stop_recording_handler" as Handler
    participant "recording_commands::stop_recording" as StopCmd
    participant "AppHandle::emit" as Emit
    participant "RecordingPostProcessingProvider" as PPP
    participant "useRecordingStop::handleRecordingStop" as StopHook

    Tray->>Handler: click "⏹ Stop Recording"
    Handler->>Handler: set_tray_state(Stopping)
    Handler->>StopCmd: stop_recording(save_path)
    StopCmd-->>Handler: Ok(())
    Handler->>Emit: emit("recording-stop-complete", true)
    Emit-->>PPP: listen("recording-stop-complete")
    PPP->>StopHook: handleRecordingStop(callApi=true)
    StopHook->>StopHook: poll transcription, save to SQLite, navigate
```

**Sources:** [frontend/src-tauri/src/tray.rs:152-201](), [frontend/src/app/page.tsx:47-50]()

---

## Recording Lifecycle Hooks

The frontend coordinates recording start and stop through two custom hooks and a global provider.

### Frontend–Backend Event Naming

```mermaid
flowchart LR
    subgraph "Rust Backend (src-tauri)"
        R1["emit('recording-started')"]
        R2["emit('recording-stopped')"]
        R3["emit('recording-paused')"]
        R4["emit('recording-resumed')"]
        R5["emit('recording-stop-complete')"]
        R6["emit('speech-detected')"]
    end

    subgraph "React Frontend"
        C1["RecordingStateContext\nStatus Updates"]
        C5["RecordingPostProcessingProvider\nlisten('recording-stop-complete')"]
        C6["TranscriptView\nlisten('speech-detected')"]
    end

    R1 --> C1
    R2 --> C1
    R5 --> C5
    R6 --> C6
```

**Sources:** [frontend/src-tauri/src/tray.rs:94-96](), [frontend/src/components/TranscriptView.tsx:155-157]()

---

### `useRecordingStart` and `useRecordingStop`

These hooks manage the transition of the application state when recording begins or ends.
- **`useRecordingStart`**: Triggered by the `RecordingControls` component. It checks for microphone permissions and initializes the recording session [frontend/src/app/page.tsx:44-45]().
- **`useRecordingStop`**: Orchestrates the cleanup. It is used in the `Home` page and by the `RecordingPostProcessingProvider` [frontend/src/app/page.tsx:47-50](). It handles the transition from `STOPPING` to `SAVING` states.

**Sources:** [frontend/src/app/page.tsx:40-61]()

---

## Notification System

The notification system coordinates user alerts across the application and host OS.

### Module Structure

```mermaid
graph TD
    subgraph "src/notifications/"
        MOD["mod.rs"]
        TYPES["types.rs\nNotification Struct"]
        SETTINGS["settings.rs\nNotificationSettings"]
        SYSTEM["system.rs\nSystemNotificationHandler"]
        MANAGER["manager.rs\nNotificationManager"]
        COMMANDS["commands.rs\nTauri Commands"]
    end

    COMMANDS --> MANAGER
    MANAGER --> SYSTEM
    MANAGER --> SETTINGS
    SYSTEM --> "tauri_plugin_notification"
```

### `NotificationManager`

Defined in [frontend/src-tauri/src/notifications/manager.rs]().
The `NotificationManager` coordinates between user settings, OS permissions, and the system handler. It checks `should_show_notification` before dispatching, respecting Do Not Disturb (DND) and specific user preferences [frontend/src-tauri/src/notifications/manager.rs:88-91](). It provides high-level methods like `show_recording_started` [frontend/src-tauri/src/notifications/manager.rs:101-113]().

### `SystemNotificationHandler`

Defined in [frontend/src-tauri/src/notifications/system.rs]().
Uses the `tauri_plugin_notification` to show native alerts [frontend/src-tauri/src/notifications/system.rs:33-35](). It includes logic to bypass DND for `NotificationPriority::Critical` alerts [frontend/src-tauri/src/notifications/system.rs:83-88]().

### `NotificationSettings` and `ConsentManager`

User preferences are managed by the `ConsentManager` [frontend/src-tauri/src/notifications/settings.rs:97-101](). Settings include toggles for recording events, reminders, and system errors [frontend/src-tauri/src/notifications/settings.rs:39-63]().

**Sources:** [frontend/src-tauri/src/notifications/manager.rs:1-185](), [frontend/src-tauri/src/notifications/settings.rs:1-94](), [frontend/src-tauri/src/notifications/types.rs:1-199]()

---

## Device and Output Monitoring

Meetily monitors the system for hardware changes to ensure recording stability.

- **`AudioDeviceMonitor`**: Detects when a microphone or system audio device is disconnected or reconnected during a session [frontend/src-tauri/src/audio/device_monitor.rs:81-85]().
- **`AudioOutputInfo`**: Detects the active output device (e.g., AirPods, Speakers) and identifies if it is a Bluetooth device to adjust recording heuristics [frontend/src-tauri/src/audio/playback_monitor.rs:9-14]().
- **Bluetooth Detection**: Uses name-based heuristics (e.g., "WH-", "AirPods", "Beats") to identify wireless peripherals across macOS, Windows, and Linux [frontend/src-tauri/src/audio/playback_monitor.rs:52-60]().

**Sources:** [frontend/src-tauri/src/audio/device_monitor.rs:13-33](), [frontend/src-tauri/src/audio/playback_monitor.rs:35-79]()

---

## Transcript Recovery

Meetily includes a recovery system for meetings interrupted by app crashes or unexpected shutdowns.

- **Startup Check**: The `Home` page performs startup checks to clean up old data and check for recoverable transcripts [frontend/src/app/page.tsx:72-106]().
- **`useTranscriptRecovery`**: Detects recoverable meetings stored in IndexedDB [frontend/src/app/page.tsx:53-61]().
- **IndexedDB**: Used by `indexedDBService` to store temporary meeting data that can be recovered even if the SQLite database write was never finalized [frontend/src/app/page.tsx:86-93]().

**Sources:** [frontend/src/app/page.tsx:109-171]()

---

# Page: System Tray and Recording Lifecycle Hooks

# System Tray and Recording Lifecycle Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/summary/metadata.rs](frontend/src-tauri/src/summary/metadata.rs)
- [frontend/src-tauri/src/tray.rs](frontend/src-tauri/src/tray.rs)
- [frontend/src/app/page.tsx](frontend/src/app/page.tsx)
- [frontend/src/components/RecordingControls.tsx](frontend/src/components/RecordingControls.tsx)
- [frontend/src/components/TranscriptView.tsx](frontend/src/components/TranscriptView.tsx)
- [frontend/src/contexts/RecordingPostProcessingProvider.tsx](frontend/src/contexts/RecordingPostProcessingProvider.tsx)
- [frontend/src/contexts/RecordingStateContext.tsx](frontend/src/contexts/RecordingStateContext.tsx)
- [frontend/src/contexts/TranscriptContext.tsx](frontend/src/contexts/TranscriptContext.tsx)
- [frontend/src/hooks/useRecordingStart.ts](frontend/src/hooks/useRecordingStart.ts)
- [frontend/src/hooks/useRecordingStop.ts](frontend/src/hooks/useRecordingStop.ts)
- [frontend/src/hooks/useTranscriptRecovery.ts](frontend/src/hooks/useTranscriptRecovery.ts)
- [frontend/src/lib/summary-language-preferences.ts](frontend/src/lib/summary-language-preferences.ts)
- [frontend/src/services/recordingService.ts](frontend/src/services/recordingService.ts)
- [frontend/src/services/storageService.ts](frontend/src/services/storageService.ts)
- [frontend/src/services/transcriptService.ts](frontend/src/services/transcriptService.ts)
- [frontend/tests/lib/summary-language-preferences.test.js](frontend/tests/lib/summary-language-preferences.test.js)

</details>



## Purpose and Scope

This page documents the system tray integration and the full recording lifecycle hook chain in the Meetily desktop application. It covers:

- The Rust-side tray implementation (`tray.rs`): menu construction, state machine, and menu event handlers.
- The bridge between tray actions and the frontend: `recording-stop-complete` and `autoStartRecording` mechanisms.
- The `useRecordingStart` and `useRecordingStop` React hooks that manage the full recording lifecycle.
- The `RecordingPostProcessingProvider` that ensures post-processing runs regardless of which page is active.
- The `RecordingStateContext` and `RecordingStatus` enum which provides a synchronized source of truth for the recording state.

For details on audio capture itself, see [3.1](). For transcription engines, see [4](). For the notification system, see [7.2](). For the database save operations invoked by the stop hook, see [6.3]().

---

## System Tray

### Overview

The system tray is implemented in [frontend/src-tauri/src/tray.rs]() as a persistent OS-level menu icon. It mirrors recording state in real time and exposes start, pause, resume, and stop actions.

The tray icon is registered at app startup via `create_tray` [frontend/src-tauri/src/tray.rs:19-35](), which builds an initial menu and immediately calls `update_tray_menu` to reflect actual backend state.

**Tray menu items by recording state:**

| `RecordingState` variant | Menu items shown |
|---|---|
| `Stopped` | "Start Recording" |
| `Starting` | "🔄 Starting Recording..." *(disabled)* |
| `Recording` | "⏸ Pause Recording", "⏹ Stop Recording" |
| `Pausing` | "⏸ Pausing..." *(disabled)*, "⏹ Stop Recording" |
| `Paused` | "▶ Resume Recording", "⏹ Stop Recording" |
| `Resuming` | "▶ Resuming..." *(disabled)*, "⏹ Stop Recording" |
| `Stopping` | "⏹ Stopping..." *(disabled)* |
| `can_record = false` | "⏳ Downloading transcription model..." *(disabled)* |

All states also include: separator, "Open Main Window", "Settings", "Check for Updates", separator, "Quit".

Sources: [frontend/src-tauri/src/tray.rs:8-17](), [frontend/src-tauri/src/tray.rs:19-35](), [frontend/src-tauri/src/tray.rs:316-392]()

---

### Tray State Machine

**Tray `RecordingState` enum and transitions:**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "Stopped"
    "Stopped" --> "Starting" : "toggle_recording_handler\n(not recording)"
    "Starting" --> "Recording" : "recording-started event"
    "Recording" --> "Pausing" : "pause_recording_handler"
    "Pausing" --> "Paused" : "pause_recording completes"
    "Paused" --> "Resuming" : "resume_recording_handler"
    "Resuming" --> "Recording" : "resume_recording completes"
    "Recording" --> "Stopping" : "stop_recording_handler\nor toggle_recording_handler"
    "Paused" --> "Stopping" : "stop_recording_handler"
    "Stopping" --> "Stopped" : "update_tray_menu_async"
```

Sources: [frontend/src-tauri/src/tray.rs:8-17](), [frontend/src-tauri/src/tray.rs:222-314]()

---

### Menu Event Routing

`handle_menu_event` dispatches on the menu item ID string:

```mermaid
flowchart TD
    event["handle_menu_event(item_id)"]
    event --> toggle["'toggle_recording'\ntoggle_recording_handler"]
    event --> pause["'pause_recording'\npause_recording_handler"]
    event --> resume["'resume_recording'\nresume_recording_handler"]
    event --> stop["'stop_recording'\nstop_recording_handler"]
    event --> open["'open_window'\nfocus_main_window"]
    event --> settings["'settings'\nfocus_main_window\n+ window.eval('/settings')"]
    event --> updates["'check_updates'\ncheck_updates_handler"]
    event --> quit["'quit'\napp.exit(0)"]
```

Sources: [frontend/src-tauri/src/tray.rs:37-54]()

---

### Toggle Recording Handler

`toggle_recording_handler` [frontend/src-tauri/src/tray.rs:55-115]() splits logic based on current recording state:

**If recording is active:**
1. Sets tray to `RecordingState::Stopping` immediately (optimistic UI).
2. Generates a save path: `<app_data_dir>/recording-<timestamp>.wav`.
3. Calls `crate::audio::recording_commands::stop_recording(...)` [frontend/src-tauri/src/tray.rs:79-84]() directly in Rust.
4. On success: emits `recording-stop-complete` Tauri event with payload `true` [frontend/src-tauri/src/tray.rs:94-96]().
5. On error: reverts tray to actual state via `update_tray_menu_async`.

**If not recording:**
1. Sets tray to `RecordingState::Starting` immediately.
2. Focuses main window.
3. Sets `sessionStorage.setItem('autoStartRecording', 'true')` [frontend/src-tauri/src/tray.rs:110]() via `window.eval`.
4. Navigates to `/` via `window.location.assign('/')`.

`stop_recording_handler` follows the same pattern as the "if recording" branch above, but always focuses the main window first.

Sources: [frontend/src-tauri/src/tray.rs:55-115](), [frontend/src-tauri/src/tray.rs:152-201]()

---

### Menu Update and `can_record` Guard

`update_tray_menu` is a synchronous entry point that spawns an async task. After a delay, it calls `update_tray_menu_async`.

`update_tray_menu_async` [frontend/src-tauri/src/tray.rs:222-314]() calls two async checks before building the menu:
1. `get_current_recording_state()` — polls `is_recording()` and `is_recording_paused()` to determine the current `RecordingState` variant.
2. `check_can_record(app)` — returns `false` only if onboarding is incomplete **and** no Parakeet model is available; otherwise returns `true`.

When `can_record` is `false`, the recording section of the menu is replaced with a disabled "⏳ Downloading transcription model..." item.

Sources: [frontend/src-tauri/src/tray.rs:212-314]()

---

## Recording State Context

`RecordingStateContext` [frontend/src/contexts/RecordingStateContext.tsx]() is the single source of truth for recording state in the frontend, solving page refresh desyncs by syncing with the Rust backend [frontend/src/contexts/RecordingStateContext.tsx:7-13]().

### `RecordingStatus` Enum

| Status | Meaning |
|---|---|
| `IDLE` | No recording session |
| `STARTING` | Backend recording being initialized |
| `RECORDING` | Active recording in progress |
| `STOPPING` | Stop initiated, waiting for backend |
| `PROCESSING_TRANSCRIPTS` | Waiting for transcription queue to drain |
| `SAVING` | Writing meeting to SQLite |
| `COMPLETED` | Successfully saved |
| `ERROR` | An error occurred |

Sources: [frontend/src/contexts/RecordingStateContext.tsx:16-25]()

### Backend Sync

On mount, `RecordingStateProvider` calls `syncWithBackend()` [frontend/src/contexts/RecordingStateContext.tsx:87-105]() immediately to reconcile page refresh desyncs. While recording, it polls every 500ms [frontend/src/contexts/RecordingStateContext.tsx:116]().

Event listeners are set up for Tauri events via `recordingService`:

| Event | State change |
|---|---|
| `recording-started` | `isRecording=true`, `isPaused=false`, `status=RECORDING`, start polling |
| `recording-stopped` | `isRecording=false`, `isPaused=false`, transitions to `STOPPING`, stop polling |
| `recording-paused` | `isPaused=true`, `isActive=false` |
| `recording-resumed` | `isPaused=false`, `isActive=true` |

Sources: [frontend/src/contexts/RecordingStateContext.tsx:87-105](), [frontend/src/contexts/RecordingStateContext.tsx:133-217]()

---

## Frontend Recording Hooks

### `useRecordingStart`

**File:** [frontend/src/hooks/useRecordingStart.ts]()

**Responsibilities:**
- Checks Parakeet model availability via `parakeet_has_available_models` [frontend/src/hooks/useRecordingStart.ts:56]().
- Generates timestamped meeting title: `Meeting DD_MM_YY_HH_MM_SS` [frontend/src/hooks/useRecordingStart.ts:41-50]().
- Calls `recordingService.startRecordingWithDevices(...)` [frontend/src/hooks/useRecordingStart.ts:119-123]().
- Triggers `showRecordingNotification()` [frontend/src/hooks/useRecordingStart.ts:135]().

**Auto-start from tray:** On mount, checks `sessionStorage.getItem('autoStartRecording')` [frontend/src/hooks/useRecordingStart.ts:150](). If `'true'`, it clears the flag and initiates `handleRecordingStart`.

Sources: [frontend/src/hooks/useRecordingStart.ts:83-144](), [frontend/src/hooks/useRecordingStart.ts:147-231]()

---

### `useRecordingStop`

**File:** [frontend/src/hooks/useRecordingStop.ts]()

This hook manages the full post-stop lifecycle. It does **not** call `stop_recording` (that is done by `RecordingControls` or `tray.rs`).

**`handleRecordingStop(isCallApi: boolean)` sequence:**
1. **Race Guard:** Awaits `recordingStoppedDataRef` [frontend/src/hooks/useRecordingStop.ts:122-124]() to ensure `sessionStorage` has `folder_path` from the `recording-stopped` event.
2. **Transcription Wait:** Polls `transcriptService.getTranscriptionStatus()` [frontend/src/hooks/useRecordingStop.ts:166]() until `chunks_in_queue` is 0 and `is_processing` is false.
3. **Buffer Flush:** Calls `flushBuffer()` to process remaining segments in `TranscriptContext`.
4. **SQLite Save:** Calls `storageService.saveMeeting(...)` [frontend/src/hooks/useRecordingStop.ts:258-262]().
5. **Cleanup:** Marks meeting as saved in `IndexedDB`.
6. **Navigation:** Routes to `/meeting-details?id=...` [frontend/src/hooks/useRecordingStop.ts:377]().

Sources: [frontend/src/hooks/useRecordingStop.ts:121-410]()

---

## `RecordingPostProcessingProvider`

**File:** [frontend/src/contexts/RecordingPostProcessingProvider.tsx]()

This provider is always mounted at the root. It listens for the `recording-stop-complete` event emitted by `tray.rs`. When caught, it triggers `handleRecordingStop` from `useRecordingStop`. This ensures that even if the user is on the Settings page when they stop a recording via the tray, the transcription is saved and the app navigates to the meeting details.

Sources: [frontend/src/contexts/RecordingPostProcessingProvider.tsx:20-61](), [frontend/src-tauri/src/tray.rs:94-96]()

---

## Full Lifecycle: Tray Stop to Database Save

This diagram bridges Rust tray entities to frontend lifecycle hooks.

```mermaid
sequenceDiagram
    participant Tray as "tray.rs\nstop_recording_handler"
    participant RustAudio as "recording_commands\n::stop_recording"
    participant AppEmit as "AppHandle::emit"
    participant Provider as "RecordingPostProcessingProvider"
    participant StopHook as "useRecordingStop\nhandleRecordingStop"
    participant Storage as "storageService\n.saveMeeting"

    Tray->>RustAudio: "stop_recording()"
    RustAudio->>AppEmit: "emit('recording-stopped', { folder_path })"
    AppEmit-->>StopHook: "Store folder_path in sessionStorage"
    Tray->>AppEmit: "emit('recording-stop-complete', true)"
    AppEmit-->>Provider: "listen('recording-stop-complete')"
    Provider->>StopHook: "handleRecordingStop(true)"
    StopHook->>StopHook: "Poll getTranscriptionStatus()"
    StopHook->>Storage: "saveMeeting(title, transcripts, folderPath)"
    Storage-->>StopHook: "meeting_id"
```

Sources: [frontend/src-tauri/src/tray.rs:152-201](), [frontend/src/contexts/RecordingPostProcessingProvider.tsx:30-58](), [frontend/src/hooks/useRecordingStop.ts:121-395]()

---

## Component and Hook Relationships

```mermaid
graph TD
    subgraph "Rust (src-tauri)"
        tray_rs["tray.rs\ncreate_tray\nupdate_tray_menu_async"]
        rec_cmds["recording_commands\nstop_recording\nstart_recording"]
    end

    subgraph "React Context Layer"
        RecStateCtx["RecordingStateContext\nRecordingStatus enum"]
        RecPPP["RecordingPostProcessingProvider\nlisten('recording-stop-complete')"]
        TransCtx["TranscriptContext\nflushBuffer()"]
    end

    subgraph "React Hooks"
        useStart["useRecordingStart\nhandleRecordingStart"]
        useStop["useRecordingStop\nhandleRecordingStop"]
    end

    tray_rs --> rec_cmds
    tray_rs -->|"emit recording-stop-complete"| RecPPP
    RecPPP --> useStop
    useStop --> TransCtx
    useStop --> RecStateCtx
    useStart --> RecStateCtx
```

Sources: [frontend/src-tauri/src/tray.rs:1-403](), [frontend/src/contexts/RecordingPostProcessingProvider.tsx:1-61](), [frontend/src/hooks/useRecordingStart.ts:1-144](), [frontend/src/hooks/useRecordingStop.ts:1-410]()

---

# Page: Notification System

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/device_monitor.rs](frontend/src-tauri/src/audio/device_monitor.rs)
- [frontend/src-tauri/src/audio/playback_monitor.rs](frontend/src-tauri/src/audio/playback_monitor.rs)
- [frontend/src-tauri/src/notifications/commands.rs](frontend/src-tauri/src/notifications/commands.rs)
- [frontend/src-tauri/src/notifications/manager.rs](frontend/src-tauri/src/notifications/manager.rs)
- [frontend/src-tauri/src/notifications/mod.rs](frontend/src-tauri/src/notifications/mod.rs)
- [frontend/src-tauri/src/notifications/settings.rs](frontend/src-tauri/src/notifications/settings.rs)
- [frontend/src-tauri/src/notifications/system.rs](frontend/src-tauri/src/notifications/system.rs)
- [frontend/src-tauri/src/notifications/types.rs](frontend/src-tauri/src/notifications/types.rs)
- [frontend/src/components/ComplianceNotification.tsx](frontend/src/components/ComplianceNotification.tsx)

</details>



This page documents the Rust-side notification subsystem located at `frontend/src-tauri/src/notifications/`. It covers the module structure, core data types, the manager and consent lifecycle, Do Not Disturb logic, and the full Tauri command surface.

For details on how recording lifecycle events trigger notifications, see the System Tray and Recording Lifecycle Hooks page ([7.1]()). For the Settings page UI where users configure notification preferences, see [2.5]().

---

## Module Structure

The notification subsystem is split across five source files, each with a distinct responsibility.

**Module layout diagram**

```mermaid
graph TD
    modrs["notifications/mod.rs\n(re-exports public API)"]

    subgraph "Internal Modules"
        types["types.rs\nNotification, NotificationType,\nNotificationPriority, NotificationTimeout"]
        settings["settings.rs\nNotificationSettings,\nNotificationPreferences,\nConsentManager"]
        system["system.rs\nSystemNotificationHandler"]
        manager["manager.rs\nNotificationManager"]
        commands["commands.rs\nTauri commands,\nNotificationManagerState"]
    end

    modrs --> types
    modrs --> settings
    modrs --> system
    modrs --> manager
    modrs --> commands

    manager --> types
    manager --> settings
    manager --> system

    commands --> manager
    commands --> settings
    commands --> types

    system --> types
```

Sources: [frontend/src-tauri/src/notifications/mod.rs:1-27]()

---

## Core Data Types

All notification data is defined in `types.rs`.

**Type relationship diagram**

```mermaid
classDiagram
    class Notification {
        +id: Option~String~
        +title: String
        +body: String
        +notification_type: NotificationType
        +priority: NotificationPriority
        +timeout: NotificationTimeout
        +icon: Option~String~
        +sound: bool
        +actions: Vec~NotificationAction~
        +new(title, body, notification_type) Self
        +with_priority(priority) Self
        +with_timeout(timeout) Self
        +recording_started(meeting_name) Self
        +recording_stopped() Self
        +recording_paused() Self
        +recording_resumed() Self
        +transcription_complete(file_path) Self
        +meeting_reminder(minutes_until, title) Self
        +system_error(error) Self
        +test_notification() Self
    }

    class NotificationType {
        <<enumeration>>
        RecordingStarted
        RecordingStopped
        RecordingPaused
        RecordingResumed
        TranscriptionComplete
        MeetingReminder(u64)
        SystemError(String)
        Test
    }

    class NotificationPriority {
        <<enumeration>>
        Low
        Normal
        High
        Critical
    }

    class NotificationTimeout {
        <<enumeration>>
        Never
        Seconds(u64)
        Default
    }

    class NotificationAction {
        +id: String
        +title: String
        +action_type: NotificationActionType
    }

    Notification --> NotificationType
    Notification --> NotificationPriority
    Notification --> NotificationTimeout
    Notification --> NotificationAction
```

Sources: [frontend/src-tauri/src/notifications/types.rs:3-54]()

### Predefined Notification Constructors

The `Notification` struct provides static constructor methods for each event type with pre-configured priority and timeout values.

| Constructor | Priority | Timeout |
|---|---|---|
| `recording_started` | `High` | 5 seconds |
| `recording_stopped` | `Normal` | 3 seconds |
| `recording_paused` | `Normal` | 3 seconds |
| `recording_resumed` | `Normal` | 3 seconds |
| `transcription_complete` | `Normal` | 5 seconds |
| `meeting_reminder` | `High` | 10 seconds |
| `system_error` | `Critical` | `Never` |
| `test_notification` | `Normal` | 5 seconds |

`NotificationTimeout::Default` resolves to 5 seconds via the `From<&NotificationTimeout> for Option<Duration>` implementation.

Sources: [frontend/src-tauri/src/notifications/types.rs:115-199](), [frontend/src-tauri/src/notifications/system.rs:103-110]()

---

## NotificationManager

`NotificationManager<R: Runtime>` in `manager.rs` is the central coordinator. It owns a `SystemNotificationHandler`, a `ConsentManager`, and an in-memory copy of `NotificationSettings` behind a `RwLock`.

**Notification delivery flow**

```mermaid
flowchart TD
    Caller["Caller\n(internal or Tauri command)"]
    Caller --> show_notification["NotificationManager::show_notification(notification)"]

    show_notification --> init_check{"initialized?"}
    init_check -- "No" --> initialize["NotificationManager::initialize()"]
    initialize --> init_check
    init_check -- "Yes" --> should_show["should_show_notification(notification)"]

    should_show --> consent_check{"consent_given &&\nsystem_permission_granted?"}
    consent_check -- "No" --> skip1["skip (return Ok)"]

    consent_check -- "Yes" --> dnd_check{"is_dnd_active()?"}
    dnd_check -- "Yes (DND active)" --> priority_check{"NotificationPriority\n== Critical?"}
    priority_check -- "No" --> skip2["skip (return Ok)"]
    priority_check -- "Yes" --> type_check

    dnd_check -- "No" --> type_check{"type-specific\nsetting enabled?"}
    type_check -- "No" --> skip3["skip (return Ok)"]
    type_check -- "Yes" --> sys_handler["SystemNotificationHandler::show_notification(notification)"]

    sys_handler --> dnd2_check{"is_dnd_active() AND\nshould_respect_dnd?"}
    dnd2_check -- "Yes" --> skip4["skip log + Ok"]
    dnd2_check -- "No" --> tauri_notif["app_handle.notification().builder()\n.title().body().show()"]

    tauri_notif --> result["Result returned to caller"]
```

Sources: [frontend/src-tauri/src/notifications/manager.rs:81-98](), [frontend/src-tauri/src/notifications/manager.rs:277-305](), [frontend/src-tauri/src/notifications/system.rs:21-47]()

### Initialization Sequence

When `initialize()` is called on `NotificationManager`:

1. If already initialized, returns immediately.
2. Checks `ConsentManager::has_consent()` — if absent, logs that the UI will request it.
3. Checks `ConsentManager::has_system_permission()` — if absent, calls `SystemNotificationHandler::request_permission()` and persists the result.
4. Sets `initialized = true`.

Sources: [frontend/src-tauri/src/notifications/manager.rs:45-78]()

---

## Settings and ConsentManager

### NotificationSettings

`NotificationSettings` is the top-level persisted struct. It contains both top-level flags and a nested `NotificationPreferences` object.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `recording_notifications` | `bool` | `true` | Master toggle for recording lifecycle notifications |
| `time_based_reminders` | `bool` | `true` | Time-based meeting reminders |
| `meeting_reminders` | `bool` | `true` | Meeting reminder events |
| `respect_do_not_disturb` | `bool` | `true` | Honor system DND |
| `notification_sound` | `bool` | `true` | Play sound with notifications |
| `system_permission_granted` | `bool` | `false` | OS permission state |
| `consent_given` | `bool` | `false` | User has opted in |
| `manual_dnd_mode` | `bool` | `false` | App-level DND override |
| `notification_preferences` | `NotificationPreferences` | see below | Per-type toggles |

### NotificationPreferences defaults

| Preference | Default |
|---|---|
| `show_recording_started` | `false` |
| `show_recording_stopped` | `false` |
| `show_recording_paused` | `true` |
| `show_recording_resumed` | `true` |
| `show_transcription_complete` | `true` |
| `show_meeting_reminders` | `true` |
| `show_system_errors` | `true` |
| `meeting_reminder_minutes` | `[15, 5]` |

Note that recording-started and recording-stopped notifications are **off by default**.

Sources: [frontend/src-tauri/src/notifications/settings.rs:8-63](), [frontend/src-tauri/src/notifications/settings.rs:65-94]()

### ConsentManager

`ConsentManager<R: Runtime>` handles all disk I/O for notification settings. It persists to a JSON file at `<config_dir>/meetily/notifications.json`.

Key methods:

| Method | Description |
|---|---|
| `load_settings()` | Deserializes `notifications.json`; returns defaults if not found |
| `save_settings(settings)` | Serializes and writes to disk |
| `has_consent()` | Returns `settings.consent_given` |
| `has_system_permission()` | Returns `settings.system_permission_granted` |
| `set_consent(bool)` | Loads, patches, saves |
| `set_system_permission(bool)` | Loads, patches, saves |
| `set_dnd_mode(bool)` | Loads, patches, saves `manual_dnd_mode` |
| `get_settings_with_migration()` | Loads, re-saves (no-op migration hook), returns |

Sources: [frontend/src-tauri/src/notifications/settings.rs:97-150](), [frontend/src-tauri/src/notifications/settings.rs:153-206]()

---

## Do Not Disturb Logic

DND is implemented entirely within the app and does **not** query OS-level DND APIs. `SystemNotificationHandler::is_dnd_active()` and `get_system_dnd_status()` both unconditionally return `false`.

**DND evaluation in `NotificationManager::is_dnd_active()`:**

```
if settings.manual_dnd_mode → return true
if settings.respect_do_not_disturb → call system_handler.is_dnd_active() (always false)
else → return false
```

**DND bypass rule:**

`NotificationPriority::Critical` bypasses DND at two points:
1. In `NotificationManager::should_show_notification` — Critical notifications skip the DND early-exit.
2. In `SystemNotificationHandler::should_respect_dnd` — returns `false` for Critical, meaning the system handler will not drop them.

This means `system_error` notifications (the only type constructed with `Critical`) are always delivered when the OS permission is granted and consent is given, regardless of DND mode.

Sources: [frontend/src-tauri/src/notifications/manager.rs:219-233](), [frontend/src-tauri/src/notifications/manager.rs:277-305](), [frontend/src-tauri/src/notifications/system.rs:49-63](), [frontend/src-tauri/src/notifications/system.rs:83-88]()

---

## SystemNotificationHandler

`SystemNotificationHandler<R: Runtime>` wraps Tauri's `tauri_plugin_notification` crate. The actual OS notification is dispatched via:

```rust
let builder = self.app_handle.notification().builder()
    .title(&notification.title)
    .body(&notification.body);
builder.show()
```

No icon, sound, or action parameters are currently passed to the native builder; those fields in `Notification` exist for future use. `clear_notifications()` is a no-op stub.

Sources: [frontend/src-tauri/src/notifications/system.rs:33-46](), [frontend/src-tauri/src/notifications/system.rs:91-99]()

---

## Tauri Command Surface

The state type shared across all commands is:

```rust
pub type NotificationManagerState<R> = Arc<RwLock<Option<NotificationManager<R>>>>;
```

All commands operate on the `Wry`-concrete variant registered in Tauri's state.

**Public Tauri commands**

| Command | Signature | Description |
|---|---|---|
| `get_notification_settings` | `() -> NotificationSettings` | Returns current in-memory settings |
| `set_notification_settings` | `(NotificationSettings) -> ()` | Validates and updates settings in memory/disk |
| `request_notification_permission` | `() -> bool` | Requests OS permission via manager |
| `show_notification` | `(Notification) -> ()` | Shows a custom notification through full filter chain |
| `show_test_notification` | `() -> ()` | Shows a standard test notification |
| `is_dnd_active` | `() -> bool` | Returns current effective DND state |
| `get_system_dnd_status` | `() -> bool` | Returns system-level DND (always `false` currently) |
| `set_manual_dnd` | `(bool) -> ()` | Enables or disables app-level DND |
| `set_notification_consent` | `(bool) -> ()` | Sets user consent flag |
| `clear_notifications` | `() -> ()` | Clears displayed notifications (stub) |
| `is_notification_system_ready` | `() -> bool` | Returns `initialized` flag |
| `initialize_notification_manager_manual` | `(AppHandle) -> ()` | Manual init (idempotent) |

Sources: [frontend/src-tauri/src/notifications/commands.rs:31-215]()

---

## Component Relationship Summary

**End-to-end notification flow diagram**

```mermaid
flowchart LR
    subgraph "Tauri Commands (commands.rs)"
        tauri_cmds["Tauri commands:\nshow_notification\nset_manual_dnd\nset_notification_consent\n..."]
    end

    subgraph "manager.rs: NotificationManager"
        NM_show["show_notification()"]
        NM_checks["should_show_notification()\nis_dnd_active()"]
        NM_settings["settings: Arc~RwLock~NotificationSettings~~"]
    end

    subgraph "system.rs: SystemNotificationHandler"
        SH_show["show_notification()"]
        SH_dnd["should_respect_dnd()"]
        tauri_plugin["tauri_plugin_notification\n.builder().show()"]
    end

    subgraph "settings.rs: ConsentManager"
        CM_load["load_settings()"]
        CM_save["save_settings()"]
        disk["notifications.json\n~config_dir~/meetily/"]
    end

    subgraph "Frontend (React)"
        FE_cmd["invoke('set_notification_settings')\ninvoke('set_manual_dnd')\ninvoke('set_notification_consent')"]
    end

    FE_cmd --> tauri_cmds
    tauri_cmds --> NM_show
    tauri_cmds --> NM_settings

    NM_show --> NM_checks
    NM_checks --> NM_settings
    NM_checks --> SH_show
    SH_show --> SH_dnd
    SH_show --> tauri_plugin

    NM_settings --> CM_load
    CM_load --> disk
    CM_save --> disk
```

Sources: [frontend/src-tauri/src/notifications/commands.rs:31-215](), [frontend/src-tauri/src/notifications/manager.rs:13-330](), [frontend/src-tauri/src/notifications/system.rs:9-100](), [frontend/src-tauri/src/notifications/settings.rs:9-206]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ACCELERATION_GUIDE.md](.github/workflows/ACCELERATION_GUIDE.md)
- [.github/workflows/README_DEVTEST.md](.github/workflows/README_DEVTEST.md)
- [.github/workflows/WORKFLOWS_OVERVIEW.md](.github/workflows/WORKFLOWS_OVERVIEW.md)
- [.github/workflows/build-devtest.yml](.github/workflows/build-devtest.yml)
- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pr-main-check.yml](.github/workflows/pr-main-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [frontend/build-gpu.sh](frontend/build-gpu.sh)
- [frontend/dev-gpu.sh](frontend/dev-gpu.sh)
- [frontend/scripts/tauri-auto.js](frontend/scripts/tauri-auto.js)
- [frontend/src-tauri/src/summary/summary_engine/sidecar.rs](frontend/src-tauri/src/summary/summary_engine/sidecar.rs)

</details>



This page covers how Meetily is compiled, packaged, signed, and distributed for macOS, Windows, and Linux. It describes the Tauri build system, the two-step process of building the `llama-helper` sidecar before the main application, GPU feature selection per platform, and the GitHub Actions workflow structure that produces signed release artifacts. For details on what the CI/CD workflows do step-by-step, see [CI/CD Workflows](#8.1). For the GPU feature flags and auto-detection scripts specifically, see [GPU-Accelerated Builds](#8.2).

---

## Build System Overview

Meetily's build output is a single cross-platform Tauri desktop application. The build is composed of three sequential compilation phases that must happen in order:

1. **`llama-helper` sidecar** — a standalone Rust binary compiled separately with optional GPU feature flags, then copied into `frontend/src-tauri/binaries/` with a platform target-triple suffix.
2. **FFmpeg binary** — downloaded or cached at build time by `frontend/src-tauri/build.rs` / `frontend/src-tauri/build/ffmpeg.rs` and placed alongside the sidecar in `binaries/`.
3. **Tauri application** — the Next.js frontend bundled together with the Rust backend via `tauri-apps/tauri-action`, which produces the final platform installer(s).

**Build phases diagram**

```mermaid
flowchart TD
    subgraph "Phase 1"
        LH["cargo build -p llama-helper"]
        LH --> LHB["target/release/llama-helper"]
        LHB --> |"cp with target triple"| BIN["frontend/src-tauri/binaries/\nllama-helper-{triple}"]
    end

    subgraph "Phase 2"
        FFB["build.rs → ffmpeg.rs\n(download/cache)"]
        FFB --> FFBIN["frontend/src-tauri/binaries/\nffmpeg-{triple}"]
    end

    subgraph "Phase 3"
        PNPM["pnpm install (frontend)"]
        PNPM --> TAURI["tauri-action\n(Next.js build + cargo build frontend/src-tauri)"]
        BIN --> TAURI
        FFBIN --> TAURI
        TAURI --> PKG["Platform installers\n(.dmg / .msi / .exe / .deb / .AppImage / .rpm)"]
    end
```

Sources: [.github/workflows/build.yml:508-561](), [.github/workflows/build-macos.yml:138-155](), [.github/workflows/build-windows.yml:640-662]()

---

## Platform Targets and GPU Features

Each platform uses a different GPU acceleration backend. This affects the `--features` flag passed to the `tauri build` command for the Rust backend (which includes `whisper-rs`), and the features used when compiling `llama-helper`.

| Platform | Rust Target Triple | Whisper Feature | llama-helper Feature | Installer Formats |
|---|---|---|---|---|
| macOS (Apple Silicon) | `aarch64-apple-darwin` | Metal (default) | `--features metal` | `.dmg`, `.app.tar.gz` |
| Windows x64 | `x86_64-pc-windows-msvc` | `--features vulkan` | `--features vulkan` | `.msi`, `.exe` (NSIS) |
| Linux x64 (Ubuntu 22.04) | `x86_64-unknown-linux-gnu` | `--features openblas` | CPU-only | `.deb` |
| Linux x64 (Ubuntu 24.04) | `x86_64-unknown-linux-gnu` | `--features openblas` | CPU-only | `.AppImage`, `.rpm` |

The `llama-helper` Cargo features are declared in [llama-helper/Cargo.toml:13-17]():

```toml
[features]
default = []
metal  = ["llama-cpp-2/metal"]
cuda   = ["llama-cpp-2/cuda"]
vulkan = ["llama-cpp-2/vulkan"]
```

Sources: [.github/workflows/ACCELERATION_GUIDE.md:9-13](), [.github/workflows/build.yml:102-131](), [.github/workflows/build-macos.yml:138-148](), [llama-helper/Cargo.toml:13-17]()

---

## Local Developer Build Scripts

For local development and production builds outside of CI, several convenience scripts are provided. They all follow the same three-phase process: detect GPU, build `llama-helper`, copy binary, then run Tauri.

| Script | Platform | Mode |
|---|---|---|
| `frontend/build-gpu.sh` | macOS / Linux | Release |
| `frontend/dev-gpu.sh` | macOS / Linux | Dev (debug) |
| `frontend/build-gpu.bat` | Windows | Release |
| `frontend/dev-gpu.bat` | Windows | Dev (debug) |

GPU auto-detection is performed by `frontend/scripts/auto-detect-gpu.js`, invoked by the shell scripts and by `frontend/scripts/tauri-auto.js`. The detected feature is stored in the `TAURI_GPU_FEATURE` environment variable and can be overridden by setting it manually.

**Local build flow diagram**

```mermaid
flowchart LR
    A["dev-gpu.sh /\nbuild-gpu.sh"]
    A --> B["node scripts/auto-detect-gpu.js"]
    B --> C{"TAURI_GPU_FEATURE"}
    C -->|"metal / coreml"| D["cargo build -p llama-helper\n--features metal"]
    C -->|"cuda"| E["cargo build -p llama-helper\n--features cuda"]
    C -->|"vulkan"| EV["cargo build -p llama-helper\n--features vulkan"]
    C -->|"none / empty"| F["cargo build -p llama-helper\n(CPU only)"]
    D & E & EV & F --> G["cp target/debug|release/llama-helper\n→ src-tauri/binaries/llama-helper-{triple}"]
    G --> H["pnpm run tauri:dev\nor tauri:build"]
```

Sources: [frontend/build-gpu.sh:1-189](), [frontend/dev-gpu.sh:1-171](), [frontend/scripts/tauri-auto.js:1-65]()

---

## GitHub Actions Workflow Structure

All workflows are triggered by manual dispatch only (`workflow_dispatch`). There are no automatic push or PR triggers.

**Workflow dependency diagram**

```mermaid
graph TD
    R["release.yml\n(production release)"] --> B["build.yml\n(reusable)"]
    BT["build-test.yml\n(multi-platform signed test)"] --> B
    BM["build-macos.yml\n(macOS standalone)"]
    BW["build-windows.yml\n(Windows standalone)"]
    BL["build-linux.yml\n(Linux standalone)"]
    BD["build-devtest.yml\n(all platforms, fast)"]
    PC["pr-main-check.yml\n(validation only, no build)"]
```

| Workflow | Signing Default | Artifact Retention | Platforms | Use Case |
|---|---|---|---|---|
| `build-devtest.yml` | OFF | 14 days | All | Routine development |
| `build-macos.yml` | Optional | 30 days | macOS | macOS-specific work |
| `build-windows.yml` | Optional | 30 days | Windows | Windows-specific work |
| `build-linux.yml` | Optional | 30 days | Linux | Linux package testing |
| `build-test.yml` | ON | 30 days | All | Pre-release validation |
| `release.yml` | Required | Permanent | macOS + Windows | Production release |

Sources: [.github/workflows/WORKFLOWS_OVERVIEW.md:1-260](), [.github/workflows/release.yml:1-113](), [.github/workflows/build-test.yml:1-35]()

---

## The Reusable `build.yml` Workflow

[.github/workflows/build.yml]() is a `workflow_call` workflow that accepts parameterized inputs and is invoked by both `release.yml` and `build-test.yml`. Its key steps in order are:

1. Checkout repository.
2. Read version from `frontend/src-tauri/tauri.conf.json` [frontend/src-tauri/tauri.conf.json:1-10]().
3. Set up pnpm (v8) and Node.js (v20) [.github/workflows/build.yml:80-90]().
4. Install Rust stable toolchain with appropriate targets [.github/workflows/build.yml:104-109]().
5. Restore Rust and pnpm caches [.github/workflows/build.yml:96-115]().
6. Install platform-specific system libraries (Ubuntu: `libwebkit2gtk-4.1-dev`, `libasound2-dev`, `libopenblas-dev`, etc.) [.github/workflows/build.yml:116-132]().
7. Install Vulkan SDK (Windows) [.github/workflows/build.yml:134-140]().
8. Copy Vulkan runtime `vulkan-1.dll` for bundling on Windows [.github/workflows/build.yml:188-220]().
9. Import Apple Developer Certificate into a temporary keychain (macOS when signing enabled).
10. Import DigiCert KeyLocker certificate and sync to Windows Certificate Store (Windows when signing enabled) [.github/workflows/build.yml:256-310]().
11. Determine build features (`--features vulkan` / `--features openblas` / empty for macOS) [.github/workflows/build.yml:483-506]().
12. Build `llama-helper` sidecar and copy to `frontend/src-tauri/binaries/` [.github/workflows/build.yml:508-561]().
13. Cache FFmpeg binary keyed on `build.rs` + `build/ffmpeg.rs` hashes [.github/workflows/build.yml:563-567]().
14. Run `tauri-apps/tauri-action@v0` with computed args and release ID [.github/workflows/build.yml:569-635]().
15. Upload artifacts [.github/workflows/build.yml:666-681]().

Sources: [.github/workflows/build.yml:47-681]()

---

## Code Signing

### macOS

macOS builds use an Apple Developer ID Application certificate for code signing and Apple's notarization service to pass Gatekeeper. The certificate is base64-encoded and stored in the `APPLE_CERTIFICATE` secret. During CI, it is decoded into a temporary keychain named `build.keychain` [.github/workflows/build-macos.yml:116-121]().

| Variable | Purpose |
|---|---|
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_PASSWORD` | App-specific password |
| `APPLE_TEAM_ID` | Developer team ID |
| `APPLE_SIGNING_IDENTITY` | Resolved `Developer ID Application: ...` string |

Sources: [.github/workflows/build-macos.yml:109-131](), [.github/workflows/build.yml:440-462]()

### Windows

Windows signing uses DigiCert KeyLocker, a cloud Hardware Security Module (HSM). The flow is:

1. `digicert/ssm-code-signing@v1.1.1` action installs the `smctl` tool [.github/workflows/build-windows.yml:119]().
2. PKCS12 client certificate is decoded from `SM_CLIENT_CERT_FILE_B64` and saved to `D:\Certificate_pkcs12.p12` [.github/workflows/build-windows.yml:85-115]().
3. `smctl windows certsync` syncs the signing certificate to the Windows Certificate Store [.github/workflows/build-windows.yml:150]().
4. `tauri-action` uses a `signCommand` to call `signtool.exe` for each built artifact [.github/workflows/build.yml:593]().

Sources: [.github/workflows/build-windows.yml:74-196](), [.github/workflows/build.yml:241-366]()

---

## Release Workflow

The `release.yml` workflow produces a production release in three sequential jobs:

**Release pipeline diagram**

```mermaid
flowchart TD
    Dispatch["workflow_dispatch\n(manual trigger)"]
    Dispatch --> CR["create-release job\n(ubuntu-latest)"]
    CR --> |"Read tauri.conf.json version\nAuto-increment if tag exists"| TAG["Create GitHub draft release\ngithub.rest.repos.createRelease"]
    TAG --> |"release-id output"| PA["build-all-platforms job\n(matrix: macos-latest, windows-latest)"]
    PA --> |"calls"| BW2["build.yml\nsign-binaries=true"]
    BW2 --> |"tauri-action uploads directly"| GHR["GitHub Release assets\n.dmg / .app.tar.gz / .app.tar.gz.sig\n.msi / .msi.sig / .exe / .exe.sig\nlatest.json"]
    GHR --> SUM["release-summary job\n(list assets, show latest.json)"]
```

**Version auto-increment behavior:** If `tauri.conf.json` reports version `0.1.1` but the tag `v0.1.1` already exists, the workflow iterates through `v0.1.1.1`, `v0.1.1.2`, … up to `v0.1.1.100` [.github/workflows/release.yml:37-64]().

Sources: [.github/workflows/release.yml:1-198]()

---

## `llama-helper` Binary Placement

Tauri requires sidecar binaries to be named with the Rust target triple suffix so it can locate them at runtime. The CI workflows determine the triple and copy accordingly:

- **macOS:** `llama-helper-aarch64-apple-darwin` [.github/workflows/build-macos.yml:145]()
- **Windows:** `llama-helper-x86_64-pc-windows-msvc.exe` [.github/workflows/build-windows.yml:658]()
- **Linux:** `llama-helper-x86_64-unknown-linux-gnu` [.github/workflows/build-linux.yml:197]()

The `SidecarManager::resolve_helper_binary()` function in [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:108-259]() searches for the binary at runtime using strategies like `MEETILY_LLAMA_HELPER` env var override, path relative to the executable, and fuzzy matching in the executable directory.

Sources: [.github/workflows/build.yml:508-561](), [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:108-259]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ACCELERATION_GUIDE.md](.github/workflows/ACCELERATION_GUIDE.md)
- [.github/workflows/README_DEVTEST.md](.github/workflows/README_DEVTEST.md)
- [.github/workflows/WORKFLOWS_OVERVIEW.md](.github/workflows/WORKFLOWS_OVERVIEW.md)
- [.github/workflows/build-devtest.yml](.github/workflows/build-devtest.yml)
- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pr-main-check.yml](.github/workflows/pr-main-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [frontend/build.ps1](frontend/build.ps1)
- [frontend/scripts/load-env.ps1](frontend/scripts/load-env.ps1)
- [frontend/src-tauri/scripts/sign-windows.ps1](frontend/src-tauri/scripts/sign-windows.ps1)
- [frontend/src/components/UpdateCheckProvider.tsx](frontend/src/components/UpdateCheckProvider.tsx)
- [frontend/src/components/UpdateDialog.tsx](frontend/src/components/UpdateDialog.tsx)
- [scripts/inject_transcript.py](scripts/inject_transcript.py)

</details>



This page documents all GitHub Actions workflow files under `.github/workflows/`. It covers trigger conditions, job structure, signing mechanics, artifact retention, and the dependency relationship between workflows. It also covers utility scripts used for database testing and update manifest generation.

---

## Overview

**All workflows in this repository use manual triggers only** (`workflow_dispatch`). There are no push or pull-request-based automatic triggers. Every build is initiated explicitly from the GitHub Actions UI [.github/workflows/WORKFLOWS_OVERVIEW.md:1-6]().

The workflows divide into three categories:

| Category | Files | Purpose |
|---|---|---|
| **Reusable** | `build.yml` | Shared job, called by other workflows via `workflow_call` |
| **Standalone** | `build-macos.yml`, `build-windows.yml`, `build-linux.yml`, `build-devtest.yml` | Single-platform or multi-platform manual builds |
| **Release / Validation** | `release.yml`, `build-test.yml`, `pr-main-check.yml` | Pre-release testing, production release, and version validation |

Sources: [.github/workflows/WORKFLOWS_OVERVIEW.md:1-50]()

---

## Workflow Inventory

| Workflow File | Name | Platforms | Default Signing | Artifact Retention | Primary Use |
|---|---|---|---|---|---|
| `build-devtest.yml` | Build and Test - DevTest | All (parallel) | Off | 14 days | Routine development |
| `build-macos.yml` | Build and Test - macOS | macOS only | Optional | 30 days | macOS-specific dev |
| `build-windows.yml` | Build and Test - Windows | Windows only | Optional | 30 days | Windows-specific dev |
| `build-linux.yml` | Build and Test - Linux | Linux only | Optional | 30 days | Linux package testing |
| `build-test.yml` | Build Test | All | On | 30 days | Pre-release verification |
| `build.yml` | Build | Caller-specified | Caller-specified | 30 days | Reusable building block |
| `release.yml` | Release | macOS + Windows | Required | Permanent | Production release |
| `pr-main-check.yml` | Validation Check | N/A (no build) | N/A | N/A | Version/config validation |

Sources: [.github/workflows/WORKFLOWS_OVERVIEW.md:251-260](), [.github/workflows/build-devtest.yml:1-18](), [.github/workflows/build-test.yml:1-35](), [.github/workflows/release.yml:1-10]()

---

## Workflow Dependency Graph

**Diagram: Workflow Call Graph**

```mermaid
graph TD
    subgraph "Caller Workflows"
        BT["build-test.yml"]
        REL["release.yml"]
    end

    subgraph "Reusable"
        BREUSE["build.yml\n(workflow_call)"]
    end

    subgraph "Standalone (workflow_dispatch)"
        BDEV["build-devtest.yml"]
        BMACOS["build-macos.yml"]
        BWIN["build-windows.yml"]
        BLIN["build-linux.yml"]
        PRCHECK["pr-main-check.yml"]
    end

    BT -->|"uses: ./.github/workflows/build.yml"| BREUSE
    REL -->|"uses: ./.github/workflows/build.yml"| BREUSE
```

Sources: [.github/workflows/build-test.yml:26-35](), [.github/workflows/release.yml:103-112](), [.github/workflows/WORKFLOWS_OVERVIEW.md:235-246]()

---

## Reusable Workflow: `build.yml`

[.github/workflows/build.yml:1-681]() is the shared build definition. It is not triggered directly; it is invoked via `workflow_call` by `build-test.yml` and `release.yml`.

### Inputs

| Input | Type | Default | Description |
|---|---|---|---|
| `platform` | string | required | Runner label (e.g., `macos-latest`, `ubuntu-22.04`) |
| `target` | string | required | Rust target triple (e.g., `aarch64-apple-darwin`) |
| `build-args` | string | `""` | Extra args passed to `tauri build` |
| `release-id` | string | — | GitHub Release ID; when set, uploads to release |
| `asset-prefix` | string | `meetily` | Prefix on uploaded artifact names |
| `sign-binaries` | boolean | `false` | Enable platform code-signing steps |
| `upload-artifacts` | boolean | `false` | Upload artifacts with `actions/upload-artifact` |
| `is-debug-build` | boolean | `false` | Selects `debug` vs `release` Cargo profile |

Sources: [.github/workflows/build.yml:1-46]()

### Step Sequence

**Diagram: `build.yml` Step Sequence**

```mermaid
flowchart TD
    A["checkout\n(actions/checkout@v4)"]
    B["get-version\n(grep tauri.conf.json)"]
    C["determine build-profile\n(debug or release)"]
    D["setup pnpm + node\n(pnpm v8, node 20)"]
    E["setup pnpm cache\n(actions/cache@v4)"]
    F["install Rust stable\n(dtolnay/rust-toolchain)"]
    G["Rust cache\n(swatinem/rust-cache@v2)"]
    H{"Platform?"}
    I["install linux deps\n(apt-get: libwebkit2gtk, libasound2, libopenblas)"]
    J["install Vulkan SDK Windows\n(humbletim/install-vulkan-sdk@v1.2)"]
    K["copy vulkan-1.dll\nto vulkan-runtime/"]
    L["DigiCert setup\n(ssm-code-signing@v1.1.1)"]
    M["Vulkan SDK Ubuntu\n(lunarg apt repo)"]
    N["install frontend deps\n(pnpm install in frontend/)"]
    O["import Apple cert\n(security import)"]
    P["determine build features\n(vulkan / openblas / metal)"]
    Q["build llama-helper sidecar\n(cargo build -p llama-helper)"]
    R["copy llama-helper\nto src-tauri/binaries/"]
    S["cache FFmpeg binary\n(actions/cache@v4)"]
    T["tauri-apps/tauri-action@v0\n(Build with Tauri)"]
    U["upload-artifact\n(platform-conditional)"]

    A --> B --> C --> D --> E --> F --> G --> H
    H -->|windows| J --> K --> L
    H -->|ubuntu| I --> M
    H -->|macos| O
    L --> N
    M --> N
    O --> N
    N --> P --> Q --> R --> S --> T --> U
```

Sources: [.github/workflows/build.yml:52-681]()

### Platform Feature Selection

The `Determine build features` step [.github/workflows/build.yml:483-506]() outputs a `--features` flag based on the runner:

| Platform Pattern | Feature Flag | Backend |
|---|---|---|
| `windows` | `--features vulkan` | Vulkan GPU via whisper-rs |
| `ubuntu` | `--features openblas` | OpenBLAS optimized CPU |
| `macos` | _(none; Metal is default)_ | Metal GPU |

This flag is appended to the `tauri build` invocation alongside `inputs.build-args`.

Sources: [.github/workflows/build.yml:483-507](), [.github/workflows/ACCELERATION_GUIDE.md:40-95]()

### `llama-helper` Sidecar Build

Before calling `tauri-action`, the workflow builds the `llama-helper` Cargo package and copies the resulting binary into `frontend/src-tauri/binaries/` with the Tauri sidecar naming convention (`llama-helper-<target-triple>`).

- **Windows** [.github/workflows/build.yml:508-530](): CPU-only, copies `target/release/llama-helper.exe` → `llama-helper-x86_64-pc-windows-msvc.exe`
- **macOS** [.github/workflows/build.yml:532-561](): compiled with `--features metal`, target triple detected via `rustc -vV`
- **Linux** [.github/workflows/build.yml:532-561](): CPU-only, target set to `x86_64-unknown-linux-gnu`

The FFmpeg binary is separately cached using `actions/cache@v4` keyed on `build.rs` and `build/ffmpeg.rs` hashes [.github/workflows/build.yml:563-567]().

Sources: [.github/workflows/build.yml:508-567]()

### Tauri Action Invocation

The `tauri-apps/tauri-action@v0` step [.github/workflows/build.yml:569-594]() receives:

- **`projectPath: frontend`** — points to the Next.js/Tauri project root
- **`releaseId`** — when provided by `release.yml`, artifacts are uploaded directly to the GitHub release
- **`args`** — combination of caller-supplied `build-args` and the feature flag output

Secrets injected as environment variables during this step:

| Variable | Purpose |
|---|---|
| `TAURI_SIGNING_PRIVATE_KEY` | Ed25519 key for Tauri updater `.sig` files (always required) |
| `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` | Password for above |
| `APPLE_ID`, `APPLE_PASSWORD`, `APPLE_TEAM_ID` | macOS notarization (signing only) |
| `APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD` | macOS code sign cert (signing only) |
| `MEETILY_RSA_PUBLIC_KEY` | License validation key embedded at compile time |
| `SUPABASE_URL`, `SUPABASE_ANON_KEY` | Online license verification config |

Sources: [.github/workflows/build.yml:569-595]()

---

## Standalone Workflows

### `build-macos.yml`

[.github/workflows/build-macos.yml:1-282]() — targets `aarch64-apple-darwin` (Apple Silicon only, no Intel).

**Trigger inputs:**

| Input | Type | Default |
|---|---|---|
| `build-type` | choice (`debug`/`release`) | `release` |
| `sign-build` | boolean | `true` |
| `upload-artifacts` | boolean | `true` |

**Signing flow** (when `sign-build == true`) [.github/workflows/build-macos.yml:109-131]():
1. Decode `APPLE_CERTIFICATE` (base64) → `certificate.p12`
2. Create temporary keychain `build.keychain` with `security create-keychain`
3. Import certificate with `security import`, set partition list for `codesign`
4. Capture `CERT_ID` from `security find-identity` for use in the Tauri action

**Post-build verification** [.github/workflows/build-macos.yml:203-239]():
- `codesign --verify --deep --strict` on the `.app` bundle
- `spctl -a -vvv` to verify Gatekeeper acceptance (notarization)
- Separate signature check on the `.dmg`

**Artifacts uploaded** [.github/workflows/build-macos.yml:241-251](): `*.dmg`, `*.app`, `*.app.tar.gz`, `*.app.tar.gz.sig` — retained 30 days.

Sources: [.github/workflows/build-macos.yml:1-282]()

---

### `build-windows.yml`

[.github/workflows/build-windows.yml:1-732]() — targets `x86_64-pc-windows-msvc`.

**Trigger inputs:**

| Input | Type | Default |
|---|---|---|
| `build-type` | choice (`debug`/`release`) | `release` |
| `sign-build` | boolean | `true` |
| `test-signing` | boolean | `false` |
| `upload-artifacts` | boolean | `true` |

**Vulkan setup** [.github/workflows/build-windows.yml:509-582]():
1. `humbletim/install-vulkan-sdk@v1.2` installs SDK v1.4.309.0
2. Verification step checks for `Bin/glslc.exe`, `Lib/vulkan-1.lib`, `Include/`
3. Sets `Vulkan_LIBRARY`, `Vulkan_INCLUDE_DIR`, `VK_SDK_PATH` environment variables
4. Copies `vulkan-1.dll` to `frontend/src-tauri/vulkan-runtime/` for app bundling

**DigiCert KeyLocker signing** (when `sign-build == true`) [.github/workflows/build-windows.yml:74-199]():
1. Decode `SM_CLIENT_CERT_FILE_B64` → `D:\Certificate_pkcs12.p12`
2. Install `digicert/ssm-code-signing@v1.1.1` (installs `smctl`)
3. Retrieve keypair alias via `smctl keypair ls` (pattern `key_\d+`)
4. Sync certificate to Windows Certificate Store: `smctl windows certsync --keypair-alias <alias>`
5. Export `DIGICERT_KEYPAIR_ALIAS` for Tauri's `signCommand` in `tauri.conf.json`

**Optional pre-build signing test** [.github/workflows/build-windows.yml:246-472]() (when `test-signing == true`):
- Compiles a minimal C# executable with `dotnet publish`
- Signs it using `frontend/src-tauri/scripts/sign-windows.ps1`
- Verifies signature status via `Get-AuthenticodeSignature`
- Verifies timestamp certificate presence

**Build command** [.github/workflows/build-windows.yml:669-684]():
```
--target x86_64-pc-windows-msvc --features vulkan
```

**Artifacts uploaded** [.github/workflows/build-windows.yml:691-701](): `*.msi`, `*.msi.sig`, `*.exe` (NSIS), `*.exe.sig` — retained 30 days.

Sources: [.github/workflows/build-windows.yml:1-732]()

---

### `build-linux.yml`

[.github/workflows/build-linux.yml:1-347]() — targets `x86_64-unknown-linux-gnu`.

**Trigger inputs:**

| Input | Type | Default |
|---|---|---|
| `build-type` | choice (`debug`/`release`) | `release` |
| `ubuntu-version` | choice (`ubuntu-22.04`/`ubuntu-24.04`) | `ubuntu-22.04` |
| `bundle-type` | choice (`deb`/`appimage`/`rpm`/`all`) | `all` |
| `sign-build` | boolean | `true` |
| `upload-artifacts` | boolean | `true` |

**Platform-specific system dependencies:**

| Ubuntu version | Packages |
|---|---|
| 22.04 | `libwebkit2gtk-4.1-dev`, `libasound2-dev`, `libopenblas-dev`, `libx11-dev`, etc. |
| 24.04 | Same plus pinned `libwebkit2gtk-4.1-0=2.44.0-2`, `libjavascriptcoregtk-4.1-*` |

**Bundle type routing** [.github/workflows/build-linux.yml:88-106]():
- `ubuntu-22.04` defaults to `deb`
- `ubuntu-24.04` defaults to `appimage,rpm`
- Individual selections override the default

**Build command** [.github/workflows/build-linux.yml:201-215]():
```
--target x86_64-unknown-linux-gnu --features openblas
```

**AppImage post-processing** [.github/workflows/build-linux.yml:222-265](): After Tauri builds the AppImage, the workflow extracts it, deletes bundled `libwayland-client.so*` files (which conflict with host system libraries), and repackages using `appimagetool-x86_64.AppImage`.

**Verification steps** [.github/workflows/build-linux.yml:267-304]():
- DEB: `dpkg-deb --info` and `--contents`
- RPM: `rpm -qip`
- AppImage: `--appimage-help`

**Artifacts** [.github/workflows/build-linux.yml:306-315](): `*.deb`, `*.AppImage`, `*.rpm` — retained 30 days.

Sources: [.github/workflows/build-linux.yml:1-347]()

---

### `build-devtest.yml`

[.github/workflows/build-devtest.yml:1-500]() — builds all four platform/OS combinations in parallel using a job matrix. Intended for routine development; signing is off by default.

**Matrix:**

| `platform` | `target` | Output format |
|---|---|---|
| `macos-latest` | `aarch64-apple-darwin` | DMG, app |
| `windows-latest` | `x86_64-pc-windows-msvc` | MSI, NSIS |
| `ubuntu-22.04` | `x86_64-unknown-linux-gnu` | DEB |
| `ubuntu-24.04` | `x86_64-unknown-linux-gnu` | AppImage, RPM |

Unlike `build-test.yml`, this workflow does **not** call `build.yml`; all steps are inlined directly. It includes the same DigiCert and Apple signing setup when `sign-build == true`, but skips signing by default for speed.

**Artifact retention:** 14 days (shorter than other workflows).

**Artifact naming pattern:** `meetily-devtest-<platform-name>-<target>-<version>`

Sources: [.github/workflows/build-devtest.yml:1-50](), [.github/workflows/build-devtest.yml:471-488]()

---

## Release Workflow: `release.yml`

[.github/workflows/release.yml:1-198]() orchestrates production releases in three sequential jobs.

**Diagram: `release.yml` Job Sequence**

```mermaid
flowchart LR
    subgraph "Job 1: create-release"
        CR1["checkout (fetch-depth: 0)"]
        CR2["get version from\nfrontend/src-tauri/tauri.conf.json"]
        CR3["auto-increment version\nif tag vX.Y.Z exists"]
        CR4["github.rest.repos.createRelease\n(draft: true, generate_release_notes: true)"]
        CR1 --> CR2 --> CR3 --> CR4
    end

    subgraph "Job 2: build-all-platforms (matrix)"
        BP["calls build.yml\n(macos-latest + windows-latest)\nsign-binaries: true\nupload-artifacts: false\nrelease-id: set"]
    end

    subgraph "Job 3: release-summary"
        RS1["list release assets via gh api"]
        RS2["download latest.json from release"]
        RS3["print summary + next steps"]
        RS1 --> RS2 --> RS3
    end

    CR4 -->|"release-id output"| BP
    BP --> RS1
```

Sources: [.github/workflows/release.yml:11-198]()

### Version Auto-Increment Logic

[.github/workflows/release.yml:29-67]() implements the following:

1. Read `BASE_VERSION` from `frontend/src-tauri/tauri.conf.json`
2. Run `git fetch --tags`
3. If `v<BASE_VERSION>` tag does not exist → use `BASE_VERSION`
4. If it does exist → iterate suffixes `.1`, `.2`, ... up to `.100` to find the next unused tag
5. Error if all 100 suffixes are taken (manual `tauri.conf.json` update required)

This means a base version of `0.1.1` would produce tags `v0.1.1`, `v0.1.1.1`, `v0.1.1.2`, and so on.

### Release Platform Scope

The `release.yml` matrix [.github/workflows/release.yml:92-112]() includes only:
- `macos-latest` → `aarch64-apple-darwin`
- `windows-latest` → `x86_64-pc-windows-msvc`

Linux is **excluded** from production releases. Use `build-linux.yml` for Linux testing.

### Tauri Auto-Updater Manifest

When `tauri-action` uploads artifacts to a GitHub release with a valid `releaseId`, it automatically generates and attaches `latest.json`. This manifest is consumed by the Tauri auto-updater on end-user machines to detect new versions.

Sources: [.github/workflows/release.yml:86-113](), [.github/workflows/WORKFLOWS_OVERVIEW.md:131-163]()

---

## Utility Scripts

The `scripts/` directory contains Python and JavaScript utilities for database manipulation and updater testing.

### Database Testing: `inject_transcript.py`

`scripts/inject_transcript.py` is a Python utility used to populate the Meetily SQLite database with transcript data from a CSV file. This is primarily used for testing UI behavior (like virtualization and summary generation) without requiring a real audio recording.

**Key Functions:**
- `get_default_db_path()` [scripts/inject_transcript.py:29-44](): Automatically detects the `meeting_minutes.sqlite` path based on the OS (macOS: `Application Support/Meetily`, Windows: `AppData/Roaming/Meetily`, Linux: `.config/Meetily`).
- `estimate_duration(text)` [scripts/inject_transcript.py:47-57](): Estimates segment duration based on a 150 words-per-minute rate (~0.4s/word).
- `inject_meeting(...)` [scripts/inject_transcript.py:117-180](): Executes a SQL transaction to insert a new entry into the `meetings` table and multiple entries into the `transcripts` table with generated UUIDs.

**Usage:**
```bash
python scripts/inject_transcript.py --csv test_data.csv --title "Simulated Meeting"
```

Sources: [scripts/inject_transcript.py:1-240]()

### Updater Manifest Generation

The repository uses scripts to handle the Tauri update lifecycle.
- `generate-update-manifest-github.js`: Used within CI/CD to generate the `latest.json` manifest required by the Tauri updater. It maps release assets (DMG, tar.gz, MSI, etc.) to their respective download URLs and signature strings.
- `test-update-locally.js`: Allows developers to test the auto-update flow on a local machine by simulating a manifest server.

---

## Code Signing: Secrets Reference

All signing-related secrets must be configured in repository settings before any signing step can succeed.

### macOS Signing Secrets

| Secret | Description |
|---|---|
| `APPLE_CERTIFICATE` | Developer ID Application certificate (base64-encoded `.p12`) |
| `APPLE_CERTIFICATE_PASSWORD` | Password for the `.p12` file |
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_PASSWORD` | App-specific password for notarization |
| `APPLE_TEAM_ID` | Apple Developer Team ID |
| `KEYCHAIN_PASSWORD` | Temporary keychain password (arbitrary; used only during CI run) |

### Windows Signing Secrets (DigiCert KeyLocker)

| Secret | Description |
|---|---|
| `SM_HOST` | DigiCert KeyLocker host URL |
| `SM_API_KEY` | DigiCert API key |
| `SM_CLIENT_CERT_FILE_B64` | Client certificate for KeyLocker auth (base64-encoded PKCS12) |
| `SM_CLIENT_CERT_PASSWORD` | Password for the client cert |
| `SM_CODE_SIGNING_CERT_SHA1_HASH` | SHA1 thumbprint of the code-signing certificate |

Sources: [.github/workflows/WORKFLOWS_OVERVIEW.md:277-303](), [.github/workflows/build.yml:571-590]()

---

## Caching Strategy

Each workflow applies caching at multiple levels to minimize build times:

| Cache | Action | Key |
|---|---|---|
| pnpm store | `actions/cache@v4` | `{runner.os}-pnpm-store-{hash(pnpm-lock.yaml)}` |
| Rust build artifacts | `swatinem/rust-cache@v2` | `{platform}-{target}-vulkan-v2` |
| FFmpeg binary | `actions/cache@v4` | `{runner.os}-ffmpeg-{hash(build.rs, build/ffmpeg.rs)}` |
| Vulkan SDK (Windows) | `humbletim/install-vulkan-sdk@v1.2` | SDK version |

The `swatinem/rust-cache@v2` step uses `workspaces: ". -> target"` to cache the Cargo target directory at the workspace root [.github/workflows/build.yml:110-115]().

Sources: [.github/workflows/build.yml:96-114](), [.github/workflows/build.yml:563-567](), [.github/workflows/build-windows.yml:503-513]()

---

# Page: GPU-Accelerated Builds

# GPU-Accelerated Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/build-gpu.bat](frontend/build-gpu.bat)
- [frontend/build-gpu.ps1](frontend/build-gpu.ps1)
- [frontend/build-gpu.sh](frontend/build-gpu.sh)
- [frontend/build.bat](frontend/build.bat)
- [frontend/dev-gpu.bat](frontend/dev-gpu.bat)
- [frontend/dev-gpu.ps1](frontend/dev-gpu.ps1)
- [frontend/dev-gpu.sh](frontend/dev-gpu.sh)
- [frontend/scripts/auto-detect-gpu.js](frontend/scripts/auto-detect-gpu.js)
- [frontend/scripts/tauri-auto.js](frontend/scripts/tauri-auto.js)
- [frontend/src-tauri/src/summary/summary_engine/sidecar.rs](frontend/src-tauri/src/summary/summary_engine/sidecar.rs)
- [frontend/src-tauri/src/whisper_engine/parallel_processor.rs](frontend/src-tauri/src/whisper_engine/parallel_processor.rs)

</details>



This page documents how Meetily detects available GPU hardware at build time, selects the correct feature flags, compiles the `llama-helper` sidecar binary with GPU acceleration, and stages the result for Tauri to bundle. It covers the detection script, platform-specific build scripts, the `llama-helper` Cargo feature flags, and the binary naming convention Tauri requires.

For information about what the `llama-helper` sidecar does at runtime (spawning, IPC protocol, idle timeout), see [5.2](). For the CI/CD workflows that invoke these build scripts in automation, see [8.1]().

---

## Overview

The `llama-helper` crate wraps `llama-cpp-2`, which must be compiled against a GPU backend chosen at compile time via Cargo feature flags. The build tooling automates the three steps required before Tauri can produce a distributable bundle:

1.  **Detect** the GPU backend available on the current machine.
2.  **Compile** `llama-helper` with the matching Cargo feature.
3.  **Stage** the compiled binary into `frontend/src-tauri/binaries/` using Tauri's required naming convention.

The overall flow is the same on all platforms; the difference is the script used.

---

## GPU Feature Flags

The `llama-helper` crate declares optional features that map directly to `llama-cpp-2` backends.

**`llama-helper/Cargo.toml`** [llama-helper/Cargo.toml:13-17]()

| Feature | `llama-cpp-2` flag | Hardware target |
| :--- | :--- | :--- |
| `metal` | `llama-cpp-2/metal` | Apple Silicon / Intel Mac GPU |
| `cuda` | `llama-cpp-2/cuda` | NVIDIA GPU via CUDA Toolkit |
| `vulkan` | `llama-cpp-2/vulkan` | AMD / Intel GPU via Vulkan SDK |
| `hipblas` | `llama-cpp-2/hipblas` | AMD GPU via ROCm (Linux) |
| *(none)* | *(none)* | CPU-only (default) |

The `default` feature set is empty, meaning an unadorned `cargo build` produces a CPU-only binary. All GPU acceleration is opt-in.

**Sources:** [llama-helper/Cargo.toml:13-17]()

---

## GPU Detection: `auto-detect-gpu.js`

All build scripts delegate hardware detection to `frontend/scripts/auto-detect-gpu.js`. This Node.js script inspects the current system and writes a single feature string to stdout.

| Script output | Meaning |
| :--- | :--- |
| `coreml` | macOS Apple Silicon (translates to `metal` for llama-helper) |
| `metal` | macOS Intel with Metal-capable GPU |
| `cuda` | NVIDIA GPU with CUDA Toolkit/NVCC present |
| `hipblas` | AMD GPU with ROCm/HIPCC present (Linux) |
| `vulkan` | GPU with Vulkan SDK and `BLAS_INCLUDE_DIRS` present |
| `openblas` | CPU-only with OpenBLAS optimization |
| `null` | No compatible acceleration found |

The output is captured into the `TAURI_GPU_FEATURE` environment variable. If `TAURI_GPU_FEATURE` is already set, detection is skipped.

**CoreML → Metal translation.** `llama-cpp-2` does not support CoreML (that backend is specific to `whisper-rs`). When the detector returns `coreml`, the build scripts substitute `metal` for the sidecar build:

[frontend/build-gpu.sh:111-116]()
[frontend/dev-gpu.sh:103-109]()

**Sources:** [frontend/scripts/auto-detect-gpu.js:19-86](), [frontend/build-gpu.sh:68-82](), [frontend/dev-gpu.sh:67-81](), [frontend/build-gpu.bat:119-127](), [frontend/scripts/tauri-auto.js:19-35]()

---

## Build Script Inventory

| Script | Platform | Cargo profile | Tauri command |
| :--- | :--- | :--- | :--- |
| `frontend/build-gpu.sh` | Linux / macOS | `--release` | `tauri:build` |
| `frontend/dev-gpu.sh` | Linux / macOS | *(debug)* | `tauri:dev` |
| `frontend/build-gpu.bat` | Windows (cmd) | `--release` | `tauri:build` |
| `frontend/dev-gpu.bat` | Windows (cmd) | *(debug)* | `tauri:dev` |
| `frontend/build-gpu.ps1` | Windows (PS) | `--release` | `tauri:build:vulkan` |
| `frontend/dev-gpu.ps1` | Windows (PS) | *(debug)* | `tauri:dev:vulkan` |
| `frontend/scripts/tauri-auto.js` | All (Node) | Variable | `tauri dev` or `tauri build` |

**Sources:** [frontend/build-gpu.sh:1-189](), [frontend/dev-gpu.sh:1-171](), [frontend/build-gpu.bat:1-212](), [frontend/dev-gpu.bat:1-210](), [frontend/build-gpu.ps1:1-75](), [frontend/dev-gpu.ps1:1-60](), [frontend/scripts/tauri-auto.js:1-65]()

---

## Step-by-Step Build Flow

The diagram below maps each logical step to the script or tool that implements it.

**Diagram: GPU-Accelerated Build Pipeline**

```mermaid
flowchart TD
    A["Invoke build-gpu.sh / build-gpu.bat"] --> B["auto-detect-gpu.js\noutputs TAURI_GPU_FEATURE"]
    B --> C{"TAURI_GPU_FEATURE\nValue?"}
    C -->|"coreml"| D["Translate to 'metal'\n(llama-cpp-2 limitation)"]
    C -->|"cuda / metal / vulkan / hipblas"| E["Use as-is"]
    C -->|"none / null"| F["No --features flag\n(CPU-only build)"]
    D --> G["cargo build --release\n--features metal\nin llama-helper/"]
    E --> G2["cargo build --release\n--features cuda|vulkan|hipblas\nin llama-helper/"]
    F --> G3["cargo build --release\nin llama-helper/"]
    G --> H["rustc -vV\nextract TARGET_TRIPLE"]
    G2 --> H
    G3 --> H
    H --> I["Copy binary to\nsrc-tauri/binaries/\nllama-helper-TARGET_TRIPLE"]
    I --> J["pnpm tauri:build\n(bundles sidecar)"]
```

**Sources:** [frontend/build-gpu.sh:91-170](), [frontend/build-gpu.bat:129-186](), [frontend/dev-gpu.sh:83-163]()

---

## Binary Naming Convention

Tauri requires sidecar binaries to be named with the host target triple appended. The build scripts implement this by:

1.  Querying `rustc -vV` and extracting the `host:` field as `TARGET_TRIPLE` [frontend/build-gpu.sh:133-134]().
2.  Staging the binary in `src-tauri/binaries/` with the format `llama-helper-{TARGET_TRIPLE}` [frontend/build-gpu.sh:144-148]().

Old binaries in the destination directory are deleted before copying to ensure only the latest version is bundled [frontend/build-gpu.sh:141]().

**Sources:** [frontend/build-gpu.sh:129-163](), [frontend/build-gpu.bat:155-186]()

---

## Runtime Binary Resolution

At application startup, `SidecarManager::resolve_helper_binary()` in `sidecar.rs` locates the binary using this precedence chain:

**Diagram: SidecarManager Binary Resolution**

```mermaid
flowchart TD
    Start["SidecarManager::resolve_helper_binary()"] --> Env["1. Check MEETILY_LLAMA_HELPER\nenvironment variable"]
    Env -->|"Found"| Found1["Return path"]
    Env -->|"Not Set"| ExeDir["2. Probe directory of\ncurrent_exe()\nMatch: llama-helper-TARGET_TRIPLE"]
    ExeDir -->|"Found"| Found2["Return path"]
    ExeDir -->|"Not Found"| Fuzzy["3. Fuzzy match in exe dir\n(starts_with 'llama-helper')"]
    Fuzzy -->|"Found"| Found3["Return path"]
    Fuzzy -->|"Not Found"| ResDir["4. Check RESOURCE_DIR\n(bundled resources)"]
    ResDir -->|"Found"| Found4["Return path"]
    ResDir -->|"Not Found"| Err["Return Err:\nbinary not found"]
```

The target triple used during resolution is determined by compile-time `cfg` attributes for each supported platform [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:127-147]().

**Sources:** [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:107-259]()

---

## `tauri-auto.js`: npm Script Integration

`frontend/scripts/tauri-auto.js` is the entry point called by npm/pnpm scripts. It accepts `dev` or `build` as an argument, runs `auto-detect-gpu.js` internally, and constructs the `tauri` CLI invocation with the appropriate `--features` flag [frontend/scripts/tauri-auto.js:50-57]().

For Linux + CUDA, the script also sets specific CMake environment variables before invoking Cargo:

| Variable | Value | Purpose |
| :--- | :--- | :--- |
| `CMAKE_CUDA_ARCHITECTURES` | `75` | NVIDIA Turing architecture minimum |
| `CMAKE_CUDA_STANDARD` | `17` | C++ standard for CUDA code |
| `CMAKE_POSITION_INDEPENDENT_CODE` | `ON` | Required for shared library linking |

**Sources:** [frontend/scripts/tauri-auto.js:1-65](), [frontend/build-gpu.sh:18-23](), [frontend/dev-gpu.sh:18-23]()

---

## Windows-Specific Environment Setup

The Windows batch scripts (`build-gpu.bat`, `dev-gpu.bat`) include extra environment preparation:

*   **`LIBCLANG_PATH`** is set to `C:\Program Files\LLVM\bin` for `whisper-rs-sys` [frontend/build-gpu.bat:40-40]().
*   **Visual Studio environment** is configured by trying `vcvars64.bat` across multiple VS 2022/2019 editions (Build Tools, Community, Professional, Enterprise) [frontend/build-gpu.bat:43-75]().
*   **`LIB` and `INCLUDE`** are explicitly set for MSVC and Windows SDK paths if `vcvars64.bat` configuration is insufficient [frontend/build-gpu.bat:49-51]().

**Sources:** [frontend/build-gpu.bat:39-80](), [frontend/dev-gpu.bat:39-80]()

---

## Feature Selection Summary

```mermaid
flowchart LR
    macos_arm["macOS Apple Silicon"] --> coreml_out["auto-detect: coreml"]
    macos_intel["macOS Intel"] --> metal_out["auto-detect: metal"]
    coreml_out --> translate["Translate to 'metal'"]
    translate --> metal_feat["cargo --features metal"]
    metal_out --> metal_feat

    linux_nvidia["Linux + NVIDIA GPU\n+ CUDA Toolkit"] --> cuda_out["auto-detect: cuda"]
    cuda_out --> cuda_feat["cargo --features cuda\n+ CMAKE flags"]

    linux_amd["Linux + AMD GPU\n+ ROCm"] --> hip_out["auto-detect: hipblas"]
    hip_out --> hip_feat["cargo --features hipblas"]

    no_gpu["No compatible GPU"] --> none_out["auto-detect: null / none"]
    none_out --> cpu_feat["cargo build\n(CPU-only)"]
```

**Sources:** [llama-helper/Cargo.toml:13-17](), [frontend/build-gpu.sh:100-118](), [frontend/build-gpu.bat:119-142](), [frontend/scripts/tauri-auto.js:43-58]()

---

# Page: Legacy FastAPI Backend

# Legacy FastAPI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CLAUDE.md](CLAUDE.md)
- [backend/.gitignore](backend/.gitignore)
- [backend/API_DOCUMENTATION.md](backend/API_DOCUMENTATION.md)
- [backend/README.md](backend/README.md)
- [backend/SCRIPTS_DOCUMENTATION.md](backend/SCRIPTS_DOCUMENTATION.md)
- [backend/app/db.py](backend/app/db.py)
- [backend/app/main.py](backend/app/main.py)
- [backend/app/transcript_processor.py](backend/app/transcript_processor.py)
- [backend/build_whisper.cmd](backend/build_whisper.cmd)
- [backend/build_whisper.sh](backend/build_whisper.sh)
- [backend/clean_start_backend.sh](backend/clean_start_backend.sh)
- [backend/download-ggml-model.cmd](backend/download-ggml-model.cmd)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/set_env.sh](backend/set_env.sh)
- [backend/start_with_output.ps1](backend/start_with_output.ps1)
- [backend/temp.env](backend/temp.env)
- [frontend/API.md](frontend/API.md)
- [frontend/README.md](frontend/README.md)

</details>



This page documents the standalone Python backend located in the `backend/` directory. It is an **archived, self-contained variant** of the Meetily server that predates the primary Tauri/Rust application. It runs as a separate HTTP service (port 5167) alongside a companion `whisper-server` (port 8178).

Meetily no longer uses this backend as the supported application path. The current application is a self-contained Tauri desktop app where local transcription, storage, and summary workflows are handled by the bundled desktop app rather than a separate FastAPI service [backend/README.md:6-15]().

---

## System Overview

The legacy backend consists of two cooperating processes:

| Process | Port | Technology | Role |
|---|---|---|---|
| FastAPI app (`main.py`) | 5167 | Python / uvicorn | Meeting management, LLM orchestration, storage |
| whisper-server | 8178 | C++ (whisper.cpp) | Real-time audio transcription via HTTP |

The FastAPI app manages all persistent state in a local SQLite file (`meeting_minutes.db`). LLM calls for summarization are dispatched to external providers (Ollama, Claude, Groq, OpenAI) via the `TranscriptProcessor`.

**Legacy System Entity Mapping:**

```mermaid
flowchart TD
    Client["HTTP Client (Next.js Dev Server)"]
    
    subgraph FastAPI_Process ["FastAPI Process (port 5167)"]
        MainApp["main.py (FastAPI)"]
        SP["SummaryProcessor"]
        TP["TranscriptProcessor"]
        DBM["DatabaseManager (db.py)"]
        SV["SchemaValidator"]
    end

    subgraph External_Inference ["Inference Services"]
        WS["whisper-server (port 8178)"]
        Ollama["Ollama API"]
        LLM["External LLM APIs (OpenAI/Groq)"]
    end

    DB_File[("meeting_minutes.db")]

    Client -->|"REST API"| MainApp
    MainApp --> SP
    SP --> TP
    TP --> Ollama
    TP --> LLM
    MainApp --> DBM
    DBM --> SV
    DBM -.->|"aiosqlite"| DB_File
    Client -->|"Inference Request"| WS
```
Sources: [backend/app/main.py:37-54](), [backend/app/db.py:20-25](), [backend/README.md:29-31]()

---

## FastAPI Application (`main.py`)

The application entry point is [backend/app/main.py](), instantiated as a FastAPI app with wide CORS permissions for development [backend/app/main.py:37-51]().

### Core Components
- **`DatabaseManager`**: A global instance used for meeting management and persistence [backend/app/main.py:54]().
- **`SummaryProcessor`**: A thread-safe handler for processing summaries [backend/app/main.py:110-121](). It initializes the `TranscriptProcessor` [backend/app/main.py:117]().

### Data Models (Pydantic)
The backend defines several models for structured communication:
- `Transcript`: Represents a segment with text and `audio_start_time`/`audio_end_time` [backend/app/main.py:57-64]().
- `SaveTranscriptRequest`: Used to persist transcript segments and meeting folder paths [backend/app/main.py:84-88]().
- `TranscriptRequest`: Defines the parameters for summarization, including `chunk_size`, `overlap`, and `custom_prompt` [backend/app/main.py:100-108]().

Sources: [backend/app/main.py:37-121]()

---

## Summary and Transcript Processing

The summarization logic is split between a background task coordinator and a provider-specific processor.

### `TranscriptProcessor`
Located in `backend/app/transcript_processor.py`, this class handles the logic for:
1.  **Chunking**: Splitting large transcripts into manageable segments based on `chunk_size` and `overlap` [backend/app/main.py:129-141]().
2.  **Provider Routing**: Dispatching chunks to providers like `ollama`, `groq`, `openai`, or `anthropic` [backend/app/main.py:89-98]().

### Background Task Flow
When a user requests a summary via `POST /process-transcript`, the following flow occurs:
1.  The endpoint creates a process entry in the database with status `PENDING` [backend/app/main.py:482]().
2.  A FastAPI `BackgroundTasks` is triggered, calling `process_transcript_background` [backend/app/main.py:494-500]().
3.  The task iterates through chunks, calls the LLM, and aggregates results (Action Items, Key Points, Summary) [backend/app/main.py:284-441]().
4.  Upon completion, the `summary_processes` table is updated with the final JSON result [backend/app/main.py:452-458]().

Sources: [backend/app/main.py:123-156](), [backend/app/main.py:245-458]()

---

## Data Layer (`db.py`)

The `DatabaseManager` handles all SQLite interactions using `aiosqlite` for asynchronous operations [backend/app/db.py:1]().

### Schema and Migrations
The database is initialized via `_legacy_init_db`, which creates the following core tables:
- `meetings`: Stores `id`, `title`, and `folder_path` [backend/app/db.py:51-59]().
- `transcripts`: Stores segments linked to `meeting_id` with timing data [backend/app/db.py:69-83]().
- `summary_processes`: Tracks AI processing status (PENDING, completed, error) and stores the `result` [backend/app/db.py:100-115]().
- `settings` / `transcript_settings`: Stores API keys for various providers [backend/app/db.py:132-157]().

The manager includes `ALTER TABLE` logic to migrate older schemas, such as adding the `folder_path` column to existing installations [backend/app/db.py:61-66]().

### Schema Validation
A `SchemaValidator` class is utilized during initialization to ensure database integrity before the API starts accepting requests [backend/app/db.py:25-37]().

Sources: [backend/app/db.py:20-159]()

---

## Execution and Tooling

### Startup Scripts
- **`clean_start_backend.sh`**: A comprehensive bash script for macOS/Linux that checks for existing processes, allows model selection (e.g., `small`, `base`, `large-v3-turbo`), downloads missing GGML models, and starts both the `whisper-server` and the FastAPI app [backend/clean_start_backend.sh:1-248]().
- **`start_with_output.ps1`**: The PowerShell equivalent for Windows environments, managing process termination and directory setup [backend/start_with_output.ps1:1-38]().

### Build Process
The `build_whisper.sh` script automates the compilation of the `whisper.cpp` server:
1.  Updates git submodules [backend/build_whisper.sh:42]().
2.  Copies custom server files into the `whisper.cpp` examples directory [backend/build_whisper.sh:58]().
3.  Compiles the binary using `cmake` and `make` [backend/build_whisper.sh:73-76]().
4.  Packages the binary, models, and a `run-server.sh` script into a `whisper-server-package` directory [backend/build_whisper.sh:81-99]().

Sources: [backend/clean_start_backend.sh:171-248](), [backend/build_whisper.sh:39-99](), [backend/start_with_output.ps1:1-38]()

---

## Comparison with Tauri Backend

The legacy backend represents a decoupled architecture, whereas the current Meetily app is integrated.

| Feature | Legacy Backend (`/backend`) | Current Tauri Backend (`/frontend/src-tauri`) |
|---|---|---|
| **Language** | Python (FastAPI) | Rust |
| **ASR Engine** | Standalone `whisper-server` (C++) | Embedded `WhisperEngine` (Rust) |
| **LLM Orchestration** | `pydantic-ai` Agents | `llama-helper` Sidecar & Rust Clients |
| **IPC** | REST API (HTTP) | Tauri Commands / Events |
| **Deployment** | Docker / Manual Scripts | Single Binary Executable |

Sources: [backend/README.md:6-15](), [CLAUDE.md:7-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/custom.png](docs/custom.png)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/src/audio/audio_processing.rs](frontend/src-tauri/src/audio/audio_processing.rs)
- [frontend/src-tauri/src/audio/pipeline.rs](frontend/src-tauri/src/audio/pipeline.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs](frontend/src-tauri/src/audio/recording_commands.rs)
- [frontend/src-tauri/src/audio/recording_manager.rs](frontend/src-tauri/src/audio/recording_manager.rs)
- [frontend/src-tauri/src/audio/recording_saver.rs](frontend/src-tauri/src/audio/recording_saver.rs)
- [frontend/src-tauri/src/audio/transcription/worker.rs](frontend/src-tauri/src/audio/transcription/worker.rs)
- [frontend/src-tauri/src/summary/processor.rs](frontend/src-tauri/src/summary/processor.rs)
- [frontend/src-tauri/src/summary/service.rs](frontend/src-tauri/src/summary/service.rs)
- [frontend/src-tauri/src/summary/summary_engine/models.rs](frontend/src-tauri/src/summary/summary_engine/models.rs)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [frontend/src/components/About.tsx](frontend/src/components/About.tsx)
- [frontend/src/components/AnalyticsConsentSwitch.tsx](frontend/src/components/AnalyticsConsentSwitch.tsx)
- [frontend/src/components/AnalyticsDataModal.tsx](frontend/src/components/AnalyticsDataModal.tsx)
- [frontend/src/components/AnalyticsProvider.tsx](frontend/src/components/AnalyticsProvider.tsx)
- [frontend/src/components/ConfidenceIndicator.tsx](frontend/src/components/ConfidenceIndicator.tsx)
- [frontend/src/components/LanguagePickerPopover.tsx](frontend/src/components/LanguagePickerPopover.tsx)
- [frontend/src/components/MeetingDetails/SummaryPanel.tsx](frontend/src/components/MeetingDetails/SummaryPanel.tsx)
- [frontend/src/components/Sidebar/index.tsx](frontend/src/components/Sidebar/index.tsx)
- [frontend/src/components/SummaryLanguageSettings.tsx](frontend/src/components/SummaryLanguageSettings.tsx)
- [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx](frontend/src/components/onboarding/steps/DownloadProgressStep.tsx)
- [frontend/src/components/shared/DownloadProgressToast.tsx](frontend/src/components/shared/DownloadProgressToast.tsx)
- [frontend/src/contexts/OnboardingContext.tsx](frontend/src/contexts/OnboardingContext.tsx)
- [frontend/src/hooks/meeting-details/useSummaryGeneration.ts](frontend/src/hooks/meeting-details/useSummaryGeneration.ts)
- [frontend/src/hooks/useRecentLanguages.ts](frontend/src/hooks/useRecentLanguages.ts)
- [frontend/src/lib/onboarding-summary-model.ts](frontend/src/lib/onboarding-summary-model.ts)
- [frontend/src/lib/summary-languages.ts](frontend/src/lib/summary-languages.ts)
- [frontend/tests/lib/onboarding-summary-model.test.mjs](frontend/tests/lib/onboarding-summary-model.test.mjs)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural patterns used within Meetily. It serves as a technical reference for onboarding engineers to navigate the intersection of audio digital signal processing (DSP), machine learning inference, and the Tauri/Rust application architecture.

## Audio & DSP Terminology

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **VAD** | Voice Activity Detection. The process of detecting human speech. Meetily uses `silero-rs` for segmentation. | [frontend/src-tauri/src/audio/pipeline.rs:14-14]() |
| **LUFS** | Loudness Units relative to Full Scale. Standard for perceived loudness. Targeted via `LoudnessNormalizer`. | [frontend/src-tauri/src/audio/pipeline.rs:13-13]() |
| **Ring Buffer** | A circular data structure (`AudioMixerRingBuffer`) used to synchronize audio streams from Mic and System. | [frontend/src-tauri/src/audio/pipeline.rs:18-23]() |
| **Soft Scaling** | Proportional scaling used in `ProfessionalAudioMixer` to combine audio streams without hard clipping. | [frontend/src-tauri/src/audio/pipeline.rs:159-164]() |
| **Resampling** | Changing sample rates. Meetily uses the `rubato` library for high-quality sinc interpolation. | [frontend/src-tauri/src/audio/pipeline.rs:9-9]() |
| **RNNoise** | Neural noise suppression. Implemented via the `nnnoiseless` crate to clean microphone input. | [frontend/src-tauri/Cargo.toml:96-97]() |

### Audio Pipeline Data Flow

The following diagram bridges high-level audio concepts to the specific Rust structs responsible for processing.

**Audio Processing Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Capture"]
        B["Mixing"]
        C["Noise Cleanup"]
        D["Speech Detection"]
        E["Persistence"]
    end

    subgraph "Code Entity Space"
        A1["AudioCapture (CPAL/ScreenCaptureKit)"]
        B1["AudioMixerRingBuffer"]
        C1["NoiseSuppressionProcessor"]
        D1["ContinuousVadProcessor"]
        E1["IncrementalAudioSaver"]
    end

    A -- "implemented by" --> A1
    B -- "implemented by" --> B1
    C -- "implemented by" --> C1
    D -- "implemented by" --> D1
    E -- "implemented by" --> E1

    A1 -- "pushes samples" --> B1
    B1 -- "extract_window()" --> C1
    C1 -- "process()" --> D1
    D1 -- "yields speech chunks" --> E1
```
**Sources:** [frontend/src-tauri/src/audio/pipeline.rs:18-141](), [frontend/src-tauri/src/audio/recording_commands.rs:113-113](), [frontend/src-tauri/Cargo.toml:72-73]()

---

## AI & ML Model Terminology

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **Whisper** | OpenAI's STT model. Meetily uses `whisper-rs` with hardware acceleration (Metal/CUDA). | [frontend/src-tauri/Cargo.toml:178-178]() |
| **Parakeet** | An ONNX-based fast transcription model (`parakeet-tdt-0.6b-v3-int8`) used as the default engine. | [frontend/src/contexts/OnboardingContext.tsx:9-9]() |
| **GGML / GGUF** | Quantized model formats. Used by the Whisper engine for local CPU/GPU inference. | [frontend/src-tauri/Cargo.toml:18-33]() |
| **Sidecar** | The `llama-helper` binary used for local LLM inference (Gemma models) for meeting summaries. | [frontend/src-tauri/tauri.conf.json:100-103]() |
| **Quantization** | Precision reduction (e.g., `int8`) to enable local execution on consumer hardware. | [frontend/src-tauri/Cargo.toml:105-107]() |

### Model Lifecycle Management

**Model State Transition Map**
```mermaid
stateDiagram-v2
    [*] --> Missing: Model files absent
    Missing --> Downloading: invoke("builtin_ai_download_model")
    Downloading --> Available: Hash/Size Verified
    Downloading --> Error: Network/Disk Failure
    Available --> Loaded: ort::Session::new()
    Available --> Corrupted: Validation check fails
    Corrupted --> Downloading: Re-download triggered
```
**Sources:** [frontend/src/contexts/OnboardingContext.tsx:138-147](), [frontend/src-tauri/Cargo.toml:106-106]()

---

## Tauri & Rust Architecture Concepts

### IPC (Inter-Process Communication)
Meetily uses Tauri's `invoke` pattern to bridge the Next.js frontend and Rust backend.

*   **Commands:** Rust functions in `api.rs` or `recording_commands.rs` (e.g., `api_process_transcript`).
*   **Events:** Asynchronous messages (e.g., `model-config-updated`) emitted to sync state across the app.

### State Management
*   **Global State:** Static `Mutex` or `Atomic` types in Rust (e.g., `IS_RECORDING`) to track cross-thread state.
*   **Repositories:** The pattern used to abstract SQLite database access (e.g., `MeetingsRepository`).

| Entity | Role | Code Pointer |
|:---|:---|:---|
| `IS_RECORDING` | AtomicBool tracking active recording status globally. | [frontend/src-tauri/src/audio/recording_commands.rs:39-39]() |
| `RECORDING_MANAGER` | Global Mutex holding the active `RecordingManager` instance. | [frontend/src-tauri/src/audio/recording_commands.rs:42-42]() |
| `CANCELLATION_REGISTRY` | Global registry of `CancellationToken` for stopping AI summaries. | [frontend/src-tauri/src/summary/service.rs:29-30]() |

---

## Meetily-Specific Vocabulary

### Summary Cache Fingerprint
A deterministic hash (FNV-1a) of transcript text and model settings used to avoid redundant AI generation.
*   **Logic:** `stable_text_fingerprint` generates the hash.
*   **Source:** [frontend/src-tauri/src/summary/service.rs:81-91]()

### English Normalization
A two-pass summary process where a non-English transcript is first summarized in English, then translated to the target language.
*   **Logic:** `resolve_final_language_action` determines if translation is needed.
*   **Source:** [frontend/src-tauri/src/summary/processor.rs:36-47]()

### Template ID
Identifiers for Markdown structures (e.g., "Action Items", "Detailed Report") used to guide the LLM's output.
*   **Logic:** `build_final_report_system_prompt` injects these into the AI context.
*   **Source:** [frontend/src-tauri/src/summary/processor.rs:149-172]()

### Beta Features
Features gated behind a configuration flag, such as "Import & Enhance" audio.
*   **Logic:** Managed via `useConfig` and `ConfigContext`.
*   **Source:** [frontend/src/components/Sidebar/index.tsx:62-63]()

**System Interaction Entity Map**
```mermaid
graph LR
    subgraph "UI Space (Next.js)"
        U1["Sidebar index.tsx"]
        U2["SummaryPanel.tsx"]
        U3["OnboardingContext.tsx"]
    end

    subgraph "Tauri Bridge (IPC)"
        T1["invoke('api_process_transcript')"]
        T2["listen('model-config-updated')"]
    end

    subgraph "System Space (Rust)"
        R1["SummaryService"]
        R2["MeetingsRepository"]
        R3["llama-helper (Sidecar)"]
    end

    U2 --> T1
    T1 --> R1
    R1 --> R3
    R1 --> R2
    U1 -- "Subscribes" --> T2
    R2 -- "Triggers" --> T2
```
**Sources:** [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:150-160](), [frontend/src-tauri/src/summary/service.rs:193-195](), [frontend/src/components/Sidebar/index.tsx:164-181]()