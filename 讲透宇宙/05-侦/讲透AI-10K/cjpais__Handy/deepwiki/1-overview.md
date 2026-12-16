<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)

</details>



## Purpose and Scope

This document provides a high-level introduction to Handy, a free and open-source desktop application for offline speech-to-text transcription. It covers the application's core purpose, key features, architectural approach, and primary subsystems.

**Scope**: This overview focuses on system-level architecture and component relationships. For detailed information about repository layout and project conventions, see the child pages below:
- Repository organization: see [Repository Layout](#1.1)
- Contribution workflow and developer guidance: see [Contributing and Project Conventions](#1.2)

Sources: [README.md:1-34](), [src-tauri/Cargo.toml:1-8]()

---

## What is Handy?

Handy is a privacy-focused desktop application that transcribes speech to text entirely offline, without sending audio to cloud services. Users activate transcription via a configurable keyboard shortcut, speak while recording, and receive transcribed text automatically pasted into their active application.

**Key Characteristics**:
- **Offline-first**: All audio processing and ML inference occurs locally [README.md:27-27]().
- **Cross-platform**: Supports macOS, Windows, and Linux [README.md:33-33]().
- **Open source**: MIT licensed with a focus on extensibility [README.md:12-19](), [src-tauri/Cargo.toml:7-7]().
- **Model flexibility**: Supports multiple model families including Whisper and Parakeet [README.md:30-32]().

Sources: [README.md:1-34](), [src-tauri/Cargo.toml:1-8]()

---

## Core Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Voice Activity Detection (VAD)** | Automatically filters silence from recordings | Silero VAD via `earshot` [README.md:29-29](), [src-tauri/Cargo.toml:55-55]() |
| **Multiple Model Support** | Whisper (GGUF), Parakeet, Moonshine, SenseVoice | `transcribe-cpp` [src-tauri/Cargo.toml:79-84]() |
| **GPU Acceleration** | Hardware acceleration (Metal, Vulkan) | `transcribe-cpp` features [src-tauri/Cargo.toml:139-158]() |
| **Global Shortcuts** | System-wide hotkeys for recording control | `tauri-plugin-global-shortcut` or `handy-keys` [src-tauri/Cargo.toml:85-85](), [src-tauri/Cargo.toml:101-101]() |
| **Transcription History** | SQLite-backed storage of transcripts and audio | `rusqlite` [src-tauri/Cargo.toml:76-76]() |

Sources: [README.md:20-34](), [src-tauri/Cargo.toml:31-171]()

---

## High-Level Architecture

Handy follows a clear separation between frontend (UI/settings) and backend (system integration/ML inference), communicating via Tauri's IPC bridge. The backend implements a **Manager Pattern** where core functionality is encapsulated in dedicated managers initialized at startup.

Diagram: High-Level System Architecture
```mermaid
graph TB
    subgraph "FrontendLayer"
        AppTSX["App.tsx"]
        SettingsStore["useSettingsStore"]
    end
    
    subgraph "TauriIPCBridge"
        MainRS["main.rs"]
    end
    
    subgraph "BackendCore"
        subgraph "ManagerLayer"
            ARM["AudioRecordingManager"]
            MM["ModelManager"]
            TM["TranscriptionManager"]
            HM["HistoryManager"]
        end
    end
    
    subgraph "ProcessingPipeline"
        VAD["earshot"]
        Engines["transcribe-cpp"]
    end
    
    SettingsStore --> AppTSX
    AppTSX --> MainRS
    
    MainRS --> ARM
    MainRS --> MM
    MainRS --> TM
    MainRS --> HM
    
    ARM --> VAD
    TM --> Engines
    TM --> MM
```

Sources: [src-tauri/Cargo.toml:31-102](), [src/App.tsx:1-36](), [src-tauri/src/main.rs:1-30](), [AGENTS.md:52-100]()

---

## Technology Stack

### Frontend
- **Framework**: React 18 (`react`) [package.json:46-46]()
- **Language**: TypeScript [package.json:70-70]()
- **Build Tool**: Vite / Bun [package.json:7-9](), [src-tauri/tauri.conf.json:6-11]()
- **State Management**: Zustand (`zustand`) [package.json:54-54]()
- **Styling**: Tailwind CSS [package.json:51-51]()
- **I18n**: i18next (`i18next`) [package.json:43-43]()

### Backend
- **Framework**: Tauri 2.x (`tauri`) [src-tauri/Cargo.toml:32-37]()
- **Language**: Rust (Edition 2021) [src-tauri/Cargo.toml:6-6]()
- **Audio I/O & Sinks**: `handy-recorder` / `rodio` [src-tauri/Cargo.toml:58-64]()
- **ML Inference**: `transcribe-cpp` [src-tauri/Cargo.toml:79-84]()
- **Database**: `rusqlite` [src-tauri/Cargo.toml:76-76]()
- **Shortcuts**: `handy-keys` [src-tauri/Cargo.toml:85-85]()

Sources: [package.json:28-55](), [src-tauri/Cargo.toml:27-95]()

---

## 1.1. Repository Layout

The codebase is organized into distinct subdirectories separating the React frontend (`src/`), the Rust Tauri backend (`src-tauri/`), packaging and helper scripts (`scripts/`), Nix configurations (`nix/`, `flake.nix`), and CI workflows (`.github/`). Newcomers can quickly locate subsystem code by targeting these primary directories.

For details, see [Repository Layout](#1.1).

Sources: [AGENTS.md:52-90]()

---

## 1.2. Contributing and Project Conventions

Contributions follow established workflows enforced by automated formatting, linting checks, and agent guidance documents (`AGENTS.md`). Developers are expected to run validation checks (`bun run lint`, `bun run format:check`, `cargo fmt`) prior to submitting pull requests.

For details, see [Contributing and Project Conventions](#1.2).

Sources: [AGENTS.md:32-42](), [package.json:11-16]()

---

