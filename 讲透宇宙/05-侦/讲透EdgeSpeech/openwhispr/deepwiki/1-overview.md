<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 1 Overview · fetched 2026-11-25 -->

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

