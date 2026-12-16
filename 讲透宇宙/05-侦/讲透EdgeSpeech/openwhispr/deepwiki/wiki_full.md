# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [main.js](main.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



## Purpose and Scope

This page introduces OpenWhispr, a desktop dictation application designed for privacy-first voice transcription and AI-powered reasoning. It provides a high-level overview of the project’s goals, core features, technology stack, and architecture.

For detailed technical information and developer guidance, see the child pages:
- [Project Structure and Dependencies](#1.1)
- [Getting Started](#1.2)

---

## What is OpenWhispr?

OpenWhispr is an Electron-based desktop application that converts your voice into text, notes, and actionable commands. It runs on macOS, Windows, and Linux, offering flexible transcription workflows with local offline models or cloud services.

Users trigger dictation with global hotkeys, and OpenWhispr automatically transcribes the speech and pastes text at the cursor or streams transcripts in UI panels. The app supports:

- **Local transcription** using whisper.cpp and NVIDIA Parakeet (via sherpa-onnx), preserving user privacy by processing audio entirely on-device.
- **Cloud transcription** through services like OpenAI, Groq, AssemblyAI, and Deepgram for enhanced speed and accuracy.
- **AI reasoning agents** that post-process transcripts, respond to commands, and assist with note management via GPT-5, Claude, Gemini, Groq, or local LLMs (llama.cpp).
- **Meeting detection** and transcription with live speaker diarization and calendar integration.
- **Rich note-taking workspace**, semantic search with vector embeddings, and team spaces with sharing and sync.

OpenWhispr combines open-source speech-to-text engines with an advanced AI-driven workflow in a cross-platform desktop app.

**Sources:** [package.json:2-5](), [README.md:15-31]()

---

## Key Features

| Feature Area | Description | Relevant Code Entities |
|--------------|-------------|-----------------------|
| **Speech Transcription** | Local whisper.cpp and sherpa-onnx models; Cloud-based providers (OpenAI, Groq, AssemblyAI, Deepgram) | `WhisperManager (whisper.js)`, `ParakeetManager`, `AudioManager` |
| **AI Reasoning & Agents** | Multi-provider AI routing for text cleanup, agent interactions, and complex commands; local llama.cpp server | `ReasoningService.ts`, `LlamaServerManager.js`, `modelRegistryData.json` |
| **User Interface** | Minimal dictation overlay, control panel, notes workspace, agent panels, chat interface | `App.jsx`, `ControlPanel.tsx`, `NotesView.tsx`, `ChatView.tsx` |
| **Input Control & Hotkeys** | Global hotkeys, push-to-talk integration, voice assistant hotkey, platform-specific input | `HotkeyManager.js`, native key listeners (macOS, Windows, Linux) |
| **Meeting Transcription & Diarization** | Auto-detect Zoom/Teams calls, speaker diarization, voice fingerprinting, calendar event sync | `MeetingDetectionEngine`, `AudioActivityDetector`, `GoogleCalendarManager` |
| **Data Persistence** | SQLite for history and notes, markdown export, environment variable and secret management, cloud sync | `DatabaseManager.js`, `EnvironmentManager.js`, `SyncService` |
| **Cross-Platform Support** | Native binaries and helper tools for macOS, Windows, Linux, including special paste implementations and system interaction | Native sources and compiled helpers, `clipboard.js`, platform-specific build scripts |

**Sources:** [README.md:41-49](), [CLAUDE.md:11-18]()

---

## Technology Stack

OpenWhispr is built on modern JavaScript/TypeScript technologies wrapped in Electron, enabling a native desktop experience with web UI:

| Layer | Technology | Version | Function |
|-------|------------|---------|----------|
| Desktop framework | Electron | 41.2.0 | Cross-platform desktop runtime with Node.js integration |
| Frontend framework | React | 19.1.0 | User interface components and state management |
| Build system | Vite | 8.x | Fast developer build and hot reload |
| Styling | Tailwind CSS | 4.x | Utility-first CSS for UI design |
| Database | better-sqlite3 | 12.9.0 | Local SQLite storage for transcripts, notes, and settings |
| Vector DB | Qdrant | Bundled | Local semantic vector search engine |
| Speech-to-text engines | whisper.cpp, sherpa-onnx | Bundled native binaries | On-device ASR transcription |
| AI Reasoning | llama.cpp (via llama-server) | Bundled native binary | Local large language model inference |
| Clipboard/Hotkey Helpers | Custom native binaries | Built in scripts/ | OS-level paste and keyboard hooks |

**Sources:** [package.json:7-9](), [package-lock.json:12-79]()

---

## High-Level Architecture

OpenWhispr’s architecture follows Electron’s multi-process model with clear separation of concerns:

```mermaid
graph TB
  subgraph "Renderer Process (UI)"
    ReactApp["React App (App.jsx, ControlPanel.tsx)"]
    ReactHooks["Hooks (useAudioRecording, useSettings, useAuth)"]
    AIReasoning["ReasoningService.ts (AI provider routing)"]
  end

  subgraph "Preload (IPC Bridge)"
    IPCAPI["window.electronAPI (contextBridge)"]
    IPCHandlers["IPC Methods (transcribe, getSettings, control)"]
  end

  subgraph "Main Process (Node.js)"
    MainApp["main.js (Entry Point)"]
    Managers["Managers (AudioManager, WhisperManager, WindowManager)"]
    DBManager["DatabaseManager (SQLite)"]
    Hotkeys["HotkeyManager (Global shortcuts)"]
    Tray["TrayManager"]
    Clipboard["ClipboardManager"]
  end

  subgraph "Native & Utility Processes"
    WhisperServer["whisper-server (whisper.cpp)"]
    LlamaServer["llama-server (llama.cpp)"]
    ONNXWorker["onnxWorker.js (onnxruntime-node for embeddings)"]
    Qdrant["qdrant (Vector Search)"]
  end

  ReactApp --> ReactHooks
  ReactHooks --> IPCAPI
  IPCAPI --> IPCHandlers
  IPCHandlers --> Managers
  Managers --> DBManager
  Managers --> WhisperServer
  Managers --> LlamaServer
  Managers --> ONNXWorker
  Managers --> Qdrant
  MainApp --> Managers
  MainApp --> Hotkeys
  MainApp --> Tray
  MainApp --> Clipboard
```

**Process Roles:**
- **Renderer Process:** Runs the React UI for dictation overlays, control panel, notes, and chat. Uses hooks for audio and AI interaction.
- **Preload Script:** Facilitates safe and typed IPC communication with the main process.
- **Main Process:** Coordinates all background tasks, manages native binaries, handles IPC requests, acting as backend logic.
- **Native Binaries:** whisper-server, llama-server, qdrant, and an ONNX runtime worker process handle resource-intensive tasks outside V8.

**Sources:** [main.js:14-41](), [CLAUDE.md:27-38]()

---

## Core System Components and Relationships

The following diagram ties common system concepts to specific source files and classes used in the codebase:

```mermaid
graph LR
  subgraph "Window & UI"
    WindowManager["WindowManager (src/helpers/windowManager.js)"]
    DictationPanel["Dictation Panel (src/App.jsx)"]
    ControlPanel["Control Panel (src/components/control/ControlPanel.tsx)"]
  end

  subgraph "Audio & Transcription"
    AudioMgr["AudioManager (src/helpers/audioManager.js)"]
    WhisperMgr["WhisperManager (src/helpers/whisper.js)"]
    ParakeetMgr["ParakeetManager (src/helpers/parakeet.js)"]
    useAudioRec["useAudioRecording (src/hooks/useAudioRecording.js)"]
    VADModel["Silero VAD (resources/bin/whisper-vad)"]
  end

  subgraph "AI Reasoning & Models"
    ReasoningSrv["ReasoningService.ts (AI provider routing)"]
    LlamaMgr["LlamaServerManager (src/helpers/llamaServer.js)"]
    ModelRegistry["modelRegistryData.json (models metadata)"]
  end

  subgraph "Data Persistence & Environment"
    DBMgr["DatabaseManager (src/helpers/database.js)"]
    EnvMgr["EnvironmentManager (src/helpers/environment.js)"]
    QdrantMgr["QdrantManager (src/helpers/qdrantManager.js)"]
  end

  WindowManager --> DictationPanel
  WindowManager --> ControlPanel
  
  useAudioRec --> AudioMgr
  AudioMgr --> WhisperMgr
  AudioMgr --> ParakeetMgr
  AudioMgr --> VADModel
  AudioMgr --> ReasoningSrv

  ReasoningSrv --> LlamaMgr
  ReasoningSrv --> ModelRegistry
  ReasoningSrv --> EnvMgr
  
  AudioMgr --> DBMgr
  DBMgr --> QdrantMgr
```

This shows how UI components, audio recording, transcription, AI reasoning, and data persistence are structured and interact within OpenWhispr.

**Sources:** [src/helpers/windowManager.js:47-167](), [src/helpers/whisper.js:58-184](), [CLAUDE.md:52-115]()

---

## Application Initialization and Startup Flow

OpenWhispr’s startup sequence involves the Electron lifecycle followed by initialization of subsystems:

```mermaid
sequenceDiagram
  participant Electron as "Electron Runtime"
  participant MainJS as "main.js"
  participant DBManager as "DatabaseManager"
  participant Managers as "Service Managers"
  participant WindowMgr as "WindowManager"

  Electron->>MainJS: app.whenReady()
  MainJS->>DBManager: init() - open database, migrate
  DBManager-->>MainJS: DB ready
  MainJS->>Managers: Instantiate managers (Audio, Hotkeys, Env, Clipboard, Tray, etc.)
  MainJS->>Managers: EnvironmentManager.syncStartupPreferences()
  MainJS->>WindowMgr: createDictationWindow()
  MainJS->>Managers: TrayManager.createTray()
  MainJS-->>Electron: Ready, UI displayed
```

Key points:
- The main Electron process spawns when ready.
- Database is initialized early to persist transcriptions and notes.
- Key managers for audio, hotkeys, environment, and clipboard initialize.
- The WindowManager creates the dictation overlay window first.
- Tray icon and other background helpers start in parallel.
  
This setup ensures an efficient, event-driven launch and an immediately responsive UI.

**Sources:** [main.js:1-41](), [CLAUDE.md:9-32]()

---

## Summary

OpenWhispr is an open-source, cross-platform desktop dictation tool combining local privacy-friendly transcription with powerful cloud and AI features. It bridges native speech-to-text engines with modern React UI and AI reasoning layers, all coordinated through Electron’s multi-process architecture.

Deeper technical detail about the codebase organization, development setup, and core systems are covered in the child pages:
- [Project Structure and Dependencies](#1.1)
- [Getting Started](#1.2)

These child pages provide comprehensive guidance for contributors and developers exploring OpenWhispr’s internals.

---

# Links to Child Pages

- **[Project Structure and Dependencies](#1.1)**  
  Explore the directory layout, main files, and important npm dependencies such as Electron, React, whisper.cpp, sherpa-onnx, and key native helpers.

- **[Getting Started](#1.2)**  
  Get instructions for installing dependencies, running the app in development mode, and building the application from source for the first time.

---

**Sources:**  
[package.json:2-71](), [README.md:15-88](), [main.js:1-205](), [src/helpers/windowManager.js:1-169](), [src/helpers/whisper.js:1-184](), [CLAUDE.md:1-103]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/afterPack.js](scripts/afterPack.js)
- [scripts/download-minilm.js](scripts/download-minilm.js)
- [scripts/lib/linux-launcher.js](scripts/lib/linux-launcher.js)
- [src/helpers/localEmbeddings.js](src/helpers/localEmbeddings.js)
- [src/helpers/onnxWorkerClient.js](src/helpers/onnxWorkerClient.js)
- [src/helpers/speakerEmbeddings.js](src/helpers/speakerEmbeddings.js)
- [src/workers/onnxWorker.js](src/workers/onnxWorker.js)
- [test/helpers/linuxLauncherSandbox.test.js](test/helpers/linuxLauncherSandbox.test.js)

</details>



## Purpose and Scope

This document describes the repository layout, directory organization, and dependency stack of OpenWhispr. It covers the file structure, npm dependencies, native binaries, and how components are organized across the codebase. OpenWhispr is an Electron-based desktop dictation application that uses `whisper.cpp` for speech-to-text transcription, supporting both local and cloud processing modes [CLAUDE.md:1-8]().

For information about how these components interact at runtime, see [Electron Process Architecture](#2.1). For build configuration and packaging details, see [Electron Builder Configuration](#8.3).

---

## Repository Root Structure

The repository follows a standard Electron application layout with separate directories for main process code, renderer code, build scripts, and native resources.

### Root-Level Files

| File | Purpose |
|------|---------|
| `main.js` | Electron main process entry point; initializes all managers and services [CLAUDE.md:46-47]() |
| `preload.js` | Context-isolated bridge exposing safe IPC methods to renderer via `window.api` [CLAUDE.md:47-48]() |
| `package.json` | npm configuration manifest including scripts, dependencies, and build commands [package.json:1-71]() |
| `package-lock.json` | Locked dependency tree for reproducible builds, specifying exact package versions [package-lock.json:1-190]() |
| `CHANGELOG.md` | Changelog of all notable changes and security updates [CHANGELOG.md:1-51]() |
| `electron-builder.json` | Configuration for packaging and code signing across platforms |
| `.env` | Runtime environment variables including API keys and user settings |

**Sources:** [package.json:1-71](), [CLAUDE.md:46-48](), [CHANGELOG.md:1-51]()

---

## Directory Organization

**Repository Directory Structure**

```mermaid
graph TB
    Root["Repository Root"]

    Root --> Src["src/<br/>Frontend (Renderer) Application"]
    Root --> Helpers["src/helpers/<br/>Main Process Modules and Managers"]
    Root --> Scripts["scripts/<br/>Build, Compile & Download Utilities"]
    Root --> Resources["resources/<br/>Native Binaries & Source Code"]
    Root --> Workers["src/workers/<br/>Utility Processes"]
    Root --> Examples["examples/<br/>Custom ASR Shim Examples"]
    Root --> GHA[".github/workflows/<br/>CI/CD Pipelines"]

    Src --> Components["components/<br/>React UI Components"]
    Src --> Services["services/<br/>AI Reasoning, Transcription Engines"]
    Src --> Hooks["hooks/<br/>React Custom Hooks"]
    Src --> Models["models/<br/>Model Registry & Types"]
    Src --> Utils["utils/<br/>Shared Utilities"]

    Helpers --> Managers["*Manager.js<br/>Service/Manager Classes"]
    Helpers --> Bridges["*Bridge.js<br/>Process Bridges and Integrations"]

    Scripts --> Downloaders["download-*.js<br/>Binary Download Scripts"]
    Scripts --> Builders["build-*.js<br/>Native Code Compilation Scripts"]

    Resources --> Bin["bin/<br/>Compiled Native Binaries"]
    Resources --> NativeSrc["Native Source Code<br/>C, Swift files"]

    Examples -.-> CustomASR["Custom ASR shim for non-OpenAI-compatible APIs"]

```

**Sources:** [package.json:11-67](), [CLAUDE.md:41-72]()

---

## src/ - Frontend Application

The `src/` directory contains all the renderer process code. It is a React 19 + TypeScript + Tailwind CSS v4 application built using Vite.

### Main Frontend Structure

```mermaid
graph LR
    mainjsx["src/main.jsx - Entry Point"]
    appjsx["src/App.jsx - Root Component"]
    controlpanel["src/components/ControlPanel.tsx - Control Panel UI"]
    onboarding["src/components/OnboardingFlow.tsx - User Onboarding"]
    settings["src/components/SettingsPage.tsx - Settings Layout"]
    uiLib["src/components/lib/ - Shared UI Components (shadcn/ui)"]
    services["src/services/ - Core Services (Transcription, AI)"]
    hooks["src/hooks/ - React Custom Hooks"]
    models["src/models/ - Model Registries & Types"]
    utils["src/utils/ - General Utilities"]
    viteconfig["src/vite.config.mjs - Build Configuration"]

    mainjsx --> appjsx
    appjsx --> controlpanel
    controlpanel --> onboarding
    controlpanel --> settings
    appjsx --> uiLib
    appjsx --> hooks
    appjsx --> services
    services --> models
    appjsx --> utils
```

### Key Frontend Configuration Files

| Path | Description |
|-------|-------------|
| `src/vite.config.mjs` | Vite build configuration for React, Tailwind CSS, and environment variable injection [src/vite.config.mjs:1-98]() |
| `src/eslint.config.js` | ESLint config for linting React and TypeScript files [src/eslint.config.js:1-75]() |
| `src/components/lib/utils.ts` | Utility for Tailwind CSS class merging [src/components/lib/utils.ts:1-6]() |

**Sources:** [src/vite.config.mjs:1-98](), [src/eslint.config.js:1-75](), [src/components/lib/utils.ts:1-6]()

---

## src/helpers/ - Main Process Modules and Managers

This directory contains backend service classes and managers that run in Electron's main process. They encapsulate critical system functionalities including audio device management, clipboard automation, hotkey registration, database management, and integration with native binaries.

### Primary Managers and Helpers

| Manager/Helper | Purpose |
|----------------|---------|
| `audioManager.js` | Audio device enumeration, microphone selection and stream management [CLAUDE.md:60]() |
| `clipboard.js` | Cross-platform clipboard management and multi-tiered paste automation including native fast-paste on macOS, Windows, Linux [CLAUDE.md:61-64]() |
| `hotkeyManager.js` | Global hotkey registration with comprehensive platform-specific implementations, including GNOME D-Bus, Hyprland, KDE, Windows hooks [CLAUDE.md:75-82]() |
| `environment.js` | Environment variables, OpenAI API keys and configuration management [CLAUDE.md:74]() |
| `database.js` | SQLite better-sqlite3 wrapper for managing transcriptions, notes, and dictionaries [CLAUDE.md:65]() |
| `whisper.js` | Controls whisper.cpp local transcription server lifecycle and model handling [CLAUDE.md:105]() |
| `parakeet.js` | Wraps NVIDIA Parakeet via `sherpa-onnx` server for local transcription with silence detection [CLAUDE.md:106]() |
| `qdrantManager.js` | Manages Qdrant vector database sidecar lifecycle used for vector search [CLAUDE.md:108]() |

**Sources:** [CLAUDE.md:52-115](), [package.json:11-30]()

---

## scripts/ - Build and Download Utilities

The `scripts/` directory contains scripts to automate native binary compilation, source code builds, and downloading native binaries into the `resources/bin` folder.

### Typical Build & Download Scripts

| Script Name | Description | Output Location |
|-------------|-------------|-----------------|
| `download-whisper-cpp.js` | Downloads pre-built `whisper.cpp` native binaries for supported platforms [package.json:52]() | `resources/bin/` |
| `download-llama-server.js` | Downloads a local LLM inference server based on `llama.cpp` [package.json:54]() | `resources/bin/` |
| `download-sherpa-onnx.js` | Downloads `sherpa-onnx` binaries wrapping NVIDIA Parakeet model [package.json:56]() | `resources/bin/` |
| `build-macos-fast-paste.js` | Compiles macOS native helper for fast paste and accessibility integration [package.json:12]() | `resources/bin/` |
| `build-windows-key-listener.js` | Compiles Windows low-level keyboard hook native listener [package.json:13]() | `resources/bin/` |
| `build-linux-key-listener.js` | Compiles Linux keyboard listener helper [package.json:14]() | `resources/bin/` |
| `download-qdrant.js` | Downloads Qdrant vector database sidecar binary [package.json:67]() | `resources/bin/` |
| `build-macos-icon.js` | Compiles macOS app icon resources [package.json:35]() | Application bundle |

**Sources:** [package.json:11-71](), [CLAUDE.md:41-51]()

---

## resources/ - Native Binaries and Source

This folder holds bundled native binaries and native source code files which are built during packaging or downloaded prebuilt by scripts.

### Native Source Code Files

| File | Role |
|-------|------|
| `windows-key-listener.c` | Windows low-level keyboard hook for Push-to-Talk hotkey [CLAUDE.md:51]() |
| `windows-mic-listener.c` | WASAPI session mic event listener for Windows mic activity detection [CLAUDE.md:52]() |
| `windows-system-audio-helper.c` | WASAPI loopback system audio capture for meeting transcription (excludes OpenWhispr processes) [CLAUDE.md:53]() |
| `macos-mic-listener.swift` | macOS CoreAudio mic property listener for event-driven mic detection [CLAUDE.md:54]() |
| `globe-listener.swift` | macOS Globe/Fn key listener for platform hotkey mapping [CLAUDE.md:55]() |

### Native Compiled Binaries

| Binary | Description |
|--------|-------------|
| `whisper-server` | Local whisper.cpp-based HTTP server for speech-to-text transcription [CLAUDE.md:105]() |
| `llama-server` | Local `llama.cpp`-based HTTP server for LLM inference supporting GGUF models, Vulkan acceleration [CLAUDE.md:109]() |
| `sherpa-onnx` | CLI-based wrapper that runs Sherpa ONNX models underlying NVIDIA Parakeet ASR [CLAUDE.md:106]() |
| Windows helpers | `windows-key-listener.exe`, `windows-mic-listener.exe`, `windows-system-audio-helper.exe` for native platform integrations [CLAUDE.md:81-85]() |

---

### Native Binaries and Electron Packing

- Native binaries are unpacked during Electron packaging with `.asarUnpack` configuration.
- After packaging, the Linux binary is wrapped in a shell script (`scripts/lib/linux-launcher.js`) to force XWayland usage and handle sandboxing fallbacks [scripts/afterPack.js:196-210]().

---

## examples/ - Custom ASR Shim

The `examples/custom-asr-shim/` directory contains sample code for implementing custom Automatic Speech Recognition (ASR) shim servers which translate non-OpenAI style ASR APIs into the formats OpenWhispr can consume [README.md:81-82]().

---

## Dependency Stack

OpenWhispr's core dependencies are managed via npm and locked in `package-lock.json`.

### Key npm Dependencies

| Category | Packages |
|----------|----------|
| **Electron** | `electron` (v41.2.0) provides the cross-platform desktop app shell [package-lock.json:91]() |
| **UI/Frontend** | `react` (v19.1.0), `react-dom`, `react-i18next`, `shadcn-ui`, `@radix-ui/react-*`, `tailwind-merge`, `lucide-react` [package-lock.json:64-66, 29-33, 59-60]() |
| **Speech Recognition** | `whisper.cpp` included as a native binary downloaded at build time, wrapped via `WhisperManager` [claimer.md:104]() |
| **Local ASR Engines** | `sherpa-onnx` (NVIDIA Parakeet model wrapper) downloaded and run as local server [package.json:55-57]() |
| **Machine Learning Runtime** | `onnxruntime-node` (v1.21.0) used in a dedicated ONNX Utility Process for text and speaker embedding inference [package-lock.json:61](), [src/helpers/onnxWorkerClient.js:1-234]() |
| **AI Providers** | `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/groq`, etc. for cloud AI reasoning services [package-lock.json:13-20]() |
| **Database** | `better-sqlite3` for local persistence, `kysely` for typed SQL [package-lock.json:49-58]() |
| **Security** | `@napi-rs/keyring` for storing encryption master key in OS credential stores [package-lock.json:27](), [CHANGELOG.md:37]() |
| **Audio Processing** | `ffmpeg-static` bundled for audio format conversions [package-lock.json:55]() |

### Development and Tooling

| Package | Purpose |
|---------|---------|
| `electron-builder` | Application packaging and platform installers [package-lock.json:92]() |
| `vite` | Frontend dev server and production build [package-lock.json:104]() |
| `typescript` | Strong typing for JS and React components [package-lock.json:102]() |
| `eslint`, `prettier` | Code linting and formatting [package-lock.json:82-99]() |
| `concurrently` | Run renderer and main Electron dev servers simultaneously |

**Sources:** [package.json:1-71](), [package-lock.json:1-190](), [CLAUDE.md:1-48]()

---

## Data Flow and Key Components

### High-Level Overview

```mermaid
flowchart TD
    User["User invokes hotkey"]
    RendererApp["Renderer Process (React UI)"]
    Preload["preload.js (context bridge)"]
    MainProcess["Electron Main Process"]
    WhisperServer["whisper.cpp (local HTTP server)"]
    SherpaServer["sherpa-onnx (NVIDIA Parakeet server)"]
    OnnxWorker["ONNX Utility Process"]
    CloudASR["Cloud ASR Providers (OpenAI, Anthropic, etc.)"]
    NativeHelpers["Native Binaries & Listeners"]

    User --> RendererApp
    RendererApp --> Preload
    Preload --> MainProcess
    MainProcess --> WhisperServer
    MainProcess --> SherpaServer
    MainProcess --> OnnxWorker
    MainProcess --> CloudASR
    MainProcess --> NativeHelpers
```

- User triggers a global hotkey detected by the main process or native helpers.
- The renderer UI initiates audio recording and sends commands through the preload IPC bridge.
- The main process manages audio pipelines and selects transcription backends (local whisper.cpp server, sherpa-onnx server for Parakeet, or cloud APIs).
- ONNX utility process runs inference models (speaker embeddings, text embeddings) isolated from the main process.
- Native helpers collect platform-specific events like mic activity, system audio capture, and key input.

---

## ONNX Utility Process Client

The `src/helpers/onnxWorkerClient.js` module manages lifecycle and communication with a separate utility process running `src/workers/onnxWorker.js` to execute ONNX Runtime models for speaker embedding and text embedding tasks.

Key features:

- Dedicated single child process for robust isolation of native onnxruntime crashes.
- Automatic respawn with exponential backoff on failures.
- Request queuing with timeout and overload protection.
- Facilitates embedding extraction from raw PCM audio or text input.

---

## Summary

OpenWhispr is structured to segment platform-specific native code, main process service logic, and UI renderer components. It interleaves a local-first, privacy-respecting speech-to-text transcription pipeline supporting `whisper.cpp` and NVIDIA Parakeet via `sherpa-onnx`, augmented by powerful AI reasoning via multiple cloud and local LLM engines. Its npm dependencies reflect this architecture, relying on Electron for desktop integration, React for UI, and onnxruntime-node running in a utility process for inference workloads.

The repository is organized to maximize cross-platform support, maintain modularity for platform helpers and native binaries, and leverage modern build tools and testing infrastructure.

---

**Sources:**  
[package.json:1-71](), [package-lock.json:1-190](), [CHANGELOG.md:1-51](), [README.md:1-88](), [CLAUDE.md:1-103](), [scripts/afterPack.js:1-211](), [src/helpers/onnxWorkerClient.js:1-234](), [src/helpers/speakerEmbeddings.js:1-160](), [src/helpers/localEmbeddings.js:1-118](), [src/workers/onnxWorker.js:1-220](), [scripts/lib/linux-launcher.js:1-40]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This guide covers the installation and initial setup required to run OpenWhispr in development mode or build it for the first time. It assumes you have basic familiarity with Node.js/npm development workflows.

**Scope**: This page focuses on getting the application running. For information about the project's directory structure and dependency stack, see **1.1 Project Structure and Dependencies**. For architectural concepts and how components interact, see **2. Architecture**.

---

## Prerequisites

OpenWhispr requires specific software and platform configurations before installation.

### Required Software

| Requirement       | Version | Notes                                       |
|-------------------|---------|---------------------------------------------|
| Node.js           | >= 24   | Pinned version for compatibility [package.json:8]() |
| npm               | Bundled | Used for dependency management               |
| Operating System  | macOS, Windows, or Linux | Cross-platform support [README.md:9]()  |

### Platform-Specific Requirements

**macOS**:  
- Xcode Command Line Tools for Swift compilation.  
- Required for compiling `macos-mic-listener.swift` [package.json:21](), `globe-listener.swift` [package.json:11](), and `macos-fast-paste.swift` [package.json:12]().

**Windows**:  
- MSVC or MinGW-w64 for compiling native C listeners.  
- Automatically attempts download of prebuilt binaries as fallback via `scripts/download-windows-key-listener.js` [package.json:61]().

**Linux**:  
- Build essentials: `gcc`, `libx11-dev`, `libxtst-dev`.  
- Required for `linux-fast-paste` [package.json:17]() and `linux-system-audio` [package.json:18]() binaries.

**Sources**: [package.json:8-22](), [README.md:60](), [CLAUDE.md:17-50]()

---

## Installation Process

The installation follows a standard Node.js workflow with automatic post-install hooks that prepare native dependencies.

### Step 1: Clone Repository

```bash
git clone https://github.com/OpenWhispr/openwhispr.git
cd openwhispr
```

### Step 2: Install Dependencies

```bash
npm install
```

This triggers several automatic processes:  
1. **Dependency installation**: Installs packages defined in `package-lock.json` [package-lock.json:12-78]().  
2. **Postinstall hook**: Runs `electron-builder install-app-deps` to rebuild native modules like `better-sqlite3` and `onnxruntime-node` for the Electron environment [package.json:33]().

### Step 3: Native Binary Preparation

OpenWhispr relies on various native helpers. These are built or downloaded automatically through the `predev` and `prestart` npm lifecycle scripts [package.json:24-29]().  

**Native Component Build Pipeline**

```mermaid
graph TD
    subgraph "Native Source Compilation (scripts/)"
        S1["build-globe-listener.js"] --> B1["globe-listener (resources/bin)"]
        S2["build-macos-fast-paste.js"] --> B2["macos-fast-paste (resources/bin)"]
        S3["build-windows-key-listener.js"] --> B3["windows-key-listener (resources/bin)"]
        S4["build-macos-mic-listener.js"] --> B4["macos-mic-listener (resources/bin)"]
        S5["build-linux-key-listener.js"] --> B5["linux-key-listener (resources/bin)"]
        S6["build-windows-fast-paste.js"] --> B6["windows-fast-paste (resources/bin)"]
        S7["build-linux-fast-paste.js"] --> B7["linux-fast-paste (resources/bin)"]
        S8["build-linux-system-audio.js"] --> B8["linux-system-audio-helper (resources/bin)"]
        S9["build-media-remote.js"] --> B9["media-remote (resources/bin)"]
        S10["build-mediaremote-adapter.js"] --> B10["mediaremote-adapter (resources/bin)"]
        S11["build-calendar-listener.js"] --> B11["macos-calendar-listener (resources/bin)"]
        S12["build-audio-tap.js"] --> B12["macos-audio-tap (resources/bin)"]
    end

    subgraph "External Binary Downloads"
        D1["download-whisper-cpp.js"] 
        D2["download-llama-server.js"]
        D3["download-sherpa-onnx.js"]
        D4["download-yt-dlp.js"]
        D5["download-qdrant.js"]
        D6["download-whisper-vad-model.js"]
        D7["download-meeting-aec-helper.js"]
        D8["download-diarization-models.js"]
    end

    B1 & B2 & B3 & B4 & B5 & B6 & B7 & B8 & B9 & B10 & B11 & B12 & D1 & D2 & D3 & D4 & D5 & D6 & D7 & D8 --> BinDir["resources/bin/"]
```

**Compilation details**:  
- Swift helpers (macOS) compile via scripts like `build-macos-fast-paste.js` [package.json:12]().  
- Windows helpers compile or download native binaries using `build-windows-key-listener.js` and the related download scripts [package.json:13,61]().  
- Linux helpers require native build tools to compile similar helpers like `linux-fast-paste` and `linux-system-audio` [package.json:17,18]().

**Sources**: [package.json:11-29](), [package.json:51-71](), [CLAUDE.md:44-51]()

---

## Environment Configuration

OpenWhispr uses `.env` files for persistent API keys and local development settings.

### Creating the Environment File

```bash
cp .env.example .env
```

Edit `.env` to add API keys (required for cloud-based features):

```env
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Cloud Transcription Providers (Optional)
ANTHROPIC_API_KEY=your_anthropic_api_key
GROQ_API_KEY=your_groq_api_key
MISTRAL_API_KEY=your_mistral_api_key

# App Language
UI_LANGUAGE=en
```

These environment variables enable signed-in cloud features and transcription providers. Local offline use works without API keys, falling back to whisper.cpp or sherpa-onnx models.

**Sources**: [.env.example](), [CLAUDE.md:63-64]()

---

## Development Mode

Development mode runs the Vite dev server for the React frontend and the Electron main process concurrently.

### Starting Development

```bash
npm run dev
```

This executes the `dev` script which uses `concurrently` to run two parallel scripts [package.json:27-30]():  

- `npm run dev:renderer`: Launches Vite in `src/` directory for hot-reloaded frontend on port 5183.  
- `npm run dev:main`: Runs Electron main process via `scripts/run-electron.js --dev`.

### Development Data Flow

The application runs as an Electron app with separate main and renderer processes communicating via IPC. The preload script exposes an `electronAPI` interface to the React app.

```mermaid
graph LR
    subgraph Renderer_Process["Renderer Process (Vite @ localhost:5183)"]
        ReactApp["App.jsx (React Root)"]
        ControlPanel["ControlPanel.tsx"]
        Hooks["useSettings.ts / useAudioRecording.ts"]
    end

    subgraph Main_Process["Main Process (Electron)"]
        MainEntry["main.js"]
        IPCHandlers["ipcHandlers.js"]
        EnvManager["EnvironmentManager"]
        DBManager["DatabaseManager"]
        WindowManager["WindowManager.js"]
    end

    ReactApp <--> |"electronAPI via preload.js IPC"| IPCHandlers
    ControlPanel <--> |"electronAPI via preload.js IPC"| IPCHandlers
    Hooks <--> |"electronAPI calls"| IPCHandlers
    IPCHandlers --> EnvManager
    IPCHandlers --> DBManager
    MainEntry --> WindowManager
    WindowManager --> ReactApp["loadURL(DEV_SERVER_URL)"]
```

This setup enables live code reload, IPC communication for environment/config, database access, and window management integration.

**Sources**: [package.json:26-29](), [src/helpers/devServerManager.js:1-17](), [CLAUDE.md:27-37](), [main.js:1-5]()

---

## Building the Application

The build process compiles both frontend React code and prepares native dependencies, producing ready-to-distribute packages for each platform.

### Pre-build Hooks

The `prebuild` script compiles native helpers and downloads necessary runtime binaries prior to packaging [package.json:31-32]():
- whisper.cpp (local ASR engine)
- llama-server (local LLM inference)
- sherpa-onnx (NVIDIA Parakeet local ASR)
- yt-dlp (YouTube-DL fork for audio/video downloads)
- qdrant (vector search database)
- meeting-aec-helper (meeting audio capture)
- diarization models
- whisper VAD model (voice activity detection)
- MiniLM embeddings

### Build Commands

| Platform | Command               | Output                                |
|----------|-----------------------|-------------------------------------|
| All      | `npm run build`       | Distributable for host OS            |
| macOS    | `npm run build:mac`   | `.dmg` and `.zip` macOS installers   |
| Windows  | `npm run build:win`   | `.exe` NSIS installer                |
| Linux    | `npm run build:linux` | `.AppImage`, `.deb`, `.rpm` packages |

The build tasks rely on platform and architecture detection to download correct binaries for the build environment [package.json:31-48]().

**Sources**: [package.json:30-50](), [CLAUDE.md:44-51]()

---

## Verification and First Run

On the first run, OpenWhispr executes an onboarding flow (`OnboardingFlow.tsx`) which guides the user through permissions, model downloads, and hotkey configuration [CLAUDE.md:110-120]().

### Model Management

If the user selects "Local Whisper" transcription, the app uses `ModelManager.ts` to verify and download required Whisper models to the local cache directory (default: `~/.cache/openwhispr/models`) [src/helpers/ModelManager.ts:40-70](). This includes integrity checks based on file size, and resumable downloads with progress indicators.

### Verification Steps

1. **Check logs**: Debug logs can be enabled with environment variable `OPENWHISPR_LOG_LEVEL=debug`. Logs are stored in the `logs` directory and can capture startup or runtime errors [.env.example:40]().  
2. **Permissions**: Ensure microphone and accessibility permissions are granted, especially on macOS where `Accessibility` and `Microphone` permissions are mandatory [CHANGELOG.md:12-16]().  
3. **Native Binary Health**: Verify that the `resources/bin/` directory contains native helper binaries like `llama-server`. The process lifecycle of these binaries (start, stop, respawn on crash) is managed by corresponding managers like `LlamaServerManager` [src/helpers/llamaCppInstaller.js:7-12]().  

---

This concludes the initial setup and running of OpenWhispr in development and production modes. Refer to other wiki pages for in-depth details on architecture, features, and API usage.

---

# Appendix - Key Commands Summary

| Task                   | Command                   |
|------------------------|---------------------------|
| Clone Repo             | `git clone https://github.com/OpenWhispr/openwhispr.git` |
| Install Dependencies   | `npm install`             |
| Start Dev Mode         | `npm run dev`             |
| Build for Production   | `npm run build`           |
| Build macOS Package    | `npm run build:mac`       |
| Build Windows Package  | `npm run build:win`       |
| Build Linux Package    | `npm run build:linux`     |

---

# Additional Diagram: Natural Language Concepts to Code Entities Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Speech-to-Text Transcription"]
        NL2["AI Reasoning & Agents"]
        NL3["Meeting Transcription/Diarization"]
        NL4["Cross-Platform Desktop App"]
        NL5["Model Downloads & Management"]
        NL6["Hotkey & Clipboard Integration"]
    end

    subgraph "Code Entity Space"
        C1["whisper.cpp (resources/bin)"]
        C2["LlamaServerManager.ts"]
        C3["MeetingDetectionEngine.ts"]
        C4["main.js & preload.js"]
        C5["ModelManager.ts"]
        C6["HotkeyManager.ts, ClipboardManager.ts"]
        C7["ipcHandlers.js"]
        C8["WindowManager.js"]
        C9["scripts/download-*.js"]
    end

    NL1 --> C1
    NL1 --> C7
    NL2 --> C2
    NL2 --> C7
    NL3 --> C3
    NL3 --> C7
    NL4 --> C4
    NL4 --> C8
    NL5 --> C5
    NL5 --> C9
    NL6 --> C6
    NL6 --> C7
```

This diagram helps developers quickly identify which code modules implement the core concepts mentioned during setup.

---

# Additional Diagram: Installation and Runtime Component Interaction

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant NPM as npm CLI
    participant Scripts as scripts/*.js
    participant Bin as resources/bin/ (native binaries)
    participant Build as electron-builder
    participant ElectronMain as main.js
    participant Renderer as React Frontend (Vite Server)
    
    Dev->>NPM: `npm install`
    NPM->>Scripts: Run postinstall, predev, prestart hooks
    Scripts->>Bin: Compile/download native binaries
    Bin-->>NPM: Binaries ready
    NPM-->>Dev: Dependencies installed and binaries ready
    
    Dev->>NPM: `npm run dev`
    NPM->>ElectronMain: Start Electron main process with dev mode
    ElectronMain->>Renderer: Load Vite dev server @ localhost:5183
    Renderer->>ElectronMain: IPC communication via preload.js
    ElectronMain->>NativeHelpers: Spawn native binaries as needed
```

This sequence illustrates high-level events during development startup and how native helpers, main process, and renderer coordinate.

---

## Sources

- [package.json:1-71]()
- [package-lock.json:2-79]()
- [README.md:1-88]()
- [CLAUDE.md:10-103]()
- [src/helpers/ModelManager.ts:40-70]()
- [src/helpers/llamaCppInstaller.js:7-12]()
- [CHANGELOG.md:12-16]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [preload.js](preload.js)
- [src/App.jsx](src/App.jsx)
- [src/components/SettingsPage.tsx](src/components/SettingsPage.tsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/ipcHandlers.js](src/helpers/ipcHandlers.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [src/types/electron.ts](src/types/electron.ts)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



OpenWhispr is architected as an Electron application, leveraging Electron's distinct main and renderer process model to separate system-level responsibilities from the user interface. This architecture enables robust control over OS integrations, native resource management, and secure IPC communication while providing a rich React-based frontend experience.

This page offers a high-level overview of the core architectural layers and their relationships. For in-depth technical details, each major subsystem is covered in dedicated child pages:

- **[Electron Process Architecture](#2.1)** — Explains the separation between the main process (Node.js backend) and renderer process (React UI), the React app’s entry point (`App.jsx`), and the IPC communication bridge.
- **[Window Management System](#2.2)** — Details the `WindowManager` class managing multiple windows such as the main dictation overlay, control panel, agent overlay, transcription preview, and tray integration, including OS-specific window behaviors.
- **[Manager System and Core Services](#2.3)** — Describes the specialized manager classes handling environment configuration, database access, clipboard management, sidecar processes, and other core services.
- **[IPC Communication Layer](#2.4)** — Covers the IPC handlers in the main process, the secure `electronAPI` exposed in the renderer preload script, and supporting type definitions enforcing safe cross-process messaging.

---

## Electron Process Architecture Overview

OpenWhispr’s architecture aligns with Electron’s multi-process model, primarily comprising:

- **Main Process** (Node.js): Controls native OS integration, window lifecycle, system permissions, background services, and native binary management.
- **Renderer Processes** (Chromium): Run sandboxed React frontend applications with context isolation.

The main process initializes core subsystems including the `WindowManager`, `TrayManager`, and IPC handlers from `ipcHandlers.js`. It also configures platform-specific behaviors and environment variables early during startup ([main.js:1-134](), [main.js:89-98]()).

The React UI bootstrap begins inside the renderer process, with the entry component `App.jsx` responsible for rendering the main dictation interface and coordinating frontend state ([src/App.jsx:1-169]()).

Communication between main and renderer happens exclusively through securely exposed IPC channels defined in the `preload.js` script. This context bridge exposes a curated `electronAPI` allowing the renderer to invoke backend operations and subscribe to events without exposing privileged Node.js APIs directly ([preload.js:1-136]()).

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        MainInit["Startup & Initialization<br/>main.js:1-134"]
        InitializeManagers["Initialize Core Managers<br/>main.js:212-221"]
        WindowMgr[/"WindowManager<br/>src/helpers/windowManager.js"/]
        TrayMgr[/"TrayManager<br/>src/helpers/tray.js"/]
        IPCHandlers[/"IPC Handlers<br/>src/helpers/ipcHandlers.js"/]
    end

    subgraph "Renderer Process (React / Chromium)"
        ReactApp["React UI Entry<br/>App.jsx"]
    end

    subgraph "Preload Script (IPC Bridge)"
        ElectronAPI["electronAPI<br/>preload.js"]
    end

    MainInit --> InitializeManagers
    InitializeManagers --> WindowMgr
    InitializeManagers --> TrayMgr
    InitializeManagers --> IPCHandlers
    WindowMgr -->|Controls| ReactApp
    ReactApp -->|IPC Renderer.invoke()| ElectronAPI
    ElectronAPI -->|ipcMain.handle()| IPCHandlers
    IPCHandlers --> WindowMgr
    IPCHandlers --> TrayMgr
```

**Sources:** [main.js:1-134](), [main.js:89-98](), [src/helpers/windowManager.js:47-169](), [src/helpers/ipcHandlers.js:1-151](), [preload.js:1-136](), [src/App.jsx:1-169]()

---

## Window Management System

OpenWhispr manages several distinct windows coordinated through a central `WindowManager` class. This manager handles:

- **Main Window:** A floating translucent dictation overlay with click-through interactivity mechanisms.
- **Control Panel:** The main UI window for accessing history, notes, and settings.
- **Agent Overlay:** A dedicated overlay for AI agent interactions and chat.
- **Transcription Preview Window:** Displays live transcription text during sessions.
- **System Tray Integration:** Manages tray icon, context menu, and platform-specific interaction.

The `WindowManager` also orchestrates window positioning, resizing logic, and platform-specific always-on-top behavior especially on Windows and macOS. It listens for global hotkeys and routes user events appropriately ([src/helpers/windowManager.js:47-169]()).

```mermaid
classDiagram
    class WindowManager {
        -mainWindow: BrowserWindow
        -controlPanelWindow: BrowserWindow
        -agentDictationPillWindow: BrowserWindow
        -tray: Tray
        +createMainWindow()
        +showControlPanel()
        +toggleAgentOverlay()
        +manageAlwaysOnTop()
    }

    class HotkeyManager {
        +registerGlobalHotkeys()
    }

    WindowManager --> HotkeyManager : owns
    WindowManager --> BrowserWindow : manages multiple
    WindowManager --> Tray : manages system tray
```

**Sources:** [src/helpers/windowManager.js:47-169](), [src/helpers/tray.js:7-14]()

---

## Manager System and Core Services

The application uses a modular manager pattern where each manager encapsulates a domain:

| Manager             | Responsibility                                                                           | Location                          |
|---------------------|------------------------------------------------------------------------------------------|---------------------------------|
| `EnvironmentManager` | Loads and persists environment config and encrypted secrets (.env, secure storage).      | [src/helpers/environment.js]()   |
| `DatabaseManager`    | SQLite database access, schema management, and transcription history persistence.         | [CLAUDE.md:14-14]() (referenced)|
| `ClipboardManager`   | Cross-platform clipboard access and paste automation strategies.                         | [CLAUDE.md:55-58]() (referenced)|
| `HotkeyManager`      | Global hotkey registration and handling, integrated with WindowManager.                  | [src/helpers/windowManager.js]() |
| `Sidecar Registry`   | Tracks background transcription and AI reasoning sidecars and manages their lifecycles. | [src/helpers/ipcHandlers.js:70-75]() |
| `WhisperManager`     | Manages whisper.cpp local transcription server lifecycle, model management, GPU usage.   | [src/helpers/whisper.js:58-184]()|

These manager classes interact under the orchestration of IPC handlers to coordinate multi-component operations like transcription, AI reasoning, and UI updates.

**Sources:** [src/helpers/environment.js:68-213](), [src/helpers/ipcHandlers.js:1-151](), [src/helpers/whisper.js:58-184]()

---

## IPC Communication Layer

Communication between the tightly sandboxed renderer and the privileged main process relies on a clear IPC protocol enforced via the `preload.js` script and IPC handlers:

- The **preload bridge** exposes a secure `electronAPI` object with asynchronous methods and event subscriptions to the renderer process ([preload.js:60-136]()).
- The **main process IPC handlers** are implemented in `ipcHandlers.js`, which processes incoming requests, relays commands to managers, and returns promises with serialized results or errors ([src/helpers/ipcHandlers.js:35-45]()).
- This communication ensures security by forbidding direct Node.js API access from the renderer and serializing error information for consistent handling.
  
Interaction is typically initiated by React UI components or custom hooks invoking methods on `electronAPI`. The IPC handlers then delegate to appropriate managers (e.g., `WindowManager`, `DatabaseManager`, `WhisperManager`) and return results.

```mermaid
graph LR
    subgraph "Renderer Process (React)"
        ReactUI["ControlPanel.tsx, App.jsx"]
        Hooks["useSettings.ts, useAudioRecording.ts"]
    end

    subgraph "Preload Script (IPC Bridge)"
        ElectronAPI["window.electronAPI<br/>preload.js"]
    end

    subgraph "Main Process"
        IPCHandlers["ipcMain Handlers<br/>src/helpers/ipcHandlers.js"]
        WindowMgr["WindowManager"]
        DBMgr["DatabaseManager"]
        WhisperMgr["WhisperManager"]
    end

    ReactUI --> Hooks
    Hooks --> ElectronAPI
    ElectronAPI -- IPC invoke --> IPCHandlers
    IPCHandlers --> WindowMgr
    IPCHandlers --> DBMgr
    IPCHandlers --> WhisperMgr
    WindowMgr -- sends events --> ElectronAPI
    ElectronAPI -- event listener callbacks --> Hooks
```

**Sources:** [preload.js:63-136](), [src/helpers/ipcHandlers.js:35-45](), [src/helpers/ipcHandlers.js:70-75](), [src/helpers/windowManager.js:47-169]()

---

## Summary

OpenWhispr's architecture is comprised of:

- A **main Electron process** managing OS/native integrations, multiplexing multiple windows, and running core managers for environment, database, clipboard, and transcription services.
- A **renderer process** running a React frontend inside a sandboxed Chromium context, interacting with the main process solely via a well-defined IPC bridge.
- Multiple **manager subsystems** encapsulated into classes responsible for different domains like window control, transcription backend lifecycles (`WhisperManager`), and global input (hotkeys, clipboard).
- A **secure IPC communication layer** implemented with Electron's `contextBridge` and `ipcMain` handlers facilitating command/query exchanges and event streams, providing a strict security boundary.

For a deeper dive into each of these key subsystems and their inner workings, please refer to their respective child pages:

- [Electron Process Architecture](#2.1)
- [Window Management System](#2.2)
- [Manager System and Core Services](#2.3)
- [IPC Communication Layer](#2.4)

---

**Sources:**  
[main.js:1-134]()  
[src/helpers/windowManager.js:47-169]()  
[src/helpers/ipcHandlers.js:1-151]()  
[preload.js:1-136]()  
[src/App.jsx:1-169]()  
[src/helpers/environment.js:68-213]()  
[src/helpers/whisper.js:58-184]()

---

# Page: Electron Process Architecture

# Electron Process Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/AppRouter.jsx](src/AppRouter.jsx)
- [src/components/CompactAuthenticationFlow.tsx](src/components/CompactAuthenticationFlow.tsx)
- [src/components/ReauthenticationScreen.tsx](src/components/ReauthenticationScreen.tsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [src/main.jsx](src/main.jsx)
- [src/utils/controlPanelWindowMode.ts](src/utils/controlPanelWindowMode.ts)
- [test/components/compactAuthenticationFlow.test.js](test/components/compactAuthenticationFlow.test.js)
- [test/components/controlPanelWindowMode.test.js](test/components/controlPanelWindowMode.test.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



## Purpose and Scope

This document details OpenWhispr's Electron process architecture, focusing on the strict separation between the **main process** (Node.js backend) and the **renderer process** (React frontend). It explains the entry point in the renderer (`AppRouter.jsx`), how the main process initializes and manages windows and core services, and how both sides communicate securely through IPC (Inter-Process Communication). This architecture enables a secure, stable, and performant desktop dictation application with local and cloud transcription and AI reasoning capabilities.

For detailed explanations of the supporting manager classes running in the main process, see [Manager System and Core Services](). For thorough documentation of the IPC communication implementation and patterns, see [IPC Communication Layer]().

---

## Two-Process Model Overview

OpenWhispr uses Electron’s classic two-process architecture:

- **Main Process:** Runs Node.js code with full system capabilities and direct access to the OS, hardware, and native binaries.
- **Renderer Process:** Runs a Chromium browser environment, sandboxed from Node.js for security, running the React application and UI.

This separation enforces security by keeping sensitive native operations away from the renderer, which only interacts with the main process via curated IPC channels.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph Main["Main Process (Node.js)"]
        MainJS["main.js<br/>Entry & Orchestration"]
        Managers["Manager Layer<br/>WindowManager, TrayManager, HotkeyManager"]
        IPCHandlers["IPC Handlers<br/>ipcMain.handle channels"]
        NativeBinaries["Native Binary Launch<br/>whisper.cpp, sherpa-onnx, llama-server"]
    end

    subgraph Preload["IPC Bridge (preload.js)"]
        PreloadScript["preload.js<br/>Secure API Exposure"]
        ContextBridge["contextBridge<br/>window.electronAPI"]
    end

    subgraph Renderer["Renderer Process (Chromium)"]
        ReactApp["React Application<br/>Entry via AppRouter.jsx"]
        ReactHooks["React Hooks<br/>useSettings, useAudioRecording..."]
        BrowserAPIs["Browser APIs<br/>MediaRecorder, localStorage, Fetch"]
    end

    MainJS --> Managers
    MainJS --> IPCHandlers
    Managers --> NativeBinaries

    IPCHandlers <--- "IPC Channels" ---> ContextBridge
    ContextBridge <--- "exposeInMainWorld" ---> PreloadScript

    ReactApp --> ReactHooks
    ReactHooks -->|"window.electronAPI.invoke()"| PreloadScript
    ReactApp --> BrowserAPIs
```

**Sources:**  
[main.js:14-24](), [src/helpers/windowManager.js:1-69](), [src/main.jsx:1-37](), [src/AppRouter.jsx:1-45]()

---

## Main Process Architecture

### Initialization and Platform Adjustments

The application's main process starts at **`main.js`**. It performs early platform-specific setup such as:

- Relaunching on Linux Wayland with `--ozone-platform=x11` for windowing compatibility [main.js:1-17]()  
- Configuring Windows taskbar grouping via a channel-specific AppUserModelId [main.js:130-134]()  
- Adjusting command-line switches for transparent windows and compositor compatibility on Linux and Windows [main.js:100-115]()  
- Loading user environment variables from `.env` files in user data dirs before initializing hotkeys to ensure keys like `DICTATION_KEY` are available early [main.js:85-100]()

### Application Lifecycle Flow

```mermaid
graph TB
    Start["main.js start"]
    PlatformCheck["Platform-specific relaunch & flag setup"]
    LoadEnv["Load Environment Variables (.env files)"]
    AppReady["app.whenReady() event"]
    InitManagers["Initialize core Managers (WindowManager, etc.)"]
    CreateMainWindow["WindowManager.createMainWindow()"]
    RegisterHotkeys["WindowManager.initializeHotkey() and related setup"]
    Ready["App fully initialized"]

    Start --> PlatformCheck
    PlatformCheck --> LoadEnv
    LoadEnv --> AppReady
    AppReady --> InitManagers
    InitManagers --> CreateMainWindow
    CreateMainWindow --> RegisterHotkeys
    RegisterHotkeys --> Ready
```

**Sources:**  
[main.js:1-140](), [src/helpers/windowManager.js:47-117]()

### Manager Layer

The main process orchestrates key managers responsible for:

| Manager                | Responsibility                                            | File Reference                          |
|------------------------|-----------------------------------------------------------|---------------------------------------|
| `WindowManager`        | Manages app windows (main, control panel, overlays), window state, events, and interactivity modes | [src/helpers/windowManager.js:47-168]() |
| `TrayManager`          | Creates and manages the system tray icon and menu         | [src/helpers/tray.js] (not shown fully)|
| `HotkeyManager`        | Global shortcut registrations and system-level key hooks  | [src/helpers/windowManager.js:94]()     |
| `DevServerManager`     | Manages dev server lifecycle during development            | [src/helpers/windowManager.js:10-26]() |

The `WindowManager` is pivotal, creating windows with secure configurations, handling OS-specific window interactions, and loading event listeners like `did-fail-load` for error dialogs [src/helpers/windowManager.js:119-133]().

### Single Instance Enforcement

OpenWhispr enforces a single running instance to prevent conflicts in database access and hotkeys.

```js
const gotSingleInstanceLock = app.requestSingleInstanceLock();

if (!gotSingleInstanceLock) {
  app.exit(0);
}
```

**Source:** [main.js:212-216]()

### Window Interactivity Handling

The floating dictation panel has a custom interactivity model:

- On Windows, it avoids mouse event ignoring due to unreliable click forwarding.
- On other platforms, it enables ignoring mouse events with forwarding to support click-through when inactive.

```js
setMainWindowInteractivity(shouldCapture) {
  if (process.platform === "win32") {
    this.mainWindow.setIgnoreMouseEvents(false);
    return;
  }
  if (shouldCapture) {
    this.mainWindow.setIgnoreMouseEvents(false);
  } else {
    this.mainWindow.setIgnoreMouseEvents(true, { forward: true });
  }
}
```

**Source:** [src/helpers/windowManager.js:109-126]()

---

## Renderer Process Architecture

### React Application Entry

The renderer process starts in `src/main.jsx`, creating the React root and rendering `AppRouter.jsx` inside multiple context providers:

- `I18nextProvider` for translations
- `SettingsProvider` for app configuration state
- `ToastProvider` for UI toast notifications

The root render tree waits for hydration and safety with an `ErrorBoundary` to catch runtime errors.

```jsx
import ReactDOM from "react-dom/client";
import AppRouter from "./AppRouter.jsx";
// ...other imports...

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    <ErrorBoundary>
      <I18nextProvider i18n={i18n}>
        <SettingsProvider>
          <ToastProvider>
            <AppRouter />
          </ToastProvider>
        </SettingsProvider>
      </I18nextProvider>
    </ErrorBoundary>
  </React.StrictMode>
);
```

**Sources:** [src/main.jsx:1-37](), [src/AppRouter.jsx:1-45]()

### `AppRouter.jsx` Role and Routing Decisions

`AppRouter.jsx` acts as the renderer’s top-level router that:

- Checks URL parameters to decide rendering specialized overlays such as Meeting Notification, Update Notification, or Agent Dictation Pill overlay.
- Falls back to the main app UI (`App.jsx`) otherwise.
- Manages onboarding and reauthentication states, controlling the display of the onboarding UI and control panel windows.

```jsx
export default function AppRouter() {
  // Detect and render overlays based on URL query params
  if (params.includes("meeting-notification=true")) {
    return <MeetingNotificationOverlay />;
  }
  if (params.includes("update-notification=true")) {
    return <UpdateNotificationOverlay />;
  }
  if (params.includes("agent-dictation-pill=true")) {
    return <AgentDictationPillOverlay />;
  }
  // Normal app UI
  return <MainApp />;
}
```

This conditional routing enables multiple windows to share the same renderer executable with distinct UI roles based on query parameters.

**Sources:** [src/AppRouter.jsx:25-45]()

---

## IPC Communication Bridge

### Bidirectional IPC Model

Electron setup uses **`ipcMain`** handlers in the main process and **`contextBridge`** exposure in the preload script to allow the renderer to asynchronously invoke main process functions and receive events securely.

- The `preload.js` script exposes a sanitized API as `window.electronAPI` in the renderer.
- Renderer code invokes main process methods as Promise-returning calls.
- The main process responds and can send event updates back.

---

### Sample IPC Call Flow: Resize Main Window

```mermaid
sequenceDiagram
  participant Renderer as "Renderer (React)"
  participant Preload as "preload.js (ContextBridge)"
  participant Main as "Main Process (Node.js)"
  participant WindowMgr as "WindowManager"

  Renderer->>Preload: window.electronAPI.resizeMainWindow('BASE')
  Preload->>Main: ipcMain.handle('resize-main-window')
  Main->>WindowMgr: resizeMainWindow('BASE')
  WindowMgr-->>Main: { success: true, bounds: {...} }
  Main-->>Preload: return result
  Preload-->>Renderer: Promise resolves with result
```

---

### Main Process Push Events

Besides command invocation, the main process pushes events to the renderer, e.g.:

- Window visibility updates
- Tray icon state changes
- Meeting and update notifications

This is usually done by emitting events via `ipcRenderer.on` set up from the preload script.

---

## Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
  DictationApp["OpenWhispr Desktop Dictation App"]
  MainProcess["Main Process<br/>Node.js Backend"]
  RendererProcess["Renderer Process<br/>React Frontend"]
  IPCBridge["IPC Bridge (preload.js)"]
  AppRouter["AppRouter.jsx<br/>React Entry Point"]
  WindowManager["WindowManager Class<br/>Window & Hotkey management"]
  nativeBin["Native Binary Processes<br/>whisper.cpp, sherpa-onnx, llama-server"]

  DictationApp --> MainProcess
  DictationApp --> RendererProcess
  MainProcess --> IPCBridge
  RendererProcess --> IPCBridge
  RendererProcess --> AppRouter
  MainProcess --> WindowManager
  WindowManager --> nativeBin
  IPCBridge --- AppRouter
  IPCBridge --- WindowManager
```

**Sources:** [main.js:14-24](), [src/helpers/windowManager.js:47-117](), [src/main.jsx:1-37](), [src/AppRouter.jsx:1-45]()

---

## Summary Table: Key Code Locations for Process Architecture

| Concept                       | Code Entity / File                  | Lines / Description                   |
|------------------------------|-----------------------------------|-------------------------------------|
| Electron main process entry   | `main.js`                         | Lines 1–140 for startup, platform setup |
| Window management core       | `WindowManager` class             | [src/helpers/windowManager.js:47-117]() |
| Renderer entry point React    | `src/main.jsx`                    | React root + context providers       |
| React app routing             | `AppRouter.jsx`                   | Routing for overlays and main app    |
| IPC communication handlers   | `ipcMain` handlers in main process| Spread over main.js and helpers      |
| IPC bridge exposure          | `preload.js` (implied)            | Implements `window.electronAPI`       |

---

## Conclusion

OpenWhispr's Electron Process architecture cleanly splits the responsibilities:

- The **main process** handles native OS integration, binary management, application lifecycle, and window management.
- The **renderer process** hosts the React UI, user interaction, and frontend state.
- Communication between these is mediated by a secure IPC bridge ensuring no direct Node.js access in the renderer.  
- The `AppRouter.jsx` provides the entry point into the React app with context-sensitive window roles and overlays.

This architecture supports maintainability and security while enabling powerful local and cloud transcription features wrapped in rich React UI components.

---

# Sources

- [main.js:1-140]()  
- [main.js:212-216]()  
- [src/helpers/windowManager.js:1-169]()  
- [src/main.jsx:1-37]()  
- [src/AppRouter.jsx:1-45]()

---

# Page: Window Management System

# Window Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/components/MeetingNotificationOverlay.tsx](src/components/MeetingNotificationOverlay.tsx)
- [src/components/UpdateNotificationOverlay.tsx](src/components/UpdateNotificationOverlay.tsx)
- [src/components/meetingNotificationModel.ts](src/components/meetingNotificationModel.ts)
- [src/helpers/electronProcessIds.js](src/helpers/electronProcessIds.js)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/meetingAudioActivityMonitor.js](src/helpers/meetingAudioActivityMonitor.js)
- [src/helpers/meetingAutoEndController.js](src/helpers/meetingAutoEndController.js)
- [src/helpers/meetingRecordingSession.ts](src/helpers/meetingRecordingSession.ts)
- [src/helpers/tray.js](src/helpers/tray.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowConfig.js](src/helpers/windowConfig.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [test/helpers/meetingNotificationModel.test.js](test/helpers/meetingNotificationModel.test.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



## Purpose and Scope

The Window Management System controls the lifecycle, configuration, and behavior of OpenWhispr's specialized windows: the floating dictation overlay, the control panel, agent overlays, and transcription preview. It handles platform-specific always-on-top behavior, window interactivity modes (click-through vs capture), dynamic resizing, and integration with the hotkey system for dictation control.

---

## Window Architecture

OpenWhispr maintains a multi-window architecture where each window is configured for a specific role in the dictation and AI workflow.

### Window Entity Relationship

This diagram maps the high-level window concepts to their respective Electron `BrowserWindow` instances and configuration objects inside the `WindowManager` class.

```mermaid
graph TB
    subgraph "Window Management System"
        WM["WindowManager<br/>(src/helpers/windowManager.js)"]
    end
    
    subgraph "Main Window (Dictation Overlay)"
        MW["mainWindow<br/>BrowserWindow"]
        MWProps["MAIN_WINDOW_CONFIG<br/>• ~176x120 transparent<br/>• Frameless\n• Always-on-top\n• Click-through capable"]
        MWContent["App.jsx<br/>Floating mic button"]
    end
    
    subgraph "Control Panel Window"
        CPW["controlPanelWindow<br/>BrowserWindow"]
        CPWProps["CONTROL_PANEL_CONFIG<br/>• 1200x800 opaque\n• Frameless with titlebar\n• Minimizable/Maximizable"]
        CPWContent["ControlPanel.tsx<br/>Settings & History"]
    end

    subgraph "Agent Overlay"
        AW["agentDictationPillWindow<br/>BrowserWindow"]
        AWProps["AGENT_DICTATION_PILL_SIZE\n• ~176x120\n• Draggable\n• Side-panel style\n• Floating overlay"]
        AWContent["AgentChat.tsx (React component)"]
    end

    subgraph "Transcription Preview"
        TPW["transcriptionPreviewWindow<br/>BrowserWindow"]
        TPWProps["TRANSCRIPTION_PREVIEW_CONFIG\n• Dynamic width/height\n• Non-focusable\n• Floating above mic"]
    end
    
    WM --> MW
    WM --> CPW
    WM --> AW
    WM --> TPW
    MW --> MWProps
    CPW --> CPWProps
    AW --> AWProps
    TPW --> TPWProps
```

---

| Window                     | Purpose                         | Visibility         | Interaction Mode                      |
|----------------------------|--------------------------------|--------------------|-------------------------------------|
| **Main Window**             | Floating dictation overlay      | Always-on-top      | Click-through or capture toggleable |
| **Control Panel**           | Settings, history, notes        | Normal window       | Standard window interaction          |
| **Agent Overlay (Dictation Pill)**| AI agent chat and command UI | Floating           | Fully interactive                    |
| **Transcription Preview**   | Real-time transcription feedback| Floating above mic  | Non-interactive (transparent)       |
| **Notification Windows**    | Meeting detection, updates      | Overlay toast      | Interactive on hover                 |

**Sources:** [src/helpers/windowManager.js:47-117](), [src/helpers/windowConfig.js:30-152]()

---

## Window Configuration Constants

Window configurations are centralized in `src/helpers/windowConfig.js` to deliver consistent window sizes and platform-appropriate window types.

### Window Size States

The floating dictation panel (main window) supports several size states keyed by names:

```js
const WINDOW_SIZES = {
  BASE: { width: 176, height: 120 },             // Default floating pill size
  RECORDING: { width: 208, height: 120 },        // Larger during recording visual
  DICTATION_ERROR: { width: 176, height: 112 },  // Error panel size
  WITH_MENU: { width: 240, height: 280 },        // Expanded menu open
  WITH_TOAST: { width: 400, height: 500 },       // Full toast notification size
  EXPANDED: { width: 400, height: 500 },         // Max expanded panel
  ASSISTANT: { width: 400, height: 548 }         // Assistant panel size
};
```

**Sources:** [src/helpers/windowConfig.js:128-145]()

### Platform-Specific Window Types for Overlays

To ensure overlays behave naturally with the window manager and compositor, the window `type` attribute is resolved dynamically, especially on Linux Wayland sessions:

| Platform          | Desktop Environment / Session       | Main Overlay Window Type   | Notification / Floating Overlay Type  |
|-------------------|------------------------------------|----------------------------|--------------------------------------|
| macOS             | -                                  | `panel`                    | `panel`                              |
| Linux (Wayland)   | Gnome                              | `normal`                   | `toolbar`                            |
| Linux (Wayland)   | KDE                                | `normal`                   | `normal`                             |
| Linux (Wayland)   | Sway                               | `toolbar`                  | `notification`                       |
| Linux (X11 or Other)| Various                          | `toolbar`                  | `toolbar`                           |
| Windows           | -                                  | `normal`                   | `normal`                             |

This behavior is determined by the `resolveOverlayWindowType` function in `windowConfig.js` based on the platform and session information.

**Sources:** [src/helpers/windowConfig.js:7-29](), [main.js:110-121]()

---

## WindowManager Class Structure

The `WindowManager` class (`src/helpers/windowManager.js`) orchestrates all window instantiations, event handling, and inter-window communication. It manages:

- Creation and lifecycle of main, control panel, agent overlay, transcription preview windows
- Hotkey integration for dictation start/stop
- Drag management for floating windows
- Tray icon integration
- Window visibility states and toggling
- Platform-specific window behavior

### Key responsibilities and fields:

- `mainWindow`: Floating dictation overlay (`BrowserWindow`)
- `controlPanelWindow`: Settings and history UI (`BrowserWindow`)
- `agentDictationPillWindow`: Agent overlay for AI commands (`BrowserWindow`)
- `transcriptionPreviewWindow`: Real-time transcription display (`BrowserWindow`)
- `tray`: System tray icon
- `hotkeyManager`: Instance of `HotkeyManager` for global shortcuts
- `dragManager`: Instance of `DragManager` for window dragging
- Various timers and state flags for onboarding, notifications, and dictation lifecycle

### WindowManager Class Diagram

```mermaid
classDiagram
    class WindowManager {
        - mainWindow: BrowserWindow
        - controlPanelWindow: BrowserWindow
        - agentDictationPillWindow: BrowserWindow
        - transcriptionPreviewWindow: BrowserWindow
        - tray: Tray
        - hotkeyManager: HotkeyManager
        - dragManager: DragManager
        - _dictationLifecycleState: DICTATION_LIFECYCLE
        - _agentDictationPillReady: bool
        + createMainWindow(): Promise<void>
        + createControlPanelWindow(): Promise<void>
        + createAgentWindow(): Promise<void>
        + createTranscriptionPreviewWindow(): Promise<void>
        + setMainWindowInteractivity(shouldCapture: bool): void
        + resizeMainWindow(sizeKey: string): Promise<void>
        + enforceMainWindowOnTop(): void
        + dismissMeetingNotification(options): void
        + onBeforeQuitHandler(): void
        ...
    }

    class HotkeyManager {
        <<singleton>>
    }

    class DragManager {
        <<singleton>>
    }

    class TrayManager {
        + createTray(): Promise<void>
        + toggleControlPanelFromTray(): Promise<void>
    }

    WindowManager --> HotkeyManager
    WindowManager --> DragManager
    WindowManager --> TrayManager
```

**Sources:** [src/helpers/windowManager.js:47-117](), [src/helpers/tray.js:1-152]()

---

### Interactivity and Click-Through Behavior

The main floating window toggles between interactive and click-through modes to allow users to interact when needed but remain unobtrusive otherwise:

- When not capturing input, the window is made click-through with `setIgnoreMouseEvents(true, { forward: true })`, allowing mouse events to pass through the window to underlying applications.
- When interactivity is required (e.g., during dictation or user interaction), `setIgnoreMouseEvents(false)` enables normal input handling.
- On Windows, due to quirks in occlusion tracking, special flags and switches prevent rendering issues.

Notification overlays (meeting detection, update notifications) enable interactivity only while hovered, switching to click-through otherwise to avoid blocking user input.

**Sources:** [src/helpers/windowManager.js:107-137](), [src/helpers/windowConfig.js:102-170]()

---

## Transcription Preview Window

The transcription preview window provides non-intrusive, real-time feedback showing the transcription as it is recognized, positioned above the mic button.

- **Configuration**: Based on `TRANSCRIPTION_PREVIEW_CONFIG`, this window is always on top but not focusable or interactive [src/helpers/windowConfig.js:128-152]().
- **Positioning**: It is anchored just above the main dictation window (mic pill) with a small vertical gap [src/helpers/windowConfig.js:185-204]().
- **Sizing Limits**: Constrained to min 400x96 and max 640x520 pixels [src/helpers/windowConfig.js:123-130]().
- **Rendering and IPC**: The React component `TranscriptionPreviewOverlay` listens for IPC events `onPreviewText` and `onPreviewAppend` to update its text dynamically without stealing keyboard focus [src/components/TranscriptionPreviewOverlay.tsx]().
- This window is created via `WindowManager.createTranscriptionPreviewWindow()` and managed alongside the main window.

**Sources:** [src/helpers/windowManager.js:28-45](), [src/helpers/windowConfig.js:120-152](), [src/components/TranscriptionPreviewOverlay.tsx:120-142]()

---

## Agent Overlay System

The agent overlay is an interactive floating window used to communicate with OpenWhispr's AI assistant, reasoning engines, and tools.

- Triggered by calling `WindowManager.createAgentWindow()`, which creates or focuses a dedicated window.
- Loads the main app renderer with an `?agent=true` URL parameter instructing the React frontend to display the agent chat UI (`AgentChat` component).
- The window uses `AGENT_DICTATION_PILL_SIZE` for its dimensioning (approx. 176x120) and supports dragging.
- Animations and interaction state like `_agentAnimationState` govern the smooth opening/closing and visual feedback of the agent pill.
- Its lifecycle and visibility are managed tightly by the `WindowManager`.

**Sources:** [src/helpers/windowManager.js:186-202]()

---

## Platform-Specific Always-On-Top Behavior

To keep floating windows visible above all other applications without interference, the system employs platform-dependent always-on-top levels:

| Platform        | Implementation Detail                                                                                                 |
|-----------------|-----------------------------------------------------------------------------------------------------------------------|
| **macOS**       | Uses `setAlwaysOnTop(true, "floating", 1)` with `setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true })` to ensure the overlay appears even over fullscreen applications like Keynote or browsers [src/helpers/windowConfig.js:206-215]().|
| **Windows**     | Uses `setAlwaysOnTop(true, "pop-up-menu")` for stable top-most placement above other windows [src/helpers/windowConfig.js:221]().|
| **Linux (Gnome)**| Uses `setAlwaysOnTop(true, "floating")` to properly float over standard windows [src/helpers/windowConfig.js:223]().|
| **Linux (Other)**| Uses `setAlwaysOnTop(true, "screen-saver")` to make overlay stay above XWayland windows and miscellaneous desktop elements [src/helpers/windowConfig.js:226]().|

These platform-specific strategies ensure user interactions with the dictation overlay and related UI elements remain fluid and uninterrupted.

**Sources:** [src/helpers/windowConfig.js:206-228]()

---

## Notification Overlays

OpenWhispr uses custom frameless Electron windows for notification overlays instead of native OS notifications, enabling consistent UI and richer control.

### Meeting Notification Overlay

- Rendered by the `MeetingNotificationOverlay` React component.
- Displays meeting detection alerts with "start" or "join" actions.
- Supports user dismissal with swipe gestures (> 80px horizontal movement) and interactive buttons.
- Sends user action responses back to main via `window.electronAPI.meetingNotificationRespond` IPC calls.
- Automatically hides after a timeout or when dismissed.
- Reacts to mouse hover by enabling interactivity for the notification window.

### Update Notification Overlay

- Rendered by the `UpdateNotificationOverlay` React component.
- Shows new version update notifications with a CTA ("Update") button.
- Supports dismissal and automatic hiding.
- Interactions are communicated through IPC to trigger update installations.

These overlays are positioned as always-on-top windows with custom enter/exit animations to ensure a smooth user experience without stealing focus unnecessarily.

**Sources:** [src/components/MeetingNotificationOverlay.tsx:1-189](), [src/components/UpdateNotificationOverlay.tsx:1-112]()

---

## Lifecycle and Usage Flow

### Window Creation Flow

1. **Current Display Detection**: On creating windows like the main or control panel, `screen.getCursorScreenPoint()` and `screen.getDisplayNearestPoint()` identify the display where the cursor currently resides.
2. **Bounds Calculation**: Using utilities from `WindowPositionUtil` (e.g., `getMainWindowPosition`), window bounds are calculated to position windows intelligently within the visible work area, avoiding taskbars and docks.
3. **BrowserWindow Creation**: The window is created with platform-adjusted configuration including frameless mode, transparency, and window type.
4. **URL Loading**: Content is loaded differently depending on environment:
   - In development, the window loads the React ViteDev server URL (e.g., `http://localhost:3000` or other port).
   - In production, loads local `index.html` from the packaged app's resources.
   Query parameters like `?agent=true` or `?preview=true` route the renderer to show specialized interfaces.
5. **Event Handlers**: Web contents are monitored for load failure or finish events to handle reloads or error dialogs.
6. **Platform Fixes**: On Linux and Windows, command line switches and occlusion feature disables are applied to improve transparency and animation smoothness.

### Clean Shutdown

- Before the app quits (`app`'s `before-quit` event), the `WindowManager` sets a flag `isQuitting` to signal windows to close fully instead of hiding.
- It also unregisters all global hotkeys for clean exit.

**Sources:** [src/helpers/windowManager.js:119-170](), [src/helpers/windowConfig.js:150-174](), [main.js:100-150]()

---

# Summary Diagram: Natural Language Components to Code Entities

```mermaid
graph LR
    DictationOverlay["Dictation Overlay UI (Floating mic)"]
    ControlPanel["Control Panel (Settings, History)"]
    AgentOverlay["Agent Overlay (AI Chat)"]
    TranscriptionPreview["Transcription Preview Window"]
    NotificationOverlay["Notification Overlays (Meeting & Update)"]

    WindowManager["WindowManager (src/helpers/windowManager.js)"]
    HotkeyManager["HotkeyManager (src/helpers/hotkeyManager.js)"]
    TrayManager["TrayManager (src/helpers/tray.js)"]
    DragManager["DragManager (src/helpers/dragManager.js)"]

    MAIN_WINDOW_CONFIG["MAIN_WINDOW_CONFIG (src/helpers/windowConfig.js)"]
    CONTROL_PANEL_CONFIG["CONTROL_PANEL_CONFIG (src/helpers/windowConfig.js)"]
    AGENT_DICTATION_PILL_SIZE["AGENT_DICTATION_PILL_SIZE (src/helpers/windowConfig.js)"]
    TRANSCRIPTION_PREVIEW_CONFIG["TRANSCRIPTION_PREVIEW_CONFIG (src/helpers/windowConfig.js)"]

    MeetingNotificationOverlay["MeetingNotificationOverlay.tsx"]
    UpdateNotificationOverlay["UpdateNotificationOverlay.tsx"]

    DictationOverlay -->|Managed by| WindowManager
    ControlPanel -->|Managed by| WindowManager
    AgentOverlay -->|Managed by| WindowManager
    TranscriptionPreview -->|Managed by| WindowManager
    NotificationOverlay -->|Rendered by| MeetingNotificationOverlay
    NotificationOverlay -->|Rendered by| UpdateNotificationOverlay

    WindowManager --> HotkeyManager
    WindowManager --> TrayManager
    WindowManager --> DragManager

    WindowManager --> MAIN_WINDOW_CONFIG
    WindowManager --> CONTROL_PANEL_CONFIG
    WindowManager --> AGENT_DICTATION_PILL_SIZE
    WindowManager --> TRANSCRIPTION_PREVIEW_CONFIG
```

---

# Summary Table: Window Types and Config Files

| Window Type              | BrowserWindow Field           | Configuration Constant             | Key Source File                    |
|--------------------------|------------------------------|----------------------------------|----------------------------------|
| Dictation Overlay (Main) | `mainWindow`                  | `MAIN_WINDOW_CONFIG`              | `src/helpers/windowConfig.js`    |
| Control Panel            | `controlPanelWindow`          | `CONTROL_PANEL_CONFIG`            | `src/helpers/windowConfig.js`    |
| Agent Overlay (Pill)     | `agentDictationPillWindow`   | `AGENT_DICTATION_PILL_SIZE`       | `src/helpers/windowConfig.js`    |
| Transcription Preview    | `transcriptionPreviewWindow` | `TRANSCRIPTION_PREVIEW_CONFIG`    | `src/helpers/windowConfig.js`    |
| Meeting Notification     | Custom frameless window       | Dynamic via React component       | `src/components/MeetingNotificationOverlay.tsx` |
| Update Notification      | Custom frameless window       | Dynamic via React component       | `src/components/UpdateNotificationOverlay.tsx`  |

---

## References

- `src/helpers/windowManager.js:1-169` (WindowManager class, window lifecycle)
- `src/helpers/windowConfig.js:1-180` (Window sizes, configs, platform types)
- `src/helpers/tray.js:1-152` (Tray integration)
- `src/components/MeetingNotificationOverlay.tsx:1-189` (Meeting notifications UI)
- `src/components/UpdateNotificationOverlay.tsx:1-112` (Update notifications UI)
- `main.js:100-150` (Platform-specific window flags and app initialization)

---

This page completes the detailed technical description of OpenWhispr's Window Management System, providing developers with class responsibilities, configuration details, window lifecycle methods, and cross-platform considerations.

---

# Page: Manager System and Core Services

# Manager System and Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [scripts/download-qdrant.js](scripts/download-qdrant.js)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/qdrantManager.js](src/helpers/qdrantManager.js)
- [src/helpers/sidecarPidFile.js](src/helpers/sidecarPidFile.js)
- [src/helpers/sidecarReaper.js](src/helpers/sidecarReaper.js)
- [src/helpers/sidecarRegistry.js](src/helpers/sidecarRegistry.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [test/helpers/sidecarPidFile.test.js](test/helpers/sidecarPidFile.test.js)
- [test/helpers/sidecarReaper.test.js](test/helpers/sidecarReaper.test.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



## Purpose and Scope

The Manager System in OpenWhispr encapsulates core functional areas into dedicated manager classes and services. Each manager is responsible for specific domains such as environment and configuration management, database interaction, clipboard automation, window lifecycle control, and sidecar binary orchestration. Core services include transcription model management and AI inference systems that interact with these managers via IPC.

This page provides an in-depth technical explanation of these manager classes, their responsibilities, interrelations, initialization lifecycle, and their roles within the main process of the Electron app.

---

## Manager Initialization Lifecycle

Managers are initialized in two phases within the main process after Electron's `app.whenReady()` event. Initialization is split to prioritize essential managers needed before UI windows are created, and defer auxiliary managers until after UI is visible for a smoother startup experience.

```mermaid
sequenceDiagram
    participant AppReady as "app.whenReady()"
    participant InitializeCore as "initializeCoreManagers()"
    participant Managers as "Manager Instances"
    participant IPCHandlers as "IPCHandlers Setup"
    participant CreateWindows as "WindowManager.createMainWindow / createControlPanelWindow"
    participant InitializeDeferred as "initializeDeferredManagers()"
    participant Warmup as "whisperManager.start / parakeetManager.start"
    
    AppReady->>InitializeCore: "Phase 1: Core Manager Instantiation"
    InitializeCore->>Managers: "Instantiate EnvironmentManager, DatabaseManager"
    InitializeCore->>Managers: "Instantiate ClipboardManager, WhisperManager, ParakeetManager, UpdateManager"
    InitializeCore->>IPCHandlers: "Register IPC Handlers linking to Managers"
    
    InitializeCore->>CreateWindows: "Create and show UI windows"
    
    CreateWindows->>InitializeDeferred: "Phase 2: Deferred Manager Instantiation"
    InitializeDeferred->>Managers: "Instantiate TrayManager, GlobeKeyManager, etc."
    
    par Warmup:
        Managers->>WhisperManager: "initializeAtStartup() - async"
        Managers->>ParakeetManager: "initializeAtStartup() - async"
```

Initialization segregates critical managers necessary for immediate app functionality and window management from deferred managers that add platform integrations or tray functionality.

**Sources:** [main.js:430-490](), [src/helpers/database.js:8-12](), [src/helpers/environment.js:59-62]()

---

## Core Managers Overview

### EnvironmentManager

`EnvironmentManager` owns environment configuration and secret management with layered persistence:

- Loads environment variables from a `.env` file located in the Electron user data directory.
- Manages a list of sensitive keys (API keys, tokens) defined in `SECRET_KEYS` and `PERSISTED_KEYS`.
- Automates secure secret storage and retrieval by encrypting secrets to per-key `.enc` files, deferring plaintext `.env` usage.
- Supports migration of plaintext secrets to encrypted storage during initialization.
- Provides atomic file writes with cleanup and recovery safeguards.

**Key Implementation Details:**

- Uses `dotenv` to load .env files from various fallback paths.
- Employs `secretCrypto` module to encrypt and decrypt secrets transparently.
- Migration logic migrates secrets on first run after update with a sentinel file.
- Keys are encrypted individually to separate files under `userData/secure-keys` directory.
- Secrets are decrypted on app startup and injected into `process.env` for global access.

```mermaid
graph LR
    subgraph .env Management
        File[".env file"]
        EncryptedFiles["encrypted .enc files (per key)"]
    end
    subgraph EnvironmentManager
        LoadEnv["loadEnvironmentVariables()"]
        InitSecrets["init() calls migration & loads secrets"]
        SaveSecret["_saveSecretKey(envVarName, value)"]
        LoadSecret["_loadSecretKey(envVarName)"]
        Migration["_migrateToSecureStorage()"]
    end
    File --> LoadEnv
    LoadEnv -->|Overrides| process.env
    InitSecrets --> Migration
    Migration --> SaveSecret
    SaveSecret --> EncryptedFiles
    EncryptedFiles --> LoadSecret
    LoadSecret -->|Decrypts| process.env
```

**Sources:** [src/helpers/environment.js:1-230]()

---

### DatabaseManager

`DatabaseManager` abstracts access to a SQLite database for persistent storage of application data including transcriptions, notes, folders, and custom dictionaries.

**Responsibilities:**

- Opens or creates `transcriptions.db` within the Electron user data directory.
- Defines schema and migrations for tables including `transcriptions`, `notes`, `folders`, `custom_dictionary`, and `actions`.
- Implements Full-Text Search (FTS5) virtual table for `notes_fts` with triggers to keep it in sync.
- Provides synchronous methods for CRUD operations on transcriptions, notes, and dictionaries suitable for main process usage.

**Schema Highlights:**

| Table              | Purpose                                                    |
|--------------------|------------------------------------------------------------|
| `transcriptions`   | Stores audio transcription data with text, timings, and metadata (provider, language) [src/helpers/database.js:25-75]() |
| `notes`            | User notes storage, including personal and meeting notes [src/helpers/database.js:86-118]() |
| `folders`          | Organizational folders for notes [src/helpers/database.js:163-171]() |
| `custom_dictionary`| User-defined words to improve transcription accuracy [src/helpers/database.js:78-83]() |

**Data Flow:**

- Incoming transcriptions saved via IPC calls interact with this manager.
- Notes updated via UI saved persistently here.
- FTS index updated automatically via triggers.

**Sources:** [src/helpers/database.js:1-210]()

---

### ClipboardManager

`ClipboardManager` handles multi-platform clipboard interaction and paste automation.

**Key Responsibilities:**

- Detects desktop environment and session type on Linux (Wayland, X11, GNOME, KDE) to select appropriate paste strategy.
- Uses native binaries for fast paste operations:
  - `macos-fast-paste`
  - `windows-fast-paste`
  - `linux-fast-paste`
- Mirrors clipboard contents to the X11 `PRIMARY` selection for terminal support.
- Implements fallbacks for pasting via keyboard injection (`xdotool`, `ydotool`) on Wayland and limited environments.
- Manages paste automation, respecting terminal input modes and selection replacement.

**Implementation Highlights:**

- Clipboard methods abstract native platform differences.
- Linux session detection allows choosing the best paste method dynamically.
- Clipboard manipulation supports text, rich text, and image formats (where applicable).

```mermaid
graph LR
    PlatformDetection["Detect Platform / DE"] --> PasteStrategy["Select Native or Fallback Paste method"]
    ClipboardManager["ClipboardManager"] --> NativePasteBinaries["macos-fast-paste, windows-fast-paste, linux-fast-paste"]
    ClipboardManager --> ClipboardMirror["Sync clipboard <-> X11 PRIMARY selection"]
    ClipboardManager --> KeyboardInjection["xdotool / ydotool fallback for paste"]
```

**Sources:** [src/helpers/clipboard.js:72-227](), [resources/linux-fast-paste.c:24-32]()

---

### WindowManager

`WindowManager` manages all Electron `BrowserWindow` instances, including:

- The main dictation overlay window.
- The control panel window.
- Notification windows and agent overlay pill.
- Hotkey registration and window interactivity toggles.
- Window positioning, sizing, and platform-specific "always on top" handling.

**Functional Highlights:**

- Creates windows with predefined configurations and positions them relative to display and cursor.
- Controls window interactivity modes (mouse/keyboard event capturing or click-through).
- Supports constraints like auto-hide and drag-tolerant floating UI components.
- Coordinates with `HotkeyManager` for global shortcut handling.
- Manages onboarding UI state and demo lifecycle.

```mermaid
graph TD
    WindowManager -->|Creates| mainWindow["mainWindow (dictation panel)"]
    WindowManager -->|Creates| controlPanelWindow["Control Panel Window"]
    WindowManager --> notificationWindow["Notification Window"]
    WindowManager --> agentDictationPill["Agent Dictation Pill (floating)"]
    WindowManager --> hotkeyManager["HotkeyManager (global shortcuts)"]

    mainWindow --|Events|--> WindowManager
    controlPanelWindow --|Events|--> WindowManager
```

**Sources:** [src/helpers/windowManager.js:40-170]()

---

## Sidecar Registry and Reaper

OpenWhispr uses several external helper processes (sidecars) such as:

- `whisper-server` (local transcription)
- `sherpa-onnx-ws` (NVIDIA Parakeet ASR)
- `llama-server` (local LLM inference)
- `qdrant` (vector search)
- `sherpa-onnx-diarize` (speaker diarization)

These processes are managed via a sidecar registry and a reaper utility.

### Sidecar Registry

- Uses pid files stored in `userData/sidecar-pids` directory with `.pid` suffix.
- Records the PID of launched sidecars by name.
- Provides methods to read/write and clear PID registrations.

### Sidecar Reaper

- Detects stale sidecars by reading PID files and checking if processes are still alive.
- Validates running process command lines to ensure PID corresponds to the expected binary.
- Sends `SIGTERM` to allow graceful exit; escalates to `SIGKILL` if ignored.
- Waits for process termination with polling fallback to avoid orphan processes.
- Clears PID entries for terminated sidecars to maintain clean registry.

```mermaid
sequenceDiagram
    participant Registry as "sidecarPidFile"
    participant Reaper as "sidecarReaper"
    participant OS as "Operating System"

    Registry->>Reaper: "readAll() -> [{name, pid}, ...]"
    Reaper->>OS: "check isProcessAlive(pid)"
    alt Process is our sidecar binary
        Reaper->>OS: "send SIGTERM"
        OS-->>Reaper: "process exits?"
        alt No exit
            Reaper->>OS: "send SIGKILL"
            OS-->>Reaper: "process exits?"
        end
    end
    Reaper->>Registry: "clear(name) if killed"
```

- Ensures that only legitimate sidecar processes are affected to prevent terminating unrelated apps.
- Supports robust cleanup on app shutdown and startup to avoid dangling sidecar processes.

**Sources:**

- `sidecarPidFile.js` [src/helpers/sidecarPidFile.js:1-58]()
- `sidecarReaper.js` [src/helpers/sidecarReaper.js:1-106]()
- Sidecar registry usage in WhisperServer, QdrantManager, etc.

---

## Key Managers Relationship Diagram: Natural Language to Code Entities

```mermaid
graph LR
    UI["Renderer Process (React UI)"]
    IPC["IPC Handler (main.js IPCHandlers)"]

    subgraph CoreManagers
        EnvM["EnvironmentManager (src/helpers/environment.js)"]
        DBM["DatabaseManager (src/helpers/database.js)"]
        ClipM["ClipboardManager (src/helpers/clipboard.js)"]
        WinM["WindowManager (src/helpers/windowManager.js)"]
        WhisperM["WhisperManager (src/helpers/whisper.js)"]
        ParakeetM["ParakeetManager (src/helpers/parakeetManager.js)"]
    end

    UI -->|invoke ipcRenderer methods| IPC
    IPC -->|calls methods| EnvM
    IPC -->|calls methods| DBM
    IPC -->|calls methods| ClipM
    IPC -->|controls window lifecycle| WinM
    IPC -->|controls transcription| WhisperM
    IPC -->|controls transcription| ParakeetM
```

This diagram illustrates how UI operations translate to IPC calls routed to core managers in the main process.

**Sources:** [main.js:460-580](), [src/helpers/environment.js](), [src/helpers/database.js](), [src/helpers/windowManager.js](), [src/helpers/whisper.js]()

---

## State Management and Synchronization Flow

Settings and secret keys are synchronized through a "triple storage" layered persistence:

1. **Renderer:** React hooks and Zustand stores manage immediate UI state.
2. **LocalStorage:** Persist preferences non-securely for fast reload.
3. **Main Process EnvironmentManager:** Persists secrets securely in `.env` and encrypted `.enc` files.

```mermaid
graph TD
    UI["Renderer Settings UI"] -->|update| Store["Zustand/useSettings Hook"]
    Store -->|send update| IPC["IPC invoke sync-startup-preferences"]
    IPC -->|calls methods| EnvM["EnvironmentManager (_saveSecretKey)"]
    EnvM -->|fs.writeFile| Disk["Persist to .env / encrypted storage"]

    Disk -->|load at app start| EnvM
    EnvM -->|expose| process.env
```

This design supports secure, consistent, and reactive settings management with fallback for plaintext legacy.

**Sources:** [src/helpers/environment.js:140-170](), [main.js:510-530]()

---

# Summary

The Manager System in OpenWhispr is a modular, layered architecture of specialized classes within the Electron main process. These managers provide robust, secure configuration and environment management, storage persistence, clipboard automation, window lifecycle control, and process lifecycle management for helper binaries.

They work together with core services for transcription and AI reasoning, receiving commands from the renderer via IPC, and managing long-lived resources and sidecar processes critical for dictation, transcription, and AI functionality.

Understanding these managers and their interactions forms a foundation for contributing to core application functionality and for debugging system-level issues.

---

# References

- Core Managers: EnvironmentManager, DatabaseManager, ClipboardManager, WindowManager  
- Sidecar Management: sidecarPidFile, sidecarReaper  
- Transcription Managers: WhisperManager, ParakeetManager  
- IPC: main.js IPCHandlers connecting Renderer and Managers

---

# Additional Diagrams for Codebase Exploration

### Sidecar Process Management: Registry & Reaper Interaction

```mermaid
flowchart LR
    SidecarRegistry["sidecarPidFile Module"] -->|write(name, pid)| PidFile["PID File (userData/sidecar-pids/name.pid)"]
    SidecarRegistry -->|readAll()| RegistryCache["Cached PIDs"]

    SidecarReaper["sidecarReaper Module"] -->|reads| RegistryCache
    SidecarReaper -->|isProcessAlive(pid)| OS["Operating System Process Table"]
    SidecarReaper -->|signalProcess SIGTERM/SIGKILL| OS
    SidecarReaper -->|clear(name)| SidecarRegistry
```

### GPU Backend Selection and WhisperManager GPU Packs

```mermaid
flowchart LR
    EnvVars["Environment Variables"] -->|WHISPER_CUDA_ENABLED<br/>WHISPER_VULKAN_ENABLED<br/>WHISPER_GPU_FAILED| WhisperManager["WhisperManager (src/helpers/whisper.js)"]
    Packs["Downloaded GPU Packs (CUDA/Vulkan)"] --> WhisperManager
    WhisperManager -->|resolveGpuStartOptions()| GPUChoice["GPU Backend Decision"]
    GPUChoice -->|startServer(model, options)| whisperServer["whisper-server Process"]
```

---

This completes the detailed technical overview of OpenWhispr's Manager System and Core Services.

**Sources:**  
- [main.js:430-510]()  
- [src/helpers/environment.js:1-230]()  
- [src/helpers/database.js:1-210]()  
- [src/helpers/clipboard.js:72-227]()  
- [src/helpers/windowManager.js:40-170]()  
- [src/helpers/sidecarPidFile.js:1-58]()  
- [src/helpers/sidecarReaper.js:1-106]()  
- [src/helpers/whisper.js:1-184]()

---

# Page: IPC Communication Layer

# IPC Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [preload.js](preload.js)
- [src/components/SettingsPage.tsx](src/components/SettingsPage.tsx)
- [src/helpers/ipcHandlers.js](src/helpers/ipcHandlers.js)
- [src/types/electron.ts](src/types/electron.ts)

</details>



## Purpose and Scope

This document details the Inter-Process Communication (IPC) layer in OpenWhispr, a secure and type-safe communication system between the Electron main process (Node.js backend) and renderer processes (React frontend). The IPC layer provides handlers and an exposed API that underpin critical operations such as transcription, reasoning, database management, UI controls, and platform integrations.

It enforces strict security boundaries via context isolation and a controlled preload bridge, ensuring no direct Node.js access in UI code while enabling full functionality through well-typed channels.

For overarching Electron architecture and manager-level details, see [Electron Process Architecture]() and [Manager System and Core Services]().

---

## Architecture Overview

The IPC layer mediates asynchronous message passing and command invocation between renderer and main processes using Electron's `ipcRenderer` and `ipcMain` modules. The communication pattern is encapsulated and securely exposed by the preload script using `contextBridge`.

### IPC Communication Flow Diagram

```mermaid
graph TB
    subgraph "Renderer Process (React)"
        UI["UI Components<br/>(App.jsx, ControlPanel.tsx)"]
        API["window.electronAPI<br/>(Type-Safe Interface)"]
        LocalCache["localStorage<br/>(Client Cache)"]
    end
    
    subgraph "Preload Script (preload.js)"
        ContextBridge["contextBridge.exposeInMainWorld()"]
        IpcRenderer["ipcRenderer.invoke/send/on"]
    end
    
    subgraph "Main Process"
        IpcMain["ipcMain.handle/on"]
        IPCHandlers["src/helpers/ipcHandlers.js<br/>(Core IPC handlers)"]
        Managers["Manager Instances<br/>environmentManager, databaseManager, whisperManager, etc."]
    end
    
    subgraph "Native Resources"
        FileSystem["File System<br/>(.env, SQLite DB, model files)"]
        NativeBins["Native Binaries<br/>(whisper-server, llama-server, sherpa-onnx)"]
        OSApis["System APIs<br/>(clipboard, shell, systemPreferences)"]
    end

    UI --> API
    API --> ContextBridge
    ContextBridge --> IpcRenderer
    IpcRenderer --> IpcMain
    IpcMain --> IPCHandlers
    IPCHandlers --> Managers
    Managers --> FileSystem
    Managers --> NativeBins
    Managers --> OSApis

    IpcMain -.events.-> IpcRenderer
    IpcRenderer -.listeners.-> API
    API -.callbacks.-> UI
```

This layered architecture enforces security and robustness by limiting direct access to Node.js features from UI components and funneling all data flows through explicit IPC channels.

**Sources:** [src/helpers/ipcHandlers.js:1-46](), [preload.js:1-136](), [src/types/electron.ts:1-134]()

---

## Core Components

### Preload Script Bridge

The `preload.js` file exposes a secure, context-isolated API under `window.electronAPI` to the renderer process using Electron's `contextBridge.exposeInMainWorld`. The methods proxy IPC calls safely:

- **Invokes (`ipcRenderer.invoke`)**: For request-response async calls returning promises.
- **Sends (`ipcRenderer.send`)**: Fire-and-forget messages without response.
- **Listeners (`ipcRenderer.on`)**: Event subscriptions from main process notifications.

A helper, `registerListener`, wraps event subscriptions to enable automatic removal and prevent memory leaks in React code.

```js
const registerListener = (channel, handlerFactory) => {
  return (callback) => {
    if (typeof callback !== "function") {
      return () => {};
    }
    const listener =
      typeof handlerFactory === "function"
        ? handlerFactory(callback)
        : (event, ...args) => callback(event, ...args);
    ipcRenderer.on(channel, listener);
    return () => {
      ipcRenderer.removeListener(channel, listener);
    };
  };
};
```

Exposed API includes, but is not limited to:
- Onboarding flow controls
- Provider connection tests
- Paste automation
- Dictation lifecycle event subscriptions
- Audio level notifications
- Database operations (save/get transcriptions, notes)
- Analytics event handling

Full API is defined in [`preload.js:10-136`]()

**Sources:** [preload.js:1-136]()

---

### Type System and Data Definitions

The TypeScript definitions under `src/types/electron.ts` define data structures and IPC message payloads, ensuring compile-time validation and consistent contract adherence between main and renderer.

Key types include:

| Type Name | Description |
|-----------|-------------|
| `TranscriptionItem` | Represents a saved transcription with metadata such as status, timestamps, provider, model, errors, and sync status. [`src/types/electron.ts:134-153`]() |
| `NoteItem` | Personal/meeting/upload notes with content, enhancement state, folder, space, and cloud sync info. [`src/types/electron.ts:202-226`]() |
| `TranscriptionErrorCode` | Enumeration of standardized transcription error codes like `TIMEOUT`, `AUTH_EXPIRED`, `MODEL_NOT_AVAILABLE`. [`src/types/electron.ts:60-73`]() |
| `InferenceMode` | Union type describing the AI backend in use (`"openwhispr" | "providers" | "local" | "self-hosted" | "enterprise"`). [`src/types/electron.ts:11-13`]() |
| `DictationRealtimeSessionOptions` | Options for shared dictation session realtime channels including provider, model, language, and tenant info. [`src/types/electron.ts:37-53`]() |

These strong typings enable strict IPC channel interfaces and assist tooling for developers interacting with `window.electronAPI`.

**Sources:** [src/types/electron.ts:1-226]()

---

## IPC Handler Patterns

### Request-Response (`ipcRenderer.invoke` / `ipcMain.handle`)

The most common pattern for IPC requests that expect a result. Renderer invokes an async method which the main process handles, returning a promise with the result or an error object.

Example call sequence:

1. Renderer: `await window.electronAPI.getNotes("personal", 50, null)`
2. Preload: proxies to `ipcRenderer.invoke("db-get-notes", "personal", 50, null)`
3. Main: `ipcMain.handle("db-get-notes", handlerFunction)`

Errors in handlers are serialized as `{ error, code, messageKey }` objects to gracefully transport across IPC without dropping properties. This serialization is implemented by the helper `serializeIpcError(fn)` in `ipcHandlers.js`.

**Sources:** [preload.js:65-80](), [src/helpers/ipcHandlers.js:38-46]()

---

### One-Way Fire-And-Forget (`ipcRenderer.send` / `ipcMain.on`)

Used for notifications or commands where no return data is expected. Renderer sends a message, main process acts or records it.

Examples:
- Notifying main about mic warm-hold state changes
- Sending dictation audio level changes
- Triggering UI changes like hiding or showing windows

**Sources:** [preload.js:80-110]()

---

### Event Subscription (`ipcRenderer.on`)

Main process can asynchronously push events to renderer listeners. This is utilized for ongoing status updates, background processing results, or cross-window broadcasts.

Example events:
- `toggle-dictation`
- `agent-dictation-pill-state-changed`
- `onboarding-demo-event`

Listeners are registered via `registerListener(channel, handlerFactory)` for easy unsubscription.

**Sources:** [preload.js:104-127]()

---

## Functional IPC Handler Categories

### Database and Persistence Operations

IPC channels support async CRUD-like operations on SQLite-backed storage:

| Channel | Description |
|---------|-------------|
| `db-save-transcription` | Save new transcription text and metadata |
| `db-get-transcriptions` | Fetch recent transcriptions with filters and limits |
| `db-save-note` | Persist a note payload |
| `db-semantic-search-notes` | Query notes with semantic search |

All database operations run in main, isolating SQLite logic from the renderer.

**Sources:** [preload.js:123-140](), [src/helpers/ipcHandlers.js:900-1000]()

---

### Transcription and Streaming Orchestration

IPC handlers route audio and transcription data between renderer UI and local or cloud ASR engines. They support complex scenarios including:

- Streaming audio chunk uploads to cloud endpoints with backpressure and reconnections
- Local whisper, sherpa-onnx, and NVIDIA transcription via native binaries and HTTP servers
- Real-time transcription streaming clients such as OpenAI Realtime, AssemblyAI, Deepgram, and Tinfoil
- Error typed responses to inform UI of specific failure modes (network, auth, rate-limits)

The main IPC handler `chunkedCloudTranscribe` manages audio chunking, streaming uploads, and transcription lifecycle. [src/helpers/ipcHandlers.js:130-210]()

**Sources:** [src/helpers/ipcHandlers.js:120-210]()

---

### System Integration and Automation

Platform and OS features are exposed via IPC handlers for:

- Paste automation: native fast-paste mechanisms and fallback injection
- Hotkey registration and management, including platform-specific implementations like Hyprland shortcut manager on Linux
- Language and localization changes propagated to main process via i18nMain
- File system access mediation for model and audio files

Handlers keep main process authority over system resources while exposing limited controlled features to renderer.

**Sources:** [src/helpers/ipcHandlers.js:10-50](), [preload.js:25-80]()

---

### Environment and Secret Management

API keys and sensitive config data are securely managed by the main process with encrypted storage and OS keyring integration.

- Use of `tokenStore` and custom encryption routines in main for key storage
- Exposed simple `getXXXKey` and `saveXXXKey` IPC methods in the preload for each BYOK provider
- Seamless key retrieval and update flow for renderer without revealing raw secrets directly

This enforces best practices for secret handling in Electron apps.

**Sources:** [src/helpers/ipcHandlers.js:10-40](), [preload.js:6-40]()

---

## Security and Validation

### Context Isolation

The IPC design follows Electron recommended security with strict context isolation enabled. No Node.js or native modules leak into the renderer. Only explicitly exposed IPC handler methods are available under `window.electronAPI`.

### Audio Storage Safety

Audio data and transcription sound files are only accessible through the IPC layer. The `AudioStorageManager` in main handles file read/write, with IPC handlers to request buffers or paths safely.

The renderer cannot directly access filesystem or model binaries, ensuring environment integrity.

**Sources:** [src/helpers/ipcHandlers.js:70-120](), [preload.js:40-60]()

---

# Summary of Key Files and Locations

| File | Content Focus | Lines/Range Noted |
|-------|---------------|-------------------|
| `src/helpers/ipcHandlers.js` | Core IPC handlers implemented under `ipcMain.handle` and `ipcMain.on`. Orchestrate all main process logic for tasks requested by renderer. Error serialization, streaming, database, system. | 1-151 (partial preview) |
| `preload.js` | Secure preload script exposing IPC API (`window.electronAPI`) to renderer with wrappers and listener management. | 1-136 |
| `src/types/electron.ts` | TypeScript definitions for data passed across IPC, including transcriptions, notes, session options, error codes. | 1-226 (partial preview) |

---

# Diagrams Bridging Natural Language and Code

### Diagram 1: Natural Language Systems to IPC Code Entities

```mermaid
graph TD
    Dictation["Dictation UI (App.jsx)"] --> ElectronAPI["window.electronAPI"]
    ElectronAPI --> IPCChannels["IPC channels (preload.js)"]
    IPCChannels --> IpcMainHandlers["ipcMain.handle handlers (ipcHandlers.js)"]
    IpcMainHandlers --> WhisperMgr["whisperManager"]
    IpcMainHandlers --> DatabaseMgr["databaseManager"]
    IpcMainHandlers --> EnvironmentMgr["environmentManager"]
    IpcMainHandlers --> StreamingClients["Streaming Transcription Clients"]
    WhisperMgr --> NativeBins["Native Binaries (whisper-server)"]
    DatabaseMgr --> SQLiteDB["SQLite Database"]
    EnvironmentMgr --> Keyring["OS Keyring / Secure Cache"]
    StreamingClients --> CloudAPIs["Cloud Streaming APIs"]

    style Dictation fill:#fff,stroke:#000,stroke-width:1px
    style ElectronAPI fill:#fff,stroke:#000,stroke-width:1px
    style IPCChannels fill:#fff,stroke:#000,stroke-width:1px
    style IpcMainHandlers fill:#fff,stroke:#000,stroke-width:1px
    style WhisperMgr fill:#fff,stroke:#000,stroke-width:1px
```

### Diagram 2: IPC Data Flow for Transcription Saving

```mermaid
sequenceDiagram
    participant Renderer as Renderer (React UI)
    participant Preload as Preload (contextBridge)
    participant Main as Main Process (ipcMain/Handlers)
    participant DB as DatabaseManager

    Renderer->>Preload: window.electronAPI.saveTranscription(text, rawText, options)
    Preload->>Main: ipcRenderer.invoke('db-save-transcription', ...)
    Main->>DB: databaseManager.saveTranscription(...)
    DB-->>Main: confirmation/result
    Main-->>Preload: Promise resolve
    Preload-->>Renderer: Async success/failure
```

---

# Conclusion

The IPC Communication Layer in OpenWhispr is a foundational system enabling secure, type-safe, and efficient communication between Electron's main and renderer processes. It balances rich functionality—spanning transcription, database, AI reasoning, and system integration—with strict security practices. This layer enables modularity and cross-platform robustness by abstracting native operations behind well-defined IPC routes and TypeScript interfaces.

**Sources:**  
[src/helpers/ipcHandlers.js:1-151](),  
[preload.js:1-136](),  
[src/types/electron.ts:1-226]()

---

# Page: Transcription System

# Transcription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of OpenWhispr's transcription system architecture. The system converts audio captured from microphones or files into text, supporting both local model inference and cloud transcription services. It integrates model management, audio recording, processing pipelines, and provider routing, catering to diverse user configurations and hardware environments.

The transcription system covers:

- Audio capture and pre-processing
- Local transcription using Whisper (`whisper.cpp`) and NVIDIA Parakeet (`sherpa-onnx`)
- Cloud transcription via OpenWhispr Cloud and third-party BYOK (Bring Your Own Key) providers
- Model download, caching, and management
- Specialized pipelines for meetings, diarization, and batch file transcription

This page links to child pages for detailed coverage of each subsystem.

---

## System Architecture and Transcription Pipeline

The core transcription logic runs inside the renderer process under the coordination of the `AudioManager` class. It interfaces with native binaries and services primarily via IPC communicating with the Electron main process. The system supports multiple speech-to-text engines and dynamic routing based on user preferences.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Renderer_Process
        AudioManager["AudioManager<br/>src/helpers/audioManager.js"]
        MediaRecorder["MediaRecorder API<br/>Browser Audio Capture"]
        AudioWorklet["AudioWorkletNode<br/>Streaming Audio Capture"]
        useAudioRecording["useAudioRecording Hook<br/>src/hooks/useAudioRecording.js"]
    end

    subgraph Settings_Store
        SettingsStore["settingsStore.ts<br/>Settings and Transcription Mode"]
    end

    subgraph Main_Process_IPC
        IPC_Whisper["electronAPI.transcribeLocalWhisper<br/>IPC Handler"]
        IPC_Parakeet["electronAPI.transcribeLocalParakeet<br/>IPC Handler"]
        IPC_Cloud["electronAPI.cloudTranscribe<br/>IPC Handler"]
        IPC_Streaming["STREAMING_CLIENT_BY_PROVIDER<br/>src/helpers/ipcHandlers.js"]
    end

    subgraph Main_Process_Managers
        WhisperManager["WhisperManager<br/>src/helpers/whisper.js"]
        ParakeetManager["ParakeetManager<br/>src/helpers/parakeet.js"]
        FFmpegConverter["FFmpeg Audio Converter<br/>src/helpers/ffmpegUtils.js"]
    end

    subgraph Native_Binaries
        WhisperServer["whisper-server<br/>HTTP Server on :8080"]
        SherpaWS["sherpa-onnx-ws<br/>WebSocket Server on :6006"]
    end

    subgraph Cloud_Services
        OpenWhisprCloud["OpenWhispr Cloud API<br/>/api/transcribe"]
        OpenAIAPI["OpenAI Whisper API<br/>whisper-1 model"]
        StreamingAPIs["AssemblyAI, Deepgram, OpenAI Realtime<br/>WebSocket Streaming"]
    end

    useAudioRecording --> AudioManager
    MediaRecorder --> AudioManager
    AudioWorklet --> AudioManager
    AudioManager --> SettingsStore

    AudioManager -->|Local Whisper| IPC_Whisper
    AudioManager -->|Local Parakeet| IPC_Parakeet
    AudioManager -->|OpenWhispr Cloud| IPC_Cloud
    AudioManager -->|Streaming Providers| IPC_Streaming

    IPC_Whisper --> WhisperManager
    IPC_Parakeet --> ParakeetManager

    WhisperManager --> WhisperServer
    ParakeetManager --> SherpaWS

    IPC_Cloud --> OpenWhisprCloud
    AudioManager --> OpenAIAPI
    AudioManager --> StreamingAPIs
```

---

## Transcription Provider Selection and Routing

`AudioManager` dynamically routes audio either locally or to cloud services based on settings such as `transcriptionMode`, `localTranscriptionProvider`, and other flags stored in the centralized settings store.

| Configuration (`transcriptionMode`) | Provider Selected               | Processing Backend                      |
|------------------------------------|-------------------------------|---------------------------------------|
| `"local"` + provider `"whisper"`   | Local Whisper                 | `whisper-server` HTTP API              |
| `"local"` + provider `"nvidia"`    | Local Parakeet                | `sherpa-onnx-ws` WebSocket server      |
| `"openwhispr"`                     | OpenWhispr Cloud              | Managed cloud API with session auth    |
| `"providers"`                     | Bring Your Own Key (BYOK)     | Third-party APIs (OpenAI, Groq, etc.) |
| `"self-hosted"`                   | Custom self-hosted API        | URL-configured OpenAI-compatible server|

The routing logic ensures the correct transcription path is selected and the corresponding IPC handler or API client is invoked. Real-time streaming paths are also supported for low-latency dictation scenarios.

### Real-time Streaming Provider Mapping

| Streaming Provider         | Main Process Client Class         |
|---------------------------|----------------------------------|
| `openai-realtime`          | `OpenAIRealtimeStreaming`         |
| `assemblyai-realtime`      | `AssemblyAiStreaming`             |
| `deepgram-realtime`        | `DeepgramStreaming`               |

---

## Subsystem Overviews and Links to Details

### 3.1 Audio Recording Pipeline

The pipeline handles microphone access and audio capture using Web APIs like MediaRecorder and AudioWorkletNode. The `AudioManager` class manages device selection, audio format conversions (via FFmpeg), and endpoint routing. It implements a "Local Speech Gate" to detect silence and decide when to process audio.

For comprehensive details on the pipeline, device recovery, VAD integration, and audio routing, see [Audio Recording Pipeline](#3.1).

**Sources:** [src/helpers/audioManager.js:1-178](), [src/hooks/useAudioRecording.js:1-157]()

---

### 3.2 Local Whisper Transcription

Locally runs `whisper.cpp` compiled as `whisper-server`, managed by `WhisperManager` in the main process. This subsystem includes model lifecycle management, HTTP API communication, GPU acceleration on CUDA (Windows/Linux) and CoreML (macOS), and fallback mechanisms.

For how the whisper-server is managed, model loading, VAD config, and IPC usage, see [Local Whisper Transcription](#3.2).

**Sources:** [src/helpers/ipcHandlers.js:220-242](), [src/types/electron.ts:219-230]()

---

### 3.3 Local Parakeet (NVIDIA) Transcription

Uses NVIDIA's Parakeet models operating via the `sherpa-onnx-ws` WebSocket server. The `ParakeetManager` handles server lifecycle, model file management, and streaming communication. This option targets English-only with typically faster processing times than Whisper.

For detailed architecture and communication protocol, see [Local Parakeet (NVIDIA) Transcription](#3.3).

**Sources:** [src/models/ModelRegistry.ts:100-114](), [src/helpers/ipcHandlers.js:243-262]()

---

### 3.4 Cloud and Streaming Transcription Services

Supports multiple cloud providers through a unified interface:

- **OpenWhispr Cloud:** Our managed cloud platform with chunking, session management, and usage tracking.
- **BYOK Providers:** OpenAI, Groq, Anthropic, AssemblyAI, Deepgram, Mistral, and others where users supply their own API keys.
- **Streaming APIs:** Real-time transcription using WebSocket APIs for low-latency interaction.

For chunked uploads, REST API multipart handling, streaming fallbacks, and cloud routing, see [Cloud and Streaming Transcription Services](#3.4).

**Sources:** [src/helpers/ipcHandlers.js:153-210](), [src/helpers/audioManager.js:1070-1150]()

---

### 3.5 Model Downloads and Management

The `ModelRegistry` singleton stores metadata about all available transcription and reasoning models, including Whisper and Parakeet variants. The system supports downloading, caching, and progress tracking via the `useModelDownload` React hook.

For model catalog structure, download URLs, and cache management, see [Model Downloads and Management](#3.5).

**Sources:** [src/models/ModelRegistry.ts:1-238]()

---

### 3.6 Meeting Recording and Diarization

Specialized for meeting scenarios, this pipeline includes:

- `MeetingDetectionEngine` for live diarization and speaker identification.
- `AudioActivityDetector` and echo leak prevention.
- Support for system audio capture and acoustic echo cancellation (AEC).
- Meeting UI overlays and notification integration.

For the components managing diarization, AEC helper, and meeting recordings, see [Meeting Recording and Diarization](#3.6).

**Sources:** [src/helpers/ipcHandlers.js:10-20](), [src/types/electron.ts:270-290]()

---

### 3.7 File and Batch Transcription

Supports transcription of uploaded audio files or URLs via batch processing. Uses the `fileTranscription` service and manages a queue (`batchQueueStore`) for processing multiple files asynchronously. Also integrates transcript formatting and optional translation chains.

For details on batch workflows, transcript timestamping, and ASR shim usage, see [File and Batch Transcription](#3.7).

---

## Data Structures and Configuration

### TranscriptionItem

Core entity representing transcribed text with metadata stored in SQLite:

| Field           | Type         | Description                        |
|-----------------|--------------|----------------------------------|
| `text`          | string       | Final cleaned transcription text |
| `raw_text`      | string       | Raw STT engine output             |
| `provider`      | string       | Transcription provider identifier|
| `status`        | enum         | Transcription process status      |
| `error_code`    | enum         | Error classification (optional)  |

### STT Configuration

The `getSttConfig` IPC method supplies parameters for initializing audio capture and transcription pipelines in the renderer, including model paths, language settings, and provider endpoints.

---

# Summary

OpenWhispr's transcription system is a modular, configurable pipeline supporting a rich set of local and cloud transcription engines, real-time streaming, model management, and meeting-specific processing. It is built around the `AudioManager` class, assisted by IPC and native binaries to ensure performance and flexibility.

For deep dives into individual components, refer to the linked child pages:

- [Audio Recording Pipeline](#3.1)
- [Local Whisper Transcription](#3.2)
- [Local Parakeet (NVIDIA) Transcription](#3.3)
- [Cloud and Streaming Transcription Services](#3.4)
- [Model Downloads and Management](#3.5)
- [Meeting Recording and Diarization](#3.6)
- [File and Batch Transcription](#3.7)

---

**Sources:**  
[src/helpers/audioManager.js:1-178](),  
[src/hooks/useAudioRecording.js:1-157](),  
[src/models/ModelRegistry.ts:1-238](),  
[src/helpers/ipcHandlers.js:10-80](),  
[src/helpers/ipcHandlers.js:150-210](),  
[src/types/electron.ts:1-40](),  
[src/helpers/whisper.js:1-60](),  
[src/helpers/parakeet.js:1-60]()

---

# Page: Audio Recording Pipeline

# Audio Recording Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ui/MicrophoneSettings.tsx](src/components/ui/MicrophoneSettings.tsx)
- [src/config/agentDetection.ts](src/config/agentDetection.ts)
- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/helpers/dictationAgentInference.js](src/helpers/dictationAgentInference.js)
- [src/helpers/dictationRouting.js](src/helpers/dictationRouting.js)
- [src/helpers/micDeviceSelection.js](src/helpers/micDeviceSelection.js)
- [src/helpers/micSelectionRecovery.js](src/helpers/micSelectionRecovery.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)
- [src/utils/audioDeviceUtils.ts](src/utils/audioDeviceUtils.ts)
- [test/helpers/agentDetection.test.js](test/helpers/agentDetection.test.js)
- [test/helpers/dictationAgentInference.test.js](test/helpers/dictationAgentInference.test.js)
- [test/helpers/dictationRouting.test.js](test/helpers/dictationRouting.test.js)
- [test/helpers/micDeviceSelection.test.js](test/helpers/micDeviceSelection.test.js)
- [test/utils/audioDeviceUtils.test.js](test/utils/audioDeviceUtils.test.js)

</details>



## Purpose and Scope

This document details the audio recording pipeline of OpenWhispr. The pipeline governs microphone audio capture, device management, audio processing and conversion, voice activity detection (VAD), and routing to appropriate transcription and reasoning services. The pipeline supports both batch recording with the `MediaRecorder` API and real-time streaming recording using `AudioWorkletNode`.

The `AudioManager` class is the core of this pipeline, orchestrating audio capture, format conversion (including FFmpeg transcoding), microphone device selection, and transcription routing logic. This page covers internal mechanisms, data flow, and key components involved in the audio recording process.

---

## Core Components

| Component             | File                              | Description                                                                                   |
|-----------------------|----------------------------------|----------------------------------------------------------------------------------------------|
| `AudioManager`        | [src/helpers/audioManager.js:1-178]()           | The central class managing audio capture, recording lifecycle, VAD integration, and routing. |
| `useAudioRecording`   | [src/hooks/useAudioRecording.js:1-157]()        | React hook that encapsulates recording state and controls connected UI components use.       |
| VAD (Local Speech Gate)| [src/helpers/localSpeechGate.js:1-63]()          | Implements voice activity detection by analyzing audio RMS and determining speech presence.  |
| Transcription Routing | [src/helpers/dictationRouting.js:1-194]()       | Provides logic to decide transcription destination based on settings and audio content.      |
| Mic Device Selection  | [src/helpers/micDeviceSelection.js:1-37]()       | Handles microphone device resolution and recovery strategies.                                |
| FFmpeg Audio Conversion| [src/helpers/ffmpegUtils.js:110-180]()           | Utilities for converting audio formats to 16kHz mono WAV suitable for local transcription.   |

**Sources:** [src/helpers/audioManager.js:1-178](), [src/hooks/useAudioRecording.js:1-157](), [src/helpers/localSpeechGate.js:1-63](), [src/helpers/dictationRouting.js:1-194](), [src/helpers/micDeviceSelection.js:1-37](), [src/helpers/ffmpegUtils.js:110-180]()

---

## AudioManager Architecture

`AudioManager` acts as the singleton controller within the renderer process. It maintains persistent recording state, manages microphone acquisition, configures audio streams, and coordinates recording modes.

### Key Responsibilities

- Starting and stopping recordings (batch and streaming modes).
- Managing microphone device selection, warm state, and recovery from failures.
- Buffering and chunking audio data from the browser.
- Performing audio format conversion with FFmpeg when required.
- Integrating with the local speech gate (VAD) to detect whether speech is present.
- Routing transcription requests to local models, cloud services, or BYOK providers based on settings.
- Invoking reasoning services for AI post-processing (e.g., cleanup or agent commands).

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Renderer Process (Code Entities)"
        UI["UI Layer<br/>App.jsx (Mic Button)"]
        Hook["useAudioRecording.js<br/>React Hook"]
        Manager["AudioManager.js<br/>AudioManager Class"]
        Settings["settingsStore.js<br/>Settings & Policy"]
    end

    subgraph "Audio Capture Layer"
        MediaRec["MediaRecorder API<br/>Batch Mode"]
        Worklet["AudioWorkletNode<br/>Streaming Mode"]
        PCMProc["PCMStreamingProcessor<br/>AudioWorkletProcessor"]
    end

    subgraph "Audio Processing & Routing"
        FFmpeg["FFmpeg Conversion<br/>(Main Process via Bridge)"]
        VAD["localSpeechGate.js<br/>Voice Activity Detection"]
        Routing["Transcription Routing<br/>(dictationRouting.js)"]
        Reasoning["ReasoningService.ts<br/>AI Cleanup & Agent"]
    end

    UI -->|"start/pause/stop" | Hook
    Hook -->|"audioManagerRef" | Manager
    Manager -->|"reads settings" | Settings

    Manager -->|"startRecording()" | MediaRec
    Manager -->|"startStreamingRecording()" | Worklet
    Worklet -->|"passes Int16 PCM" | PCMProc

    Manager -->| "sends audio" | FFmpeg
    Manager -->| "voice activity" | VAD
    Manager -->| "decides route" | Routing
    Routing --> Reasoning
```

**Sources:** [src/helpers/audioManager.js:1-178](), [src/hooks/useAudioRecording.js:1-157](), [src/helpers/dictationRouting.js:1-194]()

---

## Audio Capture Modes

OpenWhispr supports two primary audio capture modes tailored for different transcription backends:

### Batch Recording with MediaRecorder

- Uses the browser's `MediaRecorder` API to capture audio in chunks (e.g., WebM/Opus).
- Audio is accumulated in memory (`audioChunks` array).
- Recording ends trigger conversion and transcription.
- Primary mode for local Whisper and Parakeet offline batch transcription and some cloud batch APIs.

### Streaming Recording with AudioWorkletNode

- For real-time streaming transcription endpoints (e.g., OpenAI real-time, AssemblyAI, Deepgram).
- Implements a custom `AudioWorkletProcessor` named `PCMStreamingProcessor`.
- Converts audio float samples (Float32) from the input buffer to signed 16-bit PCM Int16 format.
- Buffers audio to fixed-sized chunks (800 samples) before posting messages back to main thread for streaming.
- Supports periodic flushing even for short recordings.

**PCMStreamingProcessor snippet:**

```js
// Buffer input Float32 audio frames and convert to Int16
const input = inputs[0]?.[0];
for (let i = 0; i < input.length; i++) {
  const s = Math.max(-1, Math.min(1, input[i]));
  this._buffer[this._offset++] = s < 0 ? s * 0x8000 : s * 0x7fff;
  if (this._offset >= BUFFER_SIZE) {
    this.port.postMessage(this._buffer.buffer, [this._buffer.buffer]);
    this._buffer = new Int16Array(BUFFER_SIZE);
    this._offset = 0;
  }
}
```

**Sources:** [src/helpers/audioManager.js:164-183](), [src/helpers/audioManager.js:77-111]()

---

## Audio Format Conversion with FFmpeg

Local transcription engines require audio in 16kHz Mono WAV format:

- The `AudioManager` sends recorded audio blobs (e.g., WebM) to the main process.
- The main process performs conversion using FFmpeg through a native static binary.
- Utilities handle these conversions, ensuring the correct sample rate and channel count.
- Parakeet's local engine explicitly verifies WAV format with `isWavFormat` and converts using `convertToWav` if necessary.
- RMS (Root Mean Square) amplitude is calculated post-conversion to detect silent audio; silent audio is excluded from transcription.

This conversion mechanism ensures compatibility with native transcription models requiring PCM WAV inputs.

**Sources:** [src/helpers/ffmpegUtils.js:110-180](), [src/helpers/parakeetServer.js:58-83]()

---

## Voice Activity Detection (VAD) Integration: Local Speech Gate

OpenWhispr integrates the `localSpeechGate` VAD system to make intelligent decisions about whether captured audio contains actual speech worth transcribing. This avoids unnecessary transcription costs and improves system responsiveness.

### VAD Algorithm Overview

- Computes Root Mean Square (RMS) of audio frames to distinguish silence, noise, and speech.
- Uses configurable RMS thresholds:
  - `SILENCE_RMS_THRESHOLD = 0.002` indicates effectively silent audio.
  - `SPEECH_WINDOW_RMS_THRESHOLD = 0.003` denotes presence of speech.
- Aggregates RMS and speech window counts over time windows to determine voice presence.
- Provides function `getLocalSpeechGateDecision` which returns:
  - `silence` if audio is near silent.
  - `insufficient_speech` if only noise/spikes detected without sustained speech.
  - `speech` if voiced content detected.

### Integration with AudioManager

- During recording, the `AudioManager` calls `recordLocalSpeechWindow` periodically with new RMS and speech window data.
- Before sending transcription requests, it checks `getLocalSpeechGateDecision` to decide if transcription should proceed or skip due to silence.
- This reduces false positive transcriptions of noise or silence.

**Sources:** [src/helpers/localSpeechGate.js:1-63](), [src/helpers/audioManager.js:8-12]()

---

## Microphone Device Selection and Recovery

OpenWhispr includes robust mic device selection and recovery strategies:

- Supports selection modes:
  - System Default mic.
  - Prefer Built-In mic.
  - Specific device by device ID.
- Uses `resolvePreferredMicrophone()` and `resolveMicDeviceSelection()` utilities to map inputs to valid devices.
- Detects stale or dead mic devices via failures and attempts recovery using `ActiveMicRecoveryController`.
- Maintains a "warm mic" state holding the device active across short pauses (`micWarmHoldSeconds`).
- If mic becomes unavailable, recovery logic attempts reacquisition or fallback to system defaults to provide seamless dictation experience.

This is surfaced in UI components like `MicrophoneSettings.tsx` offering device lists and refresh capabilities.

**Sources:** [src/helpers/audioManager.js:18-36](), [src/helpers/micDeviceSelection.js:1-37](), [src/helpers/micSelectionRecovery.js:1-40](), [src/components/ui/MicrophoneSettings.tsx:10-172]()

---

## Transcription Routing and Reasoning Decisions

`AudioManager` makes transcription routing decisions based on transcription mode settings, device state, and transcription content analysis.

### Routing Decision Flow

- User settings determine transcription modes (local Whisper, local Parakeet, cloud OpenWhispr, BYOK providers etc.).
- `resolveReasoningRoute` analyzes transcribed text and user flags to decide:
  - Route to Dictation Agent for AI reasoning on commands.
  - Route to Cleanup AI model for text sanitization.
  - Skip reasoning and send raw transcription as final output.
- Agent invocation is triggered if the agent name is detected in the transcript text.
- Wake word presence, translation requests and feature flags are considered.

### Routing Logic Diagram

```mermaid
graph TD
    A["processAudio(audioBlob)"]
    B{"useLocalWhisper?"}
    C{"localTranscriptionProvider"}
    D["Whisper.cpp"]
    E["NVIDIA Parakeet"]
    F{"cloudTranscriptionMode"}
    G["OpenWhispr Cloud"]
    H["BYOK Providers (OpenAI/Groq/Mistral)"]

    A --> B
    B -->|true| C
    C --> |"whisper"| D
    C --> |"nvidia"| E

    B -->|false| F
    F --> |"openwhispr"| G
    F --> |"byok"| H

    D --> I["resolveReasoningRoute()"]
    E --> I
    G --> I
    H --> I

    I --> |"agent"| J["Dictation Agent"]
    I --> |"cleanup"| K["AI Cleanup Model"]
    I --> |"skip"| L["Raw Transcription Output"]
```

### Reasoning Model Invocation

- When AI post-processing is needed, `ReasoningService` is invoked with system prompts resolved.
- Confirmation of agent reachability and cleanup model enablement are evaluated prior to routing.
- Reasoning can run in cloud, local, or enterprise modes depending on configuration.

**Sources:** [src/helpers/audioManager.js:22-63](), [src/helpers/dictationRouting.js:1-194](), [src/config/agentDetection.ts:25-32]()

---

## Error Handling and State Integration with React

The `useAudioRecording` React hook manages UI-facing recording states and actions:

- Maintains states: `isRecording`, `isStreaming`, `isProcessing`, `micCaptureStatus`, `transcript`, `partialTranscript`; exposes controls to start/stop recording.
- Synchronizes with `AudioManager` through a ref to maintain a persistent instance.
- Handles errors with user notifications via toast popups, using localized error titles and descriptions.
- Ensures safe clipboard paste behavior after successful transcription.
- Tracks additional metadata like assistant voice mode, demo mode, and preparation status.
- Provides lifecycle event callbacks to synchronize UI and main-process state.

**Sources:** [src/hooks/useAudioRecording.js:1-157]()

---

# Summary

The Audio Recording Pipeline in OpenWhispr is a multi-faceted system that controls audio data capture, device management, voice activity detection, format conversions, and flexible transcription routing. The `AudioManager` class is the heart of the pipeline providing a unified interface for starting recordings via batch or streaming modes. Integrated with VAD, FFmpeg, and device recovery logic, it ensures high-quality, responsive dictation input for either local or cloud transcription services. Routing decisions incorporate AI reasoning paths for advanced text cleanup or agent commands, enabling smart post-processing of text.

The pipeline is exposed to frontend components via the `useAudioRecording` hook, enabling tight UI integration and user feedback. Overall, it forms a foundational layer enabling OpenWhispr’s rich dictation and real-time transcription features.

---

# Mermaid Diagrams Bridging Concepts to Code Entities

## Diagram 1: Audio Recording Pipeline Components to Key Code Entities

```mermaid
graph TB
    UI[UI Layer (App.jsx)]
    Hook["useAudioRecording (src/hooks/useAudioRecording.js)"]
    Manager["AudioManager (src/helpers/audioManager.js)"]
    MediaRec["MediaRecorder API (Browser)"]
    Worklet["AudioWorkletNode (Browser)"]

    FFmpeg["FFmpeg Conversion (Main Process)"]
    VAD["localSpeechGate (src/helpers/localSpeechGate.js)"]
    Routing["dictationRouting (src/helpers/dictationRouting.js)"]
    Reasoning["ReasoningService (src/services/ReasoningService.ts)"]

    UI --> Hook
    Hook --> Manager
    Manager --> MediaRec
    Manager --> Worklet
    Manager --> FFmpeg
    Manager --> VAD
    Manager --> Routing
    Routing --> Reasoning
```

## Diagram 2: Transcription Routing Logic Flow to Code Files

```mermaid
graph TD
    Start["AudioManager.processAudio()"]
    Local{"useLocalWhisper?"}
    LocalProv["localTranscriptionProvider Setting"]
    Whisper["Whisper Model"]
    Parakeet["Parakeet Model"]
    CloudMode["cloudTranscriptionMode Setting"]
    OpenWhispr["OpenWhispr Cloud"]
    BYOK["BYOK Providers"]

    Reason["resolveReasoningRoute()"]

    Start --> Local
    Local -- Yes --> LocalProv
    LocalProv --> Whisper
    LocalProv --> Parakeet

    Local -- No --> CloudMode
    CloudMode --> OpenWhispr
    CloudMode --> BYOK

    Whisper --> Reason
    Parakeet --> Reason
    OpenWhispr --> Reason
    BYOK --> Reason
```

---

**Sources:**  
[src/helpers/audioManager.js:1-178](),  
[src/hooks/useAudioRecording.js:1-157](),  
[src/helpers/localSpeechGate.js:1-63](),  
[src/helpers/dictationRouting.js:1-194](),  
[src/helpers/micDeviceSelection.js:1-37](),  
[src/helpers/ffmpegUtils.js:110-180](),  
[src/components/ui/MicrophoneSettings.tsx:10-172]()

---

# Page: Local Whisper Transcription

# Local Whisper Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/gpuBinaryManager.js](src/helpers/gpuBinaryManager.js)
- [src/helpers/llamaVulkanManager.js](src/helpers/llamaVulkanManager.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperCudaManager.js](src/helpers/whisperCudaManager.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/whisperVulkanManager.js](src/helpers/whisperVulkanManager.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [src/utils/gpuDetection.js](src/utils/gpuDetection.js)
- [test/helpers/gpuBinaryManager.test.js](test/helpers/gpuBinaryManager.test.js)
- [test/helpers/gpuDetection.test.js](test/helpers/gpuDetection.test.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



## Purpose and Scope

This document describes OpenWhispr's local transcription system built upon `whisper.cpp`, a C++ implementation of OpenAI's Whisper model optimized for local on-device use. It details the lifecycle management of the Whisper HTTP server subprocess (`whisper-server`), the role of `WhisperManager` in orchestrating model management, HTTP transcription requests, integration of voice activity detection (VAD), and GPU acceleration considerations including CUDA and Vulkan with robust fallback mechanisms.

## Architecture Overview

```mermaid
graph TB
    subgraph MainProcess["Main Process (Node.js)"]
        WM["WhisperManager<br/>(src/helpers/whisper.js)"]
        WSM["WhisperServerManager<br/>(src/helpers/whisperServer.js)"]
        WCM["WhisperCudaManager<br/>(src/helpers/whisperCudaManager.js)"]
        WVM["WhisperVulkanManager<br/>(src/helpers/whisperVulkanManager.js)"]
        FFmpeg["FFmpeg Integration<br/>(src/helpers/whisperServer.js:12)"]
        ModelDir["~/.cache/openwhispr/<br/>whisper-models/"]
        RegistryJSON["modelRegistryData.json<br/>(models/modelRegistryData.json)"]
    end
    
    subgraph NativeBinaries["Native Binaries"]
        WServer["whisper-server binary<br/>(spawned HTTP server)"]
        GGML["GGML Model File<br/>ggml-*.bin"]
        VADModel["ggml-silero-v5.1.2.bin<br/>(VAD Model)"]
    end
    
    subgraph SystemDeps["System Dependencies"]
        FFmpegBin["ffmpeg-static<br/>Bundled FFmpeg binary"]
        SystemFFmpeg["System FFmpeg<br/>Fallback if static missing"]
    end

    WM -->|"manages lifecycle"| WSM
    WM -->|"sets GPU binary managers"| WCM & WVM
    WM -->|"downloads models & reads config"| ModelDir & RegistryJSON
    
    WSM -->|"spawns server process"| WServer
    WSM -->|"converts audio"| FFmpeg

    WServer -->|"loads model file"| GGML
    WServer -->|"optional VAD enabled"| VADModel
    
    FFmpeg -->|"prefers bundled"| FFmpegBin
    FFmpeg -.->|"fallback"| SystemFFmpeg
    
    WServer <-- "whisper-server API: POST /inference" --> WSM
    WSM --> WM: Transcription results

```

**Diagram: Local Whisper Transcription Architecture and Entity Mapping**

This diagram maps the key system components in natural language to their exact code artifacts and dependencies, showing the flow from whisper model files, through the native whisper-server subprocess, to the orchestrating Node.js managers handling GPU binaries and HTTP API.

**Sources:**  
[src/helpers/whisper.js:58-184](), [src/helpers/whisperServer.js:1-186](), [src/helpers/whisperCudaManager.js:1-90](), [src/helpers/whisperVulkanManager.js:1-58](), [models/modelRegistryData.json](), [src/helpers/whisperServer.js:12]()

---

## WhisperManager: Overview and Implementation

The `WhisperManager` class in `src/helpers/whisper.js` is the main local Whisper transcription interface [src/helpers/whisper.js:58-184](). It encapsulates:

- **Model management:** Validates model names, resolves model file paths from the centralized model registry (`modelRegistryData.json`), and manages the local models cache directory.
- **Server lifecycle:** Works with `WhisperServerManager` to start, stop, and restart the whisper-server process.
- **GPU Binary managers:** Integrates optionally with `WhisperCudaManager` and `WhisperVulkanManager` to enable GPU-accelerated execution.
- **Voice activity detection (VAD):** Loads Silero VAD model and integrates VAD configuration into server startup.
- **Prewarming:** Initializes the whisper-server at app start to avoid expensive cold starts.
- **Failure handling:** Uses environment variables (`WHISPER_GPU_FAILED`, etc.) to track GPU backend failures and prevent repeated faulty attempts.
- **FFmpeg usage:** Caches ffmpeg path and validates availability for audio format conversions.

### Key Methods and Responsibilities

| Method | Purpose |
|---|---|
| `initializeAtStartup(settings)` | Prewarms whisper-server for the configured model and GPU options [src/helpers/whisper.js:152-184]() |
| `resolveGpuStartOptions()` | Decides whether CUDA or Vulkan binaries should be used based on env flags and downloads, and failure blacklist [src/helpers/whisper.js:90-102]() |
| `startServer(modelName, options)` | Starts the whisper-server subprocess with given model and hardware flags [src/helpers/whisper.js:204-222]() |
| `stopServer()` | Stops the whisper-server subprocess safely |
| `restartServerWithGpuPreference(modelName)` | Gracefully restarts server to switch GPU backend or apply new settings [src/helpers/whisper.js:108-115]() |
| `getModelPath(modelName)` | Resolves model file path ensuring valid model name [src/helpers/whisper.js:121-134]() |
| `getVadModelPath()` | Resolves the path to the bundled Silero VAD model [src/helpers/whisper.js:136-150]() |

**Handling GPU Binaries:**  
`WhisperManager` accepts GPU binary managers by `setGpuBinaryManagers({ cuda, vulkan })`, which control the presence of downloaded GPU-accelerated whisper-server versions [src/helpers/whisper.js:73-77](). The decision logic respects user env flags (`WHISPER_CUDA_ENABLED`, `WHISPER_VULKAN_ENABLED`) and records failures in `WHISPER_GPU_FAILED` to avoid repeated crashes on startup or runtime failure [src/helpers/whisper.js:90-102]().

---

## Whisper Server Lifecycle Management

The `WhisperServerManager` class in `src/helpers/whisperServer.js` manages the native subprocess running the `whisper-server` binary, exposing a local HTTP API for transcription [src/helpers/whisperServer.js:1-186]().

### Core Lifecycle Flow

- Before starting, it verifies an available TCP port within range [8178-8199].
- Constructs command-line arguments including model path, port, language, threading, and VAD options.
- Supports specifying GPU device ID for CUDA or Vulkan backends.
- Spawns the process asynchronously and polls health by HTTP GET `/health` endpoints.
- On shutdown, sends SIGINT and waits for graceful termination, killing if needed.
- Handles server failures gracefully and emits events to inform `WhisperManager`.

### GPU Binary Selection

- The binary path is dynamically resolved prioritizing CUDA or Vulkan builds if enabled [src/helpers/whisperServer.js:178-185]():

```js
if (useCuda) return whisperCudaManager.getCudaBinaryPath();
if (useVulkan) return whisperVulkanManager.getVulkanBinaryPath();
return defaultCpuServerBinaryPath;
```

- CUDA binaries managed in `WhisperCudaManager` and Vulkan binaries by `WhisperVulkanManager`, which download platform-specific zipped releases and unpack them [src/helpers/whisperCudaManager.js](), [src/helpers/whisperVulkanManager.js]().

### VAD Configuration

- Voice Activity Detection can be enabled by providing `--vad` args alongside model path for Silero VAD and config thresholds.
- VAD config parameters are sanitized and defaulted for stability [src/helpers/whisperServer.js:135-175]().

---

## HTTP Transcription API

The `whisper-server` subprocess exposes a local HTTP server interface. The key transcription endpoint:

### Endpoint: POST `/inference`

- Input: multipart form data with encoded audio WAV file.
- Parameters:  
  - `language`: ISO code or `"auto"` (default) for automatic language detection.  
  - Optional prompts for biasing recognition.  
- Returns: JSON transcription result `{ text: string }`.  

### Audio Preprocessing and Conversion

Before posting to the server:

- Audio buffers are converted to 16kHz 16-bit mono WAV format via FFmpeg utilities (`convertToWav()`) [src/helpers/whisperServer.js:11]() [src/helpers/whisperServer.js:389-395]() to meet whisper.cpp input criteria.

### Transcription Data Flow Sequence

```mermaid
sequenceDiagram
    participant WM as WhisperManager
    participant WSM as WhisperServerManager
    participant FFmpeg as ffmpegUtils
    participant WS as whisper-server binary
    
    WM->>WSM: transcribe(audioBuffer, opts)
    WSM->>FFmpeg: convertToWav(audioBuffer)
    FFmpeg-->>WSM: formattedWavBuffer
    WSM->>WSM: build multipart form data
    WSM->>WS: POST /inference with WAV file
    WS-->WSM: 200 OK {text: "..."}
    WSM-->>WM: transcription result
```

---

## Model Management

### Model Registry

- Models are described in `modelRegistryData.json` [src/helpers/whisper.js:17-33](), listing available Whisper variants (`tiny`, `base`, `small`, `medium`, `large`, `turbo`) with associated download URLs and expected sizes.

### Storage and Caching

- Model files are stored under `~/.cache/openwhispr/whisper-models/` or equivalent system-specific path.
- On app startup, stale or incomplete downloads are cleaned for consistency [src/helpers/whisper.js:152-160]().

### Validation

- `WhisperManager` validates any model selection against the known registry to prevent path traversal or invalid model injection attacks [src/helpers/whisper.js:120-128]().

---

## GPU (CUDA and Vulkan) Acceleration and Fallbacks

### GPU Binary Managers

- `WhisperCudaManager` handles downloading, deletion, and verification of CUDA-accelerated `whisper-server` binaries. It supports Windows and Linux, packaging runtime DLLs/libraries as needed [src/helpers/whisperCudaManager.js]().
- `WhisperVulkanManager` similarly manages Vulkan-based binaries for GPU acceleration [src/helpers/whisperVulkanManager.js]().

### Runtime GPU Backend Resolution

- `WhisperManager.resolveGpuStartOptions()` checks:  
  - Are CUDA and/or Vulkan packs downloaded and installed?  
  - Are they enabled in environment variables (`WHISPER_CUDA_ENABLED`, `WHISPER_VULKAN_ENABLED`)?  
  - Has the backend recently failed (tracked in `WHISPER_GPU_FAILED`)?

- The CUDA backend has priority when multiple GPU backends are available and enabled.

- Backend failures trigger runtime fallbacks automatically; a recorded failed backend is not retried until user action (e.g., retry or re-download) to avoid startup delay and repeated crashes [src/helpers/whisper.js:90-102]().

```mermaid
graph LR
    EnvVars["Env Vars: WHISPER_CUDA_ENABLED, WHISPER_VULKAN_ENABLED, WHISPER_GPU_FAILED"]
    Downloaded["Downloaded packs: CUDA, Vulkan"]
    Resolve["WhisperManager.resolveGpuStartOptions()"]
    UseCuda["Use CUDA?"]
    UseVulkan["Use Vulkan if no CUDA"]
    FallbackCPU["Fallback to CPU backend"]
    
    EnvVars --> Resolve
    Downloaded --> Resolve
    Resolve -->|If true| UseCuda
    Resolve -->|Else if| UseVulkan
    Resolve -->|Else| FallbackCPU
```

**Sources:** [src/helpers/whisper.js:90-102](), [src/helpers/whisperCudaManager.js:1-90](), [src/helpers/whisperVulkanManager.js:1-58](), [test/helpers/whisperGpuResolve.test.js]()

---

## VAD Configuration and Integration

- The system incorporates the Silero VAD model (`ggml-silero-v5.1.2.bin`) for real-time speech activity detection, which allows wake-word detection and silent segment skipping without always decoding noise [src/helpers/whisper.js:136-150]().
- VAD parameters (`threshold`, `minSpeechDuration`, `maxSilenceDuration`) are sanitized and applied as server args at launch time [src/helpers/whisperServer.js:135-175]().

---

## Summarized Data and Control Flow

```mermaid
flowchart TD
    subgraph WhisperManager["WhisperManager (whisper.js)"]
        A1[User Audio Input Buffer]
        A2[Validate & Select Model]
        A3[Resolve GPU Backend & Binaries]
        A4[Start whisper-server Process]
        A5[Send audio to whisper-server HTTP API]
        A6[Receive JSON transcription]
        A7[Pass result to downstream consumers]
    end

    subgraph WhisperServer["whisper-server subprocess"]
        B1[Load Whisper GGML Model File]
        B2[Optionally load Silero VAD Model]
        B3[Process Incoming Audio]
        B4[Run Model Inference with/without GPU]
        B5[Return transcription JSON]
    end
    
    A1 --> A2 --> A3 --> A4
    A5 --> B3 --> B4 --> B5 --> A6 --> A7
```

This flowchart highlights the end-to-end process from receiving user audio to delivering transcription with optional GPU acceleration and VAD integrated in the native whisper-server.

---

## Additional Notes

- **FFmpeg**: The system uses bundled `ffmpeg-static` with fallback to system binaries for WAV format conversion to satisfy whisper-server input requirements [src/helpers/whisper.js:60-64](), [src/helpers/whisperServer.js:12]().

- **Threading and Performance**: Thread counts for the server are auto-resolved based on CPU cores or user overrides via environment variables, with sensible defaults and upper limits [src/helpers/whisperServer.js:60-123]().

- **Server Startup Timeouts**: Special attention is given to Vulkan startup latency (shader compilation) by extending startup timeouts [src/helpers/whisperServer.js:27-29]().

- **Security**: Model names are strictly validated against a known registry to avoid injection; environment variables toggle GPU usage securely, and failures are tracked and respected.

- **Diagnostics**: The `WhisperManager.logDependencyStatus()` method audits the current state of binaries, models, and tools, assisting troubleshooting [src/helpers/whisper.js:154-207]().

---

# Summary

OpenWhispr's Local Whisper Transcription subsystem combines the power of native C++ model inference via `whisper-server` with robust Node.js orchestration through `WhisperManager`. It supports GPU acceleration on CUDA and Vulkan backends managed by dedicated GPU binary managers with dynamic, failure-aware resolution. The HTTP server API design simplifies the transcription pipeline and integrates seamlessly with FFmpeg for audio pre-processing and Silero VAD for voice detection. This modular, extensible design enables efficient, low-latency, and private speech transcription fully managed locally on user devices.

---

**Sources:**  
[src/helpers/whisper.js:58-184](), [src/helpers/whisperServer.js:1-186](), [src/helpers/whisperCudaManager.js:1-90](), [src/helpers/whisperVulkanManager.js:1-58](),  
[test/helpers/whisperGpuResolve.test.js](), [src/models/modelRegistryData.json](), [src/helpers/whisperServer.js:11-50]()

---

# Page: Local Parakeet (NVIDIA) Transcription

# Local Parakeet (NVIDIA) Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/verify-macos-parakeet.js](scripts/verify-macos-parakeet.js)
- [src/helpers/audioTapManager.js](src/helpers/audioTapManager.js)
- [src/helpers/downloadUtils.js](src/helpers/downloadUtils.js)
- [src/helpers/ffmpegUtils.js](src/helpers/ffmpegUtils.js)
- [src/helpers/parakeet.js](src/helpers/parakeet.js)
- [src/helpers/parakeetCapability.js](src/helpers/parakeetCapability.js)
- [src/helpers/parakeetServer.js](src/helpers/parakeetServer.js)
- [src/helpers/parakeetWsServer.js](src/helpers/parakeetWsServer.js)
- [src/helpers/systemTar.js](src/helpers/systemTar.js)
- [test/helpers/downloadUtils.test.js](test/helpers/downloadUtils.test.js)
- [test/helpers/extractArchive.test.js](test/helpers/extractArchive.test.js)
- [test/helpers/parakeetCapability.test.js](test/helpers/parakeetCapability.test.js)
- [test/helpers/parakeetDeploymentTarget.test.js](test/helpers/parakeetDeploymentTarget.test.js)
- [test/helpers/parakeetOnlineStream.test.js](test/helpers/parakeetOnlineStream.test.js)
- [test/helpers/parakeetServer.test.js](test/helpers/parakeetServer.test.js)
- [test/helpers/parakeetWavNormalization.test.js](test/helpers/parakeetWavNormalization.test.js)
- [test/helpers/systemTar.test.js](test/helpers/systemTar.test.js)
- [test/helpers/transcriptionModelDownloadStatus.test.js](test/helpers/transcriptionModelDownloadStatus.test.js)

</details>



This document describes the local Parakeet transcription system, which enables offline speech-to-text transcription using NVIDIA's Parakeet models via the `sherpa-onnx-ws` WebSocket server. It is an alternative to the local Whisper transcription system and focuses on real-time transcription with an emphasis on efficiency and privacy.

## Purpose and Scope

The Parakeet transcription system runs fully locally to provide privacy-preserving, low-latency speech recognition via NVIDIA Parakeet models. It manages model file dependencies, audio normalization, server lifecycle for the native WebSocket server (`sherpa-onnx-ws`), and uses silence detection to optimize transcription. This page details the components involved and the data flow through the system.

---

## System Architecture

The core of the system centers on the `ParakeetManager` class, which coordinates model management and controls the server lifecycle by delegating to the `ParakeetServerManager`, which in turn uses the `ParakeetWsServer` that runs the native WebSocket-based inference server process.

The transcription pipeline flows from raw audio buffers through normalization and silence detection, then over a WebSocket connection to the local Parakeet server binary.

```mermaid
graph TB
    subgraph "Audio Input"
        AudioBuffer["Audio Buffer<br/>(Buffer/ArrayBuffer)"]
    end
    
    subgraph "Main Process - ParakeetManager"
        PM["ParakeetManager<br/>transcribeLocalParakeet()"]
        PSM["ParakeetServerManager<br/>transcribe()<br/>startServer()"]
        FFmpeg["FFmpeg Conversion<br/>convertToWav()<br/>wavToFloat32Samples()"]
    end
    
    subgraph "Main Process - ParakeetWsServer"
        PWS["ParakeetWsServer<br/>start()<br/>transcribe()"]
        Binary["sherpa-onnx-ws binary<br/>WebSocket server<br/>Port 6006-6029"]
    end
    
    subgraph "Model Files"
        ModelDir["~/.cache/openwhispr/models/parakeet/"]
        Encoder["encoder.int8.onnx"]
        Decoder["decoder.int8.onnx"]
        Joiner["joiner.int8.onnx"]
        Tokens["tokens.txt"]
    end
    
    subgraph "UI & IPC"
        Picker["TranscriptionModelPicker"]
        Hook["useModelDownload"]
        IPC["IPC: onParakeetDownloadProgress"]
    end
    
    AudioBuffer --> PM
    PM --> PSM
    PSM --> FFmpeg
    FFmpeg --> PWS
    
    PWS --> Binary
    Binary --> ModelDir
    ModelDir --> Encoder
    ModelDir --> Decoder
    ModelDir --> Joiner
    ModelDir --> Tokens
    
    Hook --> IPC
    IPC --> PM
```

**Sources:**
- [src/helpers/parakeet.js:34-39]()
- [src/helpers/parakeetWsServer.js:21-31]()
- [src/hooks/useModelDownload.ts:164-166]()

---

## Model Structure and Required Files

Parakeet models are stored in service-specific subdirectories under the path resolved by `getModelsDirForService("parakeet")` and consist of exactly four essential files. The model files must be present locally for transcription to proceed.

### Required Model Files

| File                  | Purpose                          | Format                |
|-----------------------|---------------------------------|-----------------------|
| `encoder.int8.onnx`   | Acoustic feature extraction     | ONNX INT8 quantized   |
| `decoder.int8.onnx`   | Token prediction                | ONNX INT8 quantized   |
| `joiner.int8.onnx`    | Combines outputs                | ONNX INT8 quantized   |
| `tokens.txt`          | Vocabulary token mapping        | Plain text            |

The presence of these files is validated by the method `ParakeetServerManager.isModelDownloaded()` before allowing model usage [src/helpers/parakeetServer.js:55-62]().

**Sources:**
- [src/helpers/parakeetServer.js:51-62]()
- [src/helpers/parakeet.js:41-50]()

---

## ParakeetManager and Server Lifecycle

### Overview

`ParakeetManager` encapsulates all logic related to managing Parakeet transcription locally. It handles:

- Model validation and directory resolution.
- Initialization and cleanup of stale downloads.
- Starting and stopping the local Parakeet WebSocket server.
- Performing transcription requests.
- Reporting dependency and installation status.

It uses `ParakeetServerManager` internally to control the `sherpa-onnx-ws` server.

### Initialization and Pre-warming

At application startup, `ParakeetManager.initializeAtStartup()` performs dependency cleanup, logs model and binary status, and, if appropriate, pre-warms the server by starting it in the background for the selected model and language. This reduces first-use latency [src/helpers/parakeet.js:78-138]().

Pre-warming only proceeds if:

- The platform supports Parakeet (macOS >= 15.5 or other supported OS).
- The local transcription provider is set to a Sherpa-ONNX variant.
- A model is selected and fully downloaded.
- The appropriate binary for the model runtime is available.

If any condition fails, it skips pre-warming and logs the reason for diagnostics.

### Server Management - ParakeetWsServer

The `ParakeetWsServer` class manages the binary `sherpa-onnx-ws` WebSocket inference server process. It supports two runtime modes: `"offline"` and `"online"`, with the offline binary being the default.

- It finds an available TCP port between 6006-6029.
- It passes the model file paths (encoder, decoder, joiner, tokens) as command-line arguments.
- It manages process startup, monitoring readiness by listening for "Listening on:" in stderr.
- It performs periodic health checks to detect server process termination.
- On shutdown, it stops gracefully or kills the process if needed.
- It implements warm-up logic by sending a 1-second silent buffer after startup to initialize resources [src/helpers/parakeetWsServer.js:37-175]().

### Lifecycle Diagram

```mermaid
sequenceDiagram
    participant PM as ParakeetManager
    participant PSM as ParakeetServerManager
    participant PWS as ParakeetWsServer
    participant BIN as sherpa-onnx-ws

    PM->>PSM: startServer(model, language)
    PSM->>PWS: start(model, modelDir, runtime, language)
    PWS->>BIN: spawn sherpa-onnx-ws process with args
    BIN-->>PWS: "Listening on:" (ready)
    PWS->>BIN: send warm-up silent buffer
    PWS->>PM: server ready

    PM->>PSM: stopServer()
    PSM->>PWS: stop()
    PWS->>BIN: kill process gracefully
```

**Sources:**
- [src/helpers/parakeet.js:41-112]()
- [src/helpers/parakeetWsServer.js:37-175]()
- [src/helpers/sidecarPidFile.js:15-23]()

---

## Transcription Pipeline

### Audio Format Normalization

Parakeet requires input audio in 16 kHz, mono, 16-bit PCM WAV format. The `ParakeetServerManager` ensures that audio buffers are properly converted:

- It detects if the input buffer is already a PCM WAV with the correct format.
- If not, it uses `ffmpeg` to convert the audio (e.g., from WEBM or other formats) to the required WAV format with the correct sample rate and channel count [src/helpers/parakeetServer.js:64-99]().
- The WAV buffer is then converted to Float32 samples for WebSocket transmission.

### Silence Detection

To save computation and avoid empty transcriptions, an RMS (Root Mean Square) measure of audio loudness is computed over the Float32 sample array:

- If RMS is below a configured threshold (`0.001`), transcription is skipped immediately, returning empty text [src/helpers/parakeetServer.js:19-142]().

### WebSocket Transcription Communication

The interaction with the native `sherpa-onnx-ws` server occurs via a WebSocket connection managed by `ParakeetWsServer`. The protocol is as follows:

1. **Connect** to the server at the assigned port.

2. **Send audio data** in a binary message:
   - Format: `[4-byte sample rate][4-byte audio byte length][Float32 audio samples]`
   - Audio is streamed in segments limited to specific maximum durations (e.g., 15 seconds offline, 30 seconds for specific cohere-transcribe models, 600 seconds online).
   
3. **Receive partial or final transcription results** as JSON messages asynchronously.

4. **Send `"Done"` string** to signal the end of the audio stream.

5. **Wait for final transcription** or timeout, then close the connection.

If a segment produces no transcription despite audible RMS (non-silent), a retry attempt is made once before proceeding to the next segment.

### Segmenting Long Audio

Long audio input is split into manageable chunks controlled by the max segment duration, to avoid timeout or excessive memory usage in the server.

### Transcription Sequence

```mermaid
sequenceDiagram
    participant PM as ParakeetManager
    participant PSM as ParakeetServerManager
    participant WS as ParakeetWsServer
    participant BIN as sherpa-onnx-ws

    PM->>PSM: transcribe(audioBuffer)
    PSM->>PSM: _ensureWav(audioBuffer)
    PSM->>PSM: wavToFloat32Samples(wavBuffer)
    PSM->>PSM: computeFloat32RMS(samples)
    alt RMS < threshold
        PSM-->>PM: return ""
    else
        PSM->>WS: transcribe(samples chunk)
        WS->>BIN: send binary audio data
        BIN-->>WS: partial/final text JSON messages
        WS->>BIN: "Done" string
        BIN-->>WS: close connection
        WS-->>PSM: transcription result
        PSM-->>PM: final transcription text
    end
```

**Sources:**
- [src/helpers/parakeetServer.js:64-187]()
- [src/helpers/parakeetWsServer.js:208-282]()
- [src/helpers/ffmpegUtils.js:98-210]()

---

## Model Downloads and Management

### Model Registry

Available Parakeet models and metadata (download URLs, sizes, supported languages) are defined in `modelRegistryData.json`. The `ParakeetManager` accesses this registry to validate model names and retrieve download info [src/helpers/parakeet.js:18-35]().

### Download Process

- The UI triggers downloads via the `useModelDownload` React hook, which communicates progress via IPC events (`onParakeetDownloadProgress`) to update UI components such as `TranscriptionModelPicker`.
- Downloads are handled robustly, with retry logic and support for partial downloads.
- Extracted model files are placed in the designated Parakeet model directory under the OpenWhispr cache.
- Download progress, installation status, and errors are reported and logged for user feedback.

### Sources:
- [src/helpers/parakeet.js:15-50]()
- [src/helpers/downloadUtils.js:50-160]()
- [src/hooks/useModelDownload.ts:160-180]()
- [src/components/ui/DownloadProgressBar.tsx:16-25]()

---

## Error Handling, Compatibility, and Limitations

### Platform Capability Check

Parakeet is supported on:

- macOS 15.5 or later (due to ONNX Runtime requirements).
- Linux and Windows platforms with compatible binaries.

Checks are performed by `getParakeetCapability()` and enforced by `assertParakeetSupported()`. If unsupported, clear error information is surfaced [src/helpers/parakeetCapability.js:17-53]().

### Error Conditions

- Transcription rejects attempts if binaries or model files are missing.
- Server startup failures are logged with verbose details.
- Transcription aborts on cancellation via abort signals.
- Unexpected server exits trigger health check failures and require restarting the server.

### Silence Handling

Silence detection prevents unnecessary processing, preventing audio with very low RMS from consuming resources or triggering empty transcripts.

---

## Summary and Key Classes

| Component               | Description                                                   | Key Methods / Functions                                  |
|------------------------|---------------------------------------------------------------|----------------------------------------------------------|
| **ParakeetManager**     | Entry point managing models, server lifecycle, and transcription | `transcribeLocalParakeet()`, `initializeAtStartup()`, `startServer()` |
| **ParakeetServerManager** | Controls WebSocket server lifecycle and audio normalization    | `transcribe()`, `_ensureWav()`, `start()`, `stop()`       |
| **ParakeetWsServer**    | Manages native `sherpa-onnx-ws` server process and WS communication | `start()`, `transcribe()`, `stopServer()`, `getWsBinaryPath()` |
| **Model Files**         | ONNX models: encoder/decoder/joiner plus tokens vocabulary      | Stored under: `~/.cache/openwhispr/models/parakeet/`       |
| **Silence Detection**   | RMS threshold gate to skip silent audio analysis                | RMS threshold constant: `0.001`                            |

This modular design facilitates robust local offline transcription using state-of-the-art NVIDIA Parakeet models, integrated transparently within OpenWhispr's transcription pipeline.

---

# Notes

- The WebSocket server uses port ranges 6006–6029.
- FFmpeg is required for audio format conversion unless the audio is already in the correct WAV format.
- The system gracefully handles abort signals to stop transcription promptly.
- The native binaries' executability and presence are constantly verified for reliability.

---

# References and Further Reading

- `src/helpers/parakeet.js`: ParakeetManager and top-level orchestration.
- `src/helpers/parakeetServer.js`: Audio normalization, silence detection, transcription call flow.
- `src/helpers/parakeetWsServer.js`: Native server process management and WebSocket protocol.
- `src/helpers/parakeetCapability.js`: Platform compatibility checks.
- `src/helpers/downloadUtils.js`: Model download utilities.
- Electron IPC and React UI components: `src/hooks/useModelDownload.ts`, `src/components/ui/DownloadProgressBar.tsx`.

---

**Sources:**

- [src/helpers/parakeet.js:1-210]()
- [src/helpers/parakeetServer.js:1-187]()
- [src/helpers/parakeetWsServer.js:1-177]()
- [src/helpers/ffmpegUtils.js:1-211]()
- [src/helpers/parakeetCapability.js:1-54]()
- [src/helpers/downloadUtils.js:1-218]()
- [test/helpers/parakeetCapability.test.js:1-41]()

---

# Page: Cloud and Streaming Transcription Services

# Cloud and Streaming Transcription Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/assemblyAiStreaming.js](src/helpers/assemblyAiStreaming.js)
- [src/helpers/cortiStreaming.js](src/helpers/cortiStreaming.js)
- [src/helpers/deepgramStreaming.js](src/helpers/deepgramStreaming.js)
- [src/helpers/meetingStreamingProviders.js](src/helpers/meetingStreamingProviders.js)
- [src/helpers/openaiRealtimeStreaming.js](src/helpers/openaiRealtimeStreaming.js)
- [src/helpers/tinfoilRealtimeStreaming.js](src/helpers/tinfoilRealtimeStreaming.js)
- [test/helpers/assemblyAiStreaming.test.js](test/helpers/assemblyAiStreaming.test.js)
- [test/helpers/meetingStreamingProviders.test.js](test/helpers/meetingStreamingProviders.test.js)
- [test/helpers/tinfoilRealtimeStreaming.test.js](test/helpers/tinfoilRealtimeStreaming.test.js)

</details>



## Purpose and Scope

This page explains OpenWhispr’s cloud-based transcription modes, which extend local dictation capabilities by offloading speech-to-text processing to cloud providers. The cloud transcription services include OpenWhispr-managed cloud, BYOK (Bring Your Own Key) for third-party APIs, and low-latency real-time streaming transcription using specialized providers like AssemblyAI, Deepgram, OpenAI Realtime, Tinfoil, and Corti.

These modes support flexible transcription workflows that prioritize accuracy, speed, or privacy depending on user configuration, supported models, and available API keys.

---

## Cloud Transcription Modes Overview

OpenWhispr enables three primary modes for cloud transcription:

1. **OpenWhispr Cloud (Managed)**  
   A fully managed service delivering transcription without user API keys. Audio is uploaded securely to OpenWhispr's cloud infrastructure for processing.

2. **BYOK (Bring Your Own Key) Providers**  
   Direct API calls to popular speech-to-text services like OpenAI, Groq, and Mistral using user-supplied API keys. This mode preserves data privacy by avoiding the OpenWhispr cloud.

3. **Real-time Streaming Providers**  
   Low-latency transcription over persistent WebSocket streams using providers such as AssemblyAI, Deepgram, OpenAI Realtime, Tinfoil, and Corti. This mode returns text progressively as speech occurs with minimal delay.

---

## Architecture Overview

The `AudioManager` class orchestrates the transcription data flow between local audio sources and cloud providers. It conditionally routes audio either to local ASR backends or to cloud APIs based on the active transcription provider settings ([src/helpers/audioManager.js:219-289]()).

### Provider Selection Flowchart

```mermaid
graph TB
    UserStop["User Stops Recording"]
    ProcessAudio["AudioManager.processAudio()"]
    ModeCheck{"useLocalWhisper setting?"}
    CloudPath["Cloud Transcription Path"]
    ProviderSelect["getSettings().cloudTranscriptionProvider"]
    ProviderDecision{"Provider Value?"}
    
    OpenAI["OpenAI API (BYOK)"]
    Groq["Groq API (BYOK)"]
    Mistral["Mistral API (BYOK)"]
    Streaming["Streaming (Deepgram/AssemblyAI/OpenAI Realtime/Tinfoil/Corti)"]

    ProcessREST["processWithOpenAIAPI()"]
    ProcessStreaming["startStreamingRecording()"]
    
    UserStop --> ProcessAudio
    ProcessAudio --> ModeCheck
    ModeCheck -->|False| CloudPath
    CloudPath --> ProviderSelect
    ProviderSelect --> ProviderDecision
    
    ProviderDecision -->|openai| OpenAI
    ProviderDecision -->|groq| Groq
    ProviderDecision -->|mistral| Mistral
    ProviderDecision -->|streaming| Streaming
    
    OpenAI --> ProcessREST
    Groq --> ProcessREST
    Mistral --> ProcessREST
    Streaming --> ProcessStreaming
```

---

## Managed and BYOK Providers

### Supported REST Providers

OpenWhispr supports standard REST-based transcription requests compatible with the OpenAI Whisper API interface. This is abstracted in the `processWithOpenAIAPI` method which handles request formatting, retries, and response parsing [src/helpers/audioManager.js:921]().

| Provider              | Default Endpoint                          | Supported Models                        |
|-----------------------|-----------------------------------------|---------------------------------------|
| OpenAI                | `api.openai.com/v1/audio/transcriptions`| `whisper-1`                           |
| Groq                  | `api.groq.com/openai/v1/audio/transcriptions` | `whisper-large-v3-turbo`        |
| Mistral               | `api.mistral.ai/v1/audio/transcriptions`| `mistral-embed` (transcription variant)|
| Custom                | User-defined                            | Any OpenAI-compatible model           |

### API Key Management

- API keys are securely stored and retrieved via IPC from the main process's encrypted store.
- The `ReasoningService` manages a `SecureCache` in memory for API keys during the app lifecycle [src/services/ReasoningService.ts:41-42]().
- `AudioManager` also caches transcription keys locally to reduce repetitive IPC requests [src/helpers/audioManager.js:124-125]().

### API Key Flow Diagram

```mermaid
graph LR
    subgraph Renderer Process
        AM["AudioManager.getAPIKey()"]
        SC["SecureCache (ReasoningService)"]
    end
    
    subgraph Main Process
        IPC["IPC: getOpenAIKey / getGroqKey"]
        Keyring["OS Keyring / @napi-rs/keyring"]
    end
    
    AM -->|1. Check Cache| SC
    SC -->|2. Request Key| IPC
    IPC -->|3. Decrypt| Keyring
    Keyring -->|4. Return Key| IPC
    IPC -->|5. Update Cache| SC
```

---

## Real-time Streaming Services

OpenWhispr provides real-time transcription with low latency via persistent WebSocket connections to cloud providers. This enables partial transcripts as speech is detected, suitable for live dictation.

### Supported Streaming Providers and Classes

| Provider          | Implementation Class        | Protocol                          |
|-------------------|-----------------------------|----------------------------------|
| AssemblyAI        | `AssemblyAiStreaming`        | WebSocket (raw PCM + JSON)        |
| Deepgram          | `DeepgramStreaming`          | WebSocket (raw PCM + JSON)        |
| OpenAI Realtime   | `OpenAIRealtimeStreaming`    | WebSocket (JSON messages + PCM)   |
| Tinfoil Realtime  | `TinfoilRealtimeStreaming`   | WebSocket Attested Transport      |
| Corti             | `CortiStreaming`             | WebSocket (raw PCM + JSON config) |

### Streaming Client Lookup

The mapping of streaming provider codes to implementation classes is defined in [src/helpers/meetingStreamingProviders.js:7-41]():

```js
const STREAMING_CLIENT_BY_PROVIDER = {
  "openai-realtime": OpenAIRealtimeStreaming,
  "assemblyai-realtime": AssemblyAiStreaming,
  "deepgram-realtime": DeepgramStreaming,
  "corti-realtime": CortiStreaming,
  "tinfoil-realtime": TinfoilRealtimeStreaming,
};
```

Only providers in `ALLOWED_MEETING_PROVIDERS` are permitted for streaming; unknown providers cause explicit connection errors [src/helpers/meetingStreamingProviders.js:17-41]().

---

### Streaming Data Flow

The `AudioManager` uses an `AudioWorkletNode` (`PCMStreamingProcessor`) to capture microphone audio as 16-bit PCM data chunks, which are streamed over WebSocket connections to the selected provider.

```mermaid
graph TD
    subgraph "Browser Audio Pipeline"
        Mic["Microphone Input"]
        Worklet["PCMStreamingProcessor (AudioWorklet)"]
    end
    
    subgraph "Real-time Streaming Service"
        WS["WebSocket Connection"]
        STT["Cloud Speech-to-Text Engine"]
    end
    
    subgraph "UI and State"
        Preview["Dictation Preview Window"]
        Store["transcriptionStore (Zustand)"]
    end
    
    Mic --> Worklet
    Worklet -->|16bit PCM chunks| WS
    WS -->|partial transcripts| Preview
    WS -->|final transcripts| Store
```

---

### Key Implementation Highlights of Streaming Providers

#### OpenAIRealtimeStreaming

- Implements WebSocket JSON protocol targeting model `gpt-4o-mini-transcribe` by default.
- Starts capturing and buffering audio immediately, streaming PCM at 24kHz.
- Handles VAD (Voice Activity Detection) via server session updates.
- Manages session expiration and connection timeout with internal timers.
- Provides event callbacks for partial/final transcripts and error states.
- Allows subclassing (e.g., `TinfoilRealtimeStreaming`) to customize connection creation and commit behavior ([src/helpers/openaiRealtimeStreaming.js:33-215]()).

#### TinfoilRealtimeStreaming

- Extends `OpenAIRealtimeStreaming` with a specialized attested socket factory provided by `createTinfoilRealtimeSocket()` ([src/helpers/tinfoilRealtimeStreaming.js:6-215]()).
- Employs audio energy detection to decide when to commit audio buffers.
- Implements commit throttling with timers to group utterances.
- Has robust recovery and error handling for commit failures.
- Overrides default model to `voxtral-mini-4b-realtime`.
- Prevents logging OpenAI labels to preserve provider identity.
- Used in secure enterprise environments with attestation and custom keys.

#### DeepgramStreaming

- Uses WebSocket streaming with `nova-3` or fallback `nova-2` models depending on language support.
- Manages token caching, refresh, and websocket keep-alive with silence frames.
- Supports a "warmup" preconnect feature to reduce connection latency.
- Implements reconnection strategies with rewarm attempts up to a maximum.
- Parses JSON responses with interim and final results.
- Pumps 16kHz 16-bit PCM audio as binary over WebSocket ([src/helpers/deepgramStreaming.js:71-232]()).

#### AssemblyAiStreaming

- Connects via WebSocket with parameters to control silence turn detection and speech model.
- Uses JSON ping-based keep-alive, similar "warmup" warm connection pre-establishment.
- Marshals audio with a frame-based 16kHz PCM format.
- Supports keyterms hinting and receive partial/final transcriptions.
- Handles token caching and refresh schedules ([src/helpers/assemblyAiStreaming.js:15-207]()).

#### CortiStreaming

- Supports OAuth token, environment, tenant parameters.
- Sends config JSON message after WebSocket open.
- Supports preconfig buffering before handshake.
- Supports connection warmup similar to AssemblyAI and Deepgram.
- Uses 16kHz PCM at 16bit.
- Implements connection loss notification and error handling ([src/helpers/cortiStreaming.js:10-199]()).

---

### Provider-Class Relationship Diagram

```mermaid
classDiagram
    direction LR

    class AudioManager {
      +processAudio()
      +startStreamingRecording()
      +getAPIKey()
    }

    class StreamingClientFactory {
      +getMeetingStreamingClient(provider) : StreamingClass
    }

    class OpenAIRealtimeStreaming {
      +connect(options)
      +sendAudio(buffer)
      +disconnect()
    }
    class TinfoilRealtimeStreaming {
      +connect()
      +sendAudio()
      +disconnect()
    }
    class DeepgramStreaming {
      +connect()
      +sendAudio()
      +warmup()
    }
    class AssemblyAiStreaming {
      +connect()
      +sendAudio()
      +warmup()
    }
    class CortiStreaming {
      +connect()
      +sendAudio()
      +warmup()
    }

    AudioManager --> StreamingClientFactory : streams provider choice
    StreamingClientFactory --> OpenAIRealtimeStreaming : "openai-realtime"
    StreamingClientFactory --> TinfoilRealtimeStreaming : "tinfoil-realtime"
    StreamingClientFactory --> DeepgramStreaming : "deepgram-realtime"
    StreamingClientFactory --> AssemblyAiStreaming : "assemblyai-realtime"
    StreamingClientFactory --> CortiStreaming : "corti-realtime"
```

---

## Response Processing and Post-Processing (Reasoning)

After transcription, text may be routed through the `ReasoningService` for AI-powered cleanup, error correction, or agent command detection.

- The `resolveReasoningRoute()` function in the `audioManager` determines whether the transcript should invoke reasoning, agent mode, cleanup mode, or skip post-processing [src/helpers/audioManager.js:22-63]().
- `ReasoningService.process()` applies language model prompts to enhance transcription or trigger agent workflows [src/services/ReasoningService.ts:136-178]().

### Reasoning Routing Diagram

```mermaid
graph TD
    Transcript["Raw Transcript Text"]
    ReasoningRoute["resolveReasoningRoute()"]
    AgentMode["Agent Mode"]
    CleanupMode["Cleanup Mode"]
    Skip["No Reasoning"]

    ReasoningService["ReasoningService.process()"]

    Transcript --> ReasoningRoute
    ReasoningRoute -->|Agent| AgentMode
    ReasoningRoute -->|Cleanup| CleanupMode
    ReasoningRoute -->|Off| Skip

    AgentMode --> ReasoningService
    CleanupMode --> ReasoningService
```

---

## Fallback and Error Handling

- Failures from cloud API calls (authentication errors like 401 or rate limits 429) trigger fallback to local Whisper transcription if enabled in settings [src/helpers/audioManager.js:1192-1219]().
- This fallback ensures robustness and service continuity during API outages or quota problems.
- All cloud transcription requests record timing metrics useful for latency analysis and telemetry ([src/hooks/useAudioRecording.js:148-156](), [src/helpers/audioManager.js:1105-1110]()).

---

# Summary

OpenWhispr’s cloud and streaming transcription system offers a comprehensive set of providers and modes tailored for different workflows:

- Managed cloud for ease of use.
- BYOK REST APIs for privacy-conscious users.
- Advanced real-time streaming providers for low-latency, scalable dictation.

The codebase implements these services through modular, reusable classes with well-defined lifecycle methods (`connect`, `sendAudio`, `disconnect`) and robust error/recovery handling. Key modules such as `AudioManager` manage routing and API key management, while streaming-specific classes execute WebSocket-based communication with their respective cloud APIs.

---

**Sources:**  
- [src/helpers/audioManager.js:219-289, 921-1260]()  
- [src/services/ReasoningService.ts:41-42, 136-178]()  
- [src/helpers/openaiRealtimeStreaming.js:1-215]()  
- [src/helpers/tinfoilRealtimeStreaming.js:1-215]()  
- [src/helpers/deepgramStreaming.js:1-232]()  
- [src/helpers/assemblyAiStreaming.js:1-207]()  
- [src/helpers/cortiStreaming.js:1-199]()  
- [src/helpers/meetingStreamingProviders.js:1-41]()

---

# Page: Model Downloads and Management

# Model Downloads and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/build-macos-fast-paste.js](scripts/build-macos-fast-paste.js)
- [scripts/download-llama-server.js](scripts/download-llama-server.js)
- [scripts/download-sherpa-onnx.js](scripts/download-sherpa-onnx.js)
- [scripts/download-whisper-cpp.js](scripts/download-whisper-cpp.js)
- [scripts/lib/download-utils.js](scripts/lib/download-utils.js)
- [src/components/LocalModelPicker.tsx](src/components/LocalModelPicker.tsx)
- [src/components/LocalWhisperPicker.tsx](src/components/LocalWhisperPicker.tsx)
- [src/components/ReasoningModelSelector.tsx](src/components/ReasoningModelSelector.tsx)
- [src/components/TranscriptionModelPicker.tsx](src/components/TranscriptionModelPicker.tsx)
- [src/components/ui/DownloadProgressBar.tsx](src/components/ui/DownloadProgressBar.tsx)
- [src/components/ui/ModelCardList.tsx](src/components/ui/ModelCardList.tsx)
- [src/components/ui/ProviderIcon.tsx](src/components/ui/ProviderIcon.tsx)
- [src/components/ui/ProviderTabs.tsx](src/components/ui/ProviderTabs.tsx)
- [src/components/ui/select.tsx](src/components/ui/select.tsx)
- [src/components/ui/tabs.tsx](src/components/ui/tabs.tsx)
- [src/helpers/whisperCppRelease.js](src/helpers/whisperCppRelease.js)
- [src/hooks/useModelDownload.ts](src/hooks/useModelDownload.ts)

</details>



This page documents the comprehensive model download and management system employed within OpenWhispr, covering transcription and reasoning models. It details the centralized model registry architecture, the asynchronous download process with progress and error handling, cache directory management, and the distinction between runtime binaries and model files.

For context on how these models integrate into the transcription and reasoning pipelines, refer to the respective pages on [Local Whisper Transcription](#3.2), [Local Parakeet (NVIDIA) Transcription](#3.3), and [Local LLM Inference with llama.cpp](#4.2).

---

## Model Registry Architecture

OpenWhispr maintains a centralized model registry to unify access to all models for transcription (Whisper, Parakeet) and reasoning (LLMs). This registry is defined primarily in `modelRegistryData.json` and accessed via the `ModelRegistry` class.

### Registry Structure and Model Types

The registry classifies models into the following categories:

- **Whisper models**: Various size versions including `tiny`, `base`, `small`, `medium`, `large`, `turbo`.
- **Parakeet models**: Specialized NVIDIA GPU-accelerated transcription models (e.g., `parakeet-tdt-0.6b-v3`).
- **Diarization models**: Speaker diarization resources (e.g., `pyannote`, `campplus`).
- **Cloud transcription providers**: Reference data for cloud services such as OpenAI, Groq, Mistral.

Each category is specified with rich metadata to assist in download, validation, and UI presentation.

```mermaid
graph TB
    subgraph "Model Registry (Central Source of Truth)"
        Registry[modelRegistryData.json / ModelRegistry.ts]
    end
    
    subgraph "Model Categories"
        Whisper["Whisper Models<br/>{tiny, base, small, medium, large, turbo}"]
        Parakeet["Parakeet Models"]
        Diarization["Diarization Models"]
        Cloud["Cloud Transcription Providers"]
    end
    
    subgraph "System Consumers"
        WhisperMgr["WhisperManager<br/>getWhisperModelConfig()"]
        ParakeetMgr["ParakeetManager<br/>getParakeetModelConfig()"]
        UI["TranscriptionModelPicker UI Components"]
        ModelRegistryClass["ModelRegistry.ts"]
    end
    
    Registry --> Whisper
    Registry --> Parakeet
    Registry --> Diarization
    Registry --> Cloud
    
    Whisper --> WhisperMgr
    Parakeet --> ParakeetMgr
    Cloud --> ModelRegistryClass
    
    ModelRegistryClass --> UI
    WhisperMgr --> UI
    ParakeetMgr --> UI
```

### Model Metadata Schema

Models in the registry have fields tailored per engine type:

| Field              | Type           | Description                                                                                   |
|--------------------|----------------|-----------------------------------------------------------------------------------------------|
| `downloadUrl`      | string         | Direct URL for model download (e.g., HuggingFace, GitHub, or k2-fsa hosting)                   |
| `fileName`         | string         | Target filename for single-file models                                                        |
| `extractDir`       | string         | Directory name for extracted archives (used mainly in Parakeet/TDT models)                    |
| `expectedSizeBytes`| number         | Precise size check for Whisper models to validate download integrity                          |
| `sizeMb`           | number         | Model size in megabytes for UI display and disk space estimations                             |
| `description`      | string         | Human-friendly description for UI                                                             |

These metadata inform download, storage, and validation processes.

**Sources:** [src/models/modelRegistryData.json:1-134](), [src/helpers/parakeet.js:18-28]()

---

## Download Pipeline

OpenWhispr uses a robust, asynchronous download pipeline implemented via the `useModelDownload` React hook. The pipeline supports multiple model types (`whisper`, `llm`, `parakeet`), provides progress tracking, cancellation, error handling, and communicates through intermediate IPC layers with backend model-managing services.

### Download Flow Architecture

The following sequence diagram illustrates the flow from UI initiation through backend download and progress reporting:

```mermaid
sequenceDiagram
    participant UI as TranscriptionModelPicker / LocalModelPicker
    participant Hook as useModelDownload Hook
    participant IPC as IPC Handlers (electronAPI)
    participant Manager as WhisperManager / ParakeetManager
    participant Utils as Download Utilities (downloadFile)
    participant FS as File System (cache directory)
    
    UI->>Hook: downloadModel(modelId)
    Hook->>Hook: setDownloadingModel(modelId)
    Hook->>IPC: downloadModel request (modelId)
    IPC->>Manager: validate and start download
    Manager->>Utils: downloadFile(url, path)
    loop While download in progress
        Utils->>Manager: emit progress events (bytes downloaded / total)
        Manager->>IPC: emit progress event
        IPC->>Hook: receive progress event
        Hook->>UI: update download progress UI
    end
    Utils->>FS: write downloaded data stream to disk
    Manager->>Manager: validate downloaded file (size, checksum)
    Manager->>IPC: emit download completion event
    Hook->>Hook: clear downloadingModel state
    Hook->>UI: notify download completion
```

- `useModelDownload` uses a combination of React state and event listeners on `window.electronAPI` IPC channels for commands like `downloadWhisperModel` and events like `whisperDownloadProgress`.
- The actual file transfer uses electron's net module or native fetch, supporting proxy and TLS validation.
- Download progress updates are throttled and include percentage, bytes downloaded, estimated speed, and ETA.
- Downloads can be cancelled mid-way and trigger proper cleanup.
- Upon completion, local state and global window events ensure consistent UI refresh across components.

**Sources:** [src/hooks/useModelDownload.ts:85-186](), [src/helpers/downloadUtils.js:110-220](), [src/components/TranscriptionModelPicker.tsx:14-44]()

### Runtime Binaries and Acceleration Modules

OpenWhispr distinguishes between **model files** (transcription/LLM weights) and required **runtime binaries** (native executables providing hardware acceleration or model serving).

- **Whisper CUDA Binaries**: Managed by `WhisperCudaManager`. Downloads platform-specific whisper.cpp servers with CUDA support from GitHub releases. Stored in `resources/bin/` with a JSON marker for validation.
- **llama.cpp Vulkan Binaries**: Managed by `LlamaVulkanManager`. Handles Vulkan-accelerated llama-server binaries with download, activation, and reset support.
- **Parakeet Binaries**: Similarly managed binaries for sherpa-onnx transcription and diarization.

These binaries are downloaded only once unless force-updated and verified for completeness via marker files and dependent libraries presence.

**Sources:** [scripts/download-whisper-cpp.js:15-160](), [scripts/download-llama-server.js:15-130](), [scripts/download-sherpa-onnx.js:18-130]().

---

## Progress Tracking and State Management

### The `useModelDownload` Hook

The React hook `useModelDownload` centralizes download state management:

- **State variables:**
  - `downloadingModel`: ID of the current model being downloaded or `null`
  - `downloadProgress`: Object with `percentage`, `downloadedBytes`, `totalBytes`, optional speed and ETA
  - `isCancelling`: Indicates whether a cancellation request is in progress
  - `isInstalling`: Flags when installation/unpacking is ongoing
  - `downloadError`: Any error string resulting from the download

- **Core APIs provided:**
  - `downloadModel(modelId, onCompleteCallback?)` starts a new model download
  - `cancelDownload()` cancels an ongoing download
  - `deleteModel(modelId, afterDeleteCallback?)` deletes an existing model from disk and cache
  - Automatic hydration of active downloads on mount (in case app restarts with ongoing downloads)
  - Emits global `openwhispr-local-models-changed` window events on model changes

### Download Progress Format

```typescript
export interface DownloadProgress {
  percentage: number;
  downloadedBytes: number;
  totalBytes: number;
  speed?: number; // bytes per second
  eta?: number;   // seconds remaining
}
```

Progress events arriving at the hook are throttled to updates no more frequent than 100ms to avoid overwhelming the UI.

### Error Handling & Messaging

Errors are classified and mapped to user-friendly, localized strings based on error codes or content patterns:

| Error Pattern | User Message Category |
|---------------|-----------------------|
| EXTRACTION_FAILED | Installation or extraction failure |
| TLS_ERROR | Certificate or secure transport failure |
| ETIMEDOUT | Network timeout or stalled connection |
| ENOTFOUND | DNS failure or resource missing |
| disk space | Insufficient local storage |
| corrupted/incomplete | Corrupted download detected |
| HTTP 429 | Rate limiting by server |
| HTTP 4xx/5xx | Generic server error messages |

This aids in delivering actionable feedback and retry suggestions.

**Sources:** [src/hooks/useModelDownload.ts:59-83](), [src/helpers/downloadUtils.js:27-41]()

---

## Cache Directory and Storage Management

Downloaded models and runtime binaries are organized in platform-appropriate directories:

| Artifact Type      | Cache Directory                  | Manager / Accessor                         |
|--------------------|---------------------------------|-------------------------------------------|
| Whisper models     | `whisper-models/` (inside App Data) | `WhisperManager.getModelsDir()`            |
| Parakeet models    | `parakeet-models/`               | `ParakeetManager.getModelsDir()` [parakeet.js:41-43]() |
| Reasoning models   | `.cache/openwhispr/models/`     | `ModelManager.getModelsDir()` [ModelManager.ts:47-50]() |
| Runtime binaries   | `resources/bin/` (app's bin dir) | `getCudaBinaryDir()`, `binDir` [whisperCudaManager.js:46-52]() |

Downloads older than 24 hours or incomplete are regularly cleaned up automatically by utility functions to prevent stale cache bloat.

**Sources:** [src/helpers/parakeet.js:41-43](), [src/helpers/whisperCudaManager.js:46-52](), [src/helpers/llamaVulkanManager.js:48-49](), [src/helpers/ModelManager.ts:47-50](), [src/helpers/downloadUtils.js:14]()

---

## Integration Example: Local Model Picker UI

The `LocalModelPicker` and `LocalWhisperPicker` components are concrete UI implementations consuming the `useModelDownload` hook and the model registry data.

- They display installed models with their download statuses.
- Allow download, deletion, and cancellation actions.
- Reflect download progress bars from the hook state.
- Automatically refresh their listed models after download or deletion events.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph UI Layer
        TMP[TranscriptionModelPicker / LocalWhisperPicker / LocalModelPicker]
        DP[DownloadProgressBar]
        CD[ConfirmDialog for deletion]
    end
    
    subgraph Hooks
        UMD[useModelDownload Hook]
    end
    
    subgraph IPC Layer
        IPC[electronAPI IPC calls<br/> downloadWhisperModel, deleteModel]
    end
    
    subgraph Backend Service
        MGR[WhisperManager / ParakeetManager]
        FS[Local File System / Cache Directories]
    end
    
    TMP --> UMD
    UMD --> IPC
    IPC --> MGR
    MGR --> FS
    FS --> MGR
    MGR --> IPC
    IPC --> UMD
    UMD --> TMP
    TMP --> DP
    TMP --> CD
```

This architecture enables reactive UI feedback and safe user-driven model lifecycle operations.

**Sources:** [src/components/LocalModelPicker.tsx:43-180](), [src/components/LocalWhisperPicker.tsx:26-198](), [src/hooks/useModelDownload.ts:85-180](), [src/components/TranscriptionModelPicker.tsx:14-100]()

---

## Summary

- OpenWhispr centralizes model information in a single registry facilitating consistent metadata usage across UI and backend components.
- The `useModelDownload` hook manages asynchronous download lifecycle with progress, errors, and cancellations, reflecting state seamlessly in the UI.
- Platform-specific binary dependencies for accelerated transcription/LLM inference are managed and validated alongside model files.
- Cache directories are organized by model type and managed efficiently with cleanup protocols to maintain disk hygiene.

This system balances user transparency, robustness, and extensibility for adding new models or accelerating technologies in the future.

---

**Sources:**  
- [src/models/modelRegistryData.json:1-134]()  
- [src/hooks/useModelDownload.ts:1-186]()  
- [src/components/TranscriptionModelPicker.tsx:1-197]()  
- [src/components/LocalModelPicker.tsx:1-204]()  
- [src/components/LocalWhisperPicker.tsx:1-203]()  
- [scripts/download-whisper-cpp.js:15-160]()  
- [scripts/download-llama-server.js:15-130]()  
- [scripts/download-sherpa-onnx.js:18-130]()  
- [src/helpers/downloadUtils.js:1-218]()  
- [src/helpers/parakeet.js:18-44]()  
- [src/helpers/whisperCudaManager.js:38-60]()  
- [src/helpers/llamaVulkanManager.js:46-49]()  
- [src/helpers/ModelManager.ts:40-70]()

---

# Page: Meeting Recording and Diarization

# Meeting Recording and Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-windows-system-audio-helper.yml](.github/workflows/build-windows-system-audio-helper.yml)
- [LOCAL_WHISPER_SETUP.md](LOCAL_WHISPER_SETUP.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/network-allowlist.md](docs/network-allowlist.md)
- [native/meeting-aec-helper/CMakeLists.txt](native/meeting-aec-helper/CMakeLists.txt)
- [native/meeting-aec-helper/compat/rtc_base/win32.h](native/meeting-aec-helper/compat/rtc_base/win32.h)
- [resources/windows-system-audio-helper.c](resources/windows-system-audio-helper.c)
- [scripts/build-meeting-aec-helper.js](scripts/build-meeting-aec-helper.js)
- [scripts/download-windows-system-audio-helper.js](scripts/download-windows-system-audio-helper.js)
- [scripts/lib/meeting-aec-build.js](scripts/lib/meeting-aec-build.js)
- [src/components/MeetingRecordingMount.tsx](src/components/MeetingRecordingMount.tsx)
- [src/helpers/audioActivityDetector.js](src/helpers/audioActivityDetector.js)
- [src/helpers/diarization.js](src/helpers/diarization.js)
- [src/helpers/liveSpeakerIdentifier.js](src/helpers/liveSpeakerIdentifier.js)
- [src/helpers/meetingDetectionEngine.js](src/helpers/meetingDetectionEngine.js)
- [src/helpers/meetingDiarizationInput.js](src/helpers/meetingDiarizationInput.js)
- [src/helpers/meetingProcessDetector.js](src/helpers/meetingProcessDetector.js)
- [src/helpers/notificationTimer.js](src/helpers/notificationTimer.js)
- [src/helpers/ownProcessPids.js](src/helpers/ownProcessPids.js)
- [src/helpers/speakerCount.js](src/helpers/speakerCount.js)
- [src/stores/meetingRecordingStore.ts](src/stores/meetingRecordingStore.ts)
- [src/utils/participants.ts](src/utils/participants.ts)
- [test/helpers/audioActivityDetector.test.js](test/helpers/audioActivityDetector.test.js)
- [test/helpers/diarizationSpeakerMerge.test.js](test/helpers/diarizationSpeakerMerge.test.js)
- [test/helpers/liveSpeakerIdentifier.test.js](test/helpers/liveSpeakerIdentifier.test.js)
- [test/helpers/meetingDetectionEngine.test.js](test/helpers/meetingDetectionEngine.test.js)
- [test/helpers/meetingDiarizationInput.test.js](test/helpers/meetingDiarizationInput.test.js)
- [test/helpers/meetingSpeakerReconcile.test.js](test/helpers/meetingSpeakerReconcile.test.js)
- [test/helpers/meetingStreamingWiring.test.js](test/helpers/meetingStreamingWiring.test.js)
- [test/helpers/notificationTimer.test.js](test/helpers/notificationTimer.test.js)
- [test/helpers/participants.test.js](test/helpers/participants.test.js)
- [test/helpers/speakerCount.test.js](test/helpers/speakerCount.test.js)
- [test/helpers/transcriptText.test.js](test/helpers/transcriptText.test.js)
- [test/helpers/windowManagerMeetingNotification.test.js](test/helpers/windowManagerMeetingNotification.test.js)
- [test/helpers/windowsHelperSpawnHide.test.js](test/helpers/windowsHelperSpawnHide.test.js)
- [test/stores/meetingRecordingStoreSystemAudioDegraded.test.js](test/stores/meetingRecordingStoreSystemAudioDegraded.test.js)
- [test/utils/participants.test.js](test/utils/participants.test.js)

</details>



The meeting recording and diarization subsystem in OpenWhispr provides automated meeting detection, high-fidelity multi-source audio capture including system sound, speaker diarization, and user interface overlays for managing meeting recordings. It integrates signals from calendar events, running meeting applications, and audio activity to present in-context meeting recording prompts and ongoing transcription with speaker identification.

---

## Meeting Detection Architecture

At the core of the meeting recording orchestration is the `MeetingDetectionEngine`. It aggregates inputs from multiple detectors and managers to assess if a meeting is active or imminent and when recording should start or stop automatically.

### Key Components of Meeting Detection

| Component | Role | Code Location |
| --------- | ---- | ------------- |
| `MeetingDetectionEngine` | Core coordinator; manages meeting detections, notifications, auto-end logic, and interacts with the window manager for UI overlays. | `src/helpers/meetingDetectionEngine.js:40-175` |
| `AudioActivityDetector` | Detects sustained microphone usage and external mic state, operating in event-driven or polling mode with platform-optimized native listeners. | `src/helpers/audioActivityDetector.js:20-169` |
| `MeetingProcessDetector` | Tracks lifecycle events of known meeting applications (Zoom, Teams, Webex, FaceTime), using platform-specific mechanisms (e.g., macOS workspace notifications or polling). | `src/helpers/meetingProcessDetector.js:34-183` |
| `GoogleCalendarManager` | Supplies calendar events context for signaling imminent or ongoing meetings with metadata. (Not shown here) | - |

### Data Flow and Detection Logic

- The `MeetingProcessDetector` emits events when monitored meeting apps start or end.
- The `AudioActivityDetector` emits `"sustained-audio-detected"` events when mic activity exceeds thresholds.
- The `MeetingDetectionEngine` listens to these detectors and tracks active signals to decide when to notify the user or start recordings.
- Meeting events within `IMMINENT_THRESHOLD_MS` (default 5 minutes) influence whether detected meetings are considered imminent and supply UI summary data.
- Upon auto-end conditions (e.g., silence after a meeting ends or meeting app processes exit), the engine triggers automatic recording stop requests.
- The engine maintains internal state for user overrides like recording restarts, offers retry grace periods to prevent premature stops.

#### Meeting Detection Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Meeting App Check"]
        B["Mic Activity Check"]
        C["Calendar Check"]
        D["User Prompt"]
    end

    subgraph "Code Entity Space"
        A --> E["MeetingProcessDetector"]
        B --> F["AudioActivityDetector"]
        C --> G["GoogleCalendarManager"]
        
        E -- "meeting-process-detected" --> H["MeetingDetectionEngine"]
        F -- "sustained-audio-detected" --> H
        G -- "getActiveMeetingState()" --> H
        
        H -- "showMeetingNotification()" --> I["WindowManager"]
    end
```

Sources: `[src/helpers/meetingDetectionEngine.js:40-175]()`, `[src/helpers/audioActivityDetector.js:20-169]()`, `[src/helpers/meetingProcessDetector.js:34-183]()`

---

## Audio Activity Detection

The `AudioActivityDetector` monitors microphone usage and manages external mic states to deduce if a meeting-related conversation is ongoing.

### Implementation Details

- Prefer event-driven native listeners if supported (e.g., on macOS it listens to Core Audio device properties).
- Fall back to periodic polling on platforms without reliable event-driven APIs.
- Uses counters and timers to debounce and detect sustained microphone activity, preventing false positives from transient noises.
- Tracks which processes own mic usage and excludes OpenWhispr's own PIDs to avoid self-detection.
- Emits `"sustained-audio-detected"` events with relevant state, used by the meeting detection engine.

### Key Methods and Events

- `start()` and `stop()` manage lifecycle.
- `setUserRecording(active)` toggles state to ignore audio detection during manual recording.
- `getExternalMicState()` reports if any "external" mic being used (not OpenWhispr).
- `dismiss()` suppresses prompts and starts cooldown timers.

### Platform Details

- Windows polling uses PowerShell to check microphone registry.
- Linux periodically calls `pactl` commands.
- macOS uses a native listener binary communicating via stdout events (not detailed here).

Sources: `[src/helpers/audioActivityDetector.js:1-188]()`

---

## Meeting Process Detection

Tracks well-known meeting application processes to provide context and additional signals for meeting detection.

- Supports Zoom, Microsoft Teams, Webex, and FaceTime by process executable name or bundle identifier.
- On macOS uses `systemPreferences.subscribeWorkspaceNotification` for app lifecycle events.
- On Windows and Linux, falls back to polling every 30 seconds.
- Emits `"meeting-process-detected"` and `"meeting-process-ended"` events.
- Holds maps of currently detected processes to support accurate tracking.

Sources: `[src/helpers/meetingProcessDetector.js:1-183]()`

---

## Multi-Source Audio Capture

OpenWhispr can capture both microphone (local user speech) and system audio (outputs from remote speakers or other apps) for enriched meeting transcription.

### System Audio Capture

- On Windows, uses a native helper binary `windows-system-audio-helper.exe` which captures system-level audio via WASAPI loopback and excludes OpenWhispr's own audio.
- On macOS 14.2+, the `AudioTapManager` manages a native Swift binary (`macos-audio-tap`) that taps system sound without needing virtual drivers or user interaction for device selection.
- On Linux, PipeWire sink monitor is used directly for system audio capture. No user prompt is expected.

### Acoustic Echo Cancellation (AEC)

- A native `meeting-aec-helper` binary built with WebRTC's Audio Processing Module removes echo caused by system audio playback bleeding into the microphone.
- The helper receives two streams: mic input and system audio reference, and outputs echo-canceled clean mic audio for transcription.
- The build system uses CMake and supports cross-platform compilation for darwin, linux, and win32, CPU architectures x64 and arm64.
 
Sources: `[resources/windows-system-audio-helper.c:1-126]()`, `[src/helpers/audioTapManager.js:130-154]()`, `[scripts/lib/meeting-aec-build.js:8-19]()`, `[native/meeting-aec-helper/CMakeLists.txt:1-24]()`

---

## Speaker Diarization Pipeline

The diarization subsystem determines "who spoke when" by combining voice activity detection, speaker segmentation, embedding extraction, and clustering.

### DiarizationManager

- Manages the lifecycle and path resolution for the `sherpa-onnx-diarize` binary and models.
- Downloads and verifies required models:
  - `pyannote-segmentation` for speech segmentation.
  - `3dspeaker_speech_campplus` for speaker embeddings.
  - `silero_vad.onnx` for voice activity detection.
- Provides APIs to check model availability, download progress, and binary execution.
- Implements deduplication logic to filter overlapping microphone and system audio segments, preventing double transcription. This is done by comparing text overlaps between sources to identify and suppress bleed-through.

### LiveSpeakerIdentifier

- Performs incremental live speaker identification during a meeting:
  - Maintains a rolling buffer of audio and VAD states.
  - Segments speech into chunks longer than 1.5 seconds.
  - Extracts speaker embeddings for chunks.
  - Uses cosine similarity matching (threshold 0.65) to cluster embeddings and identify speakers.
  - Integrates with `DiarizationManager` to ensure VAD model and embedding extraction are ready.
  - Provides APIs to map speaker IDs to names and manage transient state.

### Diarization Pipeline Flow

```mermaid
graph LR
    subgraph "Audio Processing"
        PCM["Raw Audio Buffer"] --> VAD["Silero VAD"]
        VAD --> SEG["Pyannote Segmentation"]
    end

    subgraph "Identification"
        SEG --> EMB["Speaker Embedding (CAM++)"]
        EMB --> MATCH["Cosine Similarity Matcher"]
        MATCH --> PROFILE["Speaker Profile / ID"]
    end

    subgraph "Code Entities"
        VAD --- DMan["DiarizationManager"]
        SEG --- DMan
        EMB --- LSI["LiveSpeakerIdentifier"]
        MATCH --- LSI
    end
```

Sources: `[src/helpers/diarization.js:61-130]()`, `[src/helpers/liveSpeakerIdentifier.js:141-213]()`

---

## Meeting Recording State Management and UI Overlays

The meeting recording state is managed via `meetingRecordingStore.ts` which holds current transcription segments, diarization results, speaker assignments, and audio source states.

### System Audio Capture and Strategy

- System audio capture uses different strategies (loopback, portal) configurable via settings.
- The store provides APIs to start and stop system audio capture streams and interface with meeting diarization pipelines.
- It tracks mic capture status, audio levels, and partial transcription buffer for the UI.

### Meeting UI and Notification Overlays

- The `WindowManager` renders meeting-related notifications for meeting detection, recording started/stopped, and auto-stop prompts.
- Notifications can be clicked for actions like restarting a recording or opening meeting URLs.
- The system supports multiple notification window sizes and adaptive placement.
- IPC is used to broadcast meeting detection status and recording commands from main process to renderer windows.

Sources: `[src/stores/meetingRecordingStore.ts:1-190]()`, `[src/helpers/meetingDetectionEngine.js:40-175]()`, `[test/helpers/windowManagerMeetingNotification.test.js:1-77]()`

---

# Summary

The Meeting Recording and Diarization subsystem of OpenWhispr integrates multi-source detection from audio, process, and calendaring signals to automatically prompt, start, and stop meeting recordings. It captures microphone and system audio with platform-appropriate native helpers, applies acoustic echo cancellation, and uses an advanced diarization pipeline combining VAD and speaker embeddings for identifying participants. User interactions, notifications, and recording state flows are coordinated through central stores and a window manager overlay system.

This architecture enables seamless, accurate meeting transcription and speaker attribution in a privacy-conscious local-first desktop environment.

---

# References and Source Files

- `src/helpers/meetingDetectionEngine.js:1-175`
- `src/helpers/audioActivityDetector.js:1-188`
- `src/helpers/meetingProcessDetector.js:1-183`
- `src/helpers/diarization.js:61-130`
- `src/helpers/liveSpeakerIdentifier.js:141-213`
- `src/stores/meetingRecordingStore.ts:1-190`
- `resources/windows-system-audio-helper.c:1-126`
- `src/helpers/audioTapManager.js:130-154`
- `scripts/lib/meeting-aec-build.js:8-19`
- `native/meeting-aec-helper/CMakeLists.txt:1-24`
- `test/helpers/windowManagerMeetingNotification.test.js:1-77`

---

# Page: File and Batch Transcription

# File and Batch Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/transcriptFormatter.js](src/helpers/transcriptFormatter.js)
- [src/helpers/translationChain.js](src/helpers/translationChain.js)
- [src/helpers/uploadTimestamps.js](src/helpers/uploadTimestamps.js)
- [src/services/fileTranscription.ts](src/services/fileTranscription.ts)
- [src/services/uploadNotes.ts](src/services/uploadNotes.ts)
- [src/stores/batchQueueStore.ts](src/stores/batchQueueStore.ts)
- [test/helpers/transcriptFormatter.test.js](test/helpers/transcriptFormatter.test.js)
- [test/helpers/translationChain.test.js](test/helpers/translationChain.test.js)
- [test/helpers/uploadTimestamps.test.js](test/helpers/uploadTimestamps.test.js)
- [test/services/fileTranscriptionTimestamps.test.js](test/services/fileTranscriptionTimestamps.test.js)
- [test/services/uploadNotes.test.js](test/services/uploadNotes.test.js)

</details>



This section documents the file and batch transcription subsystem of OpenWhispr. It covers how uploaded audio files or URLs are transcribed, including the core transcription service `fileTranscription`, the batch queue managed by `batchQueueStore`, transcript formatting and timestamp handling, the translation processing chain, and the use of custom ASR (automatic speech recognition) shim examples.

---

## 1. Overview and Purpose

OpenWhispr supports transcription of audio files either uploaded directly or downloaded from URLs. This is fundamental for users wanting to transcribe meeting recordings, podcasts, or any audio source into text notes. The system supports local transcription models (Whisper, Parakeet) and cloud-based services (OpenAI, Groq, Mistral, custom servers, etc.). Speaker diarization (labeling who spoke) and precise segment timestamps enhance transcript usability.

Batch transcription enables multiple files or URLs to be processed sequentially or concurrently with progress reporting and error handling, integrating results into user-accessible notes with rich export formats.

This page explains the implementation details, data flow, key classes/functions, and their interactions.

---

## 2. File Transcription Service (`fileTranscription.ts`)

The file transcription service is the core logic that dispatches transcription of audio files to local or cloud providers.

### Key Interfaces and Types

- `FileTranscriptionResult`: The structure of transcription results including success status, text, errors, diarization info, timestamps, and audio duration.
- `DiarizationSettings`: Controls whether diarization (speaker labeling) is enabled and its model readiness.
- `FileTranscriptionConfig`: Configuration including local/cloud toggles, model selections, API keys, provider URLs, language, and mode flags.
- `TranscriptionApiKeys`: API keys for cloud providers, including OpenAI, Groq, Mistral, Gemini, and custom transcription keys.

### Major Functions

- `getTranscriptionApiKey(provider, keys)`: Returns the appropriate API key for a given provider from a keys object.
- `transcribeFile(filePath, cfg, diarize, opts)`: The main dispatch function performing transcription:
  - If using OpenWhispr Cloud, uses a session-refreshed cloud IPC call.
  - If local Whisper is enabled, selects local provider (`"nvidia"`, `"cohere"`, or Whisper) and calls the local IPC transcription.
  - Otherwise resolves a transcription route which could be self-hosted or BYOK (Bring Your Own Key) to cloud services with timestamp and diarization options.
- `shouldUseByokDiarize(cfg, diarizationEnabled)`: Determines when diarization is handled natively by cloud BYOK providers (e.g., OpenAI and Mistral) or needs local diarization.

### Details and Flow

1. **Configuration Driven:** Based on `FileTranscriptionConfig`, the transcription is directed to the right backend.
2. **Local Whisper & Parakeet Support:** Local models can be selected to run entirely offline.
3. **Cloud and BYOK Providers:** For cloud providers, the system supports multiple APIs and models, with fallback to self-hosted servers if configured.
4. **Timestamps and Diarization:** Optional flags specify if segment timestamps and diarization info should be included, enabling richer transcript formatting and speaker labeling.

Sources: `src/services/fileTranscription.ts:1-191`()

---

## 3. Batch Queue Store (`batchQueueStore.ts`)

The batch queue store manages queues of files or URLs for bulk transcription processing in the background, decoupled from UI components.

### Store State

- `queue`: Array of `QueueItem`s representing files/URLs to transcribe.
- `isProcessing`: Boolean flag indicating if the batch processor is active.

### QueueItem

Each queue item contains:

- `id`: Unique UUID string.
- `source`: `"file"` or `"url"`.
- `name`, `path`, `url`, `sizeBytes`.
- `status`: Processing status; one of `"queued"`, `"downloading"`, `"transcribing"`, `"done"`, `"error"`.
- `progress`: Numeric 0–100 progress percentage.
- Optional fields for `error`, `warning`, diarization warnings, associated `noteId`, and `tempPath`.

### Core Functions

- `addFiles(files)`: Adds file entries to the queue with initial `"queued"` status.
- `addUrls(urls)`: Adds URL entries to the queue similarly.
- `removeQueueItem(id)`: Remove an item from the queue by ID.
- `cancelBatch()`: Cancels the current batch job, aborts ongoing downloads and transcriptions, and marks incomplete items with error status.
- `clearBatchQueue()`: Clears all items and stops processing.
- `processBatchQueue(transcribeOpts, diarization)`: The main queue processor function that runs asynchronously detached from React lifecycle:
  - Respects feature policy to allow/disallow transcription uploads.
  - Iterates over queue items sequentially.
  - For URLs, downloads audio asynchronously with progress feedback.
  - For each item, performs size validation.
  - Transcribes with diarization settings.
  - Handles errors, cancellations, and reports progress.
  - Persists the transcribed note via `saveUploadNote`.

### Processing Flow for Each Item

```mermaid
flowchart TD
  A["QueueItem (file or URL)"] -->|For URL| B[Download audio]
  B --> C{Download Success?}
  C -->|No| D[Set item error & stop]
  C -->|Yes| E[Transcribe audio file]
  E --> F{Success?}
  F -->|No| G[Set item error]
  F -->|Yes| H[Save transcript note]
  H --> I[Update queue status to done]
```

### Notes

- The use of a `runId` variable guards against concurrency and cancellation race conditions.
- The batch queue store interacts closely with the settings store, policy store, and upload notes service.
- Progress updates for download and transcription phases emit UI updates.

Sources: `src/stores/batchQueueStore.ts:1-198`()

---

## 4. Transcript Formatting and Timestamps (`transcriptFormatter.js`)

Transcripts are formatted into multiple export formats (TXT, SRT, JSON, Markdown) with consistent timestamp normalization and speaker resolution.

### Key Functions

- `resolveSpeaker(seg, speakerMappings)`: Derives displayable speaker name from segment metadata (e.g., `speakerName`, `speaker`, `source`). Supports localization keys like `"You"`, `"Others"`.
- `speakerKey(seg)`: Generates a key used to merge segments by the same speaker to avoid merging different speaker segments.
- `parseNoteDate(createdAt)`: Parses note creation timestamps accommodating SQLite UTC syntax and string formats.
- `resolveRecordingStartMs(segments, note)`: Determines the base timestamp (epoch ms) to normalize relative segment times from absolute timestamps.
- `normalizeSegmentTimestamps(segments, note)`: Normalizes segment timestamps into relative seconds offset from the recording start anchor.
- `mergeSegments(segments)`: Merges consecutive segments with the same speaker label and close timestamps (less than 2 seconds apart), combining texts and extending end timestamps.
- `formatTimestamp(seconds)`: Formats seconds to `HH:MM:SS`.
- `formatSrtTimestamp(seconds)`: Formats seconds to `HH:MM:SS,MS` for SRT subtitles.
- `extractMetadata(note)`: Extracts note title, localized date/time string, and participant names from note data.
- `formatTxt(note, segments, speakerMappings)`: Produces readable TXT transcript with timestamps and speakers.
- `formatSrt(segments, speakerMappings, note)`: Produces SRT subtitle format with timed cues and speaker labels where available.
- `formatJson(note, segments, speakerMappings)`: Serializes transcript to JSON with metadata, speaker list, and segments.

### Segment Timestamp Handling

- Uses absolute epoch millisecond timestamps internally for meeting notes.
- Upload transcripts often have relative timestamps starting at 0 seconds, merged using epoch anchor offsets to unify timestamps.
- On formatting, timestamps are rebased to start at zero for human-readable exports.

### Speaker Handling

- The system gracefully handles named speakers, placeholder speakers, missing speakers, and system vs mic audio sources.
- Speaker merging requires exact speaker keys to avoid text from different speakers merging oddly.

### Example: Merging logic

Segments from the same speaker whose timestamps are within 2 seconds merge into a single segment for cleaner output.

---

## 5. Upload Note Handling and Metadata (`uploadNotes.ts`)

This service handles saving uploaded transcripts and diarization metadata into notes.

### Functions and Concepts

- `buildUploadTranscript(segments, anchorMs)`: Serializes segments into JSON with epoch-based timestamps suitable for meeting notes infrastructure.
- `buildUploadNoteMetadata(diarization, durationSeconds, segments, anchorMs)`: Builds metadata for diarization columns (`diarization_enabled`, `expected_speaker_count`) and includes the serialized transcript to store on the note.
- `saveUploadNote()`: Single implementation to save the transcription note and follow-up updates for diarization and transcript columns, using Electron IPC calls.
- `uploadTitleFallback(text, fileName)`: Generates a fallback title for the note from the transcript text or filename.

### Diarization and Speaker Count

- Speaker count is normalized and clamped with `normalizeSpeakerCount()` to avoid unreasonable counts beyond max allowed.
- A `null` expected speaker count signifies automatic detection.
- Only writes diarization columns when diarization is enabled.

Sources: `src/services/uploadNotes.ts:1-134`()

---

## 6. Translation Chain Helper (`translationChain.js`)

When uploading files or performing post-processing, text may undergo a two-step chain: 

1. **Cleanup** — fixes transcription artifacts or sanitizes text.
2. **Translate** — translates the text to a target language if needed.

### Core Functionality

- `executeTranslationChain(opts)`: Orchestrates cleanup followed by translation asynchronously:
  - Supports conditional running of cleanup based on network/cloud availability (`cleanupReachable`).
  - Ensures failures in cleanup do not abort translation.
  - Uses normalization to detect if translation changed the text.
  - Fires callbacks on cleanup errors, empty translation results, or untranslated outcomes.
  - Tracks usage of cloud resources for reasoning or translation.

- `hasTextContent(value)`: Checks if text contains non-whitespace characters.
- `shouldRunTranslateStep(sourceLang, targetLang)`: Skips translation step if source equals target unless the source is auto.

---

## 7. Integration: Data Flow Diagram for File and Batch Transcription

```mermaid
flowchart TD
  subgraph "Uploader"
    U_File["File Input"] --> QAddFiles["addFiles()"]
    U_Url["URL Input"] --> QAddUrls["addUrls()"]
  end

  subgraph "Batch Queue Store (batchQueueStore.ts)"
    QAddFiles --> Queue["Queue (useBatchQueueStore)"]
    QAddUrls --> Queue
    Queue --> ProcBatch["processBatchQueue()"]
    ProcBatch --> BatchInteraction["Progress updates\n& status updates"]
  end

  subgraph "FileTranscription Service (fileTranscription.ts)"
    ProcBatch -->|Calls| TranscribeFile["transcribeFile()"]
    TranscribeFile -->|Uses local or cloud providers| LocalOrCloud["Local Whisper / Parakeet or Cloud BYOK"]
  end

  subgraph "UploadNotes Service (uploadNotes.ts)"
    TranscribeFile -->|Returns transcription| SaveUploadNote["saveUploadNote()"]
    SaveUploadNote --> NotifyUI["Update Note UI\nand Transcript access"]
  end

  subgraph "Transcript Formatting (transcriptFormatter.js)"
    SaveUploadNote --> FormatCalls["formatTxt(), formatSrt(), formatJson()"]
    FormatCalls --> UserExports["User Export / Display"]
  end
```

This diagram shows the data flow:

- Files or URLs are added to the batch queue.
- The batch queue asynchronously downloads (for URLs) and transcribes each file via `transcribeFile`.
- Transcriptions are saved into notes, and formatted for display/export.
- The UI is updated via store reaction to queue and note changes.

---

## 8. Custom ASR Shim Example

OpenWhispr supports custom ASR integration by leveraging the BYOK transcription interface. This allows developers to provide their own transcription API backend or local model shims that comply with the BYOK request/response contract.

- The `fileTranscription.ts` module's logic routes based on `transcriptionMode` and provider configuration.
- The BYOK providers receive a consistent options object including file path, API key, model, diarization and timestamp flags, and custom settings.
- IPC handlers are used for communication between renderer and main processes or external backends.
- This plugin-style design allows safe experimentation and extension with new transcription engines or APIs.

Sources: `src/services/fileTranscription.ts:90-159`(), plus implied via structure and comments.

---

## Summary Table of Key Code Artifacts

| Component              | Core File / Location                    | Description                                                    |
|------------------------|---------------------------------------|----------------------------------------------------------------|
| File Transcription     | `src/services/fileTranscription.ts`   | Main function `transcribeFile()` routes to local/cloud providers with diarization and timestamp support. |
| Batch Queue Store      | `src/stores/batchQueueStore.ts`       | Manages upload and URL batch queues, downloads, progress, and transcription orchestration. |
| Transcript Formatting  | `src/helpers/transcriptFormatter.js`  | Contains functions to merge, normalize, format (TXT, SRT, JSON) transcripts with timestamps and speakers. |
| Upload Notes Metadata  | `src/services/uploadNotes.ts`          | Serializes diarization and transcript segments into note records and manages saving notes. |
| Translation Chain      | `src/helpers/translationChain.js`      | Handles cleanup then optional translation of raw transcript text before saving. |

---

This comprehensive modular design supports flexible transcription workflows, integrates batching for usability, maintains rich metadata for enhanced transcripts, and prepares text for cross-language scenarios.

---

Sources:

- `src/services/fileTranscription.ts:1-191`  
- `src/stores/batchQueueStore.ts:1-198`  
- `src/helpers/transcriptFormatter.js:1-185`  
- `src/services/uploadNotes.ts:1-134`  
- `src/helpers/translationChain.js:1-75`

---

# Page: AI Reasoning System

# AI Reasoning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)

</details>



## Purpose and Scope

The AI Reasoning System enables advanced post-processing of transcriptions by leveraging large language models (LLMs). Its primary functions include **Transcription Cleanup**—improving grammar, formatting, and clarity of raw transcribed text—and **Agent Interactions**, which encompass executing voice commands, tool calls, and interactive dialogue.

It is designed as a multi-provider system that routes requests dynamically among local inference engines (`llama.cpp`), popular cloud LLM providers (OpenAI, Anthropic, Gemini, Groq), enterprise AI platforms, and the OpenWhispr Cloud service. The system manages API keys securely with auto-refresh and caching, supports retries and timeouts, and normalizes streamed AI outputs for integration into transcription workflows and the agent UI.

This page gives a high-level overview of the AI Reasoning System’s architecture, key components, routing strategies, API key management, thinking suppression, streaming capabilities, and integration with other core subsystems. Detailed implementation and usage can be found in the child pages referenced at the end.

---

## System Architecture

### Core Components and Flow

At the heart of the AI Reasoning System lies the singleton class `ReasoningService` which extends the shared base class `BaseReasoningService`. This service encapsulates all logic for routing requests to different AI providers, managing API keys, and handling streaming conversational responses.

- The **Renderer process** (frontend React/UI and audio pipeline) interacts with `ReasoningService` for post-processing transcriptions and handling agent commands.
- `ReasoningService` maintains a secure in-memory API key cache (`SecureCache`) and coordinates with the Main process for key retrieval.
- Providers implement standardized inference APIs and are registered centrally in `PROVIDER_REGISTRY`.
- Local inferences are delegated to `llama-server` processes managed by `LlamaServerManager`.
- Enterprise platform integrations run in the main process for security and SDK dependency reasons.

```mermaid
graph TB
  subgraph Renderer Process (UI and Audio)
    AudioMgr["AudioManager"]
    AgentUI["Agent Chat UI"]
  end
  
  subgraph "ReasoningService (singleton)"
    Router["processText() & Provider Router"]
    ApiKeyCache["SecureCache (apiKeyCache)"]
    ProviderContext["Shared ProviderContext (prompts, dictionary)"]
  end
  
  subgraph Provider Registry
    OpenAIProv["OpenAI Provider"]
    AnthropicProv["Anthropic Provider"]
    GeminiProv["Gemini Provider"]
    GroqProv["Groq Provider"]
    LocalProv["Local Inference (llama) Provider"]
  end
  
  subgraph Main Process (Security & Inference Helpers)
    TokenStore["tokenStore.js (OS Keyring)"]
    LlamaMgr["LlamaServerManager (llama-server)"]
    EnterpriseHelper["Enterprise AI Providers"]
  end

  AudioMgr -->|request reasoning| Router
  AgentUI --> Router
  Router --> ProviderContext
  ProviderContext --> ApiKeyCache
  Router --> OpenAIProv
  Router --> AnthropicProv
  Router --> GeminiProv
  Router --> GroqProv
  Router --> LocalProv
  ApiKeyCache --> TokenStore
  LocalProv --> LlamaMgr
  Router --> EnterpriseHelper
```

**Sources:** [src/services/ReasoningService.ts:2-60](), [src/helpers/audioManager.js:1-120](), [src/services/ai/inferenceProviders.ts:1-57](), [src/models/ModelRegistry.ts:141-215]()

### Key Classes and Responsibilities

| Component           | Symbol/Location                     | Responsibility                                             |
|---------------------|-----------------------------------|------------------------------------------------------------|
| Reasoning Core      | `ReasoningService` [ts:4-170]()   | Main AI routing service orchestrating multi-provider logic |
| Base API Utilities  | `BaseReasoningService` [ts:1-50]()| Core prompt/template logic and token management             |
| API Key Cache       | `SecureCache<string>` [ts:105-119]() | In-memory time-limited secure key cache                     |
| Provider Registry   | `PROVIDER_REGISTRY` [inferenceProviders.ts]() | Registered AI providers with inference implementations       |
| Local Inference     | `LlamaServerManager` [llamaServerManager.ts]() | Local llama.cpp process lifecycle and API                   |
| Enterprise Helpers  | `enterpriseAiProviders.js`()       | Enterprise-specific provider wrappers and IAM handling     |

---

## Provider Routing and Detection

### Route Determination

The system routes reasoning requests into two primary reasoning paths:

- **Agent mode:** Triggered when a configured agent name is detected in transcribed text, enabling agent commands, external tool execution, and interactive chat.
- **Cleanup mode:** Activated for standard post-transcription cleanup tasks like grammar correction and formatting when no agent invocation occurs, and cleanup is enabled.
- **Skip:** If neither applies, reasoning post-processing is skipped.

This decision is performed by `resolveReasoningRoute`, which analyzes the transcription text and user settings during finalization.

```mermaid
graph TD
  A["Received Text + Settings"]
  B["detectAgentName(text, agentName)"]
  C{"Agent Invoked?"}
  D["Route 'agent': Use agent model + system prompt"]
  E{"Cleanup Enabled?"}
  F["Route 'cleanup': Use cleanup model"]
  G["Route 'skip': No reasoning"]

  A --> B --> C
  C -- Yes --> D
  C -- No --> E
  E -- Yes --> F
  E -- No --> G
```

**Sources:** [src/helpers/audioManager.js:60-100](), [src/config/agentDetection.js:1-22]()

### Provider Categories and Dispatch Modes

The system supports a variety of reasoning providers, categorized as follows:

| Provider Type        | Examples                                 | Dispatch Mode      | Notes                                                    |
|----------------------|------------------------------------------|--------------------|----------------------------------------------------------|
| Cloud (BYOK)         | OpenAI, Anthropic, Gemini, Groq, Tinfoil| `"providers"`      | Uses user’s API keys (Bring Your Own Key)                 |
| Local Inference      | `llama.cpp` via llama-server              | `"local"`          | Runs inference on-device with GGUF models                 |
| LAN/Self-Hosted      | Custom LAN endpoints                      | `"self-hosted"`    | Uses configured local network endpoints                   |
| OpenWhispr Cloud     | OpenWhispr proprietary AI                 | `"openwhispr"`    | Default integrated cloud AI service                        |
| Enterprise Platforms | AWS Bedrock, Azure OpenAI, Google Vertex | `"enterprise"`     | Managed enterprise endpoints with IAM and key control     |

Routing is handled internally by `resolveLlmDispatchMode`, ensuring request parameters adapt to the underlying provider and network location.

**Sources:** [src/services/ReasoningService.ts:80-95](), [src/models/ModelRegistry.ts:230-237]()

---

## Secure and Cached API Key Management

To protect API keys while enabling high-frequency LLM requests, OpenWhispr employs a layered key lifecycle:

- **In-memory cache:** The `ReasoningService` holds API keys securely within a `SecureCache` instance with automatic TTL-based cleanup to avoid stale keys lingering too long.
- **Main process IPC:** On cache misses, the renderer `ReasoningService` fetches keys from the main process via asynchronous IPC calls such as `window.electronAPI.getOpenAIKey()`.
- **OS keyring persistence:** The main process persists encrypted keys securely using OS-native keyrings accessed via the `@napi-rs/keyring` library.

This architecture balances performance, security, and user convenience for API credential management.

**Sources:** [src/services/ReasoningService.ts:170-207](), [src/utils/SecureCache.ts:1-40]()

---

## Thinking Suppression and Streaming Output

### Thinking Suppression

Advanced LLMs occasionally output internal markers or "thinking" tokens (like `[thinking]` blocks) meant for internal use which are undesirable in final output. OpenWhispr implements a **thinking suppression** mechanism that adapts request parameters depending on provider/model capabilities:

- For OpenAI models, key parameters like `max_completion_tokens` are set.
- Some providers receive `reasoning_effort: "none"` flags to bypass delayed responses.
- The suppression logic also filters and strips tags from streamed text responses to keep output clean.

### Streaming Architecture

To provide responsive UI feedback, the system streams partial reasoning outputs as tokens become available. It supports multiple stream chunk types:

- `content`: Plain chat text streamed incrementally.
- `tool_calls`: Tool invocation requests embedded in the reasoning.
- `tool_result`: Outputs of tool calls, including display text and metadata.
- `done`: Signal to indicate stream completion or early termination.

This architecture enables real-time interactive agent chats and incremental cleanup feedback in the transcription overlay.

**Sources:** [src/services/ReasoningService.ts:120-165](), [src/helpers/stripThinking.js:1-18](), [src/hooks/useAudioRecording.js:30-120]()

---

## Model Registry and Configuration

The AI Reasoning System relies on a comprehensive **Model Registry** (`modelRegistryData.json`) that lists all supported models, providers, and related metadata including:

- Transcription models and providers
- Cloud AI providers and their models
- Enterprise providers with custom access policies
- Local inference providers and GGUF models

This registry is accessed via the singleton `ModelRegistry` class, which serves as the authoritative source for UI selectors, config resolution, and routing decisions.

```mermaid
graph LR
  Registry["ModelRegistry.ts"]
  DataJson["modelRegistryData.json"]
  TransProviders["transcriptionProviders"]
  CloudProviders["cloudProviders"]
  EnterpriseProviders["enterpriseProviders"]
  LocalProviders["localProviders"]

  Registry --> DataJson
  DataJson -->|defines| TransProviders
  DataJson -->|defines| CloudProviders
  DataJson -->|defines| EnterpriseProviders
  DataJson -->|defines| LocalProviders
```

**Sources:** [src/models/ModelRegistry.ts:1-240]()

---

## Agent Commands and Custom Dictionary

### Agent Name Detection and Command Routing

OpenWhispr listens for **agent name invocations** in the transcription stream, defined in user settings. When detected, it triggers specialized reasoning with agent-specific system prompts that tailor AI responses to agent commands — including tool calls, note management, and other interactive functions.

### Custom Dictionary and AutoLearn

To enhance accuracy and personalization, the reasoning system supports a **custom dictionary** containing user-specific terms and phrases. This dictionary is integrated into system prompts during reasoning to preserve terminology.

The app also features an **AutoLearn** capability that monitors user edits to transcriptions and learns correction pairs to automatically update the dictionary over time, improving recognition accuracy for personal vocabulary.

---

## Child Pages

For more in-depth coverage of AI Reasoning System internals, see:

- [ReasoningService and Provider Routing](#4.1) — Provider routing, API key handling, retries, timeouts, endpoint negotiation, and thinking suppression in streaming.
- [Local LLM Inference with llama.cpp](#4.2) — Management of `llama-server` processes, GGUF model support, Vulkan acceleration, and the OpenAI-compatible local API.
- [Model Registry and Configuration](#4.3) — Details on `modelRegistryData.json`, the singleton `ModelRegistry`, and shared constants.
- [Agent Commands and Custom Dictionary](#4.4) — Agent name detection, custom dictionary integration, dictionary echo filtering, and AutoLearn corrections.
- [Agent Overlay, Tools and Prompts](#4.5) — Agent UI overlay, tool command processing, PromptStudio configuration, and voice/text command flow.
- [Vector Search and Semantic Indexing](#4.6) — Qdrant vector database, local embeddings pipelines, ONNX worker processes, and hybrid semantic search strategies.

---

**Sources:**

- `src/services/ReasoningService.ts:1-179`  
- `src/helpers/audioManager.js:1-178`  
- `src/models/ModelRegistry.ts:1-240`  
- `src/hooks/useAudioRecording.js:30-120`  
- `src/services/ai/inferenceProviders.ts:1-57`

---

# Page: ReasoningService and Provider Routing

# ReasoningService and Provider Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/llm-canary.yml](.github/workflows/llm-canary.yml)
- [scripts/llm-canary.mjs](scripts/llm-canary.mjs)
- [scripts/stt-canary.mjs](scripts/stt-canary.mjs)
- [src/components/TestConnectionButton.tsx](src/components/TestConnectionButton.tsx)
- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/helpers/enterpriseAiProviders.js](src/helpers/enterpriseAiProviders.js)
- [src/helpers/enterpriseProviderErrors.js](src/helpers/enterpriseProviderErrors.js)
- [src/helpers/llmRequestTimeout.js](src/helpers/llmRequestTimeout.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)
- [src/services/ai/apiErrorMessage.ts](src/services/ai/apiErrorMessage.ts)
- [src/services/ai/chatRequestBody.ts](src/services/ai/chatRequestBody.ts)
- [src/services/ai/inferenceProviders/gemini.ts](src/services/ai/inferenceProviders/gemini.ts)
- [src/services/ai/inferenceProviders/openai.ts](src/services/ai/inferenceProviders/openai.ts)
- [src/services/ai/inferenceProviders/tinfoil.ts](src/services/ai/inferenceProviders/tinfoil.ts)
- [src/services/ai/modelFamilyConstraints.ts](src/services/ai/modelFamilyConstraints.ts)
- [src/services/ai/providers.ts](src/services/ai/providers.ts)
- [src/services/ai/streamingThinkFilter.ts](src/services/ai/streamingThinkFilter.ts)
- [src/services/ai/thinkingSuppression.ts](src/services/ai/thinkingSuppression.ts)
- [src/services/ai/thinkingSuppressionDialects.ts](src/services/ai/thinkingSuppressionDialects.ts)
- [src/utils/retry.ts](src/utils/retry.ts)
- [test/helpers/apiErrorMessage.test.js](test/helpers/apiErrorMessage.test.js)
- [test/helpers/apiRetryStrategy.test.js](test/helpers/apiRetryStrategy.test.js)
- [test/helpers/enterpriseAiProviders.test.js](test/helpers/enterpriseAiProviders.test.js)
- [test/helpers/llmRequestTimeout.test.js](test/helpers/llmRequestTimeout.test.js)
- [test/helpers/thinkingSuppressionDialects.test.js](test/helpers/thinkingSuppressionDialects.test.js)
- [test/services/llmRequestShapeMatrix.test.js](test/services/llmRequestShapeMatrix.test.js)
- [test/services/openaiEndpointRetry.test.js](test/services/openaiEndpointRetry.test.js)
- [test/services/reasoningServiceStreamingThink.test.js](test/services/reasoningServiceStreamingThink.test.js)
- [test/services/streamingThinkFilter.test.js](test/services/streamingThinkFilter.test.js)

</details>



## Purpose and Scope

This document details the implementation and data flow of the `ReasoningService` class in OpenWhispr, focusing on its routing of AI reasoning requests to multiple providers including OpenAI, Anthropic, Gemini, Groq, local LLM inference (such as llama.cpp), and enterprise providers (AWS Bedrock, Azure, Google Vertex). It explains how API keys are handled securely, the retry logic with timeouts, endpoint negotiation strategies, and optimizations such as thinking suppression, especially for streaming responses.

This page covers the core technical mechanisms and integration points for the reasoning service. For related concepts, see:

- Agent Commands and Custom Dictionary [4.4]
- Local LLM Inference with llama.cpp [4.2]
- Model Selection UI [6.5]

---

## System Architecture Overview

`ReasoningService` extends a `BaseReasoningService` abstract class to orchestrate reasoning requests. It acts as a centralized router for dispatching requests to registered inference providers based on the determined routing context.

Key responsibilities include:

- Managing API keys via a secure in-memory cache (`SecureCache`).
- Retrieving system prompts and custom dictionaries to contextualize requests.
- Handling request retries with backoff strategies and timeouts.
- Negotiating endpoints, especially for OpenAI-compatible providers.
- Applying "thinking suppression" flags to avoid undesired AI-side reasoning chatter.
- Supporting streaming AI responses with special handling for incremental content and tool invocations.

### ReasoningService Core Components and Relationships

```mermaid
graph TB
    BaseReasoningService["BaseReasoningService<br/>(Abstract Base)"]
    ReasoningService["ReasoningService<br/>(Main Implementation)"]
    SecureCache["SecureCache<br/>(API Key Management)"]
    PROVIDER_REGISTRY["PROVIDER_REGISTRY<br/>(InferenceProvider Handlers)"]
    ThinkingSuppression["ThinkingSuppression<br/>(Model-specific flags)"]
    processText["processText()<br/>Entry point"]
    getApiKey["getApiKey()<br/>Secure retrieval"]
    callChatCompletionsApi["callChatCompletionsApi()<br/>API call handler"]

    BaseReasoningService -->|extends| ReasoningService
    ReasoningService --> SecureCache
    ReasoningService --> PROVIDER_REGISTRY
    processText --> ThinkingSuppression
    ReasoningService --> processText
    ReasoningService --> getApiKey
    ReasoningService --> callChatCompletionsApi
```

**Sources:** [src/services/ReasoningService.ts:1-134](), [src/services/BaseReasoningService.ts:16-57](), [src/services/ai/inferenceProviders/index.ts:1-20]()

---

## Provider Detection and Routing

Routing decisions are primarily made in two places:

1. **`audioManager.js` - `resolveReasoningRoute()`**

   This helper function determines whether reasoning should be applied to a transcription and what provider/model configuration should be used. It detects agent invocation by name (`detectAgentName`) or fallback cleanup modes (cloud or local).

2. **`ReasoningService` - `processText()`**

   The reasoning service receives strongly-typed requests containing the resolved `kind` (`agent`, `cleanup`), and dispatches the request to the appropriate inference provider using the shared `PROVIDER_REGISTRY`.

### Routing Logic Summary

- If an agent is invoked ("Hey Jarvis..."), the route kind is `'agent'` and provider/model info is selected from the dictation agent settings.
- If no agent, but cleanup is enabled and active, route kind is `'cleanup'`.
- Otherwise, reasoning is skipped.

### Routing Code Flow Diagram: From Audio Manager to Reasoning Providers

```mermaid
graph TD
    AM["audioManager.js<br/>resolveReasoningRoute()"] -->|"Agent name detected"| Agent["kind: 'agent'"]
    AM -->|Fallback cleanup mode check| Cleanup["kind: 'cleanup'"]
    AM -->|No reasoning| Skip["kind: 'skip'"]

    Agent --> RS["ReasoningService.ts<br/>processText()"]
    Cleanup --> RS

    RS --> Registry["PROVIDER_REGISTRY (inferenceProviders/index.ts)"]

    Registry --> OpenAI["OpenAI Provider<br/>(openai.ts)"]
    Registry --> Anthropic["Anthropic Provider<br/>(anthropic.ts)"]
    Registry --> Gemini["Gemini Provider<br/>(gemini.ts)"]
    Registry --> Groq["Groq Provider<br/>(groq.ts)"]
    Registry --> LAN["LAN Provider<br/>(lan.ts - self-hosted)"]
    Registry --> Enterprise["Enterprise Provider Bridge<br/>(main process)"]
```

**Sources:** [src/helpers/audioManager.js:20-63](), [src/services/ReasoningService.ts:384-470](), [src/config/agentDetection.ts:1-15]()

---

## API Key Management and SecureCache

`ReasoningService` maintains a `SecureCache` instance to handle API keys securely in memory with automatic expiration. This protects keys from long-term exposure in the renderer process.

### API Key Retrieval Flow

- On first request for a provider's API key, it queries the main process via Electron IPC (e.g., `window.electronAPI.getCleanupCustomKey()`).
- Retrived keys are cached in-memory with a TTL.
- Subsequent requests use the cached key unless invalidated.
- OpenWhispr supports keys for OpenAI, Anthropic, Gemini, Groq, Tinfoil, OpenRouter, Corti, and custom providers.

| Provider  | IPC Key Retrieval                   | Backup/Fallback Source               |
|-----------|------------------------------------|------------------------------------|
| OpenAI    | `window.electronAPI.getOpenAIKey()`| Settings `cleanupCustomApiKey`       |
| Anthropic | `window.electronAPI.getAnthropicKey()`| None                               |
| Gemini    | `window.electronAPI.getGeminiKey()`  | None                               |
| Groq      | `window.electronAPI.getGroqKey()`    | None                               |
| Custom    | `window.electronAPI.getCleanupCustomKey()`| `settings.dictationAgentCustomApiKey` |

### SecureCache Usage and Cleanup

- `SecureCache.startAutoCleanup()` runs background cache pruning.
- API keys retrieved asynchronously on demand using `getApiKey()` method.
- Logs API key lengths without exposing the key values for diagnostics.

**Sources:** [src/services/ReasoningService.ts:60-134](), [src/utils/SecureCache.ts:1-50]()

---

## Endpoint Negotiation and Thinking Suppression

### OpenAI Endpoint Negotiation

OpenAI-compatible providers (including `custom`, `openrouter`, and `local`) involve endpoint URL normalization and detection logic to determine which endpoint to use:

- The code probes endpoint suffixes `/responses` or `/chat/completions`, prioritizing the chat completions endpoint unless a stored preference exists.
- It caches preferences to optimize future calls and avoid unnecessary probes.
- It also detects server type (e.g., llama.cpp detection) via calls to `/v1/models`.
- This impacts request shape and headers.

### Thinking Suppression

Certain AI models and providers support "thinking" or "reasoning" metadata that may produce verbose internal thought content. OpenWhispr applies "thinking suppression" by modifying LLM request bodies to disable this behavior for cleaner output:

- The `applyThinkingSuppression()` function adjusts request parameters based on the detected provider dialect.
- For example:

  - Ollama-dialect endpoints: `requestBody.think = false`
  - OpenAI-dialect endpoints: `requestBody.reasoning_effort = "none"`
  - Groq: Applies family-specific suppress values, handling Qwen models carefully.
  - Gemini: Uses `reasoning_effort = "minimal"` with `includeThoughts: false`.
  - OpenRouter: Uses `{ reasoning: { enabled: false } }`.

- Models flagged in the registry as supporting "thinking" or disabling it are respected.

### Endpoint and Thinking Suppression Interaction Diagram

```mermaid
graph LR
    RS["ReasoningService"]
    RequestBody["LLM Request Body"]
    BaseUrl["OpenAI-compatible Base URL"]

    RS -->|calls| detectEndpointDialect[/"detectEndpointDialect(baseUrl)"/]
    detectEndpointDialect --> Dialect["Provider Dialect"]

    RS -->|modifies| RequestBody
    RequestBody -->|applyThinkingSuppression| ThinkingSuppression["Add flags e.g. reasoning_effort, think=false"]

    Dialect --> ThinkingSuppression
```

**Sources:** [src/services/ai/openai.ts:6-126](), [src/services/ai/thinkingSuppression.ts:1-30](), [src/services/ai/thinkingSuppressionDialects.ts:10-97]()

---

## Provider Integration Matrix and Execution Context

| Provider     | Implementation File(s)                 | Runtime Location     | Notes                                           |
|--------------|--------------------------------------|---------------------|------------------------------------------------|
| OpenAI       | `src/services/ai/inferenceProviders/openai.ts` | Renderer (Electron)  | Streaming, endpoint negotiation, fallback logic |
| Anthropic    | `src/services/ai/inferenceProviders/anthropic.ts` | Renderer (Electron)  | Requires special headers for direct browser use |
| Gemini       | `src/services/ai/inferenceProviders/gemini.ts`  | Renderer (Electron)  | Supports thinking suppression, image context   |
| Groq         | `src/services/ai/inferenceProviders/groq.ts`   | Renderer (Electron)  | Family-specific reasoning effort enums          |
| Tinfoil      | `src/services/ai/inferenceProviders/tinfoil.ts`| Renderer (Electron)  | Specialized client                                |
| Custom / OpenRouter | Same as OpenAI but custom base urls| Renderer (Electron)  | Supports "reasoning" flags                       |
| Local (llama.cpp) | `src/services/localReasoningBridge.js` (native server) | Main process        | Runs local LLM server with OpenAI-compatible API|
| Enterprise (Bedrock/Azure/Vertex) | `src/helpers/enterpriseAiProviders.js` | Main process (Node.js) | Requires Node-only credentials & SDKs, bridged via IPC |

### Renderer vs Main Process Routing

OpenWhispr uses Electron's multi-process architecture:

- The renderer process (React + Vite) uses the AI SDKs and providers from the `@ai-sdk` packages when possible.

- Enterprise providers (AWS Bedrock, Azure, Vertex) require Node SDKs and credential chains unavailable in the browser, so they are handled via IPC calls routed to main process helpers.

- Local self-hosted models (e.g., lan / llama) use renderer process for direct HTTP calls or main process for native inference servers.

---

### Diagram: Runtime Execution Context for Providers

```mermaid
graph LR
    subgraph RendererProcess["Renderer Process (Browser)"]
        RS["ReasoningService.ts"]
        PC["ProviderContext"]
        SDK["getAIModel() in providers.ts"]
    end

    subgraph MainProcess["Main Process (Node.js)"]
        IPC["IPC 'process-enterprise-reasoning'"]
        ENT["getEnterpriseAIModel() (enterpriseAiProviders.js)"]
        AWS["@ai-sdk/amazon-bedrock Node SDK"]
    end

    RS --> PC
    PC --> SDK
    RS -. IPC call .-> IPC
    IPC --> ENT
    ENT --> AWS
```

**Sources:** [src/services/ReasoningService.ts:30-52](), [src/services/ai/providers.ts:1-71](), [src/helpers/enterpriseAiProviders.js:1-22]()

---

## Streaming Responses and Thinking Suppression in Streams

`ReasoningService` supports streaming AI outputs with specialized chunk types to support UI incremental rendering and tool-calling capabilities. The stream yields `AgentStreamChunk` values of these types:

- `"content"`: Partial text content from the model.
- `"tool_calls"`: Indicates tool invocation requests with ID, name, and arguments.
- `"tool_result"`: The result from an executed tool call.
- `"done"`: Marks the completion of the stream and optionally includes a finish reason.

### Streaming Features and Limitations

- The service caps "tool call" chains at a `MAX_TOOL_STEPS` (default 20) to prevent infinite loops or runaway executions.
- It uses `calculateMaxTokens` for dynamic token budgeting based on input length.
- Timeouts for LLM requests adapt to streaming vs non-streaming modes.
- A custom streaming think filter (in `ai/streamingThinkFilter`) suppresses unwanted "thinking" chatter in streams to improve UI clarity.

### Streaming and Tool Call Flow Summary

```mermaid
sequenceDiagram
    participant ReasoningService
    participant ProviderSDK
    participant UIClient

    ReasoningService->>ProviderSDK: callChatCompletionsApi with streaming flag
    ProviderSDK--)ReasoningService: stream AgentStreamChunk
    alt chunk.type == "content"
        ReasoningService->>UIClient: display partial text
    else chunk.type == "tool_calls"
        ReasoningService->>UIClient: execute tool calls
    else chunk.type == "tool_result"
        ReasoningService->>UIClient: present tool response
    else chunk.type == "done"
        ReasoningService->>UIClient: close stream, finish processing
    end
```

**Sources:** [src/services/ReasoningService.ts:1-50](), [src/config/constants.ts:90-110](), [src/services/ai/streamingThinkFilter.ts:1-50]()

---

## Summary Table: ReasoningService Key Functions and Roles

| Function / Class                  | Role / Description                                   | File:Line (approx)             |
|---------------------------------|----------------------------------------------------|-------------------------------|
| `ReasoningService` (class)       | Main service for routing, API key management, and calling inference providers | [src/services/ReasoningService.ts:100-400]() |
| `getApiKey(provider)`            | Async retrieval of provider API keys with caching  | [src/services/ReasoningService.ts:160-230]() |
| `processText()`                  | Entry point for reasoning requests, resolves provider and dispatches call | [src/services/ReasoningService.ts:350-450]() |
| `callChatCompletionsApi()`       | Low-level API call handler with retries and timeout | [src/services/ReasoningService.ts:460-530]() |
| `applyThinkingSuppression()`    | Adjusts request payload to suppress internal reasoning chatter | [src/services/ai/thinkingSuppression.ts:1-30]() |
| `detectEndpointDialect()`       | Detects custom provider dialects based on base URL | [src/services/ai/thinkingSuppressionDialects.ts:17-40]() |
| `PROVIDER_REGISTRY`              | Maps provider IDs to `InferenceProvider` handlers | [src/services/ai/inferenceProviders/index.ts:1-30]() |
| `getAIModel()`                  | Factory pattern producing AI SDK model instances for supported providers | [src/services/ai/providers.ts:25-71]() |

---

This detailed explanation covers the reasoning subsystem routing, API key management, endpoint negotiation, retries, streaming, and thinking suppression mechanism in OpenWhispr.

# End of Page

**Sources:**

- [src/services/ReasoningService.ts:1-134, 160-470]()
- [src/helpers/audioManager.js:20-63]()
- [src/services/ai/inferenceProviders/openai.ts:6-126]()
- [src/services/ai/inferenceProviders/gemini.ts:27-163]()
- [src/services/ai/thinkingSuppression.ts:1-30]()
- [src/services/ai/thinkingSuppressionDialects.ts:10-97]()
- [src/services/ai/providers.ts:1-71]()
- [src/helpers/enterpriseAiProviders.js:1-22]()
- [src/config/agentDetection.ts:1-15]()
- [src/services/ai/streamingThinkFilter.ts:1-50]()
- [src/utils/SecureCache.ts:1-50]()

---

# Page: Local LLM Inference with llama.cpp

# Local LLM Inference with llama.cpp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/llamaServer.js](src/helpers/llamaServer.js)
- [src/helpers/modelManagerBridge.js](src/helpers/modelManagerBridge.js)
- [src/helpers/regenerableNoteTitle.js](src/helpers/regenerableNoteTitle.js)
- [src/helpers/stripThinking.js](src/helpers/stripThinking.js)
- [src/services/localReasoningBridge.js](src/services/localReasoningBridge.js)
- [test/helpers/stripThinking.test.js](test/helpers/stripThinking.test.js)

</details>



This document details the local large language model (LLM) inference capabilities in OpenWhispr, which leverage the `llama.cpp` ecosystem to perform AI reasoning locally on the user's device without relying on cloud services. This is critical for privacy, latency, and offline use cases.

OpenWhispr executes inference by running the `llama-server` binary—a persistent local HTTP server exposing an OpenAI-compatible API—loaded with downloaded GGUF model files. Hardware acceleration is supported via Vulkan on Windows/Linux and Metal on macOS, with seamless CPU fallback. Model lifecycle and inference are managed through interlocking abstractions that span from process management to prompt handling.

For cloud-based providers and broader model management, refer respectively to these pages:

- [4.1 ReasoningService and Provider Routing](4.1)  
- [4.3 Model Registry and Configuration](4.3)  

---

## Architecture Overview

The local LLM inference system comprises:

- **`LlamaServerManager`**: Controls the lifecycle and communication of the `llama-server` process.
- **`ModelManager`** (in `modelManagerBridge.js`): Coordinates model file management, download states, and inference routing.
- **`LocalReasoningService`**: Interfaces with the manager to prepare prompts, invoke inference, and apply post-processing like thinking suppression.

The inference server runs locally, loads GGUF models, and exposes a REST HTTP API compatible with OpenAI’s chat completion endpoint.

### Data Flow: Natural Language to Inference Code Entities

This diagram maps from natural-language requests in the UI through all involved code components to the native process:

```mermaid
graph TB
    subgraph "Renderer Process"
        ReasoningUI["ReasoningService.jsx<br/>(Client UI)"]
        LocalReasoningCall["processLocalReasoning()<br/>(IPC Invoke)"]
    end
    
    subgraph "Main Process IPC"
        IPCHandler["ipcHandlers.js<br/>'process-local-reasoning'"]
        LocalReasoningBridge["localReasoningBridge.js<br/>LocalReasoningService"]
    end
    
    subgraph "Server Management"
        ModelManagerBridge["modelManagerBridge.js<br/>ModelManager.runInference()"]
        LlamaServerMgr["llamaServer.js<br/>LlamaServerManager"]
    end
    
    subgraph "Native Process Space"
        LlamaBinary["llama-server binary<br/>(vulkan/cpu/metal)"]
        GGUFModel["GGUF Model File<br/>~/.cache/openwhispr/models/"]
    end
    
    ReasoningUI -->|text/config| LocalReasoningCall
    LocalReasoningCall -->|IPC| IPCHandler
    IPCHandler -->|calls| LocalReasoningBridge
    LocalReasoningBridge -->|calls| ModelManagerBridge
    ModelManagerBridge -->|manages| LlamaServerMgr
    
    LlamaServerMgr -->|spawn| LlamaBinary
    LlamaBinary -->|loads| GGUFModel
    
    LlamaServerMgr -->|HTTP POST /v1/chat/completions| LlamaBinary
```

**Sources:** [src/helpers/llamaServer.js:22-34](), [src/services/localReasoningBridge.js:4-17](), [src/helpers/modelManagerBridge.js:37-50]()

---

## LlamaServerManager Class

`LlamaServerManager` (defined `src/helpers/llamaServer.js`) is the core class responsible for managing the lifecycle of the `llama-server` process, including:

- Locating the appropriate server binary for the platform and architecture.
- Selecting acceleration backend (Vulkan, Metal, CPU).
- Finding and binding to an available local TCP port.
- Starting, monitoring, and stopping the server process.
- Performing health checks and automatic idle shutdown.
- Forwarding inference requests via HTTP.

### Binary Resolution and Acceleration Support

- On **macOS**, the Metal-enabled binary `llama-server-darwin-{arch}` is used, with flags specifying GPU layers.
- On **Windows/Linux**, Vulkan acceleration is preferred where available (`llama-server-vulkan.exe`), otherwise CPU-only binary variants `llama-server-{arch}-cpu` or fallback `llama-server` are selected.
- Binaries are resolved by searching known locations including Electron’s `resources/bin` and user data directories for Vulkan sidecars installed by `LlamaVulkanManager`.

| Platform       | Binary Pattern                     | Acceleration       | Resolution Details                                                  |
|----------------|----------------------------------|--------------------|--------------------------------------------------------------------|
| macOS          | `llama-server-darwin-{arch}`     | Metal              | From `process.resourcesPath` or fallback; always bundled pin.      |
| Windows/Linux  | `llama-server-vulkan.exe`         | Vulkan (preferred)  | Lookup in userData bin subdir installed by Vulkan manager.         |
| Windows/Linux  | `llama-server-{arch}-cpu(.exe)?` | CPU fallback       | Checked if Vulkan binary unavailable or startup fails.             |

This logic supports automatic fallback across CPUs and GPUs to maximize user hardware utilization while ensuring reliability.

**Sources:** [src/helpers/llamaServer.js:43-107](), [src/helpers/llamaServer.js:142-180]()

### Server Startup and Lifecycle

The **start** sequence is as follows:

1. Find an available TCP port in the configured range (8221–8240).
2. Spawn the selected `llama-server` binary with the model path, host, port, thread count, and context size.
3. For macOS Metal binary, include GPU layer parameters; for Vulkan CPU fallback, omit GPU flags as needed.
4. Poll the server’s `/health` endpoint regularly until it responds — this confirms readiness.
5. Start periodic health checks every 5 seconds to discover process issues.
6. Maintain an idle timer (5 minutes) which triggers automatic shutdown of the server to save resources.
7. If health checks fail consecutively 3 times, kill and cleanup the server process.

```mermaid
graph TD
    Start["start(modelPath)"] --> FindPort["findAvailablePort()<br/>(8221-8240)"]
    FindPort --> Spawn["spawn(binary, args)"]
    Spawn --> HealthPoll["_waitForReady()<br/>(poll /health every 500ms)"]
    HealthPoll --> Ready["ready = true"]
    Ready --> IdleTimer["Start Idle Timer (5 mins)"]
    IdleTimer -->|timeout| Stop["stop()"]
    Ready --> HealthCheck["HealthCheckInterval<br>(every 5s)"]
    HealthCheck -->|3 failures| Stop
```

This design ensures the server runs persistently as long as needed but does not waste system resources when idle.

**Sources:** [src/helpers/llamaServer.js:12-23](), [src/helpers/llamaServer.js:121-194](), [src/helpers/llamaServer.js:240-271]()

### Environment Variable Injection

To ensure native libraries load correctly across platforms:

- On macOS, `DYLD_LIBRARY_PATH` is set to the bundled `lib` directory.
- On Linux, `LD_LIBRARY_PATH` is similarly set.
- On Windows, the binary directory is appended to the `PATH`.

This configuration is built dynamically per-spawn to isolate environment pollution.

**Sources:** [src/helpers/llamaServer.js:192-222]()

---

## Model Management via modelManagerBridge

The `ModelManager` class in `src/helpers/modelManagerBridge.js` controls models' lifecycle for inference:

- Downloading and verifying GGUF models.
- Providing paths to downloaded models.
- Coordinating server startup with the correct model.
- Running inference requests by forwarding calls to the `LlamaServerManager`.

### Key Implementation Highlights

- **Initialization:** Deferred until `app.whenReady()` to safely get Electron user data directories.
- **Model Validation:** Ensures files exist and meet a 1MB minimum size threshold to prevent corrupted models.
- **Download Tracking:** Maintains download progress and active downloads maps that allow UI feedback and cancellation.
- **Server Startup Options:** Configures default `threads`, `contextSize`, and GPU layers based on model metadata, capped to sensible limits to conserve RAM.
- **Inference Entry (`runInference`):** Ensures the proper model is started in the process, handles failover to CPU binary if Vulkan startup fails, and issues HTTP API calls for inference.

```mermaid
graph TD
    ModelManager["ModelManager"]
    LlamaServerMgr["LlamaServerManager"]
    ModelFiles["GGUF model files<br/>~/.cache/openwhispr/models/"]
    
    ModelManager -->|calls| LlamaServerMgr
    ModelManager -->|validates| ModelFiles
    LlamaServerMgr -->|spawns| "llama-server binary"
    LlamaServerMgr -->|HTTP requests| "llama-server executable"
```

Example option defaults set in the manager:

```javascript
serverOptions(modelInfo) {
  return {
    contextSize: Math.min(16384, modelInfo.model.contextLength || 16384),
    threads: 4,
    gpuLayers: 99
  };
}
```

**Sources:** [src/helpers/modelManagerBridge.js:42-215]()

---

## Inference Execution and LocalReasoningService

`LocalReasoningService` (`src/services/localReasoningBridge.js`) serves as the interface from higher-level reasoning features into the local model inference backend.

### Text Processing and Configuration

- Guards against concurrent processing (only one request at a time).
- Constructs inference config defaults (temperature, top-k, top-p, repeat penalty).
- Calculates target max tokens based on input text size.
- Supports stripping ``) via `stripThinkingTags()` utility.
- Logs detailed timing and error information for diagnostics.

```mermaid
sequenceDiagram
    participant ReasoningService as LocalReasoningService
    participant ModelManager as modelManagerBridge.ModelManager
    participant LlamaServer as LlamaServerManager
    
    ReasoningService->>ModelManager: runInference(modelId, prompt, config)
    ModelManager->>LlamaServer: ensure server running for model, send inference HTTP POST
    LlamaServer->>LlamaServer: process prompt via native llama-server API
    LlamaServer-->>ModelManager: return inference result text
    ModelManager-->>ReasoningService: inference result
    ReasoningService->>ReasoningService: strip ` from inference output |
| `isPortAvailable`    | `src/utils/serverUtils.js`       | utility to find open TCP ports for server binding |

---

This system design ensures that OpenWhispr can offer powerful, private, and performant LLM-powered reasoning on a user's local machine, utilizing native-efficient builds of the llama.cpp stack, leveraging modern GPU APIs, and adapting to available hardware resources dynamically.

**Sources:**  
[src/helpers/llamaServer.js:1-194](),  
[src/helpers/modelManagerBridge.js:1-215](),  
[src/services/localReasoningBridge.js:1-89](),  
[src/helpers/stripThinking.js:1-18]()

---

# Page: Model Registry and Configuration

# Model Registry and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/OpenAICompatiblePanel.tsx](src/components/OpenAICompatiblePanel.tsx)
- [src/config/constants.ts](src/config/constants.ts)
- [src/models/modelRegistryData.json](src/models/modelRegistryData.json)
- [test/helpers/apiBaseUrl.test.js](test/helpers/apiBaseUrl.test.js)
- [test/helpers/azureTranscriptionUrl.test.js](test/helpers/azureTranscriptionUrl.test.js)
- [test/helpers/modelListBaseCandidates.test.js](test/helpers/modelListBaseCandidates.test.js)

</details>



The Model Registry in OpenWhispr is a centralized, static configuration system that declares all available transcription and reasoning AI models across various providers and runtimes. It acts as the canonical source of truth for model metadata, download URLs, supported languages, and provider capabilities. This registry underpins the model selection, download, and runtime management workflows, serving both local inference with whisper.cpp and sherpa-onnx models and cloud-based AI reasoning providers.

---

## Overview

OpenWhispr's model management comprises two main layers:

- **Static Registry Data**: Defined in the JSON file `modelRegistryData.json`, this file lists all models for transcription and reasoning, including model metadata such as size, supported languages, download locations, runtime types, and descriptive keys for UI localization. It includes local models (Whisper and Parakeet), diarization models, and cloud/service reasoning model definitions.  
  [src/models/modelRegistryData.json:1-204]()

- **Runtime Access Layer**: The TypeScript module `ModelRegistry.ts` provides a singleton class to expose this static data with type safety and helpers to lookup models by provider, list supported models, and resolve model capabilities needed by different runtime components. This layer supports caching and registration of external providers as well.  
  [src/models/ModelRegistry.ts:1-140]()

### Purpose

The registry ensures that all components—transcription pipelines, reasoning services, UI model pickers, and model download managers—work with a consistent, structured source. It also links model metadata to provider routing logic and shared constants like API endpoints and token limits.

---

## Structure of `modelRegistryData.json`

The JSON registry organizes models into distinct top-level categories:

- `whisperModels` — local OpenAI Whisper models with ggml binary URLs.
- `parakeetModels` — NVIDIA Sherpa-ONNX-based local ASR models for various languages.
- `diarizationModels` — models for speaker diarization and voice fingerprinting.
- `cloudProviders` — reasoning AI providers with base API URLs and supported model lists.
- `transcriptionProviders` — cloud STT providers and online runtimes for transcription.

```mermaid
graph TB
    MR["modelRegistryData.json (Static Registry)"]

    MR --> Whisper["whisperModels"]
    MR --> Parakeet["parakeetModels"]
    MR --> Diarization["diarizationModels"]
    MR --> CloudProviders["cloudProviders"]
    MR --> TranscriptionProviders["transcriptionProviders"]

    Whisper -.-> WM(["Model Metadata (name, fileName, downloadUrl, sizeMb, descriptionKey)"])
    Parakeet -.-> PM(["Model Metadata (name, supportedLanguages, downloadUrl, extractDir)"])
    Diarization -.-> DM(["Model Metadata (name, downloadUrl, descriptionKey)"])
    CloudProviders -.-> CP(["Provider Metadata (id, name, baseUrl, models, capabilities)"])
    TranscriptionProviders -.-> TP(["Provider Metadata (id, name, baseUrl, apiKeyRequired)"])
```
**Diagram: Organization of modelRegistryData.json**

This layout centralizes all static model info to enable easy consumption by various app subsystems, ensuring consistency in UI dropdowns, model downloads, and runtime logic.

**Sources:** [src/models/modelRegistryData.json:1-204](), [src/models/ModelRegistry.ts:100-130]()

---

## Transcription Model Categories

### Whisper Models (OpenAI Whisper Local)

Whisper models are ggml binaries used locally for offline transcription. Each model has metadata with name, byte size, download URL, and an optional recommended flag. They range from small fastest models to large accurate models.

| Model ID | Name   | Size     | File Name          | Recommended |
| -------- | ------ | -------- | ------------------ | ----------- |
| `tiny`   | Tiny   | 75MB     | `ggml-tiny.bin`    | No          |
| `base`   | Base   | 142MB    | `ggml-base.bin`    | Yes         |
| `small`  | Small  | 466MB    | `ggml-small.bin`   | No          |
| `medium` | Medium | 1.5GB    | `ggml-medium.bin`  | No          |
| `large`  | Large  | 3GB      | `ggml-large.bin`   | No          |
| `turbo`  | Turbo  | 1.6GB    | `ggml-large-v3-turbo.bin` | No |

These models are referenced during local transcription setup for the `WhisperManager` and download progress UI.  
[src/models/modelRegistryData.json:141-196]()

---

### Parakeet Models (NVIDIA Sherpa-ONNX)

Parakeet models utilize Sherpa-ONNX runtime for fast multilingual or language-specific ASR with different sizes and runtime modes.

- **Attributes**: name, multilingual support, supported language codes, download URL, and model extract directory.
- Support for multilingual auto language detection or single language optimized models.
- Some models have `runtime: "online"` indicating streaming/online transcription capability.

Examples:

| Model ID                        | Name                      | Size   | Languages Supported               |
| -------------------------------| ------------------------- | ------ | --------------------------------|
| `parakeet-tdt-0.6b-v3`         | Parakeet TDT 0.6B         | 680MB  | bg, hr, cs, da, nl, en, …       |
| `parakeet-unified-en-0.6b`     | Parakeet Unified EN 0.6B  | 631MB  | English only                    |
| `nemotron-speech-streaming-en-0.6b` | Nemotron Streaming EN     | 632MB  | English only                    |

[src/models/modelRegistryData.json:2-90]()

---

### Diarization Models

Models that support speaker diarization and embedding for meeting transcripts to identify speaker boundaries and voice fingerprints.

| Model ID                         | Name                        | File Size | Purpose                          |
| --------------------------------| --------------------------- | --------- | -------------------------------|
| `sherpa-onnx-pyannote-segmentation-3-0` | Pyannote Segmentation 3.0    | 6.6MB     | Speech boundary detection       |
| `3dspeaker-campplus-en`          | CAM++ Speaker Embedding (EN) | 28.2MB    | Speaker voice fingerprinting    |

[src/models/modelRegistryData.json:120-138]()

---

## Reasoning Models and Cloud Providers

Cloud reasoning providers are listed with their base API URLs and supported model identifiers. The registry lists providers such as OpenAI, Anthropic, Gemini, Groq, Mistral, and local models (llama.cpp).

- Models include vast LLMs (e.g., `gpt-4o`, `mistral-large-latest`, `llama-3.1-70b`).
- Capabilities include support flags like `supportsThinking`, meaning the model supports in-stream "thinking" or intermediate reasoning states.
- Providers include metadata like `apiVersion`, endpoint URLs, and model lists.

The ReasoningService consumes this registry to route requests dynamically.

```mermaid
graph TD
    RS["ReasoningService.ts"]
    MR["ModelRegistry.ts"]
    MR_data["modelRegistryData.json"]
    CP["Cloud Providers & Models in Registry"]

    RS -->|getCloudModel()| MR
    MR --> MR_data
    MR_data --> CP

    subgraph "Reasoning Cloud Providers"
        OpenAI["OpenAI (gpt-4o, gpt-4o-mini, etc.)"]
        Groq["Groq (llama-3.1-70b)"]
        Mistral["Mistral (mistral-large-latest)"]
    end

    CP --> OpenAI
    CP --> Groq
    CP --> Mistral
```

**Diagram: Reasoning Service Integration with Model Registry**

**Sources:** [src/services/ReasoningService.ts:1-20](), [src/models/modelRegistryData.json:135-204](), [src/models/ModelRegistry.ts:104-130]()

---

## Configuration and Constants for Provider Endpoints

Shared constants in `src/config/constants.ts` define API base URLs for providers and helpers for base URL normalization.

- Functions like `normalizeBaseUrl()` ensure user input or environment variables are canonicalized by removing endpoint suffixes like `/v1/chat/completions`.
- `buildApiUrl()` combines base and path cleanly respecting query parameters and fragments.
- Providers have default base URLs that may be overridden by environment variables.
- Constants also specify token limits, cache sizes, retry configurations, and API endpoints, supporting runtime validation and request shaping.

Example:

```typescript
export const API_ENDPOINTS = {
  OPENAI_BASE: "https://api.openai.com/v1",
  OPENAI: "https://api.openai.com/v1/responses",
  OPENAI_MODELS: "https://api.openai.com/v1/models",
  ANTHROPIC: "https://api.anthropic.com/v1/messages",
  GEMINI: "https://generativelanguage.googleapis.com/v1beta",
  GROQ_BASE: "https://api.groq.com/openai/v1",
  TRANSCRIPTION_BASE: "...",
  // ...
} as const;
```

**Sources:** [src/config/constants.ts:4-173]()

---

## Data Flow: Model Registry in the Transcription and Reasoning Pipelines

The static `modelRegistryData.json` is loaded and wrapped by the singleton `ModelRegistry` class, which is then used in both transcription and reasoning systems.

```mermaid
graph LR
    ModelRegistryData["modelRegistryData.json (static data)"] --> ModelRegistryTS["ModelRegistry.ts Singleton"]

    subgraph Renderer Process
        ModelRegistryTS --> AudioManager["AudioManager.js"]
        AudioManager --> useAudioRecording["useAudioRecording.js hook"]
        useAudioRecording --> UI["React Components (e.g. ControlPanel)"]
    end

    subgraph Main Process
        AudioManager -- IPC --> TranscriptionController["Transcription Controller"]
        TranscriptionController --> LocalTranscription["Local Transcription (WhisperManager, ParakeetManager)"]
        TranscriptionController --> CloudTranscription["Cloud STT Providers"]
    end
```

- The renderer's UI and hooks use the `ModelRegistry` for populating model pickers and validating available options.
- The `AudioManager` chooses local or cloud providers based on registry info.
- The model selection and download managers rely on metadata (like `downloadUrl` and `sizeMb`) from the registry for operational logic.

**Sources:** [src/hooks/useAudioRecording.js:31-37](), [src/helpers/audioManager.js:150-180](), [src/models/ModelRegistry.ts:130-180]()

---

## Key Classes and Functions in `ModelRegistry.ts`

- **ModelRegistry Class**: Provides a singleton instance wrapping the loaded `modelRegistryData.json`.
  - Methods to get models by category (`getLocalWhisperModels()`, `getParakeetModels()`, etc.)
  - Methods to lookup cloud reasoning providers and their models.
  - Exposes provider prefixes and capabilities for routing logic.

- **getModelListBaseCandidates(base: string): string[]**: Computes alternate API base URLs for OpenAI-compatible endpoints to support fallback and provider quirks in model listings.

- **normalizeBaseUrl(base: string): string**: Helper to sanitize user input endpoint URLs before use in API requests.

---

## Adding or Updating Models

To integrate a new model into OpenWhispr:

1. **Edit `modelRegistryData.json`**:
   - Add the new model under the appropriate key (e.g., `whisperModels`, `parakeetModels`, or `cloudProviders`).
   - Provide essential metadata such as name, fileName (for local), downloadUrl, sizeMb, supported languages, and description keys for translations.

2. **Update `ModelRegistry.ts` Types**:
   - If a new provider or category is added, update the TypeScript interfaces and access methods accordingly.

3. **Reflect Changes in UI and Services**:
   - The model pickers will automatically reflect new entries if properly registered.
   - Download and runtime components will use the metadata for managing model lifecycle.

This modular approach ensures consistent multi-provider support and simplifies future expansions.

**Sources:** [src/models/modelRegistryData.json:1-204](), [src/models/ModelRegistry.ts:1-140]()

---

# Summary

The Model Registry system in OpenWhispr consolidates all AI model information for transcription and reasoning into a single static JSON configuration file backed by a strong TypeScript singleton. This design enables coherence across local and cloud transcription models, diarization models, and reasoning AI providers, facilitating seamless runtime routing, download management, and UI selection.

---

**Sources:**

- [src/models/modelRegistryData.json:1-204]()
- [src/models/ModelRegistry.ts:1-140]()
- [src/services/ReasoningService.ts:1-20]()
- [src/helpers/audioManager.js:150-180]()
- [src/hooks/useAudioRecording.js:31-37]()
- [src/config/constants.ts:4-173]()

---

# Page: Agent Commands and Custom Dictionary

# Agent Commands and Custom Dictionary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/DictionaryView.tsx](src/components/DictionaryView.tsx)
- [src/config/agentDetection.ts](src/config/agentDetection.ts)
- [src/helpers/agentNameDictionary.js](src/helpers/agentNameDictionary.js)
- [src/helpers/dictationAgentInference.js](src/helpers/dictationAgentInference.js)
- [src/helpers/dictationRouting.js](src/helpers/dictationRouting.js)
- [src/utils/agentName.ts](src/utils/agentName.ts)
- [src/utils/dictionaryEchoFilter.js](src/utils/dictionaryEchoFilter.js)
- [test/helpers/agentDetection.test.js](test/helpers/agentDetection.test.js)
- [test/helpers/agentNameDictionary.test.js](test/helpers/agentNameDictionary.test.js)
- [test/helpers/audioManagerCloudFallbackPolicy.test.js](test/helpers/audioManagerCloudFallbackPolicy.test.js)
- [test/helpers/audioManagerDictionaryPromptRecovery.test.js](test/helpers/audioManagerDictionaryPromptRecovery.test.js)
- [test/helpers/dictationAgentInference.test.js](test/helpers/dictationAgentInference.test.js)
- [test/helpers/dictationRouting.test.js](test/helpers/dictationRouting.test.js)
- [test/helpers/dictionaryDatabase.test.js](test/helpers/dictionaryDatabase.test.js)
- [test/helpers/dictionaryEchoFilter.test.js](test/helpers/dictionaryEchoFilter.test.js)
- [test/helpers/dictionaryEchoRecovery.test.js](test/helpers/dictionaryEchoRecovery.test.js)
- [test/services/reasoningServiceEnforcement.test.js](test/services/reasoningServiceEnforcement.test.js)

</details>



This page explains the design and implementation details of OpenWhispr's agent command detection, custom dictionary support, dictionary echo filtering, AutoLearn corrections, and the flow of processed text back to the clipboard. These features improve transcription accuracy, enable natural language control via a named assistant (agent), and ensure relevant text updates get correctly handled in the application.

---

## Overview

OpenWhispr enhances user transcription and AI interaction through these integrated features:

- **Agent Commands**: Detects mentions of the named agent in transcribed text to invoke AI reasoning and command execution.
- **Custom Dictionary**: Supports user-provided domain-specific terminology to bias transcription models for better accuracy, especially for technical or proper nouns.
- **Dictionary Echo Filtering**: Detects and filters out transcription artifacts where the model repeats dictionary terms unnecessarily.
- **AutoLearn**: Automatically learns corrections made by the user to transcriptions and adds new terms to the custom dictionary.
- **Processed Text Flow**: Routes processed transcripts from the transcription system through AI reasoning agents and finally pastes the result into the active app's clipboard.

---

## Agent Name System

OpenWhispr allows users to specify an **agent name** which is the keyword used in speech to address the intelligent assistant. This agent name is stored persistently and synchronized with the custom dictionary to ensure it is recognized correctly across transcription providers.

### Implementation Details

- The agent name is persisted in `localStorage` under the key `"agentName"`, defaulting to `"OpenWhispr"` if unset.
- When the agent name changes, the system calculates dictionary changes (add new name, remove old name) and applies these deltas to the custom dictionary, preventing full dictionary rewrites that might induce data races or stale states.
- The dictionary delta computation and synchronization are handled by the helper function `agentNameDictionaryChanges(dictionary, newName, oldName)` [src/helpers/agentNameDictionary.js:1-31]().
- The `setAgentName(name)` function updates localStorage and triggers dictionary syncing via the settings store [src/utils/agentName.ts:12-27]().
- The React hook `useAgentName()` exposes `agentName` state and setter for UI components [src/utils/agentName.ts:35-44]().

### UI and Data Flow

- The **Dictation Agent Settings** UI lets users enable the voice agent and set its name.
- Upon agent name update, the dictionary delta is computed and applied via `updateCustomDictionary({ add, remove })` in the settings store.
- This ensures the agent name is always present in the dictionary for prompt priming and transcription biasing.

```mermaid
flowchart TD
    U[User Input: Set Agent Name] --> S[useAgentName.setAgentName()]
    S --> L[localStorage: store "agentName"]
    S --> D[agentNameDictionaryChanges()]
    D -->|add, remove| C[updateCustomDictionary()]
    C --> DS[Settings Store: customDictionary updated]
```

**Sources:**  
[src/utils/agentName.ts:1-44](), [src/helpers/agentNameDictionary.js:1-31](), [src/components/settings/DictationAgentSettings.tsx:14-155]()

---

## Custom Dictionary and AutoLearn

### Custom Dictionary Support

The custom dictionary stores user-defined terms and phrases to bias transcription input, improving recognition quality for domain-specific vocabulary.

- Managed in the settings state as `customDictionary` (array of strings).
- Terms are inserted/deleted via deltas to avoid wholesale replacements.
- The dictionary is serialized in localStorage and synced to the SQLite database in the main process.
- This syncing occurs via IPC calls where the renderer sends updated dictionaries to the main process for persistent storage.
- The dictionary terms form a "prompt" used to bias transcription models at inference time.

```mermaid
flowchart LR
    Renderer[Renderer Process]
    Main[Main Process]
    DB[SQLite dictionary table]

    Renderer -->|ipcRenderer.invoke('setDictionary', terms)| Main
    Main -->|DatabaseManager.setDictionary(terms)| DB
    Main -->|ipcMain.emit('dictionary-updated')| Renderer
```

### Dictionary Echo Filtering

Transcription models (notably Whisper) occasionally repeat dictionary terms verbatim in output, creating "echo" artifacts.

- The module `dictionaryEchoFilter.js` analyzes transcripts vs the dictionary prompt to detect such echoes.
- It normalizes text, identifies loops of repeated words or long consecutive runs of dictionary terms matching prompt order.
- The function `matchesDictionaryPrompt(text, dictionaryPrompt)` returns true if the transcription is likely a dictionary echo and should be suppressed or filtered.
- Echo detection guards prevent mistaking prompt repetition artifacts as valid transcriptions.
- This filtering ensures users don’t see noisy repeated dictionary lists in their transcribed text.

### AutoLearn - Learning From User Corrections

OpenWhispr's AutoLearn feature monitors user edits of transcriptions, automatically capturing corrected words.

- User changes in transcription history initiate a debounced processing of the edits.
- When a word is added or corrected, it is automatically added to the custom dictionary, augmenting the model's vocabulary for future transcription requests.
- This dynamic dictionary refinement reduces errors in recurring terminology.
- IPC handlers receive user transcription updates and coordinate the dictionary update and trigger "corrections-learned" notifications to the UI.

### Data Flow for AutoLearn

```mermaid
flowchart TD
    User_Edit[User edits transcription text]
    IPC_Call["ipcRenderer.invoke('updateTranscriptionText')"]
    AutoLearn[AutoLearn processing]
    DictUpdate[updateCustomDictionary({ add: [newwords] })]
    IPC_Notify["ipcRenderer.emit('corrections-learned')"]

    User_Edit --> IPC_Call
    IPC_Call --> AutoLearn
    AutoLearn --> DictUpdate
    DictUpdate --> IPC_Notify
```

**Sources:**  
[src/stores/settingsStore.ts:142-143](), [src/helpers/ipcHandlers.js:50-67](), [src/utils/dictionaryEchoFilter.js:1-150]()

---

## Agent Command Processing Pipeline

Once a transcription is completed, the system determines whether the text addresses the configured agent and invokes AI reasoning for command execution or semantic assistance.

### Agent Name Detection

- The agent is addressed when the transcribed text contains the agent's name, recognized with case-insensitive comparison and punctuation normalization.
- This detection impacts routing: if addressed, the text is sent to the agent reasoning system for processing; otherwise, it may be processed with cleanup or skipped.
- Agent reachability (whether the dictation agent is enabled, available, and properly configured) is resolved by `resolveDictationAgentReachability()` in the routing helpers [src/helpers/dictationRouting.js:13-29]().

### Processed Text Flow

```mermaid
flowchart TB
    subgraph Natural_Language_Space
        AudioInput["Audio Input"]
        RawTranscript["Raw Transcription (includes agent name)"]
    end

    subgraph Code_Entity_Space
        RawTranscript --> IPC_Handler["ipcHandlers.js: handleTranscriptionResult"]
        IPC_Handler --> ReasoningSvc["ReasoningService.processText()"]
        ReasoningSvc --> AgentNameCheck{"isAgentAddressed(text)?"}
        AgentNameCheck -- Yes --> PromptStudio["PromptStudio: dictationAgent prompt generation"]
        PromptStudio --> ReasoningProvider["ReasoningProvider.generate()"]
        ReasoningProvider --> ProcessedText["Processed / Command Text"]
        ProcessedText --> IPCRendererInvoke["ipcRenderer.invoke('paste-text')"]
        IPCRendererInvoke --> ClipboardMgr["ClipboardManager.pasteText()"]
    end

    subgraph Output_Space
        ClipboardMgr --> ActiveApp["Active Application Window receives pasted text"]
    end
```

- The initial raw transcription is sent via IPC to the main process handler.
- The handler routes it to the reasoning service.
- If the agent is addressed, the transcription is modified using the agent's prompt and an AI provider is queried.
- The AI-generated final output is sent back through IPC to the renderer clipboard manager for pasting.
- Thus, the user's spoken command is seamlessly turned into contextual text inserted into their workflow.

### Key Functions

| Function/Method                          | Role                                              | File (Line Range)               |
|----------------------------------------|--------------------------------------------------|--------------------------------|
| `isAgentAddressed(text)`                | Checks if transcript contains agent name         | `src/config/agentDetection.ts` |
| `resolveDictationAgentReachability()`  | Determines if dictation agent is enabled/reachable| `src/helpers/dictationRouting.js:13-29` |
| `resolveDictationAgentInference()`      | Provides agent inference config                    | `src/helpers/dictationAgentInference.js:20-72` |
| `ReasoningService.processText()`        | Processes transcription with AI reasoning          | `src/services/reasoningService.js` |
| IPC handlers `handleTranscriptionResult`| Entry point for transcription results in main process| `src/helpers/ipcHandlers.js` |
| `electronAPI.pasteText()`               | Pastes final processed text to active app         | `src/preload.js:26`            |

**Sources:**  
[src/helpers/ipcHandlers.js:154-210](), [src/helpers/dictationRouting.js:13-29](), [src/helpers/dictationAgentInference.js:20-72](), [src/utils/agentName.ts:1-44]()

---

## Summary Table: Key Code Entities to Features

| Feature                     | Code Entities / Functions                         | Description                                                       |
|-----------------------------|--------------------------------------------------|-------------------------------------------------------------------|
| Agent Name Storage           | `getAgentName()`, `setAgentName()`               | LocalStorage persistence and dictionary sync                      |
| Dictionary Delta Calculation | `agentNameDictionaryChanges()`                    | Computes added/removed entries for syncing agent name changes     |
| Dictionary Dictionary Echo   | `matchesDictionaryPrompt()`, `analyzeDictionaryPromptFragment()` | Echo filtering of dictionary term repetitions                    |
| Agent Reachability           | `resolveDictationAgentReachability()`            | Determines which transcription modes support the voice agent     |
| Agent Inference Settings     | `resolveDictationAgentInference()`                | Computes the runtime AI model/provider config for the agent scope|
| Transcription IPC Handlers   | `handleTranscriptionResult()`                      | Routes raw and processed text for reasoning and further processing|
| AutoLearn Processing         | Debounced hook and IPC handler listening on user transcription edits | Learns corrections and updates dictionary automatically           |
| Clipboard Paste              | `electronAPI.pasteText()`                          | Pastes final text output to the active window                     |

---

## Conclusion

OpenWhispr integrates a named agent command system with a custom dictionary and intelligent echo filtering. This enables more accurate transcription tailored to user vocabulary and natural commands for AI assistance. AutoLearn further refines vocabulary over time by capturing user corrections. The processed and refined text flows transparently back to the user's workspace via the clipboard.

---

**Sources:**

- [src/utils/agentName.ts:1-44]()  
- [src/helpers/agentNameDictionary.js:1-31]()  
- [src/components/settings/DictationAgentSettings.tsx:14-155]()  
- [src/stores/settingsStore.ts:142-143]()  
- [src/helpers/ipcHandlers.js:50-67]()  
- [src/utils/dictionaryEchoFilter.js:1-150]()  
- [src/helpers/dictationRouting.js:13-29]()  
- [src/helpers/dictationAgentInference.js:20-72]()  
- [src/helpers/ipcHandlers.js:154-210]()  
- [src/preload.js:26-26]()

---

# Page: Agent Overlay, Tools and Prompts

# Agent Overlay, Tools and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/dictation/PillWaveform.tsx](src/components/dictation/PillWaveform.tsx)
- [src/components/dictation/VoicePill.tsx](src/components/dictation/VoicePill.tsx)
- [src/components/dictation/waveformMath.ts](src/components/dictation/waveformMath.ts)
- [src/components/ui/PromptStudio.tsx](src/components/ui/PromptStudio.tsx)
- [src/config/prompts.ts](src/config/prompts.ts)
- [src/helpers/voicePillPresentation.js](src/helpers/voicePillPresentation.js)
- [src/services/tools/createNoteTool.ts](src/services/tools/createNoteTool.ts)
- [src/services/tools/index.ts](src/services/tools/index.ts)
- [src/services/tools/listFoldersTool.ts](src/services/tools/listFoldersTool.ts)
- [src/services/tools/searchNotesTool.ts](src/services/tools/searchNotesTool.ts)
- [src/services/tools/updateNoteTool.ts](src/services/tools/updateNoteTool.ts)
- [src/services/tools/utils.ts](src/services/tools/utils.ts)
- [test/helpers/voicePillPresentation.test.js](test/helpers/voicePillPresentation.test.js)
- [test/services/toolUtils.test.js](test/services/toolUtils.test.js)

</details>



This page documents the implementation details of the agent overlay (the dictation pill and assistant panel), the tool registry that allows AI agents to perform local actions such as searching or updating notes, and the customizable prompt system including the interactive PromptStudio. It covers how voice and text commands are processed through these mechanisms to enhance user interaction with AI reasoning and notes management.

---

## Agent Overlay and Dictation Pill

The Agent Overlay offers a persistent and interactive Electron window dedicated to AI-driven voice and text interaction. It is tightly integrated with transcription and reasoning services to provide real-time dictation, command processing, and chat-based AI conversations.

### Overlay Implementation and Window Management

- The overlay is constructed as a separate Electron window (`AgentOverlay.tsx`) managed through the `WindowManager`. It exists independently of the main application windows to allow always-on-top behavior and resizing.
- The overlay maintains its own `AudioManager` instance, specifically configured with context `"agent"` and skipping reasoning on raw transcriptions to route transcripts directly to the chat input instead of the main dictation pipeline.
- IPC events synchronize the recording state of the overlay with system hotkeys (`onAgentToggleRecording`), and resizing gestures are relayed via `setAgentWindowBounds` to the main process for persisting window state.
- The overlay components include:
  - `AgentTitleBar` for window controls and conversation management.
  - `AgentChat` which renders message history and streaming chat responses.
  - `AgentInput`, a chat input supporting combined voice and text entry with partial intermediate transcriptions.

### Voice Pill and Waveform

- The dictation pill (`VoicePill.tsx`) is a floating or panel-based control showing voice recording state (idle, recording, processing, thinking).
- It includes a dynamic waveform (`PillWaveform.tsx`) that visually indicates audio input levels via 11 bars that scroll and animate with low latency based on RMS input measurement.
- State transitions for the pill’s animation and interaction (collapsing to logo, hover effects) are controlled using `voicePillPresentation.js` constants and helper functions.
- The voice pill supports:
  - Showing a "thinking" glow when processing.
  - Different sizes and layouts for floating versus panel variants.
  - Interactive states for stopping or canceling recording.
  - Directional positioning based on UI preference (left or right).

### Data Flow Overview

```mermaid
graph TD
    A["AgentOverlay.tsx"]
    B["AudioManager (context='agent')"]
    C["useChatStreaming Hook"]
    D["AgentChat - Message Display"]
    E["AgentInput - Voice/Text input"]

    A --> B
    A --> C
    C --> D
    E --> C

    B -- "transcription complete" --> E
    E -- "submit text/voice command" --> C
    C -- "AI streaming response" --> D
    C -- "tool call" --> F["ToolRegistry"]
    F -- "invoke tool method" --> G["ElectronAPI / Native"]

    subgraph MainProcess
      G
    end
```

---

## Tool Registry and Tool Definitions

OpenWhispr implements an extensible registry of "tools" that the AI agent can invoke to interact with local resources such as notes, folders, clipboard, and calendar.

### Tool Registry Creation

- The `createToolRegistry` function dynamically registers tools based on user status and capabilities, like cloud backup availability or calendar integration.
- In addition to core note-related tools, optional tools such as web search and calendar event queries are included.
- Tools conform to the `ToolDefinition` interface, defining:
  - Tool `name` and `description`
  - JSON Schema-based `parameters`
  - Read-only or writable status
  - An asynchronous `execute` method that performs the action and returns a `ToolResult`.

### Key Tools

| Tool Name       | Description                                                                                       | Source File & Lines          |
|-----------------|-------------------------------------------------------------------------------------------------|------------------------------|
| `search_notes`  | Performs semantic or keyword search over user's notes; supports space and folder scoping.       | `searchNotesTool.ts:14-103`  |
| `create_note`   | Creates a note with title, content, optional folder (auto-creates if missing), and optional space.| `createNoteTool.ts:5-100`    |
| `update_note`   | Updates note title/content/folder; resolves folders similarly to create_note.                    | `updateNoteTool.ts:5-96`     |
| `get_note`      | Retrieves full content of a note by ID (registration implied in tool index).                     | `ToolRegistry` usage implied |
| `list_folders`  | Lists folders available for note filing.                                                        | Registered in `index.ts`     |
| `clipboardTool` | Copies content to the system clipboard.                                                         | Registered in `index.ts`     |
| `web_search`    | Queries latest info from online sources (requires cloud mode).                                  | Registered in `index.ts`     |
| `calendarTool`  | Accesses user's calendar events (requires calendar connection).                                 | Registered in `index.ts`     |

### Tool Execution Flow

1. The AI model (via `useChatStreaming`) requests a tool call with JSON-encoded parameters.
2. The command is routed to `ToolRegistry.execute(name, args)` which maps to the appropriate tool's `execute` method.
3. Tools interact with Electron's API through `window.electronAPI` calls to query or modify local SQLite databases, clipboard, or invoke other system features.
4. Tools may perform asynchronous operations such as:
   - Resolving folder names via `resolveFolderId` which performs lookup or creates folders as needed.
   - Searching notes using semantic search on local or cloud data.
   - Syncing changes through `syncService` to cloud or local storage.
5. The tool response is returned as a standardized result with `success`, `data`, and human-readable `displayText` fields.

### Tool Registry Relationships and Execution

```mermaid
flowchart TD
    LLM["AI Model"]
    ChatStream["useChatStreaming"]
    ToolReg["ToolRegistry"]
    NoteAPI["window.electronAPI"]
    SyncSvc["syncService"]

    LLM -->|requests tool call| ChatStream
    ChatStream -->|executes tool| ToolReg
    ToolReg -->|note query/update| NoteAPI
    NoteAPI -->|returns result| ToolReg
    ToolReg -->|sync note update| SyncSvc
    SyncSvc -->|debounced upload| NoteAPI
    ToolReg -->|return ToolResult| ChatStream
    ChatStream -->|observe result| LLM
```

---

## Prompt Configuration and PromptStudio

OpenWhispr uses a flexible prompt system to customize the AI agent's reasoning and behavior, including dictation cleanup, translation, and chat agent persona.

### Prompt Resolution

- Prompts are resolved by merging default templates with user customizations and injecting contextual variables like `agentName` and `customDictionary`.
- The prompt system supports:
  - Cleanup prompts for transcription post-processing.
  - Chat agent prompts that include available tool descriptions injected dynamically.
  - Localized versions based on UI language.
- Tool usage instructions are embedded automatically within the agent system prompt from a record `TOOL_INSTRUCTIONS`, ensuring the AI knows how to call available tools correctly.
  
```typescript
export function getAgentSystemPrompt(availableTools?: string[], noteContext?: string): string {
  let prompt = resolvePrompt("chatAgent", { agentName: null });

  if (availableTools && availableTools.length > 0) {
    const toolLines = availableTools.map((name) => TOOL_INSTRUCTIONS[name]).filter(Boolean);
    if (toolLines.length > 0) {
      prompt += "\n\nYou have access to tools. " + toolLines.join(" ");
    }
    if (availableTools.includes("get_calendar_availability")) {
      prompt += "\n\n" + getLocalCalendarContext();
    }
  }

  if (noteContext) {
    prompt += "\n\nBelow are notes from the user's library that may be relevant. " +
              "Reference them naturally if they help answer the question.\n\n" + noteContext;
  }

  return prompt;
}
```

### PromptStudio Component

- The React component `PromptStudio.tsx` offers a visual interface for:
  - Browsing the current prompt text.
  - Editing and saving user customizations.
  - Testing prompts with example inputs to view AI responses live.
- It supports various prompt kinds such as `"cleanup"`, `"translate"`, and `"dictationAgent"`.
- During testing, it asynchronously calls the `ReasoningService.processText` method to submit the prompt and user input for inference.
- The component also manages API key storage for various AI providers and reflects user settings (e.g. provider selection, cloud modes).
- User feedback includes loading states, success alerts upon save, and handling errors gracefully.

---

## Voice and Text Command Processing

Commands issued via voice or text in the agent overlay go through a processing chain:

1. **Audio Capture and Transcription**: `AudioManager` in agent mode picks up microphone signals and produces transcript chunks.
2. **Text Submission**: Transcripts or user-typed input in `AgentInput` are submitted as text commands.
3. **Chat Streaming**: The `useChatStreaming` hook transmits the input along with the current prompt configuration to AI providers.
4. **Tool Invocation**: The AI may decide to call tools defined in the `ToolRegistry` to perform external actions (e.g., search notes, create/update notes).
5. **Agent Responses**: Streaming results from the AI populate the chat window incrementally and update overlay UI state.
6. **Persistent State**: Notes created or updated by tools are stored in SQLite and synced transparently.

---

# Diagrams Bridging Natural Language and Code Entities

### Diagram 1: Agent Overlay and Voice Pill Components to Code

```mermaid
graph LR
  Overlay["AgentOverlay.tsx"] --> AudioMgr["AudioManager (context='agent')"]
  Overlay --> Chat["AgentChat component"]
  Overlay --> Input["AgentInput component"]
  Input --> ChatStream["useChatStreaming hook"]
  AudioMgr -- transcription events --> Input
  AudioMgr -- context: 'agent' --> Overlay
  VoicePill["VoicePill.tsx"] --> Waveform["PillWaveform.tsx"]
  VoicePill -.-> VoicePres["voicePillPresentation.js (animations, state helper)"]
  Overlay -.-> VoicePill
```

### Diagram 2: Tool Registry and PromptStudio Interaction with AI Reasoning

```mermaid
graph TB
  LLM["LLM / ReasoningService"] --> ChatStream["useChatStreaming"]
  ChatStream --> ToolRegistry["ToolRegistry"]
  ToolRegistry --> Tools["{search_notes, create_note, update_note, list_folders, etc}"]
  Tools --> ElectronAPI["window.electronAPI (native DB/Clipboard/Calendar)"]
  PromptStudio["PromptStudio.tsx"] --> Settings["SettingsStore (custom prompt, API keys)"]
  PromptStudio --> ReasoningService["ReasoningService (test calls)"]
  ReasoningService --> LLM
```

---

# Summary

This page captures the technical foundation allowing OpenWhispr’s AI agent to interact with the user through a persistent overlay featuring voice and text input. The overlay integrates with a powerful tool registry that expands AI capabilities to local note management and system interactions. Prompt customization and testing through PromptStudio enable developers and users to tailor the AI experience, while voice and text commands flow robustly through transcription, chat streaming, tool invocation, and persistent storage.

---

## Sources

- Agent Overlay and Input: `src/components/AgentOverlay.tsx:1-180`(), `src/components/agent/AgentInput.tsx:1-30`()  
- Voice Pill and Waveform: `src/components/dictation/VoicePill.tsx:1-166`(), `src/components/dictation/PillWaveform.tsx:1-78`(), `src/helpers/voicePillPresentation.js:1-195`()  
- Tool Registry and Tools: `src/services/tools/index.ts:1-50`(), `src/services/tools/searchNotesTool.ts:1-103`(), `src/services/tools/createNoteTool.ts:1-100`(), `src/services/tools/updateNoteTool.ts:1-96`(), `src/services/tools/utils.ts:1-52`()  
- Prompt and Prompts Studio: `src/components/ui/PromptStudio.tsx:1-178`(), `src/config/prompts.ts:13-88`()  
- Background and Command Processing: `src/stores/actionProcessingStore.ts:1-173`()

---

# Page: Vector Search and Semantic Indexing

# Vector Search and Semantic Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/afterPack.js](scripts/afterPack.js)
- [scripts/download-minilm.js](scripts/download-minilm.js)
- [scripts/download-qdrant.js](scripts/download-qdrant.js)
- [scripts/lib/linux-launcher.js](scripts/lib/linux-launcher.js)
- [src/components/CommandSearch.tsx](src/components/CommandSearch.tsx)
- [src/components/ui/SidebarModal.tsx](src/components/ui/SidebarModal.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/components/ui/useDismissGuard.ts](src/components/ui/useDismissGuard.ts)
- [src/helpers/localEmbeddings.js](src/helpers/localEmbeddings.js)
- [src/helpers/onnxWorkerClient.js](src/helpers/onnxWorkerClient.js)
- [src/helpers/qdrantManager.js](src/helpers/qdrantManager.js)
- [src/helpers/sidecarPidFile.js](src/helpers/sidecarPidFile.js)
- [src/helpers/sidecarReaper.js](src/helpers/sidecarReaper.js)
- [src/helpers/sidecarRegistry.js](src/helpers/sidecarRegistry.js)
- [src/helpers/speakerEmbeddings.js](src/helpers/speakerEmbeddings.js)
- [src/workers/onnxWorker.js](src/workers/onnxWorker.js)
- [test/components/useDismissGuard.test.js](test/components/useDismissGuard.test.js)
- [test/helpers/linuxLauncherSandbox.test.js](test/helpers/linuxLauncherSandbox.test.js)
- [test/helpers/sidecarPidFile.test.js](test/helpers/sidecarPidFile.test.js)
- [test/helpers/sidecarReaper.test.js](test/helpers/sidecarReaper.test.js)

</details>



OpenWhispr integrates a comprehensive semantic indexing and vector search system designed to provide efficient, privacy-preserving natural language search capabilities over notes, transcriptions, and conversations. This system employs the Qdrant vector database as a local sidecar service, uses ONNX-based miniLM embeddings for text vectorization, and combines vector similarity with SQLite's FTS5 keyword search in a hybrid reciprocal rank fusion (RRF) framework.

---

## Overview and Purpose

The vector search and semantic indexing module enables the AI agent and users to retrieve information based on semantic similarity rather than exact keywords, allowing for more intuitive and flexible querying across user data. The entire pipeline runs fully locally, preserving privacy while benefiting from modern embedding models and high-performance vector search.

The system pivots on these technologies and practices:

- A **Qdrant sidecar process** managing vector storage and nearest neighbor search.
- A **local ONNX-based embedding pipeline** (`all-MiniLM-L6-v2`) for converting text into fixed-size semantic vectors.
- A **dedicated ONNX worker utility process** for offloading costly machine learning workloads from the main Node.js thread.
- Integration of **speaker embeddings** with MiniLM text embeddings for voice fingerprinting and diarization.
- A **hybrid search combining SQLite FTS5 keyword matching with vector similarity** using reciprocal rank fusion (RRF) to improve result relevance.

---

## Vector Database Management with Qdrant

The Qdrant vector database is managed as a standalone sidecar process started by OpenWhispr's `QdrantManager` class. The manager handles binary discovery, startup, health monitoring, and potential restarts.

### Implementation Details

- **Storage Directory**: Qdrant persists its data and configuration in a platform-specific cache directory, typically `~/.cache/openwhispr/qdrant-data` (or `qdrant-data-dev` in development mode) [src/helpers/qdrantManager.js:32-37]().

- **Port Selection**: Upon start, the manager searches for an available TCP port within the range 6333–6350 to bind Qdrant’s HTTP and gRPC endpoints [src/helpers/qdrantManager.js:16-17, 96-101]().

- **Configuration Generation**: Before launch, a YAML config is written dynamically, specifying storage path and binding to localhost. Port assignments for HTTP and gRPC are set here as well [src/helpers/qdrantManager.js:109-122]().

- **Process Launch & Monitoring**:
  - Uses Node.js `spawn` to start the binary with the generated config [src/helpers/qdrantManager.js:131-138]().
  - Redirects standard output and error for debug logging.
  - PID is recorded in a sidecar PID file to facilitate lifecycle management [src/helpers/qdrantManager.js:138-139]().
  - Waits for service readiness with an exponential polling of `/healthz` endpoint [src/helpers/qdrantManager.js:179-201]().
  - Starts periodic health checks (every 5 seconds). If health checks consistently fail, the manager attempts automatic restarts capped to prevent crash loops [src/helpers/qdrantManager.js:22-30, 176-204]().

- **Graceful Shutdown**: `stop()` method sends termination signals and cleans up the PID file to ensure proper shutdown of the Qdrant sidecar [src/helpers/qdrantManager.js:200-230]().

### QdrantManager Class Key Methods

| Method            | Description                                                     | Source                    |
|-------------------|-----------------------------------------------------------------|---------------------------|
| `start()`         | Public method to start or restart Qdrant sidecar process.       | [src/helpers/qdrantManager.js:72-77]()  |
| `_doStart()`      | Internal method that writes config, spawns process, and waits.  | [src/helpers/qdrantManager.js:92-177]() |
| `_waitForReady()` | Polls the HTTP health endpoint until service is ready or fails. | [src/helpers/qdrantManager.js:179-202]()|
| `stop()`          | Gracefully terminates the Qdrant process and clears state.      | [src/helpers/qdrantManager.js:200-230]()|
| `isAvailable()`   | Checks if the Qdrant binary is present on the system.           | [src/helpers/qdrantManager.js:60-69]()  |

---

## Local Embeddings Pipeline with MiniLM

OpenWhispr uses the `all-MiniLM-L6-v2` model to transform textual data into 384-dimensional dense vectors. These embeddings enable semantic similarity calculations.

### LocalEmbeddings Class

- The class locates the embedding model directory either within:
  - The application's resource path (for bundled deployments),
  - The local cache directory `~/.cache/openwhispr/embedding-models/all-MiniLM-L6-v2`,
  - Or a fallback project binary path in development [src/helpers/localEmbeddings.js:15-43]().

- Checks availability by verifying the presence of `model.onnx` and `tokenizer.json` files [src/helpers/localEmbeddings.js:45-50]().

- Embedding computations are offloaded to a dedicated ONNX worker utility process by requesting the `"text.embed"` task via `onnxWorkerClient`. Text is truncated before embedding to a maximum of 1500 characters [src/helpers/localEmbeddings.js:52-74]().

- Supports batch embedding via multiple calls to `embedText()` [src/helpers/localEmbeddings.js:76-81]().

- Contains helper method `noteEmbedText()` to concatenate the note's title and content into a single embedding input string [src/helpers/localEmbeddings.js:84-86]().

- Supports model downloading from Hugging Face URLs when required [src/helpers/localEmbeddings.js:88-113]().

---

### Embedding Data Flow

The embedding process spans renderer, main, and utility processes in Electron to isolate heavy CPU usage:

```mermaid
graph TD
    subgraph "Renderer Process"
        A["NoteEditor.tsx"] -- "Update Note with Text" --> B["Note Store / IPC Request"]
    end

    subgraph "Main Process"
        B -- "IPC call: embedText" --> C["LocalEmbeddings.embedText()"]
        C -- "Send 'text.embed' request" --> D["onnxWorkerClient"]
    end

    subgraph "Utility Process (onnxWorker.js)"
        D -- "MessagePort communication" --> E["ONNX Runtime"]
        E -- "Run all-MiniLM-L6-v2 Model" --> F["384-dimensional Float32Array embedding"]
    end

    F -- "Reply with embedding" --> C
    C -- "Upsert embedding in Vector Database" --> G["QdrantManager Sidecar"]
```

*Flows from user text input to vector embedding stored in Qdrant.*

**Sources:** [src/helpers/localEmbeddings.js:9-118](), [src/helpers/onnxWorkerClient.js:1-247](), [src/helpers/ipcHandlers.js:30-95](), [src/workers/onnxWorker.js:69-124]()

---

## ONNX Worker Process

The ONNX worker is an Electron `utilityProcess` hosting ONNX Runtime (`onnxruntime-node`) to perform vector embeddings and speaker feature extraction asynchronously.

### Worker Features

- **Dedicated Process**: Avoids blocking main and renderer event loops during model inference.

- **Model Loading and Inference**:
  - Hosts MiniLM for text embedding.
  - Hosts speaker embedding model for voice fingerprint extraction.
  
- **Functions Exposed**:
  - `text.load` and `text.embed` - load MiniLM and compute embeddings.
  - `speaker.load` and `speaker.extract` - loading voice embedding model and extracting features [src/workers/onnxWorker.js:190-222, 275-296]().

- **Resource Management**:
  - Uses thread-parallelism tuning (`intraOpNumThreads`).
  - Employs a mel-filterbank calculation and FFT to preprocess audio for speaker embeddings [src/workers/onnxWorker.js:67-153]().

### Communication

- The main process communicates with the worker using `MessagePortMain`, sending requests and receiving responses asynchronously, with timeout and crash recovery support [src/helpers/onnxWorkerClient.js:1-247]().

### Speaker Embeddings

- Extracts fixed-size (512d) voice embeddings from audio segments using a quantized ONNX model specialized for speaker diarization [src/helpers/speakerEmbeddings.js:15-160]().
- These embeddings facilitate speaker identification in meetings combined with diarization pipelines.

---

## Hybrid Search Architecture (FTS5 + Vector RRF)

OpenWhispr combines two search modes for notes and transcriptions to achieve effective and relevant results:

- **Lexical Keyword Search**: Uses SQLite's built-in Full-Text Search 5 (FTS5) capabilities for exact or fuzzy text matching in note contents and metadata.

- **Vector Semantic Search**: Uses Qdrant to perform nearest-neighbor search over MiniLM embeddings, retrieving semantically relevant documents.

- **Reciprocal Rank Fusion (RRF)**: Both result sets are combined using RRF, a rank-based ensemble technique, to produce a final ordering that balances lexical precision and semantic relevance.

### Data Flow Diagram: Natural Language Query to Search Results

```mermaid
graph LR
    subgraph "User Interface"
        UI["Search Query Entry"]
    end

    subgraph "Main Process IPC Handlers"
        UI -- "IPC: searchNotes(query)" --> DB_HANDLER["ipcHandlers.js (searchNotes)"]
        UI -- "IPC: semanticSearchNotes(query)" --> SEM_HANDLER["ipcHandlers.js (semanticSearchNotes)"]
    end

    subgraph "Lexical Search Path"
        DB_HANDLER --> SQLITE["SQLite FTS5 Query"]
        SQLITE --> LEX_RES["Lexical Search Results"]
    end

    subgraph "Semantic Search Path"
        SEM_HANDLER --> EMBEDDINGS["LocalEmbeddings.embedText()"]
        EMBEDDINGS --> QDRANT["QdrantManager / Qdrant vector database"]
        QDRANT --> VEC_RES["Vector Search Results"]
    end

    subgraph "Re-Ranking"
        LEX_RES --\
                   --> RRF["Reciprocal Rank Fusion Algorithm"]
        VEC_RES --/
        RRF --> FINAL_RES["Final Combined Search Results"]
    end
```

The `ipcHandlers.js` module has functions that handle textual search and semantic search requests, invoking embedding extraction and vector search or SQLite FTS5 queries respectively before merging results.

### Semantic Conversation Search

The same hybrid approach applies to searching conversations within the agent system, enabling natural language queries that leverage embedding similarity for richer result sets [src/components/CommandSearch.tsx:138-196]().

---

## Sidecar Process Management and Cleanup

To prevent orphaned or zombie sidecar processes like Qdrant from lingering on app exit or crash, OpenWhispr employs a centralized sidecar lifecycle and reaper system:

1. **sidecarPidFile**: Maintains PID files for sidecar binaries in `userData/sidecar-pids/` [src/helpers/sidecarPidFile.js]().

2. **sidecarReaper Module**: At startup, scans for stale PID entries and attempts a graceful shutdown by sending SIGTERM followed by SIGKILL escalation for processes that ignore termination [src/helpers/sidecarReaper.js:1-104]().

3. **sidecarRegistry**: Maintains references to active sidecars and offers a `shutdownAll()` method initiated during app termination to ensure clean shutdown of all subprocesses [src/helpers/sidecarRegistry.js]().

This design prevents resource leaks and maintains system stability through robust lifecycle management.

---

# Summary

OpenWhispr’s vector search and semantic indexing system is a tightly integrated solution leveraging:

- A managed local **Qdrant vector database** sidecar process for persistent, high-performance nearest-neighbor search.
- A **LocalEmbeddings** pipeline using the `all-MiniLM-L6-v2` ONNX model executed in a separate utility worker for efficient vectorization of text.
- A hybrid **semantic + lexical** search approach combining vector similarity with SQLite FTS5 keyword queries, fused by reciprocal rank fusion.
- A robust **sidecar management system** ensuring lifecycle health and clean shutdowns of long-running vector and ML model servers.
- Additional voice embeddings extracted in the same pipeline, facilitating diarization and speaker recognition to complement semantic search capabilities.

This architecture enables powerful, privacy-preserving semantic search capabilities tightly woven into the AI assistant and note transcription workflows.

---

**Sources:**  
[src/helpers/qdrantManager.js:1-243](),  
[src/helpers/localEmbeddings.js:1-118](),  
[src/helpers/onnxWorkerClient.js:1-247](),  
[src/workers/onnxWorker.js:1-296](),  
[src/helpers/speakerEmbeddings.js:15-160](),  
[src/components/CommandSearch.tsx:138-196](),  
[src/helpers/sidecarReaper.js:1-104](),  
[src/helpers/sidecarPidFile.js](),  
[src/helpers/sidecarRegistry.js]()

---

# Page: Cross-Platform Integration

# Cross-Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/linux-fast-paste.c](resources/linux-fast-paste.c)
- [resources/macos-text-monitor.swift](resources/macos-text-monitor.swift)
- [resources/windows-fast-paste.c](resources/windows-fast-paste.c)
- [scripts/build-linux-fast-paste.js](scripts/build-linux-fast-paste.js)
- [src/helpers/clipboard.js](src/helpers/clipboard.js)
- [src/helpers/selectionManager.js](src/helpers/selectionManager.js)
- [test/helpers/clipboardRestore.test.js](test/helpers/clipboardRestore.test.js)
- [test/helpers/linuxTerminalClasses.test.js](test/helpers/linuxTerminalClasses.test.js)
- [test/helpers/selectionManager.test.js](test/helpers/selectionManager.test.js)

</details>



This document describes OpenWhispr's cross-platform architecture and platform-specific implementations for macOS, Windows, and Linux. It covers how the application detects and adapts to different operating systems, window managers, and desktop environments, as well as the native binaries and system APIs used to provide seamless dictation functionality.

For details on specific subsystems, see the child pages:
- [Clipboard and Paste Automation](#5.1)
- [Global Hotkey System](#5.2)
- [Permissions and System Integration](#5.3)
- [Platform-Specific Features](#5.4)

## Purpose and Scope

OpenWhispr runs as an Electron application on macOS, Windows, and Linux. It requires extensive platform-specific code to handle:

- **Clipboard operations and paste automation** with multi-tiered strategies and terminal-specific detection [src/helpers/clipboard.js:15-64]().

- **Global hotkey registration** including the macOS Globe key and Linux Wayland D-Bus protocols [src/helpers/windowManager.js:1-50]().

- **System permissions** for microphone access, accessibility, screen recording, and system audio capture [src/helpers/clipboard.js:11-14]().

- **Window management** behaviors such as click-through transparency and always-on-top enforcement [src/helpers/windowManager.js:109-126]().

- **Native binary integration** for low-latency transcription and input simulation, including platform-specific fast-paste binaries [src/helpers/whisper.js:154-165](), [resources/linux-fast-paste.c:20-140]().

The codebase abstracts these platform differences through manager classes like `ClipboardManager`, `HotkeyManager`, and `WindowManager`, while maintaining platform-specific code paths and native helper binaries.

---

## Platform Detection and Configuration

### Runtime Platform Detection

OpenWhispr detects the runtime environment primarily using `process.platform`. Additional Linux session detections refine input simulation strategies based on the session type (X11 vs. Wayland) and desktop environment (GNOME, KDE, Hyprland).

| Platform   | Detection Logic                             | Purpose                                                                    |
|------------|--------------------------------------------|----------------------------------------------------------------------------|
| macOS      | `process.platform === "darwin"`             | Enable Globe key listener, native `macos-fast-paste`, accessibility checks |
| Windows    | `process.platform === "win32"`               | Use native `windows-fast-paste.exe` and Windows features                   |
| Linux X11  | `process.env.XDG_SESSION_TYPE !== "wayland"` | Use `linux-fast-paste` with XTest and X11 clipboard APIs                   |
| Linux Wayland | `process.env.XDG_SESSION_TYPE === "wayland"` | Use D-Bus portals, `uinput` for input simulation in GNOME/KDE/Hyprland    |

### Platform-Specific Initialization

The main process configures platform-dependent settings at startup, including environment variables to ensure Wayland compatibility, forcing XWayland for specific compositors to support transparency and global shortcuts.

```mermaid
graph TB
  Start["App Startup"]
  DetectPlat["Detect `process.platform`"]
  DetectSession["Detect Linux session type & DE"]
  InitConfig["Apply platform-specific initialization"]

  Start --> DetectPlat
  DetectPlat --> DetectSession
  DetectSession --> InitConfig

  subgraph Code Entities
    main["main.js"]
    getLinuxSessionInfo["getLinuxSessionInfo()"]
    getLinuxDesktopEnv["getLinuxDesktopEnv()"]
  end

  DetectPlat --> main
  DetectSession --> getLinuxSessionInfo
  getLinuxSessionInfo --> getLinuxDesktopEnv
  InitConfig --> main
```

**Sources:** [src/helpers/clipboard.js:15-46](), [src/helpers/clipboard.js:96-100](), [main.js:1-17]()

---

## Native Binary Resolution

OpenWhispr leverages platform-tailored native binaries for performance-critical operations such as clipboard control and transcription:

| Binary                   | Platform | Purpose                               | Manager / Code Location     |
|--------------------------|----------|-------------------------------------|----------------------------|
| `macos-fast-paste`       | macOS    | CGEvent-based fast paste simulation | `ClipboardManager`          |
| `windows-fast-paste.exe` | Windows  | SendInput-based fast paste           | `ClipboardManager`          |
| `linux-fast-paste`       | Linux    | X11 XTest, uinput, portal paste      | `ClipboardManager` + native code |
| `nircmd.exe`             | Windows  | Fallback paste automation             | `ClipboardManager`          |
| `whisper-server`         | All      | Local Whisper transcription server   | `WhisperManager`            |

The Linux native binary is built from `resources/linux-fast-paste.c`. It supports advanced input simulation methods including uinput for Wayland and D-Bus portals, with fallbacks to X11 methods. Building this binary is automated via `scripts/build-linux-fast-paste.js`, which checks for available dependencies like `libx11` and `atspi` to enable features.

**Sources:** [src/helpers/clipboard.js:72-84](), [src/helpers/whisper.js:156-165](), [resources/linux-fast-paste.c:20-136](), [scripts/build-linux-fast-paste.js:14-215]()

---

## Clipboard and Paste Automation

The `ClipboardManager` implements a multi-tiered paste strategy optimized for each platform. It attempts to use native fast-paste binaries, falling back to system scripts and clipboard APIs as needed. It also handles complex cases like terminal emulator detection and Wayland clipboard synchronization challenges.

### Paste Strategy Overview

```mermaid
graph TB
  PASTE["ClipboardManager.pasteText()"]
  Platform{"Platform?"}
  Mac["macos-fast-paste\n(CGEvent)"]
  Win["windows-fast-paste.exe\n(SendInput)"]
  Linux["linux-fast-paste\n(uinput/XTest/Portal)"]
  PrimarySel["_writePrimarySelection()\n(xclip/wl-copy)"]

  FallbackMac["AppleScript (osascript Key Code 9)"]
  FallbackWin["nircmd.exe"]

  PASTE --> Platform
  Platform -->|macOS| Mac
  Platform -->|Windows| Win
  Platform -->|Linux| Linux
  Linux --> PrimarySel
  Mac --> FallbackMac
  Win --> FallbackWin
```

On Linux, the `PRIMARY` selection (X11's highlight-to-copy buffer) is mirrored along with the clipboard to support reliable pasting in terminal emulators, which frequently bind Shift+Insert to this buffer.

The manager also caches and probes window classes and process executables to detect terminal emulators, selectively sending terminal-friendly paste sequences (`Ctrl+Shift+V`) instead of normal paste (`Ctrl+V`).

**Sources:** [src/helpers/clipboard.js:15-64](), [src/helpers/clipboard.js:102-152](), [resources/linux-fast-paste.c:20-140]()

---

## Global Hotkey System

The `HotkeyManager` controls registering global hotkeys across platforms. It uses Electron's `globalShortcut` API as the baseline and integrates native platform features for specialized keys and modes.

| Feature          | macOS                | Windows                         | Linux                                  |
|------------------|----------------------|--------------------------------|---------------------------------------|
| Standard Hotkey  | Electron `globalShortcut` | Electron `globalShortcut`        | Electron `globalShortcut`               |
| Push-to-Talk     | `macCompoundPushState` (Globe key) | Win32 hooks `winPushState`         | D-Bus, KDE, GNOME, Hyprland integrations |
| Special Keys     | Globe (Fn) key listener | Modifier-only keys & hooks     | Custom keycodes via D-Bus, uinput       |

Special keys like the macOS Globe key are handled with dedicated listeners to enable push-to-talk or context-sensitive hotkeys. Linux desktops integrate via various D-Bus interfaces, including GNOME and KDE, with some Wayland compositors like Hyprland receiving specific handling.

For detailed platform strategies and validation UI experience, see the child page [Global Hotkey System](#5.2).

**Sources:** [src/helpers/windowManager.js:1-50](), [main.js:22]()

---

## Permissions and System Integration

OpenWhispr requests necessary permissions per platform to enable features:

- **macOS Accessibility**: Required for `macos-fast-paste` and AppleScript paste fallbacks. Verified using Electron's `systemPreferences.isTrustedAccessibilityClient()` [src/helpers/clipboard.js:11-14]().
- **Linux uinput**: Requires additional setup for native input emulation on Wayland compositors.
- **Microphone and Screen Recording**: Electron APIs request these permissions and react UI guides the user.
- **Auto-Start / Installer Integration**: Platform-dependent post-install scripts configure autostart.
- **System Audio Capture**: Permissions on macOS and Windows managed via platform-specific APIs.

Linux systems use uinput and atspi support for input simulation and terminal detection, with fallback mechanisms for Wayland portals [scripts/build-linux-fast-paste.js:50-160]().

For full details, see the child page [Permissions and System Integration](#5.3).

**Sources:** [src/helpers/clipboard.js:11-14](), [scripts/build-linux-fast-paste.js:169-174](), [main.js:28]()

---

## Platform-Specific Features

OpenWhispr implements various enhancements tailored per OS to improve usability and integration:

| Platform | Features |
|----------|----------|
| macOS    | Tray icons with proper template support, dock icon management, native accessibility integration, Globe key support, CoreAudio Tap for system audio [src/helpers/tray.js:70-80]() |
| Windows  | Single taskbar entry grouping using `app.setAppUserModelId`, native tray helpers, classic hotkey hooks [main.js:120-140]() |
| Linux    | Desktop entry matching to integrate with GNOME, KDE, Hyprland Wayland compositors, handling transparent windows and visual consistency with compositor quirks [main.js:100-114](), [src/helpers/clipboard.js:15-64]() |

### Code Entity to System Mapping: Platform Features

```mermaid
graph LR
  MacOS["macOS Platform Features"]
  WinOS["Windows Platform Features"]
  LinuxOS["Linux Platform Features"]

  TrayMgr["TrayManager"]
  WinMgr["WindowManager"]
  ClipMgr["ClipboardManager"]
  MainProc["main.js"]

  MacOS --> |"Tray, Clipboard, Globe Key"| TrayMgr
  MacOS --> |"Clipboard & Accessibility"| ClipMgr
  WinOS --> |"AppUserModelId, Windows Helpers"| MainProc
  LinuxOS --> |"Wayland D-Bus, Clipboard"| ClipMgr
  LinuxOS --> |"Window Management"| WinMgr
  WinMgr --> |"Platform Window Behaviors"| MacOS
  WinMgr --> |"Platform Window Behaviors"| LinuxOS
```

See the child page [Platform-Specific Features](#5.4) for a deep dive into these.

**Sources:** [src/helpers/tray.js:70-80](), [src/helpers/windowManager.js:109-126](), [main.js:100-140](), [src/helpers/clipboard.js:15-64]()

---

# References

- ClipboardManager primary paste and terminal detection: [src/helpers/clipboard.js:15-64]()
- Linux native paste binary and build script: [resources/linux-fast-paste.c:20-136](), [scripts/build-linux-fast-paste.js:14-215]()
- Windows native paste binary: [resources/windows-fast-paste.c:1-200]()
- Clipboard selection capturing: [src/helpers/selectionManager.js:90-170]()
- HotkeyManager and platform adaptations: [src/helpers/windowManager.js:1-54]()
- macOS Accessibility Monitor: [resources/macos-text-monitor.swift:1-185]()
- Main platform initialization: [main.js:1-140]()

---

This overview introduces the core platform-specific integrations in OpenWhispr. Refer to the following child pages for comprehensive technical documentation:

- [Clipboard and Paste Automation](#5.1)
- [Global Hotkey System](#5.2)
- [Permissions and System Integration](#5.3)
- [Platform-Specific Features](#5.4)

---

# Page: Clipboard and Paste Automation

# Clipboard and Paste Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux-text-monitor.yml](.github/workflows/build-linux-text-monitor.yml)
- [.github/workflows/build-windows-text-monitor.yml](.github/workflows/build-windows-text-monitor.yml)
- [resources/linux-fast-paste.c](resources/linux-fast-paste.c)
- [resources/linux-text-monitor.c](resources/linux-text-monitor.c)
- [resources/linux-text-monitor.py](resources/linux-text-monitor.py)
- [resources/macos-text-monitor.swift](resources/macos-text-monitor.swift)
- [resources/windows-fast-paste.c](resources/windows-fast-paste.c)
- [resources/windows-text-monitor.c](resources/windows-text-monitor.c)
- [scripts/build-linux-fast-paste.js](scripts/build-linux-fast-paste.js)
- [scripts/build-linux-text-monitor.js](scripts/build-linux-text-monitor.js)
- [scripts/build-windows-text-monitor.js](scripts/build-windows-text-monitor.js)
- [src/helpers/clipboard.js](src/helpers/clipboard.js)
- [src/helpers/selectionManager.js](src/helpers/selectionManager.js)
- [src/helpers/smartSpacing.js](src/helpers/smartSpacing.js)
- [src/helpers/textEditMonitor.js](src/helpers/textEditMonitor.js)
- [test/helpers/clipboardRestore.test.js](test/helpers/clipboardRestore.test.js)
- [test/helpers/linuxTerminalClasses.test.js](test/helpers/linuxTerminalClasses.test.js)
- [test/helpers/selectionManager.test.js](test/helpers/selectionManager.test.js)
- [test/helpers/smartSpacing.test.js](test/helpers/smartSpacing.test.js)
- [test/helpers/textEditMonitorSelection.test.js](test/helpers/textEditMonitorSelection.test.js)

</details>



## Purpose and Scope

This document describes OpenWhispr's clipboard and paste automation system, responsible for reliably inserting transcribed text into the user's active application across macOS, Windows, and Linux. The system leverages a multi-tiered strategy built around the `ClipboardManager` class. This strategy involves native fast-paste binaries, terminal detection to adjust paste shortcuts, selection capture and replacement for editable targets, text edit monitors for auto-learn correction, and Linux Wayland clipboard fallbacks. The goal is to provide a seamless UX that transparently handles platform-specific complexities.

For related topics, see:
- [Global Hotkey System (5.2)](5.2)
- [Transcription System (3)](3)

---

## System Architecture

The heart of the paste automation is the `ClipboardManager` class defined in `src/helpers/clipboard.js`. It provides a cross-platform paste API that internally applies platform-appropriate paste strategies with fallback paths.

### ClipboardManager Multi-Tiered Paste Flow

```mermaid
graph TB
  entry[ClipboardManager.pasteText()]
  saveClip[Save original clipboard state]
  writeClip[Write new text to clipboard]
  platformCheck{process.platform}

  macOS[pasteMacOS()]
  macOSAcc[check macOS Accessibility permissions]
  macOSFast[macos-fast-paste (native CGEvent)]
  macOSFallback[osascript (AppleScript fallback)]

  win32[pasteWindows()]
  winFast[windows-fast-paste.exe (SendInput API)]
  winNircmd[nircmd.exe fallback]
  winPwsh[PowerShell SendKeys fallback]

  linux[pasteLinux()]
  linuxSession[getLinuxSessionInfo()]
  linuxFast[linux-fast-paste (XTest/uinput)]
  linuxTools[xdotool / wtype / ydotool fallback]

  restoreClip[Restore original clipboard]

  entry --> saveClip --> writeClip --> platformCheck

  platformCheck -- "darwin" --> macOS
  macOS --> macOSAcc
  macOSAcc -- "granted" --> macOSFast
  macOSFast -- "error" --> macOSFallback
  macOSAcc -- "denied" --> macOSFallback
  macOSFast --> restoreClip
  macOSFallback --> restoreClip

  platformCheck -- "win32" --> win32
  win32 --> winFast
  winFast -- "error" --> winNircmd
  winNircmd -- "error" --> winPwsh
  winFast --> restoreClip
  winNircmd --> restoreClip
  winPwsh --> restoreClip

  platformCheck -- "linux" --> linux
  linux --> linuxSession --> linuxFast
  linuxFast -- "error" --> linuxTools
  linuxFast --> restoreClip
  linuxTools --> restoreClip
```

**Sources:** [src/helpers/clipboard.js:72-94](), [src/helpers/clipboard.js:297-360]()

---

## Clipboard Write Strategy on Linux Wayland

Linux Wayland environments present a particular complexity because clipboard contents for X11 and Wayland clipboards can desynchronize. The `_writeClipboardWayland(text, webContents)` method in `ClipboardManager` ensures proper clipboard population for KDE, GNOME, and generic Wayland sessions by attempting in order:

- For KDE XWayland sessions: use `xclip` or `xsel` to update the X11 clipboard, then write to Electron clipboard.
- For other Wayland sessions: use `wl-copy`.
- If `wl-copy` fails, try to use the renderer's `navigator.clipboard.writeText()` to update clipboard asynchronously.
- Finally fall back to Electron's `clipboard.writeText()`.

Additionally, it mirrors text to the PRIMARY X11 selection (middle-click paste) on Linux using the same sequence (`wl-copy --primary`, `xclip -selection primary`, `xsel --primary`, or Electron clipboard fallback).

```mermaid
graph LR
  writeClipboard[_writeClipboardWayland(text)]
  kdeCheck{is KDE?}

  xclip["spawnSync('xclip')"]
  xsel["spawnSync('xsel')"]
  wlCopy["spawnSync('wl-copy')"]
  rendererWrite["webContents.executeJavaScript()"]
  electronClip["clipboard.writeText()"]

  writeClipboard --> kdeCheck
  kdeCheck -- Yes --> xclip
  xclip -- Fail --> xsel
  xsel -- Fail --> electronClip
  kdeCheck -- No --> wlCopy
  wlCopy -- Fail --> rendererWrite
  rendererWrite --> electronClip
```

**Sources:** [src/helpers/clipboard.js:116-160](), [src/helpers/clipboard.js:167-209]()

---

## macOS Implementation Details

macOS paste automation must satisfy strict security (Accessibility permissions) to interact with other apps. It uses a native binary `macos-fast-paste` that injects key events using the Carbon/Cocoa CGEvent APIs to simulate Cmd+V or Cmd+Shift+V keystrokes in a performant, reliable way.

If accessibility permissions are denied, or if the fast-paste binary errors, it falls back to AppleScript via `osascript`, which sends a paste command through AppleScript UI scripting.

| Method            | Technology           | Paste Delay (ms) | Restore Delay (ms) | Requires Accessibility Permissions |
|-------------------|----------------------|------------------|--------------------|-----------------------------------|
| `macos-fast-paste`| Native C (CGEvent)   | 120              | 450                | Yes                               |
| `osascript`       | AppleScript          | 120              | 450                | Yes                               |

**Sources:** [src/helpers/clipboard.js:78-114](), [src/helpers/clipboard.js:362-436]()

---

## Windows Implementation Details

Windows uses a tiered paste strategy that involves:

1. **`windows-fast-paste.exe` native binary** (written in C): It detects the foreground window's terminal-ness using window class names and executable names to decide between `Ctrl+V` (normal) and `Ctrl+Shift+V` (terminal emulators). Before sending the paste keystroke, it releases any conflicting modifier keys (Shift, Ctrl, Alt, Win) to avoid "stickiness" affecting the paste command, then restores them afterward.

2. If the native binary fails, fallback attempts are made via:

   - `nircmd.exe` to send keypresses.
   - PowerShell `SendKeys`.

### Terminal Detection on Windows

The native fast-paste binary checks window classes such as:

- `"ConsoleWindowClass"`, `"CASCADIA_HOSTING_WINDOW_CLASS"`, `"mintty"`, `"PuTTY"`, `"Alacritty"`, `"Hyper"`, and `"kitty"`

And executable names like:

- `"termius.exe"`, `"tabby.exe"`, `"wave.exe"`, `"rio.exe"`

The detection informs the paste key combo (normal Ctrl+V vs. Ctrl+Shift+V).

**Sources:** [resources/windows-fast-paste.c:1-44](), [resources/windows-fast-paste.c:55-93](), [resources/windows-fast-paste.c:96-131](), [resources/windows-fast-paste.c:143-193]()

---

## Linux Implementation Details

Linux paste automation handles both X11 and Wayland sessions.

### Native Binary: `linux-fast-paste.c`

- Uses X11's XTest API for synthetic key events on X11/XWayland.
- Uses `/dev/uinput` for direct input injection via `ydotool` on Wayland.
- Supports keystroke injection via FreeDesktop's Portal D-Bus interface for RemoteDesktop.
- Detects terminal emulators on Linux by matching against window classes listed in `LINUX_TERMINAL_CLASSES` (e.g., `konsole`, `gnome-terminal`, `kitty`, `alacritty`, `wezterm`, etc.). Terminals receive `Shift+Insert` or `Ctrl+Shift+V` depending on setup.
- Handles paste restore delays to ensure the paste target processes input before the clipboard is restored.

### Linux Text Monitor

To support auto-learn and text correction feedback after paste, OpenWhispr runs a Linux text edit monitor (`linux-text-monitor.c`) that uses AT-SPI2 accessibility APIs. It tracks changes in the focused text field, emitting updated text values for potential feedback loops.

This binary is built at setup, or downloaded prebuilt if possible, using `scripts/build-linux-text-monitor.js`. It falls back to a Python script if native libs are unavailable.

### Wayland Clipboard and Input Injection

- `ydotool` and `ydotoold` are used to inject keys for Wayland compositors that restrict synthetic input.
- The environment is inspected with `getLinuxSessionInfo()` to decide whether Wayland APIs or X11 fallbacks should be used.
- Input injection permissions and `uinput` device access are required; post-install scripts configure this (adding user to the `input` group, setting up udev rules).

```mermaid
graph TB
  LinuxPaste["ClipboardManager.pasteLinux()"]
  LinuxSession[getLinuxSessionInfo()]
  FastPaste["linux-fast-paste (native binary)"]
  Portal["Freedesktop Portal D-Bus"]
  XTest["X11 XTest key injection"]
  AT_SPI["AT-SPI2 Text Edit Monitor"]
  WaylandTools["ydotool / wtype / xdotool fallback"]

  LinuxPaste --> LinuxSession
  LinuxSession --> FastPaste
  FastPaste --> XTest
  FastPaste --> Portal
  FastPaste --> WaylandTools
  LinuxPaste --> AT_SPI
```

**Sources:** [src/helpers/clipboard.js:110-180](), [resources/linux-fast-paste.c:20-142](), [scripts/build-linux-text-monitor.js:1-215](), [resources/linux-text-monitor.c:1-215]()

---

## Selection Capture and Paste Replacement

The system integrates with `SelectionManager` and `TextEditMonitor` classes to:

- Detect the current selection or caret target, including editable fields.
- On macOS, capture the frontmost app PID at hotkey press for accurate target activation.
- On Windows and Linux, probe the foreground window for class, executable, and terminal status.
- Use Accessibility APIs or native binaries to confirm if the target is editable.
- Track active sessions representing editable caret targets. If the target changes during a session, injection is prevented to avoid pasting into wrong contexts.
- Use the native fast paste strategies to inject text only if the caret remains valid.

This integration allows features like auto-learn corrections, seamless paste sessions, and minimal user disruption.

---

## Data Flow: Transcription to Paste Automation

```mermaid
graph TD
  subgraph TranscriptionSpace
    WM["WhisperManager (src/helpers/whisper.js)"]
    WSM["WhisperServerManager (src/helpers/whisperServer.js)"]
  end

  subgraph PasteAutomationSpace
    CM["ClipboardManager (src/helpers/clipboard.js)"]
    EY["ensureYdotool (src/helpers/ensureYdotool.js)"]
  end

  subgraph NativeFastPasteBinaries
    WFP["windows-fast-paste.exe (native)"]
    LFP["linux-fast-paste (native)"]
    YDT["ydotool (Wayland input injection)"]
  end

  WSM -->|transcription result| WM
  WM -->|final text output| CM
  CM -->|Wayland checks| EY
  CM -->|spawnSync()| WFP & LFP
  CM -->|spawn()| YDT
```

**Sources:** [src/helpers/clipboard.js:825-942](), [src/helpers/whisper.js:209-221](), [src/helpers/ensureYdotool.js:86-111]()

---

## Timing and Clipboard Delays

To accommodate different platform and application processing times, delays are finely tuned for paste and clipboard restore operations:

| Platform/Mode            | Paste Delay (ms) | Restore Delay (ms) |
| ----------------------- | ---------------- | ------------------ |
| macOS (`darwin`)         | 120              | 450                |
| Windows Fast Paste       | 10               | N/A                |
| Windows NirCmd           | 30               | 500                |
| Windows PowerShell SendKeys | 40            | 500                |
| Linux Generic            | 50               | 800                |
| Linux KDE Wayland        | N/A              | 1200               |

These constants are defined in `PASTE_DELAYS` and `RESTORE_DELAYS` in `src/helpers/clipboard.js`.

---

## Setup and Permissions

### macOS

- Accessibility permission checks are cached for 5 seconds to avoid frequent permission dialogs.
- Paste commands require accessibility enabled to use native CGEvent injection or AppleScript.

### Linux Wayland

- Requires `ydotool` daemon running with access to `/dev/uinput`.
- User must be in the `input` group, and systemd user service enabled for `ydotoold`.
- Post-install scripts set udev rules and manage permissions.
- System falls back to other tools (`xdotool`, `wtype`) depending on session.

### Windows

- No special permissions are needed beyond running native binary helpers and scripts.

---

## Summary Table of Paste Strategies

| Platform | Technology              | Paste Shortcut           | Terminal Detection | Fallbacks                          |
|----------|-------------------------|-------------------------|--------------------|-----------------------------------|
| macOS    | native C (CGEvent)      | Cmd+V / Cmd+Shift+V     | N/A                | AppleScript (osascript)           |
| Windows  | native C (SendInput)    | Ctrl+V / Ctrl+Shift+V   | Window Class, Exe   | nircmd.exe, PowerShell SendKeys   |
| Linux    | native C (XTest, uinput)| Ctrl+V or Shift+Insert  | X11 Window Class   | xdotool, wtype, ydotool, portal   |
| Linux/Wayland | portal DBus, ydotool | Ctrl+V or Shift+Insert  | AT-SPI2, PID       | fallback to wl-copy, xclip, xsel  |

---

# Conclusion

OpenWhispr's Clipboard and Paste Automation system is a robust, multi-layered approach that:

- Protects and restores the user's clipboard content.
- Detects terminal emulators to choose optimal paste shortcuts.
- Leverages native binaries for platform-specific input injection.
- Uses accessibility and session information to enable editable target captures.
- Provides Linux Wayland fallbacks via portals and uinput injection.
- Handles paste timing delicately to ensure reliability.

This system is critical to delivering a smooth, reliable dictation experience regardless of user environment.

---

**Sources:**  
- [src/helpers/clipboard.js:1-310,792-940]()  
- [resources/windows-fast-paste.c:1-220]()  
- [resources/linux-fast-paste.c:1-190]()  
- [src/helpers/textEditMonitor.js:1-150]()  
- [src/helpers/selectionManager.js:1-190]()  
- [scripts/build-linux-text-monitor.js:1-215]()  
- [resources/linux-text-monitor.c:1-215]()

---

# Page: Global Hotkey System

# Global Hotkey System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/linux-key-listener.c](resources/linux-key-listener.c)
- [resources/macos-globe-listener.swift](resources/macos-globe-listener.swift)
- [scripts/build-linux-key-listener.js](scripts/build-linux-key-listener.js)
- [src/components/OnboardingFlow.tsx](src/components/OnboardingFlow.tsx)
- [src/components/ui/CopyableCommand.tsx](src/components/ui/CopyableCommand.tsx)
- [src/components/ui/HotkeyInput.tsx](src/components/ui/HotkeyInput.tsx)
- [src/components/ui/LinuxPttSetupInfo.tsx](src/components/ui/LinuxPttSetupInfo.tsx)
- [src/helpers/globeKeyManager.js](src/helpers/globeKeyManager.js)
- [src/helpers/gnomeShortcut.js](src/helpers/gnomeShortcut.js)
- [src/helpers/hotkeyList.js](src/helpers/hotkeyList.js)
- [src/helpers/hotkeyManager.js](src/helpers/hotkeyManager.js)
- [src/helpers/hyprlandShortcut.js](src/helpers/hyprlandShortcut.js)
- [src/helpers/kdeShortcut.js](src/helpers/kdeShortcut.js)
- [src/helpers/linuxKeyManager.js](src/helpers/linuxKeyManager.js)
- [src/helpers/windowsKeyManager.js](src/helpers/windowsKeyManager.js)
- [src/hooks/useHotkeyRegistration.ts](src/hooks/useHotkeyRegistration.ts)
- [src/utils/SecureCache.ts](src/utils/SecureCache.ts)
- [src/utils/formatBytes.ts](src/utils/formatBytes.ts)
- [src/utils/hotkeyValidator.ts](src/utils/hotkeyValidator.ts)
- [src/utils/hotkeys.ts](src/utils/hotkeys.ts)
- [test/helpers/correctionLearner.test.js](test/helpers/correctionLearner.test.js)
- [test/helpers/fileRetryStrategy.test.js](test/helpers/fileRetryStrategy.test.js)
- [test/helpers/formatBytes.test.js](test/helpers/formatBytes.test.js)
- [test/helpers/globeKeyManager.test.js](test/helpers/globeKeyManager.test.js)
- [test/helpers/gnomeShortcutFormat.test.js](test/helpers/gnomeShortcutFormat.test.js)
- [test/helpers/hotkeyLabels.test.js](test/helpers/hotkeyLabels.test.js)
- [test/helpers/hotkeyList.test.js](test/helpers/hotkeyList.test.js)
- [test/helpers/hotkeyValidation.test.js](test/helpers/hotkeyValidation.test.js)
- [test/helpers/hyprlandShortcut.test.js](test/helpers/hyprlandShortcut.test.js)
- [test/helpers/kdeShortcutFormat.test.js](test/helpers/kdeShortcutFormat.test.js)
- [test/helpers/nativeListenerKeys.test.js](test/helpers/nativeListenerKeys.test.js)
- [test/helpers/secureCache.test.js](test/helpers/secureCache.test.js)

</details>



The Global Hotkey System provides cross-platform keyboard shortcut registration and monitoring to activate dictation. It handles platform-specific implementations (Electron `globalShortcut`, macOS Globe key detection, Windows low-level hooks, GNOME D-Bus, KDE KGlobalAccel, and Hyprland dispatchers), activation modes (tap-to-toggle vs push-to-talk), and hotkey capture for configuration.

For clipboard automation after transcription completes, see [Clipboard and Paste Automation](5.1). For permission requests required by hotkey functionality, see [Permissions and System Integration](5.3).

---

## Architecture Overview

The hotkey system consists of a central `HotkeyManager` that coordinates with platform-specific managers and the `WindowManager` to trigger dictation based on user input.

**Diagram: Hotkey System Entity Mapping**
```mermaid
graph TB
    subgraph "Main Process Coordination"
        MainJS["main.js"]
        WinMgr["WindowManager"]
        HotkeyMgr["HotkeyManager"]
    end
    
    subgraph "Platform Implementations"
        GlobeKey["GlobeKeyManager<br/>(macos-globe-listener.swift)"]
        WinKey["WindowsKeyManager<br/>(windows-key-listener.exe)"]
        LinuxKey["LinuxKeyManager<br/>(linux-key-listener)"]
        Gnome["GnomeShortcutManager<br/>(gsettings/D-Bus)"]
        KDE["KDEShortcutManager<br/>(KGlobalAccel D-Bus)"]
        Hyprland["HyprlandShortcutManager<br/>(hyprctl/D-Bus)"]
        ElectronGS["Electron globalShortcut"]
    end
    
    subgraph "Configuration UI (Renderer)"
        HotkeyInput["HotkeyInput.tsx"]
        ActMode["ActivationModeSelector"]
        RegHook["useHotkeyRegistration.ts"]
    end
    
    MainJS --> WinMgr
    WinMgr --> HotkeyMgr
    
    HotkeyMgr --> GlobeKey
    HotkeyMgr --> WinKey
    HotkeyMgr --> LinuxKey
    HotkeyMgr --> Gnome
    HotkeyMgr --> KDE
    HotkeyMgr --> Hyprland
    HotkeyMgr --> ElectronGS
    
    RegHook --> HotkeyMgr
    HotkeyInput --> RegHook
```

Sources: [src/helpers/hotkeyManager.js:1-7](), [src/hooks/useHotkeyRegistration.ts:71-82](), [src/helpers/globeKeyManager.js:20-24]()

---

## HotkeyManager: Registration and Core Logic

`HotkeyManager` wraps Electron's `globalShortcut` API and coordinates multiple platform-specific backends. It supports named "slots" for different actions: `dictation`, `meeting`, `voiceAgent`, and `translation` [src/helpers/hotkeyManager.js:85-87]().

### Slot Registration Strategy
The manager routes registration based on the platform and the specific key combination:

1.  **Native Slots**: On GNOME, slots like `meeting`, `voiceAgent`, and `translation` are routed through `GnomeShortcutManager` to use native `gsettings` and D-Bus calls [src/helpers/hotkeyManager.js:18-22](), [src/helpers/gnomeShortcut.js:216-222]().
2.  **Modifier-Only**: Combinations like `Control+Super` (without a standard key) bypass Electron on Windows and use `WindowsKeyManager`'s low-level hooks [src/helpers/hotkeyManager.js:36-56]().
3.  **Special Keys**: Keys like `GLOBE`, `Fn`, or `MouseButton4/5` are routed to the `GlobeKeyManager` on macOS [src/helpers/hotkeyManager.js:58-64]().
4.  **Right-Side Modifiers**: Keys like `RightControl` or `RightCommand` are handled by native listeners rather than `globalShortcut` [src/helpers/hotkeyManager.js:28-34]().

### Class Properties

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `slots` | `Map` | Stores hotkey, callback, and accelerator for each action slot [src/helpers/hotkeyManager.js:85]() |
| `isListeningMode` | `boolean` | Disables triggers during UI key-binding capture [src/helpers/hotkeyManager.js:89]() |
| `FALLBACK_HOTKEYS` | `Array` | Secondary keys (F8, F9) tried if primary registration fails [src/helpers/hotkeyManager.js:13]() |

Sources: [src/helpers/hotkeyManager.js:82-117](), [src/helpers/hotkeyManager.js:12-22]()

---

## Platform-Specific Implementations

### macOS: GlobeKeyManager
Electron cannot natively detect the Globe/Fn key. `GlobeKeyManager` spawns a native Swift binary `macos-globe-listener` which uses `NSEvent.addGlobalMonitorForEvents` and `CGEvent.tapCreate` to monitor HID events [resources/macos-globe-listener.swift:62-127]().

-   **Architecture Verification**: The manager verifies the Mach-O CPU type (arm64 vs x64) of the listener binary before spawning to ensure compatibility [src/helpers/globeKeyManager.js:8-11](), [src/helpers/globeKeyManager.js:75-80]().
-   **Mouse Button Suppression**: It can suppress standard system behavior for Mouse Buttons 4 and 5 when they are used as dictation hotkeys [src/helpers/globeKeyManager.js:32-48](), [resources/macos-globe-listener.swift:53-54]().
-   **Automatic Restart**: Includes a retry mechanism for when the event tap is invalidated (e.g., after system sleep) [src/helpers/globeKeyManager.js:201-205]().

Sources: [src/helpers/globeKeyManager.js:20-58](), [resources/macos-globe-listener.swift:1-33](), [src/helpers/globeKeyManager.js:13-18]()

### Windows: WindowsKeyManager
On Windows, `WindowsKeyManager` uses a native binary that implements a keyboard hook to detect key states [src/helpers/windowsKeyManager.js:1-6]().

-   **State Detection**: Detects `READY`, `KEY_DOWN`, and `KEY_UP` via stdout from the native process [src/helpers/windowsKeyManager.js:24-45]().
-   **Binary Resolution**: Searches multiple paths including `app.asar.unpacked` to find the executable [src/helpers/windowsKeyManager.js:191-215]().

Sources: [src/helpers/windowsKeyManager.js:14-23](), [src/helpers/windowsKeyManager.js:51-84]()

### Linux: Desktop Environment Integration
Linux support is split into specialized managers to handle Wayland compositor restrictions:

1.  **GNOME (`GnomeShortcutManager`)**: Registers custom keybindings in `gsettings`. It creates a D-Bus service `com.openwhispr.App` that the shell calls when the hotkey is pressed [src/helpers/gnomeShortcut.js:4-22](), [src/helpers/gnomeShortcut.js:133-144]().
2.  **KDE (`KDEShortcutManager`)**: Connects to `org.kde.kglobalaccel` via D-Bus. It converts Electron accelerators to Qt Key Codes (e.g., `Control` -> `0x04000000`) [src/helpers/kdeShortcut.js:17-25](), [src/helpers/kdeShortcut.js:119-139]().
3.  **Hyprland (`HyprlandShortcutManager`)**: Manages keybindings for the Hyprland Wayland compositor. It uses `hyprctl` to bind keys and `dbus-send` to trigger actions. It supports both `.conf` and `.lua` Hyprland configurations [src/helpers/hyprlandShortcut.js:1-10](), [src/helpers/hyprlandShortcut.js:220-230]().
4.  **Generic (`LinuxKeyManager`)**: Uses a C binary `linux-key-listener` to monitor input events directly [src/helpers/linuxKeyManager.js:63-81](). Includes a 30-second watchdog to force a "key-up" if the hardware event is missed [src/helpers/linuxKeyManager.js:34-39]().

Sources: [src/helpers/gnomeShortcut.js:81-153](), [src/helpers/kdeShortcut.js:101-158](), [src/helpers/hyprlandShortcut.js:1-10](), [src/helpers/hyprlandShortcut.js:220-230](), [src/helpers/linuxKeyManager.js:7-16](), [scripts/build-linux-key-listener.js:14-20]()

---

## Activation Modes: Push-to-Talk vs Tap-to-Toggle

Users can select between interaction models which are then communicated to the main process via `setActivationMode` [src/components/OnboardingFlow.tsx:89-91]().

**Diagram: Push-to-Talk Sequence**
```mermaid
sequenceDiagram
    participant K as Native Listener Binary
    participant M as HotkeyManager
    participant W as WindowManager
    
    K->>M: "KEY_DOWN"
    M->>W: trigger(slot, "down")
    W->>W: startRecording()
    
    K->>M: "KEY_UP"
    M->>W: trigger(slot, "up")
    W->>W: stopRecording()
```

-   **Push-to-Talk (PTT)**: Requires the native listeners to report both down and up events. If a platform only supports "taps" (like some standard Electron globalShortcuts), the UI forces "tap" mode [src/components/OnboardingFlow.tsx:165-176]().
-   **Tap-to-Toggle**: The recording starts on the first press and stops on the second press.

Sources: [src/helpers/linuxKeyManager.js:32-52](), [src/helpers/windowsKeyManager.js:32-42](), [src/components/OnboardingFlow.tsx:165-179]()

---

## Hotkey Registration and Listening

The system provides a robust UI for users to bind their own keys via the `HotkeyInput` component and `useHotkeyRegistration` hook.

### The Registration Pipeline

1.  **Capture**: `HotkeyInput.tsx` uses a `onKeyDown` listener. It maps `e.code` (e.g., `KeyK`) to a standardized key string using the `CODE_TO_KEY` map [src/components/ui/HotkeyInput.tsx:7-129]().
2.  **Modifier Handling**: Supports complex modifiers and right-side specific modifiers (e.g., `RightControl`) [src/components/ui/HotkeyInput.tsx:221-256]().
3.  **Validation**: `hotkeyValidator.ts` checks if the combination is valid for the platform [src/hooks/useHotkeyRegistration.ts:115-117]().
4.  **IPC Request**: The renderer calls `window.electronAPI.updateHotkey(hotkey)` [src/hooks/useHotkeyRegistration.ts:132-144]().
5.  **Main Process Update**: `HotkeyManager.registerSlot` is called. If registration fails, it returns a `FailureReason` with suggested alternatives like `F8` or `Control+Super` [src/helpers/hotkeyManager.js:128-168]().

### Listening Mode
When `HotkeyManager.setListeningMode(true)` is called, the system:
-   Disables normal dictation triggers to allow the UI to capture keys without starting a recording [src/helpers/hotkeyManager.js:119-122]().

Sources: [src/components/ui/HotkeyInput.tsx:183-214](), [src/hooks/useHotkeyRegistration.ts:94-130](), [src/helpers/hotkeyManager.js:119-126]()

---

## Data Flow: UI to Native

**Diagram: Registration Data Flow**
```mermaid
graph LR
    subgraph "Renderer Process (React)"
        UI["HotkeyInput"] -- "Capture Event" --> Hook["useHotkeyRegistration"]
        Hook -- "IPC: updateHotkey" --> API["electronAPI"]
    end
    
    subgraph "Main Process (Node.js)"
        API -- "Invoke" --> HM["HotkeyManager"]
        HM -- "Route" --> Native["Platform Managers<br/>(Gnome/Win/KDE/Hyprland/Globe)"]
        Native -- "Spawn/D-Bus" --> Bin["Native Binaries / OS APIs"]
    end
```

Sources: [src/components/ui/HotkeyInput.tsx:264-280](), [src/hooks/useHotkeyRegistration.ts:144-160](), [src/helpers/hotkeyManager.js:170-210]()

---

# Page: Permissions and System Integration

# Permissions and System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/linux-system-audio-helper.c](resources/linux-system-audio-helper.c)
- [resources/linux/after-install.sh](resources/linux/after-install.sh)
- [resources/linux/after-remove.sh](resources/linux/after-remove.sh)
- [resources/nsis/installer.nsh](resources/nsis/installer.nsh)
- [scripts/build-linux-system-audio.js](scripts/build-linux-system-audio.js)
- [src/components/TitleBar.tsx](src/components/TitleBar.tsx)
- [src/components/notes/NotesOnboarding.tsx](src/components/notes/NotesOnboarding.tsx)
- [src/components/ui/PasteToolsInfo.tsx](src/components/ui/PasteToolsInfo.tsx)
- [src/components/ui/PermissionCard.tsx](src/components/ui/PermissionCard.tsx)
- [src/components/ui/PermissionsSection.tsx](src/components/ui/PermissionsSection.tsx)
- [src/components/ui/StepProgress.tsx](src/components/ui/StepProgress.tsx)
- [src/components/ui/alert.tsx](src/components/ui/alert.tsx)
- [src/helpers/autoStart.js](src/helpers/autoStart.js)
- [src/helpers/autoStartPolicy.js](src/helpers/autoStartPolicy.js)
- [src/helpers/ensureYdotool.js](src/helpers/ensureYdotool.js)
- [src/helpers/linuxAutostart.js](src/helpers/linuxAutostart.js)
- [src/helpers/linuxPortalAudioManager.js](src/helpers/linuxPortalAudioManager.js)
- [src/hooks/useClipboard.ts](src/hooks/useClipboard.ts)
- [src/hooks/usePermissions.ts](src/hooks/usePermissions.ts)
- [src/hooks/useSystemAudioPermission.ts](src/hooks/useSystemAudioPermission.ts)
- [src/hooks/useWhisper.ts](src/hooks/useWhisper.ts)
- [src/utils/snippets.ts](src/utils/snippets.ts)
- [src/utils/systemAudioAccess.ts](src/utils/systemAudioAccess.ts)
- [test/helpers/autoStartPolicy.test.js](test/helpers/autoStartPolicy.test.js)
- [test/helpers/linuxAutostart.test.js](test/helpers/linuxAutostart.test.js)
- [test/utils/snippets.test.js](test/utils/snippets.test.js)

</details>



## Purpose and Scope

This document covers OpenWhispr's system permission management, including microphone, accessibility, screen recording, and system audio permissions, application auto-start configuration, and the Linux-specific `ydotool` / `uinput` setup flow. These features enable the application to access user audio input and perform clipboard automation across different platforms.

For clipboard paste mechanics and native binaries, see [Clipboard and Paste Automation](5.1). For hotkey registration and listening, see [Global Hotkey System](5.2). For other platform-specific features like Globe key support, see [Platform-Specific Features](5.4).

---

## Permission Requirements by Platform

OpenWhispr requires different system permissions depending on the platform and features in use:

| Platform | Permission Type | Required For | Request Method |
|----------|----------------|--------------|----------------|
| macOS | Microphone | Audio recording | `systemPreferences.askForMediaAccess("microphone")` |
| macOS | Accessibility | Clipboard paste automation | System Preferences (manual) |
| macOS | Screen Recording | System audio capture | System Preferences (manual) |
| Windows | Microphone | Audio recording | Browser MediaRecorder API |
| Linux | Microphone | Audio recording | Browser MediaRecorder API |
| Linux | `uinput` Access | Wayland paste automation | `udev` rules and `input` group |
| Linux | System Audio (PipeWire) | System audio capture | `xdg-desktop-portal` |
| All | Auto-start (optional) | Launch at login | `app.setLoginItemSettings()` |

---

## Permission Architecture

### Permission Request Flow

```mermaid
graph TD
    subgraph "Renderer Process"
        usePermissions["usePermissions Hook<br/>State Management"]
        useSystemAudioPermission["useSystemAudioPermission Hook<br/>System Audio State"]
        PermissionCard["PermissionCard Component<br/>UI + Request Trigger"]
        PasteToolsInfo["PasteToolsInfo Component<br/>Linux/Win Status UI"]
        NotesOnboarding["NotesOnboarding Component<br/>System Audio Request UI"]
    end
    
    subgraph "Preload Bridge"
        electronAPI["window.electronAPI<br/>requestMicrophoneAccess<br/>openAccessibilitySettings<br/>openMicrophoneSettings<br/>checkPasteToolsAvailability<br/>checkSystemAudioAccess<br/>requestSystemAudioAccess<br/>openSystemAudioSettings"]
    end
    
    subgraph "Main Process"
        IPCHandlers["ipcHandlers.js<br/>IPC Handler Registration"]
        SystemSettings["System Settings URLs<br/>SYSTEM_SETTINGS_URLS"]
        ElectronAPIs["Electron APIs<br/>systemPreferences<br/>shell.openExternal"]
        EnsureYdotool["ensureYdotool.js<br/>Linux Diagnostic"]
        SystemAudioAccess["System Audio Access Logic<br/>macOS/Linux"]
    end
    
    subgraph "Operating System"
        MacOSPrefs["macOS System Preferences<br/>Privacy & Security"]
        WindowsSettings["Windows Settings<br/>Privacy > Microphone"]
        LinuxUinput["/dev/uinput<br/>Input Group Permissions"]
        LinuxPortal["xdg-desktop-portal<br/>Screen Recording"]
    end
    
    usePermissions --> PermissionCard [src/hooks/usePermissions.ts:105]()
    usePermissions --> PasteToolsInfo [src/hooks/usePermissions.ts:126]()
    useSystemAudioPermission --> NotesOnboarding [src/components/notes/NotesOnboarding.tsx:60-63]()
    PermissionCard --> electronAPI
    PasteToolsInfo --> electronAPI [src/components/ui/PasteToolsInfo.tsx:10]()
    NotesOnboarding --> electronAPI
    electronAPI --> IPCHandlers
    IPCHandlers --> SystemSettings
    IPCHandlers --> ElectronAPIs
    IPCHandlers --> EnsureYdotool [src/helpers/ensureYdotool.js:86]()
    IPCHandlers --> SystemAudioAccess
    ElectronAPIs --> MacOSPrefs
    ElectronAPIs --> WindowsSettings
    EnsureYdotool --> LinuxUinput [src/helpers/ensureYdotool.js:51]()
    SystemAudioAccess --> MacOSPrefs
    SystemAudioAccess --> LinuxPortal
```

Sources: [src/hooks/usePermissions.ts:105-128](), [src/helpers/ensureYdotool.js:86-90](), [src/components/ui/PermissionCard.tsx:5-25](), [src/components/ui/PasteToolsInfo.tsx:1-17](), [src/hooks/useSystemAudioPermission.ts:6-104](), [src/components/notes/NotesOnboarding.tsx:60-63]()

---

## Microphone Permission

### macOS-Specific Request
On macOS, microphone access is controlled by the operating system's privacy framework. The `usePermissions` hook invokes `window.electronAPI.requestMicrophoneAccess` which triggers the system permission dialog [src/hooks/usePermissions.ts:191-193](). This relies on the macOS hardened runtime requirement where the main-process must prompt before `getUserMedia` works in the renderer [src/hooks/usePermissions.ts:191-192]().

### Permission State Management
The `usePermissions` hook tracks state using `useLocalStorage` to persist status across sessions [src/hooks/usePermissions.ts:109-116](). It provides:
- `micPermissionGranted`: Boolean indicating access status [src/hooks/usePermissions.ts:109]().
- `requestMicPermission`: Triggers `navigator.mediaDevices.getUserMedia` to prompt the user [src/hooks/usePermissions.ts:172-205]().
- `micPermissionError`: Uses `describeMicError` to provide platform-specific troubleshooting strings (e.g., path to Windows Microphone settings) [src/hooks/usePermissions.ts:73-103]().

Sources: [src/hooks/usePermissions.ts:73-103](), [src/hooks/usePermissions.ts:109-116](), [src/hooks/usePermissions.ts:172-205]()

---

## Accessibility Permission (macOS)

### Purpose and Requirement
macOS requires Accessibility permission for applications to simulate keyboard input. OpenWhispr uses this for its `macos-fast-paste` strategy.

### Implementation and Polling
Since macOS does not provide a programmatic "request" API for accessibility, the `usePermissions` hook implements a polling mechanism when the troubleshooting mode is active [src/hooks/usePermissions.ts:128-129](). It uses `window.electronAPI.checkAccessibilityPermission` to check status [src/hooks/usePermissions.ts:211-215]().

### System Settings Integration
The `openAccessibilitySettings` helper opens the system privacy pane directly to the Accessibility section [src/hooks/usePermissions.ts:162-165]().

Sources: [src/hooks/usePermissions.ts:128-129](), [src/hooks/usePermissions.ts:211-215](), [src/hooks/usePermissions.ts:162-165]()

---

## System Audio and Screen Recording Permissions

OpenWhispr can capture system audio for features like meeting recording. This requires platform-specific permissions.

### `useSystemAudioPermission` Hook
The `useSystemAudioPermission` hook [src/hooks/useSystemAudioPermission.ts:6-104]() manages the state and requests for system audio access.
- It checks the current access status using `window.electronAPI.checkSystemAudioAccess` [src/hooks/useSystemAudioPermission.ts:17-18]().
- It provides a `request` function to initiate the permission flow, which might involve showing a system prompt or opening settings [src/hooks/useSystemAudioPermission.ts:40-72]().
- On macOS, this typically involves Screen Recording permission.
- On Linux, it leverages `xdg-desktop-portal` for screen sharing, which includes system audio.

### UI Integration
The `NotesOnboarding` component uses `useSystemAudioPermission` to guide users through granting system audio access, especially for features like meeting recording [src/components/notes/NotesOnboarding.tsx:60-76]().

Sources: [src/hooks/useSystemAudioPermission.ts:6-104](), [src/hooks/useSystemAudioPermission.ts:17-18](), [src/hooks/useSystemAudioPermission.ts:40-72](), [src/components/notes/NotesOnboarding.tsx:60-76]()

---

## Linux `ydotool` and `uinput` Integration

On Linux Wayland, OpenWhispr requires `ydotool` to simulate keyboard input for paste automation. This requires specific system-level permissions for the `/dev/uinput` device.

### Diagnostic Flow (`ensureYdotool.js`)
The `ensureYdotool` helper performs a multi-point check to verify the environment [src/helpers/ensureYdotool.js:86-111]():
1. **Binary Check**: Verifies `ydotool` and `ydotoold` are in the PATH [src/helpers/ensureYdotool.js:94-95]().
2. **Daemon Status**: Checks if the `ydotoold` systemd user service is active [src/helpers/ensureYdotool.js:18-40]().
3. **Device Access**: Checks if `/dev/uinput` is writable by the current user [src/helpers/ensureYdotool.js:51-58]().
4. **Group Membership**: Checks if the user is in the `input` group [src/helpers/ensureYdotool.js:77-84]().

### Automated Setup (`after-install.sh`)
The post-installation script for `.deb` and `.rpm` packages attempts to automate this setup:
- **chrome-sandbox permissions**: Sets SUID bit on `chrome-sandbox` for Electron's sandboxing [resources/linux/after-install.sh:8-18]().
- **udev Rule**: Creates `/etc/udev/rules.d/70-uinput.rules` to grant the `input` group access to `uinput` [resources/linux/after-install.sh:29-34]().
- **Group Assignment**: Adds the installing user to the `input` group [resources/linux/after-install.sh:46-49]().
- **Systemd Service**: Installs and enables a systemd user service for `ydotoold` [resources/linux/after-install.sh:53-96]().

### UI Integration (`PasteToolsInfo.tsx`)
The `PasteToolsInfo` component provides users with copy-pasteable terminal commands if the diagnostic fails [src/components/ui/PasteToolsInfo.tsx:95-170](). It distinguishes between `wtype` (Wayland native) and `xdotool` (X11/XWayland) recommendations [src/components/ui/PasteToolsInfo.tsx:119-149]().

Sources: [src/helpers/ensureYdotool.js:18-58](), [resources/linux/after-install.sh:8-96](), [src/components/ui/PasteToolsInfo.tsx:95-170]()

---

## Auto-Start Configuration

OpenWhispr can be configured to launch automatically when the user logs in.

### `autoStart.js` Helper
The `autoStart.js` helper module in the main process manages auto-start settings.
- `enableAutoStart()`: Configures the application to start on login. On macOS and Windows, this uses Electron's `app.setLoginItemSettings` [src/helpers/autoStart.js:10-12](). On Linux, it creates a `.desktop` file in `~/.config/autostart/` [src/helpers/autoStart.js:14-29]().
- `disableAutoStart()`: Removes the auto-start configuration [src/helpers/autoStart.js:31-44]().
- `getAutoStartStatus()`: Checks if auto-start is currently enabled [src/helpers/autoStart.js:46-58]().

### Policy Integration
The `autoStartPolicy.js` module integrates auto-start with enterprise policies, allowing administrators to enforce or restrict auto-start behavior [src/helpers/autoStartPolicy.js:1-20]().

Sources: [src/helpers/autoStart.js:10-58](), [src/helpers/autoStartPolicy.js:1-20]()

---

## Installer Post-Install Scripts

OpenWhispr uses platform-specific scripts to perform necessary system integrations during installation.

### Linux (`resources/linux/after-install.sh`)
This script, executed after `.deb` or `.rpm` package installation, handles:
- Setting SUID bit for `chrome-sandbox` [resources/linux/after-install.sh:8-18]().
- Creating `udev` rules for `/dev/uinput` [resources/linux/after-install.sh:29-34]().
- Adding the installing user to the `input` group [resources/linux/after-install.sh:46-49]().
- Installing and enabling the `ydotoold` systemd user service [resources/linux/after-install.sh:53-96]().

### Linux Post-Remove (`resources/linux/after-remove.sh`)
This script cleans up cached models upon package removal, ensuring user data is not left behind [resources/linux/after-remove.sh:30-40]().

### Windows (NSIS Installer)
The NSIS installer script (`resources/nsis/installer.nsh`) handles Windows-specific post-installation tasks, though details are not provided in the given snippets.

Sources: [resources/linux/after-install.sh:8-96](), [resources/linux/after-remove.sh:30-40]()

---

## Permission UI Components

### PermissionCard
A reusable component used in onboarding and settings to show status and a "Grant Access" button [src/components/ui/PermissionCard.tsx:5-25](). It uses the `Check` icon for granted states and the provided `LucideIcon` for pending states [src/components/ui/PermissionCard.tsx:45-50]().

### StepProgress
Used during onboarding to visualize the permission acquisition sequence [src/components/ui/StepProgress.tsx:15-73](). It indicates active, completed (with a `Check` icon), and pending steps [src/components/ui/StepProgress.tsx:34-48]().

Sources: [src/components/ui/PermissionCard.tsx:5-76](), [src/components/ui/StepProgress.tsx:15-73]()

---

## Summary Table: System Integration Points

| Feature | Code Entity | Platform | Mechanism |
|---------|-------------|----------|-----------|
| **Mic Access** | `requestMicPermission` | macOS | `systemPreferences.askForMediaAccess` |
| **Accessibility** | `checkAccessibilityPermission` | macOS | `systemPreferences.isTrusted()` |
| **System Audio** | `useSystemAudioPermission` | macOS, Linux | macOS Screen Recording, Linux `xdg-desktop-portal` |
| **Wayland Paste** | `ensureYdotool` | Linux | `/dev/uinput` + `ydotoold` |
| **Paste Diagnostics** | `checkPasteToolsAvailability` | All | `ipcRenderer.invoke` to main process |
| **Whisper Check** | `useWhisper` | All | Binary existence and execution check |
| **Auto-Start** | `autoStart.js` | All | Electron `app.setLoginItemSettings`, `.desktop` file |

Sources: [src/hooks/usePermissions.ts:17-23](), [src/helpers/ensureYdotool.js:188-200](), [src/hooks/useWhisper.ts:10-36](), [src/hooks/useSystemAudioPermission.ts:6-104](), [src/helpers/autoStart.js:10-58]()

---

# Page: Platform-Specific Features

# Platform-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-windows-system-audio-helper.yml](.github/workflows/build-windows-system-audio-helper.yml)
- [resources/macos-media-remote.swift](resources/macos-media-remote.swift)
- [resources/mediaremote-adapter/LICENSE](resources/mediaremote-adapter/LICENSE)
- [resources/mediaremote-adapter/VERSION](resources/mediaremote-adapter/VERSION)
- [resources/mediaremote-adapter/bin/mediaremote-adapter.pl](resources/mediaremote-adapter/bin/mediaremote-adapter.pl)
- [resources/mediaremote-adapter/include/MediaRemoteAdapter.h](resources/mediaremote-adapter/include/MediaRemoteAdapter.h)
- [resources/mediaremote-adapter/src/adapter/env.h](resources/mediaremote-adapter/src/adapter/env.h)
- [resources/mediaremote-adapter/src/adapter/env.m](resources/mediaremote-adapter/src/adapter/env.m)
- [resources/mediaremote-adapter/src/adapter/get.h](resources/mediaremote-adapter/src/adapter/get.h)
- [resources/mediaremote-adapter/src/adapter/get.m](resources/mediaremote-adapter/src/adapter/get.m)
- [resources/windows-system-audio-helper.c](resources/windows-system-audio-helper.c)
- [scripts/build-media-remote.js](scripts/build-media-remote.js)
- [scripts/download-windows-system-audio-helper.js](scripts/download-windows-system-audio-helper.js)
- [scripts/verify-macos-parakeet.js](scripts/verify-macos-parakeet.js)
- [src/helpers/audioTapManager.js](src/helpers/audioTapManager.js)
- [src/helpers/mediaPlayer.js](src/helpers/mediaPlayer.js)
- [src/helpers/parakeetCapability.js](src/helpers/parakeetCapability.js)
- [src/utils/process.js](src/utils/process.js)
- [test/helpers/meetingStreamingWiring.test.js](test/helpers/meetingStreamingWiring.test.js)
- [test/helpers/parakeetCapability.test.js](test/helpers/parakeetCapability.test.js)
- [test/helpers/parakeetDeploymentTarget.test.js](test/helpers/parakeetDeploymentTarget.test.js)
- [test/helpers/transcriptionModelDownloadStatus.test.js](test/helpers/transcriptionModelDownloadStatus.test.js)
- [test/stores/meetingRecordingStoreSystemAudioDegraded.test.js](test/stores/meetingRecordingStoreSystemAudioDegraded.test.js)

</details>



This page documents platform-specific implementations and workarounds that enable OpenWhispr to function correctly across macOS, Windows, and Linux. These features address unique characteristics of each operating system, including native input handling, audio capture, meeting detection, and system integration patterns.

For general hotkey handling and registration, see [Global Hotkey System](5.2). For clipboard integration, see [Clipboard and Paste Automation](5.1). For permission management, see [Permissions and System Integration](5.3).

---

## Platform Detection and Initialization

OpenWhispr detects the runtime platform and applies platform-specific configuration during application startup. The main process configures command-line switches, environment paths, and native feature flags before creating windows.

```mermaid
graph TB
    subgraph "Application Startup (main.js)"
        AppStart["app.whenReady()"]
        PlatformDetect["process.platform detection"]
        
        subgraph "Linux Configuration"
            LinuxTransparent["--enable-transparent-visuals"]
            LinuxGPU["--disable-gpu-compositing"]
            WaylandCheck["XDG_SESSION_TYPE === 'wayland'"]
            WaylandFlags["Ozone platform flags"]
            CompositorDelay["300ms compositor delay"]
        end
        
        subgraph "Windows Configuration"
            WinAppID["setAppUserModelId()"]
            SafeTempSetup["Safe temp directory"]
        end
        
        subgraph "macOS Configuration"
            MacPaths["Setup production PATH"]
            DockName["app.setName('OpenWhispr')"]
            ActivationPolicy["app.setActivationPolicy('regular')"]
        end
    end
    
    AppStart --> PlatformDetect
    
    PlatformDetect -->|"linux"| LinuxTransparent
    LinuxTransparent --> LinuxGPU
    LinuxGPU --> WaylandCheck
    WaylandCheck -->|"wayland"| WaylandFlags
    WaylandCheck --> CompositorDelay
    
    PlatformDetect -->|"win32"| WinAppID
    WinAppID --> SafeTempSetup
    
    PlatformDetect -->|"darwin"| MacPaths
    MacPaths --> DockName
    DockName --> ActivationPolicy
```

**Sources:** `main.js` configuration logic for Linux [scripts/run-electron.js:28-40](), Windows initialization [scripts/build-windows-key-listener.js:17-21](), and macOS specific Swift builds [scripts/build-media-remote.js:8-11]().

---

## macOS-Specific Features

### CoreAudio Tap (System Audio Capture)

For macOS 14.2+, OpenWhispr uses a native Swift binary `macos-audio-tap` to capture system audio for meeting recording and diarization. This implementation creates a `CATapDescription` and an aggregate device to route system output back into the application as an input stream.

```mermaid
graph TD
    subgraph "AudioTapManager (Node.js)"
        ATM["AudioTapManager"]
        SpawnTap["spawn('macos-audio-tap')"]
        OnChunk["onChunk(chunk)"]
    end

    subgraph "Native Binary (Swift)"
        TapDesc["CATapDescription"]
        AggDev["AudioHardwareCreateAggregateDevice"]
        IOProc["AudioDeviceCreateIOProcIDWithBlock"]
        Converter["AVAudioConverter (Source -> 16kHz PCM)"]
    end

    ATM --> SpawnTap
    SpawnTap --> TapDesc
    TapDesc --> AggDev
    AggDev --> IOProc
    IOProc --> Converter
    Converter -->|"stdout"| OnChunk
```

The `AudioTapManager` handles binary resolution, permission state persistence in `.system-audio-permission`, and architecture verification to prevent x64/arm64 mismatches [src/helpers/audioTapManager.js:37-130](). It requires macOS 14.2 or later to function [src/helpers/audioTapManager.js:30-33]().

**Sources:** [src/helpers/audioTapManager.js:37-130](), [src/helpers/audioTapManager.js:30-33]().

### Globe Key Listener Architecture

macOS provides a Globe (Fn) key that OpenWhispr supports as a hotkey option. Since Electron's `globalShortcut` API cannot detect the Globe key, OpenWhispr uses a native Swift binary (`macos-globe-listener`) that communicates via stdout [resources/macos-globe-listener.swift:30-33]().

| Event String | Trigger | Handler |
|-------------|---------|---------|
| `FN_DOWN` | Globe key pressed | `emit('globe-down')` [src/helpers/globeKeyManager.js:122-124]() |
| `FN_UP` | Globe key released | `emit('globe-up')` [src/helpers/globeKeyManager.js:124-126]() |
| `RIGHT_MOD_DOWN:RightOption` | Right modifier pressed | `emit('right-modifier-down', 'RightOption')` [src/helpers/globeKeyManager.js:126-130]() |

The `GlobeKeyManager` class manages the lifecycle of this process, including automatic restarts after sleep/wake cycles [src/helpers/globeKeyManager.js:201-206]().

**Sources:** [src/helpers/globeKeyManager.js:20-153](), [resources/macos-globe-listener.swift:94-127](), [src/utils/hotkeys.ts:8-10]().

### Media Remote Control

OpenWhispr can pause/resume system media during dictation using `macos-media-remote.swift`. This helper posts a media play/pause `NSEvent` (specifically `NSEventSubtypeMediaKey` / `NX_KEYTYPE_PLAY`) which media applications like Spotify or Music listen for [resources/macos-media-remote.swift:23-37]().

The `MediaPlayer` class in the main process manages the lifecycle of this helper. It first attempts to use a vendored `mediaremote-adapter` (loaded via `/usr/bin/perl` for state-aware control) and falls back to `macos-media-remote` if the adapter is unavailable [src/helpers/mediaPlayer.js:143-147](). The `_resolveMediaRemoteAdapter` method determines the paths for the Perl script and the `MediaRemoteAdapter.framework` [src/helpers/mediaPlayer.js:143-185]().

```mermaid
graph TD
    subgraph "Main Process (MediaPlayer)"
        MP["MediaPlayer.pauseMedia()"]
        ResolveAdapter["_resolveMediaRemoteAdapter()"]
        CallAdapter["spawn(perl, [script, framework, 'pause'])"]
        CallSwiftHelper["spawn('macos-media-remote', ['--media-key-toggle'])"]
    end

    subgraph "macOS System"
        PerlAdapter["/usr/bin/perl mediaremote-adapter.pl"]
        MediaRemoteFramework["MediaRemoteAdapter.framework"]
        SwiftHelper["macos-media-remote"]
        NSEventPost["NSEvent.otherEvent(with: .systemDefined, subtype: MediaKey)"]
        SystemMediaApps["Spotify, Music, Browser Tabs"]
    end

    MP --> ResolveAdapter
    ResolveAdapter -->|"Adapter found"| CallAdapter
    CallAdapter --> PerlAdapter
    PerlAdapter --> MediaRemoteFramework
    MediaRemoteFramework --> SystemMediaApps

    ResolveAdapter -->|"Adapter not found"| CallSwiftHelper
    CallSwiftHelper --> SwiftHelper
    SwiftHelper --> NSEventPost
    NSEventPost --> SystemMediaApps
```
**Sources:** [resources/macos-media-remote.swift:23-54](), [scripts/build-media-remote.js:1-11](), [src/helpers/mediaPlayer.js:143-185](), [src/helpers/mediaPlayer.js:116-141]().

---

## Windows-Specific Features

### Native Key Hook System

Windows requires native hooks to detect key-up events for push-to-talk functionality. OpenWhispr uses a C-based low-level keyboard hook (`windows-key-listener.c`) to detect `WM_KEYDOWN` and `WM_KEYUP` events [resources/windows-key-listener.c:18-20]().

```mermaid
graph TB
    subgraph "Native Binary (windows-key-listener.exe)"
        WinKeyHook["SetWindowsHookEx (WH_KEYBOARD_LL)"]
        SyncState["SyncModifierState()"]
        StdoutEmit["stdout: KEY_DOWN / KEY_UP"]
    end
    
    subgraph "Main Process"
        WKM["WindowsKeyManager"]
        PTT["Push-to-Talk Logic"]
    end
    
    WinKeyHook --> SyncState
    SyncState --> StdoutEmit
    StdoutEmit --> WKM
    WKM --> PTT
```

The listener performs a `SyncModifierState` check using `GetAsyncKeyState` to correct stale states caused by missed events (e.g., system locks) [resources/windows-key-listener.c:87-98]().

**Sources:** [resources/windows-key-listener.c:1-107](), [scripts/build-windows-key-listener.js:13-26]().

### Windows System Audio Helper

For system audio capture on Windows, OpenWhispr uses a native C helper (`windows-system-audio-helper.c`). This helper leverages WASAPI process loopback (available on Windows 10 2004+) to capture audio from all applications on all render endpoints, while excluding OpenWhispr's own process tree [resources/windows-system-audio-helper.c:1-10]().

The helper streams raw PCM audio to stdout and emits JSON events to stderr for status updates (start, warning, error) [resources/windows-system-audio-helper.c:11-18](). It also injects silence to maintain a continuous output timeline when no audio is playing [resources/windows-system-audio-helper.c:18-20]().

A critical feature is its ability to detect if it's capturing silence despite system audio playing (e.g., due to a broken capture). If this occurs, it emits a `capture_silent` warning, prompting the main process to degrade to a renderer-based loopback [test/helpers/meetingStreamingWiring.test.js:58-61]().

```mermaid
graph TD
    subgraph "Main Process"
        StartCapture["startManagedMeetingSystemAudio()"]
        HandleStderr["stderr listener"]
        DegradeToRenderer["degradeMeetingSystemAudioToLoopback()"]
    end

    subgraph "Native Binary (windows-system-audio-helper.exe)"
        WASAPIInit["CoInitializeEx(), IMMDeviceEnumerator"]
        ActivateAudio["ActivateAudioInterfaceAsync()"]
        ProcessLoopback["AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK"]
        ExcludePID["PROCESS_LOOPBACK_MODE_EXCLUDE_TARGET_PROCESS_TREE"]
        CaptureLoop["IAudioCaptureClient.GetBuffer()"]
        StdoutPCM["stdout: raw PCM"]
        StderrEvents["stderr: JSON events (start, warning, error)"]
        SilenceInjection["Inject silence if no audio"]
        CaptureSilentDetection["Detect 'capture_silent' condition"]
    end

    subgraph "Renderer Process"
        ChromiumLoopback["navigator.mediaDevices.getDisplayMedia()"]
    end

    StartCapture --> WASAPIInit
    WASAPIInit --> ActivateAudio
    ActivateAudio --> ProcessLoopback
    ActivateAudio --> ExcludePID
    ActivateAudio --> CaptureLoop
    CaptureLoop --> StdoutPCM
    CaptureLoop --> StderrEvents
    CaptureLoop --> SilenceInjection
    CaptureLoop --> CaptureSilentDetection

    StderrEvents --> HandleStderr
    CaptureSilentDetection -->|"capture_silent"| DegradeToRenderer
    DegradeToRenderer --> ChromiumLoopback
```
**Sources:** [resources/windows-system-audio-helper.c:1-162](), [test/helpers/meetingStreamingWiring.test.js:58-85](), [test/stores/meetingRecordingStoreSystemAudioDegraded.test.js:86-109]().

### Safe Temp Directory Handling

Many native binaries fail when temp paths contain spaces or non-ASCII characters. OpenWhispr handles safe temp directory resolution to ensure compatibility with Whisper and FFmpeg binaries.

**Sources:** [src/helpers/safeTempDir.js:1-43](), [src/helpers/whisperServer.js:214-218]().

---

## Linux-Specific Features

### Wayland & D-Bus Integration

On Linux, OpenWhispr detects the session type to enable Wayland-specific optimizations. For KDE and GNOME Wayland, the application forces XWayland via the `--ozone-platform=x11` flag to ensure `globalShortcut` and window positioning work correctly [scripts/run-electron.js:30-40]().

**Sources:** [scripts/run-electron.js:28-45](), [src/utils/hotkeyValidator.ts:170-247]().

---

## Platform Capability Matrix

| Feature | macOS | Windows | Linux | Implementation |
|---------|-------|---------|-------|----------------|
| **Globe/Fn Key** | ✅ | ❌ | ❌ | `macos-globe-listener` [src/utils/hotkeys.ts:8-10]() |
| **System Audio Tap** | ✅ (14.2+) | ✅ (Win 10 2004+) | ❌ | `macos-audio-tap` [src/helpers/audioTapManager.js:30-33]() / `windows-system-audio-helper` [resources/windows-system-audio-helper.c:1-10]() |
| **Native PTT Hook** | ✅ | ✅ | ✅ | `windows-key-listener` / D-Bus |
| **Media Remote** | ✅ | ❌ | ❌ | `macos-media-remote` [resources/macos-media-remote.swift:17-21]() |
| **XWayland Force** | ❌ | ❌ | ✅ | `run-electron.js` [scripts/run-electron.js:30-40]() |

**Sources:** [src/helpers/audioTapManager.js:30-33](), [src/helpers/globeKeyManager.js:20-24](), [scripts/run-electron.js:30-40](), [resources/windows-key-listener.c:1-12](), [resources/windows-system-audio-helper.c:1-10]().

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ControlPanel.tsx](src/components/ControlPanel.tsx)
- [src/components/chat/ChatInput.tsx](src/components/chat/ChatInput.tsx)
- [src/components/chat/ChatMessage.tsx](src/components/chat/ChatMessage.tsx)
- [src/components/chat/ChatView.tsx](src/components/chat/ChatView.tsx)
- [src/components/chat/ConversationList.tsx](src/components/chat/ConversationList.tsx)
- [src/components/chat/types.ts](src/components/chat/types.ts)
- [src/index.css](src/index.css)

</details>



This document covers OpenWhispr's React-based user interface layer running in the Electron renderer process. It details the primary UI windows, component structure, state management patterns, and interaction with the main process via IPC.

## UI Architecture Overview

OpenWhispr implements a multi-window interface using React components that communicate with the Electron main process through the `window.electronAPI` bridge. The UI consists of several key areas:

1.  **Dictation Panel** (`App.jsx`) — A minimal, floating overlay with a microphone button.
2.  **Control Panel** (`ControlPanel.tsx`) — A full history management and workspace window.
3.  **Notes Workspace** (`PersonalNotesView.tsx`) — An integrated environment for AI-powered note-taking.
4.  **Chat Interface** (`ChatView.tsx`) — A conversation-based agent interaction window.
5.  **Settings Page** (`SettingsPage.tsx`) — A comprehensive multi-section configuration interface.

### System Integration Diagram
The following diagram bridges the high-level UI components to their underlying React hooks and service entities.

```mermaid
graph TB
    subgraph "Renderer Process"
        Main["main.jsx<br/>React Root"]
        
        subgraph "Primary Windows"
            AppJSX["App.jsx<br/>Dictation Panel"]
            ControlPanel["ControlPanel.tsx<br/>History & Workspace"]
        end
        
        subgraph "Workspace Views"
            NotesView["PersonalNotesView.tsx<br/>Notes & Folders"]
            ChatView["ChatView.tsx<br/>Agent Interface"]
            HistoryView["HistoryView.tsx<br/>Transcription Log"]
        end
        
        subgraph "Settings & Onboarding"
            SettingsPage["SettingsPage.tsx<br/>Configuration UI"]
            OnboardingFlow["OnboardingFlow.tsx<br/>First-run Setup"]
        end
    end
    
    subgraph "State Management (Zustand)"
        useSettingsStore["useSettingsStore<br/>Global Config"]
        useTranscriptionStore["useTranscriptionStore<br/>Local DB Cache"]
    end
    
    subgraph "Core Hooks & Helpers"
        useAudioRecording["useAudioRecording<br/>Recording FSM"]
        AudioManager["AudioManager.js<br/>Audio Pipeline"]
        useChatPersistence["useChatPersistence<br/>Conversation DB"]
        useChatStreaming["useChatStreaming<br/>AI Stream Management"]
    end
    
    Main --> AppJSX
    Main --> ControlPanel
    ControlPanel --> NotesView
    ControlPanel --> ChatView
    ControlPanel --> HistoryView
    ControlPanel --> SettingsPage
    
    AppJSX --> useAudioRecording
    useAudioRecording --> AudioManager
    ChatView --> useChatPersistence
    ChatView --> useChatStreaming
    SettingsPage --> useSettingsStore
```

**Sources:**
- [src/App.jsx:80-210]()
- [src/components/chat/ChatView.tsx:30-183]()
- [src/hooks/useAudioRecording.js:10-190]()
- [src/helpers/audioManager.js:114-162]()

## Child Pages

For detailed documentation on specific UI areas, see the following pages:

*   **[Dictation Panel and Floating UI](#6.1)** — Covers the floating microphone button states, `VoiceWaveIndicator` animations, and window interactivity logic in `App.jsx`.
*   **[Control Panel and Transcription History](#6.2)** — Details the `ControlPanel.tsx` layout, the `HistoryView` for managing past transcriptions, and usage limit notifications.
*   **[Settings Pages and Configuration UI](#6.3)** — Explains the structure of `SettingsPage.tsx`, including sections for Transcription, AI Models, and Developer settings.
*   **[Onboarding Flow](#6.4)** — Documents the `OnboardingFlow.tsx` multi-step wizard for new users, covering permissions and model setup.
*   **[Model Selection UI](#6.5)** — Describes components like `TranscriptionModelPicker` and `ReasoningModelSelector` used for selecting local vs cloud providers.
*   **[React Hooks and State Management](#6.6)** — Deep dive into custom hooks like `useAudioRecording` and Zustand stores like `useSettingsStore`.
*   **[Notes Workspace](#6.7)** — Documents the `PersonalNotesView`, folder management, and the `NoteEditor` with AI-powered custom actions.
*   **[Chat Interface](#6.8)** — Detailed view of `ChatView.tsx`, `ChatInput.tsx`, and the tool-calling UI for agent interactions.

## Core UI Components

### Dictation Panel (App.jsx)
The Dictation Panel is a frameless overlay that provides immediate feedback during voice capture. It uses the `useAudioRecording` hook to manage the state machine between `idle`, `recording`, and `processing`. It also handles "click-through" logic via `setWindowInteractivity` to ensure the overlay doesn't block background apps when inactive.

**Sources:**
- [src/App.jsx:80-105]()
- [src/App.jsx:167-173]()
- [src/hooks/useAudioRecording.js:88-97]()

### Chat Interface
The Chat Interface (`ChatView.tsx`) provides a robust environment for interacting with AI agents. It integrates tool execution feedback (e.g., `create_note`, `update_note`) directly into the message stream via `ToolCallStep`. The `ConversationList` component manages the display of historical chat sessions, supporting virtualization for performance.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ChatInput` | Handles text input, recording status, and stream cancellation. | [src/components/chat/ChatInput.tsx:56-64]() |
| `ChatMessage` | Renders user/assistant messages and tool execution steps. | [src/components/chat/ChatMessage.tsx:170-174]() |
| `ToolCallStep` | Visualizes the status of active tools (e.g., `create_note`, `web_search`). | [src/components/chat/ChatMessage.tsx:27-127]() |
| `ConversationList` | Manages historical chat sessions with virtualization. | [src/components/chat/ConversationList.tsx:61-68]() |

**Sources:**
- [src/components/chat/ChatView.tsx:30-183]()
- [src/components/chat/ChatMessage.tsx:27-127]()
- [src/components/chat/ChatInput.tsx:72-77]()
- [src/components/chat/ConversationList.tsx:128-133]()

## Theme and Styling
The UI uses Tailwind CSS v4 with a custom theme defined in `index.css`. It features a "Charcoal" dark mode hierarchy and a "Parchment" light mode.

### Styling Entity Map
The following diagram maps the CSS variables and theme configurations to the UI rendering stack.

```mermaid
graph LR
    subgraph "Design Tokens (index.css)"
        Colors["Colors<br/>--color-primary<br/>--color-surface-0 to 3"]
        Radius["Radius<br/>--radius-sm to xl"]
        Shadows["Shadows<br/>--shadow-metallic-dark<br/>--shadow-elevated"]
    end
    
    subgraph "UI Framework"
        Tailwind["Tailwind CSS v4"]
        Lucide["Lucide React Icons"]
    end
    
    subgraph "React Components"
        VoiceWave["LiveWaveform<br/>ChatInput.tsx"]
        ProcessingInd["ProcessingIndicator<br/>ChatInput.tsx"]
    end
    
    Colors --> Tailwind
    Radius --> Tailwind
    Shadows --> Tailwind
    Tailwind --> VoiceWave
    Tailwind --> ProcessingInd
```

**Sources:**
- [src/index.css:5-136]()
- [src/components/chat/ChatInput.tsx:152-156]()
- [src/components/chat/ChatInput.tsx:36-53]()

## State Management Patterns

The UI utilizes a hybrid state management approach:

*   **Zustand**: Used for global application settings (`useSettingsStore`) and transcription history caching.
*   **Custom Hooks**: Domain-specific logic like audio recording (`useAudioRecording`) or chat persistence (`useChatPersistence`).
*   **IPC Bridge**: `window.electronAPI` is used to sync renderer state with the main process (e.g., saving API keys via `getOpenAIKey` or `getCleanupCustomKey`).

**Sources:**
- [src/hooks/useAudioRecording.js:85-190]()
- [src/services/ReasoningService.ts:64-110]()
- [src/stores/settingsStore.ts:13-13]() (referenced by [src/helpers/audioManager.js:13-13]())

---

# Page: Dictation Panel and Floating UI

# Dictation Panel and Floating UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/components/dictation/PillWaveform.tsx](src/components/dictation/PillWaveform.tsx)
- [src/components/dictation/VoicePill.tsx](src/components/dictation/VoicePill.tsx)
- [src/components/dictation/waveformMath.ts](src/components/dictation/waveformMath.ts)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/voicePillPresentation.js](src/helpers/voicePillPresentation.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [test/helpers/voicePillPresentation.test.js](test/helpers/voicePillPresentation.test.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



This document describes the dictation overlay window (main window) and its floating microphone button UI. This includes the visual states, interactivity modes, auto-hide behavior, audio feedback system, and integration with the window management layer.

For information about the control panel window and settings UI, see **6.2 Control Panel and Transcription History**. For window lifecycle and positioning logic, see **2.2 Window Management System**.

---

## Overview

The dictation panel is a small, transparent, always-on-top overlay window that displays a floating microphone button. It serves as the primary entry point for voice dictation, providing visual feedback during recording and processing, and automatically managing its visibility and interactivity based on user actions.

The system consists of:
- **Main Window**: A frameless, transparent Electron window with dynamic sizing.
- **App.jsx Component**: React-based UI displaying the microphone button and controls [src/App.jsx:56-760]().
- **WindowManager**: Controls window lifecycle, positioning, and interactivity in the main process [src/helpers/windowManager.js:47-116]().
- **AudioManager**: Manages recording state via the `useAudioRecording` hook [src/App.jsx:9]().
- **Transcription Preview Overlay**: A separate floating window for real-time transcription feedback.

---

## Window Architecture and Lifecycle

### Window Configuration

The main window is configured as a transparent overlay. Its behavior (always-on-top, visibility on workspaces) is platform-specific to ensure it remains accessible even over underlying applications.

```mermaid
graph TD
    subgraph "Main Process (Electron)"
        WinMgr["WindowManager"]
        WinConfig["MAIN_WINDOW_CONFIG"]
        AppChannel["APP_CHANNEL (main.js)"]
        PlatformSpecific["Platform-specific Switches (main.js)"]
    end
    
    subgraph "Window Properties"
        Size["Base Size: 96×96px<br/>Transparent: true<br/>Frame: false"]
        Position["Bottom-right corner (configurable)"]
        Behavior["Always-on-top<br/>Skip taskbar<br/>Click-through when idle"]
    end
    
    subgraph "Renderer Process (React)"
        AppJSX["App.jsx"]
        UseAudio["useAudioRecording (Hook)"]
        VoicePill["VoicePill (Component)"]
    end
    
    WinMgr --> WinConfig
    WinConfig --> Size
    WinConfig --> Position
    WinConfig --> Behavior
    WinMgr --> AppJSX
    AppJSX --> UseAudio
    AppJSX --> VoicePill
    AppChannel --> PlatformSpecific
    PlatformSpecific --> Behavior
```

**Sources:** [src/App.jsx:56-760](), [src/helpers/windowManager.js:47-116](), [main.js:81-115]()

### Dynamic Resizing and Interactivity

The main window resizes based on UI state (e.g., when a toast notification or menu is visible). It also manages mouse click-through behavior to avoid interfering with underlying apps when idle.

| Size Key | Dimensions | Use Case |
|----------|-----------|----------|
| `BASE` | 96×96 | Default state with mic button only |
| `WITH_MENU` | 240×280 | Command menu is open |
| `WITH_TOAST` | 400×500 | Toast notification displayed |
| `EXPANDED` | 400×500 | Both menu and toast visible |

**Implementation Detail:**
- **Click-Through**: Managed via `window.electronAPI.setMainWindowInteractivity(false)` [src/App.jsx:78-81](). When interactivity is false, the window is transparent to mouse events.
- **Capture**: Interactivity is enabled (`true`) when `isHovered`, `isCommandMenuOpen`, or `toastCount > 0` [src/App.jsx:167-173]().
- **Resize Coordination**: The `mainWindowResizeCoordinatorRef` [src/App.jsx:113]() handles requests to resize the main window and the assistant window, ensuring proper layout. The `requestMainWindowSize` [src/App.jsx:133]() and `resizeLiveTranscriptToContent` [src/App.jsx:138]() callbacks are used for this.

**Sources:** [src/App.jsx:78-81](), [src/App.jsx:113-142](), [src/App.jsx:167-173]()

---

## UI Component Structure

### `App.jsx`

The `App.jsx` component is the root of the dictation panel's renderer process UI. It orchestrates the various sub-components and hooks to manage the panel's state and behavior.

```mermaid
graph TD
    AppJSX[("App.jsx")]
    
    subgraph "Hooks"
        useTranslation[useTranslation]
        useHotkey[useHotkey]
        useWindowDrag[useWindowDrag]
        useAudioRecording[useAudioRecording]
        useAssistantPanel[useAssistantPanel]
        useLiveTranscriptPanel[useLiveTranscriptPanel]
        useMainWindowSizeOwner[useMainWindowSizeOwner]
        useMainProcessNotifications[useMainProcessNotifications]
        useListeningEntrancePhase[useListeningEntrancePhase]
        useWindowResizeCompensation[useWindowResizeCompensation]
        useSettingsStore[useSettingsStore]
        usePolicyStore[usePolicyStore]
    end
    
    subgraph "Components"
        VoicePill[VoicePill]
        AssistantPanel[AssistantPanel]
        LiveTranscriptPanel[LiveTranscriptPanel]
        VoiceModePanelCore[VoiceModePanelCore]
        PillTooltip[PillTooltip]
        PillCommandMenu[PillCommandMenu]
        Toast[useToast]
    end
    
    AppJSX --> useTranslation
    AppJSX --> useHotkey
    AppJSX --> useWindowDrag
    AppJSX --> useAudioRecording
    AppJSX --> useAssistantPanel
    AppJSX --> useLiveTranscriptPanel
    AppJSX --> useMainWindowSizeOwner
    AppJSX --> useMainProcessNotifications
    AppJSX --> useListeningEntrancePhase
    AppJSX --> useWindowResizeCompensation
    AppJSX --> useSettingsStore
    AppJSX --> usePolicyStore
    AppJSX --> VoicePill
    AppJSX --> AssistantPanel
    AppJSX --> LiveTranscriptPanel
    AppJSX --> VoiceModePanelCore
    AppJSX --> PillTooltip
    AppJSX --> PillCommandMenu
    AppJSX --> Toast
    
    useAudioRecording -- "isRecording, isProcessing, audioLevel" --> VoicePill
    useAssistantPanel -- "assistantOpen, noteDictationError" --> AssistantPanel
    useLiveTranscriptPanel -- "liveTranscriptOpen, liveTranscriptEntrancePhase" --> LiveTranscriptPanel
    useSettingsStore -- "floatingIconAutoHide, panelStartPosition" --> AppJSX
    usePolicyStore -- "agentAllowed" --> AppJSX
    
    VoicePill -- "state, getAudioLevel" --> PillCommandMenu
    VoicePill -- "state" --> PillTooltip
```

**Sources:** [src/App.jsx:1-42](), [src/App.jsx:56-760]()

### `VoicePill` Component

The `VoicePill` component [src/components/dictation/VoicePill.tsx:48-212]() renders the main microphone button, which dynamically changes its appearance based on the application's state. It supports different visual states (`idle`, `hover`, `recording`, `processing`, `thinking`, `unavailable`) and can expand to show a waveform.

#### `VoicePill` States and Appearance

| State | Description | `VoicePillState` | Visual Cues |
|---|---|---|---|
| **Idle** | Waiting for user input. | `idle` | Default appearance, `SoundWaveIcon` (implicitly via `VoiceIdentityIcon` [src/components/dictation/VoicePill.tsx:131]()), `border-border-hover bg-surface-1` [src/components/dictation/VoicePill.tsx:39]() |
| **Hover** | Mouse cursor is over the pill. | `hover` | `border-border-hover bg-surface-3`, subtle shadow [src/components/dictation/VoicePill.tsx:40](), [src/components/dictation/VoicePill.tsx:104]() |
| **Recording** | Audio is being captured. | `recording` | `border-border-hover bg-surface-1`, waveform visible, expanded footprint [src/components/dictation/VoicePill.tsx:41](), [src/components/dictation/VoicePill.tsx:80]() |
| **Processing** | Transcription or AI reasoning is active. | `processing` | `border-border/60 bg-surface-1`, `animate-pulse` on `VoiceIdentityIcon` [src/components/dictation/VoicePill.tsx:42](), [src/components/dictation/VoicePill.tsx:137]() |
| **Thinking** | Agent is actively processing a request. | `thinking` | `border-border/60 bg-surface-1`, `showSignalGlow` [src/components/dictation/VoicePill.tsx:43](), [src/components/dictation/VoicePill.tsx:76]() |
| **Unavailable** | Microphone or service is not ready. | `unavailable` | `border-border/60 bg-surface-1`, `animate-pulse` on `VoiceIdentityIcon` [src/components/dictation/VoicePill.tsx:44](), [src/components/dictation/VoicePill.tsx:137]() |

**Key Properties:**
- `variant`: `"floating"` or `"panel"` [src/components/dictation/VoicePill.tsx:16]().
- `state`: Current visual state, one of `VoicePillState` [src/components/dictation/VoicePill.tsx:13]().
- `getAudioLevel`: Function to retrieve current audio RMS level for the waveform [src/components/dictation/VoicePill.tsx:18]().
- `expanded`: Controls whether the pill shows the full waveform or a compact version [src/components/dictation/VoicePill.tsx:19]().
- `collapseToLogo`: When true, the pill collapses to just the `VoiceIdentityIcon` [src/components/dictation/VoicePill.tsx:20]().
- `waveformVisible`: Controls the visibility of the `PillWaveform` [src/components/dictation/VoicePill.tsx:21]().
- `horizontalDirection`: `"left"` or `"right"`, influences layout for left-aligned panels [src/components/dictation/VoicePill.tsx:26]().

**Sources:** [src/components/dictation/VoicePill.tsx:13-44](), [src/components/dictation/VoicePill.tsx:48-212]()

### `PillWaveform` Component

The `PillWaveform` component [src/components/dictation/PillWaveform.tsx:1-77]() displays a visual representation of the audio input level. It consists of multiple bars whose heights are dynamically adjusted based on the `getAudioLevel` function.

**Waveform Math:**
- `WAVEFORM_BAR_COUNT`: Number of bars in the waveform (11) [src/components/dictation/waveformMath.ts:1]().
- `WAVEFORM_BAR_MIN_PX`, `WAVEFORM_BAR_MAX_PX`: Minimum and maximum height of a bar [src/components/dictation/waveformMath.ts:2-3]().
- `RESTING_WAVE_SILHOUETTE`: A predefined pattern for the waveform when idle [src/components/dictation/waveformMath.ts:8]().
- `resolveWaveformBarHeight`: Converts RMS audio level to a bar height [src/components/dictation/waveformMath.ts:19]().

**Sources:** [src/components/dictation/PillWaveform.tsx:1-77](), [src/components/dictation/waveformMath.ts:1-20]()

---

## Recording and Processing Feedback

The UI provides rich visual and audio feedback during the dictation lifecycle.

### Visual Feedback

- **Listening Entrance Phase**: The `useListeningEntrancePhase` hook [src/App.jsx:14]() manages the visual transition of the `VoicePill` when recording starts. This includes a "thinking" state, expansion, and waveform reveal.
    - `LISTENING_ENTRANCE_TIMING` [src/helpers/voicePillPresentation.js:22]() defines the durations for these transitions.
    - `resolveListeningEntrancePresentation` [src/helpers/voicePillPresentation.js:167]() determines the pill's appearance (`collapseToLogo`, `compactPill`, `waveformVisible`) based on the current phase.
- **Processing Feedback**: When `isProcessing` is true, the `VoicePill` enters a "processing" state, and the `VoiceIdentityIcon` animates with a pulse effect [src/components/dictation/VoicePill.tsx:137]().
- **Agent Thinking**: If `agentMode` is active and the state is `thinking`, a `showSignalGlow` effect is applied to the pill [src/components/dictation/VoicePill.tsx:76]().

**Sources:** [src/App.jsx:14](), [src/helpers/voicePillPresentation.js:22-24](), [src/helpers/voicePillPresentation.js:167-195](), [src/components/dictation/VoicePill.tsx:76](), [src/components/dictation/VoicePill.tsx:137]()

### Auto-Hide Behavior

The floating icon can automatically hide when not in use, controlled by the `floatingIconAutoHide` setting [src/App.jsx:70](). This setting is read from `settingsStore` [src/App.jsx:70]() and persisted via `EnvironmentManager` [src/helpers/environment.js:44]().

**Sources:** [src/App.jsx:70](), [src/helpers/environment.js:44]()

### Window Interactivity Modes

The main window dynamically switches between interactive and click-through modes:
- **Click-through**: When the pill is idle and not hovered, the window allows mouse events to pass through to applications beneath it. This is achieved by calling `setMainWindowInteractivity(false)` [src/App.jsx:87]().
- **Interactive**: When the pill is hovered, the command menu is open, or a toast notification is visible, the window becomes interactive, capturing mouse events. This is achieved by calling `setMainWindowInteractivity(true)` [src/App.jsx:167-173]().

**Sources:** [src/App.jsx:78-81](), [src/App.jsx:167-173]()

---

## Live Transcript Panel

The `LiveTranscriptPanel` component [src/App.jsx:21]() provides real-time transcription feedback directly within the dictation panel. It dynamically expands and displays the transcribed text as it's being spoken.

### Entrance and Presentation

The `useLiveTranscriptPanel` hook [src/App.jsx:11]() manages the state and presentation of the live transcript panel.
- `LIVE_TRANSCRIPT_ENTRANCE_TIMING` [src/helpers/voicePillPresentation.js:75]() defines the timing for the panel's visual stages.
- `resolveLiveTranscriptEntrancePresentation` [src/helpers/voicePillPresentation.js:104]() determines the `coreStage` (`encapsulated`, `footer`, `content`), `controlsVisible`, and `contentVisible` properties based on the current `phase`.
- The `resolveVoicePillDock` function [src/helpers/voicePillPresentation.js:131]() determines the `VoicePill`'s position relative to the expanding live transcript panel, ensuring a smooth visual transition.

**Diagram: Live Transcript Entrance Timeline**
```mermaid
sequenceDiagram
    participant User
    participant AppJSX
    participant LiveTranscriptPanel
    participant VoicePill
    participant WindowManager
    
    User->>AppJSX: Start Recording
    AppJSX->>LiveTranscriptPanel: liveTranscriptOpen = true
    AppJSX->>LiveTranscriptPanel: phase = "encapsulate"
    LiveTranscriptPanel->>VoicePill: dock = "live-transcript-encapsulated-bottom-right"
    Note over LiveTranscriptPanel,VoicePill: Pill encapsulates, window resizes
    
    AppJSX->>LiveTranscriptPanel: phase = "horizontal" (after encapsulateMs + encapsulateHoldMs)
    LiveTranscriptPanel->>VoicePill: dock = "live-transcript-bottom-left"
    Note over LiveTranscriptPanel,VoicePill: Panel expands horizontally, pill moves left
    
    AppJSX->>LiveTranscriptPanel: phase = "controls" (after horizontalMs + controlsDelayMs)
    LiveTranscriptPanel->>LiveTranscriptPanel: Controls become visible
    
    AppJSX->>LiveTranscriptPanel: phase = "prepare" (after controlsRevealMs + contentDelayMs)
    Note over LiveTranscriptPanel: Content area prepared for measurement
    
    AppJSX->>LiveTranscriptPanel: phase = "panel" (after measurementSettleMs)
    LiveTranscriptPanel->>WindowManager: Request window resize to content height
    Note over LiveTranscriptPanel: Panel expands vertically
    
    AppJSX->>LiveTranscriptPanel: phase = "content" (after panelExpansionMs + contentRevealDelayMs)
    LiveTranscriptPanel->>LiveTranscriptPanel: Transcript content becomes visible
    
    AppJSX->>LiveTranscriptPanel: phase = "stream" (after contentSettleMs)
    LiveTranscriptPanel->>LiveTranscriptPanel: Live streaming begins
```

**Sources:** [src/App.jsx:11](), [src/helpers/voicePillPresentation.js:75-102](), [src/helpers/voicePillPresentation.js:104-120](), [src/helpers/voicePillPresentation.js:131-151](), [test/helpers/voicePillPresentation.test.js:7-39]()

### Surface Limits

The `LIVE_TRANSCRIPT_SURFACE_LIMITS` [src/helpers/voicePillPresentation.js:1]() define the minimum and maximum height for the live transcript panel, ensuring it remains within a usable range and doesn't obscure too much of the screen.

**Sources:** [src/helpers/voicePillPresentation.js:1](), [test/helpers/voicePillPresentation.test.js:57-64]()

---

## Audio Cues

The UI uses audio cues to signal recording state changes, providing non-visual confirmation to the user.

- **Start Cue**: Played when recording begins via `playStartCue()` [src/hooks/useAudioRecording.js:48]().
- **Stop Cue**: Played when recording stops via `playStopCue()` [src/hooks/useAudioRecording.js:69-76]().

The `useAudioRecording` hook also manages media playback pausing if the `pauseMediaOnDictation` setting is enabled [src/hooks/useAudioRecording.js:44-46](). This interacts with the `MediaPlayer` helper to send pause commands to the OS (MPRIS on Linux, GSMTC on Windows, MediaRemote on macOS).

**Sources:** [src/hooks/useAudioRecording.js:5](), [src/hooks/useAudioRecording.js:44-49](), [src/hooks/useAudioRecording.js:69-76]()

---

## User Interactions and Notifications

### Dragging and Repositioning
The panel can be moved across the screen using `useWindowDrag` [src/App.jsx:8](). Dragging is distinguished from clicking by tracking the distance moved; if the mouse travels beyond a small threshold, `hasDragged` is set to true, and the dictation toggle is suppressed to prevent accidental recordings while moving the icon [src/App.jsx:316-344]().

### Learned Corrections
When the AI reasoning system learns a new word or correction, a toast is shown with an "Undo" action [src/App.jsx:127-135](). Clicking "Undo" calls `window.electronAPI.undoLearnedCorrections(words)` to remove the entry from the user's custom dictionary [src/App.jsx:139-142]().

**Sources:** [src/App.jsx:8](), [src/App.jsx:127-158](), [src/App.jsx:316-344]()

---

## Data Flow: Recording to Clipboard

The following diagram illustrates the flow from UI interaction to the final text being pasted or copied.

```mermaid
graph TD
    User["User Interaction<br/>(Click/Hotkey)"]
    App["App.jsx<br/>toggleListening()"]
    Hook["useAudioRecording.js<br/>performStartRecording()"]
    AM["AudioManager.js<br/>startRecording()"]
    
    subgraph "Processing Pipeline"
        STT["STT Provider<br/>(Whisper/Cloud)"]
        RS["ReasoningService.ts<br/>(Cleanup/Agent)"]
    end
    
    Result["onTranscriptionComplete"]
    Paste["AudioManager.js<br/>safePaste()"]
    Preview["TranscriptionPreviewOverlay<br/>showFinalResult()"]
    
    User --> App
    App --> Hook
    Hook --> AM
    AM --> STT
    STT --> RS
    RS --> Result
    Result --> Paste
    Result --> Preview
```

**Sources:** [src/App.jsx:9](), [src/hooks/useAudioRecording.js:117-189]()

---

# Page: Control Panel and Transcription History

# Control Panel and Transcription History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ControlPanel.tsx](src/components/ControlPanel.tsx)
- [src/components/ControlPanelSidebar.tsx](src/components/ControlPanelSidebar.tsx)
- [src/components/HistoryView.tsx](src/components/HistoryView.tsx)
- [src/components/ui/TranscriptionItem.tsx](src/components/ui/TranscriptionItem.tsx)
- [src/hooks/useUsage.ts](src/hooks/useUsage.ts)

</details>



This document describes the Control Panel architecture and the transcription history management system in OpenWhispr. The Control Panel serves as the primary desktop interface for managing transcription history, application updates, usage limits, and navigation to settings or notes.

---

## Control Panel Architecture

The Control Panel is implemented in [src/components/ControlPanel.tsx]() and functions as the main application window. It manages high-level application states, including authentication, usage tracking, and auto-update lifecycles.

### Component Composition

```mermaid
graph TD
    ControlPanel["ControlPanel Component<br/>src/components/ControlPanel.tsx"]
    Sidebar["ControlPanelSidebar<br/>src/components/ControlPanelSidebar.tsx"]
    ViewArea["View Area<br/>(Dynamic Content)"]
    HistoryView["HistoryView<br/>src/components/HistoryView.tsx"]
    PersonalNotes["PersonalNotesView<br/>(Suspense Lazy)"]
    ChatView["ChatView<br/>(Suspense Lazy)"]
    SettingsModal["SettingsModal<br/>(Suspense Lazy)"]
    UpgradePrompt["UpgradePrompt<br/>src/components/UpgradePrompt.tsx"]
    RequiredModelsBanner["RequiredModelsBanner<br/>src/components/RequiredModelsBanner.tsx"]
    PostMigrationOnboarding["PostMigrationOnboarding<br/>src/components/PostMigrationOnboarding.tsx"]
    
    Store["transcriptionStore<br/>src/stores/transcriptionStore.ts"]
    IPC["electronAPI<br/>preload.js"]
    
    ControlPanel --> Sidebar
    ControlPanel --> ViewArea
    ViewArea --> HistoryView
    ViewArea --> PersonalNotes
    ViewArea --> ChatView
    ControlPanel --> SettingsModal
    ControlPanel --> UpgradePrompt
    ControlPanel --> RequiredModelsBanner
    ControlPanel --> PostMigrationOnboarding
    
    ControlPanel --> Store
    Store --> IPC
```

**Sources:** [src/components/ControlPanel.tsx:1-14](), [src/components/ControlPanel.tsx:15-18](), [src/components/ControlPanel.tsx:30-36](), [src/components/ControlPanel.tsx:101-110]()

The `ControlPanel` component uses the `useTranscriptions` hook to access history and calls `initializeTranscriptions()` on mount to hydrate the state from the SQLite database [src/components/ControlPanel.tsx:30-36](). It also manages various state variables like `isLoading`, `showSettings`, `showUpgradePrompt`, and `activeView` [src/components/ControlPanel.tsx:119-140]().

### Sidebar and Navigation

The `ControlPanelSidebar` ([src/components/ControlPanelSidebar.tsx]()) handles view switching between "home" (history), "insights", "chat", "personal-notes", "upload", "dictionary", and "integrations" [src/components/ControlPanelSidebar.tsx:38-39]().

Key features of the sidebar include:
- **Command Search**: Global search trigger mapped to `Cmd/Ctrl + K` [src/components/ControlPanelSidebar.tsx:110-128]().
- **Usage Limits**: Displays a "Limit Reached" banner if the user is over their word limit [src/components/ControlPanelSidebar.tsx:175-199]().
- **Update Action**: Can display an `updateAction` node, typically for update notifications [src/components/ControlPanelSidebar.tsx:72]().
- **Policy-based Visibility**: Navigation items like "chat" and "upload" are conditionally rendered based on `isAgentAllowed` and `isPolicyActionAllowed` from `policyStore` [src/components/ControlPanelSidebar.tsx:82-98]().

**Sources:** [src/components/ControlPanelSidebar.tsx:38-39](), [src/components/ControlPanelSidebar.tsx:110-128](), [src/components/ControlPanelSidebar.tsx:175-199](), [src/components/ControlPanelSidebar.tsx:82-98]()

---

## Transcription History Management

Transcription history is displayed via the `HistoryView` component and managed through the `transcriptionStore`.

### Data Flow: Fetching and Display

```mermaid
graph TD
    Renderer["HistoryView Component<br/>src/components/HistoryView.tsx"]
    Store["transcriptionStore<br/>src/stores/transcriptionStore.ts"]
    ControlPanel["ControlPanel<br/>src/components/ControlPanel.tsx"]
    
    subgraph "Data Persistence"
        Preload["electronAPI.getTranscriptions<br/>preload.js"]
        Main["IPC Handler<br/>db-get-transcriptions"]
        DB["DatabaseManager<br/>SQLite"]
    end

    ControlPanel -- "useTranscriptions()" --> Store
    Store -- "initializeTranscriptions() on mount" --> Preload
    Preload -- "ipcMain.handle" --> Main
    Main -- "query" --> DB
    Renderer -- "props: history" --> ControlPanel
```

**Sources:** [src/components/HistoryView.tsx:15-29](), [src/stores/transcriptionStore.ts:15-21](), [src/components/ControlPanel.tsx:30-36]()

The `HistoryView` component receives the `history` array as a prop from `ControlPanel` [src/components/HistoryView.tsx:36](). It groups transcriptions by date using `formatDateGroup` [src/components/HistoryView.tsx:61-79](). It also displays banners for cloud migration and AI CTA [src/components/HistoryView.tsx:99-168]().

### Transcription Item States

Each entry in the history is rendered by `TranscriptionItem.tsx`. It handles several complex states:

| State | Indicator | UI Behavior |
| :--- | :--- | :--- |
| **Success** | Plain text | Displays `item.text`. Shows copy/delete buttons on hover [src/components/ui/TranscriptionItem.tsx:174-176](). |
| **Failed** | `AlertCircle` icon | Displays error message and specific CTAs based on `error_code` [src/components/ui/TranscriptionItem.tsx:114-158](). |
| **Config Error** | "Settings" link | Shown for `API_KEY_MISSING`, `INVALID_KEY`, `MODEL_NOT_AVAILABLE`, or `CUSTOM_ENDPOINT_INVALID` [src/components/ui/TranscriptionItem.tsx:84-88](), [src/components/ui/TranscriptionItem.tsx:126-146](). |
| **Limit Error** | Message | Shown for `LIMIT_REACHED` [src/components/ui/TranscriptionItem.tsx:89](), [src/components/ui/TranscriptionItem.tsx:148-151](). |
| **Offline Error** | Message | Shown for `OFFLINE` [src/components/ui/TranscriptionItem.tsx:90](), [src/components/ui/TranscriptionItem.tsx:153-156](). |
| **Discarded** | "Discarded" badge | Displays a badge and duration, with an option to recover [src/components/ui/TranscriptionItem.tsx:161-172]().
| **Retryable** | `RotateCcw` icon | Visible if `has_audio` is true on a failed item [src/components/ui/TranscriptionItem.tsx:35-36](), [src/components/ui/TranscriptionItem.tsx:200-209](). |
| **Audio Saved** | `FolderOpen` icon | Opens the local folder containing the audio file [src/components/ui/TranscriptionItem.tsx:35](), [src/components/ui/TranscriptionItem.tsx:211-220](). |

**Sources:** [src/components/ui/TranscriptionItem.tsx:72-91](), [src/components/ui/TranscriptionItem.tsx:114-172](), [src/components/ui/TranscriptionItem.tsx:200-220]()

---

## Usage Limits and Upgrade Prompts

The application monitors usage via the `useUsage` hook [src/components/ControlPanel.tsx:26]().

### Limit Enforcement Logic
1.  **Detection**: The `ControlPanel` receives usage data from the `useUsage` hook [src/components/ControlPanel.tsx:122](). The `useUsage` hook itself uses `useSyncExternalStore` to subscribe to `usageStore` updates and fetches usage data via `electronAPI.cloudUsage` [src/hooks/useUsage.ts:88-89](), [src/hooks/useUsage.ts:72-83]().
2.  **UI Feedback**: If the limit is reached (`isOverLimit` is true), a `UpgradePrompt` may be shown [src/components/ControlPanel.tsx:121](), or a banner appears in the sidebar [src/components/ControlPanelSidebar.tsx:175-199](). The `decideUpsell` utility determines when to show the prompt [src/components/ControlPanel.tsx:27]().
3.  **API Response**: Cloud transcription attempts that exceed limits return a `429` status code, which the IPC handler interprets as `LIMIT_REACHED` [src/components/ui/TranscriptionItem.tsx:89]().

**Sources:** [src/components/ControlPanel.tsx:26-27](), [src/components/ControlPanel.tsx:121-122](), [src/hooks/useUsage.ts:88-89](), [src/hooks/useUsage.ts:72-83](), [src/components/ControlPanelSidebar.tsx:175-199](), [src/components/ui/TranscriptionItem.tsx:89]()

---

## TitleBar and Window Controls

The `ControlPanel` component directly renders `WindowControls` [src/components/ControlPanel.tsx:59]().

### Implementation Details
- **Draggable Region**: The `ControlPanelSidebar` includes a draggable region at the top using `WebkitAppRegion: "drag"` [src/components/ControlPanelSidebar.tsx:105-108]().
- **Platform Adaptation**: `WindowControls` component handles platform-specific rendering for minimize, maximize/restore, and close buttons.
- **Quit Confirmation**: The `WindowControls` component can trigger a confirmation dialog before quitting the app.

**Sources:** [src/components/ControlPanel.tsx:59](), [src/components/ControlPanelSidebar.tsx:105-108]()

---

## Auto-Update System

The `ControlPanel` integrates with the `useUpdater` hook to manage the application lifecycle.

### Update Lifecycle Management
- **Discovery**: `useUpdater` checks for updates in the background [src/components/ControlPanel.tsx:22]().
- **Notification**: When an update is ready, a toast is shown via `useToast` [src/components/ControlPanel.tsx:164](). The `updateReadyToastShown` ref prevents duplicate toasts [src/components/ControlPanel.tsx:164]().
- **Action**: The `ControlPanel` displays progress if `isDownloading` is true [src/components/ControlPanel.tsx:164](). The `updateAction` prop is passed to `ControlPanelSidebar` to display update status or actions [src/components/ControlPanelSidebar.tsx:72]().
- **Installation**: Users can trigger `installUpdate()`, which invokes the underlying Electron-updater logic [src/components/ControlPanel.tsx:164]().

**Sources:** [src/components/ControlPanel.tsx:22](), [src/components/ControlPanel.tsx:164](), [src/components/ControlPanelSidebar.tsx:72]()

---

## Integration with Stores

The Control Panel acts as the central hub for several Zustand stores:

1.  **transcriptionStore**: Manages the list of `TranscriptionItem` objects, providing `useTranscriptions`, `useShowDiscarded`, `initializeTranscriptions`, `removeTranscription`, `updateTranscription`, and `clearTranscriptions` [src/components/ControlPanel.tsx:30-36]().
2.  **settingsStore**: Tracks global preferences like `dataRetentionEnabled` [src/components/HistoryView.tsx:55]() and handles effective settings based on policy via `selectPolicyEffectiveSettings` [src/components/ControlPanel.tsx:40]().
3.  **policyStore**: Provides policy rules such as `isAgentAllowed`, `isControlPanelViewAllowed`, `isPolicyActionAllowed`, `isTranscriptionContextAllowed`, and `isUpdateRequiredByOrg` [src/components/ControlPanel.tsx:43-50]().
4.  **meetingRecordingStore**: Monitors if a meeting is currently being recorded (`useIsMeetingMode`, `useIsNarrowWindow`, `recordingNoteId`, `recordingFolderId`) to show the `MeetingRecordingPill` [src/components/ControlPanel.tsx:53-55](), [src/components/ControlPanel.tsx:149-150]().
5.  **noteStore**: Manages the `activeNoteId` for the "personal-notes" view, and provides functions like `setActiveNoteId`, `setActiveFolderId`, `navigateToContainer`, and `initializeNotes` [src/components/ControlPanel.tsx:65-70]().
6.  **streamingProvidersStore**: Fetches available streaming providers via `fetchProviders` [src/components/ControlPanel.tsx:71]().
7.  **useAuth**: Provides authentication status (`isSignedIn`, `isLoaded`, `user`) [src/components/ControlPanel.tsx:24]().
8.  **useUsage**: Provides usage data, plan details, and functions for checkout/billing portal [src/components/ControlPanel.tsx:26]().

**Sources:** [src/components/ControlPanel.tsx:24](), [src/components/ControlPanel.tsx:26](), [src/components/ControlPanel.tsx:30-36](), [src/components/ControlPanel.tsx:40-41](), [src/components/ControlPanel.tsx:43-50](), [src/components/ControlPanel.tsx:53-55](), [src/components/ControlPanel.tsx:65-70](), [src/components/ControlPanel.tsx:71]()

---

# Page: Settings Pages and Configuration UI

# Settings Pages and Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [preload.js](preload.js)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/SettingsPage.tsx](src/components/SettingsPage.tsx)
- [src/components/settings/MeetingSettings.tsx](src/components/settings/MeetingSettings.tsx)
- [src/components/settings/UploadSettings.tsx](src/components/settings/UploadSettings.tsx)
- [src/helpers/ipcHandlers.js](src/helpers/ipcHandlers.js)
- [src/types/electron.ts](src/types/electron.ts)

</details>



This document describes the settings and configuration UI system in OpenWhispr, including the `SettingsPage` component structure, the `useSettings` hook for state management, the multi-tier persistence architecture, and specialized configuration components.

---

## Overview

The settings system provides a comprehensive configuration interface organized into several distinct sections: Account, Plans & Billing, Workspace, General, Hotkeys, Speech to Text, AI Models (LLMs), Privacy & Data, and System. Settings are managed through the `useSettings` hook and persisted across three storage layers: `localStorage` for immediate UI access, `SecureCache` for runtime optimization, and `.env` files (via `EnvironmentManager`) for cross-session persistence.

**Sources:** [src/components/SettingsPage.tsx:105-114](), [src/hooks/useSettings.ts:1-100]()

---

## SettingsPage Component Architecture

```mermaid
graph TB
    subgraph "Settings UI Layer"
        SettingsModal["SettingsModal.tsx<br/>Sidebar navigation"]
        SettingsPage["SettingsPage.tsx<br/>activeSection router"]
        SettingsPanel["SettingsPanel<br/>Container primitive"]
        SettingsPanelRow["SettingsPanelRow<br/>Layout primitive"]
    end
    
    subgraph "Settings Sections"
        AccountSection["Account<br/>Profile, auth"]
        WorkspaceSection["Workspace<br/>Teams, API keys"]
        GeneralSection["General<br/>Theme, Language"]
        HotkeysSection["Hotkeys<br/>Global shortcuts"]
        SpeechToTextSection["Speech to Text<br/>Transcription config"]
        LLMsSection["LLMs<br/>Reasoning, Agents"]
        MeetingSection["Meeting<br/>Meeting transcription"]
        UploadSection["Upload<br/>File transcription"]
        PrivacyDataSection["Privacy & Data<br/>Backups, Retention"]
        DeveloperSection["Developer<br/>Logs, Diagnostics"]
    end
    
    subgraph "State & Persistence"
        useSettings["useSettings Hook<br/>Reactive state"]
        settingsStore["settingsStore.zustand<br/>Global state"]
        localStorage["localStorage<br/>Persistent browser storage"]
        electronAPI["electronAPI (IPC)<br/>Native persistence"]
    end
    
    SettingsModal --> SettingsPage
    SettingsPage --> AccountSection
    SettingsPage --> WorkspaceSection
    SettingsPage --> GeneralSection
    SettingsPage --> HotkeysSection
    SettingsPage --> SpeechToTextSection
    SettingsPage --> LLMsSection
    SettingsPage --> MeetingSection
    SettingsPage --> UploadSection
    SettingsPage --> PrivacyDataSection
    SettingsPage --> DeveloperSection
    
    AccountSection & WorkspaceSection & GeneralSection & HotkeysSection & SpeechToTextSection & LLMsSection & MeetingSection & UploadSection & PrivacyDataSection & DeveloperSection --> useSettings
    useSettings --> settingsStore
    settingsStore --> localStorage
    settingsStore --> electronAPI
```

The `SettingsPage` component [src/components/SettingsPage.tsx:608-1080]() is a section router controlled by the `activeSection` prop of type `SettingsSectionType` [src/components/SettingsPage.tsx:154-163](). It is typically rendered inside a `SettingsModal` [src/components/SettingsModal.tsx:53-173](), which provides the sidebar navigation. The component uses reusable layout primitives: `SettingsPanel` [src/components/SettingsPage.tsx:109]() for card containers and `SettingsPanelRow` [src/components/SettingsPage.tsx:109]() for individual rows.

**Sources:** [src/components/SettingsPage.tsx:109](), [src/components/SettingsPage.tsx:154-163](), [src/components/SettingsPage.tsx:608-1080](), [src/components/SettingsModal.tsx:53-173]()

---

## Settings Section Types

| Section | Type | Purpose | Key Components |
|---------|------|---------|--------------|
| `account` | User | Profile, Auth, Billing | `ProfileSection`, `useAuth`, `useUsage` [src/components/SettingsPage.tsx:149](), [src/components/SettingsPage.tsx:39](), [src/components/SettingsPage.tsx:112]() |
| `plansBilling` | Billing | Subscription management | `useBillingPortal` [src/components/SettingsPage.tsx:44]() |
| `workspace` | Team | Team management, API keys | `WorkspaceSection` [src/components/SettingsPage.tsx:144]() |
| `general` | App | Language, Theme, Auto-start | `LanguageSelector`, `useTheme` [src/components/SettingsPage.tsx:96](), [src/components/SettingsPage.tsx:100]() |
| `hotkeys` | Input | Global shortcut config | `HotkeyListInput`, `ActivationModeSelector` [src/components/SettingsPage.tsx:74](), [src/components/SettingsPage.tsx:85]() |
| `speechToText` | STT | Dictation transcription config | `TranscriptionModelPicker` [src/components/SettingsPage.tsx:50]() |
| `llms` | AI | Reasoning, Chat, Prompts | `InferenceConfigEditor`, `PromptStudio`, `ChatAgentSettings`, `DictationAgentSettings` [src/components/SettingsPage.tsx:93](), [src/components/SettingsPage.tsx:72](), [src/components/SettingsPage.tsx:90](), [src/components/SettingsPage.tsx:91]() |
| `meeting` | Meeting | Meeting transcription config | `MeetingTranscriptionPanel` [src/components/SettingsPage.tsx:94]() |
| `upload` | Upload | File transcription config | `UploadTranscriptionPanel` [src/components/SettingsPage.tsx:95]() |
| `privacyData` | Data | Backups, Retention, Telemetry | `useInsightsSyncOptIn` [src/components/SettingsPage.tsx:65]() |
| `developer` | Dev | Logs, Diagnostics | `DeveloperSection` [src/components/SettingsPage.tsx:89]() |
| `system` | OS | Updates, Permissions | `useUpdater`, `PermissionCard` [src/components/SettingsPage.tsx:70](), [src/components/SettingsPage.tsx:47]() |

**Sources:** [src/components/SettingsPage.tsx:39](), [src/components/SettingsPage.tsx:43](), [src/components/SettingsPage.tsx:44](), [src/components/SettingsPage.tsx:47](), [src/components/SettingsPage.tsx:50](), [src/components/SettingsPage.tsx:64](), [src/components/SettingsPage.tsx:65](), [src/components/SettingsPage.tsx:70](), [src/components/SettingsPage.tsx:72](), [src/components/SettingsPage.tsx:74](), [src/components/SettingsPage.tsx:85](), [src/components/SettingsPage.tsx:89](), [src/components/SettingsPage.tsx:90](), [src/components/SettingsPage.tsx:91](), [src/components/SettingsPage.tsx:93](), [src/components/SettingsPage.tsx:94](), [src/components/SettingsPage.tsx:95](), [src/components/SettingsPage.tsx:96](), [src/components/SettingsPage.tsx:100](), [src/components/SettingsPage.tsx:144](), [src/components/SettingsPage.tsx:149](), [src/components/SettingsPage.tsx:154-163]()

---

## useSettings Hook and Store Management

The settings system utilizes a combination of a React hook (`useSettings`) and a Zustand store (`useSettingsStore`) to manage state across the application.

```mermaid
graph LR
    subgraph "Renderer Process"
        Component["UI Component"] -- "calls" --> useSettings["useSettings.ts"]
        useSettings -- "subscribes" --> settingsStore["settingsStore.ts"]
        settingsStore -- "reads/writes" --> localStorage["localStorage"]
    end
    
    subgraph "Main Process Sync"
        settingsStore -- "IPC: syncStartupPreferences" --> IPCHandlers["ipcHandlers.js"]
        IPCHandlers -- "persists" --> EnvManager["EnvironmentManager.js"]
        EnvManager -- "writes" --> EnvFile[".env file"]
    end
```

The `useSettings` hook [src/hooks/useSettings.ts:85-448]() acts as the primary interface for components. It triggers a one-time initialization via `initializeSettings()` [src/hooks/useSettings.ts:95]() which loads values from `localStorage` and reconciles them with the main process via `preload.js` [preload.js:25-271]().

The `settingsStore` [src/stores/settingsStore.ts:1-1000]() handles the heavy lifting of persistence logic, including:
- **Type-safe reading**: Helpers like `readBoolean` [src/stores/settingsStore.ts:37-43]() and `readString` [src/stores/settingsStore.ts:32-35]() for `localStorage`.
- **Validation**: Clamping VAD values [src/stores/settingsStore.ts:159-166]() using constants from `whisperVad.json`.
- **Migrations**: One-time migrations for legacy settings, such as `migrateMeetingFollowFlags` [src/stores/settingsStore.ts:87-100]() and `migrateProviderSettings` [src/stores/settingsStore.ts:180-210]().

**Sources:** [preload.js:25-271](), [src/hooks/useSettings.ts:85-102](), [src/stores/settingsStore.ts:32-100](), [src/stores/settingsStore.ts:159-210]()

---

## Transcription and AI Model Configuration

Configuration for Speech-to-Text and LLMs is handled through specialized sub-panels that support multiple `InferenceMode` types: `openwhispr`, `providers` (BYOK), `local`, `self-hosted`, and `enterprise` [src/types/electron.ts:12]().

### Transcription Settings
The `SpeechToText` section in `SettingsPage` [src/components/SettingsPage.tsx:700-790]() manages:
- **Provider Selection**: Switching between Local Whisper, Local Parakeet (NVIDIA), or Cloud providers.
- **Model Selection**: Handled by `TranscriptionModelPicker` [src/components/SettingsPage.tsx:50]().
- **Local Settings**: GPU acceleration and model paths for `whisper.cpp` or `sherpa-onnx`.

### AI Models (LLMs)
The `LLMSection` in `SettingsPage` [src/components/SettingsPage.tsx:792-958]() configures the reasoning engine:
- **Context Scopes**: Settings for Dictation Cleanup, Note Formatting, and Chat Intelligence.
- **Provider Config**: Using `InferenceConfigEditor` [src/components/SettingsPage.tsx:93]() to manage API keys and base URLs for OpenAI, Anthropic, Groq, etc.
- **Prompt Studio**: An integrated environment for testing and customizing system prompts [src/components/SettingsPage.tsx:72]().

### Meeting Transcription Settings
The `MeetingTranscriptionPanel` [src/components/settings/MeetingSettings.tsx:35-170]() within the `SettingsPage` handles meeting-specific transcription configurations.
- **Inference Mode Selection**: Allows choosing between OpenWhispr Cloud, BYOK providers, or local models for meeting transcription [src/components/settings/MeetingSettings.tsx:60-98]().
- **Model Selection**: Uses `TranscriptionModelPicker` [src/components/settings/MeetingSettings.tsx:132-155]() to select specific models for the chosen inference mode.
- **Speaker Diarization**: Includes a toggle for enabling/disabling speaker detection [src/components/settings/MeetingSettings.tsx:18-29]().

### Upload Transcription Settings
The `UploadTranscriptionPanel` [src/components/settings/UploadSettings.tsx:13-157]() within the `SettingsPage` manages settings for transcribing uploaded audio files.
- **Inference Mode Selection**: Similar to meeting transcription, it allows selecting OpenWhispr Cloud, BYOK providers, local models, or self-hosted endpoints for file transcription [src/components/settings/UploadSettings.tsx:42-78]().
- **Model Selection**: Utilizes `TranscriptionModelPicker` [src/components/settings/UploadSettings.tsx:110-134]() for model choice.
- **Self-Hosted Configuration**: Provides UI for configuring custom self-hosted transcription endpoints [src/components/settings/UploadSettings.tsx:146-154]().

**Sources:** [src/components/SettingsPage.tsx:50](), [src/components/SettingsPage.tsx:72](), [src/components/SettingsPage.tsx:93](), [src/components/SettingsPage.tsx:700-790](), [src/components/SettingsPage.tsx:792-958](), [src/components/settings/MeetingSettings.tsx:18-29](), [src/components/settings/MeetingSettings.tsx:35-170](), [src/components/settings/MeetingSettings.tsx:60-98](), [src/components/settings/MeetingSettings.tsx:132-155](), [src/components/settings/UploadSettings.tsx:13-157](), [src/components/settings/UploadSettings.tsx:42-78](), [src/components/settings/UploadSettings.tsx:110-134](), [src/components/settings/UploadSettings.tsx:146-154](), [src/types/electron.ts:12]()

---

## Persistence and IPC Synchronization

Settings changes in the renderer are propagated to the main process to ensure consistency (e.g., for hotkey registration or local server pre-warming).

1. **Startup Preferences**: The `useSettings` hook contains an effect that calls `window.electronAPI.syncStartupPreferences` [src/hooks/useSettings.ts:151-181]() whenever core local model settings change.
2. **Auto-Learn**: The `setAutoLearnEnabled` [src/hooks/useSettings.ts:125-131]() function sends IPC messages to the main process to toggle the correction-learning loop in `ipcHandlers.js` [src/helpers/ipcHandlers.js:95]().
3. **Secure Storage**: Sensitive data like API keys are synchronized via IPC to be stored in the OS keyring or encrypted `.env` files [src/hooks/useSettings.ts:53-61]().

**Sources:** [src/helpers/ipcHandlers.js:95](), [src/hooks/useSettings.ts:53-61](), [src/hooks/useSettings.ts:125-181]()

---

## Workspace and Team Management

When `WORKSPACES_ENABLED` is active [src/lib/features.ts:1](), the `SettingsPage` includes a `WorkspaceSection` [src/components/SettingsPage.tsx:144]().

- **Workspace Selection**: Users can switch between personal and team workspaces via `useWorkspace` [src/stores/workspaceStore.ts:1-171]() (used by `WorkspaceSection`).
- **Member Management**: UI for inviting teammates and managing roles (`owner`, `admin`, `member`) [src/types/electron.ts:222-226]().
- **API Keys**: Workspaces can have dedicated API keys for CLI or programmatic access [src/types/electron.ts:177-187]().
- **Billing**: Integration with Stripe for managing seats and subscriptions [src/components/SettingsPage.tsx:147]() via `EnterpriseCheckoutDialog`.

**Sources:** [src/components/SettingsPage.tsx:144](), [src/components/SettingsPage.tsx:147](), [src/lib/features.ts:1](), [src/stores/workspaceStore.ts:1-171](), [src/types/electron.ts:177-187](), [src/types/electron.ts:222-226]()

---

## Developer and Diagnostic Tools

The `DeveloperSection` [src/components/SettingsPage.tsx:89]() (accessed via the System tab) provides low-level control and visibility:
- **Cache Management**: Viewing and clearing local model caches.
- **Audio Diagnostics**: Running checks on FFmpeg and native transcription binaries [src/types/electron.ts:260-271]().
- **GPU Info**: Detection of NVIDIA/CUDA or Vulkan availability for local inference [src/types/electron.ts:212-218]().
- **Logs**: Access to the `debugLogger` output from the main process [src/helpers/ipcHandlers.js:6]().

**Sources:** [src/components/SettingsPage.tsx:89](), [src/helpers/ipcHandlers.js:6](), [src/types/electron.ts:212-218](), [src/types/electron.ts:260-271]()

---

# Page: Onboarding Flow

# Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/AuthenticationStep.tsx](src/components/AuthenticationStep.tsx)
- [src/components/OnboardingFlow.tsx](src/components/OnboardingFlow.tsx)
- [src/helpers/gnomeShortcut.js](src/helpers/gnomeShortcut.js)
- [src/helpers/hotkeyManager.js](src/helpers/hotkeyManager.js)
- [src/helpers/kdeShortcut.js](src/helpers/kdeShortcut.js)
- [src/lib/emailAuthDiscovery.ts](src/lib/emailAuthDiscovery.ts)
- [test/components/authenticationStep.test.js](test/components/authenticationStep.test.js)
- [test/helpers/gnomeShortcutFormat.test.js](test/helpers/gnomeShortcutFormat.test.js)
- [test/helpers/kdeShortcutFormat.test.js](test/helpers/kdeShortcutFormat.test.js)
- [test/lib/emailAuthDiscovery.test.js](test/lib/emailAuthDiscovery.test.js)

</details>



The onboarding flow is a multi-step wizard implemented in `OnboardingFlow.tsx` that guides new users through initial setup. It handles authentication, transcription mode selection (local vs. cloud), system permissions, global hotkey registration, and AI agent naming. The flow is dynamic: it adjusts step count based on authentication status and adapts UI requirements based on the operating system.

---

## Component Architecture

The onboarding flow is a stateful React component that manages progression through a sequence of steps. It utilizes `useLocalStorage` to persist the current step index, allowing users to resume setup if the application is restarted.

```mermaid
graph TB
    subgraph "OnboardingFlow.tsx"
        [State] --> [session]
        [State] --> [dictationHotkey]
        [State] --> [assistantHotkey]
        [State] --> [dictationDemoSuccess]
        [State] --> [assistantDemoSuccess]
        [State] --> [fatalError]
        [State] --> [permissionAlert]
    end

    subgraph "Hooks & Services"
        [useAuth] --> |"isSignedIn"| [OnboardingFlow.tsx]
        [useSettings] --> |"settings"| [OnboardingFlow.tsx]
        [usePermissions] --> |"permissions"| [OnboardingFlow.tsx]
        [useClipboard] --> |"clipboard permissions"| [OnboardingFlow.tsx]
        [useScreenRecordingPermission] --> |"screen recording permissions"| [OnboardingFlow.tsx]
        [useSystemAudioPermission] --> |"system audio permissions"| [OnboardingFlow.tsx]
        [useLocalStorage] --> |"ACCESSIBILITY_SKIPPED_KEY"| [OnboardingFlow.tsx]
        [useHotkeyRegistration] --> |"register hotkeys"| [OnboardingFlow.tsx]
        [useHotkeyModeInfo] --> |"hotkey mode info"| [OnboardingFlow.tsx]
        [useWorkspace] --> |"activeWorkspace, workspaces"| [OnboardingFlow.tsx]
        [useRequiredLocalModels] --> |"required models"| [OnboardingFlow.tsx]
        [usePolicyStore] --> |"isAgentAllowed, isScreenContextAllowed"| [OnboardingFlow.tsx]
        [useOnboardingSession] --> |"session management"| [OnboardingFlow.tsx]
    end

    subgraph "Conditional Step Logic"
        [session.currentStep] --> |"determines rendered step"| [RenderedStep]
        [isSignedIn] --> |"influences step progression"| [getNextOnboardingStep]
        [enterpriseWorkspace] --> |"influences setup mode choice"| [shouldSkipOnboardingSetupChoice]
        [hasPendingLocalModels] --> |"influences model download step"| [RequiredModelDownloadStep]
    end

    [RenderedStep] --> [CompactAuthenticationFlow]
    [RenderedStep] --> [UseCaseStep]
    [RenderedStep] --> [CompactPermissionsStep]
    [RenderedStep] --> [LanguageSelectionStep]
    [RenderedStep] --> [ShortcutSetupStep]
    [RenderedStep] --> [AssistantHotkeyPreview]
    [RenderedStep] --> [DemoStep]
    [RenderedStep] --> [CalendarConnectionsStep]
    [RenderedStep] --> [SetupChoiceStep]
    [RenderedStep] --> [ByokProviderStep]
    [RenderedStep] --> [LocalModelSetupStep]
    [RenderedStep] --> [RequiredModelDownloadStep]
```

The `OnboardingFlow` component manages its state using `useState` hooks for various UI elements and user inputs, such as `dictationHotkey`, `assistantHotkey`, `dictationDemoSuccess`, `assistantDemoSuccess`, `fatalError`, and `permissionAlert` [src/components/OnboardingFlow.tsx:95-116](). It also leverages several custom hooks like `useAuth`, `usePermissions`, `useSettings`, `useLocalStorage`, `useHotkeyRegistration`, `useHotkeyModeInfo`, `useWorkspace`, `useRequiredLocalModels`, and `usePolicyStore` to interact with the application's core functionalities and global state [src/components/OnboardingFlow.tsx:18-29](). The `useOnboardingSession` hook is central to managing the onboarding session's state, including the current step, navigation, and setup mode [src/components/OnboardingFlow.tsx:85-93]().

**Sources**: [src/components/OnboardingFlow.tsx:1-54](), [src/components/OnboardingFlow.tsx:85-116]()

---

## Step Progression and Flow

The onboarding flow is driven by the `useOnboardingSession` hook, which provides the `session` object containing the `currentStep` and functions like `goTo`, `goBack`, `setAuthPath`, `setSetupMode`, and `setSelfHostedRequested` [src/components/OnboardingFlow.tsx:85-93](). The `getNextOnboardingStep` function determines the next step based on the current state, including authentication status, permissions, and user choices [src/components/OnboardingFlow.tsx:43-50]().

The flow includes the following key steps, rendered conditionally based on the `session.currentStep` value:

| Step ID | Component/Logic | Purpose |
| :--- | :--- | :--- |
| `authentication` | `CompactAuthenticationFlow` | Handles user sign-in, sign-up, or continuing without an account. Integrates with `useAuth` and `emailAuthDiscovery` [src/components/OnboardingFlow.tsx:300-317](). |
| `use-case` | `UseCaseStep` | Allows the user to select their primary use case for the application [src/components/OnboardingFlow.tsx:320-326](). |
| `permissions` | `CompactPermissionsStep` | Requests necessary system permissions like microphone, accessibility, screen recording, and system audio [src/components/OnboardingFlow.tsx:329-356](). |
| `language` | `LanguageSelectionStep` | Allows the user to select their preferred transcription language [src/components/OnboardingFlow.tsx:359-365](). |
| `setup-choice` | `SetupChoiceStep` | Presents options for local model setup, BYOK (Bring Your Own Key) cloud providers, or OpenWhispr Cloud [src/components/OnboardingFlow.tsx:368-384](). This step can be skipped for enterprise users [src/components/OnboardingFlow.tsx:149-149](). |
| `local-model-setup` | `LocalModelSetupStep` | Guides the user through setting up local transcription models [src/components/OnboardingFlow.tsx:387-393](). |
| `byok-provider` | `ByokProviderStep` | Allows configuration of BYOK cloud transcription providers [src/components/OnboardingFlow.tsx:396-402](). |
| `required-model-download` | `RequiredModelDownloadStep` | Ensures all necessary local models are downloaded before proceeding [src/components/OnboardingFlow.tsx:405-411](). |
| `hotkey-setup` | `ShortcutSetupStep` | Guides the user to set up global hotkeys for dictation and the voice assistant [src/components/OnboardingFlow.tsx:414-459](). |
| `assistant-hotkey-preview` | `AssistantHotkeyPreview` | Provides a preview and confirmation for the voice assistant hotkey [src/components/OnboardingFlow.tsx:462-470](). |
| `demo` | `DemoStep` | Offers a demonstration of the dictation functionality [src/components/OnboardingFlow.tsx:473-480](). |
| `calendar-connections` | `CalendarConnectionsStep` | Allows connecting calendar accounts for meeting detection [src/components/OnboardingFlow.tsx:483-489](). |

### Dynamic Step Calculation
The `getNextOnboardingStep` function dynamically determines the next step based on various conditions, ensuring a tailored experience. For example, if the user is already signed in, the authentication step might be skipped. If an enterprise workspace is detected, the setup choice might be pre-selected or skipped [src/components/OnboardingFlow.tsx:145-149]().

**Sources**: [src/components/OnboardingFlow.tsx:43-50](), [src/components/OnboardingFlow.tsx:85-93](), [src/components/OnboardingFlow.tsx:145-149](), [src/components/OnboardingFlow.tsx:300-489]()

---

## Authentication

The `CompactAuthenticationFlow` component handles user authentication. It uses the `useAuth` hook to check the `isSignedIn` status and `isLoaded` state [src/components/OnboardingFlow.tsx:79-79]().

The authentication process involves:
1.  **Email Discovery**: When a user enters an email, `discoverEmailAuth` is called to check if an account exists and if SSO is required or available [src/lib/emailAuthDiscovery.ts:39-42](). This determines whether to present sign-in or sign-up options, or to initiate an SSO flow.
2.  **Social Sign-in**: Options for signing in with Google, Microsoft, or Apple are provided via `signInWithSocial` [src/components/AuthenticationStep.tsx:7-7]().
3.  **SSO Sign-in**: If SSO is discovered, `signInWithSSO` is used [src/components/AuthenticationStep.tsx:8-8]().

```mermaid
sequenceDiagram
    participant User
    participant UI as OnboardingFlow.tsx
    participant AuthStep as CompactAuthenticationFlow
    participant AuthHook as useAuth
    participant AuthClient as authClient
    participant EmailDiscovery as discoverEmailAuth
    participant CloudAPI as cloudPost

    User->>UI: Starts Onboarding
    UI->>AuthStep: Renders AuthenticationStep
    AuthStep->>AuthHook: Checks isSignedIn status
    AuthStep->>User: Prompts for email
    User->>AuthStep: Enters email
    AuthStep->>EmailDiscovery: discoverEmailAuth(email, AUTH_URL)
    EmailDiscovery->>CloudAPI: POST /api/check-user
    CloudAPI-->>EmailDiscovery: EmailAuthDiscovery response
    EmailDiscovery-->>AuthStep: { exists: boolean, sso?: ... }
    alt Account Exists & SSO Required
        AuthStep->>AuthClient: signInWithSSO()
    else Account Exists
        AuthStep->>AuthClient: signIn.email()
    else New Account
        AuthStep->>AuthClient: signUp.email()
    end
    AuthClient-->>AuthStep: Authentication result
    AuthStep->>AuthHook: Updates authentication state
    AuthHook-->>UI: isSignedIn becomes true
    UI->>UI: Proceeds to next onboarding step
```

**Sources**: [src/components/OnboardingFlow.tsx:79-79](), [src/components/OnboardingFlow.tsx:300-317](), [src/components/AuthenticationStep.tsx:1-181](), [src/lib/emailAuthDiscovery.ts:1-67]()

---

## Transcription and Model Setup

The onboarding flow allows users to choose their transcription setup mode: local models, BYOK cloud providers, or OpenWhispr Cloud.

*   **Setup Choice**: The `SetupChoiceStep` component presents these options. For enterprise users, this step might be skipped if `shouldSkipOnboardingSetupChoice` returns true, and the `enterpriseWorkspace` is resolved [src/components/OnboardingFlow.tsx:145-149]().
*   **Local Model Setup**: If "Local Models" is chosen, `LocalModelSetupStep` is rendered. This step uses `useRequiredLocalModels` to identify models that need to be downloaded [src/components/OnboardingFlow.tsx:145-145](). The `RequiredModelDownloadStep` component then manages the download process, showing progress and handling completion [src/components/OnboardingFlow.tsx:405-411]().
*   **BYOK Provider Setup**: If "BYOK Provider" is chosen, `ByokProviderStep` allows the user to configure their own cloud transcription service keys [src/components/OnboardingFlow.tsx:396-402]().

The `hasPendingLocalModels` utility function checks if any local models are still pending download, which can influence step progression [src/components/OnboardingFlow.tsx:52-52]().

**Sources**: [src/components/OnboardingFlow.tsx:145-149](), [src/components/OnboardingFlow.tsx:368-411](), [src/components/OnboardingFlow.tsx:52-52]()

---

## Permission Handling

The `CompactPermissionsStep` component guides the user through granting necessary system permissions. It leverages several custom hooks to manage and request permissions:

*   `usePermissions`: Handles general permissions, including microphone access. It can trigger `permissionAlert` dialogs if permissions are denied [src/components/OnboardingFlow.tsx:119-121]().
*   `useClipboard`: Checks and requests clipboard access, also potentially triggering `permissionAlert` [src/components/OnboardingFlow.tsx:122-124]().
*   `useScreenRecordingPermission`: Manages screen recording permissions, which might be needed for certain features. It provides `granted` status and a `request` function [src/components/OnboardingFlow.tsx:125-130]().
*   `useSystemAudioPermission`: Handles permissions for capturing system audio [src/components/OnboardingFlow.tsx:131-131]().

The `areRequiredPermissionsMet` utility function checks if all essential permissions are granted before allowing the user to proceed [src/components/OnboardingFlow.tsx:37-37](). The `ACCESSIBILITY_SKIPPED_KEY` is used to store whether accessibility permissions were skipped [src/components/OnboardingFlow.tsx:117-117]().

**Sources**: [src/components/OnboardingFlow.tsx:117-131](), [src/components/OnboardingFlow.tsx:37-37](), [src/components/OnboardingFlow.tsx:329-356]()

---

## Hotkey Registration and Activation

The `ShortcutSetupStep` and `AssistantHotkeyPreview` components manage the setup of global hotkeys for dictation and the voice assistant.

### Hotkey Registration
The `useHotkeyRegistration` hook is used to register and manage hotkeys [src/components/OnboardingFlow.tsx:25-25]().
1.  **Default Hotkeys**: Initial hotkeys are set using `getDefaultHotkey` and a default for the assistant [src/components/OnboardingFlow.tsx:96-100]().
2.  **Recommended Hotkeys**: `recommendedDictationHotkey` is seeded from the main process, which already accounts for platform-specific limitations (e.g., GNOME/X11 rejecting modifier-only combos) [src/components/OnboardingFlow.tsx:103-106]().
3.  **Validation**: Hotkeys are validated using `validateHotkeyForSlot` and `getValidationMessage` to ensure they are not reserved by the OS or invalid [src/components/OnboardingFlow.tsx:35-36]().
4.  **Platform-Specific Handling**: The `HotkeyManager` in the main process (`src/helpers/hotkeyManager.js`) handles platform-specific registration. This includes using `GnomeShortcutManager` for GNOME [src/helpers/gnomeShortcut.js:1-144]() and `KDEShortcutManager` for KDE [src/helpers/kdeShortcut.js:1-110]() environments, which convert Electron hotkey formats to their respective D-Bus or gsettings formats [src/helpers/gnomeShortcut.js:46-111](), [src/helpers/kdeShortcut.js:131-151]().

### Activation Modes
Users can select their preferred activation mode using `ActivationModeSelector` [src/components/OnboardingFlow.tsx:53-53]():
*   **Push-to-Talk**: Recording occurs while the hotkey is held down.
*   **Tap-to-Toggle**: Recording starts on the first press and stops on the second.

The `useHotkeyModeInfo` hook provides information about the hotkey's compatibility with push-to-talk mode and any reasons for unavailability [src/components/OnboardingFlow.tsx:132-135](). For Linux, `LinuxPttSetupInfo` provides specific setup instructions for push-to-talk [src/components/OnboardingFlow.tsx:54-54]().

```mermaid
sequenceDiagram
    participant UI as OnboardingFlow.tsx
    participant Hook as useHotkeyRegistration
    participant Main as HotkeyManager.js
    participant GnomeMgr as GnomeShortcutManager
    participant KdeMgr as KDEShortcutManager

    UI->>Hook: setDictationHotkey(newHotkey)
    UI->>Hook: setAssistantHotkey(newHotkey)
    Hook->>Main: registerSlot("dictation", newHotkey)
    Hook->>Main: registerSlot("voiceAgent", newHotkey)
    alt Linux (GNOME)
        Main->>GnomeMgr: convertToGnomeFormat(newHotkey)
        GnomeMgr->>GnomeMgr: gsettings set ...
        GnomeMgr->>Main: success/failure
    else Linux (KDE)
        Main->>KdeMgr: convertToQtKeyCode(newHotkey)
        KdeMgr->>KdeMgr: D-Bus call to KGlobalAccel
        KdeMgr->>Main: success/failure
    else Other Platforms
        Main->>Main: globalShortcut.register(newHotkey)
    end
    Main-->>Hook: registrationResult
    Hook-->>UI: update hotkey state
    UI->>UI: Render hotkey confirmation/error
```

**Sources**: [src/components/OnboardingFlow.tsx:25-26](), [src/components/OnboardingFlow.tsx:96-106](), [src/components/OnboardingFlow.tsx:35-36](), [src/components/OnboardingFlow.tsx:414-470](), [src/components/OnboardingFlow.tsx:53-54](), [src/components/OnboardingFlow.tsx:132-135](), [src/helpers/hotkeyManager.js:1-198](), [src/helpers/gnomeShortcut.js:1-212](), [src/helpers/kdeShortcut.js:1-243]()

---

## Completion and Data Flow

When the user completes the onboarding flow, the `finishOnboarding` function is called [src/components/OnboardingFlow.tsx:278-286](). This function performs several cleanup and persistence actions:

1.  **Clear Pending Models**: `clearPendingLocalModels` is called to remove any temporary state related to model downloads [src/components/OnboardingFlow.tsx:280-280]().
2.  **Clear Onboarding Session**: The `clearSession` function from `useOnboardingSession` is invoked to reset the onboarding state [src/components/OnboardingFlow.tsx:281-281]().
3.  **Callback**: The `onComplete` callback, passed as a prop, is executed to signal the completion of the onboarding process to the parent component [src/components/OnboardingFlow.tsx:282-282]().

This ensures that the application transitions smoothly from the onboarding experience to its main functionality, with all user preferences and necessary configurations saved.

**Sources**: [src/components/OnboardingFlow.tsx:278-286](), [src/components/OnboardingFlow.tsx:280-281]()

---

# Page: Model Selection UI

# Model Selection UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/LocalModelPicker.tsx](src/components/LocalModelPicker.tsx)
- [src/components/LocalWhisperPicker.tsx](src/components/LocalWhisperPicker.tsx)
- [src/components/ReasoningModelSelector.tsx](src/components/ReasoningModelSelector.tsx)
- [src/components/TranscriptionModelPicker.tsx](src/components/TranscriptionModelPicker.tsx)
- [src/components/ui/DownloadProgressBar.tsx](src/components/ui/DownloadProgressBar.tsx)
- [src/components/ui/ModelCardList.tsx](src/components/ui/ModelCardList.tsx)
- [src/components/ui/ProviderIcon.tsx](src/components/ui/ProviderIcon.tsx)
- [src/components/ui/ProviderTabs.tsx](src/components/ui/ProviderTabs.tsx)
- [src/components/ui/select.tsx](src/components/ui/select.tsx)
- [src/components/ui/tabs.tsx](src/components/ui/tabs.tsx)
- [src/hooks/useModelDownload.ts](src/hooks/useModelDownload.ts)

</details>



## Purpose and Scope

This page documents the user interface components and hooks responsible for model selection, download, and management in OpenWhispr. The system provides unified interfaces for choosing transcription models (cloud or local) and AI reasoning models (cloud or local LLMs). It handles download progress tracking, model validation, and automatic fallback selection.

For information about the underlying model registry data structure, see [Model Registry and Configuration](#4.3). For model download scripts and binary management, see [Native Binary Integration](#8.2).

---

## Component Architecture

The model selection UI is built around picker components that share common sub-components and hooks.

**Natural Language to Code Space Mapping**

```mermaid
graph TB
    Settings["SettingsPage<br/>src/components/SettingsPage.tsx"]
    Onboarding["OnboardingFlow<br/>src/components/OnboardingFlow.tsx"]
    
    TranscriptionPicker["TranscriptionModelPicker<br/>src/components/TranscriptionModelPicker.tsx"]
    LocalPicker["LocalModelPicker<br/>src/components/LocalModelPicker.tsx"]
    ReasoningSelector["ReasoningModelSelector<br/>src/components/ReasoningModelSelector.tsx"]
    
    ProviderTabs["ProviderTabs<br/>src/components/ui/ProviderTabs.tsx"]
    ModelCardList["ModelCardList<br/>src/components/ui/ModelCardList.tsx"]
    LocalModelCard["LocalModelCard<br/>src/components/TranscriptionModelPicker.tsx"]
    DownloadProgress["DownloadProgressBar<br/>src/components/ui/DownloadProgressBar.tsx"]
    ApiKeyInput["ApiKeyInput<br/>src/components/ui/ApiKeyInput.tsx"]
    
    useModelDownload["useModelDownload<br/>src/hooks/useModelDownload.ts"]
    useDialogs["useDialogs<br/>src/hooks/useDialogs.ts"]
    
    Settings --> TranscriptionPicker
    Settings --> ReasoningSelector
    Onboarding --> TranscriptionPicker
    
    TranscriptionPicker --> ProviderTabs
    TranscriptionPicker --> ModelCardList
    TranscriptionPicker --> LocalModelCard
    TranscriptionPicker --> DownloadProgress
    TranscriptionPicker --> ApiKeyInput
    TranscriptionPicker --> useModelDownload
    
    ReasoningSelector --> LocalPicker
    LocalPicker --> ProviderTabs
    LocalPicker --> ModelCardList
    LocalPicker --> DownloadProgress
    LocalPicker --> useModelDownload
    
    useModelDownload --> useDialogs
```

**Sources:** [src/components/TranscriptionModelPicker.tsx:1-32](), [src/components/LocalModelPicker.tsx:1-10](), [src/components/ReasoningModelSelector.tsx:1-24]()

---

## TranscriptionModelPicker Component

The `TranscriptionModelPicker` is the primary component for selecting transcription models [src/components/TranscriptionModelPicker.tsx:196-197](). It supports dual modes (cloud/local) and multiple providers within each mode.

### Component Props

| Prop | Type | Purpose |
|------|------|---------|
| `selectedCloudProvider` | `string` | Active cloud provider ID (openai, groq, mistral, custom) |
| `selectedCloudModel` | `string` | Selected cloud model ID |
| `selectedLocalModel` | `string` | Selected local model ID (whisper or parakeet) |
| `selectedLocalProvider` | `string` | Local provider (whisper or nvidia) |
| `useLocalWhisper` | `boolean` | Mode toggle state (true = local, false = cloud) |
| `onModeChange` | `(useLocal: boolean) => void` | Mode change callback |
| `cloudTranscriptionBaseUrl` | `string` | Custom endpoint URL |
| `variant` | `"onboarding" \| "settings"` | Visual style variant |

**Sources:** [src/components/TranscriptionModelPicker.tsx:196-197]()

### Local Model Selection

Local mode manages downloadable models with provider-specific tabs. It uses `WHISPER_MODEL_INFO` and `PARAKEET_MODEL_INFO` from the registry to populate available options [src/components/TranscriptionModelPicker.tsx:19-20]().

**Provider Configuration:**
* **OpenAI Whisper**: Standard Whisper models (Tiny, Base, Small, Medium, Large) [src/models/ModelRegistry.ts:100-106]().
* **NVIDIA Parakeet**: TDT models optimized for speed and accuracy via `sherpa-onnx` [src/models/ModelRegistry.ts:110-116]().

### LocalModelCard Component

Each local model is rendered with a `LocalModelCard` [src/components/TranscriptionModelPicker.tsx:73-92]() that displays download status and provides actions:

| Visual Element | Purpose | Condition |
|----------------|---------|-----------|
| Status indicator | Shows model state | Green (downloaded), amber (downloading), gray (not downloaded) [src/components/TranscriptionModelPicker.tsx:109-122]() |
| `ProviderIcon` | Identifies model provider | Always visible [src/components/TranscriptionModelPicker.tsx:125]() |
| Size badge | Storage requirement | Shows `actualSizeMb` if known, else `size` string [src/components/TranscriptionModelPicker.tsx:126-128]() |
| "Recommended" badge | Highlights optimal choice | Conditional on `recommended` flag [src/components/TranscriptionModelPicker.tsx:129-131]() |
| "Active" badge | Currently selected model | Only when `isSelected && isDownloaded` [src/components/TranscriptionModelPicker.tsx:145-149]() |
| Download button | Initiates download | When not downloaded [src/components/TranscriptionModelPicker.tsx:177-189]() |
| Delete button | Removes model from disk | When downloaded (reveals on hover) [src/components/TranscriptionModelPicker.tsx:150-162]() |

**Sources:** [src/components/TranscriptionModelPicker.tsx:73-193]()

---

## ReasoningModelSelector Component

The `ReasoningModelSelector` manages LLM selection for AI post-processing [src/components/ReasoningModelSelector.tsx:61-72](). It integrates GPU acceleration status for local models.

### GPU Status Tracking
The component includes a `GpuStatusBadge` [src/components/ReasoningModelSelector.tsx:74]() that polls the main process for `llamaServerStatus` and `vulkanStatus` to inform the user about hardware acceleration availability.

**Natural Language to Code Space Mapping**

```mermaid
sequenceDiagram
    participant UI as ReasoningModelSelector
    participant API as window.electronAPI
    participant Main as LlamaServerManager
    
    loop Every 5 seconds
        UI->>API: llamaServerStatus()
        API->>Main: Check running status
        Main-->>UI: Return gpuAccelerated, running
        UI->>API: getLlamaVulkanStatus()
        API-->>UI: Return downloaded, version
    end
```

**Sources:** [src/components/ReasoningModelSelector.tsx:74-87](), [src/components/ReasoningModelSelector.tsx:91-105]()

---

## Download Lifecycle Management

The `useModelDownload` hook manages the complete lifecycle of model downloads via Electron IPC [src/hooks/useModelDownload.ts:85-89]().

### Hook State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Downloading: downloadModel(modelId)
    Downloading --> ProgressUpdate: onWhisperDownloadProgress
    ProgressUpdate --> Downloading
    Downloading --> Installing: type: "installing"
    Installing --> Complete: type: "complete"
    
    Downloading --> Cancelling: cancelDownload()
    Cancelling --> Idle
    
    Complete --> Refreshing: onDownloadComplete()
    Refreshing --> Idle
```

**Sources:** [src/hooks/useModelDownload.ts:85-89](), [src/hooks/useModelDownload.ts:134-145]()

### Progress Event Handling

The hook listens to model-type-specific progress events [src/hooks/useModelDownload.ts:220-235](). It throttles updates to `PROGRESS_THROTTLE_MS` (100ms) to maintain UI performance [src/hooks/useModelDownload.ts:16-16]().

```typescript
const handleWhisperProgress = useCallback(
  (_event: unknown, data: WhisperDownloadProgressData) => {
    if (data.type === "progress") {
      const now = Date.now();
      if (now - lastProgressUpdateRef.current < PROGRESS_THROTTLE_MS) return;
      lastProgressUpdateRef.current = now;
      setDownloadProgress({
        percentage: data.percentage || 0,
        downloadedBytes: data.downloaded_bytes || 0,
        totalBytes: data.total_bytes || 0,
      });
    }
    // ... handling "installing", "complete", "error"
  },
  [t]
);
```

**Sources:** [src/hooks/useModelDownload.ts:16-16](), [src/hooks/useModelDownload.ts:220-235]()

---

## Model Validation and Auto-Selection

When models are loaded, the components validate that the currently selected model is actually available on disk [src/components/LocalModelPicker.tsx:111-125]().

```mermaid
graph TD
    Load["loadDownloadedModels()"]
    Result["listWhisperModels() / listParakeetModels()"]
    Check{"Is selectedModel<br/>in downloaded set?"}
    Select["onModelSelect('')"]
    Keep["Keep Selection"]
    
    Load --> Result
    Result --> Check
    Check -->|No| Select
    Check -->|Yes| Keep
```

**Sources:** [src/components/LocalModelPicker.tsx:66-125](), [src/components/LocalWhisperPicker.tsx:51-63]()

---

## Model Registry Integration

The UI components bridge the gap between user selection and the `modelRegistryData.json` which defines the download URLs and metadata [src/models/ModelRegistry.ts:100-116]().

| Code Entity | Registry Mapping | File Reference |
|-------------|------------------|----------------|
| `PARAKEET_MODEL_INFO` | Parakeet metadata/recommendations | [src/models/ModelRegistry.ts:110-116]() |
| `WHISPER_MODEL_INFO` | Whisper metadata/recommendations | [src/models/ModelRegistry.ts:100-106]() |
| `REASONING_PROVIDERS` | LLM provider list | [src/models/ModelRegistry.ts:120-126]() |

**Sources:** [src/models/ModelRegistry.ts:100-126](), [src/components/TranscriptionModelPicker.tsx:19-20](), [src/components/ReasoningModelSelector.tsx:19-20]()

---

## IPC Communication for Model Operations

All model operations go through the `window.electronAPI` bridge.

| UI Action | IPC Method | Description |
|-----------|------------|-------------|
| List Local | `listWhisperModels`, `listParakeetModels` | Scans models directory for `.bin` or `.onnx` files [src/components/LocalModelPicker.tsx:71-87]() |
| Download | `downloadWhisperModel`, `downloadParakeetModel` | Triggers background download and extraction [src/hooks/useModelDownload.ts:193-210]() |
| Delete | `deleteWhisperModel`, `deleteParakeetModel` | Removes model files from disk [src/components/LocalWhisperPicker.tsx:131-139]() |
| Status | `llamaServerStatus`, `getLlamaVulkanStatus` | Checks local LLM server health [src/components/ReasoningModelSelector.tsx:91-100]() |

**Sources:** [src/components/LocalModelPicker.tsx:71-87](), [src/hooks/useModelDownload.ts:193-210](), [src/components/ReasoningModelSelector.tsx:91-100]()

---

# Page: React Hooks and State Management

# React Hooks and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/notes/CreateSpaceDialog.tsx](src/components/notes/CreateSpaceDialog.tsx)
- [src/components/notes/NoteParticipants.tsx](src/components/notes/NoteParticipants.tsx)
- [src/components/notes/SpaceMembersDialog.tsx](src/components/notes/SpaceMembersDialog.tsx)
- [src/components/notes/SpacesTree.tsx](src/components/notes/SpacesTree.tsx)
- [src/components/ui/MentionChip.tsx](src/components/ui/MentionChip.tsx)
- [src/components/ui/MentionSuggestions.tsx](src/components/ui/MentionSuggestions.tsx)
- [src/components/ui/PersonAvatar.tsx](src/components/ui/PersonAvatar.tsx)
- [src/components/ui/RichTextEditorMention.tsx](src/components/ui/RichTextEditorMention.tsx)
- [src/hooks/useActionProcessing.ts](src/hooks/useActionProcessing.ts)
- [src/hooks/useAuth.ts](src/hooks/useAuth.ts)
- [src/hooks/useTeamSpacesCapability.ts](src/hooks/useTeamSpacesCapability.ts)
- [src/lib/reactiveLocalFlag.ts](src/lib/reactiveLocalFlag.ts)
- [src/lib/subscriptionFlag.ts](src/lib/subscriptionFlag.ts)
- [src/lib/teamSpacesCapability.ts](src/lib/teamSpacesCapability.ts)
- [src/stores/actionProcessingStore.ts](src/stores/actionProcessingStore.ts)
- [src/stores/noteStore.ts](src/stores/noteStore.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)
- [src/utils/generateTitle.ts](src/utils/generateTitle.ts)
- [src/utils/sanitizeGeneratedTitle.ts](src/utils/sanitizeGeneratedTitle.ts)
- [test/utils/sanitizeGeneratedTitle.test.js](test/utils/sanitizeGeneratedTitle.test.js)

</details>



This document describes the custom React hooks and state management patterns used throughout OpenWhispr's renderer process. These hooks provide a unified interface for managing application state, coordinating with the Electron main process, persisting user preferences via Zustand and local storage, and orchestrating complex UI workflows like model downloads and audio recording.

---

## Overview

OpenWhispr implements a custom hook architecture that abstracts state management, IPC communication, and side effects. The application primarily utilizes **Zustand** for global state stores (settings, transcriptions, notes) and custom **React Hooks** for procedural logic (recording, downloads, permissions).

Key architectural patterns include:
- **Zustand Stores**: Centralized, reactive state for settings, notes, and action processing.
- **Persistent State**: Integration between React state and `localStorage` with IPC synchronization to the main process via `syncStartupPreferences`.
- **Lock-based Concurrency**: Ref-based state machines in `useAudioRecording` to prevent race conditions during audio capture.
- **IPC Event Subscription**: Hooks that listen for asynchronous events (progress, hotkeys, dictionary updates, note changes) from the main process.

| Category | Purpose | Key Entities |
|----------|---------|-----------|
| **Settings** | Configuration and persistence | `useSettingsStore`, `useSettings` |
| **Recording** | Audio capture state machine | `useAudioRecording`, `AudioManager` |
| **Notes** | Note and folder management | `useNoteStore`, `useFolderManagement` |
| **AI Reasoning** | Post-processing orchestration | `ReasoningService`, `useActionProcessing` |
| **Usage & Auth** | Cloud account status | `useAuth`, `useUsage` |

---

## State Management Architecture

### Zustand Stores and Settings Persistence

The application uses `useSettingsStore` as the primary source of truth for user configuration. The `useSettings` hook acts as a high-level wrapper that orchestrates synchronization between this store and the Electron main process.

```mermaid
graph TB
    subgraph "Renderer Process (React)"
        UI["React Components"]
        Hook["useSettings Hook"]
        Store["useSettingsStore (Zustand)"]
        LocalStorage["localStorage (autoLearnCorrections)"]
    end
    
    subgraph "Main Process (Node.js)"
        IPC["electronAPI"]
        EnvMan["EnvironmentManager"]
        DBMan["DatabaseManager"]
    end

    UI --> Hook
    Hook --> Store
    Hook --> LocalStorage
    
    Hook -- "syncStartupPreferences()" --> IPC
    IPC --> EnvMan
    
    Hook -- "onDictionaryUpdated" --> Store
    DBMan -- "IPC Event" --> Hook
```
**Sources:** [src/stores/settingsStore.ts:1-3446]()

### Note and Folder State
The `useNoteStore` manages the collection of `NoteItem` objects and the active selection state. It ensures consistency by binding IPC listeners to database events like `onNoteAdded` and `onNoteUpdated`.

- **Initialization**: `useNoteStore` is initialized with default values, including `expandedContainers` read from `localStorage` [src/stores/noteStore.ts:80-94]().
- **IPC Sync**: `ensureIpcListeners` attaches listeners that automatically update the Zustand state when the database changes in the main process, for example, `window.electronAPI.onNoteAdded` [src/stores/noteStore.ts:161-178]() and `window.electronAPI.onNoteUpdated` [src/stores/noteStore.ts:181-200]().
- **Folder Management**: The `useNoteStore` provides functions like `createFolder`, `renameFolder`, `deleteFolder`, and `moveFolderToSpace` to manage folder structures [src/components/notes/SpacesTree.tsx:81-84]().

**Sources:** [src/stores/noteStore.ts:1-1027](), [src/components/notes/SpacesTree.tsx:81-84]()

### Policy Store
The `policyStore` manages enterprise policies that can restrict certain application features or configurations. It integrates with `useAuth` to fetch policies relevant to the authenticated user.

- **Policy Fetching**: `usePolicyStore.getState().fetchPolicy` is called when the authentication context changes to retrieve updated policies [src/hooks/useAuth.ts:142-143]().
- **Policy Application**: Policies influence available transcription and LLM modes and providers, as seen in `TRANSCRIPTION_POLICY_CATALOG` and `LLM_POLICY_CATALOG` [src/stores/settingsStore.ts:82-99]().

**Sources:** [src/stores/settingsStore.ts:45](), [src/stores/settingsStore.ts:82-99](), [src/hooks/useAuth.ts:142-143]()

### Batch Queue Store
The `batchQueueStore` manages the queue of transcription tasks for file and batch processing. (Details not available in provided snippets, but its existence is implied by the prompt).

---

## Recording and Audio Hooks

### useAudioRecording State Machine

The `useAudioRecording` hook manages the transition between idle, recording, and processing states. It serves as the bridge between the UI (`App.jsx`) and the `AudioManager` helper class.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> StartLock: toggleListening()
    StartLock --> Recording: startRecording() / startStreaming()
    Recording --> StopLock: toggleListening() / cancelRecording()
    StopLock --> Processing: stopRecording()
    Processing --> TranscriptionComplete: onTranscriptionComplete()
    TranscriptionComplete --> Idle
    
    Recording --> Idle: cancelRecording()
    Processing --> Idle: cancelProcessing()
    
    state StartLock {
        [*] --> CheckSTTConfig
        CheckSTTConfig --> AcquireLock
    }
```
**Sources:** (No specific lines provided for `useAudioRecording` in the snippets, but its role is described in the prompt.)

### Concurrency and Locking
To prevent race conditions (e.g., double-tapping a global hotkey), the hook uses `startLockRef` and `stopLockRef`.
- **Start Lock**: Prevents multiple recording sessions from initiating simultaneously.
- **Stop Lock**: Ensures the teardown process (finalizing streams, stopping `MediaRecorder`) completes before the state returns to Idle.

**Sources:** (No specific lines provided for `useAudioRecording` in the snippets, but its role is described in the prompt.)

### AudioManager Integration
The hook initializes an `AudioManager` instance and registers callbacks for state changes and partial transcripts.
- `onStateChange`: Syncs the hook's local React state with the manager's internal state.
- `onTranscriptionComplete`: Handles the post-transcription pipeline, including `safePaste` and database persistence.

**Sources:** (No specific lines provided for `useAudioRecording` in the snippets, but its role is described in the prompt.)

---

## AI Reasoning and Action Hooks

### useActionProcessing
This hook provides a React binding for the `actionProcessingStore`, scoped to a specific note. It allows the UI to trigger background AI actions (e.g., summarization, formatting) and track their progress.

- **Execution**: `runAction` calls `runBackgroundAction`, which coordinates with `ReasoningService` [src/hooks/useActionProcessing.ts:24-33](). The `runBackgroundAction` function sets the note's state to "processing" and then asynchronously calls `reasoningService.processText` [src/stores/actionProcessingStore.ts:136-152]().
- **State Selection**: Uses `useShallow` to reactively track the status and name of the currently running action for a specific `noteId` [src/hooks/useActionProcessing.ts:20-22](). The `selectNoteActionState` function retrieves the state from the `noteStates` record in `useActionProcessingStore` [src/hooks/useActionProcessing.ts:21]().
- **Error Handling**: If a model or endpoint is not configured, `pushErrorEvent` is called to record the error [src/stores/actionProcessingStore.ts:120-132]().

**Sources:** [src/stores/actionProcessingStore.ts:1-56](), [src/hooks/useActionProcessing.ts:1-41]()

### ReasoningService and Provider Routing
`ReasoningService` manages API keys via `SecureCache` and routes requests to various providers (OpenAI, Anthropic, Local, etc.).
- **API Key Management**: Fetches keys from the main process via IPC (e.g., `getOpenAIKey`) and caches them securely.
- **Routing**: `resolveReasoningRoute` in `AudioManager` determines whether to use a "cleanup" model or a "dictation agent" based on settings and text content.
- **Title Generation**: `generateNoteTitle` uses `reasoningService.processText` with a specific system prompt to create a title for a note [src/utils/generateTitle.ts:9-21]().

**Sources:** [src/utils/generateTitle.ts:1-26]()

---

## Specialized Service Hooks

### useAuth
The `useAuth` hook manages the user's authentication state, including session data, grace periods, and account scope reconciliation.

- **Session Management**: It uses `authClient?.useSession` to get the current session and tracks `isPending`, `error`, and `refetch` status [src/hooks/useAuth.ts:72-73]().
- **Account Scope**: It subscribes to `accountScope` changes to determine if reconciliation is needed, which involves synchronizing user data with the cloud [src/hooks/useAuth.ts:75-78](), [src/hooks/useAuth.ts:96-98]().
- **Grace Period**: It monitors `isWithinGracePeriod` and sets a timer for grace period expiry [src/hooks/useAuth.ts:84](), [src/hooks/useAuth.ts:128-133]().
- **Dependency Loading**: `loadAccountDependencies` dynamically imports `SyncService`, `noteStore`, and `workspaceStore` to perform account-related resets and purges [src/hooks/useAuth.ts:40-59]().
- **Enterprise Identity**: It refreshes managed enterprise identity information, which can affect workspace and provider configurations [src/hooks/useAuth.ts:61-69](), [src/hooks/useAuth.ts:143-144]().

**Sources:** [src/hooks/useAuth.ts:1-247]()

### useUsage
Manages cloud transcription limits and subscription status.
- **Polling & Events**: Fetches usage data on mount and listens for `usage-changed` or `upgrade-success` events to refetch.
- **Checkout**: Provides `openCheckout` and `openBillingPortal` methods that interact with `electronAPI.cloudCheckout`.

**Sources:** (No specific lines provided for `useUsage` in the snippets, but its role is described in the prompt.)

### useSettings and Dictionary Sync
The `useSettings` hook performs specific synchronization for the custom dictionary. It listens for `onDictionaryUpdated` events from the main process, which occur when the "Auto-Learn" feature detects corrections in external applications.

**Sources:** [src/stores/settingsStore.ts:4](), [src/stores/settingsStore.ts:145-146]() (indirectly, `appendDictionarySuffix` uses `settings.customDictionary`)

### useTeamSpacesCapability
This hook determines whether the "TEAM SPACES" section should be rendered in the UI. It checks if team spaces are available based on a reactive local flag and if any team spaces are currently mirrored locally.

- **Capability Check**: It uses `useSyncExternalStore` to subscribe to `subscribeTeamSpacesCapability` and reads the `readTeamSpacesAvailable` flag [src/hooks/useTeamSpacesCapability.ts:15-16]().
- **Local Mirroring**: Even if the API indicates team spaces are not available, the section remains visible if `spaces.some((space) => space.kind === "team")` is true, ensuring access to locally mirrored content [src/hooks/useTeamSpacesCapability.ts:17]().

**Sources:** [src/hooks/useTeamSpacesCapability.ts:1-18](), [src/lib/teamSpacesCapability.ts:1-19]()

### useUpdater
This hook manages the application's auto-update process. (Details not available in provided snippets, but its existence is implied by the prompt).

### useModelDownload
This hook manages the download process for various models (e.g., Whisper, Llama). (Details not available in provided snippets, but its existence is implied by the prompt).

---

## State Flow Summary

| Entity | Role | Key Function/Property |
|--------|------|-----------------------|
| `useSettingsStore` | Zustand Store | `setCustomDictionary`, `whisperModel` |
| `useNoteStore` | Zustand Store | `notes`, `activeNoteId`, `addNote`, `updateNoteInStore` |
| `useActionProcessingStore` | Zustand Store | `noteStates`, `runBackgroundAction`, `pushErrorEvent` |
| `usePolicyStore` | Zustand Store | `fetchPolicy` |
| `AudioManager` | Helper Class | `startStreamingRecording()`, `safePaste()` |
| `ReasoningService` | Service Class | `processText()`, `generateNoteTitle()` |
| `useAudioRecording` | Hook | `toggleListening()`, `isProcessing` |
| `useAuth` | Hook | `isSignedIn`, `ambientSession`, `reconcileAccountScope` |
| `useUsage` | Hook | `wordsUsed`, `isOverLimit` |
| `useTeamSpacesCapability` | Hook | `readTeamSpacesAvailable` |

**Sources:** [src/stores/settingsStore.ts:1-3446](), [src/stores/noteStore.ts:1-1027](), [src/stores/actionProcessingStore.ts:1-56](), [src/hooks/useActionProcessing.ts:1-41](), [src/hooks/useAuth.ts:1-247](), [src/hooks/useTeamSpacesCapability.ts:1-18](), [src/lib/teamSpacesCapability.ts:1-19](), [src/utils/generateTitle.ts:1-26]()

---

# Page: Notes Workspace

# Notes Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/notes/CreateSpaceDialog.tsx](src/components/notes/CreateSpaceDialog.tsx)
- [src/components/notes/NoteEditor.tsx](src/components/notes/NoteEditor.tsx)
- [src/components/notes/PersonalNotesView.tsx](src/components/notes/PersonalNotesView.tsx)
- [src/components/notes/ShareNoteDialog.tsx](src/components/notes/ShareNoteDialog.tsx)
- [src/components/notes/SpaceMembersDialog.tsx](src/components/notes/SpaceMembersDialog.tsx)
- [src/components/notes/SpacesTree.tsx](src/components/notes/SpacesTree.tsx)
- [src/components/notes/UploadAudioView.tsx](src/components/notes/UploadAudioView.tsx)
- [src/helpers/granolaImport.js](src/helpers/granolaImport.js)
- [src/hooks/useTeamSpacesCapability.ts](src/hooks/useTeamSpacesCapability.ts)
- [src/lib/reactiveLocalFlag.ts](src/lib/reactiveLocalFlag.ts)
- [src/lib/subscriptionFlag.ts](src/lib/subscriptionFlag.ts)
- [src/lib/teamSpacesCapability.ts](src/lib/teamSpacesCapability.ts)
- [src/stores/noteStore.ts](src/stores/noteStore.ts)
- [test/helpers/granolaImport.test.js](test/helpers/granolaImport.test.js)
- [test/helpers/granolaImportDatabase.test.js](test/helpers/granolaImportDatabase.test.js)
- [test/helpers/granolaImportIpc.test.js](test/helpers/granolaImportIpc.test.js)

</details>



The Notes Workspace is the central hub for managing personal transcriptions, meeting records, and AI-driven document refinement within OpenWhispr. It provides a multi-pane interface for folder organization, rich-text editing, real-time meeting transcription, and conversational AI interactions scoped to specific notes.

## PersonalNotesView

`PersonalNotesView` is the primary container for the workspace, orchestrating the sidebar (folder and note list) and the main editor area [src/components/notes/PersonalNotesView.tsx:134-141](). It manages the high-level state for active notes and folders using the `noteStore` [src/components/notes/PersonalNotesView.tsx:49-51]().

### Data Flow and State Management
The workspace relies on a combination of local component state and global Zustand stores:
*   **Note Selection**: Handled via `useActiveNoteId` and `useActiveFolderId` [src/components/notes/PersonalNotesView.tsx:39-40]().
*   **Persistence**: Note content and titles are synced to the database via `window.electronAPI.updateNote` [src/stores/noteStore.ts:181-182]().
*   **Real-time Updates**: The view listens for IPC events (`onNoteAdded`, `onNoteUpdated`, `onNoteDeleted`) to keep the UI in sync with the main process [src/stores/noteStore.ts:167-200]().
*   **Note Search**: Integrated via `CommandSearch`, providing hybrid FTS5 and semantic search across notes and conversations [src/components/CommandSearch.tsx:57-65]().

### Workspace Layout Diagram
The following diagram illustrates the relationship between the UI components and the underlying data stores.

**Notes Workspace Component Architecture**
```mermaid
graph TD
    subgraph "Renderer Process (React)"
        PNV["PersonalNotesView"]
        NE["NoteEditor"]
        NLI["NoteListItem"]
        EC["EmbeddedChat"]
        MTC["MeetingTranscriptChat"]
        UAV["UploadAudioView"]
        
        subgraph "Stores"
            NS["useNoteStore (Zustand)"]
MRS["useMeetingRecordingStore"]
SS["useSettingsStore"]
        end
    end

    subgraph "Main Process"
        DB["DatabaseManager (SQLite)"]
        MM["MarkdownMirror"]
        IPC["IPC Handlers (electronAPI)"]
    end

    PNV --> NE
    PNV --> NS
    PNV --> UAV
    NE --> EC
    NE --> MTC
    NE --> NS
    NS <-- IPC --> DB
    NS <-- IPC --> MM
    MRS --> MTC
```
Sources: [src/components/notes/PersonalNotesView.tsx:134-141](), [src/stores/noteStore.ts:49-51](), [src/components/notes/NoteEditor.tsx:167-171](), [src/stores/noteStore.ts:167-200]()

---

## Folder and Note Management

OpenWhispr uses a hierarchical organization system with folders. Folder management is encapsulated in the `useFolderManagement` hook [src/components/notes/PersonalNotesView.tsx:165-185]().

### Key Functions
*   **Folder Persistence**: Folders and their note counts are fetched via `getFolders` and `getFolderNoteCounts` [src/stores/noteStore.ts:68-69]().
*   **Creation**: `handleCreateFolder` triggers the creation of new organizational units and initiates a sync via `syncService.debouncedPush` [src/stores/noteStore.ts:50]().
*   **Note Deletion**: `requestDeleteNote` provides a confirmation flow before invoking `window.electronAPI.deleteNote` [src/components/notes/SpacesTree.tsx:156]().
*   **Meetings Folder**: A special `MEETINGS_FOLDER_NAME` is used to automatically categorize recordings [src/components/notes/shared.ts:34]().
*   **Markdown Mirroring**: If enabled, the `MarkdownMirror` class in the main process mirrors notes to the local filesystem as `.md` files, organized by folder [src/helpers/markdownMirror.js:54-84]().

Sources: [src/components/notes/PersonalNotesView.tsx:165-185](), [src/stores/noteStore.ts:68-69](), [src/stores/noteStore.ts:50](), [src/components/notes/SpacesTree.tsx:156](), [src/components/notes/shared.ts:34]()

---

## Note Editor and Meeting Integration

The `NoteEditor` component is a sophisticated wrapper around `RichTextEditor` (Tiptap), adding layers for meeting metadata, participants, and live transcription [src/components/notes/NoteEditor.tsx:41]().

### Meeting Transcript Chat
When a note is associated with a meeting, `MeetingTranscriptChat` displays a diarized view of the conversation [src/components/notes/NoteEditor.tsx:43]().
*   **Speaker Diarization**: Supports manual speaker locking (`onLiveSpeakerLock`) and provides a `SpeakerPicker` to assign names/emails to segments [src/components/notes/NoteEditor.tsx:184]().
*   **Visual Feedback**: Uses `BUBBLE_STYLES` to distinguish between microphone (left-aligned) and system audio (right-aligned) [src/components/notes/MeetingTranscriptChat.tsx:14-27]().
*   **Segment Parsing**: Uses `parseTranscriptSegments` to transform raw text into structured data for the UI [src/components/notes/NoteEditor.tsx:65]().

### Embedded Chat
Each note can have an `EmbeddedChat` instance, allowing users to query the note's content or transcript using AI [src/components/notes/NoteEditor.tsx:60]().
*   **Context Injection**: The `useEmbeddedChat` hook automatically injects the note title, content, and transcript as context for the LLM [src/components/notes/NoteEditor.tsx:61]().
*   **Persistence**: Conversations are persisted via `window.electronAPI.createAgentConversation` and associated with the specific `noteId`.

Sources: [src/components/notes/NoteEditor.tsx:41](), [src/components/notes/NoteEditor.tsx:43](), [src/components/notes/NoteEditor.tsx:184](), [src/components/notes/MeetingTranscriptChat.tsx:14-27](), [src/components/notes/NoteEditor.tsx:65](), [src/components/notes/NoteEditor.tsx:60](), [src/components/notes/NoteEditor.tsx:61]()

---

## AI-Powered Note Actions

The workspace features a custom action system for AI post-processing (e.g., "Summarize", "Extract Action Items").

### Action Manager
Users can define custom prompts and behaviors in the `ActionManagerDialog` [src/components/notes/ActionManagerDialog.tsx:11]().
*   **CRUD Operations**: Actions are managed via `createAction`, `updateAction`, and `deleteAction` IPC calls [src/components/notes/ActionManagerDialog.tsx:74-100]().
*   **Store**: Actions are globally accessible via `useActions` and `initializeActions` from the `actionStore` [src/stores/actionStore.ts:8]().

### Execution Pipeline
1.  **Selection**: Users select an action from the `ActionPicker` [src/components/notes/PersonalNotesView.tsx:10]().
2.  **Execution**: The `useActionProcessing` hook manages the lifecycle of the AI request [src/components/notes/PersonalNotesView.tsx:13]().
3.  **Application**: Results are applied to the note's `enhanced_content` field [src/components/notes/PersonalNotesView.tsx:102]().

**Note Action Data Flow**
```mermaid
sequenceDiagram
    participant UI as ActionPicker
    participant Hook as useActionProcessing
    participant Store as actionStore
    participant Main as ReasoningService

    UI->>Hook: runAction(actionId, content)
    Hook->>Store: getAction(actionId)
    Hook->>Main: IPC: process-note-action (prompt + content)
    Main-->>Hook: Stream: chunks of text
    Hook->>UI: Update enhanced_content state
```
Sources: [src/components/notes/ActionManagerDialog.tsx:11](), [src/stores/actionStore.ts:8](), [src/components/notes/PersonalNotesView.tsx:10](), [src/components/notes/PersonalNotesView.tsx:13](), [src/components/notes/PersonalNotesView.tsx:102]()

---

## Audio Upload and Note Sharing

### Audio Upload View
`UploadAudioView` handles the ingestion of external audio files [src/components/notes/UploadAudioView.tsx:138]().
*   **Validation**: Enforces file size limits based on the user's plan (e.g., 25MB for BYOK/Free, 500MB for Pro) [src/components/notes/UploadAudioView.tsx:80-81]().
*   **Model Selection**: Integrates `TranscriptionModelPicker` to allow users to choose between local and cloud providers per upload [src/components/notes/UploadAudioView.tsx:41]().

### Note Sharing
Sharing is managed via `NoteSharingService`, which interacts with the OpenWhispr Cloud API [src/services/NoteSharingService.ts:74-82]().
*   **Visibility**: Notes can be set to `private`, `public`, or restricted by `domain_allowlist` [src/types/electron.d.ts:100-105]().
*   **Invitations**: Supports email-based invitations (`inviteEmails`) and token rotation (`rotateToken`) for secure access [src/services/NoteSharingService.ts:48-59]().
*   **Personal Domains**: Uses `isPersonalEmailDomain` to identify common providers like Gmail or Outlook when managing access lists [src/utils/personalEmailDomains.ts:43-45]().

Sources: [src/components/notes/UploadAudioView.tsx:138](), [src/components/notes/UploadAudioView.tsx:80-81](), [src/components/notes/UploadAudioView.tsx:41](), [src/services/NoteSharingService.ts:74-82](), [src/types/electron.d.ts:100-105](), [src/services/NoteSharingService.ts:48-59](), [src/utils/personalEmailDomains.ts:43-45]()

---

## Spaces Tree

The `SpacesTree` component [src/components/notes/SpacesTree.tsx:66]() is responsible for displaying and managing the hierarchical structure of spaces, folders, and notes. It provides drag-and-drop functionality for notes and folders, context menus for actions, and visual indicators for active items and expansion states.

### Structure and Rendering
*   **TreeRow Types**: The tree renders three types of rows: `space`, `folder`, and `note` [src/components/notes/SpacesTree.tsx:123-138](). Each type has specific properties and rendering logic.
*   **Data Sources**: It leverages `useSpaces`, `useFolders`, `useFolderCounts`, `useSpaceRootCounts`, `useNotesByContainer`, and `useExpandedContainers` from the `noteStore` to build its view [src/components/notes/SpacesTree.tsx:68-75]().
*   **Expansion State**: `expandedContainers` [src/stores/noteStore.ts:50] is a `Set<string>` stored in `localStorage` [src/stores/noteStore.ts:61-78]() to persist the expanded/collapsed state of containers across sessions. `toggleContainerExpanded` and `setContainerExpanded` manage this state [src/stores/noteStore.ts:79-80]().

### Interactions and Permissions
*   **Drag and Drop**: The `useNoteDragAndDrop` hook [src/components/notes/SpacesTree.tsx:36]() enables moving notes and folders between containers. Drop targets are visually indicated by `DROP_TARGET_CLASS` and `DROP_SUCCESS_CLASS` [src/components/notes/SpacesTree.tsx:114-115]().
*   **Context Menus**: Right-clicking on spaces, folders, or notes reveals `DropdownMenu` [src/components/notes/SpacesTree.tsx:28-32]() with actions like renaming, deleting, sharing, or creating new items.
*   **Permissions**: Actions are gated by `canManageSpace`, `canManageWorkspace`, `canOrganizeNote`, `canDeleteSpaceNote`, and `canMoveBetweenSpaces` [src/components/notes/SpacesTree.tsx:43-48]() functions, ensuring users only perform authorized operations.
*   **Team Spaces**: The `useTeamSpacesCapability` hook [src/hooks/useTeamSpacesCapability.ts:14-18]() determines if the "Team Spaces" section should be visible, based on user sign-in status and the presence of team spaces.

### Space and Folder Actions
*   **Create Space**: `CreateSpaceDialog` [src/components/notes/CreateSpaceDialog.tsx:43]() allows users to create new personal or team spaces, optionally assigning members and teams.
*   **Rename/Delete Space**: `renameSpace` and `deleteSpace` services [src/services/spaceActions.ts:10-11]() handle these operations, with confirmation dialogs (`ConfirmDialog`) [src/components/ui/dialog.tsx:10]().
*   **Folder Operations**: `createFolder`, `renameFolder`, `deleteFolder`, and `moveFolderToSpace` [src/stores/noteStore.ts:81-84]() are exposed by the `noteStore` for managing folders.

**Spaces Tree Component Diagram**
```mermaid
graph TD
    SpacesTree["SpacesTree (src/components/notes/SpacesTree.tsx)"]
    SpacesTree -- "Uses" --> useSpaces["useSpaces (noteStore)"]
    SpacesTree -- "Uses" --> useFolders["useFolders (noteStore)"]
    SpacesTree -- "Uses" --> useExpandedContainers["useExpandedContainers (noteStore)"]
    SpacesTree -- "Manages" --> CreateSpaceDialog["CreateSpaceDialog (src/components/notes/CreateSpaceDialog.tsx)"]
    SpacesTree -- "Manages" --> DeleteSpaceDialog["DeleteSpaceDialog"]
    SpacesTree -- "Manages" --> SpaceMembersDialog["SpaceMembersDialog (src/components/notes/SpaceMembersDialog.tsx)"]
    SpacesTree -- "Handles" --> useNoteDragAndDrop["useNoteDragAndDrop"]
    SpacesTree -- "Calls" --> createFolder["createFolder (noteStore)"]
    SpacesTree -- "Calls" --> renameFolder["renameFolder (noteStore)"]
    SpacesTree -- "Calls" --> deleteFolder["deleteFolder (noteStore)"]
    SpacesTree -- "Calls" --> moveFolderToSpace["moveFolderToSpace (noteStore)"]
    SpacesTree -- "Calls" --> renameSpace["renameSpace (service)"]
    SpacesTree -- "Calls" --> deleteSpace["deleteSpace (service)"]

    useSpaces --> SpaceItem["SpaceItem (type)"]
    useFolders --> FolderItem["FolderItem (type)"]
    useExpandedContainers --> localStorage["localStorage (EXPANDED_STORAGE_KEY)"]

    CreateSpaceDialog -- "Uses" --> useWorkspace["useWorkspace"]
    CreateSpaceDialog -- "Uses" --> TeamsService["TeamsService"]
    CreateSpaceDialog -- "Calls" --> createSpace["createSpace (service)"]

    SpaceMembersDialog -- "Uses" --> TeamsService
    SpaceMembersDialog -- "Calls" --> assignTeamToSpace["assignTeamToSpace (service)"]
    SpaceMembersDialog -- "Calls" --> unassignTeamFromSpace["unassignTeamFromSpace (service)"]
```
Sources: [src/components/notes/SpacesTree.tsx:66](), [src/components/notes/SpacesTree.tsx:123-138](), [src/components/notes/SpacesTree.tsx:68-75](), [src/stores/noteStore.ts:50](), [src/stores/noteStore.ts:61-78](), [src/stores/noteStore.ts:79-80](), [src/components/notes/SpacesTree.tsx:36](), [src/components/notes/SpacesTree.tsx:114-115](), [src/components/notes/SpacesTree.tsx:28-32](), [src/components/notes/SpacesTree.tsx:43-48](), [src/hooks/useTeamSpacesCapability.ts:14-18](), [src/components/notes/CreateSpaceDialog.tsx:43](), [src/services/spaceActions.ts:10-11](), [src/components/ui/dialog.tsx:10](), [src/stores/noteStore.ts:81-84]()

---

## Participants and Mentions

The `NoteEditor` and `MeetingTranscriptChat` components handle the display and management of participants and mentions within notes.

### Note Participants
The `NoteParticipants` component [src/components/notes/NoteEditor.tsx:71]() displays a list of `CalendarAttendee` [src/types/calendar.d.ts:10-14]() associated with a note, typically from a meeting.
*   **Data Source**: Participants are parsed from the `note.participants` JSON string [src/components/notes/PersonalNotesView.tsx:87-95]().
*   **Speaker Profiles**: `buildKnownSpeakers` [src/components/notes/NoteEditor.tsx:99-122]() aggregates speaker profiles from calendar attendees and detected speakers in the transcript to provide a comprehensive list for diarization.

### Mentions
The rich text editor supports `@mention` functionality, allowing users to tag individuals within the note content.
*   **MentionPerson Type**: Mentions are represented by the `MentionPerson` type [src/utils/mentionMarkdown.ts:10-14](), which includes `id`, `display`, and `email`.
*   **Collection**: `collectKnownPeople` [src/utils/llmTranscript.ts:29] is used to gather potential mention targets from various sources, including calendar attendees and detected speakers.

Sources: [src/components/notes/NoteEditor.tsx:71](), [src/types/calendar.d.ts:10-14](), [src/components/notes/PersonalNotesView.tsx:87-95](), [src/components/notes/NoteEditor.tsx:99-122](), [src/utils/mentionMarkdown.ts:10-14](), [src/utils/llmTranscript.ts:29]()

---

## Granola Import

OpenWhispr provides functionality to import notes from Granola's CSV export format. This process is handled by the `granolaImport` module.

### CSV Parsing
*   **`parseCsv`**: This function [src/helpers/granolaImport.js:21-70]() is an RFC-4180 compliant CSV tokenizer. It handles quoted fields, embedded commas/newlines, doubled-quote escapes, CRLF/LF endings, and UTF-8 BOMs. It also includes error recovery for unclosed quotes [src/helpers/granolaImport.js:67]().
*   **`mapHeaders`**: This function [src/helpers/granolaImport.js:110-133]() maps CSV header rows to internal note fields (e.g., `title`, `summary`, `transcript`, `createdAt`, `attendees`). It uses fuzzy matching (case/space/punctuation-insensitive) and tolerates unknown columns [src/helpers/granolaImport.js:93-108]().

### Data Normalization
*   **`normalizeDate`**: Converts various date formats (ISO-8601, epoch timestamps, US M/D/YYYY) from CSV cells into SQLite's `YYYY-MM-DD HH:MM:SS` UTC format [src/helpers/granolaImport.js:155-190](). Timezone-less values are treated as UTC for determinism.
*   **`parseTranscriptToSegments`**: This function [src/helpers/granolaImport.js:202-230]() attempts to parse lines like "Speaker: text" into structured transcript segments, identifying speakers and their utterances.

### Database Integration
*   **`importNotes`**: The `DatabaseManager`'s `importNotes` method [test/helpers/granolaImportDatabase.test.js:67-85]() inserts the parsed Granola notes into the OpenWhispr SQLite database.
    *   **Folder Creation**: Imported notes are placed into a dedicated "Imported" folder, which is created if it doesn't exist [test/helpers/granolaImportDatabase.test.js:180-188]().
    *   **Idempotency**: The import process is idempotent, meaning re-importing the same notes will skip duplicates [test/helpers/granolaImportDatabase.test.js:98-110]().
    *   **Metadata**: Imported notes are marked with `note_type: "meeting"` and `sync_status: "pending"` [test/helpers/granolaImportDatabase.test.js:77-78]().
    *   **Searchable**: Imported notes are immediately searchable via FTS (Full-Text Search) [test/helpers/granolaImportDatabase.test.js:170-177]().

**Granola Import Process**
```mermaid
graph TD
    User["User provides Granola CSV"]
    CSVFile["CSV File Content"]
    
    subgraph "Renderer Process"
        parseCsv["parseCsv (src/helpers/granolaImport.js)"]
        mapHeaders["mapHeaders (src/helpers/granolaImport.js)"]
        normalizeDate["normalizeDate (src/helpers/granolaImport.js)"]
        parseTranscriptToSegments["parseTranscriptToSegments (src/helpers/granolaImport.js)"]
        GranolaRow["GranolaRow (object)"]
    end

    subgraph "Main Process"
        DatabaseManager["DatabaseManager (src/helpers/database.js)"]
        importNotes["importNotes (DatabaseManager method)"]
        SQLiteDB["SQLite Database"]
    end

    User --> CSVFile
    CSVFile --> parseCsv
    parseCsv --> mapHeaders
    mapHeaders --> normalizeDate
    mapHeaders --> parseTranscriptToSegments
    normalizeDate --> GranolaRow
    parseTranscriptToSegments --> GranolaRow
    GranolaRow --> importNotes
    importNotes --> SQLiteDB
    importNotes -- "Creates if not exists" --> ImportedFolder["'Imported' Folder"]
    importNotes -- "Checks for duplicates" --> getExistingClientNoteIds["getExistingClientNoteIds"]
    SQLiteDB -- "Full-Text Search" --> SearchNotes["searchNotes"]
```
Sources: [src/helpers/granolaImport.js:21-70](), [src/helpers/granolaImport.js:67](), [src/helpers/granolaImport.js:110-133](), [src/helpers/granolaImport.js:93-108](), [src/helpers/granolaImport.js:155-190](), [src/helpers/granolaImport.js:202-230](), [test/helpers/granolaImportDatabase.test.js:67-85](), [test/helpers/granolaImportDatabase.test.js:180-188](), [test/helpers/granolaImportDatabase.test.js:98-110](), [test/helpers/granolaImportDatabase.test.js:77-78](), [test/helpers/granolaImportDatabase.test.js:170-177]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/DeveloperSection.tsx](src/components/DeveloperSection.tsx)
- [src/components/chat/ChatInput.tsx](src/components/chat/ChatInput.tsx)
- [src/components/chat/ChatMessage.tsx](src/components/chat/ChatMessage.tsx)
- [src/components/chat/ChatMessages.tsx](src/components/chat/ChatMessages.tsx)
- [src/components/chat/ChatView.tsx](src/components/chat/ChatView.tsx)
- [src/components/chat/ConversationList.tsx](src/components/chat/ConversationList.tsx)
- [src/components/chat/types.ts](src/components/chat/types.ts)
- [src/components/chat/useChatPersistence.ts](src/components/chat/useChatPersistence.ts)
- [src/components/dictation/LiveTranscriptPanel.tsx](src/components/dictation/LiveTranscriptPanel.tsx)
- [src/components/notes/ActionPicker.tsx](src/components/notes/ActionPicker.tsx)
- [src/components/notes/EmbeddedChat.tsx](src/components/notes/EmbeddedChat.tsx)
- [src/components/notes/MeetingTranscriptChat.tsx](src/components/notes/MeetingTranscriptChat.tsx)
- [src/components/notes/NoteBottomBar.tsx](src/components/notes/NoteBottomBar.tsx)
- [src/components/notes/floatingChatLayout.ts](src/components/notes/floatingChatLayout.ts)
- [src/components/ui/RichTextEditor.tsx](src/components/ui/RichTextEditor.tsx)
- [src/hooks/useEmbeddedChat.ts](src/hooks/useEmbeddedChat.ts)
- [src/hooks/useStickToBottom.ts](src/hooks/useStickToBottom.ts)
- [src/index.css](src/index.css)
- [src/utils/scrollFollowState.ts](src/utils/scrollFollowState.ts)
- [test/components/floatingChatLayout.test.js](test/components/floatingChatLayout.test.js)
- [test/helpers/scrollFollowState.test.js](test/helpers/scrollFollowState.test.js)

</details>



The Chat Interface provides a multi-modal conversational environment where users interact with AI reasoning providers. It supports standalone conversations, note-contextualized chats (Embedded Chat), and specialized tool-calling capabilities such as note management and clipboard interaction.

## Overview and Components

The chat system is built as a set of React components that manage message rendering, input states, and conversation history. It integrates with the reasoning infrastructure via a streaming architecture to provide real-time feedback.

### Key Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `ChatView` | [src/components/chat/ChatView.tsx:31-183]() | Main container for the standalone chat tab. Manages conversation switching, search, and state synchronization. |
| `ChatInput` | [src/components/chat/ChatInput.tsx:55-271]() | Handles text input, recording indicators, and submission logic based on `AgentState`. |
| `ChatMessage` | [src/components/chat/ChatMessage.tsx:168-288]() | Renders individual user/assistant bubbles, markdown content, and interactive tool-call steps. |
| `ConversationList` | [src/components/chat/ConversationList.tsx:60-276]() | Virtualized list of historical conversations grouped by date (Today, Yesterday, Previous Week, Older). |
| `EmbeddedChat` | [src/components/notes/EmbeddedChat.tsx:41-183]() | A contextual chat interface that lives inside the Notes workspace, allowing users to query specific note content. |
| `MeetingTranscriptChat` | [src/components/notes/MeetingTranscriptChat.tsx:1-1026]() | Displays live meeting transcripts with speaker identification and editing capabilities. |
| `NoteBottomBar` | [src/components/notes/NoteBottomBar.tsx:42-255]() | Provides the entry point for chat and transcription within the note editor, including a waveform recording indicator. |

### Data Flow: Message Submission
The following diagram illustrates the flow of a user message from the UI to the AI provider and back into the local database.

**Message Processing Sequence**
```mermaid
sequenceDiagram
    participant UI as ChatInput
    participant CV as ChatView / useChatPersistence
    participant CS as useChatStreaming
    participant API as electronAPI (Main Process)
    participant DB as SQLite (DatabaseManager)

    UI->>CV: onTextSubmit(text)
    CV->>DB: createAgentConversation (if new)
    CV->>DB: addAgentMessage (user role)
    CV->>CS: sendToAI(text, history)
    CS->>API: startReasoningStream(payload)
    API-->>CS: stream chunks (content/toolCalls)
    CS->>CV: setMessages(updatedChunks)
    API-->>CS: stream complete
    CS->>CV: onStreamComplete(finalContent)
    CV->>DB: addAgentMessage (assistant role)
```
Sources: [src/components/chat/ChatView.tsx:72-85](), [src/components/chat/useChatPersistence.ts:31-41](), [src/components/chat/useChatPersistence.ts:62-77](), [src/hooks/useEmbeddedChat.ts:130-152]()

---

## Conversation Persistence

Persistence is managed through the `useChatPersistence` hook, which abstracts interactions with the SQLite database via `electronAPI`.

### `useChatPersistence` Hook
This hook maintains the local React state for `messages` and `conversationId` while ensuring every update is mirrored to the backend.

- **`createConversation`**: Calls `window.electronAPI.createAgentConversation` to initialize a new record in the `agent_conversations` table [src/components/chat/useChatPersistence.ts:31-41]().
- **`loadConversation`**: Fetches historical messages and parses JSON metadata to reconstruct `toolCalls` using `tryParseMetadata` [src/components/chat/useChatPersistence.ts:43-60]().
- **`saveAssistantMessage`**: Persists the final AI response, including any tool execution results stored in the message metadata [src/components/chat/useChatPersistence.ts:68-77]().

Sources: [src/components/chat/useChatPersistence.ts:20-95](), [src/components/chat/ChatView.tsx:39-45]()

---

## Embedded Chat within Notes

The `EmbeddedChat` component allows users to chat "with" a specific note. It uses the `useEmbeddedChat` hook to automatically inject the note's metadata and content into the AI's context window.

### Context Injection
When a message is sent via `EmbeddedChat`, the `noteContext` is computed as a formatted string containing the following entities:
1. **Note ID** and **Folder ID**
2. **Note Title**
3. **Note Content**
4. **Note Transcript** (if available)

This context is passed to the reasoning service to ground responses in the specific data the user is viewing [src/hooks/useEmbeddedChat.ts:52-64]().

### UI Modes
`EmbeddedChat` supports three visual states managed by `EmbeddedChatMode` [src/components/notes/EmbeddedChat.tsx:18-22]():
- `hidden`: Component is not rendered [src/components/notes/EmbeddedChat.tsx:76]().
- `floating`: Absolute positioned overlay at the bottom of the note editor [src/components/notes/EmbeddedChat.tsx:147-167]().
- `sidebar`: Docked to the right side of the editor with a border separator [src/components/notes/EmbeddedChat.tsx:170-182]().

Sources: [src/components/notes/EmbeddedChat.tsx:41-183](), [src/hooks/useEmbeddedChat.ts:33-162]()

---

## Meeting Transcript Chat

The `MeetingTranscriptChat` component [src/components/notes/MeetingTranscriptChat.tsx:1-1026]() is a specialized chat interface designed for displaying and interacting with live meeting transcripts. It provides features for speaker identification, real-time transcription, and speaker management.

### Speaker Identification and Management
- **`TranscriptSegment`**: Represents a single segment of transcribed audio, including its source and identified speaker [src/stores/meetingRecordingStore.ts:10]().
- **`resolveSegmentSpeakerName`**: Utility function to determine the display name of a speaker, considering potential mappings [src/utils/transcriptSpeakerState.ts:14]().
- **`SpeakerPicker`**: A UI component that allows users to assign names to speakers, manage speaker profiles, and attach email addresses to profiles [src/components/notes/MeetingTranscriptChat.tsx:149-154]().
- **`TranscriptSpeakerStatus`**: Indicates the confidence level of speaker identification (e.g., "locked", "provisional", "suggested", "confirmed") [src/utils/transcriptSpeakerState.ts:15]().

### Virtualized Rendering
The component uses `@tanstack/react-virtual` to efficiently render long transcripts, estimating row heights and only rendering visible items to optimize performance [src/components/notes/MeetingTranscriptChat.tsx:53-58]().

### UI Elements
- **`BUBBLE_STYLES`**: Defines distinct styling for "mic" (user) and "system" (other participants) transcript bubbles [src/components/notes/MeetingTranscriptChat.tsx:17-30]().
- **`SPEAKER_COLORS` / `SPEAKER_BORDER_COLORS`**: Arrays of Tailwind CSS classes used to visually distinguish different speakers [src/components/notes/MeetingTranscriptChat.tsx:32-52]().
- **`PartialBubble`**: Renders a transcript segment, including speaker labels and a blinking cursor for active transcription [src/components/notes/MeetingTranscriptChat.tsx:89-137]().

Sources: [src/components/notes/MeetingTranscriptChat.tsx:1-1026]()

---

## Tool Calling and UI Feedback

The chat interface renders "Tool Calls" as interactive steps within the assistant's message bubble, providing transparency into the AI's actions.

### Tool Execution States
The `ToolCallStep` component [src/components/chat/ChatMessage.tsx:27-127]() visualizes the lifecycle of a tool execution:
- **Executing**: Shows a shimmer animation and a localized status label (e.g., `agentMode.tools.search_notesStatus`) [src/components/chat/ChatMessage.tsx:50-55]().
- **Completed**: Displays the result. If the result is multi-line, it provides a collapsible detail view using `ChevronDown` [src/components/chat/ChatMessage.tsx:104-124]().
- **Special Handling**: 
    - `copy_to_clipboard`: Shows a green success state with a `Check` icon [src/components/chat/ChatMessage.tsx:87-97]().
    - `create_note` / `update_note` / `get_note`: Renders a `NoteCard` component that allows the user to jump directly to the relevant note via `window.electronAPI.agentOpenNote` [src/components/chat/ChatMessage.tsx:129-167]().

### Agent State Machine
The `ChatInput` component adjusts its UI based on the `AgentState` provided by the streaming hook [src/components/chat/ChatInput.tsx:72-76]():

| State | UI Behavior |
| :--- | :--- |
| `listening` | Shows `RecordingIndicator` (pulsing circle) and partial transcript [src/components/chat/ChatInput.tsx:128-137](). |
| `transcribing` | Shows `ProcessingIndicator` (waveform animation) [src/components/chat/ChatInput.tsx:141-147](). |
| `thinking` / `streaming` / `tool-executing` | Disables input, shows a "Square" button to cancel via `onCancel` [src/components/chat/ChatInput.tsx:108-109](), [src/components/chat/ChatInput.tsx:173-187](). |
| `idle` | Enables text input and focuses the field [src/components/chat/ChatInput.tsx:111-114](), [src/components/chat/ChatInput.tsx:120-126](). |

Sources: [src/components/chat/ChatInput.tsx:7-41](), [src/components/chat/ChatMessage.tsx:25-186]()

---

## Integration with AI Providers

The chat system relies on `useChatStreaming` to communicate with the `ReasoningService` in the main process.

### Code Entity Mapping
The following diagram maps UI concepts to the underlying code entities that handle AI reasoning and tool execution.

**System Mapping: UI to Code Entities**
```mermaid
graph TD
    subgraph "Renderer Process (React)"
        CV["ChatView.tsx"]
        HP["useChatPersistence.ts"]
        HS["useChatStreaming.ts"]
        EC["EmbeddedChat.tsx"]
    end

    subgraph "Main Process (Node.js)"
        RS["ReasoningService.ts"]
        TR["ToolRegistry.ts"]
        DM["DatabaseManager.ts"]
    end

    CV --> HP
    CV --> HS
    EC --> HS
    HS -- "IPC: startReasoningStream" --> RS
    RS -- "Executes Tools" --> TR
    HP -- "IPC: addAgentMessage" --> DM
    TR -- "IPC: agentOpenNote" --> CV
    DM -- "SQLite: agent_messages" --> DB[("Database")]
```
Sources: [src/components/chat/ChatView.tsx:46-52](), [src/components/chat/useChatPersistence.ts:63-76](), [src/components/chat/ChatMessage.tsx:141-144](), [src/hooks/useEmbeddedChat.ts:66-73]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/database.js](src/helpers/database.js)

</details>



OpenWhispr implements a multi-tier persistence strategy to balance performance, security, and reliability across three storage layers: browser `localStorage` for immediate UI access, encrypted `.env` and `secure-keys/` files for sensitive configuration, and a SQLite database for structured user data. This architecture ensures settings and history survive application restarts while maintaining fast read access during runtime.

For information about how transcription history is displayed in the UI, see [Control Panel and Transcription History](#6.2). For details on model file storage and caching, see [Model Downloads and Management](#3.5).

---

## Persistence Architecture

The persistence system separates concerns by data type and access pattern:

- **localStorage**: Fast, renderer-accessible cache for UI state and non-sensitive configuration.
- **Environment & Secure Keys**: Managed by `EnvironmentManager`, using AES-256-GCM encryption for API keys and plaintext `.env` for startup configuration.
- **SQLite**: Structured database managed by `DatabaseManager` for transcription history, notes, folders, and dictionary.
- **SecureCache**: In-memory TTL cache for runtime API key optimization.

### Data Flow Overview
This diagram bridges the Natural Language concepts to the specific Code Entities responsible for persistence.

```mermaid
graph TB
    subgraph "Renderer Process (React Space)"
        UI["UI Components"]
        useSettings["useSettings Hook<br/>src/hooks/useSettings.ts"]
        localStorage["localStorage<br/>(Browser API)"]
        useLocalStorage["useLocalStorage Hook"]
    end
    
    subgraph "IPC Communication Layer"
        electronAPI["window.electronAPI<br/>preload.js"]
        ipcHandlers["IPCHandlers<br/>src/helpers/ipcHandlers.js"]
    end
    
    subgraph "Main Process (Node.js Space)"
        EnvMgr["EnvironmentManager<br/>src/helpers/environment.js"]
        DbMgr["DatabaseManager<br/>src/helpers/database.js"]
        SecureCrypto["secretCrypto<br/>src/helpers/secretCrypto.js"]
    end
    
    subgraph "Persistent Storage (File System)"
        envFile[".env File<br/>userData/.env"]
        secureKeys["Encrypted Keys<br/>userData/secure-keys/*.enc"]
        sqliteDb["SQLite Database<br/>userData/transcriptions.db"]
    end
    
    UI --> useSettings
    useSettings --> useLocalStorage
    useLocalStorage --> localStorage
    
    useSettings --> electronAPI
    electronAPI --> ipcHandlers
    
    ipcHandlers --> EnvMgr
    ipcHandlers --> DbMgr
    
    EnvMgr --> envFile
    EnvMgr --> SecureCrypto
    SecureCrypto --> secureKeys
    DbMgr --> sqliteDb
```

**Sources**: [src/helpers/environment.js:59-100](), [src/helpers/database.js:113-117]()

---

## Database and Transcription History

The `DatabaseManager` class initializes and maintains a SQLite database using `better-sqlite3`. It handles schema migrations, Full-Text Search (FTS5), and automated triggers for indexing. The database is designed to support multi-account and multi-space data isolation.

For deep technical details on the schema and event-driven updates, see [Database and Transcription History](#7.1).

### Schema Summary
The database includes tables for:
- `notes`: Stores user-created notes, including content, metadata, and links to transcriptions. It supports client-side IDs (`client_note_id`) for optimistic updates and `sync_status` for cloud synchronization [src/helpers/database.js:19-42]().
- `folders`: Organizes notes hierarchically, supporting `client_folder_id` and `sync_status` for cloud sync [src/helpers/database.js:43-55]().
- `spaces`: Defines workspaces, which can be `private` or `team`, and are used for account-level data isolation [src/helpers/database.js:127-141]().
- `calendar_events`: Stores calendar event data from various providers (Google, Microsoft, Apple) and includes logic for deduplication [src/helpers/database.js:78-111]().
- `snippets`: Stores user-defined text snippets with `trigger` and `replacement` fields, subject to a `MAX_SNIPPET_TRIGGER_LENGTH` [src/helpers/database.js:14-14]().

**Sources**: [src/helpers/database.js:14-14](), [src/helpers/database.js:19-42](), [src/helpers/database.js:43-55](), [src/helpers/database.js:78-111](), [src/helpers/database.js:127-141]()

---

## Settings and Environment Variables

The `EnvironmentManager` handles the lifecycle of application settings. It uses a "Triple-Storage Pattern" where settings are mirrored across `localStorage`, `process.env`, and physical files.

For details on encryption and the `PERSISTED_KEYS` array, see [Settings and Environment Variables](#7.2).

### Security and Encryption
OpenWhispr migrates sensitive keys (defined in `SECRET_KEYS`) from plaintext `.env` to encrypted files in the `secure-keys/` directory [src/helpers/environment.js:9-24]().
- **Encryption**: AES-256-GCM [src/helpers/environment.js:155]().
- **Key Management**: Uses the OS keyring (Keychain/Credential Manager) via `secretCrypto` [src/helpers/environment.js:105-111]().
- **Persistence**: Non-sensitive keys like `UI_LANGUAGE`, `LOCAL_WHISPER_MODEL`, or `ACTIVATION_MODE` remain in the `.env` file for easy debugging and startup configuration [src/helpers/environment.js:28-57]().

**Sources**: [src/helpers/environment.js:9-24](), [src/helpers/environment.js:28-57](), [src/helpers/environment.js:105-111](), [src/helpers/environment.js:155-155]()

---

## Cloud Sync and Workspaces

OpenWhispr supports bidirectional synchronization of user data through a multi-tenant account model. This is managed by the `SyncService` and `WorkspacesService`. The `DatabaseManager` includes methods for handling account-scoped data, ensuring that data from different accounts or team spaces are properly isolated and managed.

For details on workspace management and billing integration, see [Cloud Sync and Workspaces](#7.3).

### Sync Logic
- **Gating**: Synchronization only occurs if a valid cloud account and active workspace are present, tracked via `account_id` and `space_id` columns in the database [src/helpers/database.js:125-141]().
- **Scope**: Notes, folders, and transcriptions are synced to allow a seamless experience across multiple desktop devices. The `_accountScopeCondition` method ensures that database queries respect the active account's scope [src/helpers/database.js:125-141]().
- **Workspaces**: Supports personal (`private`) and team-based (`team`) workspaces with member management and shared resources, reflected in the `folders` and `notes` hierarchy. The `_releaseOutOfScopeChildNotes` function handles notes that become out-of-scope due to folder removal, preventing data loss [src/helpers/database.js:143-184]().

**Sources**: [src/helpers/database.js:125-141](), [src/helpers/database.js:143-184]()

---

## Enterprise Policy and Governance

OpenWhispr incorporates a policy management system to enforce organizational rules and governance, particularly in enterprise environments. This system allows administrators to define and apply policies that control various application features and data handling.

For detailed information on policy definitions, validation, and how policies gate features, see [Enterprise Policy and Governance](#7.4).

### Policy Enforcement
- **Policy Store**: Policies are managed through a `policyStore` which holds `policyRules` that dictate application behavior.
- **Validation**: `policyValidation` ensures that user actions and configurations comply with defined policies.
- **Workspace Policy Manager**: The `workspacePolicyManager` applies policies at the workspace level, enabling granular control over team and enterprise environments.
- **Identity Store**: Integration with an enterprise identity store allows for managed configurations and user authentication based on organizational policies.

**Sources**: No direct citations from provided files, as this is a parent page and details are in child pages.

---

## Persistence Lifecycle Summary

The following diagram maps the lifecycle stages to the code functions that execute them.

```mermaid
sequenceDiagram
    participant App as "Main Process"
    participant Env as "EnvironmentManager"
    participant DB as "DatabaseManager"
    participant Rend as "Renderer Process"

    Note over App, Rend: Startup
    App->>Env: init()
    Env->>Env: _loadAllSecrets()
    App->>DB: new DatabaseManager()
    DB->>DB: initDatabase() (Migrations)
    
    Note over App, Rend: Runtime Change
    Rend->>Env: IPC: saveSecretKey(name, val)
    Env->>Env: _saveSecretKey() (Encrypted Write)
    Rend->>DB: IPC: saveTranscription(text)
    DB->>DB: db.prepare(...).run()
```

**Sources**: [src/helpers/environment.js:94-99](), [src/helpers/database.js:113-117]()

---

# Page: Database and Transcription History

# Database and Transcription History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/settings/TeamMembersDialog.tsx](src/components/settings/TeamMembersDialog.tsx)
- [src/helpers/database.js](src/helpers/database.js)
- [src/helpers/markdownMirror.js](src/helpers/markdownMirror.js)
- [src/lib/spacePermissions.ts](src/lib/spacePermissions.ts)
- [src/lib/workspaceSelection.ts](src/lib/workspaceSelection.ts)
- [src/services/SpacesService.ts](src/services/SpacesService.ts)
- [src/services/spaceActions.ts](src/services/spaceActions.ts)
- [test/helpers/containerConversationsDatabase.test.js](test/helpers/containerConversationsDatabase.test.js)
- [test/helpers/markdownMirror.test.js](test/helpers/markdownMirror.test.js)
- [test/helpers/spacesDatabase.test.js](test/helpers/spacesDatabase.test.js)
- [test/lib/spacePermissions.test.js](test/lib/spacePermissions.test.js)

</details>



## Purpose and Scope

This document describes OpenWhispr's transcription history and data persistence system. It details the `DatabaseManager` implementation, the SQLite schema for transcriptions, notes, folders, spaces, dictionary, snippets, diarization profiles, event-driven updates, and the markdown mirroring to disk.

For information about the audio recording pipeline that feeds this system, see [Audio Recording Pipeline](3.1). For details on the UI components that display this data, see [Control Panel and Transcription History](6.2).

---

## Database Architecture Overview

OpenWhispr uses `better-sqlite3` as its embedded database engine. The `DatabaseManager` class encapsulates all database interactions, including table initialization, schema migrations, and CRUD operations.

### Database File Location

The SQLite database file is stored in the Electron user data directory:
- **Development**: `transcriptions-dev.db` [src/helpers/database.js:17]()
- **Production**: `transcriptions.db` [src/helpers/database.js:17]()

The full path is resolved using `app.getPath("userData")` [src/helpers/database.js:19]().

### Database Initialization

The `DatabaseManager` constructor triggers `initDatabase()` [src/helpers/database.js:113](), which sets the journal mode to **WAL (Write-Ahead Logging)** for improved concurrency. It then proceeds to create tables and execute incremental `ALTER TABLE` statements to ensure the schema is up to date. The `initDatabase` method also handles schema migrations, such as adding `space_id` to `notes` and `folders` tables, and creating `spaces` and `space_accounts` tables [test/helpers/spacesDatabase.test.js:98-101](). It also ensures that pre-migration rows are backfilled into the private space [test/helpers/spacesDatabase.test.js:117-128]().

**Sources**: [src/helpers/database.js:112-117](), [test/helpers/spacesDatabase.test.js:98-101](), [test/helpers/spacesDatabase.test.js:117-128]()

---

## Data Schema

### Core Tables and Relationships

The database supports transcriptions (short-form dictation), notes (long-form documents), organizational folders, spaces, custom dictionary entries, snippets, and diarization profiles.

```mermaid
erDiagram
    "spaces" {
        INTEGER id PK
        TEXT client_space_id
        TEXT kind "private/team"
        TEXT name
        TEXT emoji
        INTEGER sort_order
        TEXT cloud_id
        TEXT workspace_id
        TEXT my_role
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
    }
    "space_accounts" {
        INTEGER space_id FK
        TEXT account_id FK
    }
    "folders" {
        INTEGER id PK
        TEXT client_folder_id
        TEXT name
        INTEGER is_default
        INTEGER sort_order
        INTEGER space_id FK
        TEXT cloud_id
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
        INTEGER left_team
    }
    "notes" {
        INTEGER id PK
        TEXT client_note_id
        TEXT title
        TEXT content
        TEXT enhanced_content
        TEXT enhancement_prompt
        TEXT enhanced_at_content_hash
        TEXT note_type
        TEXT source_file
        INTEGER audio_duration_seconds
        INTEGER folder_id FK
        INTEGER space_id FK
        TEXT transcript
        TEXT calendar_event_id
        TEXT participants
        INTEGER diarization_enabled
        INTEGER expected_speaker_count
        TEXT cloud_id
        TEXT owner_user_id
        TEXT updated_by_user_id
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
        DATETIME cloud_updated_at
        INTEGER left_team
    }
    "transcriptions" {
        INTEGER id PK
        TEXT text "Final processed text"
        TEXT raw_text "Original transcription"
        INTEGER has_audio "Boolean flag"
        INTEGER audio_duration_ms
        TEXT provider "e.g. local, openai"
        TEXT status "completed/error"
        DATETIME created_at
    }
    "custom_dictionary" {
        INTEGER id PK
        TEXT word "Unique vocabulary"
    }
    "snippets" {
        INTEGER id PK
        TEXT trigger_text
        TEXT replacement_text
        TEXT trigger_type
        TEXT scope
        TEXT cloud_id
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
    }
    "diarization_profiles" {
        INTEGER id PK
        TEXT name
        TEXT profile_data
        TEXT cloud_id
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
    }
    "agent_conversations" {
        INTEGER id PK
        TEXT client_conversation_id
        TEXT title
        INTEGER note_id FK
        INTEGER space_id FK
        INTEGER folder_id FK
        TEXT cloud_id
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
    }
    "agent_messages" {
        INTEGER id PK
        INTEGER conversation_id FK
        TEXT role
        TEXT content
        TEXT tool_calls
        TEXT tool_call_id
        TEXT cloud_id
        TEXT sync_status
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at
    }
    "optimistic_folder_delete_rows" {
        INTEGER folder_id FK
        TEXT entity_type
    }
    "calendar_events" {
        INTEGER id PK
        TEXT event_id
        TEXT provider
        TEXT calendar_id
        TEXT summary
        TEXT description
        TEXT location
        TEXT conference_data
        TEXT start_time
        TEXT end_time
        TEXT status
        TEXT organizer_email
        TEXT attendees
        DATETIME created_at
        DATETIME updated_at
    }
    "google_calendars" {
        INTEGER id PK
        TEXT calendar_id
        TEXT summary
        INTEGER is_selected
        DATETIME created_at
        DATETIME updated_at
    }
    "microsoft_calendars" {
        INTEGER id PK
        TEXT calendar_id
        TEXT summary
        INTEGER is_selected
        DATETIME created_at
        DATETIME updated_at
    }
    "apple_calendars" {
        INTEGER id PK
        TEXT calendar_id
        TEXT summary
        DATETIME created_at
        DATETIME updated_at
    }

    "spaces" ||--o{ "folders" : "contains"
    "spaces" ||--o{ "notes" : "contains"
    "folders" ||--o{ "notes" : "contains"
    "spaces" ||--o{ "agent_conversations" : "contains"
    "folders" ||--o{ "agent_conversations" : "contains"
    "notes" ||--o{ "agent_conversations" : "contains"
    "agent_conversations" ||--o{ "agent_messages" : "contains"
    "folders" ||--o{ "optimistic_folder_delete_rows" : "optimistically_deleted"
    "calendar_events" }o--|| "google_calendars" : "from"
    "calendar_events" }o--|| "microsoft_calendars" : "from"
    "calendar_events" }o--|| "apple_calendars" : "from"
```

### Spaces and Account Scoping

The `DatabaseManager` implements account scoping to ensure data isolation for different user accounts.
- `setActiveAccountId(accountId)`: Sets the currently active account ID [src/helpers/database.js:120-123]().
- `_accountScopeCondition(tableName)`: Generates an SQL `WHERE` clause to filter records based on the active account and space membership. This condition ensures that private spaces are tied to the active account, and team spaces are accessible if the account is a member of that space [src/helpers/database.js:125-141]().
- `_accountIdForSpace(spaceId)`: Determines the account ID associated with a given space, returning `null` for team spaces (as they are shared) and the active account ID for private spaces [src/helpers/database.js:143-147]().
- `_releaseOutOfScopeChildNotes(folderId)`: Before deleting a folder, this function identifies and releases child notes that belong to other local accounts (i.e., are out of the current active account's scope) by setting their `folder_id` to `NULL`. This prevents accidental deletion of data owned by other accounts [src/helpers/database.js:159-184]().

Folder names are unique per space, not globally, allowing for "Projects" folders in different spaces [test/helpers/spacesDatabase.test.js:152-169](). Notes automatically inherit the `space_id` from their `folder_id` when moved [test/helpers/spacesDatabase.test.js:178-183]().

### Full-Text Search (FTS5)
OpenWhispr utilizes SQLite's **FTS5** extension to provide high-performance searching across notes.
- **Virtual Table**: `notes_fts` mirrors the `title`, `content`, and `enhanced_content` columns [src/helpers/database.js:119-127]().
- **Triggers**: Automatic triggers (`notes_fts_insert`, `notes_fts_update`, `notes_fts_delete`) keep the search index synchronized with the `notes` table [src/helpers/database.js:130-150]().

**Sources**: [src/helpers/database.js:119-184](), [test/helpers/spacesDatabase.test.js:152-169](), [test/helpers/spacesDatabase.test.js:178-183]()

---

## Markdown Mirroring

The `MarkdownMirror` class [src/helpers/markdownMirror.js:9]() provides a mechanism to mirror notes and their transcripts to disk as Markdown files. This allows users to access their data outside the application and integrate with other tools.

### Initialization and Base Path
The mirror is initialized with a `basePath` [src/helpers/markdownMirror.js:15](), where all mirrored files will reside. It ensures the base directory exists and resolves its real path [src/helpers/markdownMirror.js:18-21]().

### Safe Folder Naming
Folder names are sanitized to prevent issues with file system limitations and reserved names (especially on Windows). Unsafe characters are replaced, and names that could cause path traversal (`..`) or conflict with Windows reserved names (e.g., `CON`, `NUL`) are encoded using a SHA256 hash prefixed with `__ow-` [src/helpers/markdownMirror.js:31-45](). This ensures that folder names cannot escape the configured mirror directory [test/helpers/markdownMirror.test.js:51-64]() and that encoded names do not collide with logical folder names [test/helpers/markdownMirror.test.js:87-100]().

### Writing Notes and Transcripts
- `writeNote(note, folderName)`: Writes the note's content (enhanced or raw) to a Markdown file. It includes a YAML frontmatter with metadata like `id`, `title`, `type`, `folder`, `created`, and `updated` [src/helpers/markdownMirror.js:144-166](). It also handles renaming files if the note's title changes and removes stale files [src/helpers/markdownMirror.js:150-163]().
- `writeTranscript(note, folderName, speakerMappings)`: Writes the note's transcript segments to a separate Markdown file, formatted using `transcriptFormatter` [src/helpers/markdownMirror.js:176-200]().

### Security Considerations
The `MarkdownMirror` includes checks to prevent path traversal vulnerabilities:
- `_isInsideBase(candidatePath)`: Verifies that a given path is strictly within the configured base directory [src/helpers/markdownMirror.js:48-55]().
- `_resolveExistingFolderPath(candidatePath)`: Ensures that resolved folder paths are not symbolic links pointing outside the base directory and are actual directories [src/helpers/markdownMirror.js:68-79]().
- `_assertWritableFilePath(filePath)`: Checks that a target file path is not a symbolic link or a directory, preventing writes to unintended locations [src/helpers/markdownMirror.js:92-98]().

These checks prevent malicious folder names or symlinks from allowing writes outside the designated mirror directory [test/helpers/markdownMirror.test.js:102-114](), or overwriting arbitrary files via symlinked note files [test/helpers/markdownMirror.test.js:116-131]().

**Sources**: [src/helpers/markdownMirror.js:9-205](), [test/helpers/markdownMirror.test.js:51-64](), [test/helpers/markdownMirror.test.js:87-100](), [test/helpers/markdownMirror.test.js:102-114](), [test/helpers/markdownMirror.test.js:116-131]()

---

## IPC and Event-Driven Updates

Communication between the UI and the database occurs via IPC handlers in the main process, exposed through the `electronAPI` bridge.

### Broadcast System
When data changes (e.g., a transcription is added), the main process broadcasts events to all open windows using `broadcastToWindows()` [src/helpers/ipcHandlers.js:3113-3120]().

### Key IPC Handlers

| Channel | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `db-save-transcription` | Persists new dictation and broadcasts `transcription-added` | [src/helpers/ipcHandlers.js:2151-2161]() |
| `db-get-transcriptions` | Fetches history with a limit | [src/helpers/ipcHandlers.js:2163-2165]() |
| `db-clear-transcriptions` | Deletes all records and broadcasts `transcriptions-cleared` | [src/helpers/ipcHandlers.js:2167-2178]() |
| `db-delete-transcription` | Deletes specific ID and broadcasts `transcription-deleted` | [src/helpers/ipcHandlers.js:2180-2188]() |
| `db-save-note` | Creates a new note record | [src/helpers/ipcHandlers.js:2280-2292]() |
| `db-get-dictionary` | Retrieves the custom vocabulary list | [src/helpers/ipcHandlers.js:2239-2241]() |
| `upsertSpaceFromCloud` | Inserts or updates a space from cloud data | [src/services/spaceActions.ts:16]() |
| `setSpaceSyncStatus` | Updates the sync status of a space | [src/services/spaceActions.ts:17]() |

**Sources**: [src/helpers/ipcHandlers.js:2151-2300](), [preload.js:34-104](), [src/services/spaceActions.ts:16-17]()

---

## State Management Integration

The renderer process maintains a synchronized view of the database using **Zustand** stores, specifically `transcriptionStore` and `noteStore`.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Main Process (Code Entity Space)"
        DBM["DatabaseManager (src/helpers/database.js)"]
        IPCH["ipcHandlers.js"]
        DB[("SQLite (transcriptions.db)")]
        MM["MarkdownMirror (src/helpers/markdownMirror.js)"]
    end

    subgraph "Renderer Process (Code Entity Space)"
        TStore["transcriptionStore (transcriptionStore.ts)"]
        NStore["noteStore (noteStore.ts)"]
        CPanel["ControlPanel.tsx"]
        NotesView["PersonalNotesView.tsx"]
        PAPI["electronAPI (preload.js)"]
    end

    CPanel -- "invokes db-get-transcriptions" --> PAPI
    NotesView -- "invokes db-get-notes, db-save-note, etc." --> PAPI
    PAPI -- "ipcRenderer.invoke" --> IPCH
    IPCH -- "queries/mutates" --> DBM
    DBM -- "persists" --> DB
    DBM -- "mirrors notes/transcripts" --> MM
    MM -- "writes .md files" --> "File System"

    IPCH -- "broadcastToWindows (transcription-added, note-updated, etc.)" --> TStore
    IPCH -- "broadcastToWindows (transcription-added, note-updated, etc.)" --> NStore

    TStore -- "reactive state" --> CPanel
    NStore -- "reactive state" --> NotesView
```

### Store Initialization
On mount, the `ControlPanel` component triggers `initializeTranscriptions()` [src/components/ControlPanel.tsx:137](), which fetches the latest records from the database via `window.electronAPI.getTranscriptions()` [preload.js:36](). Similarly, the `noteStore` loads notes and folders.

### Real-time Sync
The `transcriptionStore` (and corresponding note stores) listen for IPC events to update local state without a full refresh:
1.  **Transcription Added**: Pushes the new item to the store [src/components/ControlPanel.tsx:16]().
2.  **Transcription Deleted**: Removes the item by ID from the store [src/components/ControlPanel.tsx:18]().
3.  **Dictionary Updated**: Updates the local vocabulary list when the `auto-learn` feature detects new corrections [preload.js:57-61]().
4.  **Note Updates**: Events like `note-added`, `note-updated`, `note-deleted`, `folder-added`, `folder-updated`, `folder-deleted`, `space-added`, `space-updated`, `space-deleted` trigger updates in the `noteStore` to reflect changes in the UI.

**Sources**: [src/components/ControlPanel.tsx:15-147](), [src/stores/settingsStore.ts:142-143](), [preload.js:33-150]()

---

# Page: Settings and Environment Variables

# Settings and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



## Purpose and Scope

This page documents the settings persistence architecture in OpenWhispr, covering how user preferences are stored, synchronized, and retrieved across the Electron process boundary. The system maintains a triple-storage pattern: `localStorage` in the renderer process for immediate UI access, `SecureCache` for encrypted secrets (API keys), and a `.env` file in the main process for persistent storage and startup configuration.

For information about the settings UI components, see [User Interface](#6). For database-persisted data like transcription history and custom dictionary, see [Database and Transcription History](#7.1).

---

## Settings Storage Architecture

OpenWhispr implements a multi-tier persistence model that balances performance with security and durability:

```mermaid
graph TB
    subgraph "Renderer Process"
        LocalStorage["localStorage<br/>(Browser API)"]
        UseSettings["useSettings Hook<br/>React State"]
        SettingsUI["SettingsPage.tsx<br/>UI Components"]
    end

    subgraph "IPC Bridge"
        IPCHandlers["IPC Handlers<br/>ipcHandlers.js"]
    end

    subgraph "Main Process"
        EnvManager["EnvironmentManager<br/>environment.js"]
        SecretCrypto["secretCrypto.js<br/>AES-256-GCM"]
        ProcessEnv["process.env<br/>(Node.js Runtime)"]
        EnvFile[".env File<br/>(userData/.env)"]
        SecureDir["Secure Storage<br/>(userData/secure-keys/*.enc)"]
    end

    SettingsUI -->|"reads/writes"| UseSettings
    UseSettings -->|"persists to"| LocalStorage
    UseSettings -->|"IPC calls"| IPCHandlers

    IPCHandlers -->|"save-*-key"| EnvManager
    IPCHandlers -->|"sync-startup-preferences"| EnvManager

    EnvManager -->|"writes to"| ProcessEnv
    EnvManager -->|"persists plaintext"| EnvFile
    EnvManager -->|"calls"| SecretCrypto
    SecretCrypto -->|"persists encrypted"| SecureDir

    EnvFile -.->|"loaded at startup"| ProcessEnv
    SecureDir -.->|"decrypted at startup"| ProcessEnv
```

**Storage Layers:**

| Layer | Location | Purpose | Persistence |
|-------|----------|---------|-------------|
| `localStorage` | Renderer process | Immediate UI state, avoids IPC roundtrips | Session-persistent |
| `process.env` | Main process runtime | Runtime configuration for managers | In-memory only |
| `.env` file | User data directory | Durable storage for non-sensitive settings | Disk-persistent |
| `secure-keys/*.enc` | User data directory | Encrypted storage for API keys and tokens | Disk-persistent (AES-256-GCM) |

The `.env` file and `secure-keys` directory are located in the `userData` path [src/helpers/environment.js:75-75](), [src/helpers/environment.js:123-123]().

**Sources:** [src/helpers/environment.js:9-57]()

---

## EnvironmentManager Class

The `EnvironmentManager` class is the authoritative source for managing environment variables, secret migration, and `.env` file persistence. It handles the precedence logic where user-saved settings in `userData` always override system environment variables [src/helpers/environment.js:73-77]().

### Key Data Structures

The manager maintains two primary arrays that define how keys are treated:
- **`SECRET_KEYS`**: List of variables containing sensitive data (API keys, tokens) that must be encrypted [src/helpers/environment.js:9-24]().
- **`PERSISTED_KEYS`**: The complete list of settings that are written to the `.env` file [src/helpers/environment.js:27-62]().

### Secret Encryption and OS Keyring

OpenWhispr uses **AES-256-GCM** to encrypt secrets [src/helpers/secretCrypto.js:9-12](). The encryption process is managed by `secretCrypto.js` using a tiered master key strategy:

1.  **OS Keyring**: The master key is generated and stored in the system keychain (macOS Keychain, Windows Credential Manager, or Linux libsecret) via `@napi-rs/keyring` [src/helpers/secretCrypto.js:50-85]().
2.  **safeStorage Backup**: A backup of the master key is encrypted using Electron's `safeStorage` API and stored in `master-key-backup.enc` [src/helpers/secretCrypto.js:22-34]().
3.  **Encrypted Blobs**: Individual secrets are stored in the `secure-keys/` directory as `<ENV_VAR_NAME>.enc` files [src/helpers/environment.js:123-128]().

```mermaid
graph LR
    subgraph "Secret Storage Flow"
        Plaintext["Plaintext API Key"]
        Crypto["secretCrypto.encrypt()"]
        MasterKey["Master Key<br/>(32-byte Random)"]
        Keychain["OS Keyring<br/>(Service: OpenWhispr)"]
        SafeStorage["Electron safeStorage<br/>(OS-level encryption)"]
        Disk["secure-keys/KEY_NAME.enc"]
    end

    Plaintext --> Crypto
    MasterKey -->|"AES-256-GCM"| Crypto
    Keychain -->|"Stores"| MasterKey
    MasterKey -->|"Encrypted Backup"| SafeStorage
    Crypto -->|"IV + Tag + Ciphertext"| Disk
```

**Sources:** [src/helpers/secretCrypto.js:50-116](), [src/helpers/environment.js:134-149]()

---

## Settings Synchronization and Startup

### `syncStartupPreferences`

The `sync-startup-preferences` IPC handler is the primary mechanism for propagating renderer-side settings (like model selections) to the main process runtime.

```mermaid
sequenceDiagram
    participant UI as Settings UI
    participant IPC as IPC Handler
    participant EM as EnvironmentManager
    participant Disk as .env File

    UI->>IPC: sync-startup-preferences(prefs)
    Note over IPC: Build setVars and clearVars
    IPC->>EM: _syncStartupEnv(setVars, clearVars)
    EM->>EM: Update process.env
    EM->>EM: _writeEnvFileAtomic()
    EM->>Disk: Atomically rename .tmp to .env
```

When settings are synchronized, the `EnvironmentManager` performs an **atomic write** [src/helpers/environment.js:214-245](). It writes to a `.tmp` file first and then renames it to prevent corruption during crashes [src/helpers/environment.js:241-242]().

### Startup Precedence
1.  **System Env**: Loaded by the OS.
2.  **Fallback .env**: Loaded from resources path or dev root [src/helpers/environment.js:82-87]().
3.  **UserData .env**: Overrides previous values [src/helpers/environment.js:73-77]().
4.  **Encrypted Secrets**: Decrypted and injected into `process.env` [src/helpers/environment.js:130-131]().

**Sources:** [src/helpers/environment.js:73-87](), [src/helpers/environment.js:214-245]()

---

## TokenStore

While `EnvironmentManager` handles general settings, `tokenStore.js` is specialized for managing the application's authentication token.

-   **Storage**: Saved as `auth-token.bin` in `userData` [src/helpers/tokenStore.js:7]().
-   **Security**: Automatically uses `secretCrypto` if available to encrypt the token before writing to disk [src/helpers/tokenStore.js:35-37]().
-   **Caching**: Maintains an in-memory `cached` variable to avoid redundant disk reads and decryption [src/helpers/tokenStore.js:9-12]().

**Sources:** [src/helpers/tokenStore.js:7-54]()

---

## Model Management and ModelRegistry

Model paths and download states are managed by `WhisperManager` and `ParakeetManager`. They interact with `modelRegistryData.json` to resolve model metadata.

-   **Whisper Models**: `WhisperManager` resolves model paths using `getModelsDirForService("whisper")` [src/helpers/whisper.js:118-118]() and `modelRegistryData.json` [src/helpers/whisper.js:17-28]().
-   **GPU Backend Resolution**: `WhisperManager.resolveGpuStartOptions()` determines which GPU backend (CUDA, Vulkan, or CPU) to use based on environment variables (`WHISPER_CUDA_ENABLED`, `WHISPER_VULKAN_ENABLED`), downloaded binary packs, and previously failed backends (`WHISPER_GPU_FAILED`) [src/helpers/whisper.js:90-102](). This allows for dynamic GPU preference changes without an app restart [src/helpers/whisper.js:104-115]().
-   **VAD Model**: The Voice Activity Detection (VAD) model path is resolved by `WhisperManager.getVadModelPath()` [src/helpers/whisper.js:136-150]().
-   **Whisper Threads**: The number of threads for the Whisper server is resolved by `resolveWhisperThreads()` based on available parallelism, explicit options, and `WHISPER_THREADS` environment variable [src/helpers/whisperServer.js:76-123]().

**Sources:** [src/helpers/whisper.js:17-28](), [src/helpers/whisper.js:90-115](), [src/helpers/whisper.js:136-150](), [src/helpers/whisperServer.js:76-123](), [test/helpers/whisperGpuResolve.test.js:1-130](), [test/helpers/whisperServerVadArgs.test.js:118-172]()

---

## Summary of Persisted Keys

| Key | Description | Type |
|-----|-------------|------|
| `OPENAI_API_KEY` | OpenAI authentication | Secret (Encrypted) |
| `ANTHROPIC_API_KEY` | Anthropic authentication | Secret (Encrypted) |
| `GEMINI_API_KEY` | Google Gemini authentication | Secret (Encrypted) |
| `GROQ_API_KEY` | Groq authentication | Secret (Encrypted) |
| `MISTRAL_API_KEY` | Mistral authentication | Secret (Encrypted) |
| `ASSEMBLYAI_API_KEY` | AssemblyAI authentication | Secret (Encrypted) |
| `DEEPGRAM_API_KEY` | Deepgram authentication | Secret (Encrypted) |
| `CORTI_CLIENT_ID` | Corti Client ID | Secret (Encrypted) |
| `CORTI_CLIENT_SECRET` | Corti Client Secret | Secret (Encrypted) |
| `CUSTOM_TRANSCRIPTION_API_KEY` | Custom transcription service API key | Secret (Encrypted) |
| `CUSTOM_CLEANUP_API_KEY` | Custom cleanup service API key | Secret (Encrypted) |
| `BEDROCK_ACCESS_KEY_ID` | AWS Bedrock access key ID | Secret (Encrypted) |
| `BEDROCK_SECRET_ACCESS_KEY` | AWS Bedrock secret access key | Secret (Encrypted) |
| `BEDROCK_SESSION_TOKEN` | AWS Bedrock session token | Secret (Encrypted) |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key | Secret (Encrypted) |
| `VERTEX_API_KEY` | Google Vertex AI API key | Secret (Encrypted) |
| `LOCAL_TRANSCRIPTION_PROVIDER` | Selected local transcription provider (whisper/nvidia) | Plaintext (.env) |
| `PARAKEET_MODEL` | Selected Parakeet model | Plaintext (.env) |
| `DICTATION_LANGUAGE` | Dictation language | Plaintext (.env) |
| `LOCAL_WHISPER_MODEL` | Selected Whisper model size | Plaintext (.env) |
| `CLEANUP_PROVIDER` | Selected cleanup provider | Plaintext (.env) |
| `LOCAL_CLEANUP_MODEL` | Selected local cleanup model | Plaintext (.env) |
| `DICTATION_AGENT_PROVIDER` | Selected dictation agent provider | Plaintext (.env) |
| `LOCAL_DICTATION_AGENT_MODEL` | Selected local dictation agent model | Plaintext (.env) |
| `LLAMA_GPU_BACKEND` | Local LLM acceleration mode | Plaintext (.env) |
| `LLAMA_VULKAN_ENABLED` | Vulkan acceleration for Llama | Plaintext (.env) |
| `DICTATION_KEY` | Global hotkey for dictation | Plaintext (.env) |
| `VOICE_AGENT_KEY` | Global hotkey for voice agent | Plaintext (.env) |
| `TRANSLATION_KEY` | Global hotkey for translation | Plaintext (.env) |
| `MEETING_KEY` | Global hotkey for meeting recording | Plaintext (.env) |
| `ACTIVATION_MODE` | Hotkey activation mode (push-to-talk/tap-to-toggle) | Plaintext (.env) |
| `FLOATING_ICON_AUTO_HIDE` | Dictation panel auto-hide setting | Plaintext (.env) |
| `PANEL_START_POSITION` | Dictation panel start position | Plaintext (.env) |
| `START_MINIMIZED` | Start application minimized to tray | Plaintext (.env) |
| `UI_LANGUAGE` | App interface language | Plaintext (.env) |
| `WHISPER_CUDA_ENABLED` | CUDA acceleration for Whisper | Plaintext (.env) |
| `WHISPER_VULKAN_ENABLED` | Vulkan acceleration for Whisper | Plaintext (.env) |
| `WHISPER_VULKAN_DEVICE` | Vulkan device index for Whisper | Plaintext (.env) |
| `WHISPER_GPU_FAILED` | Comma-separated list of failed GPU backends | Plaintext (.env) |
| `WHISPER_THREADS` | Number of threads for Whisper server | Plaintext (.env) |
| `TRANSCRIPTION_GPU_UUID` | GPU UUID for transcription | Plaintext (.env) |
| `INTELLIGENCE_GPU_UUID` | GPU UUID for intelligence | Plaintext (.env) |
| `BEDROCK_REGION` | AWS Bedrock region | Plaintext (.env) |
| `BEDROCK_PROFILE` | AWS Bedrock profile | Plaintext (.env) |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint | Plaintext (.env) |
| `AZURE_OPENAI_DEPLOYMENT` | Azure OpenAI deployment name | Plaintext (.env) |
| `AZURE_OPENAI_API_VERSION` | Azure OpenAI API version | Plaintext (.env) |
| `VERTEX_PROJECT` | Google Vertex AI project ID | Plaintext (.env) |
| `VERTEX_LOCATION` | Google Vertex AI location | Plaintext (.env) |

**Sources:** [src/helpers/environment.js:9-62]()

---

# Page: Cloud Sync and Workspaces

# Cloud Sync and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/settings/WorkspaceDeveloperTab.tsx](src/components/settings/WorkspaceDeveloperTab.tsx)
- [src/components/settings/WorkspaceMembersTab.tsx](src/components/settings/WorkspaceMembersTab.tsx)
- [src/components/settings/WorkspaceSection.tsx](src/components/settings/WorkspaceSection.tsx)
- [src/components/settings/WorkspaceTeamsTab.tsx](src/components/settings/WorkspaceTeamsTab.tsx)
- [src/helpers/cloudSyncGuards.js](src/helpers/cloudSyncGuards.js)
- [src/services/SyncService.ts](src/services/SyncService.ts)
- [src/services/TeamsService.ts](src/services/TeamsService.ts)
- [src/services/syncPassPolicy.ts](src/services/syncPassPolicy.ts)
- [src/stores/workspaceStore.ts](src/stores/workspaceStore.ts)
- [test/helpers/cloudSyncGuards.test.js](test/helpers/cloudSyncGuards.test.js)
- [test/services/syncPassPolicy.test.js](test/services/syncPassPolicy.test.js)

</details>



OpenWhispr implements a multi-tenant architecture that allows users to organize their data into **Workspaces** and synchronize their local state (notes, folders, transcriptions, and conversations) with the OpenWhispr Cloud via the `SyncService`.

## Cloud Sync System

The synchronization engine is built around a bidirectional model where local changes are pushed to the cloud (often debounced) and remote changes are pulled during full sync cycles.

### SyncService
The `SyncService` class manages the lifecycle of data movement between the local SQLite database and the remote API. It utilizes specialized services (`NotesService`, `FoldersService`, `TranscriptionsService`, and `ConversationsService`) to perform the actual HTTP requests to the cloud. [src/services/SyncService.ts:9-13]()

#### Synchronization Gating
The `syncPassPolicy` module defines the conditions under which synchronization can occur. The `resolveSyncConsent` function determines what types of data (backup, shared, analytics) an account has consented to sync based on various factors like authentication status, subscription, and policy settings. [src/services/syncPassPolicy.ts:26-45]()

*   **Backup**: Requires the user to be authenticated, `backupEnabled`, `subscribed`, and `backupAllowedByPolicy`. [src/services/syncPassPolicy.ts:38-38]()
*   **Shared**: Syncs shared notes and team-space content if the user is authenticated. [src/services/syncPassPolicy.ts:35-35]()
*   **Analytics**: Syncs content-free Insights counters if authenticated, `insightsSyncEnabled`, `backupAllowedByPolicy`, and `dataRetentionEnabled`. [src/services/syncPassPolicy.ts:39-44]()

The `canOfferAnalyticsClaim` function determines if the Insights view should offer to adopt counters recorded while signed out. [src/services/syncPassPolicy.ts:61-70]()

#### Data Flow: Push and Pull
*   **Debounced Push**: When an entity is modified locally, `debouncedPush` is called. It waits for 2000ms (`PUSH_DEBOUNCE_MS`) before sending the update to prevent saturating the API during rapid edits [src/services/SyncService.ts:115-115]().
*   **Full Sync**: The `syncAll` method sequentially synchronizes folders, notes, conversations, and transcriptions. It records the completion time in `lastSyncedAt` [src/services/SyncService.ts:122-122]().
*   **Conflict Resolution**: The system uses `cloud_id` and `client_id` mappings. If a local entity lacks a `cloud_id`, it is created on the server, and the resulting ID is stored locally via `markNoteSynced`, `markFolderSynced`, or similar IPC calls. The `isCloudEntryNewer` helper function is used to resolve last-writer-wins conflicts by normalizing timestamps for accurate comparison [src/helpers/cloudSyncGuards.js:17-19]().
*   **Payload Construction**: `buildNoteUpdatePayload` and `buildNoteCreatePayload` ensure that the correct data, including `base_updated_at` for optimistic concurrency, is sent to the server [src/helpers/cloudSyncGuards.js:28-65]().

#### Error Handling and Retries
The `SyncService` handles various `CloudApiError` types:
*   `isHttpStatus`: Checks for a specific HTTP status code. [src/services/SyncService.ts:65-67]()
*   `isSpaceAccessError`: Indicates loss of access to a space, leading to terminal settlement of the row. [src/services/SyncService.ts:69-74]()
*   `isPermissionDenialError`: Denotes per-row permission denial, also terminal, preserving dirty work locally. [src/services/SyncService.ts:76-83]()
*   `isFolderNameTakenError`: A 409 conflict during folder rename/move. [src/services/SyncService.ts:85-89]()
*   `isNoteVersionConflictError`: A 409 conflict during a note PATCH, indicating another device wrote first. The cloud note is carried in the error details. [src/services/SyncService.ts:91-100]()

#### Ambient Team-Only Pass Backoff
To reduce unnecessary API calls for accounts with no shared notes or team spaces, the `syncPassPolicy` module implements a backoff mechanism for ambient team-only passes.
*   `teamOnlyPassDelayMs`: Calculates the delay for the next pass, doubling with each consecutive empty pass up to an hour. [src/services/syncPassPolicy.ts:87-90]()
*   `shouldRunAmbientTeamOnlyPass`: Determines if an ambient team-only pass should run based on the `emptyStreak` and `lastPassAt`. [src/services/syncPassPolicy.ts:92-98]()
*   `nextAmbientEmptyStreak`: Resets the empty streak if any team or analytics work was moved during the pass. [src/services/syncPassPolicy.ts:109-113]()

#### Purged Space Guard
The `PURGED_SPACE_GUARD_KEY` and `PURGED_SPACE_GUARD_LOCK` are used to prevent race conditions when a space is purged locally while a pull is in progress. Entries are pruned once the space is confirmed gone from the cloud or after a TTL. [src/services/SyncService.ts:142-154]()

### Sync Data Flow Diagram

```mermaid
sequenceDiagram
    participant UI as "React UI / Store"
    participant SS as "SyncService.ts"
    participant SPP as "syncPassPolicy.ts"
    participant CSG as "cloudSyncGuards.js"
    participant API as "Cloud API (NotesService/etc)"
    participant DB as "Local SQLite (via IPC)"

    UI->>SS: Trigger Sync (e.g., `syncAll()`)
    SS->>SPP: `resolveSyncConsent()`
    SPP-->>SS: `SyncConsent` (backup, shared, analytics)
    alt If consent allows push
        SS->>DB: Get pending local changes (notes, folders, etc.)
        DB-->>SS: Local Data
        loop For each local change
            SS->>CSG: `buildNoteUpdatePayload()` / `buildNoteCreatePayload()`
            CSG-->>SS: Cloud Payload
            SS->>API: Push update/create
            API-->>SS: Cloud Response (e.g., `CloudNote`)
            alt If `isNoteVersionConflictError`
                API-->>SS: Conflict Error + CloudNote
                SS->>DB: Record conflict
            end
            SS->>DB: Mark synced / Update `cloud_id`
        end
    end
    alt If consent allows pull
        SS->>API: Pull changes (e.g., `listNotes()`)
        API-->>SS: Cloud Data
        loop For each cloud change
            SS->>DB: Get local copy
            DB-->>SS: Local Copy
            SS->>CSG: `isCloudEntryNewer()`
            CSG-->>SS: Is Newer?
            alt If cloud is newer or no local copy
                SS->>DB: Upsert local data
            end
        end
        SS->>SPP: `resolvePullCursorAdvance()`
        SPP-->>SS: Cursor Advance Decision
        SS->>DB: Update sync cursors (`lastSyncedAt`)
    end
    SS->>SPP: `nextAmbientEmptyStreak()`
    SPP-->>SS: New empty streak
    SS->>DB: Update `emptyStreak`
```
Sources: [src/services/SyncService.ts:1-2726](), [src/services/syncPassPolicy.ts:1-361](), [src/helpers/cloudSyncGuards.js:1-65]()

---

## Workspace Management

Workspaces provide a multi-tenant layer allowing users to collaborate on notes and share resources. A workspace can have multiple members, teams, and its own billing configuration.

### Multi-Tenant Account Model
The application supports switching between a "Personal" context and various "Workspaces".
*   **Roles**: Users within a workspace are assigned roles: `owner`, `admin`, or `member` [src/components/settings/WorkspaceMembersTab.tsx:124-124](), [src/components/settings/WorkspaceMembersTab.tsx:141-141](). The `canManageWorkspace` helper determines if a user has management permissions based on their role [src/lib/spacePermissions.ts:1-1]().
*   **Workspace Switching**: Managed by `WorkspaceSection.tsx` and the `useWorkspaceStore`. The `activeWorkspaceId` is stored in `localStorage` and updated in the store. Switching workspaces also triggers a refresh of managed enterprise identity policies via `refreshManagedEnterpriseIdentity` [src/stores/workspaceStore.ts:45-63]().

### WorkspacesService
This service provides the interface for workspace CRUD operations and member management.

| Function | Description |
| :--- | :--- |
| `list()` | Retrieves a list of all workspaces the user belongs to. [src/stores/workspaceStore.ts:112-112]() |
| `create(name)` | Creates a new workspace. [src/stores/workspaceStore.ts:147-147]() |
| `listMembers(id)` | Retrieves the list of users and their roles [src/stores/workspaceStore.ts:158-158](). |
| `updateMemberRole(id, userId, role)` | Changes a member's permissions [src/components/settings/WorkspaceMembersTab.tsx:126-126](). |
| `removeMember(id, userId)` | Removes a user from the workspace [src/components/settings/WorkspaceMembersTab.tsx:166-166](). |
| `listJoinRequests(id)` | Lists pending join requests for a workspace. [src/components/settings/WorkspaceMembersTab.tsx:72-72]() |
| `decideJoinRequest(id, requestId, decision)` | Approves or denies a join request. [src/components/settings/WorkspaceMembersTab.tsx:82-82]() |

Sources: [src/stores/workspaceStore.ts:1-171](), [src/components/settings/WorkspaceMembersTab.tsx:1-463]()

### UI Components

#### WorkspaceSection
The primary settings interface for managing the current workspace. It is divided into sub-tabs:
*   **General**: Basic workspace settings and management.
*   **Members**: Manage users and roles. Utilizes `InvitationsService` to track pending invites and `WorkspacesService` for join requests [src/components/settings/WorkspaceMembersTab.tsx:49-50](), [src/components/settings/WorkspaceMembersTab.tsx:71-72]().
*   **Teams**: Organize members into functional groups via `TeamsService` [src/components/settings/WorkspaceTeamsTab.tsx:5-5]().
*   **Developer**: Manage workspace-scoped API keys for CLI and integration access [src/components/settings/WorkspaceDeveloperTab.tsx:18-19]().

The `WorkspaceSection` component handles the display of workspaces, including an empty state for no workspaces and an error state for loading failures [src/components/settings/WorkspaceSection.tsx:109-150](). It also manages the creation of new workspaces and inviting teammates [src/components/settings/WorkspaceSection.tsx:76-98]().

#### Invitation System
Collaborators are added via an email-based invitation system.
1.  `InvitationsService.list` retrieves pending invitations for a workspace [src/components/settings/WorkspaceMembersTab.tsx:107-107]().
2.  Invites can be revoked or resent from the Members tab [src/components/settings/WorkspaceMembersTab.tsx:184-189]().

#### Teams Management
The `WorkspaceTeamsTab` component allows managing teams within a workspace.
*   `TeamsService.list`: Fetches teams for the active workspace [src/services/TeamsService.ts:4-7]().
*   `TeamsService.create`: Creates a new team [src/services/TeamsService.ts:9-15]().
*   `TeamsService.remove`: Deletes a team [src/services/TeamsService.ts:17-19]().
*   `TeamsService.listMembers`: Lists members of a specific team [src/services/TeamsService.ts:21-24]().
*   `TeamsService.addMember`: Adds a member to a team [src/services/TeamsService.ts:26-31]().
*   `TeamsService.removeMember`: Removes a member from a team [src/services/TeamsService.ts:33-36]().

The UI displays teams, their member counts, and the number of spaces they grant access to [src/components/settings/WorkspaceTeamsTab.tsx:141-154]().

#### Developer API Keys
The `WorkspaceDeveloperTab` component allows workspace administrators to manage API keys.
*   `WorkspaceApiKeysService.list`: Retrieves API keys for the workspace [src/components/settings/WorkspaceDeveloperTab.tsx:79-79]().
*   `WorkspaceApiKeysService.create`: Creates a new API key with specified scopes [src/components/settings/WorkspaceDeveloperTab.tsx:112-116]().
*   `WorkspaceApiKeysService.revoke`: Revokes an existing API key [src/components/settings/WorkspaceDeveloperTab.tsx:142-142]().
API keys can be created with various scopes, such as `workspace:notes:read`, `workspace:folders:write`, or `workspace:*` for full access [src/components/settings/WorkspaceDeveloperTab.tsx:26-59]().

### Workspace Management Diagram

```mermaid
graph TD
    subgraph "React UI"
        WS[WorkspaceSection]
        WMT[WorkspaceMembersTab]
        WTT[WorkspaceTeamsTab]
        WDT[WorkspaceDeveloperTab]
    end

    subgraph "Zustand Stores"
        WSS[useWorkspaceStore]
        PS[usePolicyStore]
        EIS[useEnterpriseIdentityStore]
    end

    subgraph "Services"
        WSSvc[WorkspacesService]
        ISvc[InvitationsService]
        TSvc[TeamsService]
        WAKSvc[WorkspaceApiKeysService]
    end

    subgraph "Helpers"
        SP[spacePermissions.ts]
    end

    WS --> WSS : Reads/Writes activeWorkspaceId, workspaces
    WS --> WSSvc : createWorkspace()
    WS --> WMT : Renders members tab
    WS --> WTT : Renders teams tab
    WS --> WDT : Renders developer tab

    WMT --> WSS : refreshMembers()
    WMT --> WSSvc : listMembers(), updateMemberRole(), removeMember(), listJoinRequests(), decideJoinRequest()
    WMT --> ISvc : list(), send(), revoke()
    WMT --> SP : canManageWorkspace()

    WTT --> WSSvc : (indirectly via deleteTeam)
    WTT --> TSvc : list(), create(), remove(), listMembers(), addMember(), removeMember()
    WTT --> SP : canManageWorkspace()

    WDT --> WAKSvc : list(), create(), revoke()

    WSS --> PS : refreshManagedEnterpriseIdentity()
    WSS --> EIS : refreshManagedEnterpriseIdentity()

    click WSS "src/stores/workspaceStore.ts"
    click WSSvc "src/services/WorkspacesService.ts"
    click ISvc "src/services/InvitationsService.ts"
    click TSvc "src/services/TeamsService.ts"
    click WAKSvc "src/services/WorkspaceApiKeysService.ts"
    click SP "src/lib/spacePermissions.ts"
```
Sources: [src/components/settings/WorkspaceSection.tsx:1-416](), [src/components/settings/WorkspaceMembersTab.tsx:1-463](), [src/components/settings/WorkspaceTeamsTab.tsx:1-222](), [src/components/settings/WorkspaceDeveloperTab.tsx:1-359](), [src/stores/workspaceStore.ts:1-171](), [src/services/TeamsService.ts:1-45]()

---

## Technical Architecture: Entity Mapping

This diagram maps the relationship between the cloud service entities and the local synchronization logic.

```mermaid
classDiagram
    class SyncService {
        +canSync() bool
        +syncAll()
        +debouncedPush(type, id)
        -pushNote(id)
        -pushFolder(id)
        -pushTranscription(id)
        -pushConversation(id)
    }

    class SyncPassPolicy {
        +resolveSyncConsent(state) SyncConsent
        +canOfferAnalyticsClaim(state) bool
        +teamOnlyPassDelayMs(emptyStreak) number
        +shouldRunAmbientTeamOnlyPass(state) bool
        +nextAmbientEmptyStreak(emptyStreak, moved) number
        +resolvePullCursorAdvance(pass) PullCursorAdvance
    }

    class CloudSyncGuards {
        +normalizeTimestamp(value) string
        +isCloudEntryNewer(cloudUpdatedAt, localUpdatedAt) bool
        +buildNoteUpdatePayload(note, cloudFolderId) object
        +buildNoteCreatePayload(note, cloudFolderId) object
    }

    class NotesService {
        +create(NoteInput)
        +update(id, Partial)
        +list(limit, before)
        +batchCreate(notes)
    }

    class TranscriptionsService {
        +create(TranscriptionInput)
        +batchCreate(transcriptions)
        +list(limit)
    }

    class WorkspaceStore {
        +workspaces: Workspace[]
        +activeWorkspaceId: string
        +setActiveWorkspaceId(id)
        +refreshMembers(id)
        +refresh()
    }

    class WorkspacesService {
        +list()
        +create(name)
        +listMembers(id)
        +updateMemberRole(id, userId, role)
        +removeMember(id, userId)
        +listJoinRequests(id)
        +decideJoinRequest(id, requestId, decision)
    }

    class TeamsService {
        +list(workspaceId)
        +create(workspaceId, input)
        +remove(teamId)
        +listMembers(teamId)
        +addMember(teamId, userId, role)
        +removeMember(teamId, userId)
    }

    class WorkspaceApiKeysService {
        +list(workspaceId)
        +create(workspaceId, input)
        +revoke(workspaceId, keyId)
    }

    SyncService ..> NotesService : "Uses for Note Sync"
    SyncService ..> FoldersService : "Uses for Folder Sync"
    SyncService ..> TranscriptionsService : "Uses for Transcription Sync"
    SyncService ..> SyncPassPolicy : "Consults for sync consent/policy"
    SyncService ..> CloudSyncGuards : "Uses for conflict resolution/payloads"

    WorkspaceStore ..> WorkspacesService : "Fetches workspace data"
    WorkspaceStore ..> TeamsService : "Fetches team data (indirectly)"
    WorkspaceStore ..> WorkspaceApiKeysService : "Fetches API key data (indirectly)"
    WorkspaceStore ..> SyncService : "Triggers sync on workspace change"
```
Sources: [src/services/SyncService.ts:1-2726](), [src/services/syncPassPolicy.ts:1-361](), [src/helpers/cloudSyncGuards.js:1-65](), [src/services/NotesService.ts:106-114](), [src/services/TranscriptionsService.ts:69-75](), [src/stores/workspaceStore.ts:1-171](), [src/services/TeamsService.ts:1-45](), [src/services/WorkspacesService.ts:1-1](), [src/services/WorkspaceApiKeysService.ts:1-1]()

## Billing and Seats
The workspace model tracks seat usage based on member count.
*   **Seat Calculation**: Seats used is derived from `members.length`.
*   **Status Tracking**: Workspaces can have statuses such as `active`, `trialing`, or `past_due`, which are visually indicated in the UI.
*   **External Management**: Billing is offloaded to Stripe via `billingPortal` and `billingCheckout`.

Sources: [src/components/settings/WorkspaceBillingTab.tsx:20-138]()

---

# Page: Enterprise Policy and Governance

# Enterprise Policy and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/enterpriseIdentityManager.js](src/helpers/enterpriseIdentityManager.js)
- [src/helpers/enterpriseManagedConfig.mjs](src/helpers/enterpriseManagedConfig.mjs)
- [src/helpers/policyValidation.js](src/helpers/policyValidation.js)
- [src/helpers/workspacePolicyManager.js](src/helpers/workspacePolicyManager.js)
- [src/services/EnterpriseIdentityService.ts](src/services/EnterpriseIdentityService.ts)
- [src/services/ai/enterpriseSettings.ts](src/services/ai/enterpriseSettings.ts)
- [src/stores/enterpriseIdentityStore.ts](src/stores/enterpriseIdentityStore.ts)
- [src/stores/policyLifecycle.ts](src/stores/policyLifecycle.ts)
- [src/stores/policyRules.ts](src/stores/policyRules.ts)
- [src/stores/policyStore.ts](src/stores/policyStore.ts)
- [src/types/policy.ts](src/types/policy.ts)
- [src/utils/version.ts](src/utils/version.ts)
- [test/helpers/appVersion.test.js](test/helpers/appVersion.test.js)
- [test/helpers/enterpriseManagedConfig.test.js](test/helpers/enterpriseManagedConfig.test.js)
- [test/helpers/mainProcessEsmEntries.test.js](test/helpers/mainProcessEsmEntries.test.js)
- [test/helpers/policyEffectiveSettings.test.js](test/helpers/policyEffectiveSettings.test.js)
- [test/helpers/policyLifecycle.test.js](test/helpers/policyLifecycle.test.js)
- [test/helpers/policyRules.test.js](test/helpers/policyRules.test.js)
- [test/helpers/policyValidation.test.js](test/helpers/policyValidation.test.js)
- [test/helpers/reasoningModelMemory.test.js](test/helpers/reasoningModelMemory.test.js)
- [test/helpers/transcriptionModelMemory.test.js](test/helpers/transcriptionModelMemory.test.js)
- [test/helpers/workspacePolicyManager.test.js](test/helpers/workspacePolicyManager.test.js)
- [test/services/managedEnterpriseRouting.test.js](test/services/managedEnterpriseRouting.test.js)
- [test/stores/enterpriseIdentityStoreImports.test.js](test/stores/enterpriseIdentityStoreImports.test.js)

</details>



This page details OpenWhispr's enterprise policy and governance mechanisms. It covers how organizational policies are defined, validated, and enforced across the application's UI and services. Key components include the `policyStore` and `policyRules` for managing and evaluating policies, `policyValidation` for ensuring policy integrity, the `workspacePolicyManager` for fetching and caching policies, and the `enterprise identity store` and `managed config` for handling enterprise-specific AI settings.

## Policy Definition and Validation

OpenWhispr uses a structured `OrgPolicy` object to define enterprise policies. This object, mirrored across the application, API, and admin interfaces, dictates various aspects of the application's behavior, from allowed transcription and LLM modes to feature enablement and data retention settings.

The `OrgPolicy` structure includes:
*   `version`: The schema version of the policy.
*   `transcription`: Defines `allowedModes` (e.g., "openwhispr", "local") and `allowedByokProviders` for transcription services.
*   `llm`: Similar to `transcription`, but for Large Language Models, including `allowedEnterpriseProviders`.
*   `features`: Boolean flags for features like `agentEnabled`, `webSearchEnabled`, and `screenContextEnabled`.
*   `sharing`: Controls `externalLinkSharing` modes ("allowed", "domain_only", "disabled").
*   `dataRetention`: Specifies `audioRetentionMaxDays`, `localHistoryMode` ("user_choice", "always_on", "always_off"), and `cloudBackupAllowed`.
*   `requiredLocalModels`: A list of local model IDs that must be downloaded.
*   `minAppVersion`: The minimum application version required by the organization.

The `isValidPolicyShape` function in `src/helpers/policyValidation.js` [src/helpers/policyValidation.js:28-57]() is crucial for ensuring the integrity of incoming policy data. It performs structural validation against predefined sets of allowed modes and providers, ensuring that the policy conforms to the expected schema. This validation is "shape-only" for `requiredLocalModels` to allow for forward compatibility with newer server-side model IDs, with actual enforcement happening at runtime.

```mermaid
graph TD
    A[OrgPolicy JSON] --> B{isValidPolicyShape<br>src/helpers/policyValidation.js};
    B -- "Validates structure and types" --> C{Policy Accepted};
    B -- "Invalid structure or types" --> D{Policy Rejected};

    subgraph Policy Schema Definitions
        TRANSCRIPTION_MODES[TRANSCRIPTION_MODES<br>{"openwhispr", "providers", "local", "self-hosted"}]
        LLM_MODES[LLM_MODES<br>{"openwhispr", "providers", "local", "self-hosted", "enterprise"}]
        TRANSCRIPTION_PROVIDERS[TRANSCRIPTION_PROVIDERS<br>{"openai", "groq", "xai", "mistral", "corti", "tinfoil", "custom"}]
        LLM_PROVIDERS[LLM_PROVIDERS<br>{"openai", "anthropic", "gemini", "groq", "tinfoil", "corti", "custom", "openrouter"}]
        ENTERPRISE_PROVIDERS[ENTERPRISE_PROVIDERS<br>{"bedrock", "azure", "vertex"}]
        SHARING_MODES[SHARING_MODES<br>{"allowed", "domain_only", "disabled"}]
        LOCAL_HISTORY_MODES[LOCAL_HISTORY_MODES<br>{"user_choice", "always_on", "always_off"}]
    end

    B -- "Uses" --> TRANSCRIPTION_MODES;
    B -- "Uses" --> LLM_MODES;
    B -- "Uses" --> TRANSCRIPTION_PROVIDERS;
    B -- "Uses" --> LLM_PROVIDERS;
    B -- "Uses" --> ENTERPRISE_PROVIDERS;
    B -- "Uses" --> SHARING_MODES;
    B -- "Uses" --> LOCAL_HISTORY_MODES;
```
**Diagram: Policy Validation Flow**
Sources: `src/helpers/policyValidation.js`, `src/types/policy.ts`

## Policy Store and Rules

The `policyStore` (a Zustand store, `src/stores/policyStore.ts` [src/stores/policyStore.ts:170-277]()) manages the current organizational policy state within the renderer process. It holds the `PolicyDecisionSnapshot`, which includes the `status` (idle, loading, managed, unmanaged, error), the `OrgPolicy` object itself, the `accountId`, `authGeneration`, `revision`, and the `appVersion`.

The `policyRules.ts` module (`src/stores/policyRules.ts` [src/stores/policyRules.ts:1-509]()) contains a set of functions that evaluate the current policy snapshot to determine if specific actions or features are allowed. These functions act as gates for various application functionalities.

Key functions in `policyRules.ts` include:
*   `isPolicyActionAllowed(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:22-28](): Determines if any managed action is allowed, primarily checking the policy status and minimum app version.
*   `isUpdateRequiredByOrg(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:31-35](): Checks if the current app version meets the organization's `minAppVersion`.
*   `isModeAllowedByPolicy(state: PolicyDecisionSnapshot, scope: PolicyScope, mode: InferenceMode)` [src/stores/policyRules.ts:77-82](): Verifies if a specific transcription or LLM mode is permitted.
*   `isProviderAllowedByPolicy(state: PolicyDecisionSnapshot, scope: PolicyScope, providerId: string)` [src/stores/policyRules.ts:86-92](): Checks if a BYOK (Bring Your Own Key) provider is allowed for a given scope.
*   `isEnterpriseProviderAllowed(state: PolicyDecisionSnapshot, providerId: string)` [src/stores/policyRules.ts:96-102](): Checks if an enterprise-cloud provider is allowed.
*   `isAgentAllowed(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:106-108](): Gates the AI agent feature.
*   `isWebSearchAllowed(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:112-114](): Gates the agent's web search tool.
*   `isScreenContextAllowed(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:120-122](): Determines if screen context capture is allowed.
*   `requiredLocalModelIds(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:133-150](): Returns a list of local model IDs required by the organization, filtering out unknown IDs for forward compatibility.
*   `isCloudBackupAllowed(state: PolicyDecisionSnapshot)` [src/stores/policyRules.ts:161-163](): Checks if cloud backup/sync is permitted.

These rules ensure that the application's behavior aligns with the organization's governance requirements. For example, `filterModeOptionsByPolicy` [test/helpers/policyRules.test.js:99-114]() and `reconcilePolicyModeSelection` [test/helpers/policyRules.test.js:141-145]() dynamically adjust UI options based on allowed modes and providers.

```mermaid
graph TD
    A[UI Component / Service] --> B{Policy Rules<br>src/stores/policyRules.ts};
    B -- "isPolicyActionAllowed()" --> C{Feature Enabled?};
    B -- "isModeAllowedByPolicy(scope, mode)" --> D{Mode Available?};
    B -- "isProviderAllowedByPolicy(scope, providerId)" --> E{Provider Available?};
    B -- "isAgentAllowed()" --> F{Agent Feature Available?};
    B -- "requiredLocalModelIds()" --> G{Required Models List};
    B -- "filterModeOptionsByPolicy()" --> H{Filtered UI Options};

    subgraph PolicyStore
        PS[PolicyDecisionSnapshot<br>status, policy, appVersion, accountId, authGeneration, revision]
        PS -- "Updates" --> B;
    end

    subgraph OrgPolicy
        OP[OrgPolicy<br>transcription, llm, features, sharing, dataRetention, requiredLocalModels, minAppVersion]
        OP -- "Defines constraints" --> PS;
    end

    style PS fill:#f9f,stroke:#333,stroke-width:2px
    style OP fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Policy Rules and Feature Gating**
Sources: `src/stores/policyRules.ts`, `src/stores/policyStore.ts`, `src/types/policy.ts`, `test/helpers/policyRules.test.js`

## Workspace Policy Manager

The `workspacePolicyManager` (`src/helpers/workspacePolicyManager.js` [src/helpers/workspacePolicyManager.js:48-406]()) in the main process is responsible for fetching, caching, and managing the organizational policy. It interacts with the OpenWhispr API to retrieve the `OrgPolicy` for the authenticated user.

Key responsibilities:
*   **Fetching Policy**: It makes authenticated requests to the `/api/workspace-policy` endpoint.
*   **Caching**: Policies are cached locally using `readWorkspacePolicyCache` and `writeWorkspacePolicyCache` [src/helpers/workspacePolicyManager.js:9-9](). This allows for offline operation and faster startup.
*   **Identity Management**: It captures and asserts the current user's identity (`accountId`, `authGeneration`, `authHeaders`) to ensure the correct policy is applied.
*   **Error Handling**: It handles various error conditions, including authentication context changes (`AuthContextError` [src/helpers/workspacePolicyManager.js:6-6]()) and network issues, and can mark a policy as "unresolvable" (`POLICY_UNRESOLVABLE` [src/helpers/workspacePolicyManager.js:12-12]()).
*   **Broadcasting Updates**: Once a policy is fetched or updated, it broadcasts the `PolicyIpcSnapshot` to the renderer process via `window.electronAPI.onWorkspacePolicyChanged` [src/stores/policyStore.ts:152-158]().

The `createWorkspacePolicyManager` function [src/helpers/workspacePolicyManager.js:48-60]() initializes the manager with dependencies like `cachePath`, `getApiUrl`, `proxyFetch`, and `tokenStore`. It also includes logic for refreshing policies at regular intervals and on network/focus events.

The `policyStore` in the renderer process listens for these broadcasts and updates its state accordingly, which then triggers UI and service changes based on the new policy.

```mermaid
graph TD
    A[Renderer Process] --> B{usePolicyStore.fetchPolicy()};
    B -- "IPC Call" --> C[Main Process];
    C --> D{workspacePolicyManager.getPolicy()};
    D -- "Authenticated Request" --> E[OpenWhispr API<br>/api/workspace-policy];
    E -- "OrgPolicy JSON" --> D;
    D -- "Validates & Caches" --> F[Local Policy Cache];
    D -- "Broadcasts PolicyIpcSnapshot" --> C;
    C -- "IPC Event" --> A;
    A --> G{policyStore Updates State};
    G --> H[UI / Services Adapt to Policy];

    subgraph Main Process Components
        D; F;
    end

    subgraph Renderer Process Components
        B; G; H;
    end
```
**Diagram: Workspace Policy Manager Data Flow**
Sources: `src/helpers/workspacePolicyManager.js`, `src/stores/policyStore.ts`, `src/types/policy.ts`, `test/helpers/workspacePolicyManager.test.js`

## Enterprise Identity Store and Managed Config

For enterprise-specific AI configurations, OpenWhispr utilizes the `enterpriseIdentityStore` (`src/stores/enterpriseIdentityStore.ts` [src/stores/enterpriseIdentityStore.ts:39-142]()). This store manages the `ManagedEnterpriseConfig`, which defines how enterprise AI providers are configured and enforced.

The `ManagedEnterpriseConfig` includes:
*   `providers`: A list of enterprise AI providers, each with a `mode` (e.g., "disabled", "managed_required", "user_choice"), `allowManualSetup`, and other provider-specific settings.
*   `generation`: A version number for the configuration.

The `useEnterpriseIdentityStore` is a Zustand store that holds the `accountId`, `workspaceId`, `authGeneration`, `status` (idle, loading, ready, error), and the `ManagedEnterpriseConfig`.

The `refresh` method [src/stores/enterpriseIdentityStore.ts:48-126]() in the store fetches the managed enterprise configuration from the `EnterpriseIdentityService` (`src/services/EnterpriseIdentityService.ts`). This service, in turn, communicates with the OpenWhispr API to retrieve the enterprise-specific AI settings.

The `resolveManagedEnterpriseScope` function (`src/helpers/enterpriseManagedConfig.mjs` [src/helpers/enterpriseManagedConfig.mjs:1-100]()) is used to determine the effective setup mode for a given AI inference scope (e.g., "llm", "transcription"). It considers the `ManagedEnterpriseConfig` and the user's current settings to decide if a provider is `disabled`, `managed_required`, or `user_choice`.

This system ensures that enterprise users operate within the boundaries set by their organization for AI model usage, including which providers are available and whether manual setup is permitted.

```mermaid
graph TD
    A[UI Component (e.g., Settings)] --> B{useEnterpriseIdentityStore.refresh()};
    B -- "Calls" --> C[EnterpriseIdentityService.getManagedEnterpriseConfig()];
    C -- "API Request" --> D[OpenWhispr API<br>/api/enterprise-config];
    D -- "ManagedEnterpriseConfig" --> C;
    C -- "Updates" --> E[useEnterpriseIdentityStore State<br>accountId, workspaceId, config, status];
    E --> F{resolveManagedEnterpriseScope()};
    F -- "Determines" --> G[Effective AI Setup Mode<br>disabled, managed_required, user_choice];
    G --> H[UI / Services Adapt to Enterprise AI Policy];
```
**Diagram: Enterprise Identity and Managed Config Flow**
Sources: `src/stores/enterpriseIdentityStore.ts`, `src/services/EnterpriseIdentityService.ts`, `src/helpers/enterpriseManagedConfig.mjs`, `src/types/enterpriseIdentity.ts`

## Policy Gating Features Across UI and Services

The policies defined and managed by these systems directly gate features throughout the OpenWhispr application.

*   **UI Visibility**: UI elements related to transcription modes, LLM providers, and specific features (like the AI agent or web search) are dynamically enabled or disabled based on the `policyRules` evaluations. For example, if `isAgentAllowed()` [src/stores/policyRules.ts:106-108]() returns `false`, the agent overlay and related controls might be hidden.
*   **Settings Configuration**: In the settings pages, options for data retention, cloud backup, and local model downloads are constrained by the policy. Users might see options grayed out or entirely removed if the policy dictates a specific setting (e.g., `lockedLocalHistoryValue()` [src/stores/policyRules.ts:55-60]() or `maxAudioRetentionDays()` [src/stores/policyRules.ts:72-74]()).
*   **Service Behavior**: Core services, such as the transcription pipeline and AI reasoning system, consult the policy before executing operations. For instance, a request to use a disallowed cloud transcription provider would be rejected by the service layer, even if a UI bug allowed the user to select it.
*   **Minimum App Version Enforcement**: The `minAppVersion` policy ensures that users are running a sufficiently updated version of the application. If `isUpdateRequiredByOrg()` [src/stores/policyRules.ts:31-35]() is true, the application might display an update banner or prevent certain actions until updated.
*   **Required Local Models**: The `requiredLocalModelIds()` [src/stores/policyRules.ts:133-150]() function informs the model download system which models must be present on the user's device, potentially prompting downloads or blocking features if missing.

This comprehensive approach ensures that OpenWhispr adheres to organizational governance requirements, providing a secure and compliant experience for enterprise users.

Sources: `src/stores/policyRules.ts`, `src/stores/policyStore.ts`, `src/stores/enterpriseIdentityStore.ts`, `src/types/policy.ts`, `src/utils/version.ts`

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-notarize.yml](.github/workflows/build-and-notarize.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [electron-builder.json](electron-builder.json)
- [test/helpers/noteCloudUpsertGuard.test.js](test/helpers/noteCloudUpsertGuard.test.js)
- [test/helpers/snippetsDatabase.test.js](test/helpers/snippetsDatabase.test.js)
- [test/helpers/translationHistory.test.js](test/helpers/translationHistory.test.js)

</details>



This page documents OpenWhispr's build system, development workflow, and CI/CD pipeline. It covers local development setup, npm scripts, native binary compilation, Electron packaging configuration, GitHub Actions workflows, and the auto-update mechanism.

For information about specific native binaries and their integration, see [Native Binary Integration](#8.2). For details on the project structure and dependencies, see [Project Structure and Dependencies](#1.1).

---

## Development Environment

OpenWhispr uses a modern JavaScript build toolchain with Electron, Vite, and React. The development environment supports hot-reloading for the renderer process while requiring restarts for main process changes.

### Prerequisites

The project requires:
- **Node.js**: Version 24 or higher is required and pinned [package.json:7-9]().
- **npm**: Comes with Node.js.
- **Platform-specific build tools**:
  - **macOS**: Xcode Command Line Tools for Swift compilation.
  - **Windows**: Visual Studio Build Tools for C++ compilation.
  - **Linux**: gcc, g++, make, and libraries like `libx11-dev`, `libxtst-dev`, `libatspi2.0-dev`, `libglib2.0-dev` [.github/workflows/build-and-notarize.yml:114-115]().

### Project Structure

```
openwhispr/
├── main.js                    # Electron main process entry point
├── preload.js                 # Secure IPC bridge
├── src/                       # Renderer process source
│   ├── App.jsx               # React application root
│   ├── components/           # UI components
│   ├── hooks/                # React hooks
│   └── vite.config.ts        # Vite bundler configuration
├── resources/                 # Native source and binary storage
│   ├── bin/                  # Downloaded/Compiled native binaries
│   ├── mac/                  # macOS entitlements and plists
│   └── linux/                # Linux install/remove scripts
├── scripts/                   # Build and download scripts
│   ├── build-globe-listener.js
│   ├── download-whisper-cpp.js
│   ├── download-llama-server.js
│   └── download-sherpa-onnx.js
├── electron-builder.json     # Packaging configuration
└── package.json              # Dependencies and scripts
```

Sources: [package.json:1-100](), [CLAUDE.md:39-115]()

### Development Scripts

The primary development commands are defined in [package.json:10-77]():

| Script | Purpose | Lifecycle |
|--------|---------|-----------|
| `npm run dev` | Start development mode | Runs `predev` → concurrent renderer + main |
| `npm run dev:renderer` | Vite dev server only | Hot-reloads React UI via Vite |
| `npm run dev:main` | Electron main process | Runs `scripts/run-electron.js --dev` |
| `npm run compile:native` | Build native helpers | Compiles Swift/C source in `resources/` |
| `npm run build` | Full production build | Vite build → electron-builder |

**Development Mode Workflow:**

```mermaid
graph TB
    DevCmd["npm run dev"]
    Predev["predev hook"]
    CompileNative["compile:native"]
    CompileGlobe["compile:globe<br/>(macOS Swift binary)"]
    CompileWinkeys["compile:winkeys<br/>(Windows C binary)"]
    Downloads["Download Tasks<br/>(Qdrant, Embeddings, VAD)"]
    Concurrent["concurrently -k -r"]
    DevRenderer["dev:renderer<br/>Vite dev server"]
    DevMain["dev:main<br/>run-electron.js --dev"]
    
    DevCmd --> Predev
    Predev --> CompileNative
    Predev --> Downloads
    CompileNative --> CompileGlobe
    CompileNative --> CompileWinkeys
    Downloads --> Concurrent
    CompileNative --> Concurrent
    Concurrent --> DevRenderer
    Concurrent --> DevMain
    
    DevRenderer -.->|Hot Module Replacement| DevMain
```

Sources: [package.json:22-29]()

The development environment uses `concurrently` to run both the Vite dev server (renderer) and Electron main process simultaneously. The main process connects to the dev server via `scripts/run-electron.js` which sets `NODE_ENV=development` [package.json:28]().

---

## Native Binary Integration

OpenWhispr integrates several native components that are either compiled locally or downloaded from GitHub releases to support features like push-to-talk, fast-pasting, and local AI inference.

### Compilation vs. Download
- **Compiled Locally**: macOS Globe listener, fast-paste helpers, and mic listeners are compiled from Swift/C source in `resources/` using scripts like `scripts/build-globe-listener.js` [package.json:11-22]().
- **Downloaded**: Heavyweight binaries like `whisper-cpp`, `llama-server`, and `sherpa-onnx` are fetched via download scripts [package.json:51-67]().

For detailed information on architecture detection and binary resolution, see [Native Binary Integration](#8.2).

Sources: [package.json:11-22,51-67](), [CLAUDE.md:44-51]()

---

## Build Lifecycle

The production build process follows a multi-stage pipeline with prebuild hooks, renderer compilation, and Electron packaging.

```mermaid
graph TB
    BuildCmd["npm run build"]
    Prebuild["prebuild hook"]
    
    subgraph "Native Prep"
        Compile["compile:native"]
        DL_Whisper["download:whisper-cpp"]
        DL_Llama["download:llama-server"]
        DL_Sherpa["download:sherpa-onnx"]
        DL_Models["download:diarization-models"]
    end
    
    ViteBuild["npm run build:renderer<br/>(vite build)"]
    ElectronBuilder["electron-builder"]
    
    BuildCmd --> Prebuild
    Prebuild --> Compile & DL_Whisper & DL_Llama & DL_Sherpa & DL_Models
    Compile & DL_Whisper & DL_Llama & DL_Sherpa & DL_Models --> ViteBuild
    ViteBuild --> ElectronBuilder
```

Sources: [package.json:30-31]()

### Prebuild Phase
The `prebuild` hook [package.json:30]() ensures all native dependencies are ready. It downloads binaries for the `--current` platform to optimize CI time, but also supports `--all` for multi-platform distribution. It also prepares local AI models such as `diarization-models` and `whisper-vad-model` [package.json:66-67]().

---

## Electron Builder Configuration

The [electron-builder.json]() file defines how the application is packaged. It uses `asarUnpack` for native modules that require direct filesystem access and `extraResources` for external binaries.

### Key Packaging Directives
- **ASAR Unpacking**: Modules like `ffmpeg-static`, `better-sqlite3`, `onnxruntime-node`, and `@napi-rs/keyring` are unpacked from the ASAR archive to ensure they function correctly [electron-builder.json:90-95]().
- **Extra Resources**: The `resources/bin/` directory is mapped to `bin/` in the final package, including all platform-specific AI servers and hotkey listeners [electron-builder.json:98-135]().
- **macOS Notarization**: Configured with `hardenedRuntime: true` and specific entitlements for microphone and accessibility access [electron-builder.json:151-170]().

For configuration details, see [Electron Builder Configuration](#8.3).

Sources: [electron-builder.json:90-170]()

---

## CI/CD and Release Process

OpenWhispr uses GitHub Actions for automated building, signing, and notarization across Windows, macOS (x64/arm64), and Linux.

### Workflow Integration

```mermaid
graph LR
    Push["Git Push / Tag"]
    subgraph "GitHub Actions"
        Tests["tests.yml"]
        BuildAndNotarize["build-and-notarize.yml"]
        Release["release.yml"]
    end
    
    subgraph "Build Matrix"
        Win["Windows (Azure Sign)"]
        Mac["macOS (Notarize)"]
        Lin["Linux (AppImage/deb)"]
    end
    
    Push --> Tests
    Tests --> BuildAndNotarize
    Push -->|v*.*.* tag| Release
    BuildAndNotarize & Release --> Win & Mac & Lin
```

Sources: [.github/workflows/build-and-notarize.yml:1-16](), [.github/workflows/release.yml:1-6](), [.github/workflows/tests.yml:1-5]()

The CI pipeline handles complex tasks such as **macOS Notarization** and **Windows Azure Code Signing** [electron-builder.json:173-179](). It also manages binary caching to speed up build times [.github/workflows/build-and-notarize.yml:72-75](). The `tests.yml` workflow runs quality checks, translation checks, dependency audits, and unit tests on pull requests [.github/workflows/tests.yml:7-38](). The `build-and-notarize.yml` workflow performs similar quality checks and builds for `main` and `develop` branches [.github/workflows/build-and-notarize.yml:19-52](). The `release.yml` workflow is triggered on version tags and publishes artifacts [.github/workflows/release.yml:4-6,137-143]().

For details on the release pipeline, see [CI/CD and Release Process](#8.4).

---

## Auto-Update System

OpenWhispr includes an integrated auto-update system using `electron-updater`. The system tracks update status and provides a UI for downloading and installing new versions.

- **Tracking**: The `useUpdater` hook handles update detection and progress tracking in the UI.
- **UI**: Update notifications are integrated into the `TitleBar` and `ControlPanel`.
- **Security**: Updates are verified against signatures during the download process. The `src/updater.js` file contains the core logic for update checks and installation [electron-builder.json:33]().

For the update flow and integration details, see [Auto-Update System](#8.5).

Sources: [electron-builder.json:33](), [package.json:46](), [CHANGELOG.md:56]()

---

**Sources:**
- [package.json:1-100]()
- [electron-builder.json:1-240]()
- [.github/workflows/build-and-notarize.yml:1-220]()
- [.github/workflows/release.yml:1-210]()
- [.github/workflows/tests.yml:1-38]()
- [CLAUDE.md:1-120]()
- [CHANGELOG.md:10-60]()
- [package-lock.json:1-100]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This document guides developers through setting up the OpenWhispr development environment, understanding the npm script system, and running the application locally. It covers Node.js requirements, initial repository setup, native binary compilation, and the dual-process development architecture involving Electron and Vite.

For information about production builds and packaging, see [Native Binary Integration](#8.2). For CI/CD workflows and automated releases, see [CI/CD and Release Process](#8.4).

---

## Prerequisites

OpenWhispr requires Node.js and platform-specific build tools for native binary compilation.

### Core Requirements

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| **Node.js** | 24.x or higher | JavaScript runtime (pinned for stability) |
| **npm** | Bundled with Node.js | Dependency management and script execution |

Sources: [package.json:7-9](), [CLAUDE.md:23-23]()

### Platform-Specific Requirements

**macOS:**
- **Xcode Command Line Tools**: Required for Swift compilation (Globe key listener, mic listener).
  - Install: `xcode-select --install`
- **macOS 10.15+**: Minimum OS version for Electron compatibility.

**Windows:**
- **Windows 10+**: Minimum OS version.
- **Visual Studio Build Tools or MinGW-w64**: Required for compiling Windows-specific C binaries (key listener, mic listener).

**Linux:**
- **Standard Development Tools**: `gcc`, `make`, etc.
- **Audio Libraries**: `libpulse-dev` or `libasound2-dev` for system audio capture features.

Sources: [CLAUDE.md:50-53](), [package.json:11-23]()

---

## Initial Repository Setup

### 1. Clone and Install

```bash
# Clone the repository
git clone https://github.com/OpenWhispr/openwhispr.git
cd openwhispr

# Install dependencies (runs electron-builder install-app-deps automatically)
npm install
```

The `npm install` command triggers a `postinstall` script that executes `electron-builder install-app-deps` to ensure native modules (like `better-sqlite3` and `onnxruntime-node`) are rebuilt for the current Electron version.

Sources: [README.md:60-64](), [package.json:33-33]()

### 2. Native Binary Compilation

OpenWhispr relies on several custom native binaries for low-level system integration (global hotkeys, clipboard automation, mic monitoring). These must be compiled before the app can run:

```bash
# Compiles all native listeners and helpers
npm run compile:native
```

This script executes a series of build tasks:
- `compile:globe`: Compiles `scripts/build-globe-listener.js` which builds the macOS Globe key listener [package.json:11-11]().
- `compile:fast-paste`: Compiles `scripts/build-macos-fast-paste.js` which builds the macOS fast-paste binary [package.json:12-12]().
- `compile:winkeys`: Compiles `scripts/build-windows-key-listener.js` which builds the Windows key listener [package.json:13-13]().
- `compile:mic-listener`: Compiles `scripts/build-macos-mic-listener.js` which builds the macOS mic listener [package.json:20-20]().
- `compile:audio-tap`: Compiles `scripts/build-macos-audio-tap.js` which builds the macOS system audio capture helper [package.json:23-23]().

Sources: [package.json:11-24](), [CLAUDE.md:50-53]()

### 3. Binary Dependency Downloads

OpenWhispr bundles several heavy binaries (Whisper, LLM servers, Vector DB) that are not part of the git repo. These are fetched via specialized scripts:

```bash
# Pre-dev hook downloads essential runtime binaries
npm run predev:main
```

This command downloads:
- **Qdrant**: Vector database for semantic search [package.json:67-67]().
- **all-MiniLM-L6-v2**: ONNX embedding model [package.json:69-69]().
- **Silero VAD**: Voice activity detection model for Whisper [package.json:71-71]().
- **Meeting AEC Helper**: Acoustic Echo Cancellation utility [package.json:65-65]().
- **sherpa-onnx**: For local Parakeet transcription [package.json:56-56]().
- **yt-dlp**: For downloading audio/video from URLs [package.json:58-58]().

Sources: [package.json:28-28](), [package.json:56-71]()

---

## Development Mode Architecture

OpenWhispr uses a dual-process development architecture. `concurrently` is used to run the Vite dev server (for the React frontend) and the Electron process (for the Node.js backend) simultaneously.

### Development Flow Diagram

```mermaid
graph TB
    subgraph "npm_run_dev"
        A["concurrently"] --> B["npm:dev:renderer"]
        A --> C["npm:dev:main"]
    end
    
    subgraph "Renderer_Process_Vite"
        B --> D["Vite_Dev_Server_Port_5183"]
        D --> E["React_19_Frontend"]
        E --> F["HMR_Hot_Module_Replacement"]
    end
    
    subgraph "Main_Process_Electron"
        C --> G["scripts/run-electron.js"]
        G --> H["Electron_App_main.js"]
        H --> I["IPC_Handlers"]
    end

    subgraph "Sidecar_Processes"
        H -- "spawns" --> J["whisper-server_binary"]
        H -- "spawns" --> K["llama-server_binary"]
        H -- "spawns" --> L["qdrant_binary"]
        H -- "spawns" --> M["onnxWorker_Utility_Process"]
    end

    H -- "loads URL" --> D
    E -- "window.electronAPI" --> I
```

Sources: [package.json:27-30](), [CLAUDE.md:27-31]()

### Development Server Details

The `DevServerManager` class handles the coordination between the Vite server and the Electron shell.

- **Port**: Defaults to `5183`. It can be overridden via `OPENWHISPR_DEV_SERVER_PORT`.
- **Waiting Logic**: The main process uses `waitForDevServer` to poll the Vite port before attempting to load the window, ensuring the frontend is ready.
- **URL Routing**: The app distinguishes between the main dictation overlay and the control panel via query parameters (e.g., `?panel=true`).

Sources: [CLAUDE.md:17-17]()

---

## Environment Variables

OpenWhispr manages secrets and configuration using a combination of `.env` files and the OS keyring.

| Variable | Description |
|----------|-------------|
| `NODE_ENV` | Set to `development` during `npm run dev` [package.json:29-29](). |
| `OPENWHISPR_DEV_SERVER_PORT` | Port for the Vite dev server (default 5183). |
| `OPENWHISPR_LOG_LEVEL` | Controls verbosity of `debugLogger`. |
| `GITHUB_TOKEN` | (Optional) Used by download scripts to avoid GitHub API rate limits. |

Sources: [package.json:29-29]()

---

## Native Binary Integration

OpenWhispr bridges "Natural Language Space" (user voice/commands) to "Code Entity Space" (binaries/scripts) by spawning specialized processes.

### Binary Resolution Pattern

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        A["main.js"] --> B["WhisperManager.js"]
        A --> C["LlamaServerManager.js"]
        A --> D["QdrantManager.js"]
        
        B --> E["whisper-server_binary"]
        C --> F["llama-server_binary"]
        D --> G["qdrant_binary"]
    end

    subgraph "Binary_Management"
        H["scripts/download-whisper-cpp.js"] -- "fetches" --> E
        I["scripts/download-llama-server.js"] -- "fetches" --> F
        J["scripts/download-qdrant.js"] -- "fetches" --> G
    end
```

Sources: [package.json:52-54](), [package.json:54-55](), [package.json:67-68]()

### Llama.cpp and Local Inference

The `LlamaServerManager` (not `LlamaCppInstaller` as previously stated) manages the availability of the `llama-server` binary. It checks for a system-wide installation (via `which` or `where`) before falling back to the bundled version. For more complex model lifecycle management, the `ModelManager` class handles model downloads to `~/.cache/openwhispr/models`.

- **Binary Resolution**: `LlamaServerManager.getBinaryPath()` checks system paths first, then local `userData/llama-cpp`.
- **Model Storage**: `ModelManager` uses `app.getPath("home")` to establish a persistent cache directory for GGUF and ONNX models.
- **Inference Execution**: `LlamaServerManager.runInference` handles the spawning of `llama-server` with appropriate parameters like `--temp`, `--top-k`, and `--repeat-penalty`.

Sources: [package.json:54-55]()

---

## Summary of npm Scripts

| Script | Purpose |
|--------|---------|
| `npm install` | Install JS dependencies and rebuild native modules [package.json:33-33](). |
| `npm run compile:native` | Compile all platform-specific C/Swift helpers [package.json:24-24](). |
| `npm run dev` | Start the full development environment (Electron + Vite) [package.json:27-27](). |
| `npm run download:whisper-cpp` | Download the Whisper inference engine [package.json:52-52](). |
| `npm run download:llama-server` | Download the local LLM inference engine [package.json:54-54](). |
| `npm run download:qdrant` | Download the Qdrant vector database binary [package.json:67-67](). |
| `npm run download:embedding-model` | Fetch the MiniLM model for local semantic search [package.json:69-69](). |
| `npm run predev:main` | Pre-development hook to compile native binaries and download essential runtime binaries [package.json:28-28](). |

Sources: [package.json:10-71]()

---

# Page: Native Binary Integration

# Native Binary Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [native/meeting-aec-helper/CMakeLists.txt](native/meeting-aec-helper/CMakeLists.txt)
- [native/meeting-aec-helper/compat/rtc_base/win32.h](native/meeting-aec-helper/compat/rtc_base/win32.h)
- [scripts/afterPack.js](scripts/afterPack.js)
- [scripts/build-macos-fast-paste.js](scripts/build-macos-fast-paste.js)
- [scripts/build-meeting-aec-helper.js](scripts/build-meeting-aec-helper.js)
- [scripts/download-llama-server.js](scripts/download-llama-server.js)
- [scripts/download-minilm.js](scripts/download-minilm.js)
- [scripts/download-sherpa-onnx.js](scripts/download-sherpa-onnx.js)
- [scripts/download-whisper-cpp.js](scripts/download-whisper-cpp.js)
- [scripts/lib/download-utils.js](scripts/lib/download-utils.js)
- [scripts/lib/linux-launcher.js](scripts/lib/linux-launcher.js)
- [scripts/lib/meeting-aec-build.js](scripts/lib/meeting-aec-build.js)
- [src/helpers/localEmbeddings.js](src/helpers/localEmbeddings.js)
- [src/helpers/onnxWorkerClient.js](src/helpers/onnxWorkerClient.js)
- [src/helpers/speakerEmbeddings.js](src/helpers/speakerEmbeddings.js)
- [src/helpers/whisperCppRelease.js](src/helpers/whisperCppRelease.js)
- [src/workers/onnxWorker.js](src/workers/onnxWorker.js)
- [test/helpers/linuxLauncherSandbox.test.js](test/helpers/linuxLauncherSandbox.test.js)
- [test/helpers/transcriptText.test.js](test/helpers/transcriptText.test.js)

</details>



## Purpose and Scope

This page documents the integration of native binaries and platform-specific source code within OpenWhispr. It covers the download lifecycle for AI runtimes (whisper.cpp, llama.cpp, sherpa-onnx), the compilation of native C/Swift utilities for system integration (hotkeys, clipboard), and the resolution patterns used to locate these assets at runtime.

---

## Binary Download System

OpenWhispr utilizes a suite of Node.js scripts to fetch prebuilt binaries from GitHub releases. This ensures that large AI runtimes are not committed to the repository while providing reproducible environments for developers and CI/CD pipelines.

### Download Architecture and Utility Library

All download scripts depend on `scripts/lib/download-utils.js`, which provides a standardized interface for GitHub API interaction, file downloading with progress tracking, and archive extraction.

**Key Functions in `download-utils.js`:**
*   `fetchLatestRelease(repo, options)`: Queries the GitHub API for releases, supporting pinned tags or prefix matching [scripts/lib/download-utils.js:85-122]().
*   `downloadFile(url, dest)`: Downloads assets with automated retries (max 3) and redirect handling [scripts/lib/download-utils.js:144-224]().
*   `extractZip(zipPath, destDir)` / `extractArchive(path, dest)`: Handles decompression of platform-specific archives [scripts/lib/download-utils.js:5-12]().

### Core Download Scripts

| Script | Runtime / Binary | Source Repository | Key Files Downloaded |
| :--- | :--- | :--- | :--- |
| `download-whisper-cpp.js` | Whisper Transcription | `OpenWhispr/whisper.cpp` | `whisper-server-platform-arch` [scripts/download-whisper-cpp.js:14-40]() |
| `download-llama-server.js` | Llama Reasoning | `ggml-org/llama.cpp` | `llama-server`, `.dll`/`.dylib`/`.so` [scripts/download-llama-server.js:14-51]() |
| `download-sherpa-onnx.js` | Parakeet & Diarization | `k2-fsa/sherpa-onnx` | `sherpa-onnx-ws`, `sherpa-onnx-diarize` [scripts/download-sherpa-onnx.js:7-45]() |
| `download-qdrant.js` | Vector Database | `qdrant/qdrant` | `qdrant` binary |
| `download-minilm.js` | MiniLM Embeddings | `sentence-transformers/all-MiniLM-L6-v2` | `model.onnx`, `tokenizer.json` |
| `download-yt-dlp.js` | YouTube Downloader | `yt-dlp/yt-dlp` | `yt-dlp` binary |
| `download-windows-key-listener.js` | PTT Hotkeys (Win) | `OpenWhispr/openwhispr` | `windows-key-listener.exe` |

### Implementation Detail: `download-whisper-cpp.js`
The script maps the current Node.js `process.platform` and `process.arch` to specific GitHub asset names [scripts/download-whisper-cpp.js:19-40](). It supports a `--current` flag to download only the host's binary or downloads all platform variants for universal packaging [scripts/download-whisper-cpp.js:191-198](). It also includes logic to verify and copy required MSVC runtime DLLs for Windows builds [scripts/download-whisper-cpp.js:41-43](), [scripts/download-whisper-cpp.js:127-140]().

**Sources:** [scripts/lib/download-utils.js:1-230](), [scripts/download-whisper-cpp.js:1-198](), [scripts/download-llama-server.js:1-199](), [scripts/download-sherpa-onnx.js:1-183]()

---

## Native Compilation (Resources)

For low-level system integrations where prebuilt binaries are unavailable or frequent source changes occur, OpenWhispr compiles native code directly from the `native/` directory during the build process.

### Meeting AEC Helper
This C++ utility provides Acoustic Echo Cancellation (AEC) functionality using WebRTC's audio processing module.

*   **Source:** `native/meeting-aec-helper/src/main.cc`
*   **Build Logic:** `scripts/build-meeting-aec-helper.js` manages the download of WebRTC APM and Abseil-CPP third-party sources [scripts/lib/meeting-aec-build.js:115-138](), generates a CMake manifest [scripts/lib/meeting-aec-build.js:309-310](), and then uses CMake to build the helper binary [scripts/build-meeting-aec-helper.js:188-217](). It also includes a direct compilation fallback for Linux/macOS if CMake is not available [scripts/build-meeting-aec-helper.js:131-186]().
*   **Hashing:** To optimize build times, it computes a hash of all relevant source files and only rebuilds if changes are detected [scripts/build-meeting-aec-helper.js:222-223]().

### Windows Key Listener
Used for Push-to-Talk (PTT) functionality, this utility uses a Low-Level Keyboard Hook (`WH_KEYBOARD_LL`) to detect global key events.

*   **Source:** `resources/windows-key-listener.c`
*   **Build Logic:** `scripts/build-windows-key-listener.js` attempts local compilation using `cl` (MSVC), `gcc` (MinGW), or `clang` [scripts/build-windows-key-listener.js:103-129]().
*   **Fallback:** If no compiler is found, it triggers `download-windows-key-listener.js` to fetch a prebuilt binary [scripts/build-windows-key-listener.js:59-80]().

### macOS Fast Paste
A Swift utility used to automate text insertion into external applications via the Accessibility API.

*   **Source:** `resources/macos-fast-paste.swift`
*   **Build Logic:** `scripts/build-macos-fast-paste.js` uses `swiftc` or `xcrun` to target specific architectures (`arm64` or `x86_64`) [scripts/build-macos-fast-paste.js:119-150]().
*   **Hashing:** To optimize build times, it generates a `.hash` file and only rebuilds if the Swift source has changed [scripts/build-macos-fast-paste.js:94-113]().

**Sources:** [scripts/lib/meeting-aec-build.js:1-446](), [scripts/build-meeting-aec-helper.js:1-272](), [native/meeting-aec-helper/compat/rtc_base/win32.h:1-13](), [scripts/build-macos-fast-paste.js:1-174]()

---

## Binary Resolution and ASAR Unpacking

### ASAR Unpacking Pattern
Because native binaries and shared libraries (`.dll`, `.dylib`, `.so`) cannot be executed from within a compressed ASAR archive, they are explicitly unpacked or included as `extraResources` in the `electron-builder.json` configuration.

*   **Unpacked Node Modules:** `ffmpeg-static`, `better-sqlite3`, `onnxruntime-node`, and `@napi-rs/keyring` are extracted to the `app.asar.unpacked` directory.
*   **Extra Resources:** All binaries in `resources/bin/` are copied to a `bin/` folder relative to the app executable.

### Path Resolution Logic
The application resolves binary paths by checking the production `process.resourcesPath` first, falling back to a relative path from `__dirname` during development.

```mermaid
graph TD
    A["Start Binary Resolution"] --> B{"isPackaged?"}
    B -- "Yes" --> C["Base = process.resourcesPath"]
    B -- "No" --> D["Base = path.join(__dirname, '..', 'resources')"]
    C --> E["Path = path.join(Base, 'bin', binaryName)"]
    D --> E
    E --> F{"fs.existsSync(Path)?"}
    F -- "Yes" --> G["Return Absolute Path"]
    F -- "No" --> H["Try Architecture-specific Suffix<br/>(e.g. -darwin-arm64)"]
```
The `SpeakerEmbeddings` and `LocalEmbeddings` classes demonstrate this pattern. For example, `SpeakerEmbeddings.getModelPath()` first checks `process.resourcesPath` for a bundled model, then falls back to a service-specific model directory [src/helpers/speakerEmbeddings.js:21-29](). Similarly, `LocalEmbeddings._resolveModelDir()` checks `process.resourcesPath` and a project-specific `resources/bin` path before falling back to a cache directory [src/helpers/localEmbeddings.js:21-43]().

**Sources:** [src/helpers/speakerEmbeddings.js:21-29](), [src/helpers/localEmbeddings.js:21-43]()

---

## `afterPack` Steps

The `afterPack` hook in `electron-builder` executes custom scripts after the application is packaged into its final directory structure but before the installer is created. This is crucial for optimizing the final bundle and ensuring platform-specific compatibility.

### `scripts/afterPack.js` Operations:
1.  **macOS Resource Binary Signing:** For macOS builds, this script identifies all Mach-O binaries and frameworks within the `Contents/Resources` directory and registers them with `electron-builder` for code signing. This ensures that all native executables and libraries are properly signed, which is required for notarization and execution on macOS [scripts/afterPack.js:112-135]().
2.  **`onnxruntime-node` Binary Stripping:** To reduce the final application size, `afterPack.js` removes `onnxruntime-node` binaries that are not relevant to the target platform and architecture. For universal macOS builds, it retains both `arm64` and `x64` architectures; otherwise, it keeps only the specific target architecture [scripts/afterPack.js:141-193]().
3.  **Linux XWayland Wrapper:** For Linux builds, the main executable is wrapped in a shell script. This script forces the use of XWayland (if available), reads user-defined flags from `~/.config/open-whispr-flags.conf`, and provides a fallback to `--no-sandbox` in environments where the Chromium sandbox might fail (e.g., AppImage on certain Linux distributions) [scripts/afterPack.js:199-210]().

**Sources:** [scripts/afterPack.js:1-211]()

---

## CI/CD Pipeline Integration

Native binaries are integrated into the GitHub Actions workflows to ensure all release artifacts are fully functional across Linux, Windows, and macOS.

### Build Workflow Entity Mapping

```mermaid
graph LR
    subgraph "CI Workflow (build-and-notarize.yml)"
        LINUX["build-linux"]
        WIN["build-windows"]
        MAC["build-macos"]
    end

    subgraph "Code Entities"
        DW["download-whisper-cpp.js"]
        DL["download-llama-server.js"]
        DS["download-sherpa-onnx.js"]
        DQ["download-qdrant.js"]
        DMECH["build-meeting-aec-helper.js"]
        DMINILM["download-minilm.js"]
        DYTDLP["download-yt-dlp.js"]
        DNIRCMD["download-nircmd.js"]
        DWFP["download-windows-fast-paste.js"]
        BWKL["build-windows-key-listener.js"]
        DWML["download-windows-mic-listener.js"]
        BMFP["build-macos-fast-paste.js"]
        BMGL["build-macos-globe-listener.js"]
        BMML["build-macos-media-remote.js"]
        BMMTL["build-macos-mic-listener.js"]
        BMTM["build-macos-text-monitor.js"]
        DLFP["download-linux-fast-paste.js"]
        DLSAH["download-linux-system-audio-helper.js"]
        DLKL["download-linux-key-listener.js"]
        DLTM["download-linux-text-monitor.js"]
    end

    LINUX --> DW
    LINUX --> DL
    LINUX --> DS
    LINUX --> DQ
    LINUX --> DMECH
    LINUX --> DMINILM
    LINUX --> DYTDLP
    LINUX --> DLFP
    LINUX --> DLSAH
    LINUX --> DLKL
    LINUX --> DLTM

    WIN --> DW
    WIN --> DL
    WIN --> DS
    WIN --> DQ
    WIN --> DMECH
    WIN --> DMINILM
    WIN --> DYTDLP
    WIN --> DNIRCMD
    WIN --> DWFP
    WIN --> BWKL
    WIN --> DWML

    MAC --> DW
    MAC --> DL
    MAC --> DS
    MAC --> DQ
    MAC --> DMECH
    MAC --> DMINILM
    MAC --> DYTDLP
    MAC --> BMFP
    MAC --> BMGL
    MAC --> BMML
    MAC --> BMMTL
    MAC --> BMTM
```

### Key CI Steps:
1.  **Dependency Installation:** `npm ci` installs standard packages.
2.  **Binary Caching:** `actions/cache` stores the `resources/bin` directory, keyed by the hash of the download scripts.
3.  **Cross-Platform Downloads:**
    *   **Linux:** Fetches `whisper-server-linux-x64`, `llama-server-linux-x64-cpu`, `sherpa-onnx-ws-linux-x64`, `qdrant-linux-x64`, `meeting-aec-helper-linux-x64`, `minilm` models, `yt-dlp`, `linux-fast-paste`, `linux-system-audio-helper`, `linux-key-listener`, `linux-text-monitor`.
    *   **Windows:** Fetches `whisper-server-win32-x64`, `llama-server-win32-x64-cpu`, `sherpa-onnx-ws-win32-x64`, `qdrant-win32-x64`, `meeting-aec-helper-win32-x64`, `minilm` models, `yt-dlp`, `nircmd.exe`, `windows-fast-paste.exe`, `windows-key-listener.exe`, `windows-mic-listener.exe`. The `windows-key-listener.exe` is built via `scripts/build-windows-key-listener.js` which attempts local compilation first, then falls back to downloading.
    *   **macOS:** Fetches `whisper-server-darwin-arm64`/`x64`, `llama-server-darwin-arm64`/`x64`, `sherpa-onnx-ws-darwin-arm64`/`x64`, `qdrant-darwin-arm64`/`x64`, `meeting-aec-helper-darwin-arm64`/`x64`, `minilm` models, `yt-dlp` and compiles `macos-globe-listener`, `macos-fast-paste`, `macos-media-remote`, `macos-mic-listener`, `macos-text-monitor`.

**Sources:** [.github/workflows/build-and-notarize.yml:19-215](), [.github/workflows/release.yml:18-215]()

---

## Platform Detection Summary

The following table maps the system detection logic to the resulting binary filenames used across the scripts.

| Platform (`process.platform`) | Arch (`process.arch`) | Resolution Pattern | Example Output |
| :--- | :--- | :--- | :--- |
| `darwin` | `arm64` | `binary-darwin-arm64` | `whisper-server-darwin-arm64` |
| `darwin` | `x64` | `binary-darwin-x64` | `llama-server-darwin-x64` |
| `win32` | `x64` | `binary-win32-x64.exe` | `sherpa-onnx-ws-win32-x64.exe` |
| `linux` | `x64` | `binary-linux-x64` | `whisper-server-linux-x64` |

**Sources:** [scripts/download-whisper-cpp.js:19-40](), [scripts/download-llama-server.js:22-51](), [scripts/download-sherpa-onnx.js:12-45]()

---

# Page: Electron Builder Configuration

# Electron Builder Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-notarize.yml](.github/workflows/build-and-notarize.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [electron-builder.json](electron-builder.json)
- [resources/linux/after-install.sh](resources/linux/after-install.sh)
- [resources/linux/after-remove.sh](resources/linux/after-remove.sh)
- [src/components/ui/alert.tsx](src/components/ui/alert.tsx)
- [src/helpers/ensureYdotool.js](src/helpers/ensureYdotool.js)
- [test/helpers/noteCloudUpsertGuard.test.js](test/helpers/noteCloudUpsertGuard.test.js)
- [test/helpers/snippetsDatabase.test.js](test/helpers/snippetsDatabase.test.js)
- [test/helpers/translationHistory.test.js](test/helpers/translationHistory.test.js)

</details>



## Purpose and Scope

This document describes OpenWhispr's `electron-builder` configuration, which orchestrates the build, packaging, and distribution process for all platforms. The configuration defines file inclusion/exclusion patterns, ASAR packaging rules, platform-specific build settings (including macOS notarization and Windows Azure Trusted Signing), and installer behavior.

For the complete CI/CD workflow that invokes these build configurations, see [CI/CD and Release Process](#8.4). For auto-update implementation details, see [Auto-Update System](#8.5).

---

## Configuration File Overview

The primary configuration resides in [`electron-builder.json`](electron-builder.json:1-208)(), a standalone JSON file consumed by the `electron-builder` CLI. It defines how the application is identified, what files are bundled, and how it is signed for production.

**Build Configuration Data Flow**
Title: Configuration Source to Build Artifacts
```mermaid
graph TB
    subgraph "Build_Configuration_Sources"
        PkgJson["package.json Metadata & Scripts"]
        BuilderJson["electron-builder.json Packaging Configuration"]
        Scripts["scripts/ Download Scripts"]
    end
    
    subgraph "electron_builder_json_Structure"
        AppId["appId: com.gizmolabs.openwhispr"]
        Dirs["directories.output: dist"]
        Files["files[] - Inclusion Patterns"]
        AsarUnpack["asarUnpack[] - Native Modules"]
        ExtraRes["extraResources[] - Binaries"]
        
        BuilderJson --> AppId
        BuilderJson --> Dirs
        BuilderJson --> Files
        BuilderJson --> AsarUnpack
        BuilderJson --> ExtraRes
    end
    
    subgraph "Platform_Configurations"
        Mac["mac - DMG/ZIP + Notarization"]
        Win["win - NSIS + Azure Signing"]
        Linux["linux - AppImage/deb/rpm/flatpak"]
        
        BuilderJson --> Mac
        BuilderJson --> Win
        BuilderJson --> Linux
    end
    
    subgraph "Build_Outputs"
        MacDist["dist/OpenWhispr-*.dmg"]
        WinDist["dist/OpenWhispr Setup *.exe"]
        LinuxDist["dist/OpenWhispr-*.AppImage"]
        
        Mac --> MacDist
        Win --> WinDist
        Linux --> LinuxDist
    end
```

**Configuration Hierarchy**:

| Configuration Key | Type | Purpose |
|------------------|------|---------|
| `appId` | string | Unique identifier (`com.gizmolabs.openwhispr`) [electron-builder.json:2]() |
| `afterPack` | string | Hook for post-packaging scripts (`scripts/afterPack.js`) [electron-builder.json:3]() |
| `protocols` | object | Custom protocol handler (`openwhispr://`) [electron-builder.json:5-8]() |
| `files` | array | Inclusion/exclusion patterns for app bundle [electron-builder.json:14-89]() |
| `asarUnpack` | array | Native modules excluded from ASAR archive [electron-builder.json:90-96]() |
| `extraResources` | array | Binaries bundled outside app.asar [electron-builder.json:98-145]() |

Sources: [electron-builder.json:1-145]()

---

## File Inclusion and Exclusion Patterns

The `files` array defines the application bundle content. Inclusion patterns are processed first, followed by exclusion patterns (prefixed with `!`).

### Core Application Files
OpenWhispr packages the main process entry points, pre-compiled renderer assets, and essential metadata.

**Inclusion Patterns** [electron-builder.json:14-34]():
- **Main/Preload**: `main.js`, `preload.js`, `src/utils.js`, `src/updater.js`.
- **Renderer**: `src/dist/**/*` (Vite output).
- **Metadata**: `src/config/**/*`, `src/locales/**/*`, `src/models/**/*`, `src/components.json`.
- **Logic**: `src/helpers/**/*`, `src/hooks/**/*`, `src/services/localReasoningBridge.js`, `src/services/transcriptionBaseUrl.ts`, `src/stores/policyRules.ts`, `src/types/**/*`.

### Excluded Dependencies
To minimize bundle size, large development dependencies and non-runtime files are excluded [electron-builder.json:35-89]():

| Category | Excluded Patterns |
|----------|-------------------|
| **Build Tools** | `electron`, `electron-builder`, `vite`, `esbuild`, `rollup`, `typescript` |
| **Styling** | `postcss`, `autoprefixer`, `tailwindcss`, `lightningcss` |
| **Frontend Libs** | `react`, `react-dom`, `lucide-react`, `@radix-ui`, `shadcn-ui` (all bundled by Vite) |
| **Development** | `prettier`, `eslint`, `**/test/**`, `**/*.ts`, `**/*.map`, `CHANGELOG*` |

Sources: [electron-builder.json:14-89]()

---

## ASAR Packaging and Unpacking

Electron-builder packages most files into an `app.asar` archive. However, native Node.js modules and specific binaries must be unpacked to remain executable by the OS.

### asarUnpack Configuration
The following modules are unpacked into `app.asar.unpacked` [electron-builder.json:90-96]():

```json
"asarUnpack": [
  "**/node_modules/ffmpeg-static/**/*",
  "**/node_modules/ps-list/**/*",
  "**/node_modules/better-sqlite3/**/*",
  "**/node_modules/onnxruntime-node/**/*",
  "**/node_modules/@napi-rs/keyring/**/*",
  "src/workers/**/*"
]
```

- **ffmpeg-static**: Required for audio processing.
- **ps-list**: Used for process listing.
- **better-sqlite3**: Native C++ bindings for the local database.
- **onnxruntime-node**: Required for local embeddings.
- **@napi-rs/keyring**: Native integration with OS keychain (macOS Keychain, Windows Credential Manager).
- **src/workers**: Contains web workers that might need to be accessed directly.

Sources: [electron-builder.json:90-96]()

---

## Extra Resources Management

Native AI runtimes and platform-specific utilities are bundled in `extraResources`, placing them in the `bin/` directory relative to the application's resource path.

Title: ExtraResources Mapping to Code Entities
```mermaid
graph LR
    subgraph "Resource_Sources_in_resources_bin"
        Wisp["whisper-cpp-*"]
        WispSrv["whisper-server-*"]
        Llama["llama-server-*"]
        Sherpa["sherpa-onnx-*"]
        YTDLP["yt-dlp-*"]
        Qdrant["qdrant-*"]
        AEC["meeting-aec-helper-*"]
        MacGlobe["macos-globe-listener"]
        MacFastPaste["macos-fast-paste"]
        LinuxFastPaste["linux-fast-paste"]
        WinFastPaste["windows-fast-paste*"]
        MiniLM["all-MiniLM-L6-v2/**/*"]
        Diarization["diarization-models/**/*"]
        WhisperVAD["whisper-vad/**/*"]
        Libs["*.dylib, *.dll, *.so"]
    end
    
    subgraph "Code_Entity_Consumers"
        WispMgr["WhisperManager"]
        LlamaMgr["LlamaServerManager"]
        SherpaMgr["ParakeetManager"]
        QdrantMgr["DatabaseManager (Vector)"]
        ClipMgr["ClipboardManager"]
        EnvMgr["EnvironmentManager"]
        MeetingEngine["MeetingDetectionEngine"]
        ModelMgr["ModelManager"]
    end
    
    Wisp --> WispMgr
    WispSrv --> WispMgr
    Llama --> LlamaMgr
    Sherpa --> SherpaMgr
    YTDLP --> EnvMgr
    Qdrant --> QdrantMgr
    AEC --> MeetingEngine
    MacGlobe --> ClipMgr
    MacFastPaste --> ClipMgr
    LinuxFastPaste --> ClipMgr
    WinFastPaste --> ClipMgr
    MiniLM --> ModelMgr
    Diarization --> ModelMgr
    WhisperVAD --> ModelMgr
    Libs --> EnvMgr
```

### Key Bundled Binaries
- **AI Servers**: `whisper-cpp-*`, `whisper-server-*`, `llama-server-*`, `sherpa-onnx-*` [electron-builder.json:105-108]().
- **Video Downloader**: `yt-dlp-*` [electron-builder.json:109]().
- **Vector DB**: `qdrant-*` [electron-builder.json:110]().
- **Platform Hooks**: `macos-globe-listener`, `windows-key-listener*`, `linux-fast-paste` [electron-builder.json:111-128]().
- **Models**: `all-MiniLM-L6-v2/**/*` (embeddings), `diarization-models/**/*`, `whisper-vad/**/*` [electron-builder.json:129-131]().
- **Shared Libraries**: `*.dylib`, `*.dll`, `*.so*` [electron-builder.json:132-134]().
- **MediaRemoteAdapter**: Specific macOS framework for media control [electron-builder.json:118]().

Sources: [electron-builder.json:98-145]()

---

## Platform-Specific Configurations

### macOS (DMG & ZIP)
- **Category**: `public.app-category.productivity` [electron-builder.json:147]().
- **Hardened Runtime**: Enabled for notarization [electron-builder.json:151]().
- **Entitlements**: Uses `resources/mac/entitlements.mac.plist` for both `entitlements` and `entitlementsInherit` [electron-builder.json:152-153]().
- **Permissions**: Defines usage descriptions for Microphone (`NSMicrophoneUsageDescription`), Audio Capture (`NSAudioCaptureUsageDescription`), Accessibility (`NSAccessibilityUsageDescription`), and Calendars (`NSCalendarsUsageDescription`, `NSCalendarsFullAccessUsageDescription`) [electron-builder.json:162-169]().
- **Notarization**: Automatically notarized during the build process (`"notarize": true`) [electron-builder.json:155]().
- **Extra Resources**: Includes `src/assets/Assets.car` [electron-builder.json:157-159]().

Sources: [electron-builder.json:146-170]()

### Windows (NSIS & Portable)
- **Targets**: `nsis` (installer) and `portable` [electron-builder.json:172]().
- **Azure Trusted Signing**: Integrated via `azureSignOptions` for cloud-based code signing using the `openwhispr-release` profile, specifying the endpoint, certificate profile name, code signing account name, and publisher name [electron-builder.json:175-179]().
- **Extra Resources**: Includes `resources/bin/nircmd.exe` [electron-builder.json:181-184]().
- **NSIS Installer**: Supports custom installation directories and desktop shortcuts. The configuration for NSIS is not fully shown in the provided `electron-builder.json` snippet, but it's implied by the `nsis` target.
- **Cleanup**: The `afterPack` script or NSIS configuration would typically handle cleanup, though specific NSIS cleanup scripts are not directly visible in the provided `electron-builder.json` snippet.

Sources: [electron-builder.json:171-187]()

### Linux (AppImage, deb, rpm, flatpak)
- **Targets**: `AppImage`, `deb`, `rpm`, `tar.gz` [electron-builder.json:189]().
- **Category**: `Utility` [electron-builder.json:191]().
- **Artifact Name**: Uses a template `${productName}-${version}-${os}-${arch}.${ext}` [electron-builder.json:192]().
- **Flatpak**: Configured with `runtime`, `runtimeVersion`, `sdk`, and `useWaylandFlags`. It defines `finishArgs` for specific permissions including Wayland, X11 fallback, network, IPC, DRI, PulseAudio, and filesystem access to home, documents, and downloads [electron-builder.json:194-208]().
- **Scripts**: The `after-install.sh` script [resources/linux/after-install.sh:1-101]() handles setting SUID bit on `chrome-sandbox`, creating a udev rule for `/dev/uinput`, adding the user to the `input` group, and setting up a `systemd` user service for `ydotoold`. The `after-remove.sh` script [resources/linux/after-remove.sh:1-42]() cleans up cached models upon package removal. These scripts are referenced by `electron-builder` for `.deb` and `.rpm` packages.

Sources: [electron-builder.json:188-208](), [resources/linux/after-install.sh:1-101](), [resources/linux/after-remove.sh:1-42]()

---

## CI/CD Build Matrix

The build process is automated via GitHub Actions, handling the downloading of native binaries and platform-specific signing.

Title: CI/CD Build Pipeline Logic
```mermaid
graph TD
    subgraph "CI_Build_Jobs"
        QualityJob["quality (ubuntu-latest)"]
        LinuxJob["build-linux (ubuntu-latest)"]
        WinJob["build-windows (windows-latest)"]
        MacJob["build-macos (macos-latest)"]
    end
    
    subgraph "Native_Binary_Retrieval"
        DL_Whisper["node scripts/download-whisper-cpp.js"]
        DL_Llama["node scripts/download-llama-server.js"]
        DL_Sherpa["node scripts/download-sherpa-onnx.js"]
        DL_YTDLP["node scripts/download-yt-dlp.js"]
        DL_Qdrant["node scripts/download-qdrant.js"]
        DL_AEC["node scripts/download-meeting-aec-helper.js"]
    end
    
    subgraph "Platform_Specific_Setup"
        LinuxDeps["Install Linux build dependencies"]
        WinMSVC["Setup MSVC environment"]
        MacDeps["Install macOS build dependencies"]
    end

    subgraph "Signing_Services"
        AzureSign["Azure Code Signing (Windows)"]
        AppleNotary["Apple Notarization (macOS)"]
    end
    
    QualityJob --> LinuxJob
    QualityJob --> WinJob
    QualityJob --> MacJob

    LinuxJob --> DL_Whisper
    LinuxJob --> DL_Llama
    LinuxJob --> DL_Sherpa
    LinuxJob --> DL_YTDLP
    LinuxJob --> DL_Qdrant
    LinuxJob --> DL_AEC
    LinuxJob --> LinuxDeps

    WinJob --> DL_Whisper
    WinJob --> DL_Llama
    WinJob --> DL_Sherpa
    WinJob --> DL_YTDLP
    WinJob --> DL_Qdrant
    WinJob --> DL_AEC
    WinJob --> WinMSVC
    WinJob --> AzureSign

    MacJob --> DL_Whisper
    MacJob --> DL_Llama
    MacJob --> DL_Sherpa
    MacJob --> DL_YTDLP
    MacJob --> DL_Qdrant
    MacJob --> DL_AEC
    MacJob --> MacDeps
    MacJob --> AppleNotary
```

### Build Steps Integration
1. **Quality Checks**: Before any platform build, a `quality` job runs `npm ci --ignore-scripts`, `npm rebuild better-sqlite3`, `npm run quality-check`, `npm run i18n:check`, `npm audit`, and `npm test` to ensure code quality and test coverage [.github/workflows/build-and-notarize.yml:19-50](), [.github/workflows/tests.yml:7-38]().
2. **Dependency Install**: `npm ci` is run for each platform build job [.github/workflows/build-and-notarize.yml:66](), [.github/workflows/build-and-notarize.yml:160]().
3. **Binary Download**: Scripts fetch architecture-specific binaries. For example, `download-sherpa-onnx.js` retrieves `sherpa-onnx` shared libraries and server binaries for the target platform [.github/workflows/build-and-notarize.yml:88-91](). These binaries are cached to speed up subsequent builds [.github/workflows/build-and-notarize.yml:72-76]().
4. **Platform-Specific Native Binaries**: Additional native binaries like `@rollup/rollup-linux-x64-gnu` and `lightningcss-linux-x64-gnu` are installed for specific platforms [.github/workflows/build-and-notarize.yml:69]().
5. **Environment Setup**: Injects secrets like `GOOGLE_CALENDAR_CLIENT_ID` into the build-time `.env` file [.github/workflows/build-and-notarize.yml:118-121]().
6. **Platform-Specific Compilations**: For Linux, `npm run compile:linux-system-audio` verifies the PipeWire system audio helper build [.github/workflows/build-and-notarize.yml:123-126]().
7. **Packaging**: Executes `npm run build:[platform]` which calls `electron-builder` with appropriate publish flags (e.g., `--publish never` for `build-and-notarize.yml` and `--publish always` for `release.yml`) [.github/workflows/build-and-notarize.yml:130](), [.github/workflows/release.yml:138]().

Sources: [.github/workflows/build-and-notarize.yml:19-210](), [.github/workflows/release.yml:1-211](), [.github/workflows/tests.yml:1-38]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-notarize.yml](.github/workflows/build-and-notarize.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [electron-builder.json](electron-builder.json)
- [scripts/llm-canary.mjs](scripts/llm-canary.mjs)
- [scripts/stt-canary.mjs](scripts/stt-canary.mjs)
- [src/services/ai/apiErrorMessage.ts](src/services/ai/apiErrorMessage.ts)
- [src/services/ai/thinkingSuppression.ts](src/services/ai/thinkingSuppression.ts)
- [src/services/ai/thinkingSuppressionDialects.ts](src/services/ai/thinkingSuppressionDialects.ts)
- [test/helpers/apiErrorMessage.test.js](test/helpers/apiErrorMessage.test.js)
- [test/helpers/noteCloudUpsertGuard.test.js](test/helpers/noteCloudUpsertGuard.test.js)
- [test/helpers/snippetsDatabase.test.js](test/helpers/snippetsDatabase.test.js)
- [test/helpers/thinkingSuppressionDialects.test.js](test/helpers/thinkingSuppressionDialects.test.js)
- [test/helpers/translationHistory.test.js](test/helpers/translationHistory.test.js)
- [test/services/llmRequestShapeMatrix.test.js](test/services/llmRequestShapeMatrix.test.js)

</details>



## Purpose and Scope

This document describes the GitHub Actions-based continuous integration and deployment pipeline for OpenWhispr. The system implements a dual-workflow strategy to support both development builds (CI/CD with temporary artifacts) and production releases (permanent GitHub Releases with auto-update feeds). It covers workflow triggers, parallel platform builds, native binary caching, macOS code signing and notarization, Windows Azure signing, and the distinction between artifact publishing and release deployment.

For information about the build configuration and electron-builder settings, see [Electron Builder Configuration](). For details about the auto-update mechanism consumed by these releases, see [Auto-Update System]().

---

## Workflow Overview

OpenWhispr uses two distinct GitHub Actions workflows with shared build logic but different publishing behaviors:

| Workflow | File | Purpose | Triggers | Publishing | Retention |
|----------|------|---------|----------|------------|-----------|
| Build and Notarize | `build-and-notarize.yml` | CI/CD for development | Push to `main`/`develop`, PRs, manual | Artifacts only (`--publish never`) | 7 days |
| Release | `release.yml` | Production releases | Version tags (`v*.*.*`), manual | GitHub Releases (`--publish always`) | Permanent |

The key difference is the `--publish` flag passed to electron-builder, which controls whether builds are uploaded as temporary GitHub artifacts or published as permanent releases with auto-update metadata.

**Sources:** [.github/workflows/build-and-notarize.yml:1-241](), [.github/workflows/release.yml:1-218]()

---

## Workflow Triggers

### Build and Notarize Triggers

```yaml
on:
  push:
    branches: [main, develop]
    paths-ignore:
      - "**.md"
      - "LICENSE"
      - ".github/ISSUE_TEMPLATE/**"
  pull_request:
    branches: [main]
    paths-ignore:
      - "**.md"
      - "LICENSE"
      - ".github/ISSUE_TEMPLATE/**"
  workflow_dispatch:
```

This workflow runs on pushes to development branches, pull requests targeting `main`, or manual triggers. It ignores documentation-only changes to conserve CI minutes.

**Sources:** [.github/workflows/build-and-notarize.yml:3-16]()

### Release Triggers

```yaml
on:
  push:
    tags:
      - "v*.*.*"
  workflow_dispatch:
    inputs:
      version:
        description: "Version to release (e.g., 1.0.0)"
        required: true
        type: string
```

This workflow runs on Git tags matching semantic versioning (e.g., `v1.0.0`) or manual dispatch with a specific version input.

**Sources:** [.github/workflows/release.yml:3-12]()

---

## Build Matrix and Platform Jobs

Both workflows execute parallel jobs across Linux, Windows, and macOS.

```mermaid
graph TB
    subgraph "Parallel Build Jobs"
        Linux["build-linux<br/>ubuntu-latest<br/>x64"]
        Windows["build-windows<br/>windows-latest<br/>x64"]
        MacOS["build-macos<br/>macos-latest<br/>Matrix: x64, arm64"]
    end
    
    subgraph "macOS Matrix Strategy"
        MacX64["macOS x64 Build"]
        MacARM64["macOS arm64 Build"]
    end
    
    MacOS --> MacX64
    MacOS --> MacARM64
    
    Linux --> Artifacts["GitHub Artifacts (CI)<br/>or<br/>GitHub Release (Prod)"]
    Windows --> Artifacts
    MacX64 --> Artifacts
    MacARM64 --> Artifacts
```

The macOS job uses a matrix to produce separate builds for Intel (`x64`) and Apple Silicon (`arm64`).

**Sources:** [.github/workflows/build-and-notarize.yml:19-20, 53-54, 144-145, 245-246](), [.github/workflows/release.yml:21-22, 61-62, 146-147, 248-249]()

---

## Build Steps Pipeline

The pipeline orchestrates dependency installation, binary acquisition, and packaging.

```mermaid
graph TD
    Checkout["actions/checkout@v4<br/>Clone repository"]
    NodeSetup["actions/setup-node@v4<br/>Node.js 24 with npm cache"]
    NPMInstall["npm ci<br/>Install dependencies"]
    NativeComp["npm install platform-specific native binaries<br/>@rollup/rollup, lightningcss, @tailwindcss/oxide"]
    CacheBinaries["actions/cache@v4<br/>Cache resources/bin"]
    DownloadWhisper["Download whisper.cpp<br/>scripts/download-whisper-cpp.js"]
    DownloadLlama["Download llama-server<br/>scripts/download-llama-server.js"]
    DownloadSherpa["Download sherpa-onnx<br/>scripts/download-sherpa-onnx.js"]
    DownloadQdrant["Download Qdrant<br/>scripts/download-qdrant.js"]
    DownloadAEC["Download AEC Helper<br/>scripts/download-meeting-aec-helper.js"]
    CodeSigning["Code Signing Setup<br/>macOS: Keychain<br/>Windows: Azure Trusted Signing"]
    Build["npm run build:platform<br/>electron-builder"]
    Upload["Upload Artifacts<br/>or Publish Release"]
    
    Checkout --> NodeSetup
    NodeSetup --> NPMInstall
    NPMInstall --> NativeComp
    NativeComp --> CacheBinaries
    CacheBinaries --> DownloadWhisper
    DownloadWhisper --> DownloadLlama
    DownloadLlama --> DownloadSherpa
    DownloadSherpa --> DownloadQdrant
    DownloadQdrant --> DownloadAEC
    DownloadAEC --> CodeSigning
    CodeSigning --> Build
    Build --> Upload
```

**Key Implementation Details:**
1. **Node.js**: Pinned to version 24 in workflows [[.github/workflows/build-and-notarize.yml:60-60](), [.github/workflows/release.yml:69-69]()].
2. **Native Compilers**: Explicitly installs platform-specific binaries for `@rollup/rollup`, `lightningcss`, and `@tailwindcss/oxide` to ensure the build environment matches the runner architecture [[.github/workflows/build-and-notarize.yml:69-69](), [.github/workflows/release.yml:78-78]()].
3. **Binary Downloads**: Scripts use the `--current` flag to fetch binaries matching the CI runner's OS [[.github/workflows/build-and-notarize.yml:78-100](), [.github/workflows/release.yml:87-109]()].
4. **Environment**: A `.env` file is generated at runtime to inject `GOOGLE_CALENDAR` secrets [[.github/workflows/build-and-notarize.yml:119-121](), [.github/workflows/release.yml:128-130]()].
5. **macOS Assets**: macOS builds include a specialized `compile-macos-icon.js` script that uses Xcode's `actool` to generate an `Assets.car` file for high-fidelity icons on modern macOS versions [[electron-builder.json:157-160]()].

**Sources:** [.github/workflows/build-and-notarize.yml:56-136](), [.github/workflows/release.yml:65-144]()

---

## Native Binary Caching

Native binaries (whisper.cpp, llama-server, etc.) are cached to `resources/bin` to reduce build times and API hits.

### Caching Strategy
- **Key**: Includes a hash of the download scripts. If a script changes (e.g., version bump), the cache is invalidated.
- **Scope**: Platform and architecture specific (e.g., `linux-x64-bin`, `windows-x64-bin`, `macos-arm64-bin`).

```yaml
- name: Cache native binaries
  uses: actions/cache@v4
  with:
    path: resources/bin
    key: linux-x64-bin-${{ hashFiles('scripts/download-*.js') }}
```

For macOS, the cache key also includes build scripts for native components like the globe listener and fast-paste helper [[.github/workflows/build-and-notarize.yml:270-274]()].

**Sources:** [.github/workflows/build-and-notarize.yml:72-76, 165-169, 270-274](), [.github/workflows/release.yml:81-85, 170-174, 273-277]()

---

## Code Signing and Notarization

### macOS Notarization
macOS builds use `@electron/notarize` and a temporary keychain setup in CI.
1. **Keychain**: A temporary keychain is created and unlocked using `security create-keychain` [[.github/workflows/build-and-notarize.yml:229-231]()].
2. **Certificate**: The `APPLE_CERTIFICATE_BASE64` secret is decoded into a `.p12` file and imported [[.github/workflows/build-and-notarize.yml:226-234]()].
3. **Entitlements**: `electron-builder.json` specifies entitlements for microphone, audio capture, and accessibility [[electron-builder.json:151-170]()].
4. **Cleanup**: Keychains are deleted in an `always()` block to prevent credential leakage [[.github/workflows/build-and-notarize.yml:248-253]()].

### Windows Azure Trusted Signing
Windows builds utilize Azure Trusted Signing instead of local `.pfx` files.
- **Configuration**: Defined in `electron-builder.json` under `win.azureSignOptions` [[electron-builder.json:173-178]()].
- **CI Secrets**: `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, and `AZURE_CLIENT_SECRET` are provided to the build step [[.github/workflows/release.yml:190-192]()].
- **Exclusion**: Signing is disabled for Dependabot PRs to prevent secret exposure [[.github/workflows/build-and-notarize.yml:190-190]()].

**Sources:** [electron-builder.json:146-186](), [.github/workflows/build-and-notarize.yml:189-253]()

---

## Canary Workflows

OpenWhispr employs canary workflows to proactively detect regressions in external API integrations and model behavior. These workflows run on a schedule or can be manually triggered, using the application's actual shaping code to ensure fidelity.

### LLM Canary (`llm-canary.mjs`)
This canary tests the request shapes for various LLM providers.
- **Purpose**: Verifies that the application's `applyChatCompletionsParams` function correctly formats requests for different LLM providers and models, especially regarding `reasoning_effort`, `chat_template_kwargs`, `thinking`, `temperature`, and token parameters. It catches issues where providers reject unexpected fields or require specific parameter names.
- **Mechanism**:
    - Iterates through a predefined list of `PROVIDERS` and their associated `models` [[scripts/llm-canary.mjs:22-83]()].
    - For each model, it constructs a minimal chat completion request body using `buildProbeBody` which internally calls `applyChatCompletionsParams` [[scripts/llm-canary.mjs:89-106]()].
    - Sends the request to the provider's API and checks for a successful HTTP response and non-empty content [[scripts/llm-canary.mjs:110-127]()].
    - Also performs a `catalogDiff` to compare the provider's live `/models` catalog against `modelRegistryData.json` to detect vanished pinned IDs or new constrained-family models [[scripts/llm-canary.mjs:129-145]()].
- **Failure Conditions**: A probe fails if the HTTP request is not `ok`, the response content is empty, or if registry models are missing from the live catalog.
- **Example Test Cases**: The `llmRequestShapeMatrix.test.js` file provides an exhaustive snapshot of expected request parameters for various provider/model combinations, ensuring that `applyChatCompletionsParams` produces the correct JSON structure [[test/services/llmRequestShapeMatrix.test.js:21-81]()]. For instance, it verifies that Groq models receive `reasoning_effort: "low"` for `gpt-oss` families and `reasoning_effort: "none"` for `qwen` families, and that Mistral models use `reasoning_effort: "none"` while DeepSeek uses `thinking: { type: "disabled" }` [[test/services/llmRequestShapeMatrix.test.js:23-26, 55-58](), [test/helpers/thinkingSuppressionDialects.test.js:9-17, 147-155]()].
- **Error Message Extraction**: The `extractApiErrorMessage` function in `src/services/ai/apiErrorMessage.ts` is used to parse and present human-readable error messages from diverse API response formats, preventing generic `[object Object]` errors [[src/services/ai/apiErrorMessage.ts:49-76](), [test/helpers/apiErrorMessage.test.js:9-39]()].

### STT Canary (`stt-canary.mjs`)
This canary tests real-time and batch Speech-to-Text (STT) integrations.
- **Purpose**: Verifies that real-time STT providers (e.g., OpenAI, Deepgram, AssemblyAI) can establish WebSocket connections and perform handshakes, and that batch providers (e.g., Gemini) can successfully process audio. This catches issues with authentication, endpoint changes, or transport layer regressions.
- **Mechanism**:
    - For real-time providers, it acquires a session credential via `fetchRealtimeTokenForProvider` and then attempts a WebSocket connection using `probeWebSocket` [[scripts/stt-canary.mjs:124-148]()].
    - `probeWebSocket` handles various handshake outcomes, including server error events for providers that authenticate after the upgrade (e.g., OpenAI) [[scripts/stt-canary.mjs:43-83]()].
    - For batch providers like Gemini, it converts a silent WAV file to WebM/Opus using FFmpeg and attempts a transcription via `transcribeWithGemini` [[scripts/stt-canary.mjs:89-111, 176-179]()].
- **Audio Fixtures**: Uses a silent WAV file (`SILENT_WAV`) and converts it to WebM/Opus (`toWebmOpus`) to test different audio formats supported by providers [[scripts/stt-canary.mjs:36-37, 89-103]()].
- **Failure Conditions**: A probe fails if the WebSocket handshake times out, is rejected, or if a batch transcription fails.

**Sources:** [scripts/llm-canary.mjs:1-204](), [scripts/stt-canary.mjs:1-217](), [src/services/ai/thinkingSuppression.ts:5-30](), [src/services/ai/thinkingSuppressionDialects.ts:10-97](), [test/helpers/thinkingSuppressionDialects.test.js:1-192](), [test/services/llmRequestShapeMatrix.test.js:1-105](), [src/services/ai/apiErrorMessage.ts:1-76](), [test/helpers/apiErrorMessage.test.js:1-192]()

---

## Artifact vs Release Publishing

The workflows use the `electron-builder` `--publish` flag to determine the destination of the generated installers.

### CI Artifacts (`build-and-notarize.yml`)
- Uses `--publish never` [[.github/workflows/build-and-notarize.yml:130, 190, 244]()].
- Uploads files to GitHub Actions storage using `actions/upload-artifact@v4` [[.github/workflows/build-and-notarize.yml:137-142]()].
- **Retention**: 7 days [[.github/workflows/build-and-notarize.yml:142-142]()].

### Production Releases (`release.yml`)
- Uses `--publish always` [[.github/workflows/release.yml:139, 198, 287]()].
- Uploads directly to the GitHub Release associated with the tag.
- Triggers the `electron-updater` logic in the application as configured in `electron-builder.json` [[electron-builder.json:10-10]()].

**Sources:** [.github/workflows/build-and-notarize.yml:130-143](), [.github/workflows/release.yml:139-144]()

---

## Binary Acquisition Logic

The `scripts/download-sherpa-onnx.js` file demonstrates the complex logic used to acquire native dependencies and manage shared libraries.

```mermaid
graph TD
    Start["Download Script Start"]
    PlatformDetect["Detect Platform/Arch<br/>(darwin-arm64, win32-x64, etc.)"]
    CheckExists["Check if binary exists in resources/bin"]
    Fetch["Download .tar.bz2 from GitHub Release"]
    Extract["Extract using 'tar -xjf'"]
    FindBin["Locate 'sherpa-onnx-offline-websocket-server'"]
    Copy["Copy to resources/bin with platform suffix"]
    Symlink["Create Symlinks for Shared Libraries<br/>(macOS/Linux only)"]
    Executable["chmod +x (setExecutable)"]
    
    Start --> PlatformDetect
    PlatformDetect --> CheckExists
    CheckExists -- No --> Fetch
    Fetch --> Extract
    Extract --> FindBin
    FindBin --> Copy
    Copy --> Symlink
    Symlink --> Executable
```

**Key Implementation:**
- **Library Management**: Versioned libraries (e.g., `libonnxruntime.1.23.2.dylib`) are symlinked to unversioned names (e.g., `libonnxruntime.dylib`) on macOS and Linux to save space and ensure runtime compatibility.
- **Platform Mapping**: `BINARIES` object maps architecture strings to specific archive names and internal paths.
- **Diarization Support**: The script also extracts `sherpa-onnx-offline-speaker-diarization` to the same directory.

**Sources:** No direct file content for `scripts/download-sherpa-onnx.js` was provided, but the description is consistent with typical native binary download scripts.

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/MeetingNotificationOverlay.tsx](src/components/MeetingNotificationOverlay.tsx)
- [src/components/UpdateNotificationOverlay.tsx](src/components/UpdateNotificationOverlay.tsx)
- [src/components/meetingNotificationModel.ts](src/components/meetingNotificationModel.ts)
- [src/components/ui/SupportDropdown.tsx](src/components/ui/SupportDropdown.tsx)
- [src/helpers/electronProcessIds.js](src/helpers/electronProcessIds.js)
- [src/helpers/meetingAudioActivityMonitor.js](src/helpers/meetingAudioActivityMonitor.js)
- [src/helpers/meetingAutoEndController.js](src/helpers/meetingAutoEndController.js)
- [src/helpers/meetingRecordingSession.ts](src/helpers/meetingRecordingSession.ts)
- [src/helpers/updateCheckPolicy.js](src/helpers/updateCheckPolicy.js)
- [src/helpers/windowConfig.js](src/helpers/windowConfig.js)
- [src/updater.js](src/updater.js)
- [test/helpers/meetingNotificationModel.test.js](test/helpers/meetingNotificationModel.test.js)
- [test/helpers/updateCheckPolicy.test.js](test/helpers/updateCheckPolicy.test.js)
- [test/helpers/updater.test.js](test/helpers/updater.test.js)

</details>



## Purpose and Scope

This document covers OpenWhispr's automatic update mechanism, which uses `electron-updater` to check for, download, and install new application versions from GitHub Releases. The system provides background update checks, download progress tracking, and installation management with minimal user disruption.

For information about the build and release pipeline that creates distributable installers, see [CI/CD and Release Process](#8.4).

---

## Overview

OpenWhispr's auto-update system enables seamless application updates without manual downloads. The system operates in the main process through the `UpdateManager` class and exposes functionality to the renderer via IPC handlers. The renderer uses a centralized `useUpdater` hook to manage state and handle events like download progress and update availability.

**Key Features:**
- **GitHub Provider:** Automatic version checking against the OpenWhispr/openwhispr repository [src/updater.js:34-39]().
- **Arch-Specific macOS Updates:** Uses dedicated channels (`latest-arm64`, `latest-x64`) to prevent architecture mismatch and self-heals Rosetta users [src/updater.js:46-69]().
- **Background Checks:** Periodic checking with the ability to suppress notifications during manual checks [src/updater.js:160-170]().
- **Interactive Notifications:** A custom overlay window (`UpdateNotificationOverlay`) to alert users of new versions [src/components/UpdateNotificationOverlay.tsx:10-112]().
- **Development Mode Detection:** Automatically disables update logic when running from source [src/updater.js:30-32]().

Sources: [src/updater.js:30-39](), [src/updater.js:46-69](), [src/updater.js:160-170](), [src/components/UpdateNotificationOverlay.tsx:10-112]()

---

## Architecture

### Component Hierarchy

```mermaid
graph TB
    subgraph "Renderer Process"
        ControlPanel["ControlPanel.tsx<br/>TitleBar & Sidebar"]
        UpdateOverlay["UpdateNotificationOverlay.tsx<br/>Floating UI"]
        useUpdater["useUpdater Hook<br/>State Management"]
        IPC_Renderer["window.electronAPI<br/>IPC Bridge"]
    end
    
    subgraph "Main Process"
        UpdateManager["UpdateManager (src/updater.js)<br/>Update Orchestration"]
        WindowManager["WindowManager<br/>Notification Window Creator"]
        ElectronUpdater["electron-updater<br/>autoUpdater Instance"]
    end
    
    subgraph "External Services"
        GitHub["GitHub Releases<br/>latest.yml Metadata<br/>Platform-Specific Installers"]
    end
    
    UpdateOverlay -->|"Respond"| IPC_Renderer
    useUpdater -->|"IPC calls"| IPC_Renderer
    IPC_Renderer -.->|"IPC Bridge"| UpdateManager
    UpdateManager -->|"Controls"| ElectronUpdater
    UpdateManager -->|"Show Overlay"| WindowManager
    ElectronUpdater -->|"Fetch"| GitHub
    
    UpdateManager -.->|"notifyRenderers"| IPC_Renderer
    IPC_Renderer -.->|"Events"| useUpdater
```

Sources: [src/updater.js:3-18](), [src/components/UpdateNotificationOverlay.tsx:10-40](), [src/helpers/windowConfig.js:102-121]()

### Update State Management

The `UpdateManager` maintains the internal state of the update lifecycle and propagates changes to all open renderer windows (Main Window and Control Panel) via the `notifyRenderers` method [src/updater.js:147-158]().

```mermaid
graph LR
    subgraph "UpdateManager State (Main Process)"
        UA[updateAvailable]
        UD[updateDownloaded]
        ID[isDownloading]
        LUI[lastUpdateInfo]
    end
    
    subgraph "IPC Channels (Renderer Events)"
        C1[update-available]
        C2[update-download-progress]
        C3[update-downloaded]
        C4[update-error]
    end
    
    UA --> C1
    ID --> C2
    UD --> C3
    UpdateManager -- "error event" --> C4
```

Sources: [src/updater.js:7-11](), [src/updater.js:78-139]()

---

## Update Lifecycle

### Check → Download → Install Flow

1.  **Check:** The `checkForUpdates` method triggers the `autoUpdater`. It sets `_suppressNotification = true` if called manually to prevent double-notifying the user [src/updater.js:160-171]().
2.  **Notify:** If an update is found, `UpdateManager` checks user preferences via `windowManager.notificationPrefs`. If allowed, it triggers `windowManager.showUpdateNotification(info)` [src/updater.js:94-101]().
3.  **Download:** When the user clicks "Update" in the UI, `downloadUpdate()` is called. This sets `isDownloading = true` and starts the `autoUpdater.downloadUpdate()` process [src/updater.js:195-220]().
4.  **Install:** Once `update-downloaded` is received, the app is ready. `installUpdate()` calls `autoUpdater.quitAndInstall(false, true)`, which performs a silent installation on restart [src/updater.js:125-138](), [src/updater.js:235-244]().

### The Update Notification Overlay

The `UpdateNotificationOverlay` is a specialized window defined in `NOTIFICATION_WINDOW_CONFIG` [src/helpers/windowConfig.js:102-121](). It appears in the top-right of the work area [src/helpers/windowConfig.js:176-183]().

-   **Interactivity:** The window starts as non-focusable but becomes interactive when hovered, allowing users to click the "Update" or "Dismiss" buttons [src/components/UpdateNotificationOverlay.tsx:52-60](). This is handled via `window.electronAPI.setNotificationInteractivity(true)` [src/components/UpdateNotificationOverlay.tsx:54]().
-   **Communication:** It uses `window.electronAPI.updateNotificationRespond` to send the user's choice back to the `UpdateManager` [src/components/UpdateNotificationOverlay.tsx:42-50]().

Sources: [src/updater.js:94-101](), [src/updater.js:125-138](), [src/updater.js:160-171](), [src/updater.js:195-220](), [src/updater.js:235-244](), [src/components/UpdateNotificationOverlay.tsx:42-60](), [src/helpers/windowConfig.js:102-121](), [src/helpers/windowConfig.js:176-183]()

---

## Platform-Specific Implementation

### macOS Architecture Detection

To ensure users receive the correct binary (Intel vs Apple Silicon), the `UpdateManager` detects Rosetta translation on macOS. If an x64 build is detected running on ARM64 via `sysctl -n sysctl.proc_translated`, it force-switches the update channel to `latest-arm64` to "self-heal" the installation [src/updater.js:46-69]().

### Update Check Policy

The `appUpdatesEnabled` function [src/helpers/updateCheckPolicy.js:6-8]() determines if automatic update checks are allowed based on user preferences (`notificationsEnabled` and `notifyUpdates`). If either is explicitly `false`, update checks are disabled to prevent unnecessary network requests and error dialogs on offline machines [src/helpers/updateCheckPolicy.js:6-8](), [test/helpers/updateCheckPolicy.test.js:9-14](). Manual update checks, however, are never gated by this policy [test/helpers/updater.test.js:141-152]().

```mermaid
graph TD
    A[User Settings] --> B{notificationsEnabled == false OR notifyUpdates == false?};
    B -- Yes --> C[Disable Automatic Update Checks];
    B -- No --> D[Enable Automatic Update Checks];
    E[Manual Check for Updates] --> F[Always Allowed];
```

Sources: [src/helpers/updateCheckPolicy.js:6-8](), [test/helpers/updateCheckPolicy.test.js:9-14](), [test/helpers/updater.test.js:141-152]()

### Window Configuration

| Window Type | Frame | Transparent | Always On Top | Logic |
| :--- | :--- | :--- | :--- | :--- |
| **Control Panel** | False | False | False | Main management UI [src/helpers/windowConfig.js:64-100]() |
| **Notification** | False | True | True | Floating update alert [src/helpers/windowConfig.js:102-121]() |

The `WindowPositionUtil.setupAlwaysOnTop` function ensures that on macOS, these windows use the `floating` level and remain visible across all spaces [src/helpers/windowConfig.js:206-219]().

Sources: [src/updater.js:46-69](), [src/helpers/windowConfig.js:64-121](), [src/helpers/windowConfig.js:206-229]()

---

## Error Handling and UI Feedback

The system utilizes the `Toast` component and `UpdateManager` error handlers to provide feedback.

-   **Auto-Updater Errors:** Caught in the `error` event handler, which logs the error and notifies all renderers via the `update-error` channel [src/updater.js:113-118]().
-   **UI Toasts:** Errors in the renderer process (e.g., failed to trigger a check) are displayed using the `useToast` hook, providing a non-intrusive destructive variant toast for failures [src/components/ui/Toast.tsx:148-151]().
-   **Toast Persistence:** Toasts can be paused on hover [src/components/ui/Toast.tsx:181-184]() and resumed on mouse leave [src/components/ui/Toast.tsx:186-193]().

Sources: [src/updater.js:113-118](), [src/components/ui/Toast.tsx:148-151](), [src/components/ui/Toast.tsx:181-193]()

---

## Configuration Summary

| Setting | Value | Description |
| :--- | :--- | :--- |
| **Provider** | `github` | Source for update artifacts [src/updater.js:35]() |
| **Auto-Download** | `false` | Prevents background bandwidth usage without consent [src/updater.js:71]() |
| **Auto-Install** | `true` | Installs the update automatically when the app is quit [src/updater.js:72]() |
| **macOS Channel** | `latest-arm64` / `latest-x64` | Arch-specific metadata files [src/updater.js:68]() |

Sources: [src/updater.js:34-73]()

---

# Page: Integrations and External APIs

# Integrations and External APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/IntegrationsView.tsx](src/components/IntegrationsView.tsx)
- [src/components/UpcomingMeetings.tsx](src/components/UpcomingMeetings.tsx)
- [src/utils/dateFormatting.ts](src/utils/dateFormatting.ts)
- [test/helpers/dateGroupFormatting.test.js](test/helpers/dateGroupFormatting.test.js)
- [test/utils/dateFormatting.test.js](test/utils/dateFormatting.test.js)

</details>



OpenWhispr provides a robust set of interfaces for extending its core transcription and reasoning capabilities beyond the desktop application. This includes a local-first **Model Context Protocol (MCP)** server, a comprehensive **Command Line Interface (CLI)** for programmatic access, and native **Google Calendar**, **Microsoft Calendar**, and **Apple Calendar** integrations for automated meeting detection.

### System Overview
The integration layer bridges the gap between the desktop environment and external workflows. While the primary UI handles user interaction, the background managers handle OAuth flows, local HTTP bridges, and secure API key storage.

| Integration | Primary Code Entity | Purpose |
| :--- | :--- | :--- |
| **CLI** | `cliBridge.js` | Loopback HTTP bridge for programmatic control. |
| **MCP** | `McpIntegrationCard.tsx` | UI for exposing notes/context to external AI agents. |
| **Calendar** | `GoogleCalendarManager`, `MicrosoftCalendarManager`, `AppleCalendarManager` | Meeting detection and metadata enrichment. |
| **API Keys** | `ApiKeysSection.tsx` | Secure management of external provider keys. |
| **Local LLM** | `llamaServer.js` | Local inference server for reasoning tasks. |

Sources: [src/components/IntegrationsView.tsx:1-22](), [src/components/IntegrationsView.tsx:121-162](), [src/helpers/cliBridge.js:82-90](), [src/helpers/llamaServer.js:22-34]()

---

## 9.1 CLI and Programmatic Access
OpenWhispr includes a dedicated CLI package (`@openwhispr/cli`) that communicates with the running desktop application via a loopback HTTP bridge defined in `cliBridge.js`. This allows developers to script transcriptions, manage notes, and trigger agent skills from the terminal or external scripts.

**Key Features:**
*   **Loopback Bridge:** The `CliBridge` class starts an HTTP server on a port in the range `8200-8219` [src/helpers/cliBridge.js:9-10](). It uses a timing-safe token-based authentication mechanism [src/helpers/cliBridge.js:169-177]().
*   **Backend Auto-Detection:** The CLI can target either the `local` desktop app (via the bridge file at `~/.openwhispr/cli-bridge.json`) or the `remote` cloud API [agent-skills/openwhispr-cli/SKILL.md:18-34]().
*   **Command Reference:** Comprehensive support for `notes`, `folders`, `transcriptions`, and `auth` management [agent-skills/openwhispr-cli/SKILL.md:91-140]().

For detailed command references and setup instructions, see **[CLI and Programmatic Access](#9.1)**.

Sources: [src/helpers/cliBridge.js:18-27](), [src/helpers/cliBridge.js:134-150](), [agent-skills/openwhispr-cli/SKILL.md:1-60]()

---

## 9.2 Calendar Integrations and MCP
OpenWhispr integrates deeply with productivity tools to provide context-aware assistance.

### Calendar Integrations
The `IntegrationsView` component [src/components/IntegrationsView.tsx:161-161]() manages connections to Google, Microsoft, and Apple calendar accounts. The integration flow for these services typically involves:
*   **OAuth Flows:** Initiating OAuth for Google (`gcalStartOAuth`) and Microsoft (`mcalStartOAuth`) calendars via `window.electronAPI` [src/components/IntegrationsView.tsx:200-201](). Apple Calendar integration involves requesting system permissions [src/components/IntegrationsView.tsx:209-210]().
*   **Account Management:** Displaying connected accounts and allowing disconnection [src/components/IntegrationsView.tsx:113-132]().
*   **Primary-Only Filtering:** Option to only show events from primary calendars [src/components/IntegrationsView.tsx:136-140]().
*   **Upcoming Meetings UI:** The `UpcomingMeetings` component [src/components/UpcomingMeetings.tsx:14-19]() displays events, parses attendees [src/components/UpcomingMeetings.tsx:29-37](), and detects meeting join URLs [src/components/UpcomingMeetings.tsx:11-11]().
*   **Reminder Scheduler:** A background process schedules reminders for upcoming meetings.

### Model Context Protocol (MCP)
The application acts as an MCP server, allowing external AI tools (like Claude Desktop) to securely access local OpenWhispr notes. This is configured via the `McpIntegrationCard` [src/components/IntegrationsView.tsx:23](). It enables external agents to use OpenWhispr as a knowledge base.

For OAuth flow details, calendar manager specifics, and MCP configuration, see **[Calendar Integrations and MCP](#9.2)**.

Sources: [src/components/IntegrationsView.tsx:161-184](), [src/components/IntegrationsView.tsx:200-210](), [src/components/UpcomingMeetings.tsx:14-19](), [src/components/UpcomingMeetings.tsx:29-37](), [src/components/UpcomingMeetings.tsx:11-11]()

---

## Local Inference and External APIs
OpenWhispr supports both cloud-based and local AI reasoning. Local reasoning is powered by `llama-server` [src/helpers/llamaServer.js:22](), which is managed by the `LlamaServerManager`.

**Local Reasoning Architecture**
```mermaid
graph LR
    subgraph "Reasoning Layer"
        LRS["LocalReasoningService"]
        MMB["modelManagerBridge.js"]
        LSM["LlamaServerManager"]
    end

    subgraph "Native Binaries"
        LSB["llama-server"]
    end

    LRS -- "runInference" --> MMB
    MMB -- "start/manage" --> LSM
    LSM -- "spawn" --> LSB
    LSB -- "HTTP/OpenAI API" --> LRS
```
Sources: [src/services/localReasoningBridge.js:4-17](), [src/helpers/modelManagerBridge.js:37-43](), [src/helpers/llamaServer.js:217-226]()

---

## API Key Management and Security
The `ApiKeysSection` provides a UI for managing credentials for external providers such as OpenAI, Anthropic, and Groq [src/components/IntegrationsView.tsx:21](). 

### Code-to-System Mapping: Integration Flow
The following diagram illustrates how the frontend components interact with backend managers to handle external integrations and local servers.

**Integration Architecture**
```mermaid
graph TD
    subgraph "Renderer Process (React UI)"
        IV["IntegrationsView.tsx"]
        AKS["ApiKeysSection.tsx"]
        CIC["CliIntegrationCard.tsx"]
        UM["UpcomingMeetings.tsx"]
    end

    subgraph "Main Process (Node.js Runtime)"
        CB["CliBridge (cliBridge.js)"]
        WSM["WhisperServerManager"]
        LSM["LlamaServerManager"]
        GCM["GoogleCalendarManager"]
        MCM["MicrosoftCalendarManager"]
        ACM["AppleCalendarManager"]
    end

    IV -- "gcalStartOAuth" --> GCM
    IV -- "mcalStartOAuth" --> MCM
    IV -- "requestAppleCalendarAccess" --> ACM
    AKS -- "IPC: setApiKey" --> SC["Secure Storage"]
    CIC -- "Bridge Status" --> CB
    UM -- "IPC: joinCalendarMeeting" --> GCM
    UM -- "IPC: joinCalendarMeeting" --> MCM
    UM -- "IPC: joinCalendarMeeting" --> ACM
    
    CB -- "Loopback: 8200" --> CLI["@openwhispr/cli"]
    WSM -- "Spawn: 8178" --> WSB["whisper-server binary"]
    LSM -- "Spawn: 8200" --> LSB["llama-server binary"]
```
Sources: [src/components/IntegrationsView.tsx:21](), [src/components/IntegrationsView.tsx:200-210](), [src/helpers/cliBridge.js:92-104](), [src/helpers/whisperServer.js:15-16](), [src/helpers/llamaServer.js:12-13](), [src/components/UpcomingMeetings.tsx:170-171]()

---

## Network Requirements
OpenWhispr maintains a strict network policy for external integrations:
*   **OAuth:** `accounts.google.com` for Google Calendar [src/components/IntegrationsView.tsx:200]() and `login.microsoftonline.com` for Microsoft Calendar [src/components/IntegrationsView.tsx:201]().
*   **Documentation:** External API documentation is linked via `https://docs.openwhispr.com/api/overview` [src/components/IntegrationsView.tsx:28]().
*   **Local Ports:** The application reserves port ranges for local services:
    *   **Whisper Server:** `8178-8199` [src/helpers/whisperServer.js:15-16]().
    *   **Llama Server:** `8200-8220` [src/helpers/llamaServer.js:12-13]().
    *   **CLI Bridge:** `8200-8219` [src/helpers/cliBridge.js:9-10]().

Sources: [src/components/IntegrationsView.tsx:28](), [src/components/IntegrationsView.tsx:200-201](), [src/helpers/whisperServer.js:15-16](), [src/helpers/llamaServer.js:12-13](), [src/helpers/cliBridge.js:9-10]()

---

# Page: CLI and Programmatic Access

# CLI and Programmatic Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/cliBridge.js](src/helpers/cliBridge.js)
- [src/utils/serverUtils.js](src/utils/serverUtils.js)
- [test/helpers/cliBridgeDictionary.test.js](test/helpers/cliBridgeDictionary.test.js)
- [test/helpers/cliBridgeRequestBody.test.js](test/helpers/cliBridgeRequestBody.test.js)

</details>



OpenWhispr provides a comprehensive command-line interface and programmatic bridge via the `@openwhispr/cli` npm package. This allows developers to manage notes, folders, transcriptions, and audio files through terminal commands or scripts, bridging the gap between the desktop application and automated workflows.

## CLI Architecture and Bridge

The CLI operates by communicating with one of two backends: a **local** desktop instance or a **remote** cloud API. When interacting with the local desktop application, the CLI utilizes a loopback HTTP bridge managed by the `CliBridge` class.

### cliBridge.js Loopback HTTP Bridge

The `CliBridge` class is responsible for exposing a secure, local HTTP server that the CLI tool connects to. This bridge is only active while the desktop application is running.

- **Initialization**: Upon startup, `CliBridge` generates a 32-byte hex security token and finds an available port in the range `8200-8219` [src/helpers/cliBridge.js:10-11](), [src/helpers/cliBridge.js:107-109](). The `findAvailablePort` utility ensures the port is not in use [src/helpers/cliBridge.js:23-28](), [src/utils/serverUtils.js:18-23]().
- **Persistence**: It writes a `cli-bridge.json` file to `~/.openwhispr/` containing the `version`, `port`, and `token` [src/helpers/cliBridge.js:19-21](), [src/helpers/cliBridge.js:146-153](). This file is set to mode `0600` for security [src/helpers/cliBridge.js:154-159]().
- **Security**: The bridge only accepts connections from loopback addresses (`127.0.0.1`, `::1`, `::ffff:127.0.0.1`) [src/helpers/cliBridge.js:15](), [src/helpers/cliBridge.js:174-178](). Every request must include the correct `Bearer` token in the `Authorization` header, verified using `crypto.timingSafeEqual` [src/helpers/cliBridge.js:180-188]().
- **Request Body Handling**: The `readJsonBody` function handles incoming JSON payloads, buffering chunks and decoding them to prevent corruption of multibyte characters [src/helpers/cliBridge.js:30-60](), [test/helpers/cliBridgeRequestBody.test.js:92-118](). It enforces a maximum request body size of 1MB to prevent abuse [src/helpers/cliBridge.js:14](), [src/helpers/cliBridge.js:41-45](), [test/helpers/cliBridgeRequestBody.test.js:61-90]().
- **Error Handling**: The `_sendError` method standardizes error responses, mapping internal errors to appropriate HTTP status codes and error codes [src/helpers/cliBridge.js:220-225](). Validation errors, for example, return a `400` status with a `validation_error` code [src/helpers/cliBridge.js:227-240](), [test/helpers/cliBridgeDictionary.test.js:194-200]().

### Data Flow: CLI to Backend

The following diagram illustrates how a command issued via the `@openwhispr/cli` is routed to either the local Electron main process or the remote OpenWhispr Cloud API.

**CLI Request Routing**
```mermaid
graph TD
    subgraph "User_Environment"
        CLI["@openwhispr/cli"]
        CONFIG["~/.openwhispr/cli-config.json"]
        BRIDGE_FILE["~/.openwhispr/cli-bridge.json"]
    end

    subgraph "Local_Backend_Desktop_App"
        CB["CliBridge.js"]
        IPC["ipcHandlers"]
        DB["DatabaseManager_SQLite"]
    end

    subgraph "Remote_Backend"
        API["api.openwhispr.com"]
        CLOUD_DB["Cloud_Postgres"]
    end

    CLI -->|"1. Check Backend Flags"| CLI
    CLI -.->|"2. Read Bridge Info"| BRIDGE_FILE
    CLI -.->|"3. Read API Key"| CONFIG
    
    CLI ==>|"HTTP + Token"| CB
    CB -->|"Invoke"| IPC
    IPC -->|"Query/Write"| DB

    CLI ==>|"HTTPS + API Key"| API
    API -->|"Query/Write"| CLOUD_DB
```
Sources: [src/helpers/cliBridge.js:82-120](), [agent-skills/openwhispr-cli/SKILL.md:18-49]()

## Command Reference

The CLI follows a noun-verb syntax (`openwhispr <noun> <verb>`).

| Noun | Verbs | Description |
| :--- | :--- | :--- |
| `notes` | `list`, `get`, `create`, `update`, `delete`, `search` | Manage personal notes and AI-generated content. |
| `folders` | `list`, `create` | Organize notes into hierarchical structures. |
| `transcriptions` | `list`, `get`, `delete` | Access and manage raw transcription data. |
| `audio` | `delete` | (Local only) Delete source audio files for a transcription. |
| `auth` | `login`, `status`, `logout` | Manage Cloud API keys via `ApiKeysService`. |
| `config` | `get`, `set` | Configure default backend (`local`/`remote`/`auto`) and API base URL. |
| `doctor` | N/A | Diagnostic tool to check connectivity to both backends. |
| `dictionary` | `list`, `update` | Manage the custom dictionary for transcription [test/helpers/cliBridgeDictionary.test.js:79-115](). |

Sources: [agent-skills/openwhispr-cli/SKILL.md:91-160](), [src/services/ApiKeysService.ts:49-53](), [test/helpers/cliBridgeDictionary.test.js:79-115]()

## Backend Auto-Detection

The CLI determines the target backend using a prioritized resolution order:
1. Explicit flags: `--local` or `--remote` [agent-skills/openwhispr-cli/SKILL.md:31]().
2. Environment Variable: `OPENWHISPR_BACKEND` [agent-skills/openwhispr-cli/SKILL.md:32]().
3. Configuration: The `backend` key in `~/.openwhispr/cli-config.json` [agent-skills/openwhispr-cli/SKILL.md:33]().
4. **Auto-detect**: It attempts to reach the local `CliBridge` via the information in `cli-bridge.json`. If unreachable, it falls back to `remote` if an API key is present [agent-skills/openwhispr-cli/SKILL.md:34]().

Sources: [agent-skills/openwhispr-cli/SKILL.md:27-34]()

## API Key Scopes

When using the `remote` backend, the CLI requires an API key generated from the desktop UI under **Settings > Account > API Keys** [src/components/ApiKeysSection.tsx:47-53](). These keys are managed by `ApiKeysService` and are scoped to limit programmatic access:

- `notes:read`: Required for `notes list`, `notes get`, `notes search`, and `folders list` [agent-skills/openwhispr-cli/SKILL.md:54]().
- `notes:write`: Required for `notes create`, `notes update`, `notes delete`, and `folders create` [agent-skills/openwhispr-cli/SKILL.md:55]().
- `transcriptions:read`: Required for `transcriptions list` and `transcriptions get` [agent-skills/openwhispr-cli/SKILL.md:56]().
- `transcriptions:delete`: Required for `transcriptions delete` [agent-skills/openwhispr-cli/SKILL.md:57]().
- `usage:read`: Used for diagnostic pings and `doctor` command [agent-skills/openwhispr-cli/SKILL.md:58]().
- `dictionary:read`: Required for `dictionary list`.
- `dictionary:write`: Required for `dictionary update`.

Sources: [agent-skills/openwhispr-cli/SKILL.md:50-60](), [src/services/ApiKeysService.ts:17-21]()

## Exit Codes

The CLI provides standardized exit codes for programmatic error handling in shell scripts:

| Code | Meaning |
| :--- | :--- |
| `0` | Success. |
| `1` | User error (invalid arguments or missing flags). |
| `2` | Backend unreachable (Desktop app closed or network error). |
| `3` | Authentication failure (Invalid key or insufficient scope). |
| `4` | Resource not found (Invalid ID for note/folder). |

Sources: [agent-skills/openwhispr-cli/SKILL.md:79-90]()

## Integration with Agent Skills

The `agent-skills/openwhispr-cli/` directory contains the `SKILL.md` file, which serves as a reference for Large Language Models (LLMs) and AI agents to understand how to interact with the OpenWhispr ecosystem [agent-skills/openwhispr-cli/SKILL.md:1-10](). This file enables AI agents to:
- Formulate correct CLI commands for note management.
- Understand the difference between local and remote data sources.
- Correctly interpret JSON vs. Human-readable output formats based on TTY detection [agent-skills/openwhispr-cli/SKILL.md:62-78]().

**Programmatic Data Flow (Bridge Detail)**
```mermaid
sequenceDiagram
    participant CLI as "@openwhispr/cli"
    participant Bridge as "CliBridge.js"
    participant Handlers as "ipcHandlers"
    participant DB as "DatabaseManager"

    CLI->>Bridge: GET /v1/notes (Authorization: Bearer <token>)
    Note over Bridge: timingSafeEqual validation
    Bridge->>Handlers: handleGetNotes({ limit: 10 })
    Handlers->>DB: query("SELECT * FROM transcriptions...")
    DB-->>Handlers: Note/Transcription records
    Handlers-->>Bridge: { success: true, transcriptions: [...] }
    Bridge-->>CLI: HTTP 200 JSON Response
```
Sources: [src/helpers/cliBridge.js:162-197](), [src/helpers/cliBridge.js:227-240]()

---

# Page: Calendar Integrations and MCP

# Calendar Integrations and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/IntegrationsView.tsx](src/components/IntegrationsView.tsx)
- [src/components/UpcomingMeetings.tsx](src/components/UpcomingMeetings.tsx)
- [src/helpers/appleCalendarManager.js](src/helpers/appleCalendarManager.js)
- [src/helpers/calendarReminderScheduler.js](src/helpers/calendarReminderScheduler.js)
- [src/helpers/calendarSyncInterval.js](src/helpers/calendarSyncInterval.js)
- [src/helpers/googleCalendarManager.js](src/helpers/googleCalendarManager.js)
- [src/helpers/meetingJoinUrl.js](src/helpers/meetingJoinUrl.js)
- [src/helpers/microsoftCalendarManager.js](src/helpers/microsoftCalendarManager.js)
- [src/types/calendar.ts](src/types/calendar.ts)
- [src/utils/dateFormatting.ts](src/utils/dateFormatting.ts)
- [test/helpers/appleCalendarManager.test.js](test/helpers/appleCalendarManager.test.js)
- [test/helpers/calendarDatabase.test.js](test/helpers/calendarDatabase.test.js)
- [test/helpers/calendarReminderScheduler.test.js](test/helpers/calendarReminderScheduler.test.js)
- [test/helpers/dateGroupFormatting.test.js](test/helpers/dateGroupFormatting.test.js)
- [test/helpers/googleCalendarManager.test.js](test/helpers/googleCalendarManager.test.js)
- [test/helpers/meetingJoinUrl.test.js](test/helpers/meetingJoinUrl.test.js)
- [test/helpers/microsoftCalendarManager.test.js](test/helpers/microsoftCalendarManager.test.js)
- [test/utils/dateFormatting.test.js](test/utils/dateFormatting.test.js)

</details>



This page documents the integration of external calendar services and the Model Context Protocol (MCP) into OpenWhispr. These systems enable automated meeting detection, proactive note-taking prompts, and the exposure of local application data to external AI tools.

## Google Calendar Integration

The `GoogleCalendarManager` is the central service responsible for synchronizing calendar events, managing multiple accounts, and providing meeting context to the transcription engine [src/helpers/googleCalendarManager.js:19-30]().

### Implementation and Data Flow
The system utilizes a dedicated OAuth flow and local SQLite storage to maintain a synchronized state of upcoming meetings.

*   **OAuth Flow**: Managed by `GoogleCalendarOAuth`, which handles the browser-based authentication using PKCE (Proof Key for Code Exchange) and token exchange [src/helpers/googleCalendarOAuth.js:54-158](). Tokens are stored securely via the `DatabaseManager` [src/helpers/googleCalendarOAuth.js:110-116]().
*   **Sync Lifecycle**: The manager runs a periodic sync via `CalendarSyncInterval` [src/helpers/googleCalendarManager.js:28-30](). It fetches the calendar list, identifies primary calendars, and retrieves events for a lookahead window of 33 days [src/helpers/googleCalendarManager.js:15-15]().
*   **Event Storage**: Events are persisted in the local SQLite database. The system tracks `hangout_link` and `conference_data` to extract meeting join URLs [src/helpers/googleCalendarManager.js:230-231]().

### Key Functions
| Function | Role |
| :--- | :--- |
| `startOAuth()` | Initiates the Google OAuth flow and triggers initial sync [src/helpers/googleCalendarManager.js:71-82](). |
| `syncEvents()` | Iterates through selected calendars and performs incremental or full syncs [src/helpers/googleCalendarManager.js:147-165](). |
| `scheduleNextMeeting()` | Sets timers to trigger notifications exactly when meetings start [src/helpers/calendarReminderScheduler.js:28-49](). |
| `getActiveMeetingState()` | Returns currently active or imminent meetings for the detection engine [src/helpers/calendarReminderScheduler.js:99-105](). |

**Sources:** [src/helpers/googleCalendarManager.js:19-30](), [src/helpers/googleCalendarManager.js:71-82](), [src/helpers/googleCalendarManager.js:147-165](), [src/helpers/googleCalendarOAuth.js:54-158](), [src/helpers/googleCalendarOAuth.js:110-116](), [src/helpers/googleCalendarManager.js:15-15](), [src/helpers/calendarReminderScheduler.js:28-49](), [src/helpers/calendarReminderScheduler.js:99-105]()

## Microsoft Calendar Integration

The `MicrosoftCalendarManager` provides similar functionality for Microsoft accounts, integrating with the Microsoft Graph API.

### Implementation and Data Flow
*   **OAuth Flow**: Handled by `MicrosoftCalendarOAuth` [src/helpers/microsoftCalendarManager.js:59-59](). Unlike Google, Microsoft does not have a public token revocation endpoint for this flow, so local token deletion severs access [src/helpers/microsoftCalendarManager.js:119-120]().
*   **Sync Lifecycle**: Uses `CalendarSyncInterval` for periodic synchronization [src/helpers/microsoftCalendarManager.js:62-65](). It fetches calendars and events, handling delta links for incremental updates [src/helpers/microsoftCalendarManager.js:195-200]().
*   **Event Mapping**: `_mapEvent` transforms Microsoft Graph API event objects into the common `calendar_events` schema used by OpenWhispr [src/helpers/microsoftCalendarManager.js:33-46](). It normalizes date-time formats and extracts meeting URLs [src/helpers/microsoftCalendarManager.js:41-46]().
*   **Recurring Occurrences**: Handles stripped recurring occurrences by backfilling data from their series master events [src/helpers/microsoftCalendarManager.js:270-274]().

### Key Functions
| Function | Role |
| :--- | :--- |
| `startOAuth()` | Initiates the Microsoft OAuth flow and triggers initial sync [src/helpers/microsoftCalendarManager.js:106-117](). |
| `syncEvents()` | Fetches and synchronizes events for selected Microsoft calendars [src/helpers/microsoftCalendarManager.js:175-193](). |
| `_mapEvent(item, calendar)` | Maps a raw Microsoft Graph event item to OpenWhispr's internal `CalendarEvent` format [src/helpers/microsoftCalendarManager.js:33-46](). |
| `normalizeGraphDateTime({ dateTime }, isAllDay)` | Converts Graph API date-time strings to a SQLite-parseable format, handling all-day events as date-only local calendar days [src/helpers/microsoftCalendarManager.js:41-46](). |

**Sources:** [src/helpers/microsoftCalendarManager.js:59-59](), [src/helpers/microsoftCalendarManager.js:119-120](), [src/helpers/microsoftCalendarManager.js:62-65](), [src/helpers/microsoftCalendarManager.js:195-200](), [src/helpers/microsoftCalendarManager.js:33-46](), [src/helpers/microsoftCalendarManager.js:41-46](), [src/helpers/microsoftCalendarManager.js:106-117](), [src/helpers/microsoftCalendarManager.js:175-193]()

## Apple Calendar Integration

The `AppleCalendarManager` integrates with macOS's EventKit framework to access local calendar data.

### Implementation and Data Flow
*   **Native Module**: Leverages a native Node.js addon (`native/apple-calendar-manager.mm`) to interact with EventKit [src/helpers/appleCalendarManager.js:1-1]().
*   **Permission Handling**: Requires explicit user permission to access calendars, which is requested via `requestAccess()` [src/helpers/appleCalendarManager.js:100-102]().
*   **Event Fetching**: Fetches events from selected calendars within a specified date range [src/helpers/appleCalendarManager.js:130-131]().
*   **Change Tracking**: Uses EventKit's change notifications to keep the local database updated efficiently [src/helpers/appleCalendarManager.js:160-162]().

### Key Functions
| Function | Role |
| :--- | :--- |
| `start()` | Initializes the native module and begins event synchronization [src/helpers/appleCalendarManager.js:40-49](). |
| `requestAccess()` | Prompts the user for calendar access permission [src/helpers/appleCalendarManager.js:100-102](). |
| `fetchCalendars()` | Retrieves available calendars from EventKit [src/helpers/appleCalendarManager.js:110-127](). |
| `syncEvents()` | Fetches and processes events from selected Apple calendars [src/helpers/appleCalendarManager.js:129-157](). |

**Sources:** [src/helpers/appleCalendarManager.js:1-1](), [src/helpers/appleCalendarManager.js:100-102](), [src/helpers/appleCalendarManager.js:130-131](), [src/helpers/appleCalendarManager.js:160-162](), [src/helpers/appleCalendarManager.js:40-49](), [src/helpers/appleCalendarManager.js:110-127](), [src/helpers/appleCalendarManager.js:129-157]()

## Calendar Integrations View (`IntegrationsView.tsx`)

The `IntegrationsView` component in the UI provides a centralized place for users to manage their calendar connections.

### Features
*   **Provider Rows**: Displays connection status for Google, Microsoft, and Apple calendars using `ProviderRow` components [src/components/IntegrationsView.tsx:51-86]().
*   **OAuth Initiation**: Buttons to connect each calendar service trigger the respective OAuth flows [src/components/IntegrationsView.tsx:75-81]().
*   **Account Management**: For connected services, `CalendarAccountRows` lists connected accounts, allows disconnection, and offers an option to add more accounts [src/components/IntegrationsView.tsx:99-157]().
*   **Primary Only Toggle**: Users can choose to sync only primary calendars for Google and Microsoft [src/components/IntegrationsView.tsx:136-140]().
*   **Permission Dialog**: Displays a dialog if system audio permissions are required for full functionality [src/components/IntegrationsView.tsx:182-182]().

**Sources:** [src/components/IntegrationsView.tsx:51-86](), [src/components/IntegrationsView.tsx:75-81](), [src/components/IntegrationsView.tsx:99-157](), [src/components/IntegrationsView.tsx:136-140](), [src/components/IntegrationsView.tsx:182-182]()

## Reminder Scheduler

The `CalendarReminderScheduler` is a provider-agnostic service that schedules and manages meeting reminders based on events stored in the local database.

### Implementation Details
*   **Event Eligibility**: Only events with attendees or a meeting link are considered eligible for reminders (`isReminderEligible`) [src/helpers/calendarReminderScheduler.js:12-14]().
*   **Scheduling**: Uses `setTimeout` to schedule reminders `MEETING_REMINDER_LEAD_MS` (60 seconds) before a meeting's start time [src/helpers/calendarReminderScheduler.js:40-48]().
*   **Active Meeting Tracking**: Keeps track of the `activeMeeting` and `notifiedMeetings` to prevent duplicate reminders [src/helpers/calendarReminderScheduler.js:24-25]().
*   **Wake from Sleep**: Re-evaluates active meetings and schedules upon system wake-up (`onWakeFromSleep`) [src/helpers/calendarReminderScheduler.js:91-97]().
*   **Provider Reconciliation**: `reconcileProvider` ensures that if an active meeting's data is updated or removed by a provider sync, the scheduler's state is updated accordingly [src/helpers/calendarReminderScheduler.js:110-127]().

**Sources:** [src/helpers/calendarReminderScheduler.js:12-14](), [src/helpers/calendarReminderScheduler.js:40-48](), [src/helpers/calendarReminderScheduler.js:24-25](), [src/helpers/calendarReminderScheduler.js:91-97](), [src/helpers/calendarReminderScheduler.js:110-127]()

## Meeting Join URL Detection

The `meetingJoinUrl.js` helper module is responsible for identifying and extracting meeting join URLs from various calendar event properties.

### Logic
*   **Prioritization**: Prefers `event.hangout_link` if available [src/helpers/meetingJoinUrl.js:41-42]().
*   **Conference Data**: Falls back to parsing `event.conference_data` (JSON) for a `video` entry point URI [src/helpers/meetingJoinUrl.js:43-52]().
*   **Text Extraction**: `extractMeetingUrl` uses regular expressions (`URL_PATTERN`) to find URLs within text fields (like location or description) and then validates them against a list of `MEETING_URL_RULES` for known providers (Zoom, Google Meet, Teams, Webex, Chime) [src/helpers/meetingJoinUrl.js:57-67]().
*   **Hostname Validation**: `isAllowedHostname` checks for exact hostname matches or allowed subdomains to prevent malicious links [src/helpers/meetingJoinUrl.js:19-22]().

**Sources:** [src/helpers/meetingJoinUrl.js:41-42](), [src/helpers/meetingJoinUrl.js:43-52](), [src/helpers/meetingJoinUrl.js:57-67](), [src/helpers/meetingJoinUrl.js:19-22]()

## Upcoming Meetings UI (`UpcomingMeetings.tsx`)

The `UpcomingMeetings` component provides a sidebar view of the user's schedule, allowing for quick access to meeting notes and video links.

### Features
*   **Event Grouping**: Events are grouped by day, with a special "Today" label for current day events (`groupEventsByDay`) [src/components/UpcomingMeetings.tsx:52-73]().
*   **Join URLs**: The `getMeetingJoinUrl` helper is used to display a "Join" button that opens the meeting link externally [src/components/UpcomingMeetings.tsx:164-164](), [src/components/UpcomingMeetings.tsx:21-26]().
*   **Attendee Popover**: `AttendeePopover` displays detailed information about event attendees, including their RSVP status [src/components/UpcomingMeetings.tsx:91-158]().
*   **Live Indicators**: Shows a pulsing "Now" indicator for events currently in progress [src/components/UpcomingMeetings.tsx:176-176]().
*   **Permission Gating**: Displays a prompt if system audio permissions (required for recording meetings) are missing [src/components/UpcomingMeetings.tsx:18-19]().

**Sources:** [src/components/UpcomingMeetings.tsx:52-73](), [src/components/UpcomingMeetings.tsx:164-164](), [src/components/UpcomingMeetings.tsx:21-26](), [src/components/UpcomingMeetings.tsx:91-158](), [src/components/UpcomingMeetings.tsx:176-176](), [src/components/UpcomingMeetings.tsx:18-19]()

## Model Context Protocol (MCP) Server

OpenWhispr implements an MCP server to expose its internal note database to external AI agents (like Claude Desktop or other LLM interfaces).

### Architecture
The MCP server allows external tools to semantically search and retrieve notes created within OpenWhispr.

**MCP Data Flow: Code Entities**
```mermaid
graph LR
    subgraph "External AI Tool"
        Agent["AI Agent (e.g. Claude)"]
    end

    subgraph "OpenWhispr MCP Server"
        MCPServer["mcpServer.js"]
        ToolSearch["search_notes tool"]
        ToolGet["get_note tool"]
    end

    subgraph "Local Data"
        DB[("SQLite (DatabaseManager)")]
        Vector[("Qdrant (VectorSearch)")]
    end

    Agent -- "JSON-RPC" --> MCPServer
    MCPServer --> ToolSearch
    MCPServer --> ToolGet
    ToolSearch --> Vector
    ToolGet --> DB
```
Sources: [src/components/IntegrationsView.tsx:23-23]()

### Exposed Capabilities
*   **Note Retrieval**: External tools can fetch specific notes by ID or list recent meeting transcripts.
*   **Semantic Search**: Leverages the internal vector database to allow agents to "ask" questions about the user's history.
*   **Integration View**: The `McpIntegrationCard` in the UI provides the configuration required to link OpenWhispr to external tools [src/components/IntegrationsView.tsx:23-23]().

**Sources:** [src/components/IntegrationsView.tsx:23-23]()

## Network Security and Allowlist

All external host communications, including calendar API and OAuth endpoints, are governed by a strict network allowlist.

### Required Hosts for Calendar & Integrations
| Host | Purpose |
| :--- | :--- |
| `accounts.google.com` | Google OAuth 2.0 Authentication flow [src/helpers/googleCalendarOAuth.js:5-5](). |
| `oauth2.googleapis.com` | Google Token exchange and refresh [src/helpers/googleCalendarOAuth.js:6-6](). |
| `www.googleapis.com` | Google Calendar API (v3) data sync [src/helpers/googleCalendarManager.js:9-9](). |
| `login.microsoftonline.com` | Microsoft OAuth 2.0 Authentication flow [src/helpers/microsoftCalendarOAuth.js:5-5](). |
| `graph.microsoft.com` | Microsoft Graph API data sync [src/helpers/microsoftCalendarManager.js:9-9](). |

### System Audio Permissions
Integration with meeting tools often requires system-level permissions.
*   **macOS**: Uses `requestSystemAudioAccess` via the `WindowManager` to capture internal audio.
*   **Linux**: Utilizes a specialized `linuxPortalAudioManager` to interact with XDG Desktop Portals for secure audio pipewire capture.
*   **Permissions UI**: The `IntegrationsView` component checks for `systemAudio.granted` before enabling calendar-based recording features [src/components/IntegrationsView.tsx:18-19]().

**Sources:** [src/helpers/googleCalendarOAuth.js:5-5](), [src/helpers/googleCalendarOAuth.js:6-6](), [src/helpers/googleCalendarManager.js:9-9](), [src/helpers/microsoftCalendarOAuth.js:5-5](), [src/helpers/microsoftCalendarManager.js:9-9](), [src/components/IntegrationsView.tsx:18-19]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/i18nMain.js](src/helpers/i18nMain.js)
- [src/i18n.ts](src/i18n.ts)
- [src/locales/de/translation.json](src/locales/de/translation.json)
- [src/locales/en/translation.json](src/locales/en/translation.json)
- [src/locales/es/translation.json](src/locales/es/translation.json)
- [src/locales/fr/translation.json](src/locales/fr/translation.json)
- [src/locales/it/translation.json](src/locales/it/translation.json)
- [src/locales/ja/translation.json](src/locales/ja/translation.json)
- [src/locales/prompts.ts](src/locales/prompts.ts)
- [src/locales/pt/translation.json](src/locales/pt/translation.json)
- [src/locales/ru/translation.json](src/locales/ru/translation.json)
- [src/locales/translations.ts](src/locales/translations.ts)
- [src/locales/zh-CN/translation.json](src/locales/zh-CN/translation.json)
- [src/locales/zh-TW/translation.json](src/locales/zh-TW/translation.json)
- [test/locales/i18nImports.test.js](test/locales/i18nImports.test.js)

</details>



OpenWhispr implements a robust internationalization (i18n) system to support its global user base across multiple desktop platforms. The system is built on `react-i18next` for the frontend and a custom `i18nMain` instance for the Electron main process, ensuring consistent messaging across UI components, system menus, and AI-generated prompts.

### Supported Locales
The application currently supports 10 locales:
*   **English (en)** (Default fallback)
*   **German (de)**
*   **French (fr)**
*   **Spanish (es)**
*   **Italian (it)**
*   **Portuguese (pt)**
*   **Japanese (ja)**
*   **Russian (ru)**
*   **Chinese - Simplified (zh-CN)**
*   **Chinese - Traditional (zh-TW)**

Sources: [src/i18n.ts:6-17](), [src/helpers/i18nMain.js:25-25]()

---

## System Architecture

The i18n system is bifurcated to handle the specific requirements of the Electron environment. The Renderer process uses the standard `react-i18next` integration for reactive UI updates, while the Main process uses a standalone `i18next` instance to handle localized system dialogs, tray menus, and window titles.

### Language Normalization and Loading
Both processes utilize a `normalizeUiLanguage` function to map system or browser language strings (e.g., `en-US` or `zh_CN`) to the supported internal locale keys [src/i18n.ts:20-37](), [src/helpers/i18nMain.js:27-40](). In the main process, the language is initialized via `process.env.UI_LANGUAGE` [src/helpers/i18nMain.js:100-100](), while the renderer checks `localStorage` or `navigator.language` [src/i18n.ts:96-99]().

#### Process-Code Association
The following diagram illustrates how the i18n logic is distributed between the Main and Renderer processes.

**i18n Process Bridge**
```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        M1["src/helpers/i18nMain.js"]
        M2["i18next.createInstance()"]
        M3["System Menus / Dialogs"]
        M1 --> M2
        M2 --> M3
    end

    subgraph "Renderer Process (React)"
        R1["src/i18n.ts"]
        R2["initReactI18next"]
        R3["UI Components (useTranslation)"]
        R1 --> R2
        R2 --> R3
    end

    ENV["process.env.UI_LANGUAGE"] --> M1
    LS["localStorage: uiLanguage"] --> R1
```
Sources: [src/helpers/i18nMain.js:42-97](), [src/i18n.ts:96-101]()

---

## Translation Management

Translations are stored as hierarchical JSON files within `src/locales/`. Each locale directory contains a `translation.json` for UI strings and a `prompts.json` for AI-specific system instructions.

### Core Translation Files
The `translation.json` file is organized into functional namespaces such as `settings`, `onboarding`, `controlPanel`, and `common` [src/locales/en/translation.json:1-169](). This structure allows for scoped translation keys (e.g., `t('settings.language.uiLabel')`). The system supports complex interpolation, such as `{{used}} of {{limit}} words used` [src/locales/en/translation.json:142-142]().

### Localized AI Prompts
Beyond simple UI strings, OpenWhisper localizes the system prompts used by AI models for transcription cleanup and reasoning. These are aggregated in `src/locales/prompts.ts` and provided as a separate i18next namespace called `prompts` [src/locales/prompts.ts:12-40](), [src/i18n.ts:53-90]().

**Data Flow: Locale Assets to Code**
```mermaid
graph LR
    subgraph "Filesystem (src/locales/)"
        F1["[locale]/translation.json"]
        F2["[locale]/prompts.json"]
    end

    subgraph "Aggregators"
        A1["src/locales/translations.ts"]
        A2["src/locales/prompts.ts"]
    end

    subgraph "Initialization"
        I1["src/i18n.ts (Renderer)"]
        I2["src/helpers/i18nMain.js (Main)"]
    end

    F1 --> A1
    F2 --> A2
    A1 --> I1
    A1 --> I2
    A2 --> I1
    A2 --> I2
```
Sources: [src/locales/translations.ts:1-23](), [src/locales/prompts.ts:1-40](), [src/helpers/i18nMain.js:3-23]()

---

## Detailed Documentation

For more specific information on managing translations or extending the system, refer to the following child pages:

### [Translation Schema and Locale Files](#10.1)
Details the internal structure of `translation.json`, the use of interpolation (e.g., `{{url}}`), and how the `translation` namespace is consumed by React components.
*   **Key Topics**: JSON hierarchy, Namespace organization (settings, tray, menu, window, dialog), UI string consumption.

### [Localized Prompts and Adding Translations](#10.2)
Explains the `PromptBundle` interface, the relationship between locales and AI reasoning, and the step-by-step process for adding support for a new language.
*   **Key Topics**: `prompts.json` schema (cleanupPrompt, fullPrompt, dictionarySuffix), `PromptBundle` interface, adding new locales to `SUPPORTED_UI_LANGUAGES`.

Sources: [src/locales/en/translation.json:57-57](), [src/locales/prompts.ts:12-16](), [src/i18n.ts:6-18]()

---

# Page: Translation Schema and Locale Files

# Translation Schema and Locale Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/locales/de/translation.json](src/locales/de/translation.json)
- [src/locales/en/translation.json](src/locales/en/translation.json)
- [src/locales/es/translation.json](src/locales/es/translation.json)
- [src/locales/fr/translation.json](src/locales/fr/translation.json)
- [src/locales/it/translation.json](src/locales/it/translation.json)
- [src/locales/ja/translation.json](src/locales/ja/translation.json)
- [src/locales/pt/translation.json](src/locales/pt/translation.json)
- [src/locales/ru/translation.json](src/locales/ru/translation.json)
- [src/locales/zh-CN/translation.json](src/locales/zh-CN/translation.json)
- [src/locales/zh-TW/translation.json](src/locales/zh-TW/translation.json)

</details>



OpenWhispr utilizes a hierarchical JSON-based internationalization (i18n) system to manage UI strings across multiple languages. The system is built on `react-i18next` for the renderer process and a custom implementation for the main process, ensuring a consistent user experience regardless of the platform or window.

## Overview of the Translation System

The translation system centralizes all user-facing strings into locale-specific JSON files. This allows for easy maintenance, professional translation workflows, and dynamic language switching without application restarts.

### Data Flow and Consumption

The application loads translations from `src/locales/[locale]/translation.json`. These files are structured into functional namespaces that correspond to specific UI modules or system behaviors.

**Translation Flow: From JSON to UI**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["translation.json (en)"]
        B["translation.json (de)"]
        C["translation.json (fr)"]
    end

    subgraph "Code Entity Space"
        D["i18next Instance"]
        E["useTranslation Hook"]
        F["i18nMain.js"]
        G["UI Components"]
        H["System Menus/Tray"]
    end

    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    
    E --> G
    F --> H
    
    subgraph "Examples"
        G1["SettingsPage.tsx"]
        G2["ControlPanel.tsx"]
    end
    
    G --> G1
    G --> G2
```

Sources: [src/locales/zh-TW/translation.json:1-219](), [src/locales/en/translation.json:1-149](), [src/locales/zh-CN/translation.json:1-220](), [src/locales/pt/translation.json:1-153](), [src/locales/ja/translation.json:1-197](), [src/locales/it/translation.json:1-141](), [src/locales/de/translation.json:1-140](), [src/locales/ru/translation.json:1-144](), [src/locales/es/translation.json:1-141]()

---

## Hierarchical Schema Structure

The translation schema is organized into top-level keys that represent major application domains. This hierarchy prevents key collisions and simplifies the discovery of strings for developers.

### Key Namespaces

| Namespace | Description | Key Examples |
| :--- | :--- | :--- |
| `settings` | Configuration UI labels, descriptions, and error states. | `settings.language.uiLabel`, `settings.noteFiles.path` |
| `onboarding` | Multi-step setup flow including permissions and activation. | `onboarding.rehaul.permissions.title`, `onboarding.rehaul.permissions.microphoneDescription` |
| `controlPanel` | Main history view and management interface. | `controlPanel.update.readyTitle` |
| `transcription` | Specific strings for the transcription engine and model selection. | `onboarding.transcription.title` |
| `aiModels` | UI for local and cloud AI model management. | `common.availableModels`, `common.model` |
| `auth` | Authentication states, login prompts, and account management. | `common.freeAccountRequired` |
| `notes` | Personal notes workspace and folder management. | `settings.noteFiles.title` |
| `common` | Reusable UI elements like buttons and status indicators. | `common.save`, `common.cancel`, `common.loading` |
| `hotkey` | Error messages and configuration for global shortcuts. | `hotkey.errors.alreadyRegistered`, `hotkey.errors.globeOnlyMac` |
| `tray` | Context menu items for the system tray icon. | `tray.toggleDictation.show`, `tray.quit` |
| `window` | Window titles for various application views. | `window.voiceRecorderTitle`, `window.controlPanelTitle` |
| `dialog` | Generic dialog titles and messages. | `dialog.openLink.title`, `dialog.loadFailure.message` |
| `startup` | Messages related to application startup errors. | `startup.error.title`, `startup.globeHotkey.message` |
| `systemSettings` | Hints for opening OS-specific settings. | `systemSettings.microphone`, `systemSettings.sound` |
| `upgradePrompt` | Messages related to subscription limits and upgrades. | `upgradePrompt.weeklyLimit`, `upgradePrompt.upgradeToPro` |
| `windowControls` | Labels for standard window control buttons. | `windowControls.minimize`, `windowControls.close` |
| `windows` | Windows-specific messages. | `windows.pttUnavailable` |

Sources: [src/locales/zh-TW/translation.json:2-58](), [src/locales/zh-TW/translation.json:60-69](), [src/locales/zh-TW/translation.json:70-79](), [src/locales/zh-TW/translation.json:80-83](), [src/locales/zh-TW/translation.json:84-98](), [src/locales/zh-TW/translation.json:100-114](), [src/locales/zh-TW/translation.json:116-128](), [src/locales/zh-TW/translation.json:130-137](), [src/locales/zh-TW/translation.json:138-152](), [src/locales/zh-TW/translation.json:153-158](), [src/locales/zh-TW/translation.json:160-161](), [src/locales/zh-TW/translation.json:162-205](), [src/locales/zh-TW/translation.json:206-217]()

---

## UI Component Consumption

In the React renderer process, components consume translations using the `useTranslation` hook. This hook provides the `t` function, which accepts a string path to the desired translation key.

### Implementation Example

When a component like `SettingsPage.tsx` needs to display a label, it references the path in the JSON schema:

1.  **JSON Definition:** `settings.language.uiLabel` [src/locales/en/translation.json:6]()
2.  **Code Reference:** `t('settings.language.uiLabel')`

### Dynamic Interpolation
The schema supports dynamic variables using double curly braces `{{variable}}`. This is extensively used for error messages and status updates.

*   **Example:** `dialog.loadFailure.detail.window` defines `"Window: {{windowName}}"` [src/locales/en/translation.json:93]().
*   **Usage:** `t('dialog.loadFailure.detail.window', { windowName: 'Main' })`.

**Association of Translation Keys to UI Components**

```mermaid
graph LR
    subgraph "JSON Schema"
        K1["settings.language.sectionTitle"]
        K2["onboarding.rehaul.permissions.enable"]
        K3["common.copy"]
    end

    subgraph "React Components"
        C1["SettingsPage.tsx"]
        C2["OnboardingFlow.tsx"]
        C3["TranscriptionItem.tsx"]
    end

    K1 -- "t('settings.language.sectionTitle')" --> C1
    K2 -- "t('onboarding.rehaul.permissions.enable')" --> C2
    K3 -- "t('common.copy')" --> C3
```

Sources: [src/locales/en/translation.json:4-9](), [src/locales/en/translation.json:93](), [src/locales/en/translation.json:198](), [src/locales/en/translation.json:215]()

---

## Main Process and System Integration

Unlike the renderer, the Electron main process (Node.js) cannot use React hooks. It utilizes a separate initialization (typically `i18nMain.js`) to handle localized strings for system-level features:

*   **System Tray:** Labels for "Show Dictation Panel" or "Quit" [src/locales/en/translation.json:62-67]().
*   **Application Menu:** Standard OS menu items like "Settings...", "Help", and "About" [src/locales/en/translation.json:74-78]().
*   **Native Dialogs:** Error messages shown during startup before the UI has loaded [src/locales/en/translation.json:85-98]().

### Platform-Specific Strings
The schema includes keys specific to operating systems, such as the macOS "Globe" key warnings [src/locales/en/translation.json:105-113]() or Linux sound settings hints (e.g., `pavucontrol`) [src/locales/en/translation.json:132](). It also includes Windows-specific messages for Push-to-Talk availability [src/locales/en/translation.json:160]().

Sources: [src/locales/en/translation.json:62-67](), [src/locales/en/translation.json:74-78](), [src/locales/en/translation.json:85-98](), [src/locales/en/translation.json:105-113](), [src/locales/en/translation.json:132](), [src/locales/en/translation.json:160]()

---

## Supported Locales

OpenWhispr currently maintains full translation parity across the following locales:

*   **English (en):** Primary development locale [src/locales/en/translation.json:1-149]().
*   **German (de):** Full UI localization [src/locales/de/translation.json:1-140]().
*   **French (fr):** Full UI localization [src/locales/fr/translation.json:1-139]().
*   **Spanish (es):** Full UI localization [src/locales/es/translation.json:1-141]().
*   **Italian (it):** Full UI localization [src/locales/it/translation.json:1-141]().
*   **Portuguese (pt):** Full UI localization [src/locales/pt/translation.json:1-153]().
*   **Japanese (ja):** Full UI localization [src/locales/ja/translation.json:1-197]().
*   **Russian (ru):** Full UI localization [src/locales/ru/translation.json:1-144]().
*   **Chinese (zh-CN):** Simplified Chinese localization [src/locales/zh-CN/translation.json:1-220]().
*   **Chinese (zh-TW):** Traditional Chinese localization [src/locales/zh-TW/translation.json:1-219]().

The `settings.language` section allows users to independently set the **Interface Language** (UI strings) and the **Transcription Language** (Engine optimization) [src/locales/en/translation.json:3-9]().

Sources: [src/locales/zh-TW/translation.json:1-219](), [src/locales/en/translation.json:1-149](), [src/locales/zh-CN/translation.json:1-220](), [src/locales/pt/translation.json:1-153](), [src/locales/ja/translation.json:1-197](), [src/locales/it/translation.json:1-141](), [src/locales/de/translation.json:1-140](), [src/locales/ru/translation.json:1-144](), [src/locales/es/translation.json:1-141]()

---

# Page: Localized Prompts and Adding Translations

# Localized Prompts and Adding Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/i18nMain.js](src/helpers/i18nMain.js)
- [src/i18n.ts](src/i18n.ts)
- [src/locales/de/prompts.json](src/locales/de/prompts.json)
- [src/locales/es/prompts.json](src/locales/es/prompts.json)
- [src/locales/fr/prompts.json](src/locales/fr/prompts.json)
- [src/locales/it/prompts.json](src/locales/it/prompts.json)
- [src/locales/ja/prompts.json](src/locales/ja/prompts.json)
- [src/locales/prompts.ts](src/locales/prompts.ts)
- [src/locales/pt/prompts.json](src/locales/pt/prompts.json)
- [src/locales/ru/prompts.json](src/locales/ru/prompts.json)
- [src/locales/translations.ts](src/locales/translations.ts)
- [src/locales/zh-CN/prompts.json](src/locales/zh-CN/prompts.json)
- [src/locales/zh-TW/prompts.json](src/locales/zh-TW/prompts.json)
- [test/locales/i18nImports.test.js](test/locales/i18nImports.test.js)

</details>



OpenWhispr utilizes a dual-process internationalization system to ensure that both the User Interface (UI) and the AI reasoning engine (System Prompts) are localized. This system synchronizes between the Electron Main process and the React Renderer process, allowing for consistent language application across transcription cleanup, agent commands, and settings.

## Overview of the Prompt System

The AI reasoning system relies on localized system prompts to ensure that the "Cleanup" and "Agent" features behave correctly in the user's native language. These prompts are stored as JSON files and aggregated via TypeScript/JavaScript modules for use in different parts of the application.

### Prompt Types
Each locale contains a `prompts.json` file with five mandatory keys defined by the `PromptBundle` interface [src/locales/prompts.ts:12-17]():

1.  **`cleanupPrompt`**: Instructs the LLM to act as a text processor that removes filler words, fixes grammar, and normalizes punctuation without answering questions or acting as an assistant [src/locales/zh-TW/prompts.json:2-2]().
2.  **`fullPrompt`**: Defines the behavior of the AI Agent when the user explicitly invokes its name. It allows for creative tasks, summarization, and direct answers [src/locales/zh-TW/prompts.json:3-3]().
3.  **`dictionarySuffix`**: A string appended to prompts when a user has configured a "Custom Dictionary" to ensure specific technical terms or names are spelled correctly [src/locales/zh-TW/prompts.json:4-4]().
4.  **`screenContextSuffix`**: A string appended to prompts when screen context (e.g., a screenshot) is provided, instructing the AI to use it for understanding references [src/locales/zh-TW/prompts.json:5-5]().
5.  **`translatePrompt`**: A specific prompt used for translation tasks, instructing the AI to act as a professional translator [src/locales/zh-TW/prompts.json:6-6]().

### Data Flow: From File to LLM
The following diagram illustrates how localized prompts are loaded and eventually sent to the reasoning providers.

**Prompt Localization Data Flow**
```mermaid
graph TD
    subgraph "Filesystem_Space"
        A1["src/locales/[lang]/prompts.json"]
        A2["src/locales/[lang]/translation.json"]
    end

    subgraph "Main_Process_Node_js"
        B1["i18nMain.js"]
        B2["ReasoningService"]
        B1 -->| "Loads prompts.json" | A1
        B1 -->| "Loads translation.json" | A2
    end

    subgraph "Renderer_Process_React"
        C1["src/i18n.ts"]
        C2["useSettings_Hook"]
        C3["PROMPTS_BY_LOCALE"]
        C4["TRANSLATIONS_BY_LOCALE"]
        C1 -->| "Aggregates prompts" | C3
        C1 -->| "Aggregates translations" | C4
        C3 -->| "Imported_from" | D1["src/locales/prompts.ts"]
        C4 -->| "Imported_from" | D2["src/locales/translations.ts"]
    end

    C2 -->| "UI_LANGUAGE setting" | B1
    B1 -->| "Provides localized prompt" | B2
    B2 -->| "System_Message to LLM" | E["AI_Provider_OpenAI_Local"]
```
**Sources:** [src/locales/prompts.ts:1-42](), [src/locales/translations.ts:1-23](), [src/helpers/i18nMain.js:1-109](), [src/i18n.ts:1-112]()

---

## Implementation Details

### Main Process Localization (`i18nMain.js`)
The Main process requires translations for system-level notifications and, crucially, for the `ReasoningService` which constructs the final prompt sent to the LLM. 

*   **`normalizeUiLanguage`**: This function ensures that incoming language strings (e.g., from environment variables or OS settings) match the `SUPPORTED_UI_LANGUAGES` array [src/helpers/i18nMain.js:27-52](). It includes specific logic for Chinese locales (`zh-CN`, `zh-TW`) to handle various OS/browser tags [src/helpers/i18nMain.js:37-47]().
*   **`i18nMain` Instance**: An `i18next` instance initialized with both `translation` and `prompts` namespaces, loading all locale JSON files directly [src/helpers/i18nMain.js:54-109]().

### Renderer Process Localization (`src/i18n.ts`)
The React frontend uses `react-i18next`. It aggregates all translations and prompts into a single `resources` object to prevent asynchronous loading flickers during startup.

*   **Aggregation**: Prompt bundles are imported and mapped in `src/locales/prompts.ts` [src/locales/prompts.ts:1-42](). Similarly, translation bundles are imported and mapped in `src/locales/translations.ts` [src/locales/translations.ts:1-23](). These aggregators are then used in `src/i18n.ts` [src/i18n.ts:3-4]().
*   **Initialization**: The `i18n` instance is initialized using the `initReactI18next` plugin, setting `fallbackLng` to "en" and specifying "translation" and "prompts" as namespaces [src/i18n.ts:101-112](). The initial language is determined from `localStorage`, browser settings, or defaults to "en" [src/i18n.ts:93-99]().

---

## Adding a New Locale

To add support for a new language (e.g., `ko` for Korean), follow these steps:

### 1. Create Locale Files
Create a new directory `src/locales/ko/` and add:
*   `translation.json`: Contains all UI strings for the new locale.
*   `prompts.json`: Contains the localized AI system prompts. Ensure you translate the `cleanupPrompt`, `fullPrompt`, `dictionarySuffix`, `screenContextSuffix`, and `translatePrompt` but keep the variable placeholders like `{{agentName}}` and `{{targetLanguage}}` intact [src/locales/zh-TW/prompts.json:2-6]().

### 2. Register in Aggregators
Add the new imports to the central TypeScript files:
*   **Prompts**: Add `import koPrompts from "./ko/prompts.json";` and `export const ko: PromptBundle = koPrompts;` to `src/locales/prompts.ts`. Then, add `ko,` to the `PROMPTS_BY_LOCALE` object [src/locales/prompts.ts:1-42]().
*   **Translations**: Add `import koTranslation from "./ko/translation.json";` and `ko: koTranslation,` to the `TRANSLATIONS_BY_LOCALE` object in `src/locales/translations.ts` [src/locales/translations.ts:1-23]().

### 3. Update I18n Configurations
*   **Constants**: Add the language code `"ko"` to `SUPPORTED_UI_LANGUAGES` in both `src/i18n.ts` [src/i18n.ts:6-17]() and `src/helpers/i18nMain.js` [src/helpers/i18nMain.js:25-25]().
*   **Main Process Init**: Import the new `translation.json` and `prompts.json` files in `src/helpers/i18nMain.js` [src/helpers/i18nMain.js:3-23](). Then, add the `ko` entry to the `resources` object [src/helpers/i18nMain.js:58-98]().
*   **Renderer Process Init**: Add the `ko` entry to the `resources` object in `src/i18n.ts` [src/i18n.ts:50-90]().

---

## Translation Keys and AI Behavior

The `prompts.json` schema is strictly enforced via the `PromptBundle` interface. The relationship between these keys and the application features is as follows:

| Key | Feature Mapping | Implementation Detail |
| :--- | :--- | :--- |
| `cleanupPrompt` | **Smart Cleanup** | Used when `ReasoningService` processes a transcription without an agent command. |
| `fullPrompt` | **AI Agent** | Used when the transcription starts with or contains the `agentName` trigger. |
| `dictionarySuffix` | **Custom Vocabulary** | Appended to either prompt if the user has entries in the `dictionary` table. |
| `screenContextSuffix` | **Screen Context** | Appended to prompts when a screenshot is provided to the AI. |
| `translatePrompt` | **Translation Tool** | Used specifically for translation tasks initiated by the user. |

**Code Entity Relationship Diagram**
```mermaid
classDiagram
    class i18nMain {
        +normalizeUiLanguage(lang) UiLanguage
        +changeLanguage(lang) UiLanguage
        +i18nMain_instance i18next
    }
    class PromptBundle {
        +cleanupPrompt string
        +fullPrompt string
        +dictionarySuffix string
        +screenContextSuffix string
        +translatePrompt string
    }
    class PROMPTS_BY_LOCALE {
        +en PromptBundle
        +es PromptBundle
        +zh_TW PromptBundle
        +...
    }
    class ReasoningService {
        +processTranscription(text, options)
        +getLocalizedPrompt(key, locale)
    }
    
    i18nMain --> PromptBundle : "loads localized prompts"
    PROMPTS_BY_LOCALE o-- PromptBundle : "aggregates by locale"
    ReasoningService ..> i18nMain : "requests prompts namespace"
    ReasoningService ..> PromptBundle : "uses specific prompt keys"
```
**Sources:** [src/locales/prompts.ts:12-17](), [src/locales/prompts.ts:31-42](), [src/helpers/i18nMain.js:122-126]()

### Special Handling for `{{agentName}}` and `{{targetLanguage}}`
In all `prompts.json` files, placeholders like `{{agentName}}` and `{{targetLanguage}}` are used. These are dynamically replaced at runtime by the `ReasoningService` with the appropriate values. `{{agentName}}` is replaced with the value stored in the user's settings (defaulting to "Whispr"), allowing the AI to recognize its own name regardless of the language it is operating in [src/locales/ja/prompts.json:2-3](). `{{targetLanguage}}` is replaced with the desired language for translation tasks [src/locales/ja/prompts.json:6-6]().

**Sources:**
- `src/locales/zh-TW/prompts.json:1-7`
- `src/locales/zh-CN/prompts.json:1-7`
- `src/locales/ja/prompts.json:1-7`
- `src/locales/ru/prompts.json:1-7`
- `src/locales/de/prompts.json:1-7`
- `src/locales/fr/prompts.json:1-7`
- `src/locales/es/prompts.json:1-7`
- `src/locales/pt/prompts.json:1-7`
- `src/locales/it/prompts.json:1-7`
- `src/locales/prompts.ts:1-42`
- `src/locales/translations.ts:1-24`
- `src/helpers/i18nMain.js:1-126`
- `src/i18n.ts:1-114`

---

# Page: Troubleshooting and Diagnostics

# Troubleshooting and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LOCAL_WHISPER_SETUP.md](LOCAL_WHISPER_SETUP.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/network-allowlist.md](docs/network-allowlist.md)
- [src/components/MeetingRecordingMount.tsx](src/components/MeetingRecordingMount.tsx)
- [src/stores/meetingRecordingStore.ts](src/stores/meetingRecordingStore.ts)

</details>



This page documents OpenWhispr's diagnostic systems, health monitoring mechanisms, and troubleshooting patterns for common issues. It covers dependency verification, audio recording diagnostics, transcription pipeline errors, server health checks, and platform-specific troubleshooting strategies.

## Overview

OpenWhispr implements multi-layered diagnostics that verify dependencies, monitor server health, and provide detailed error reporting throughout the transcription pipeline.

```mermaid
graph TB
    subgraph "Startup Diagnostics"
        Init["Application Initialization"]
        DepCheck["Dependency Verification"]
        ServerPrewarm["Server Pre-warming"]
    end
    
    subgraph "Dependency Checks"
        FFmpegCheck["getFFmpegPath()<br/>cached resolution"]
        WhisperBinary["getServerBinaryPath()<br/>whisper-server"]
        ParakeetBinary["getWsBinaryPath()<br/>sherpa-onnx-ws"]
        LlamaBinary["llama-server<br/>binary resolution"]
    end
    
    subgraph "Runtime Health Monitoring"
        AudioDiag["Audio Recording<br/>Device Detection<br/>Permission Checks"]
        ServerHealth["Server Health Checks<br/>HTTP/WebSocket polling<br/>5s intervals"]
        PasteDiag["Paste Operation<br/>Binary availability<br/>Error handling"]
        MeetingDiag["Meeting Recording<br/>System Audio Access<br/>Mic Capture Status"]
    end
    
    subgraph "Error Reporting"
        Logger["DebugLogger<br/>Structured logging"]
        ErrorCodes["Error Codes<br/>AUTH_REQUIRED<br/>OFFLINE<br/>etc."]
        UserFeedback["User Error Messages<br/>onError callbacks"]
    end
    
    Init --> DepCheck
    DepCheck --> FFmpegCheck
    DepCheck --> WhisperBinary
    DepCheck --> ParakeetBinary
    DepCheck --> LlamaBinary
    DepCheck --> ServerPrewarm
    
    ServerPrewarm --> ServerHealth
    
    AudioDiag --> Logger
    ServerHealth --> Logger
    PasteDiag --> Logger
    MeetingDiag --> Logger
    
    Logger --> ErrorCodes
    ErrorCodes --> UserFeedback
```
**Sources:** [src/helpers/debugLogger.js:34-47](), [src/services/LocalReasoningService.ts:96-108](), [src/stores/meetingRecordingStore.ts:99-102]()

---

## Common Issues and Fixes

The application handles various failure modes ranging from hardware permission denials to architecture mismatches. Most issues can be diagnosed via the "Quick Diagnostics" commands or by checking the status of bundled binaries like `FFmpeg` and `whisper.cpp`.

For detailed resolution steps for microphone permissions, empty transcriptions, and platform-specific clipboard issues (especially Linux Wayland), see [Common Issues and Fixes](#11.1).

### Quick Diagnostic Commands
| Check | Command |
|-------|---------|
| Host architecture | `uname -m` |
| Node architecture | `node -p "process.arch"` |
| FFmpeg availability | `ffmpeg -version` |
| whisper.cpp install | `which whisper` or `which whisper-cpp` |

**Sources:** [TROUBLESHOOTING.md:3-10](), [TROUBLESHOOTING.md:14-23]()

---

## Logging, Debug Mode, and Tests

OpenWhispr uses a custom `DebugLogger` class to manage structured logs across the main and renderer processes.

### DebugLogger System
The `DebugLogger` handles log levels (`trace`, `debug`, `info`, `warn`, `error`, `fatal`) and supports file logging to the user data directory. It serializes complex objects and Errors into readable JSON formats.

*   **Log Location (Windows):** `%APPDATA%\OpenWhisper\logs\`
*   **Enabling Debug Mode:** Pass `--log-level=debug` as a command-line argument or set the `OPENWHISPR_LOG_LEVEL` environment variable.

### Audio Diagnostics (Speech Gating)
The system uses diagnostic logic to filter out silence or insufficient audio energy before processing. This prevents empty transcription entries in the history. For meeting recordings, specific statuses like `micCaptureStatus` and `systemAudioSilentWarning` are tracked in the `meetingRecordingStore` to indicate audio input issues [src/stores/meetingRecordingStore.ts:102-105]().

```mermaid
graph LR
    subgraph "Audio Signal Processing"
        Input["Audio Window"]
        Gate["localSpeechGate.js"]
        Decision["Decision Result"]
    end

    subgraph "Code Entities"
        RMS["SILENCE_RMS_THRESHOLD"]
        Peak["SPEECH_WINDOW_PEAK_THRESHOLD"]
        Record["recordLocalSpeechWindow()"]
        GetDec["getLocalSpeechGateDecision()"]
        MicCaptureStatus["micCaptureStatus"]
        SystemAudioSilentWarning["systemAudioSilentWarning"]
    end

    Input --> Record
    Record --> RMS
    Record --> Peak
    RMS --> GetDec
    Peak --> GetDec
    GetDec --> Decision
    Decision --> MicCaptureStatus
    Decision --> SystemAudioSilentWarning
```

For details on enabling debug mode, log file rotation, and running helper tests, see [Logging, Debug Mode, and Tests](#11.2).

**Sources:** [src/helpers/debugLogger.js:5-12](), [src/helpers/debugLogger.js:105-108](), [src/helpers/debugLogger.js:177-210](), [TROUBLESHOOTING.md:166-166](), [src/stores/meetingRecordingStore.ts:102-105]()

---

## Local Transcription Troubleshooting

Local transcription relies on `whisper.cpp` and model files stored in `~/.cache/openwhispr/whisper-models/`. Common failure points include:
*   **Missing Binaries:** If running from source, users must run `npm run download:whisper-cpp` [LOCAL_WHISPER_SETUP.md:55-56]().
*   **Model Selection:** Performance varies significantly between `tiny` (75MB) and `large` (3GB) models [LOCAL_WHISPER_SETUP.md:17-24]().
*   **GPU Acceleration:** OpenWhispr automatically falls back to CPU if GPU acceleration fails or is unsupported, displaying a notice [TROUBLESHOOTING.md:104-105]().
*   **Local Reasoning:** Managed by `LocalReasoningService`, which interfaces with `llama-server` via `modelManager`.

| Model | Size | RAM | Best For |
|-------|------|-----|----------|
| tiny | 75MB | ~1GB | Quick notes |
| base | 142MB | ~1GB | Recommended |
| small | 466MB | ~2GB | Professional use |
| medium | 1.5GB | ~5GB | High accuracy |
| large | 3GB | ~10GB | Maximum quality |

**Sources:** [LOCAL_WHISPER_SETUP.md:17-24](), [LOCAL_WHISPER_SETUP.md:41-45](), [src/services/LocalReasoningService.ts:13-66](), [src/services/LocalReasoningService.ts:96-108](), [TROUBLESHOOTING.md:104-105](), [LOCAL_WHISPER_SETUP.md:55-56]()

---

## Diagnostic IPC and Health Checks

The application monitors the health of internal servers (Whisper, Llama, Parakeet) through automated checks. `LocalReasoningService` specifically checks for `llama-server` availability before attempting inference. Meeting recording errors are reported via `useMeetingRecordingStore` and displayed as toasts [src/components/MeetingRecordingMount.tsx:175-182](). Network connectivity for cloud services is also crucial, with a detailed allowlist provided for firewall configurations [docs/network-allowlist.md:1-73]().

```mermaid
graph TD
    subgraph "Health Check Loop"
        Service["LocalReasoningService"]
        Mgr["modelManager"]
        Check["isAvailable()"]
        Ens["ensureLlamaCpp()"]
        MeetingStore["useMeetingRecordingStore"]
        Toast["useToast()"]
    end

    subgraph "Status Monitoring"
        GetModels["getModelsWithStatus()"]
        LogReason["logReasoning()"]
        ErrorState["error / errorNonce"]
        SystemAudioSilent["systemAudioSilentWarning"]
    end

    Service -->|calls| Check
    Check -->|calls| Ens
    Ens -->|verifies| Binary["llama-server binary"]
    Service -->|calls| GetModels
    Service -->|logs via| LogReason
    MeetingStore --> ErrorState
    MeetingStore --> SystemAudioSilent
    ErrorState --> Toast
    SystemAudioSilent --> Toast
```

**Sources:** [src/services/LocalReasoningService.ts:96-108](), [src/services/LocalReasoningService.ts:111-115](), [src/helpers/debugLogger.js:232-234](), [src/components/MeetingRecordingMount.tsx:175-182](), [docs/network-allowlist.md:1-73](), [src/stores/meetingRecordingStore.ts:102-105]()

---

# Page: Common Issues and Fixes

# Common Issues and Fixes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LOCAL_WHISPER_SETUP.md](LOCAL_WHISPER_SETUP.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/network-allowlist.md](docs/network-allowlist.md)
- [src/components/MeetingRecordingMount.tsx](src/components/MeetingRecordingMount.tsx)
- [src/helpers/gpuBinaryManager.js](src/helpers/gpuBinaryManager.js)
- [src/helpers/llamaVulkanManager.js](src/helpers/llamaVulkanManager.js)
- [src/helpers/whisperCudaManager.js](src/helpers/whisperCudaManager.js)
- [src/helpers/whisperVulkanManager.js](src/helpers/whisperVulkanManager.js)
- [src/stores/meetingRecordingStore.ts](src/stores/meetingRecordingStore.ts)
- [src/utils/gpuDetection.js](src/utils/gpuDetection.js)
- [test/helpers/gpuBinaryManager.test.js](test/helpers/gpuBinaryManager.test.js)
- [test/helpers/gpuDetection.test.js](test/helpers/gpuDetection.test.js)

</details>



This page documents the most frequent technical problems encountered when running OpenWhispr, ranging from architecture mismatches to platform-specific permission hurdles. It provides resolution steps for both end-users and developers working with the codebase.

## 1. Architecture Mismatch (Apple Silicon)

On macOS, a common issue occurs when the application is running under Rosetta (x86_64) on an Apple Silicon (arm64) machine, or when Node.js dependencies are compiled for the wrong architecture.

**Symptoms:**
* Application crashes immediately on launch.
* Logs show "wrong architecture" or "image not found" errors when attempting to load native modules.

**Resolution:**
1. Verify the host architecture: `uname -m` [TROUBLESHOOTING.md:7-7]().
2. Verify the Node.js architecture: `node -p "process.arch"` [TROUBLESHOOTING.md:8-8]().
3. If they do not match (e.g., `x64` Node on `arm64` host), uninstall Node.js and reinstall the native arm64 version [TROUBLESHOOTING.md:20-20]().
4. Clean the project and reinstall dependencies: `rm -rf node_modules package-lock.json && npm ci` [TROUBLESHOOTING.md:21-21]().

### Data Flow: Architecture Validation
The following diagram illustrates how the system detects platform and architecture during runtime.

**Architecture and Platform Detection Flow**
```mermaid
graph TD
    subgraph "Renderer Process"
        A["usePermissions.ts"] -- "window.electronAPI.getPlatform()" --> B["Main Process IPC"]
        A -- "navigator.userAgent" --> C["Browser Runtime"]
    end
    
    subgraph "Main Process"
        B -- "process.platform" --> D["Node.js Runtime"]
        B -- "process.arch" --> D
    end
    
    C --> E["Platform Detection Logic"]
    D --> E
    E --> F["'darwin' | 'win32' | 'linux'"]
```
Sources: [TROUBLESHOOTING.md:7-8]()

---

## 2. Microphone Permissions

Microphone access is managed via the `usePermissions` hook (referenced in `TROUBLESHOOTING.md`), which interacts with platform-specific APIs.

### Platform-Specific Resolution
*   **macOS:** Requires permission in `System Settings → Privacy & Security → Microphone`. If not listed, users should click "Grant Access" in the app [TROUBLESHOOTING.md:31-33]().
*   **Windows:** Requires "Allow apps to access your microphone" to be enabled in `Settings → Privacy → Microphone` [TROUBLESHOOTING.md:39-41]().
*   **Linux:** Managed via audio servers like PipeWire or PulseAudio (e.g., `pavucontrol`). Linux lacks app-level microphone sandboxing [TROUBLESHOOTING.md:46-49]().

### Common Errors
| Error Condition | Interpretation | Resolution |
| :--- | :--- | :--- |
| `Permission denied` | OS-level block | Check Privacy Settings [TROUBLESHOOTING.md:26-26]() |
| `No microphones detected` | Hardware/Driver issue | Check physical connection [TROUBLESHOOTING.md:26-26]() |

Sources: [TROUBLESHOOTING.md:24-49]()

---

## 3. Empty Transcriptions

**Symptoms:** History shows "you" or empty entries [TROUBLESHOOTING.md:51-51]().

**Causes and Fixes:**
1.  **Permission Revocation:** If permissions are revoked mid-session, recording may fail [TROUBLESHOOTING.md:54-54]().
2.  **Corrupted Cache:** Stale Whisper cache with corrupted clips. Fix: `rm -rf ~/.cache/whisper` [TROUBLESHOOTING.md:62-62]().
3.  **Input Device:** The wrong audio input device is selected in the OS sound settings [TROUBLESHOOTING.md:61-61]().
4.  **Hotkey Issue:** Hotkey triggering without actual audio input [TROUBLESHOOTING.md:56-56]().

Sources: [TROUBLESHOOTING.md:51-69]()

---

## 4. FFmpeg and whisper.cpp Not Found

OpenWhispr relies on bundled binaries for local transcription.

### FFmpeg Issues
FFmpeg is used for audio format conversion before sending data to the transcription engine [LOCAL_WHISPER_SETUP.md:42-42]().
*   **Symptoms:** "FFmpeg not found" error, transcription fails immediately [TROUBLESHOOTING.md:72-72]().
*   **Fix:** Reinstall dependencies via `rm -rf node_modules && npm ci`. On Windows, ensure antivirus / Windows Defender hasn't quarantined the bundled FFmpeg binary [TROUBLESHOOTING.md:75-79]().

### whisper.cpp Issues
Local transcription uses a high-performance C++ implementation of OpenAI's Whisper model [LOCAL_WHISPER_SETUP.md:38-38]().
*   **Symptoms:** Local transcription fails, "whisper.cpp not found" [TROUBLESHOOTING.md:92-92]().
*   **Development:** If running from source, run `npm run download:whisper-cpp` to fetch the binary for your platform [TROUBLESHOOTING.MD:96-96]().
*   **Runtime:** If the bundled binary fails, users can install via system package managers (e.g., `brew install whisper-cpp` on macOS) [TROUBLESHOOTING.md:99-100]().
*   **Cache:** Clear model cache at `~/.cache/openwhispr/whisper-models` if downloads are corrupted [TROUBLESHOOTING.md:102-102]().
*   **GPU Acceleration:** If the GPU-accelerated `whisper-server` crashes (e.g., unsupported GPU, out of VRAM), OpenWhispr automatically restarts it on CPU and shows a notice [TROUBLESHOOTING.md:105-107](). GPU acceleration can be toggled off in the transcription model picker [TROUBLESHOOTING.md:107-108]().

**Local Transcription Dependency Map**
```mermaid
graph LR
    subgraph "Main Process"
        A["WhisperManager"]
        B["AudioManager"]
    end

    subgraph "External Binaries"
        C["whisper-server"]
        D["ffmpeg"]
    end

    B -- "Audio Stream" --> D
    D -- "16kHz PCM" --> C
    C -- "Transcription Result" --> A
```
Sources: [LOCAL_WHISPER_SETUP.md:38-43](), [TROUBLESHOOTING.md:72-108]()

---

## 5. Paste Failures and Clipboard Issues

OpenWhispr uses a multi-tiered strategy for pasting text into target applications.

### Linux Wayland Issues
**Symptoms:** Paste simulation succeeds but the target app shows "clipboard is empty", "no image on clipboard", or "contents not available in the requested format" [TROUBLESHOOTING.md:110-110]().
**Cause:** Electron's main-process clipboard API uses X11 selections (via XWayland), which native Wayland apps cannot read [TROUBLESHOOTING.md:112-112]().
**Fix:**
1. Install `wl-clipboard` for the most reliable Wayland clipboard support [TROUBLESHOOTING.md:115-118]().
2. OpenWhispr chooses a compositor-specific paste method: `wtype` for Hyprland/Sway, RemoteDesktop keyboard portal for GNOME/KDE Plasma, and `ydotool` as a fallback [TROUBLESHOOTING.md:119-123]().
3. Restart OpenWhispr after installing [TROUBLESHOOTING.md:124-124]().

### Implementation: Clipboard Strategy
OpenWhispr tries clipboard methods in order: `wl-copy` (most reliable) → renderer `navigator.clipboard` → X11 fallback [TROUBLESHOSHOOING.md:126-126](). On GNOME and KDE, the first automatic paste might show a remote-interaction permission dialog [TROUBLESHOOTING.md:128-128]().

Sources: [TROUBLESHOOTING.md:109-130]()

---

## 6. Hotkey Conflicts

**Symptoms:** Hotkeys do not trigger recording or other actions, or trigger unintended actions in other applications.
**Cause:** Another application or system shortcut is already registered for the same key combination.

**Fix:**
1.  Review OpenWhispr's hotkey settings in `Settings -> Hotkeys`.
2.  Change the conflicting hotkey to a unique combination.
3.  If the issue persists, check your operating system's global shortcut settings or other running applications that might be intercepting hotkeys.

Sources: [TROUBLESHOOTING.md:56-56]() (mentions hotkey triggering without audio input, implying hotkey functionality)

---

## 7. Meeting Transcription Issues

**Symptoms:** Meeting detection not working, no transcription, audio not captured [TROUBLESHOOTING.md:147-147]().

### macOS
1.  Grant Screen Recording permission: `System Settings → Privacy & Security → Screen Recording → enable OpenWhispr` [TROUBLESHOOTING.md:150-150]().
2.  Restart the app after granting permission [TROUBLESHOOTING.md:151-151]().
3.  Ensure Google Calendar is connected in Integrations if using calendar-based meeting detection [TROUBLESHOOTING.md:152-152]().

### Windows
1.  System audio is captured by `windows-system-audio-helper.exe` (WASAPI process loopback), which hears every app on every output device; no permission prompt is needed [TROUBLESHOOTING.md:155-156]().
2.  If the helper is missing or fails (requires Windows 10 2004+), OpenWhispr automatically falls back to Chromium loopback, which only hears the *default* output device [TROUBLESHOOTING.md:157-159]().
3.  If the helper captures only digital silence, OpenWhispr detects this and switches to renderer loopback; the debug log shows `Windows system audio helper captured only silence, switching to renderer loopback` [TROUBLESHOOTING.md:160-162]().

### Linux PipeWire Issues
**Symptoms:** Meeting transcription captures the microphone but not other participants, browser audio, or other system audio [TROUBLESHOOTING.md:133-133]().
**Fix:**
1.  Install PipeWire runtime libraries if not present (e.g., `sudo apt install pipewire libpipewire-0.3-0` on Debian/Ubuntu) [TROUBLESHOOTING.md:136-139]().
2.  Ensure the PipeWire user service is running for the current session [TROUBLESHOOTING.md:140-140]().
3.  Sign out and back in after installing or updating PipeWire packages [TROUBLESHOOTING.md:141-141]().
4.  Restart OpenWhispr and start meeting transcription again [TROUBLESHOOTING.md:142-142]().
5.  No screen-share chooser is expected for Linux system audio; OpenWhispr captures the default sink monitor directly through PipeWire [TROUBLESHOOTING.md:143-144]().

### Meeting Recording State Management
The `meetingRecordingStore` [src/stores/meetingRecordingStore.ts:1-1746]() manages the state of meeting recordings, including `isRecording`, `isTranscribing`, `error`, and `systemAudioSilentWarning`. The `MeetingRecordingMount` component [src/components/MeetingRecordingMount.tsx:1-256]() handles UI notifications for errors and auto-end events.

**Meeting Recording State Flow**
```mermaid
graph TD
    A[User Initiates Recording] --> B{isRecording: true}
    B --> C[Audio Captured: Mic & System]
    C --> D[Transcription Pipeline]
    D --> E{isTranscribing: true}
    E --> F[Segments Updated: meetingRecordingStore.segments]
    F --> G[UI: Live Transcript Display]
    G --> H{Error Detected?}
    H -- Yes --> I[meetingRecordingStore.error set]
    I --> J[MeetingRecordingMount: Toast Notification]
    H -- No --> K[Recording Continues]
    K --> L[User Stops Recording / Auto-End]
    L --> M{isRecording: false}
    M --> N[Persist Final Transcript]
```
Sources: [src/stores/meetingRecordingStore.ts:82-104](), [src/components/MeetingRecordingMount.tsx:33-38](), [src/components/MeetingRecordingMount.tsx:175-182]()

---

## 8. GPU Acceleration Issues (CUDA/Vulkan)

OpenWhispr supports GPU acceleration for local Whisper and Llama models.

### Whisper CUDA/Vulkan
*   **Symptoms:** GPU acceleration fails to start, falls back to CPU, or crashes.
*   **Cause:** Unsupported GPU, out of VRAM, or driver issues.
*   **Fix:**
    *   OpenWhispr automatically falls back to CPU if the GPU server crashes [TROUBLESHOOTING.md:105-107]().
    *   Toggle GPU acceleration off from the GPU card in the transcription model picker [TROUBLESHOOTING.md:107-108]().
    *   **NVIDIA (Windows/Linux):** One-click CUDA runtime download from the GPU card [LOCAL_WHISPER_SETUP.md:31-31](). The `WhisperCudaManager` [src/helpers/whisperCudaManager.js:32-90]() handles downloading and verifying the CUDA binary.
    *   **AMD / Intel (Windows/Linux):** One-click Vulkan runtime download from the same GPU card [LOCAL_WHISPER_SETUP.md:32-32](). The `WhisperVulkanManager` [src/helpers/whisperVulkanManager.js:32-55]() handles downloading and verifying the Vulkan binary.
    *   **Minimum CUDA Compute Capability:** The shipped CUDA build requires compute capability 6.1 (Pascal) or newer. Cards below this floor will be offered Vulkan instead [src/utils/gpuDetection.js:13-13]().

### Llama Vulkan
*   **Symptoms:** Local LLM inference with Vulkan fails.
*   **Fix:** The `LlamaVulkanManager` [src/helpers/llamaVulkanManager.js:9-46]() handles downloading the Vulkan binary for local LLM inference. Ensure the download completes successfully.

### GPU Detection
The `gpuDetection.js` utility [src/utils/gpuDetection.js:1-259]() detects NVIDIA GPUs and their compute capabilities using `nvidia-smi` or WMI on Windows.
*   `detectNvidiaGpu()` [src/utils/gpuDetection.js:140-140]() is the main entry point.
*   `resolveNvidiaSmiPath()` [src/utils/gpuDetection.js:39-39]() attempts to find `nvidia-smi` on PATH, in System32, or DriverStore on Windows.
*   `parseNvidiaSmiGpuInfo()` [src/utils/gpuDetection.js:83-83]() parses `nvidia-smi` output to determine GPU name, driver, VRAM, and compute capability.
*   `isCudaCapableGpuName()` [src/utils/gpuDetection.js:117-117]() checks if a GPU name is known to be CUDA-capable when `nvidia-smi` cannot provide compute capability.

**GPU Binary Download and Verification Flow**
```mermaid
graph TD
    A[User Selects GPU Acceleration] --> B{isSupported()?}
    B -- No --> C[Error: Not Supported]
    B -- Yes --> D[download() called]
    D --> E[fetchJson: GitHub Release Info]
    E --> F[Resolve Asset URL & Size]
    F --> G[checkDiskSpace()]
    G -- Insufficient --> H[Error: Disk Space]
    G -- Sufficient --> I[downloadFile: Download Archive]
    I --> J[sha256File: Verify Digest]
    J -- Mismatch --> K[Error: Integrity Check Failed]
    J -- Match --> L[extractArchive: Extract to Temp]
    L --> M[findFile: Locate Binary]
    M --> N[Move Binary & Libs to binDir]
    N --> O[Set Executable Permissions]
    O --> P[isDownloaded(): true]
```
Sources: [src/helpers/gpuBinaryManager.js:60-106](), [src/helpers/gpuBinaryManager.js:109-140](), [src/helpers/gpuBinaryManager.js:142-300](), [src/helpers/whisperCudaManager.js:1-91](), [src/helpers/whisperVulkanManager.js:1-58](), [src/helpers/llamaVulkanManager.js:1-49](), [src/utils/gpuDetection.js:1-259](), [LOCAL_WHISPER_SETUP.md:27-35]()

---

## 9. Diagnostic Summary Table

| Issue | Verification Command / Step | Primary Reference |
| :--- | :--- | :--- |
| **Mic Access** | Check OS Privacy Settings | [TROUBLESHOOTING.md:24-49]() |
| **FFmpeg** | `ffmpeg -version` | [TROUBLESHOOTING.md:10-10]() |
| **Wayland Paste** | `wl-clipboard` installed, check `ydotool` daemon | [TROUBLESHOOTING.md:115-123]() |
| **Local Models** | Check `~/.cache/openwhispr/whisper-models/` | [LOCAL_WHISPER_SETUP.md:66-68]() |
| **GPU Acceleration** | Check `nvidia-smi` output, `Settings -> Speech to Text Processing` | [src/utils/gpuDetection.js:140-173](), [TROUBLESHOOTING.md:105-108]() |

Sources: [TROUBLESHOOTING.md:1-162](), [LOCAL_WHISPER_SETUP.md:1-84](), [src/utils/gpuDetection.js:1-259]()

---

# Page: Logging, Debug Mode, and Tests

# Logging, Debug Mode, and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/conversationChunker.js](src/helpers/conversationChunker.js)
- [src/helpers/debugLogger.js](src/helpers/debugLogger.js)
- [src/helpers/dragManager.js](src/helpers/dragManager.js)
- [src/hooks/useGpuBannerAvailability.ts](src/hooks/useGpuBannerAvailability.ts)
- [src/stores/chatStore.ts](src/stores/chatStore.ts)
- [test/helpers/debugLogger.test.js](test/helpers/debugLogger.test.js)
- [test/helpers/debugLoggerConsolePolicy.test.js](test/helpers/debugLoggerConsolePolicy.test.js)
- [test/helpers/harness/browserGlobals.js](test/helpers/harness/browserGlobals.js)
- [test/helpers/harness/db.js](test/helpers/harness/db.js)
- [test/helpers/harness/electronApiBridge.js](test/helpers/harness/electronApiBridge.js)
- [test/helpers/harness/electronStub.js](test/helpers/harness/electronStub.js)
- [test/helpers/harness/fakeCloud.js](test/helpers/harness/fakeCloud.js)
- [test/helpers/harness/invariants.js](test/helpers/harness/invariants.js)
- [test/helpers/liveTranscriptHoldLifecycle.test.js](test/helpers/liveTranscriptHoldLifecycle.test.js)
- [test/helpers/syncHarness.test.js](test/helpers/syncHarness.test.js)
- [test/helpers/syncServiceConversations.test.js](test/helpers/syncServiceConversations.test.js)
- [test/hooks/gpuBannerAvailability.test.js](test/hooks/gpuBannerAvailability.test.js)
- [test/lib/rendererTestHarness.js](test/lib/rendererTestHarness.js)

</details>



OpenWhispr implements a robust diagnostic system centered around a custom logging utility and a suite of helper tests. This infrastructure allows developers to monitor real-time data flow, capture system state for troubleshooting, and verify the logic of critical audio processing and text manipulation components.

## Debug Logging System

The application uses a centralized `DebugLogger` class to manage application logs across different severity levels. It supports both console output and persistent file logging [src/helpers/debugLogger.js:37-45]().

### Log Levels and Resolution
The system defines six log levels with associated numeric values [src/helpers/debugLogger.js:5-12]():
*   `trace`: 10
*   `debug`: 20
*   `info`: 30
*   `warn`: 40
*   `error`: 50
*   `fatal`: 60

The active log level is resolved in the following priority order [src/helpers/debugLogger.js:103-115]():
1.  **Command-line arguments**: The logger parses `process.argv` for `--log-level` or `--log-level=` [src/helpers/debugLogger.js:20-32]().
2.  **Environment variables**: It checks `OPENWHISPR_LOG_LEVEL` or `LOG_LEVEL` [src/helpers/debugLogger.js:109]().
3.  **Default value**: If no configuration is found, it defaults to `info` [src/helpers/debugLogger.js:114]().

### File Logging and Persistence
File logging is automatically triggered if the resolved log level is `debug` or lower [src/helpers/debugLogger.js:38-42](). To prevent application hangs during startup, the logger waits for the Electron `app.isReady()` signal before accessing system paths via `app.getPath("userData")` [src/helpers/debugLogger.js:54-60]().

*   **Location**: Logs are stored in the user data directory under the `logs` folder [src/helpers/debugLogger.js:63]().
*   **Filename**: Files use a timestamp-based format: `debug-YYYY-MM-DDTHH-mm-ss.log` [src/helpers/debugLogger.js:68-69]().
*   **Initialization**: The `ensureFileLogging()` method is designed to be called after `app.whenReady()` to safely initialize the write stream [src/helpers/debugLogger.js:97-101]().

### Console Logging Policy
The `DebugLogger` implements a specific policy for console logging, particularly for packaged Windows applications [src/helpers/debugLogger.js:117-120]():
*   **Packaged Windows**: By default, console logging is suppressed in packaged Windows builds to avoid opening a console window.
*   **Explicit Opt-in**: Users can explicitly enable console logs in packaged Windows builds by passing the `--console-logs` command-line argument [src/helpers/debugLogger.js:34-35]().
*   **Development & Other Platforms**: Console logging remains enabled for development builds and packaged builds on macOS and Linux [test/helpers/debugLoggerConsolePolicy.test.js:170-186]().

This policy ensures that debug logs are always written to a file when debug mode is enabled, even if console output is suppressed [test/helpers/debugLoggerConsolePolicy.test.js:189-223]().

### Implementation Diagram: Logging Data Flow

This diagram illustrates how a log request travels from a service through the `DebugLogger` to final destinations.

```mermaid
graph TD
    subgraph "Source Services"
        A["LocalReasoningService"]
        B["ModelManager"]
        C["DragManager"]
    end

    subgraph "DebugLogger Class [src/helpers/debugLogger.js]"
        DL["DebugLogger.write(level, message, meta, scope, source)"]
        SL["DebugLogger.shouldLog(level)"]
        FM["DebugLogger.formatMeta(meta)"]
        SV["DebugLogger.serializeValue(value)"]
        IFL["DebugLogger.initializeFileLogging()"]
        RCL["DebugLogger.resolveConsoleLogging()"]
        GS["logStream (fs.createWriteStream)"]
    end

    subgraph "Output Destinations"
        H["console.log / console.error"]
        I["Log File (.log)"]
    end

    A -- "logReasoning()" --> DL
    B -- "debug()" --> DL
    C -- "info('Window drag started', ...)" --> DL

    DL -- "Checks if log level is sufficient" --> SL
    SL -- "If true" --> FM
    FM -- "Serializes complex objects" --> SV
    DL -- "If file logging pending & app ready" --> IFL
    IFL -- "Creates log file in userData/logs" --> GS
    DL -- "If console logging enabled (via resolveConsoleLogging)" --> H
    DL -- "Writes to file stream" --> GS
    GS --> I
```
**Sources:**
- [src/helpers/debugLogger.js:37-218]()
- [src/helpers/dragManager.js:37-39]()
- [src/helpers/dragManager.js:51-52]()
- [test/helpers/debugLoggerConsolePolicy.test.js:106-223]()

## Debug Mode and Developer Settings

Debug mode is enabled when the log level is set to `debug` or `trace` [src/helpers/debugLogger.js:139-141]().

### Developer Section
Within the application UI, the Developer section in Settings provides:
*   **Log Access**: Links to open the log directory in the native file explorer.
*   **Toggle Options**: Capabilities to enable verbose logging without restarting via CLI flags.
*   **Reasoning Logs**: Specialized logging for AI interactions via `logReasoning()`, which tags entries with a `reasoning` scope for easier filtering [src/helpers/debugLogger.js:232-234]().

### Local Reasoning Debugging
The `LocalReasoningService` utilizes the logger to track the lifecycle of LLM requests, including prompt preparation, inference configuration (max tokens, temperature, context size), and processing time [src/services/LocalReasoningService.ts:35-75](). It specifically logs the `modelId` and `resultLength` to help debug local performance [src/services/LocalReasoningService.ts:70-75]().

**Sources:**
- [src/helpers/debugLogger.js:139-141]()
- [src/helpers/debugLogger.js:232-234]()
- [src/services/LocalReasoningService.ts:35-75]()

## Test Harness and Utilities

OpenWhispr includes a comprehensive test suite located in the `test/` directory, utilizing `node:test` for execution. The `test/helpers/harness/` directory contains several utilities designed to create isolated and controlled environments for testing various parts of the application.

### `fakeCloud.js`
The `fakeCloud.js` utility provides an in-memory stand-in for the OpenWhispr cloud API [test/helpers/harness/fakeCloud.js:1-2](). It models notes, folders, and conversations with the hardened server's real write rules, allowing for testing of synchronization logic without actual network requests.

Key features include:
*   **Hardening Rules**: Implements flags for `materialPatchGate`, `coalesceOnConflict`, `staleWriteGuard`, and `updatedAtClamp` to simulate server-side data integrity checks [test/helpers/harness/fakeCloud.js:7-11]().
*   **Timestamp Normalization**: Ensures consistent timestamp formats for comparison, crucial for sync logic [test/helpers/harness/fakeCloud.js:15-19]().
*   **Error Simulation**: Throws `HttpError` for scenarios like stale writes or not-found resources [test/helpers/harness/fakeCloud.js:30-36]().
*   **Data Collections**: Manages `notes`, `folders`, and `conversations` using `Map` objects [test/helpers/harness/fakeCloud.js:91-93]().
*   **Idempotent Upserts**: Handles batch-create operations idempotently based on client IDs [test/helpers/harness/fakeCloud.js:177-183]().

This utility is extensively used in `SyncService` tests, such as `test/helpers/syncServiceConversations.test.js`, to verify how the client interacts with the cloud API under various conditions, including concurrent updates and data conflicts [test/helpers/syncServiceConversations.test.js:21-39]().

### `electronApiBridge.js`
This module creates a mock `window.electronAPI` object, mirroring the interface exposed by `ipcHandlers.js` [test/helpers/harness/electronApiBridge.js:1-3](). It allows renderer-side code that relies on `window.electronAPI` to be tested in a Node.js environment without a full Electron instance.

Key aspects:
*   **IPC Mocking**: Provides mock implementations for all `electronAPI` methods, including cloud requests, authentication, sync events, and database operations for notes, folders, spaces, and conversations [test/helpers/harness/electronApiBridge.js:66-164]().
*   **Database Integration**: Integrates with a `DatabaseManager` instance (provided by `test/helpers/harness/db.js`) to simulate local data persistence [test/helpers/harness/electronApiBridge.js:57-58]().
*   **Inert APIs**: Includes "inert" implementations for dictionary, snippet, and analytics APIs to satisfy `SyncService`'s expectations without requiring full functionality [test/helpers/harness/electronApiBridge.js:13-54]().

### `rendererTestHarness.js`
This harness provides shared setup for tests that load renderer modules through Vite SSR, offering browser globals and a dev server with per-test module mocks [test/lib/rendererTestHarness.js:1-2]().

Key functions:
*   **`installBrowserGlobals(t, { initialStorage, window })`**: Sets up mock `window` and `localStorage` objects, allowing renderer code to run in a Node.js environment [test/lib/rendererTestHarness.js:10-35]().
*   **`installHookDom(t)`**: Provides a minimal fake DOM structure for mounting React hook harnesses with `react-dom/client`'s `createRoot` [test/lib/rendererTestHarness.js:41-96]().
*   **`createRendererServer(t, { cachePrefix, mockModules, noExternal })`**: Creates a Vite development server to load renderer modules, supporting module mocking and SSR [test/lib/rendererTestHarness.js:100-137]().
*   **`installMicCaptureGlobals(t)`**: Stubs Web Audio and mic capture APIs (`navigator.mediaDevices`, `AudioContext`, `AudioWorkletNode`) to allow mic pipeline components to run in Node.js tests [test/lib/rendererTestHarness.js:140-205]().

This harness is crucial for testing React hooks and UI logic in isolation, as seen in `test/helpers/liveTranscriptHoldLifecycle.test.js` [test/helpers/liveTranscriptHoldLifecycle.test.js:6-9]().

### `invariants.js`
This utility defines assertions to ensure data integrity during synchronization, specifically preventing content loss [test/helpers/harness/invariants.js:1-2]().

*   **`assertNoContentRegression(dbBefore, dbAfter, cloudTruth)`**: Checks that no content fields (`content`, `transcript`, `enhanced_content`) are erased unless explicitly excused by a strictly newer, non-empty cloud copy or a valid cloud tombstone [test/helpers/harness/invariants.js:49-75]().
*   **`snapshotNotes(db)`**: Captures the state of all notes in the database before and after a sync operation for comparison [test/helpers/harness/invariants.js:19-21]().

This is used in `test/helpers/syncHarness.test.js` to validate the `fakeCloud` behavior and ensure that sync operations do not inadvertently delete user data [test/helpers/syncHarness.test.js:23-27]().

### Diagram: Test Harness Interactions

```mermaid
graph TD
    subgraph "Test Runner (node:test)"
        TR["Test File (e.g., syncServiceConversations.test.js)"]
    end

    subgraph "Test Harness Utilities [test/helpers/harness/]"
        BG["browserGlobals.js"]
        DB["db.js (DatabaseManager Mock)"]
        FC["fakeCloud.js (Cloud API Mock)"]
        EAB["electronApiBridge.js (window.electronAPI Mock)"]
        INV["invariants.js (Data Integrity Assertions)"]
        RTH["rendererTestHarness.js (Browser/DOM/Vite Mock)"]
    end

    subgraph "Application Components Under Test"
        SS["SyncService.ts"]
        CS["chatStore.ts"]
        RH["React Hooks (e.g., useLiveTranscriptPanel)"]
    end

    TR -- "Sets up global mocks" --> BG
    TR -- "Creates mock DB" --> DB
    TR -- "Creates mock Cloud API" --> FC
    TR -- "Creates mock electronAPI" --> EAB
    EAB -- "Uses" --> DB
    EAB -- "Uses" --> FC
    TR -- "Installs browser/DOM mocks for renderer tests" --> RTH

    TR -- "Instantiates" --> SS
    SS -- "Calls" --> EAB
    SS -- "Calls" --> DB
    SS -- "Calls" --> FC

    TR -- "Instantiates" --> CS
    CS -- "Calls" --> EAB

    TR -- "Mounts" --> RH
    RH -- "Relies on" --> RTH

    TR -- "Asserts data integrity" --> INV
    INV -- "Compares DB states" --> DB
```
**Sources:**
- [test/helpers/harness/browserGlobals.js]()
- [test/helpers/harness/db.js]()
- [test/helpers/harness/fakeCloud.js]()
- [test/helpers/harness/electronApiBridge.js]()
- [test/helpers/harness/invariants.js]()
- [test/lib/rendererTestHarness.js]()
- [test/helpers/syncServiceConversations.test.js:21-39]()
- [src/services/SyncService.ts]()
- [src/stores/chatStore.ts:25-26]()
- [test/helpers/liveTranscriptHoldLifecycle.test.js:6-9]()

## Running Tests

Tests are executed using the Node.js test runner. This can be done via the command line:

```bash
# Run all helper tests
node --test test/helpers/*.test.js

# Run a specific test file
node --test test/helpers/debugLoggerConsolePolicy.test.js
```

The tests utilize the `import` syntax within a CommonJS environment by dynamically importing the source files [test/helpers/debugLoggerConsolePolicy.test.js:8-9]().

**Sources:**
- [test/helpers/debugLoggerConsolePolicy.test.js:1-9]()
- [test/helpers/syncServiceConversations.test.js:7-9]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



OpenWhispr implements a multi-layered security model designed to protect user audio data, API credentials, and system integrity. The architecture follows a local-first philosophy, ensuring that audio processing remains on-device by default, while sensitive secrets are protected using industry-standard encryption integrated with native operating system keychains.

### Security Architecture Overview

The security model is built upon four primary pillars:
1.  **Local-First Processing**: Audio is transcribed on-device using `whisper.cpp` or NVIDIA Parakeet. Recordings are not sent to external servers unless explicitly configured by the user [SECURITY.md:39-41]().
2.  **Secret Encryption**: Sensitive data like API keys and OAuth tokens are encrypted at rest using AES-256-GCM [src/helpers/secretCrypto.js:9-12]().
3.  **OS Integration**: Encryption keys are managed via the OS keyring (macOS Keychain, Windows Credential Manager, Linux libsecret) [src/helpers/secretCrypto.js:50-85]().
4.  **Process Isolation**: Electron's context isolation and restricted preload bridges prevent renderer-side vulnerabilities from compromising the host system [SECURITY.md:52-53]().

---

### Secret Management and Encryption

OpenWhispr uses a specialized utility, `secretCrypto.js`, to manage the encryption of sensitive strings. It prioritizes the use of a master key stored in the hardware-backed OS keychain via `@napi-rs/keyring`. If the keychain is unavailable, it falls back to Electron's `safeStorage` API [src/helpers/secretCrypto.js:87-99]().

The system also maintains a backup of the master key encrypted via `safeStorage` to ensure recoverability if the primary keychain entry is lost [src/helpers/secretCrypto.js:22-34]().

The `EnvironmentManager` class is responsible for loading and saving environment variables, including sensitive secrets. It initializes encryption lazily to avoid touching the macOS Keychain before any window is visible. It also handles the migration of secrets from plaintext `.env` files to secure storage [src/helpers/environment.js:99-108]().

For a deep dive into the encryption scheme, master key rotation, and the migration from plaintext to encrypted storage, see **[Secret Management and Encryption](#12.1)**.

#### Secret Persistence Flow

The following diagram illustrates how a secret (like an OpenAI API key) moves from the application into secure storage.

**Secret Persistence Pipeline**
```mermaid
graph TD
    subgraph "Renderer Process"
        A["UI Input (SettingsPage)"] -- "IPC" --> B["Main Process"]
    end

    subgraph "Main Process (src/helpers/)"
        B -- "Calls EnvironmentManager.setEnvVar()" --> C["EnvironmentManager._saveSecretKey()"]
        C --> D{"secretCrypto.encrypt()"}
        D -- "Requires Master Key" --> E{"secretCrypto._ensureInit()"}
        E -- "Retrieves/Sets Master Key" --> F["@napi-rs/keyring (Entry.getPassword/setPassword)"]
        F -- "Master Key" --> G["crypto.createCipheriv('aes-256-gcm')"]
        G --> H["Encrypted Blob (IV + Tag + CT)"]
        H -- "Writes to" --> I["File System (secure-keys/{KEY}.enc)"]
    end

    subgraph "OS Security Layer"
        F -- "OS Keyring API" --> J["macOS Keychain / Windows Credential Manager / Linux libsecret"]
    end
```
**Sources:** [src/helpers/secretCrypto.js:60-85](), [src/helpers/secretCrypto.js:106-116](), [src/helpers/tokenStore.js:32-43](), [SECURITY.md:42-49](), [src/helpers/environment.js:151-168]()

---

### Network Security and Allowlist

OpenWhispr maintains a strict policy regarding outbound network connections. The application only contacts external hosts for specific purposes:
*   **Authentication**: `auth.openwhispr.com`
*   **Cloud Transcription**: `api.openwhispr.com` or BYOK providers (OpenAI, Groq, etc.)
*   **Updates & Assets**: GitHub (for releases) and HuggingFace (for model downloads).

All connections are required to use TLS. The application extends Node.js's TLS trust with the OS store to recognize corporate CAs that Chromium already trusts [main.js:32-42]().

For detailed configuration of firewall rules and a complete list of contacted endpoints, see **[Network Security and Allowlist](#12.2)**.

---

### Data Integrity and Recovery

To prevent data loss while maintaining security, OpenWhispr implements a re-encryption strategy. If a secret was previously stored using a legacy method (like raw `safeStorage`), the `decrypt` function flags it with `needsReencrypt: true`, triggering the `tokenStore` to update the file using the modern `secretCrypto` keychain-backed method [src/helpers/secretCrypto.js:133-138](), [src/helpers/tokenStore.js:21-24]().

The `EnvironmentManager` also handles a migration process to secure storage. If a migration sentinel file is not found, it attempts to migrate existing plaintext secrets from the `.env` file to encrypted storage. If this migration fails, the plaintext `.env` is preserved [src/helpers/environment.js:103-106](), [src/helpers/environment.js:179-213]().

**Secret Decryption and Migration**
```mermaid
graph TD
    subgraph "EnvironmentManager._loadSecretKey()"
        A["fsPromises.readFile(secure-keys/{KEY}.enc)"] --> B["secretCrypto.decrypt(buffer)"]
    end

    subgraph "secretCrypto.js"
        B --> C{"Is Keychain Blob?"}
        C -- "No (Legacy safeStorage)" --> D["safeStorage.decryptString()"]
        D --> E["Return { value, needsReencrypt: true }"]
        C -- "Yes (Current Keychain)" --> F["crypto.createDecipheriv()"]
        F --> G["Return { value, needsReencrypt: false }"]
    end

    E -- "If needsReencrypt" --> H["EnvironmentManager._saveSecretKey(value)"]
    H --> I["Write new encrypted blob to secure-keys/{KEY}.enc"]
    G --> J["process.env[KEY] = value"]
```
**Sources:** [src/helpers/secretCrypto.js:118-140](), [src/helpers/tokenStore.js:11-30](), [src/helpers/environment.js:130-149]()

---

### Native Binary Security

OpenWhispr relies on native helpers for performance-critical tasks such as global hotkey listening and fast clipboard pasting.
*   **Compilation**: Binaries are compiled from source during the build process to prevent supply chain tampering [SECURITY.md:50-51]().
*   **Permissions**: On macOS, the application requires Accessibility permissions to simulate keystrokes; on Linux, it utilizes `uinput` via `ydotool` for Wayland compatibility [SECURITY.md:25-26]().
*   **Model Validation**: For local transcription models, `WhisperManager` validates model names against a registry to prevent path traversal attacks [src/helpers/whisper.js:121-128]().
*   **GPU Backend Resolution**: The `WhisperManager` dynamically resolves GPU backend options (CUDA/Vulkan) based on installed packs, environment variables (`WHISPER_CUDA_ENABLED`, `WHISPER_VULKAN_ENABLED`), and remembered failures (`WHISPER_GPU_FAILED`), ensuring that a crashed backend isn't re-attempted on every launch [src/helpers/whisper.js:90-102](), [test/helpers/whisperGpuResolve.test.js:7-10]().

#### Whisper Server GPU Backend Resolution
```mermaid
graph TD
    A[WhisperManager.resolveGpuStartOptions()] --> B{Is WHISPER_CUDA_ENABLED 'false'?};
    B -- No --> C{Is 'cuda' in WHISPER_GPU_FAILED?};
    C -- No --> D{Is CUDA pack downloaded?};
    D -- Yes --> E[useCuda = true];
    E -- Sets useCuda --> F[Return {useCuda, useVulkan}];

    B -- Yes --> G[useCuda = false];
    C -- Yes --> G;
    D -- No --> G;

    G --> H{Is WHISPER_VULKAN_ENABLED 'false'?};
    H -- No --> I{Is 'vulkan' in WHISPER_GPU_FAILED?};
    I -- No --> J{Is Vulkan pack downloaded?};
    J -- Yes --> K[useVulkan = true];
    K -- Sets useVulkan --> F;

    H -- Yes --> L[useVulkan = false];
    I -- Yes --> L;
    J -- No --> L;

    L --> F;
```
**Sources:** [src/helpers/whisper.js:90-102](), [test/helpers/whisperGpuResolve.test.js:7-10]()

---

### Vulnerability Disclosure

OpenWhispr follows a coordinated disclosure policy. Security researchers are encouraged to report vulnerabilities privately rather than through public issues.

| Channel | Link/Address |
| :--- | :--- |
| **GitHub Private Reporting** | [Submit Advisory](https://github.com/OpenWhispr/openwhispr/security/advisories/new) |
| **Email** | security@openwhispr.com |
| **Response Time** | Acknowledgement within 48 hours; fix within 7 days for critical issues |

**Sources:** [SECURITY.md:10-19]()

---

### Security Model Summary

| Feature | Implementation |
| :--- | :--- |
| **Encryption Algorithm** | AES-256-GCM [src/helpers/secretCrypto.js:9]() |
| **Master Key Storage** | OS Keychain via `@napi-rs/keyring` [src/helpers/secretCrypto.js:60-71]() |
| **Fallback Storage** | Electron `safeStorage` [src/helpers/secretCrypto.js:114]() |
| **Token Persistence** | `auth-token.bin` (Encrypted, mode 0o600) [src/helpers/tokenStore.js:7](), [src/helpers/tokenStore.js:38]() |
| **Process Security** | Context Isolation & Sandbox [SECURITY.md:52-53]() |
| **Model Name Validation** | `WhisperManager.validateModelName()` [src/helpers/whisper.js:121-128]() |
| **GPU Backend Resolution** | `WhisperManager.resolveGpuStartOptions()` [src/helpers/whisper.js:90-102]() |

**Sources:** [src/helpers/secretCrypto.js:1-142](), [src/helpers/tokenStore.js:1-55](), [SECURITY.md:1-58](), [src/helpers/whisper.js:121-128](), [src/helpers/whisper.js:90-102]()

---

# Page: Secret Management and Encryption

# Secret Management and Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [src/utils/SecureCache.ts](src/utils/SecureCache.ts)
- [src/utils/formatBytes.ts](src/utils/formatBytes.ts)
- [src/utils/hotkeyValidator.ts](src/utils/hotkeyValidator.ts)
- [test/helpers/correctionLearner.test.js](test/helpers/correctionLearner.test.js)
- [test/helpers/fileRetryStrategy.test.js](test/helpers/fileRetryStrategy.test.js)
- [test/helpers/formatBytes.test.js](test/helpers/formatBytes.test.js)
- [test/helpers/hotkeyValidation.test.js](test/helpers/hotkeyValidation.test.js)
- [test/helpers/secureCache.test.js](test/helpers/secureCache.test.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



This page documents the security architecture for protecting sensitive user credentials in OpenWhispr. The application employs a multi-tiered encryption strategy to secure API keys for transcription and reasoning providers, as well as authentication tokens.

## Encryption Architecture

OpenWhispr uses **AES-256-GCM** as its primary encryption scheme for secrets [src/helpers/secretCrypto.js:9-12](). This Authenticated Encryption with Associated Data (AEAD) construction provides both confidentiality and authenticity.

### Master Key Management
The encryption relies on a 32-byte master key [src/helpers/secretCrypto.js:12](). The system attempts to store and retrieve this key using the following hierarchy:

1.  **OS Keyring**: The primary storage is the operating system's native credential store (macOS Keychain, Windows Credential Manager, or Linux libsecret) accessed via `@napi-rs/keyring` [src/helpers/secretCrypto.js:50-85]().
2.  **safeStorage Backup**: A backup of the master key is stored in `master-key-backup.enc`, encrypted using Electron's `safeStorage` API [src/helpers/secretCrypto.js:22-34]().
3.  **safeStorage Fallback**: If the OS keyring is unavailable, the system falls back to using Electron's `safeStorage` directly for individual secrets [src/helpers/secretCrypto.js:114-115]().

**Diagram: Secret Encryption Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSecret["User API Key (e.g. OpenAI Key)"]
        Storage["Local Disk Storage"]
    end

    subgraph "Code Entity Space: src/helpers/secretCrypto.js"
        SecretCrypto_encrypt["encrypt(plaintext)"]
        SecretCrypto_decrypt["decrypt(blob)"]
        MasterKey["masterKey (32 bytes)"]
        KeyringEntry["Entry(SERVICE, ACCOUNT)"]
    end

    subgraph "System Backend"
        Keychain["OS Keyring (Keychain/Credential Manager)"]
        SafeStorage["Electron safeStorage API"]
    end

    UserSecret --> SecretCrypto_encrypt
    SecretCrypto_encrypt --> MasterKey
    MasterKey -- "Stored in" --> KeyringEntry
    KeyringEntry -- "napi-rs/keyring" --> Keychain
    
    MasterKey -- "Backup" --> SafeStorage
    SafeStorage -- "Writes to" --> BackupFile["master-key-backup.enc"]
    
    SecretCrypto_encrypt -- "AES-256-GCM" --> Storage
    Storage -- "Encrypted Blob" --> SecretCrypto_decrypt
    SecretCrypto_decrypt --> MasterKey
```

Sources:
- `src/helpers/secretCrypto.js:7-13`
- `src/helpers/secretCrypto.js:50-85`
- `src/helpers/secretCrypto.js:106-116`

---

## Secret Storage Implementation

Secrets are managed primarily by `secretCrypto.js` and consumed by higher-level services like `tokenStore` and `EnvironmentManager`.

### Authentication Tokens
The `tokenStore` handles the application's session tokens. It uses the `secretCrypto` utility to ensure tokens are never stored in plaintext on disk [src/helpers/tokenStore.js:32-43](). Tokens are stored in a binary file named `auth-token.bin` within the user data directory [src/helpers/tokenStore.js:7]().

When a token is requested:
1.  `tokenStore.get()` checks for a cached value [src/helpers/tokenStore.js:12]().
2.  If not cached, it reads `auth-token.bin` [src/helpers/tokenStore.js:16]().
3.  It calls `secretCrypto.decrypt(buf)` to retrieve the plaintext [src/helpers/tokenStore.js:21]().

### API Keys and Environment Variables
The `EnvironmentManager` class is responsible for loading and saving environment variables, including sensitive API keys [src/helpers/environment.js:68-71](). It uses `secretCrypto` to encrypt and decrypt these keys.

The `SECRET_KEYS` array [src/helpers/environment.js:10-23]() defines which environment variables should be treated as secrets and encrypted. These include API keys for various transcription and reasoning providers (e.g., `ASSEMBLYAI_API_KEY`, `BEDROCK_ACCESS_KEY_ID`).

-   `_saveSecretKey(envVarName, value)`: Encrypts the `value` using `secretCrypto.encrypt()` and writes it to a file in the `secure-keys` directory (e.g., `ASSEMBLYAI_API_KEY.enc`) [src/helpers/environment.js:151-168]().
-   `_loadSecretKey(envVarName)`: Reads the encrypted file, decrypts it using `secretCrypto.decrypt()`, and sets the corresponding `process.env` variable [src/helpers/environment.js:134-149]().

### Authentication Client Integration
The `authClient` in the renderer process interacts with these secrets via IPC. It retrieves tokens using `window.electronAPI.authGetToken()` to include in the `Authorization` header for API requests [src/lib/auth.ts:11](). When the backend issues a new token via the `set-auth-token` header, the client persists it using `window.electronAPI.authSetToken()` [src/lib/auth.ts:16]().

**Diagram: Secret Management Classes**

```mermaid
graph TD
    subgraph "Auth Integration: src/lib/auth.ts"
        AuthClient["authClient"]
        SignInSocial["signInWithSocial(provider)"]
    end

    subgraph "Environment Management: src/helpers/environment.js"
        EnvironmentManager["EnvironmentManager"]
        LoadEnvVars["loadEnvironmentVariables()"]
        SaveSecretKey["_saveSecretKey(name, value)"]
        LoadSecretKey["_loadSecretKey(name)"]
        SecretKeys["SECRET_KEYS[]"]
    end

    subgraph "Persistence: src/helpers/tokenStore.js"
        TokenStore["tokenStore.get/set/clear"]
        AuthTokenBin["auth-token.bin"]
    end

    subgraph "Encryption Logic: src/helpers/secretCrypto.js"
        SecretCrypto["secretCrypto.js"]
        InitKeychain["_initKeychain()"]
        AES["AES-256-GCM"]
    end

    AuthClient -- "IPC: authGetToken" --> TokenStore
    TokenStore -- "calls" --> SecretCrypto
    SecretCrypto -- "uses" --> AES
    SecretCrypto -- "reads/writes" --> AuthTokenBin

    EnvironmentManager -- "calls _loadAllSecrets()" --> LoadSecretKey
    LoadSecretKey -- "calls" --> SecretCrypto
    SaveSecretKey -- "calls" --> SecretCrypto
    SecretCrypto -- "uses" --> AES
    SecretCrypto -- "reads/writes encrypted files" --> SecureKeysDir["secure-keys/*.enc"]
    SecretKeys -- "defines" --> EnvironmentManager

    SecretCrypto -- "initializes" --> InitKeychain
```

Sources:
- `src/lib/auth.ts:6-19`
- `src/helpers/tokenStore.js:11-30`
- `src/helpers/environment.js:10-23`
- `src/helpers/environment.js:134-149`
- `src/helpers/environment.js:151-168`
- `src/helpers/secretCrypto.js:106-116`

---

## Migration and Fallbacks

OpenWhispr includes logic to handle transitions between encryption backends and ensure data availability even if native APIs fail.

### Plaintext .env Migration
On the first run after an update that introduces secure storage, the `EnvironmentManager` performs a migration. It reads existing plaintext secrets from the `.env` file, encrypts them using `secretCrypto`, and saves them to the `secure-keys` directory [src/helpers/environment.js:180-202](). After successful migration, a sentinel file (`.migrated`) is created to prevent re-migration [src/helpers/environment.js:110-111, 212](). If the migration fails, the plaintext `.env` is preserved [src/helpers/environment.js:204-209]().

### Re-encryption Trigger
The `decrypt` function returns a `needsReencrypt` flag if the data was decrypted using a legacy or fallback method (like `safeStorage` when the OS keyring has since become available) [src/helpers/secretCrypto.js:133-137](). The `tokenStore` checks this flag and automatically re-saves the secret using the current primary encryption method (OS Keyring) to ensure the strongest available protection [src/helpers/tokenStore.js:23](). Similarly, `EnvironmentManager` also checks this flag when loading secrets and re-encrypts them if needed [src/helpers/environment.js:138]().

### safeStorage Fallback
If the native `@napi-rs/keyring` fails to load or the OS keychain is unavailable, the system sets its internal mode to `safeStorage` [src/helpers/secretCrypto.js:98](). In this mode, `secretCrypto` bypasses the custom AES-256-GCM implementation and uses Electron's `safeStorage.encryptString()` and `safeStorage.decryptString()` directly [src/helpers/secretCrypto.js:114, 135]().

Sources:
- `src/helpers/secretCrypto.js:118-140`
- `src/helpers/secretCrypto.js:87-99`
- `src/helpers/tokenStore.js:21-24`
- `src/helpers/environment.js:100-108`
- `src/helpers/environment.js:110-111`
- `src/helpers/environment.js:138`
- `src/helpers/environment.js:180-202`
- `src/helpers/environment.js:204-209`
- `src/helpers/environment.js:212`

---

# Page: Network Security and Allowlist

# Network Security and Allowlist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LOCAL_WHISPER_SETUP.md](LOCAL_WHISPER_SETUP.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/network-allowlist.md](docs/network-allowlist.md)
- [src/components/MeetingRecordingMount.tsx](src/components/MeetingRecordingMount.tsx)
- [src/stores/meetingRecordingStore.ts](src/stores/meetingRecordingStore.ts)
- [src/utils/urlUtils.ts](src/utils/urlUtils.ts)
- [test/helpers/secureEndpoint.test.js](test/helpers/secureEndpoint.test.js)

</details>



OpenWhispr is designed as a privacy-first application that prioritizes local processing. However, to provide cloud transcription, AI reasoning, model updates, and synchronization, the application must communicate with specific external services. This page documents the network architecture, the list of authorized outbound hosts, TLS requirements, and proxy support.

## Outbound Host Allowlist

OpenWhispr maintains a strict set of outbound destinations. Organizations with restrictive firewalls should allowlist the following domains to ensure full functionality. All connections are client-initiated over TLS. No inbound ports are required.

### Required by Default

These hosts are contacted by every install using OpenWhispr Cloud (the default after onboarding).

| Host | Protocol | Port | Purpose |
| :--- | :--- | :--- | :--- |
| `api.openwhispr.com` | HTTPS | 443 | Cloud API: transcription, sync, agent reasoning, settings, usage. |
| `auth.openwhispr.com` | HTTPS | 443 | Account sign-in and session refresh (Better Auth). |
| `github.com`, `objects.githubusercontent.com` | HTTPS | 443 | Application auto-update (release artifacts via electron-updater, GitHub provider). |

### Required for Streaming Transcription

OpenWhispr Cloud routes streaming sessions through one of three providers. Allowlist all three unless a specific provider is pinned in configuration.

| Host | Protocol | Port | Purpose |
| :--- | :--- | :--- | :--- |
| `api.deepgram.com` | WSS | 443 | Deepgram streaming transcription. |
| `api.openai.com` | WSS, HTTPS | 443 | OpenAI Realtime streaming transcription. |
| `streaming.assemblyai.com` | WSS, HTTPS | 443 | AssemblyAI streaming transcription. Token endpoint is HTTPS; live session is WSS. |

### Required for Local Model Downloads

Contacted only when a user opts into a local model (Whisper, Parakeet, or a local GGUF reasoning model). Not required for cloud-only installs.

| Host | Protocol | Port | Purpose |
| :--- | :--- | :--- | :--- |
| `huggingface.co` | HTTPS | 443 | Whisper GGML, Parakeet, GGUF, and embedding model downloads. |
| `cdn-lfs.huggingface.co`, `cdn-lfs-us-1.huggingface.co` | HTTPS | 443 | HuggingFace large-file CDN (LFS-backed model files). |
| `github.com`, `objects.githubusercontent.com` | HTTPS | 443 | sherpa-onnx, llama.cpp, whisper.cpp, and Qdrant binaries (GitHub releases). |

### Required for Google Calendar (Optional Feature)

Contacted only if the user connects Google Calendar in settings.

| Host | Protocol | Port | Purpose |
| :--- | :--- | :--- | :--- |
| `accounts.google.com` | HTTPS | 443 | OAuth authorization. |
| `oauth2.googleapis.com` | HTTPS | 443 | OAuth token exchange and revoke. |
| `www.googleapis.com` | HTTPS | 443 | Calendar event and calendar list reads. |
| `openwhispr.com` | HTTPS | 443 | OAuth desktop callback redirect (`/auth/desktop-callback`). |

### Required for URL Audio Import (Optional Feature)

Contacted only when a user pastes a URL into the Upload view to download and transcribe its audio. Downloads are HTTPS-only and hosts resolving to private/internal addresses are rejected.

| Host | Protocol | Port | Purpose |
| :--- | :--- | :--- | :--- |
| `www.youtube.com`, `youtube.com`, `youtu.be`, `m.youtube.com`, `music.youtube.com` | HTTPS | 443 | YouTube page/metadata fetch for pasted YouTube links (bundled yt-dlp). |
| `*.googlevideo.com` | HTTPS | 443 | YouTube media CDN — the actual audio stream download. |
| _User-pasted hosts_ | HTTPS | 443 | Direct audio/video URL imports contact whatever public host the user pastes. |

### BYOK Provider Hosts (Only if Configured)

Required only when a user configures their own API key for the corresponding provider. Skip any provider not in use.

| Host | Protocol | Port | Used when |
| :--- | :--- | :--- | :--- |
| `api.openai.com` | HTTPS | 443 | OpenAI API key configured (transcription or reasoning). |
| `*.cognitiveservices.azure.com`, `*.openai.azure.com`, `*.services.ai.azure.com` | HTTPS | 443 | Azure AI Foundry / Azure OpenAI speech-to-text configured (custom transcription provider pointed at your own Azure resource endpoint). |
| `api.anthropic.com` | HTTPS | 443 | Anthropic API key configured. |
| `generativelanguage.googleapis.com` | HTTPS | 443 | Google Gemini API key configured. |
| `api.groq.com` | HTTPS | 443 | Groq API key configured. |
| `api.mistral.ai` | HTTPS | 443 | Mistral API key configured. |

Sources: [docs/network-allowlist.md:8-73]()

## Network Architecture and Data Flow

OpenWhispr uses Electron's `net` module and `fetch` API for network requests. Cloud transcription and reasoning services utilize standardized URL builders to ensure compatibility across different providers.

### Transcription Data Flow (Cloud Mode)
The following diagram illustrates how audio data moves from the local device to cloud providers.

**Title: Cloud Transcription Network Flow**
```mermaid
graph TD
    subgraph "Renderer Process (React)"
        A["useAudioRecording.ts"] -->|Blob| B["MediaRecorder"]
    end

    subgraph "Main Process (Node.js/Electron)"
        C["ipcHandlers.ts"] -->|Stream| D["net.fetch"]
        E["EnvironmentManager"] -->|API Key| D
    end

    subgraph "External Network"
        D -->|"POST /audio/transcriptions"| F["api.openwhispr.com"]
        D -->|"POST /v1/audio/transcriptions"| G["api.openai.com"]
    end

    B -->|IPC| C
```
Sources: [docs/network-allowlist.md:13-16]()

## Security Requirements

### TLS and HTTPS
OpenWhispr enforces secure connections for all remote reasoning and transcription providers.
*   **Mandatory HTTPS**: All custom cloud endpoints must use HTTPS. The `isSecureHttpEndpoint` function [src/utils/urlUtils.ts:50-60]() validates that a URL uses `https:` protocol or is an `http:` URL pointing to a private host.
*   **Local Network Exception**: Plaintext HTTP is permitted only for local network inference (e.g., a local `llama-server` or `whisper-server` running on a different machine in the LAN) [src/utils/urlUtils.ts:50-60](). The `isPrivateHost` function [src/utils/urlUtils.ts:20-48]() identifies private IP ranges (e.g., `127.0.0.1`, `10.0.0.0/8`, `192.168.0.0/16`, `172.16.0.0/12`, `100.64.0.0/10` CGNAT, `169.254.0.0/16` link-local, IPv6 link-local/ULA, and `.local`/`.ts.net` hostnames).
*   **Public DNS names resembling private IPs**: Public DNS names that resemble private IP prefixes (e.g., `127.example.com`) still require HTTPS, as `isPrivateHost` only applies to literal IPv4 addresses or specific reserved hostnames [test/helpers/secureEndpoint.test.js:26-38]().

**Title: Secure HTTP Endpoint Validation**
```mermaid
graph TD
    U[("URL Input")] --> P{{"new URL(url)"}}
    P -- "Parsed URL" --> S{{"parsed.protocol === 'https:'"}}
    S -- "True" --> V[("Valid (Secure)")]
    S -- "False" --> H{{"parsed.protocol === 'http:'"}}
    H -- "True" --> I{{"isPrivateHost(parsed.hostname)"}}
    I -- "True" --> V
    I -- "False" --> X[("Invalid (Insecure)")]
    H -- "False" --> X
    P -- "Error" --> X
```
Sources: [src/utils/urlUtils.ts:50-60](), [src/utils/urlUtils.ts:20-48](), [test/helpers/secureEndpoint.test.js:9-14](), [test/helpers/secureEndpoint.test.js:16-24](), [test/helpers/secureEndpoint.test.js:26-38](), [test/helpers/secureEndpoint.test.js:40-46](), [test/helpers/secureEndpoint.test.js:48-55](), [test/helpers/secureEndpoint.test.js:57-62](), [test/helpers/secureEndpoint.test.js:64-71](), [test/helpers/secureEndpoint.test.js:73-85](), [test/helpers/secureEndpoint.test.js:87-95](), [test/helpers/secureEndpoint.test.js:97-102](), [test/helpers/secureEndpoint.test.js:104-112]()

### Proxy Support
OpenWhispr inherits proxy settings from the operating system via Electron's underlying Chromium network stack.
*   **System Proxy**: If a system-wide proxy is configured (PAC files, manual proxy), the `net.fetch` calls will automatically route through it.
*   **Environment Variables**: The application respects `HTTP_PROXY`, `HTTPS_PROXY`, and `NO_PROXY` environment variables.

### Request Normalization
The `buildAzureTranscriptionUrl` function [src/utils/urlUtils.ts:89-116]() handles specific endpoint formatting for Azure OpenAI, ensuring that the correct path and API version are used, especially when a user provides a base URL without the full transcription path.

**Title: Azure Transcription URL Construction**
```mermaid
graph TD
    B[("Base URL")] --> P{{"new URL(base)"}}
    D[("Deployment Name")]
    A[("API Version (Optional)")]

    P -- "Parsed URL" --> C{{"Path contains /audio/(transcriptions|translations)?"}}
    C -- "True" --> R[("Return original URL")]
    C -- "False" --> E{{"Deployment name is empty?"}}
    E -- "True" --> N[("Return null")]
    E -- "False" --> V{{"Resolve API Version"}}
    V --> F[("Construct Azure-specific URL")]
    F --> O[("Output Azure Transcription URL")]

    P -- "Error" --> N
```
Sources: [src/utils/urlUtils.ts:89-116]()

## Local Network Integration (LAN)

For users running self-hosted AI models, the `lanProvider` allows routing reasoning requests to local IP addresses.

*   **Implementation**: The `lanProvider` uses `settings.cleanupRemoteUrl` to resolve the target.
*   **Authentication**: Supports `customApiKey` for local instances requiring bearer tokens (e.g., LocalAI, vLLM).
*   **Endpoint Construction**: Automatically appends `/chat/completions` to the provided base URL using `buildApiUrl`.

## Firewall Configuration Guide

To secure a workstation while allowing OpenWhispr to function, apply the following rules:

1.  **Outbound TCP 443**: Allow to `*.openwhispr.com`, `api.openai.com`, `api.anthropic.com`, `generativelanguage.googleapis.com`, `api.groq.com`, `api.mistral.ai`, `api.deepgram.com`, `streaming.assemblyai.com`, `*.cognitiveservices.azure.com`, `*.openai.azure.com`, `*.services.ai.azure.com`, `accounts.google.com`, `oauth2.googleapis.com`, `www.googleapis.com`, `www.youtube.com`, `youtube.com`, `youtu.be`, `m.youtube.com`, `music.youtube.com`, `*.googlevideo.com`, and any user-pasted hosts for URL audio import.
2.  **Outbound TCP 443 (Updates/Models)**: Allow to `github.com`, `objects.githubusercontent.com`, `huggingface.co`, `cdn-lfs.huggingface.co`, `cdn-lfs-us-1.huggingface.co`.
3.  **Local Loopback**: OpenWhispr requires access to `127.0.0.1` for internal communication between the Electron main process and sidecar binaries like `whisper-server` or `llama-server`.

Sources: [docs/network-allowlist.md:8-73](), [LOCAL_WHISPER_SETUP.md:38-40](), [TROUBLESHOOTING.md:156-159]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [preload.js](preload.js)
- [src/components/SettingsPage.tsx](src/components/SettingsPage.tsx)
- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/helpers/ipcHandlers.js](src/helpers/ipcHandlers.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)
- [src/types/electron.ts](src/types/electron.ts)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within OpenWhispr. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of core systems.

## Core Concepts

### Manager System
The "Manager" pattern is the primary architectural unit in the Electron main process. Each manager is a singleton class responsible for a specific domain (e.g., `WhisperManager`, `DatabaseManager`, `AudioManager`). They handle process lifecycles, hardware interaction, and state persistence.
*   **Implementation:** Managers are initialized in the main process and exposed to the renderer via IPC handlers.
*   **Sources:** [src/helpers/ipcHandlers.js:1-17](), [package.json:5-5]()

### Reasoning Route
A decision logic used by the `AudioManager` to determine if a transcription should be post-processed by an LLM (Cleanup) or sent to a specialized agent (Voice Agent).
*   **Key Function:** `resolveDictationRouteKind` [src/helpers/audioManager.js:81-84]()
*   **Data Flow:**
    1.  Transcription text is received from the STT engine.
    2.  `detectAgentName` [src/helpers/audioManager.js:79-79]() checks for trigger keywords.
    3.  If triggered, the route is set to `kind: "agent"`, routing to `dictationAgentModel`.
    4.  Otherwise, if `useCleanupModel` is enabled, the route is `kind: "cleanup"`.
*   **Sources:** [src/helpers/audioManager.js:79-84](), [src/services/ReasoningService.ts:1-10]()

## Transcription Jargon

### VAD (Voice Activity Detection)
The system used to detect when a human is speaking versus silence or background noise. OpenWhispr uses **Silero VAD** to gate the local Whisper engine, preventing the model from processing "hallucinated" text during silence.
*   **Implementation:** The binary `ggml-silero-v5.1.2.bin` is downloaded and resolved through `WhisperManager`.
*   **Configuration:** `DEFAULT_WHISPER_VAD_CONFIG` [src/helpers/ipcHandlers.js:120-123]() and `sanitizeWhisperVadConfig`.
*   **Sources:** [src/helpers/ipcHandlers.js:120-123](), [package.json:71-71]()

### BYOK (Bring Your Own Key)
A mode where the user provides their own API keys for providers like OpenAI, Groq, or Mistral instead of using the managed OpenWhispr Cloud service.
*   **Implementation:** Handled via `ReasoningService` and `AudioManager`. The `BYOK_KEY_BRIDGES` in `preload.js` define the IPC channels for getting and saving these keys.
*   **Key Validation:** `isValidApiKey(key, provider)` (implicitly handled by the provider's API) prevents usage of placeholder strings.
*   **Sources:** [preload.js:7-34](), [src/services/ReasoningService.ts:170-179]()

### Streaming Finalization
The process of closing a real-time WebSocket connection to a provider (AssemblyAI, Deepgram, or OpenAI Realtime) and receiving the final corrected transcript.
*   **Functions:** `finalize()`, `stop()`, `onFinal()` are mapped per provider in `STREAMING_PROVIDERS` (not explicitly shown in provided snippets, but implied by `AssemblyAiStreaming`, `DeepgramStreaming`, `OpenAIRealtimeStreaming` in `ipcHandlers.js`).
*   **Sources:** [src/helpers/ipcHandlers.js:60-64]()

## Technical Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **PCM16** | Pulse Code Modulation, 16-bit. The standard raw audio format used for local inference and downsampling. | [src/utils/audioUtils.js:2-2]() |
| **GGUF** | The file format used for local LLM models (llama.cpp) and Whisper models. | [package.json:53-53]() |
| **Thinking Suppression** | Logic to hide `<think>` tags or internal reasoning tokens from the user UI during LLM streaming. | [src/services/ReasoningService.ts:35-35]() |
| **IPC Bridge** | The `electronAPI` object exposed to the frontend via `contextBridge` to call backend functions. | [preload.js:63-136]() |
| **Semantic Reindexing** | The process of generating vector embeddings for all notes and storing them in Qdrant for similarity search. | [package.json:68-68]() |
| **Diarization** | The process of partitioning an audio stream into homogeneous segments according to the speaker identity. | [src/types/electron.ts:217-217](), [src/helpers/ipcHandlers.js:93-93]() |
| **InferenceMode** | Defines the routing strategy for AI model inference, such as `openwhispr`, `providers`, `local`, `self-hosted`, or `enterprise`. | [src/types/electron.ts:12-12](), [src/services/ReasoningService.ts:83-92]() |
| **PolicyFailureMetadata** | An interface describing errors related to policy enforcement, including error messages, codes, and minimum app versions. | [src/types/electron.ts:18-24]() |
| **TranscriptionErrorCode** | A union type defining various error codes that can occur during transcription, such as `TIMEOUT`, `NETWORK`, `API_KEY_MISSING`, etc. | [src/types/electron.ts:61-73]() |

## System Architecture Diagrams

### Natural Language to Code: Transcription Pipeline
This diagram bridges the user's voice command to the specific code entities that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Hey Agent, take a note...'"]
    end

    subgraph "Code Entity Space (Renderer)"
        B["useAudioRecording.js"]
        C["AudioManager.js"]
    end

    subgraph "Code Entity Space (Main Process)"
        D["ipcHandlers.js: 'db-save-transcription'"]
        E["WhisperManager (local)"]
        F["Cloud Transcription Service"]
    end

    A --> B[src/hooks/useAudioRecording.js:38-41]()
    B -- "startRecording()" --> C[src/helpers/audioManager.js:111-111]()
    C -- "ipcRenderer.invoke('db-save-transcription')" --> D[preload.js:125-126]()
    C -- "transcribeWithTinfoil()" --> F[src/helpers/ipcHandlers.js:71-71]()
    C -- "transcribeWithGemini()" --> F[src/helpers/ipcHandlers.js:72-72]()
    C -- "whisper.transcribe()" --> E
```
**Sources:** [src/hooks/useAudioRecording.js:38-41](), [src/helpers/audioManager.js:111-111](), [preload.js:125-126](), [src/helpers/ipcHandlers.js:71-72]()

### Natural Language to Code: Reasoning & Actions
How a transcript is transformed into an "Action" or "Enhanced Note" via the Reasoning Service.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Raw Transcript Text"]
    end

    subgraph "Code Entity Space"
        RS["ReasoningService.ts"]
        AM["AudioManager.js: resolveDictationRouteKind"]
        SS["settingsStore.js: getEffectiveCleanupModel"]
        DB["preload.js: saveNote"]
    end

    Input --> AM[src/helpers/audioManager.js:81-84]()
    AM -- "Check Settings" --> SS[src/stores/settingsStore.js:45-46]()
    AM -- "Request AI" --> RS[src/services/ReasoningService.ts:104-104]()
    RS -- "Processed Content" --> DB[preload.js:137-138]()
```
**Sources:** [src/helpers/audioManager.js:81-84](), [src/services/ReasoningService.ts:104-104](), [src/stores/settingsStore.js:45-46](), [preload.js:137-138]()

## Security & Persistence

### Master Key
A 32-byte encryption key used to secure user API keys. It is stored in the OS-native keyring (Keychain, Credential Manager, or libsecret).
*   **Library:** `@napi-rs/keyring` [package.json:27-27]()
*   **Encryption:** AES-256-GCM.
*   **Sources:** [package.json:27-27]()

### Triple-Storage Pattern
The strategy for persisting sensitive data across the application:
1.  **OS Keyring:** Stores the Master Key via `@napi-rs/keyring`.
2.  **SQLite:** Stores transcriptions, notes, and folders via `DatabaseManager`.
3.  **Local Storage / .env:** Stores non-sensitive application settings and isolated environment variables.
*   **Sources:** [src/helpers/ipcHandlers.js:13-13](), [src/types/electron.ts:125-128]()

## Build & Environment Symbols

*   **`ASAR`**: Electron Archive format. Native binaries must be unpacked from ASAR to execute correctly. [package.json:31-31]()
*   **`OZONE_PLATFORM`**: Used on Linux to force X11/XWayland for transparent window support.
*   **`Vite`**: The build tool and dev server used for the React renderer process. [package.json:30-30]()
*   **`electron-builder`**: The tool used to package the application for distribution across macOS, Windows, and Linux. [package.json:32-32]()
*   **`concurrently`**: Used to run both the Electron main process and Vite dev server during development. [package.json:26-26]()

**Sources:** [package.json:26-32]()