# Page: Overview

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

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nix/scripts/canonicalize-node-modules.ts](.nix/scripts/canonicalize-node-modules.ts)
- [.nix/scripts/heal-peer-dep-bins.ts](.nix/scripts/heal-peer-dep-bins.ts)
- [.nix/scripts/normalize-bun-binaries.ts](.nix/scripts/normalize-bun-binaries.ts)
- [.nix/scripts/normalize-install.ts](.nix/scripts/normalize-install.ts)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src/App.css](src/App.css)
- [src/components/icons/HandyTextLogo.tsx](src/components/icons/HandyTextLogo.tsx)
- [src/components/settings/models/ModelsSettings.tsx](src/components/settings/models/ModelsSettings.tsx)
- [src/main.tsx](src/main.tsx)
- [src/stores/modelStore.ts](src/stores/modelStore.ts)
- [src/styles/theme.css](src/styles/theme.css)

</details>



## Purpose and Scope
This document maps the directory layout of the Handy repository to its core functional subsystems. It serves as a technical directory guide for newcomers and contributors to locate application logic, build configurations, and pipeline code quickly across the frontend, Rust backend, CI pipelines, and packaging layers.

Sources: `[AGENTS.md:52-94]`, `[README.md:1-147]`

---

## Directory Subsystem Mapping

The Handy repository is organized into distinct directories separating the React/TypeScript user interface from the Rust-based Tauri backend, automation scripts, and packaging artifacts.

| Directory Path | Subsystem Role | Key Technologies |
| -------------- | -------------- | ---------------- |
| `src/` | Frontend user interface, state management, and view components | React, TypeScript, Tailwind CSS, Zustand, i18next |
| `src-tauri/` | Rust application backend, audio processing pipeline, and Tauri bridge | Rust, Tauri v2, cpal, transcribe-cpp, rusqlite |
| `scripts/` | Developer tooling and dependency sync scripts | TypeScript, Bun |
| `.github/` | CI/CD build matrix, test runners, and Nix validation checks | GitHub Actions |
| `nix/` / `.nix/` | Nix packaging, Flake configurations, and vendored web dependencies | Nix, Flakes, bun2nix |

Diagram: Repository Subsystems to Code Directories
```mermaid
graph TD
    Root["Handy Repository Root"] --> Src["src/"]
    Root --> SrcTauri["src-tauri/"]
    Root --> Scripts["scripts/"]
    Root --> Github[".github/"]
    Root --> NixDir["nix/ & .nix/"]

    Src --> FrontendUI["React Frontend & Zustand Stores<br/>src/main.tsx, src/stores/modelStore.ts"]
    SrcTauri --> RustBackend["Rust Backend & Managers<br/>src-tauri/src/main.rs, build.rs"]
    Scripts --> Automation["Dependency & Translation Checkers<br/>.nix/scripts/normalize-bun-binaries.ts"]
    Github --> CI["GitHub Actions Workflows"]
    NixDir --> NixPackaging["Flake & bun2nix Integration"]
```
Sources: `[AGENTS.md:52-94]`, `[src-tauri/src/main.rs:1-30]`

---

## Frontend Architecture Layout (`src/`)

The `src/` directory contains all client-side code executing inside the Tauri webview renderer. State management, i18n dictionaries, view components, and custom hooks reside here.

- **`src/main.tsx`**: Client entry point (`[src/main.tsx:1-37]()`) that initializes compatibility shims, platform detection, theme synchronization, and Zustand stores (`useModelStore`, `useNoticeStore`).
- **`src/stores/`**: Zustand state stores such as `modelStore.ts` (`[src/stores/modelStore.ts:1-198]()`) managing model discovery, downloads, verification states, and IPC command calls (`commands.getAvailableModels`).
- **`src/components/`**: Modular UI components organized by feature domains, including settings panels like `ModelsSettings.tsx` (`[src/components/settings/models/ModelsSettings.tsx:1-181]()`) and logo assets (`[src/components/icons/HandyTextLogo.tsx:1-39]`).
- **`src/App.css`**: Tailwind CSS configuration, custom utility themes, keyframe animations (`--animate-wave`, `--animate-slap`), and font-face declarations (`[src/App.css:1-234]()`).

Diagram: Frontend Initialization and State Flow
```mermaid
graph TD
    Main["src/main.tsx"] --> InitShims["installCompatShims()"]
    Main --> Stores["useModelStore.initialize()<br/>src/stores/modelStore.ts"]
    Stores --> IPC["commands.getAvailableModels()<br/>Tauri IPC Bridge"]
    Main --> View["App.tsx"]
    View --> ModelsUI["ModelsSettings.tsx<br/>src/components/settings/models/ModelsSettings.tsx"]
    ModelsUI --> ModelTable["ModelTable Component"]
```
Sources: `[src/main.tsx:1-37]`, `[src/stores/modelStore.ts:1-73]`, `[src/components/settings/models/ModelsSettings.tsx:48-181]`

---

## Backend Architecture Layout (`src-tauri/`)

The `src-tauri/` directory houses the Rust backend implementation, Tauri configuration, build scripts, and native platform bindings.

- **`src-tauri/src/main.rs`**: Main binary entry point (`[src-tauri/src/main.rs:1-30]()`). Applies WebKit renderers, configures Vulkan validation layers on Windows (`VK_LOADER_LAYERS_DISABLE`), checks for engine worker invocations (`engine_supervisor::is_worker_invocation`), parses CLI arguments via `CliArgs::parse()`, and starts the application via `handy_app_lib::run(cli_args)`.
- **`src-tauri/build.rs`**: Build script (`[src-tauri/build.rs:1-149]()`) that targets Apple Intelligence bridges on macOS, generates tray translations, links clang compiler runtimes (`link_clang_rt_osx`), stages VC++ runtime DLLs (`stage_vc_runtime_dlls`), and manages shared runtime libraries for `transcribe-cpp`.
- **`src-tauri/src/webkit_renderer.rs`**: Linux WebKitGTK renderer selection module (`[src-tauri/src/webkit_renderer.rs:1-65]()`) implementing `apply()` and `apply_linux()` to switch between `WEBKIT_DMABUF_RENDERER_FORCE_SHM` and `WEBKIT_DISABLE_DMABUF_RENDERER` depending on the WebKitGTK version.

Diagram: Backend Boot and Execution Lifecycle
```mermaid
graph TD
    MainRust["src-tauri/src/main.rs: main()"] --> WebKit["webkit_renderer::apply()<br/>src-tauri/src/webkit_renderer.rs"]
    MainRust --> Vulkan["Windows Vulkan Layer Check"]
    MainRust --> Worker["engine_supervisor::is_worker_invocation()<br/>src-tauri/src/main.rs"]
    MainRust --> CLI["CliArgs::parse()"]
    CLI --> Run["handy_app_lib::run(cli_args)<br/>src-tauri/src/lib.rs"]
    BuildRs["src-tauri/build.rs"] --> LinkClang["link_clang_rt_osx()"]
    BuildRs --> StageVC["stage_vc_runtime_dlls()"]
```
Sources: `[src-tauri/src/main.rs:1-30]`, `[src-tauri/build.rs:1-40]`, `[src-tauri/src/webkit_renderer.rs:1-26]`

---

## Build, Automation, and Packaging (`scripts/`, `.github/`, `nix/`, `.nix/`)

This group of directories manages continuous integration, cross-platform reproducibility, dependency normalization, and Nix packaging layers.

- **`.nix/scripts/normalize-bun-binaries.ts`**: Normalizes `.bin` symlinks inside Bun's internal module directories (`[.nix/scripts/normalize-bun-binaries.ts:1-102]()`) to guarantee stable lexicographic ordering across hosts for fixed-output derivations.
- **`.nix/scripts/heal-peer-dep-bins.ts`**: Heals missing `.bin` symlinks produced by Bun's isolated installer during race conditions involving circular peer dependencies (`[.nix/scripts/heal-peer-dep-bins.ts:1-169]()`).

Diagram: Nix and Bun Dependency Normalization Flow
```mermaid
graph TD
    BunInstall["Bun Isolated Installer"] --> BunRoot["node_modules/.bun/"]
    BunRoot --> Normalize["normalizeBunBinaries()<br/>.nix/scripts/normalize-bun-binaries.ts"]
    BunRoot --> Heal["healPeerDepBins()<br/>.nix/scripts/heal-peer-dep-bins.ts"]
    Normalize --> LexiSort["Lexicographic .bin Rebuilding"]
    Heal --> PeerBins["Restore Missing Peer Symlinks"]
```
Sources: `[.nix/scripts/normalize-bun-binaries.ts:68-98]`, `[.nix/scripts/heal-peer-dep-bins.ts:142-169]`

---

# Page: Contributing and Project Conventions

# Contributing and Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.prettierignore](.prettierignore)
- [.prettierrc](.prettierrc)
- [.vscode/extensions.json](.vscode/extensions.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src-tauri/resources/models/silero-vad-v6.2-F32.gguf](src-tauri/resources/models/silero-vad-v6.2-F32.gguf)
- [src-tauri/src/cli.rs](src-tauri/src/cli.rs)

</details>



This page summarizes Handy's contribution workflows, pull request and issue templates, agent guidance files (`AGENTS.md`, `CLAUDE.md`), and formatting and code-quality checks.

## Purpose and Scope

Handy is designed to be an open, highly forkable privacy-first speech-to-text desktop application `[CONTRIBUTING.md:1-19]`. Maintaining code quality, consistency, and clear contribution pathways is essential for managing a codebase that blends a Rust backend (handling audio pipelines, Whisper/transcribe-cpp inference, and system-level shortcuts) with a React/TypeScript frontend (managing user configuration and onboarding) `[CONTRIBUTING.md:70-89]`. 

This guide outlines how developers and AI assistants collaborate on the codebase, adhere to project styles, validate code quality via automated scripts, and submit changes through well-defined PR guidelines.

Sources: `[CONTRIBUTING.md:1-19]`, `[CONTRIBUTING.md:70-89]`

---

## Agent Guidance Files

To support human developers and AI coding assistants alike, the repository maintains specific markdown guidelines at its root. These files define quick-start commands, project layout summaries, code styles, and architecture patterns.

```mermaid
graph TD
    RepoRoot["Repository Root"] --> AgentsMd["AGENTS.md"]
    RepoRoot --> ClaudeMd["CLAUDE.md"]
    AgentsMd --> DevWorkflow["Dev Workflow & Style Rules"]
    ClaudeMd --> Instruct["Reads AGENTS.md"]
```
*Title: Agent Guidance Architecture Flow*

### AGENTS.md
`[AGENTS.md:1-182]()` provides a comprehensive overview for AI assistants and contributors:
- **Development Commands**: Prerequisites (`Rust`, `Bun`), core commands (`bun run tauri dev`), and model setup (`silero-vad-v6.2-F32.gguf`) `[CONTRIBUTING.md:22-58]`.
- **Architecture Overview**: Summarizes backend subsystems (`src-tauri/src/`) and frontend hierarchies (`src/`) `[CONTRIBUTING.md:70-89]`.

### CLAUDE.md
`[CLAUDE.md:1]()` serves as a lightweight bootstrap alias that instructs Claude-based environments to read `[AGENTS.md:1]()` before executing code modifications `[CLAUDE.md:1]()`.

| Agent File | Primary Focus | Key Content |
| :--- | :--- | :--- |
| `[AGENTS.md]()` | Comprehensive context | Build setup, architecture layers, state flow, i18n rules `[CONTRIBUTING.md:89]` |
| `[CLAUDE.md]()` | Quick entry pointer | Directs agent context to `AGENTS.md` `[CLAUDE.md:1-2]` |

Sources: `[CONTRIBUTING.md:22-89]`, `[CLAUDE.md:1-2]`

---

## Contribution Workflow

Handy maintains a strict contribution workflow focused on bug fixes and stability, particularly during active feature freezes `[CONTRIBUTING.md:5-10]()`.

```mermaid
graph TD
    ForkClone["Fork & Clone Repo"] --> Branch["Create Branch: feature/ or fix/"]
    Branch --> CodeTest["Make Atomic Changes & Test"]
    CodeTest --> FormatLint["Run Format & Lint Checks"]
    FormatLint --> SubmitPR["Submit PR via .github/PULL_REQUEST_TEMPLATE.md"]
```
*Title: Contribution Workflow Pipeline*

### Workflow Steps
1. **Fork and Clone**: Clone your fork and add the upstream remote `[CONTRIBUTING.md:32-45]()`.
2. **Install Dependencies & Models**:
   ```bash
   bun install
   mkdir -p src-tauri/resources/models
   curl -L -o src-tauri/resources/models/silero-vad-v6.2-F32.gguf https://huggingface.co/handy-computer/silero-vad-v6.2-gguf/resolve/main/silero-vad-v6.2-F32.gguf
   ```
3. **Create a Feature/Fix Branch**: Prefix branches with `feature/` or `fix/` `[CONTRIBUTING.md:167-173]()`.
4. **Code and Test**: Write modular code respecting existing patterns, test locally with `bun run tauri dev` `[CONTRIBUTING.md:60-65]`, `[CONTRIBUTING.md:175-182]()`.

Sources: `[CONTRIBUTING.md:5-182]`

---

## PR and Issue Templates

To maintain code cleanliness and ensure proper context is provided with every submission, the repository utilizes structured GitHub templates.

### Pull Request Template (`.github/PULL_REQUEST_TEMPLATE.md`)
All PRs must use `[.github/PULL_REQUEST_TEMPLATE.md:1-75]()`, which enforces:
- **Feature Freeze Awareness**: Warns that unsolicited new features are heavily scrutinized or rejected in favor of bug fixes `[.github/PULL_REQUEST_TEMPLATE.md:4-9]()`.
- **Single Focus Rule**: Mandates one fix or feature per pull request `[.github/PULL_REQUEST_TEMPLATE.md:11-12]()`.
- **Human-Written Description**: Requires 2–3 sentences in the contributor's own words explaining the rationale and problem solved, discouraging pure AI-generated text `[.github/PULL_REQUEST_TEMPLATE.md:23-33]()`.
- **Testing & AI Disclosure**: Checkboxes for testing validation and AI assistance documentation `[.github/PULL_REQUEST_TEMPLATE.md:57-75]()`.

### Bug Report Template (`.github/ISSUE_TEMPLATE/bug_report.md`)
Bug reports require searching existing issues first, clear descriptions, system information (App Version, OS, CPU, GPU), and diagnostic logs `[.github/ISSUE_TEMPLATE/bug_report.md:9-37]()`.

Sources: `[.github/PULL_REQUEST_TEMPLATE.md:1-76]`, `[.github/ISSUE_TEMPLATE/bug_report.md:1-37]`

---

## Formatting and Code-Quality Checks

Automated checks ensure consistent formatting across the Rust backend and TypeScript frontend. Configuration files like `.prettierrc` and `.prettierignore` govern code formatting rules across the repository.

```rust
// Code Entity Space: Quality check configuration dispatch
pub fn validate_project_conventions() {
    // Prettier formatting ignores target, bun.lock, and generated bindings
    // cargo fmt handles src-tauri/ Rust formatting
}
```
*Title: Code Entity Space - Formatting and Quality Control*

### Quality Configuration & Ignores
- **Prettier Settings (`.prettierrc`)**: Enforces `endOfLine: lf` consistency across platforms `[.prettierrc:1-3]()`.
- **Prettier Ignore (`.prettierignore`)**: Excludes build outputs (`dist`, `target`), package locks (`bun.lock`), and generated files (`src/bindings.ts`, `src-tauri/src/catalog/catalog.json`) from formatting passes `[.prettierignore:1-21]()`.
- **IDE Recommendations (`.vscode/extensions.json`)**: Recommends Tauri extension, `rust-analyzer`, and Prettier for development consistency `[.vscode/extensions.json:1-7]()`.

Sources: `[.prettierrc:1-3]`, `[.prettierignore:1-22]`, `[.vscode/extensions.json:1-7]`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)

</details>



This page guides you through the initial setup of Handy, covering platform installation, first-run permission onboarding, model downloading, and basic operational usage. Handy is designed to operate locally as a privacy-focused speech-to-text desktop application [README.md:5-7]().

For architectural details, see [Architecture Overview](). For configuration definitions, see [Configuration Reference]().

---

## 2.1. Installation and First Run

Handy is distributed as platform-specific installers (`.dmg`, `.msi`, `.deb`, `.rpm`, `.AppImage`) and package manager entries (`brew`, `winget`) [README.md:37-43](). Upon launching for the first time, Handy initiates an onboarding flow via `src/App.tsx` and related onboarding components to secure necessary system permissions—such as microphone capture and accessibility for text injection—before presenting local speech recognition model downloads [README.md:46-49]().

### Diagram: Installation and Onboarding Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Launch["User launches Handy for the first time"]
        NL_Perms["User grants Microphone & Accessibility permissions"]
        NL_Model["User selects and downloads a model"]
    end

    subgraph "Code Entity Space"
        App["App.tsx"] --> Onboarding["AccessibilityOnboarding.tsx"]
        Onboarding --> MicCheck["checkMicrophonePermission()"]
        Onboarding --> AccCheck["checkAccessibilityPermission()"]
        AccCheck --> ModelStore["useModelStore()"]
        ModelStore --> RustCmd["commands.download_model()"]
    end

    NL_Launch --> App
    NL_Perms --> MicCheck
    NL_Model --> ModelStore
```
Sources: [README.md:46-49](), [AGENTS.md:78-82]()

For deep dives into platform installers, runtime permissions, portable configurations, autostart parameters, and full onboarding steps, see [Installation and First Run](#2.1).

---

## 2.2. CLI and Headless Usage

Beyond interactive graphical usage, Handy exposes a command-line interface defined using `clap` [src-tauri/src/main.rs:4-5](). Running instances listen for remote control flags (such as `--toggle-transcription`, `--toggle-post-process`, and `--cancel`) via Tauri's single-instance plugin [README.md:96-102](). Additionally, startup flags like `--start-hidden` and `--no-tray` allow customized execution behavior [README.md:104-111]().

### Diagram: CLI and Remote Control Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_Input["User executes CLI command in terminal"]
        Signal_Event["User triggers remote control flag"]
    end

    subgraph "Code Entity Space"
        CliParser["CliArgs (src-tauri/src/main.rs)"] --> Main["main.rs"]
        Main --> SingleInstance["tauri_plugin_single_instance"]
        SignalHandler["run(cli_args)"] --> Coord["TranscriptionCoordinator"]
    end

    CLI_Input --> CliParser
    Signal_Event --> SignalHandler
```
Sources: [src-tauri/src/main.rs:28-29](), [README.md:96-102]()

For complete documentation of `CliArgs` flags, single-instance window activation behavior, and headless file transcription workflows, see [CLI and Headless Usage](#2.2).

---

# Page: Installation and First Run

# Installation and First Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [docs/troubleshooting/ubuntu-26-04-gnome-wayland/README.md](docs/troubleshooting/ubuntu-26-04-gnome-wayland/README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/commands/models.rs](src-tauri/src/commands/models.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/managers/model.rs](src-tauri/src/managers/model.rs)
- [src-tauri/src/portable.rs](src-tauri/src/portable.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src/components/settings/LanguageSelector.tsx](src/components/settings/LanguageSelector.tsx)
- [src/components/settings/general/ModelSettingsCard.tsx](src/components/settings/general/ModelSettingsCard.tsx)
- [src/lib/constants/languages.ts](src/lib/constants/languages.ts)

</details>



### Purpose and Scope
This document details the technical implementation of Handy's installation lifecycle, platform packaging, portable execution mode, OS-level permission requests, automatic startup configuration, and the frontend first-run onboarding sequence.

Sources: `[src-tauri/src/portable.rs:16-53]()`, `[src-tauri/src/webkit_renderer.rs:23-26]()`, `[src-tauri/src/commands/models.rs:42-63]()`

---

## 1. Platform Installers and Bundling
Handy utilizes Tauri v2's packaging system to generate native installers for macOS (`.app`/`.dmg`), Linux (`.deb`/`.AppImage`), and Windows (`.msi`/`.nsis`). 

During early bootstrap in `[src-tauri/src/main.rs:8]()`, platform-specific workarounds are applied before windowing or managers initialize. On Linux, `[src-tauri/src/webkit_renderer.rs:23-26]()` invokes `webkit_renderer::apply()` to configure WebKitGTK renderers (such as forcing shared-memory compositing `WEBKIT_DMABUF_RENDERER_FORCE_SHM=1` for WebKitGTK >= 2.54) to prevent transparent overlay rendering bugs (`[src-tauri/src/webkit_renderer.rs:38-43]()`). On Windows, `[src-tauri/src/main.rs:14-18]()` handles Vulkan layer opt-outs (`VK_LOADER_LAYERS_DISABLE`) to avoid overlay crashes.

Sources: `[src-tauri/src/main.rs:8-18]`, `[src-tauri/src/webkit_renderer.rs:23-50]()`

---

## 2. Portable Mode Architecture
Portable mode allows Handy to run entirely self-contained without writing configuration, logs, or model weights to system directories like `%APPDATA%` or `~/Library`.

### Implementation Details
During application bootstrap before Tauri initializes, `[src-tauri/src/portable.rs:16-53]()` checks for a file named `portable` residing directly adjacent to the executable. 

To prevent false positives, `is_valid_portable_marker` verifies that the marker file contains the magic string `Handy Portable Mode` (`[src-tauri/src/portable.rs:120-124]()`). If an old legacy empty marker is found alongside an existing `Data/` directory, it automatically upgrades the marker in-place (`[src-tauri/src/portable.rs:27-38]()`).

When portable mode is active:
1. `app_data_dir()` returns a local `Data/` folder next to the binary (`[src-tauri/src/portable.rs:84-90]()`).
2. `app_log_dir()` resolves to `Data/logs/` (`[src-tauri/src/portable.rs:93-99]()`).
3. The environment variable `HF_HOME` is explicitly set to `Data/huggingface/` to trap Hugging Face model hub cache downloads within the portable root (`[src-tauri/src/portable.rs:44-48]()`).
4. `store_path()` forces `tauri-plugin-store` to read/write absolute paths within the `Data/` directory (`[src-tauri/src/portable.rs:110-116]()`).

```mermaid
graph TD
    A["portable::init()"] --> B{"Executable Dir Has 'portable' file?"}
    B -- Yes --> C{"is_valid_portable_marker()"}
    B -- No --> D["Standard System Paths APPDATA"]
    C -- Yes --> E["Enable Portable Mode"]
    C -- No --> F{"Empty Marker + Existing Data/ Dir?"}
    F -- Yes --> G["Upgrade Marker & Enable Portable"]
    F -- No --> D
    E --> H["Set HF_HOME = Data/huggingface"]
    G --> H
    H --> I["route app_data_dir() & store_path() to Data/"]

    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Portable mode detection and path re-routing sequence mapped to code functions in `[src-tauri/src/portable.rs:16-53]()`.*

Sources: `[src-tauri/src/portable.rs:16-116]()`

---

## 3. Permissions System
Handy requires system-level permissions to capture microphone audio and simulate keystrokes/paste events.

### Platform-Specific Requirements
* **macOS**: Validates accessibility privileges and microphone access using `tauri-plugin-macos-permissions-api`.
* **Linux (Wayland)**: Relies on `ydotool` and `/dev/uinput` permissions (adding user to the `input` group and configuring udev rules) as detailed in `[docs/troubleshooting/ubuntu-26-04-gnome-wayland/README.md:9-36]()`.
* **Windows**: Validates microphone permissions via backend status probes.

Sources: `[docs/troubleshooting/ubuntu-26-04-gnome-wayland/README.md:9-36]()`

---

## 4. Autostart (Launch-at-Login)
Handy supports launching automatically upon user login:
* **Cross-Platform (Linux/Windows)**: Relies on `tauri-plugin-autostart` to register registry keys or desktop autostart entries.
* **macOS (macOS 13+)**: Utilizes the native `SMAppService` API while cleaning up legacy plist files written by older plugin versions.

Sources: `[src-tauri/src/main.rs:1-30]()`

---

## 5. First-Run Onboarding Path
The first-run experience manages state progression from permission requests to model acquisition and initialization.

### Onboarding State Machine & Model Downloading
When a user selects a model during onboarding, the frontend invokes `commands.download_model` (`[src-tauri/src/commands/models.rs:42-63]()`), which delegates to `ModelManager::download_model` (`[src-tauri/src/commands/models.rs:47-49]()`). If the download fails, `[src-tauri/src/commands/models.rs:52-60]()` logs the error and emits a `"model-download-failed"` event with the `model_id` and error payload.

```mermaid
graph TD
    A["Frontend: download_model()"] --> B["commands::download_model"]
    B --> C["ModelManager::download_model()"]
    C --> D{"Download Success?"}
    D -- Yes --> E["Emit completion / Update disk status"]
    D -- No --> F["Error logged & emit model-download-failed"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Model download command execution flow from Tauri command handlers to `ModelManager` (`[src-tauri/src/commands/models.rs:42-63]()`).*

Sources: `[src-tauri/src/commands/models.rs:42-63]()`, `[src-tauri/src/main.rs:28-29]()`

---

# Page: CLI and Headless Usage

# CLI and Headless Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [public/release-notes/0.9.7/shortcut-behavior.png](public/release-notes/0.9.7/shortcut-behavior.png)
- [src-tauri/src/cli.rs](src-tauri/src/cli.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/handler.rs](src-tauri/src/shortcut/handler.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src-tauri/src/signal_handle.rs](src-tauri/src/signal_handle.rs)
- [src-tauri/src/transcription_coordinator.rs](src-tauri/src/transcription_coordinator.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/components/settings/ShortcutActivation.tsx](src/components/settings/ShortcutActivation.tsx)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



## Purpose and Scope
This page documents Handy's command-line interface (`CliArgs`), single-instance inter-process communication, remote-control flags, Unix signal handling, and headless file transcription workflows. These mechanisms allow Handy to be controlled programmatically via shell scripts, window managers, automated pipelines, or system daemons without interacting with the graphical user interface.

---

## 1. Command-Line Argument Parsing (`CliArgs`)

Handy uses the `clap` crate with derive macros to parse command-line arguments in `src-tauri/src/cli.rs`. The parsing occurs immediately upon process launch inside `main()` (`src-tauri/src/main.rs`), prior to initializing the Tauri runtime or window managers.

The supported flags fall into three distinct operational categories:
1. **Remote-Control Flags**: Sent from a secondary CLI invocation to an already-running primary Handy instance via the single-instance plugin (e.g., `--toggle-transcription`, `--toggle-post-process`, `--cancel`).
2. **Startup Flags**: Configures process initialization parameters (e.g., `--start-hidden`, `--no-tray`, `--debug`).
3. **Headless Execution & Utility Flags**: Performs batch tasks or diagnostics without starting the GUI or requiring a microphone (e.g., `--transcribe-file`, `--list-models`, `--list-devices`).

```rust
// Representative structure of CLI argument handling in main.rs
let cli_args = CliArgs::parse();
handy_app_lib::run(cli_args);
```
*Sources: `src-tauri/src/cli.rs` [1-64](), `src-tauri/src/lib.rs` [143-158]()*

---

## 2. Single-Instance Architecture and Remote Control

When Handy is launched while an instance is already running, the Tauri single-instance plugin intercepts the launch attempt in the primary process, passing any supplied command-line arguments. The primary instance processes these arguments to execute remote-control commands (such as triggering transcription or cancelling operations) and then the secondary process exits.

### Diagram: Single-Instance CLI Routing

```mermaid
graph TD
    Secondary["main.rs"] --> Parse["CliArgs::parse()"]
    Parse --> Dispatch["tauri_plugin_single_instance dispatch"]
    Dispatch --> PrimaryEvent["lib.rs SingleInstance Event"]
    PrimaryEvent --> Coord["TranscriptionCoordinator::send_external_input()"]
    Coord --> Action["Action Executed (e.g., toggle-transcription)"]

    classDef default stroke:#000,fill:none;
```
*Sources: `src-tauri/src/lib.rs` [28-43](), `src-tauri/src/cli.rs` [1-64]()*  
*Diagram: Single-Instance CLI Routing*

---

## 3. Unix Signal Handling (`signal_handle.rs`)

On Unix-like platforms (macOS and Linux), Handy registers asynchronous signal handlers using `signal_hook` in `src-tauri/src/signal_handle.rs` to allow remote control via standard system signals.

### Signal Mapping and Constraints

* **`SIGUSR2`**: Toggles standard transcription across all Unix platforms. It maps internally to the `"transcribe"` binding ID (`src-tauri/src/signal_handle.rs`).
* **`SIGUSR1`**: Toggles transcription with post-processing. This handler is active **only on macOS**. On Linux, WebKitGTK's JavaScriptCore garbage collector utilizes `SIGUSR1` internally to suspend threads; catching it globally leads to phantom recordings during routine garbage collection cycles.

### Diagram: Unix Signal Handling Pipeline

```mermaid
graph TD
    SigUsr2["kill -USR2 <pid>"] --> Signals["signal_hook::iterator::Signals"]
    SigUsr1["kill -USR1 <pid> (macOS only)"] --> Signals
    Signals --> Setup["signal_handle::setup_signal_handler()"]
    Setup --> Thread["thread::spawn loop"]
    Thread --> SendInput["signal_handle::send_transcription_input()"]
    SendInput --> Coord["TranscriptionCoordinator::send_external_input()"]

    classDef default stroke:#000,fill:none;
```
*Sources: `src-tauri/src/signal_handle.rs` [1-58]()*, *Diagram: Unix Signal Handling Pipeline*

---

## 4. Headless File Transcription and Scripted Workflows

In addition to acting as a background daemon controlled via signals or remote-control arguments, Handy can run completely headlessly to transcribe audio files directly from disk without spawning a graphical webview or initializing audio capture hardware.

### Headless Workflow Flags

* **`--transcribe-file <WAV>`**: Executes batch transcription on a 16 kHz mono WAV file, writing results to stdout and exiting. It utilizes the same batch transcription path as the GUI application (including clause chunking at pauses), but bypasses microphone input, Voice Activity Detection (VAD), and model downloads (the target model must be locally installed).
* **`--model <ID>`**: Specifies an alternate model ID to load for `--transcribe-file` instead of the user's default selected model.
* **`--device-index <N>`**: Hard-selects the compute device index for `transcribe-cpp` (whisper-family) models (see `--list-devices`).
* **`--list-devices`**: Outputs available compute devices and their registry indices, then exits.
* **`--list-models`**: Lists all available models with their identifiers (honoring `--json` for machine-readable output), then exits.
* **`--repeat <N>`**: Repeats the file transcription process $N$ times, with performance metrics (`best_ms`) reporting the fastest run.
* **`--json`**: Formats output results for `--transcribe-file` or listing commands as machine-readable JSON.

### Common Scripted Usage Patterns

* **Start Hidden without Tray:**
  ```bash
  handy --start-hidden --no-tray
  ```
  Launches Handy in the background without creating a visible main window or instantiating a system tray icon. Control is maintained via CLI arguments (`--toggle-transcription`), Unix signals (`SIGUSR2`), or global keyboard shortcuts.

* **Headless Batch File Transcription:**
  ```bash
  handy --transcribe-file /path/to/audio.wav --json --repeat 3
  ```

*Sources: `src-tauri/src/cli.rs` [1-64](), `src-tauri/src/lib.rs` [143-158](), `src-tauri/src/signal_handle.rs` [34-58]*

---

# Page: Architecture Overview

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

# Page: Application Entry Point and Lifecycle

# Application Entry Point and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/memory.rs](src-tauri/src/memory.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



**Purpose:** This document details the complete application initialization sequence for Handy, from binary execution through manager setup and runtime configuration. It covers CLI argument parsing, Tauri plugin registration, manager initialization with dependency injection, logging system configuration, memory allocator tuning, and shutdown/window lifecycle handling.

**Scope:** This page focuses on the startup and teardown process. For details on specific manager functionality, see [Manager Architecture (4.1)](). For settings persistence and loading, see [Settings System (5.1)](). For platform-specific window integration, see [Platform-Specific Features (3.5)]().

---

## Boot Sequence Overview

The application follows a multi-stage initialization process, starting from the compiled binary in `src-tauri/src/main.rs` [src-tauri/src/main.rs:7-30](), passing through WebKit renderer setup [src-tauri/src/webkit_renderer.rs:20-26](), memory tuning [src-tauri/src/memory.rs:29-35](), CLI parsing [src-tauri/src/main.rs:28](), and entering the Tauri library execution flow in `src-tauri/src/lib.rs`.

**Initialization Flow (Code Entity Space)**
```mermaid
graph TB
    Main["main() <br/> src-tauri/src/main.rs:7"]
    WebKitApply["webkit_renderer::apply() <br/> src-tauri/src/webkit_renderer.rs:23"]
    WorkerCheck["engine_supervisor::is_worker_invocation() <br/> src-tauri/src/main.rs:24"]
    ParseCLI["CliArgs::parse() <br/> src-tauri/src/main.rs:28"]
    InitAlloc["init_allocator() <br/> src-tauri/src/memory.rs:29"]
    RunLib["handy_app_lib::run(cli_args) <br/> src-tauri/src/main.rs:29"]
    
    BuildLog["build_console_filter() <br/> src-tauri/src/lib.rs:84"]
    Specta["Builder::new().commands() <br/> src-tauri/src/lib.rs"]
    
    TauriBuilder["tauri::Builder::default()"]
    Plugins["Register Plugins <br/> tauri_plugin_store, log, autostart"]
    
    Setup["setup closure <br/> src-tauri/src/lib.rs"]
    LoadSettings["settings::load_or_create_app_settings() <br/> src-tauri/src/settings.rs"]
    ApplyPolicy["apply_startup_activation_policy() <br/> src-tauri/src/lib.rs:152"]
    InitCore["initialize_core_logic() <br/> src-tauri/src/lib.rs"]
    
    Main --> WebKitApply
    WebKitApply --> WorkerCheck
    WorkerCheck -- False --> ParseCLI
    ParseCLI --> InitAlloc
    InitAlloc --> RunLib
    
    RunLib --> BuildLog
    BuildLog --> Specta
    Specta --> TauriBuilder
    
    TauriBuilder --> Plugins
    Plugins --> Setup
    
    Setup --> LoadSettings
    LoadSettings --> ApplyPolicy
    ApplyPolicy --> InitCore
```

Sources: [src-tauri/src/main.rs:1-30](), [src-tauri/src/memory.rs:1-35](), [src-tauri/src/webkit_renderer.rs:1-26](), [src-tauri/src/lib.rs:1-188]()

---

## Binary Entry Point and Pre-Initialization

The application execution begins in `main()`, defined in `src-tauri/src/main.rs` [src-tauri/src/main.rs:7-30](). Before handing control over to the Tauri framework, it configures platform-specific environment variables, worker processes, and tuning parameters to prevent rendering crashes and excessive memory fragmentation.

**Pre-Initialization Logic**
```mermaid
graph LR
    Start["Binary Start"] --> WebKit["webkit_renderer::apply() <br/> src-tauri/src/webkit_renderer.rs:23"]
    WebKit --> LinuxCheck{"Platform is Linux?"}
    LinuxCheck -- Yes --> SetWebKit["Apply WebKit Renderer Policy <br/> src-tauri/src/webkit_renderer.rs:29"]
    LinuxCheck -- No --> WinCheck{"Platform is Windows?"}
    SetWebKit --> WinCheck
    WinCheck -- Yes --> SetVulkan["Set VK_LOADER_LAYERS_DISABLE=~implicit~ <br/> src-tauri/src/main.rs:17"]
    WinCheck -- No --> WorkerCheck{"Worker Invocation?"}
    SetVulkan --> WorkerCheck
    WorkerCheck -- Yes --> RunWorker["engine_supervisor::run_worker() <br/> src-tauri/src/main.rs:25"]
    WorkerCheck -- No --> ParseCLI["CliArgs::parse() <br/> src-tauri/src/main.rs:28"]
```

### Platform Environment Workarounds
- **Linux:** `webkit_renderer::apply()` evaluates the linked WebKitGTK version (`webkit_version()`) and sets either `WEBKIT_DMABUF_RENDERER_FORCE_SHM=1` (for version 2.54+) or `WEBKIT_DISABLE_DMABUF_RENDERER=1` (for older versions) to maintain transparent window overlays without display server crashes [src-tauri/src/webkit_renderer.rs:23-50]().
- **Windows:** Disables implicit Vulkan loader layers (`VK_LOADER_LAYERS_DISABLE=~implicit~`) to prevent overlay and capture layer crashes, unless `HANDY_KEEP_VULKAN_IMPLICIT_LAYERS` is explicitly enabled [src-tauri/src/main.rs:14-18]().
- **Transcription Worker:** Checks if the process is invoked as an isolated transcription worker (`engine_supervisor::is_worker_invocation()`), executing `run_worker()` separately from the Tauri UI process when applicable [src-tauri/src/main.rs:24-26]().

### Memory Allocator Tuning (Linux glibc)
To mitigate glibc's dynamic `mmap` threshold adjustment issue—where multi-megabyte transient PCM and FFT scratch buffers captured during dictation cause unbounded RSS growth—`init_allocator()` pins glibc's `M_MMAP_THRESHOLD` to 128 KB [src-tauri/src/memory.rs:29-35](). This ensures large transient buffers are directly mapped and returned to the OS upon deallocation.

Sources: [src-tauri/src/main.rs:1-30](), [src-tauri/src/memory.rs:1-55](), [src-tauri/src/webkit_renderer.rs:1-65]()

---

## Logging System Initialization

The logging architecture uses dual targets (console and file) with independent filtering rules managed via `tauri-plugin-log` and custom environment hooks [src-tauri/src/lib.rs:56-104]().

**Logging Flow**
```mermaid
graph TB
    Env["RUST_LOG Environment Variable"] --> ConsoleFilter["build_console_filter() <br/> src-tauri/src/lib.rs:84"]
    ConsoleFilter --> Stdout["Console Output (Stdout)"]
    
    Atomic["FILE_LOG_LEVEL <br/> AtomicU8 <br/> src-tauri/src/lib.rs:62"] --> FileFilter["level_filter_from_u8() <br/> src-tauri/src/lib.rs:72"]
    FileFilter --> LogDir["File Output (LogDir)"]
    
    WebviewFlag["WEBVIEW_LOG_STREAMING <br/> AtomicBool <br/> src-tauri/src/lib.rs:70"] --> WebviewEvent["Emits log://log event <br/> (Debug Mode Only)"]
```

### Log Levels and Streaming
- **Console Filtering:** `build_console_filter()` parses the `RUST_LOG` environment variable, falling back to `Info` level if unspecified or invalid [src-tauri/src/lib.rs:84-104]().
- **File Logging:** Controlled by `FILE_LOG_LEVEL`, an atomic `u8` mapped to `log::LevelFilter` via `level_filter_from_u8()` [src-tauri/src/lib.rs:62, 72-82]().
- **Webview Log Streaming:** `WEBVIEW_LOG_STREAMING` enables forwarding log records to the frontend via the `log://log` event, gated strictly on debug mode assertions [src-tauri/src/lib.rs:64-70]().

Sources: [src-tauri/src/lib.rs:42-104](), [src-tauri/src/settings.rs:14-79]()

---

## Tauri Command Registration and Specta Bindings

Backend commands exposed to the React frontend are registered and exported via `tauri-specta` to guarantee type safety between Rust and TypeScript [src-tauri/src/lib.rs:37-40]().

**Command Infrastructure**
```mermaid
graph TB
    Macro["#[tauri::command]<br/>#[specta::specta]"] --> RustHandlers["Rust Command Functions <br/> src-tauri/src/shortcut/mod.rs:167"]
    RustHandlers --> SpectaBuilder["tauri_specta::Builder <br/> src-tauri/src/lib.rs:39"]
    SpectaBuilder --> Export["Typescript Export <br/> src/bindings.ts"]
    SpectaBuilder --> Invoke["Tauri Invoke Handler"]
```

In debug builds, TypeScript definitions are automatically written to `src/bindings.ts`, enabling frontend components to invoke backend handlers with fully typed parameter contracts [src-tauri/src/lib.rs:37-38](), [src/bindings.ts:7-15]().

Sources: [src-tauri/src/lib.rs:37-40](), [src-tauri/src/shortcut/mod.rs:167-175](), [src/bindings.ts:7-25]()

---

## Manager Initialization and Dependency Injection

The initialization of core business logic managers occurs during setup. Managers are wrapped in `Arc` and registered into Tauri's managed state so they can be retrieved throughout the backend lifecycle.

**Manager Initialization Flow**
```mermaid
graph TB
    Setup["Tauri Setup Hook <br/> src-tauri/src/lib.rs"] --> ModelMgr["ModelManager::new()"]
    ModelMgr --> TransMgr["TranscriptionManager::new()"]
    TransMgr --> AudioMgr["AudioRecordingManager::new()"]
    Setup --> HistoryMgr["HistoryManager::new()"]
    
    AudioMgr --> ManageState["app.manage(...)"]
    ModelMgr --> ManageState
    TransMgr --> ManageState
    HistoryMgr --> ManageState
```

### Core Managers and State
- **AudioRecordingManager:** Manages microphone streams, VAD integration, recording state machine, and mute control [src-tauri/src/lib.-rs:43](), [AGENTS.md:60]().
- **ModelManager:** Handles model discovery, catalog seeding, resumable downloads, custom models, and lifecycle management [src-tauri/src/lib.rs:45](), [AGENTS.md:61]().
- **TranscriptionManager:** Orchestrates inference engines, model loading/unloading, idle watchers, and job queues [src-tauri/src/lib.rs:46](), [AGENTS.md:62]().
- **HistoryManager:** Manages SQLite-based history storage for transcript persistence, retention policies, and query interfaces [src-tauri/src/lib.rs:44](), [AGENTS.md:63]().

Sources: [src-tauri/src/lib.rs:43-47](), [AGENTS.md:59-65]()

---

## Startup Activation Policy and Window Management

To handle different launch intents (such as starting hidden on system login or launching directly into onboarding), Handy configures macOS activation policies between `build()` and `run()` [src-tauri/src/lib.rs:133-167]().

### Activation Policy Logic (`apply_startup_activation_policy`)
When launching on macOS, if `start_hidden` is set via settings or CLI flags (`--start-hidden`) and the system tray is available, the app launches as an `Accessory` (hiding the Dock icon). Showing the window later promotes it to a regular foreground application [src-tauri/src/lib.rs:133-167]().

### Window Visibility Handling (`show_main_window`)
The `show_main_window()` helper unminimizes, displays, and focuses the main webview window, managing activation policies dynamically when invoked at runtime [src-tauri/src/lib.rs:106-131]().

Sources: [src-tauri/src/lib.rs:106-167]()

---

## Lifecycle Events, Signals, and Shutdown Handling

Application shutdown, window closing, and external remote-control signals are coordinated through Tauri events and system signal handlers.

**Lifecycle Event Dispatch**
```mermaid
graph TB
    Event["Runtime Event / Signal"] --> CloseReq["WindowEvent::CloseRequested <br/> Hide to Tray if enabled"]
    Event --> ExitReq["RunEvent::ExitRequested <br/> Cleanup resources"]
    Event --> UnixSignal["setup_signal_handler() <br/> SIGUSR1 / SIGUSR2 <br/> src-tauri/src/signal_handle.rs"]
    
    UnixSignal --> Coord["TranscriptionCoordinator"]
```

### Remote Control and Unix Signals
- **CLI Remote Control Flags:** Flags like `--toggle-transcription`, `--toggle-post-process`, and `--cancel` are transmitted to a running primary instance via Tauri's single-instance plugin [README.md:96-102]().
- **Startup Flags:** Flags like `--start-hidden`, `--no-tray`, and `--debug` customize runtime behavior upon launch [README.md:104-111]().

Sources: [src-tauri/src/signal_handle.rs:1-58](), [README.md:96-111]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [src/App.css](src/App.css)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/footer/Footer.tsx](src/components/footer/Footer.tsx)
- [src/components/icons/HandyTextLogo.tsx](src/components/icons/HandyTextLogo.tsx)
- [src/components/settings/general/GeneralSettings.tsx](src/components/settings/general/GeneralSettings.tsx)
- [src/components/settings/models/ModelsSettings.tsx](src/components/settings/models/ModelsSettings.tsx)
- [src/components/ui/Input.tsx](src/components/ui/Input.tsx)
- [src/components/ui/Textarea.tsx](src/components/ui/Textarea.tsx)
- [src/main.tsx](src/main.tsx)
- [src/overlay/index.html](src/overlay/index.html)
- [src/overlay/main.tsx](src/overlay/main.tsx)
- [src/stores/modelStore.ts](src/stores/modelStore.ts)
- [src/styles/theme.css](src/styles/theme.css)
- [tsconfig.json](tsconfig.json)
- [vite.config.ts](vite.config.ts)

</details>



This page details the React/TypeScript frontend architecture of Handy, covering component organization, the Vite multi-entry build system, Zustand state management, and integration with the Tauri plugin ecosystem and native bindings.

## Purpose and Scope

The frontend serves as the primary user interface for Handy, running as a Tauri desktop webview application. Its core responsibilities include managing application settings, orchestrating the first-run onboarding and permission flows, monitoring speech-to-text models, displaying real-time transcription history, and rendering the platform recording overlay.

Sources: [src/main.tsx:1-33](), [src/overlay/main.tsx:1-25]()

## Technology Stack

The frontend is built as a Single Page Application (SPA) using React and TypeScript, bundled via Vite, styled with Tailwind CSS, and synchronized with the Rust backend through Tauri IPC bindings and Zustand stores.

| Technology | Version | Purpose | Code Reference |
| :--- | :--- | :--- | :--- |
| React | `^18.3.1` | UI component library and lifecycle management | [bun.lock:24-25]() |
| TypeScript | `~5.6.3` | Static typing for components, stores, and IPC | [bun.lock:48-48]() |
| Vite | `^6.4.1` | Build tool, bundling, and HMR dev server | [bun.lock:49-49]() |
| Zustand | `^5.0.8` | Lightweight state management for settings and models | [bun.lock:33-33]() |
| Tailwind CSS | `^4.1.16` | Utility-first styling with inline theme tokens | [bun.lock:30-30]() |
| i18next | `^25.7.2` | Internationalization framework | [bun.lock:21-21]() |
| Sonner | `^2.0.7` | Toast notification system for IPC errors | [bun.lock:29-29]() |
| Tauri API | `^2.11.0` | Desktop bridge, events, and system plugins | [bun.lock:9-20]() |

Sources: [src/App.css:1-16]()

## Directory Structure

The frontend source code is organized within the `src/` directory, while Tauri configuration and backend logic reside in `src-tauri/`.

```
src/
├── App.tsx                      # Root component, onboarding state machine, event listeners
├── main.tsx                     # Main window entry point, React root mounting
├── overlay/                     # Recording overlay window code
│   ├── index.html               # Overlay HTML entry
│   ├── main.tsx                 # Overlay React root mounting
│   └── RecordingOverlay.tsx     # Overlay UI component
├── bindings/                    # Specta-generated Rust-to-TS command bindings
├── components/                  # UI components
│   ├── footer/                  # Global footer with model status and version
│   ├── onboarding/              # First-run setup flow
│   ├── settings/                # Settings sections (General, Advanced, Debug, Models)
│   ├── ui/                      # Atomic UI primitives
│   └── Sidebar.tsx              # Main settings navigation
├── hooks/                       # Custom React hooks
│   └── useSettings.ts           # Settings access abstraction
├── stores/                      # Zustand state stores
│   └── modelStore.ts            # ML model catalog and download lifecycle store
└── lib/
    ├── types/                   # Shared TypeScript interfaces and events
    └── utils/                   # RTL, theme, and helper functions
```

Sources: [src/main.tsx:1-33](), [src/overlay/main.tsx:1-25](), [vite.config.ts:21-28]()

## Build System and Entry Points

Handy utilizes **Vite** with multi-entry configuration defined in `vite.config.ts`. The build system establishes two separate entry points for the application's webviews: the primary settings window (`index.html`) and the lightweight recording overlay (`src/overlay/index.html`) [vite.config.ts:21-28]().

### Build and Entry Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        BuildSys["Vite Multi-Entry Build System"]
        MainWin["Main Settings Window"]
        OverlayWin["Recording Overlay Window"]
    end

    subgraph "Code Entity Space"
        Config["vite.config.ts"]
        MainEntry["src/main.tsx"]
        OverlayEntry["src/overlay/main.tsx"]
        AppComp["App.tsx"]
        OverlayComp["RecordingOverlay.tsx"]
    end

    BuildSys -->|defines rollupOptions| Config
    Config -->|bundles index.html| MainEntry
    Config -->|bundles src/overlay/index.html| OverlayEntry
    MainEntry -->|renders root| AppComp
    OverlayEntry -->|renders overlay| OverlayComp
```

Sources: [vite.config.ts:21-28](), [src/main.tsx:1-33](), [src/overlay/main.tsx:1-25]()

The main entry point (`src/main.tsx`) performs synchronous initialization before rendering the React tree:
*   Sets `document.documentElement.dataset.platform` to enable platform-specific CSS scoping [src/main.tsx:15-15]().
*   Applies the stored theme synchronously via `applyTheme(getStoredTheme())` to prevent visual flashing [src/main.tsx:17-19]().
*   Initializes internationalization (`import "./i18n"`) and starts the model store listener via `useModelStore.getState().initialize()` [src/main.tsx:23-29]().

Sources: [src/main.tsx:1-33](), [src/overlay/main.tsx:1-25](), [vite.config.ts:1-51]()

## State Management and IPC

Handy employs **Zustand** for state management, interfacing directly with Rust backend commands through Specta-generated bindings (`src/bindings.ts`).

### State Flow: Frontend to Backend IPC

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Changes Setting or Model"]
        StoreLayer["Zustand State Store"]
        IPCBridge["Tauri IPC Command Layer"]
        BackendMgr["Rust Backend Manager"]
    end

    subgraph "Code Entity Space"
        Component["App.tsx / ModelsSettings.tsx"]
        SettingsStore["useModelStore.ts"]
        CommandBindings["bindings.ts"]
        RustCommands["commands.getAvailableModels / setActiveModel"]
    end

    UserAction -->|triggers| Component
    Component -->|invokes action| SettingsStore
    SettingsStore -->|calls binding| CommandBindings
    CommandBindings -->|invokes Tauri IPC| RustCommands
    RustCommands -->|updates state in| BackendMgr
```

*   **Model Store (`modelStore.ts`)**: Manages model discovery via `commands.getAvailableModels()`, download progress tracking, verification, cancellation, and active model selection through `commands.setActiveModel()` [src/stores/modelStore.ts:73-148]().
*   **Initialization**: Stores are initialized synchronously upon application startup inside `src/main.tsx` [src/main.tsx:28-31]().

Sources: [src/stores/modelStore.ts:53-154](), [src/main.tsx:28-31]()

## Component Architecture and Sidebar Navigation

The UI is structured around a modular component tree managed by `Sidebar.tsx` and container layouts like `GeneralSettings.tsx` and `ModelsSettings.tsx` [src/components/Sidebar.tsx:34-77](), [src/components/settings/general/GeneralSettings.tsx:19-56]().

### Sidebar Section Configuration

The `SECTIONS_CONFIG` object in `Sidebar.tsx` defines available navigation routes, matching UI labels, icon components, rendering targets, and enablement criteria (such as checking if debug mode or post-processing is active) [src/components/Sidebar.tsx:34-77]().

### Component Hierarchy Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        RootApp["Root Application Component"]
        Navigation["Sidebar Navigation"]
        SettingsSections["Settings Views"]
        GlobalFooter["Global Footer"]
    end

    subgraph "Code Entity Space"
        Main["src/main.tsx"]
        SidebarComp["Sidebar.tsx"]
        GeneralSettingsComp["GeneralSettings.tsx"]
        ModelsSettingsComp["ModelsSettings.tsx"]
        FooterComp["Footer.tsx"]
    end

    Main -->|renders root| SidebarComp
    SidebarComp -->|renders active section| GeneralSettingsComp
    SidebarComp -->|renders active section| ModelsSettingsComp
    SidebarComp -->|includes footer| FooterComp
```

Sources: [src/components/Sidebar.tsx:34-77](), [src/components/settings/general/GeneralSettings.tsx:19-56](), [src/components/footer/Footer.tsx:13-51]()

## Styling and Theming

Styling is handled via **Tailwind CSS v4** combined with CSS design tokens defined in `src/App.css` and `src/styles/theme.css` [src/App.css:1-4]().

*   **Design Tokens**: CSS variables define palette properties such as `--color-text`, `--color-background`, `--color-logo-primary`, and `--color-log-surface` [src/App.css:8-28]().
*   **Platform Scoping**: Platform-specific datasets (`data-platform="macos"`) allow custom scrollbar styling and native overlay integration [src/main.tsx:15-15](), [src/App.css:234-234]().
*   **Custom Fonts**: Integrates a CJK subset via `@font-face` rules for consistent cross-platform typography (`Handy CJK Subset`) [src/App.css:32-37]().

Sources: [src/App.css:1-234](), [src/main.tsx:15-20]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/engine_supervisor/mod.rs](src-tauri/src/engine_supervisor/mod.rs)
- [src-tauri/src/engine_supervisor/protocol.rs](src-tauri/src/engine_supervisor/protocol.rs)
- [src-tauri/src/engine_supervisor/supervisor.rs](src-tauri/src/engine_supervisor/supervisor.rs)
- [src-tauri/src/engine_supervisor/worker.rs](src-tauri/src/engine_supervisor/worker.rs)
- [src-tauri/src/managers/mod.rs](src-tauri/src/managers/mod.rs)

</details>



This document describes the Rust backend organization of Handy, detailing the Tauri 2.x integration, the Manager Pattern implementation, the Tauri command and type-safe `specta` system, capabilities, the engine supervisor process-isolation architecture, and inter-manager communication.

## Architecture Overview

The backend follows a layered architecture orchestrated around Tauri 2.x. The main entry point is the initialization sequence that configures logging, registers plugins, sets up managed state, and spins up background supervisors and event handlers [src-tauri/src/engine_supervisor/mod.rs:1-53]().

**Application Initialization and Engine Isolation Flow**

```mermaid
graph TB
    lib_main["run() [src-tauri/src/lib.rs]"]
    is_worker["is_worker_invocation() [src-tauri/src/engine_supervisor/mod.rs:44]"]
    run_worker["run_worker() [src-tauri/src/engine_supervisor/worker.rs:32]"]
    init_core["initialize_core_logic()"]
    
    create_managers["Create Core Managers:<br/>AudioRecordingManager<br/>ModelManager<br/>TranscriptionManager<br/>HistoryManager"]
    supervisor["EngineSupervisor [src-tauri/src/engine_supervisor/supervisor.rs:1]"]
    
    lib_main --> is_worker
    is_worker -->|Yes| run_worker
    is_worker -->|No| init_core
    init_core --> create_managers
    create_managers --> supervisor
```

Sources: [src-tauri/src/engine_supervisor/mod.rs:44-53](), [src-tauri/src/engine_supervisor/worker.rs:32-35]()

## Manager Pattern Implementation

Handy encapsulates major domain subsystems using the Manager Pattern. Managers are wrapped in `Arc<>` for thread-safe shared ownership and registered with Tauri's managed state registry [src-tauri/src/managers/mod.rs:1-7]().

**Core Manager Responsibilities**

| Manager | Module | Primary Responsibilities |
|---------|------|-------------------------|
| `AudioRecordingManager` | `crate::managers::audio` | Microphone stream control, VAD integration, recording state machine, and system mute [src-tauri/src/managers/mod.rs:1]() |
| `ModelManager` | `crate::managers::model` | Model metadata discovery, resume-capable downloads, and storage management [src-tauri/src/managers/mod.rs:4]() |
| `TranscriptionManager` | `crate::managers::transcription` | Engine orchestration, model loading/unloading, idle watcher thread, and panic recovery [src-tauri/src/managers/mod.rs:6]() |
| `HistoryManager` | `crate::managers::history` | SQLite storage, recording retention policies, and transcript persistence [src-tauri/src/managers/mod.rs:3]() |

Sources: [src-tauri/src/managers/mod.rs:1-7]()

## Tauri Command System and Specta Integration

Tauri provides the IPC bridge between the Rust backend and the TypeScript frontend. Handy uses `tauri-specta` to generate type-safe command bindings automatically. Commands are mapped to TypeScript functions, invoking backend handlers that modify persistent settings and state.

Sources: [src-tauri/src/managers/mod.rs:1-7]()

## Engine Supervisor and Process Isolation

To prevent GPU driver faults, `GGML_ASSERT` aborts, or engine hangs from crashing the entire desktop application, all native `transcribe.cpp` code runs inside a dedicated child worker process [src-tauri/src/engine_supervisor/mod.rs:1-25](). 

The parent process interacts with the worker via `EngineSupervisor`, which serializes commands through a framed request/response wire protocol over standard input/output [src-tauri/src/engine_supervisor/supervisor.rs:1-16](), [src-tauri/src/engine_supervisor/protocol.rs:1-15]().

**Supervisor and Worker Protocol Flow**

```mermaid
graph TB
    supervisor["EngineSupervisor [src-tauri/src/engine_supervisor/supervisor.rs:1]"]
    encode["encode_message() [src-tauri/src/engine_supervisor/protocol.rs:165]"]
    stdin["Child Stdin Pipe"]
    worker_read["read_requests() [src-tauri/src/engine_supervisor/worker.rs:167]"]
    cpp_engine["transcribe_cpp Native Engine"]
    response["Response [src-tauri/src/engine_supervisor/protocol.rs:69]"]

    supervisor --> encode
    encode --> stdin
    stdin --> worker_read
    worker_read --> cpp_engine
    cpp_engine --> response
```

Key structures in the supervisor architecture include:
- `LoadSpec`: Specifies the model path, backend type, and `DeviceSelector` (`Auto`, `Key`, or `Index`) [src-tauri/src/engine_supervisor/supervisor.rs:110-115](), [src-tauri/src/engine_supervisor/protocol.rs:58-66]().
- `EngineError`: Handles cancellation and worker failures [src-tauri/src/engine_supervisor/supervisor.rs:138-145]().
- `WORKER_FLAG`: Hidden CLI flag (`--transcribe-worker`) used to relaunch the executable into worker mode [src-tauri/src/engine_supervisor/mod.rs:36-48]().

Sources: [src-tauri/src/engine_supervisor/mod.rs:1-53](), [src-tauri/src/engine_supervisor/protocol.rs:1-115](), [src-tauri/src/engine_supervisor/supervisor.rs:1-145]()

## Plugin System and Capabilities Architecture

Tauri plugins and capability files configure platform permissions and system integration features. Capabilities are declared in configuration files such as `src-tauri/capabilities/desktop.json`, granting permissions for `autostart`, `global-shortcut`, and `updater` to the `main` window [src-tauri/capabilities/desktop.json:1-12]().

Sources: [src-tauri/capabilities/desktop.json:1-12]()

## Threading and Inter-Manager Communication

Backend systems operate concurrently across multiple threads, leveraging `Arc`, `Mutex`, and atomics. Commands access managers via Tauri's dependency injection state (`app.state::<Arc<Manager>>().inner()`). Background worker threads and audio capture loops communicate asynchronously back to the frontend via Tauri event emitters.

Sources: [src-tauri/src/engine_supervisor/supervisor.rs:1-35](), [src-tauri/src/engine_supervisor/worker.rs:1-40]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/audio_feedback.rs](src-tauri/src/audio_feedback.rs)
- [src-tauri/src/audio_toolkit/audio/device.rs](src-tauri/src/audio_toolkit/audio/device.rs)
- [src-tauri/src/audio_toolkit/audio/mod.rs](src-tauri/src/audio_toolkit/audio/mod.rs)
- [src-tauri/src/audio_toolkit/audio/sink.rs](src-tauri/src/audio_toolkit/audio/sink.rs)
- [src-tauri/src/audio_toolkit/audio/visualizer.rs](src-tauri/src/audio_toolkit/audio/visualizer.rs)
- [src-tauri/src/audio_toolkit/mod.rs](src-tauri/src/audio_toolkit/mod.rs)
- [src-tauri/src/audio_toolkit/utils.rs](src-tauri/src/audio_toolkit/utils.rs)
- [src-tauri/src/audio_toolkit/vad/mod.rs](src-tauri/src/audio_toolkit/vad/mod.rs)
- [src-tauri/src/audio_toolkit/vad/silero.rs](src-tauri/src/audio_toolkit/vad/silero.rs)
- [src-tauri/src/audio_toolkit/vad/smoothed.rs](src-tauri/src/audio_toolkit/vad/smoothed.rs)
- [src-tauri/src/commands/audio.rs](src-tauri/src/commands/audio.rs)

</details>



## Purpose and Scope

This document describes the complete audio processing pipeline in Handy, from microphone capture through voice activity detection (VAD) to transcription output, along with the helper modules in `audio_toolkit`. The pipeline transforms raw audio input into text through several coordinated stages:

1. **Audio Capture**: Microphone input via `cpal` audio streams and sink management [src-tauri/src/audio_toolkit/audio/sink.rs:72-132]().
2. **Device Management & Permissions**: Device enumeration, output routing, and platform permission checks [src-tauri/src/commands/audio.rs:38-168](), [src-tauri/src/audio_toolkit/audio/device.rs:8-40]().
3. **VAD Filtering**: Speech detection using `SileroVad` wrapped by `SmoothedVad` with pre-roll and hangover management [src-tauri/src/audio_toolkit/vad/smoothed.rs:13-45](), [src-tauri/src/audio_toolkit/vad/silero.rs:11-57]().
4. **Audio Visualization**: FFT-based spectrum analysis via `AudioVisualiser` for the recording overlay [src-tauri/src/audio_toolkit/audio/visualizer.rs:15-84]().
5. **Audio Feedback**: Sound themes and playback management via `audio_feedback` [src-tauri/src/audio_feedback.rs:13-57]().

Sources: [src-tauri/src/audio_toolkit/audio/sink.rs:72-132](), [src-tauri/src/commands/audio.rs:38-168](), [src-tauri/src/audio_toolkit/vad/smoothed.rs:13-45](), [src-tauri/src/audio_toolkit/vad/silero.rs:11-57](), [src-tauri/src/audio_toolkit/audio/visualizer.rs:15-84](), [src-tauri/src/audio_toolkit/audio/device.rs:8-40](), [src-tauri/src/audio_feedback.rs:13-57]()

## Pipeline Overview

The audio processing pipeline bridges the physical microphone hardware to software inference components using specialized Rust data structures and callbacks.

### End-to-End Processing Flow

```mermaid
flowchart TD
    Mic["cpal::Device / Microphone Input"] --> CaptureSink["CaptureSink::process_chunk()"]
    CaptureSink --> Visualizer["AudioVisualiser::feed()"]
    CaptureSink --> VadCheck{"VadPolicy"}
    
    VadCheck -->|Disabled| RawEmit["CaptureSink::emit()"]
    VadCheck -->|Offline / Streaming| SmoothedVad["SmoothedVad::push_frame()"]
    
    SmoothedVad --> SileroVad["SileroVad::push_frame()"]
    SileroVad --> Score["SileroVad::score()"]
    Score --> Decision{"Is Voice?"}
    
    Decision -->|Yes| Speech["VadFrame::Speech"]
    Decision -->|No| Noise["VadFrame::Noise"]
    
    Speech --> CapturedAudio["CapturedAudio::samples"]
    
    subgraph "Audio Toolkit Space [src/audio_toolkit/]"
        CaptureSink
        Visualizer
        SmoothedVad
        SileroVad
    end
```

Sources: [src-tauri/src/audio_toolkit/audio/sink.rs:84-190](), [src-tauri/src/audio_toolkit/audio/visualizer.rs:86-155](), [src-tauri/src/audio_toolkit/vad/smoothed.rs:54-120](), [src-tauri/src/audio_toolkit/vad/silero.rs:59-110]()

## Audio Capture, Sinks, and Visualization

### `CaptureSink` and Audio Routing

The `CaptureSink` struct processes incoming audio chunks from the recorder thread [src-tauri/src/audio_toolkit/audio/sink.rs:84-95](). It integrates VAD filtering, visualizer spectrum calculation, and ready-state signaling:

- **`CaptureSink::new()`**: Initializes the VAD detector with policy-specific hangover frames and resets state [src-tauri/src/audio_toolkit/audio/sink.rs:104-132]().
- **`CaptureSink::process_chunk()`**: Receives `AudioChunk`, feeds the `AudioVisualiser`, checks for digital silence, and routes frames through the active `VadPolicy` [src-tauri/src/audio_toolkit/audio/sink.rs:172-191]().
- **`CaptureSink::finish()`**: Returns a `CapturedAudio` struct containing filtered samples, silence flags, and diagnostic VAD tail reports [src-tauri/src/audio_toolkit/audio/sink.rs:141-164]().

```mermaid
flowchart TD
    AudioChunk["AudioChunk"] --> CheckReady["CaptureSink::ready.take()"]
    CheckReady --> CheckSilence["AudioChunk::is_digital_silence()"]
    CheckSilence --> FeedViz["AudioVisualiser::feed()"]
    FeedViz --> LevelCallback["on_levels(levels)"]
    FeedViz --> PolicyCheck{"VadPolicy"}
    
    PolicyCheck -->|Disabled| DirectEmit["CaptureSink::emit()"]
    PolicyCheck -->|Offline/Streaming| VADProc["SmoothedVad::push_frame()"]
    
    subgraph "CaptureSink Code Architecture [src/audio_toolkit/audio/sink.rs]"
        AudioChunk
        CheckReady
        CheckSilence
        FeedViz
        PolicyCheck
        DirectEmit
        VADProc
    end
```

Sources: [src-tauri/src/audio_toolkit/audio/sink.rs:84-191]()

### Audio Visualization

The `AudioVisualiser` struct uses `rustfft` to compute frequency bucket levels for the UI recording overlay [src-tauri/src/audio_toolkit/audio/visualizer.rs:15-24](). It applies a pre-computed Hann window, removes the DC component, calculates the logarithmic frequency spectrum across 16 buckets, adapts a slow noise floor (`NOISE_ALPHA`), and normalizes values to a `0.0`–`1.0` range [src-tauri/src/audio_toolkit/audio/visualizer.rs:27-155]().

Sources: [src-tauri/src/audio_toolkit/audio/visualizer.rs:15-155]()

## Voice Activity Detection (VAD)

### `SmoothedVad` and `SileroVad`

Handy uses a composite VAD architecture where `SmoothedVad` wraps an inner detector (such as `SileroVad`) to apply pre-roll buffering and post-speech hangover logic [src-tauri/src/audio_toolkit/vad/smoothed.rs:13-45](), [src-tauri/src/audio_toolkit/vad/silero.rs:11-57]().

- **`SmoothedVad::push_frame()`**: Buffers incoming frames for pre-roll (`prefill_frames`), evaluates speech probability via the inner VAD, tracks consecutive voice frames (`onset_frames`), and maintains speech state across silence via `hangover_frames` [src-tauri/src/audio_toolkit/vad/smoothed.rs:54-120]().
- **`SmoothedVad::tail_report()`**: Provides an end-of-recording diagnostic snapshot counting withheld trailing frames and voiced frames at stop boundaries [src-tauri/src/audio_toolkit/vad/smoothed.rs:132-154]().
- **`SileroVad`**: Implements `VoiceActivityDetector` and `SpeechScorer` using a loaded GONN/GGUF model session (`transcribe_cpp::VadSession`) to score frames against a confidence threshold [src-tauri/src/audio_toolkit/vad/silero.rs:11-110]().

Sources: [src-tauri/src/audio_toolkit/vad/smoothed.rs:13-164](), [src-tauri/src/audio_toolkit/vad/silero.rs:11-110]()

## Device Management, Permissions, and Feedback

### Device Enumeration and Audio Feedback

Audio output devices are listed via `list_output_devices()`, interacting with `cpal` hosts [src-tauri/src/audio_toolkit/audio/device.rs:8-40](). Sound feedback (start/stop tones) is managed by `audio_feedback`, which resolves sound paths based on `SoundTheme` and plays audio asynchronously or blocking via `rodio` device sinks [src-tauri/src/audio_feedback.rs:13-137]().

Platform microphone permissions are queried via Tauri commands such as `get_windows_microphone_permission_status()` and `open_microphone_privacy_settings()` [src-tauri/src/commands/audio.rs:30-168]().

Sources: [src-tauri/src/commands/audio.rs:30-168](), [src-tauri/src/audio_toolkit/audio/device.rs:8-40](), [src-tauri/src/audio_feedback.rs:13-137]()

---

# Page: Platform-Specific Features

# Platform-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/resources/handy_warning.png](src-tauri/resources/handy_warning.png)
- [src-tauri/resources/tray_idle_warning.png](src-tauri/resources/tray_idle_warning.png)
- [src-tauri/resources/tray_idle_warning_dark.png](src-tauri/resources/tray_idle_warning_dark.png)
- [src-tauri/src/helpers/clamshell.rs](src-tauri/src/helpers/clamshell.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/secure_input.rs](src-tauri/src/secure_input.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src/components/settings/ClamshellMicrophoneSelector.tsx](src/components/settings/ClamshellMicrophoneSelector.tsx)

</details>



This page documents platform-specific implementations and features for macOS, Windows, and Linux. Handy leverages native platform APIs, specialized crates, and custom compilation hooks to provide reliable functionality across operating systems, including advanced overlay window management, secure input fallback, hardware-specific detection, WebKit renderer selection, and native library staging.

For general input and clipboard handling, see [5.3. Clipboard and Input System](). For recording overlay implementation details, see [5.5. Recording Overlay System]().

## Platform Dependencies and Build Configuration

Handy declares platform-specific dependencies conditionally in its `Cargo.toml` and configures linking parameters in `src-tauri/build.rs` [src-tauri/build.rs:1-40]().

**Title: Platform-Specific Dependency Tree**
```mermaid
graph TB
    subgraph "PlatformSpecificDependencies"
        Cargo["Cargo.toml"]
        
        subgraph macOS["macOS (target_os = 'macos')"]
            NSPanel["tauri-nspanel<br/>NSPanel integration"]
            Metal["transcribe-rs<br/>whisper-metal feature"]
        end
        
        subgraph Windows["Windows (cfg(windows))"]
            WinCrate["windows<br/>Win32 APIs"]
            DirectML["transcribe-rs<br/>ort-directml feature"]
            VulkanWin["transcribe-rs<br/>whisper-vulkan feature"]
            WinReg["winreg<br/>Registry access"]
        end
        
        subgraph Linux["Linux (target_os = 'linux')"]
            GTKLayer["gtk-layer-shell<br/>Overlay positioning"]
            GTK["gtk<br/>UI components"]
            VulkanLin["transcribe-rs<br/>whisper-vulkan feature"]
        end
    end
    
    Cargo --> macOS
    Cargo --> Windows
    Cargo --> Linux
```

Sources: [src-tauri/build.rs:1-40]()

---

## macOS-Specific Features

### Hardware and Entitlements
Handy requires specific entitlements to access hardware on macOS, defined in configuration property lists:
- **Microphone Access**: Explicitly requested for speech transcription.
- **Usage Description**: `NSMicrophoneUsageDescription` provides the system permission prompt text.

### Clamshell and Laptop Detection
Handy includes specialized logic for MacBook users to handle specific hardware states:
- **`is_clamshell`**: Queries the macOS IORegistry via the `ioreg` command for `AppleClamshellState` to determine if the laptop lid is closed while connected to an external display [src-tauri/src/helpers/clamshell.rs:9-26]().
- **`is_laptop`**: Uses the `pmset -g batt` command to check for `InternalBattery` presence, distinguishing laptops from desktop Macs [src-tauri/src/helpers/clamshell.rs:35-46]().
- **Frontend Integration**: The `ClamshellMicrophoneSelector` component uses `commands.isLaptop` to offer specialized audio device settings only when relevant [src/components/settings/ClamshellMicrophoneSelector.tsx:27-50]().

### Native Overlay (`NSPanel`)
The recording overlay on macOS is implemented using `tauri-nspanel`.
- **Panel Configuration**: Configured as a floating panel that cannot become the key window, preventing focus theft from the user's current editor [src-tauri/src/overlay.rs:27-34]().
- **Positioning**: Uses specific offsets (`OVERLAY_TOP_OFFSET: 46.0`) to avoid overlapping the macOS menu bar [src-tauri/src/overlay.rs:69]().

### Secure Input Detection and Fallback
macOS "Secure Event Input" blocks global key taps (`rdev`) when focus is on password fields or terminal sessions.
- **Monitoring**: Handy polls `IsSecureEventInputEnabled()` via the Carbon framework [src-tauri/src/secure_input.rs:137-145]().
- **Carbon Fallback**: When secure input is sustained, Handy shadow-registers vulnerable keyed bindings through the Carbon-backed Tauri global-shortcut path [src-tauri/src/secure_input.rs:13-17]().
- **Diagnostics**: Provides a count-only keyboard diagnostic to help users troubleshoot blocked shortcuts without logging key identities [src-tauri/src/secure_input.rs:48-59]().

Sources: [src-tauri/src/helpers/clamshell.rs:1-46](), [src/components/settings/ClamshellMicrophoneSelector.tsx:14-50](), [src-tauri/src/overlay.rs:26-69](), [src-tauri/src/secure_input.rs:1-145]()

---

## Windows-Specific Features

### Win32 Integration and Topmost Window
Handy uses the `windows` crate to interact with the Win32 subsystem for window management:
- **`force_overlay_topmost`**: Uses Win32 `SetWindowPos` API with `HWND_TOPMOST` and `SWP_NOACTIVATE` to ensure the overlay stays above all windows without stealing focus [src-tauri/src/overlay.rs:151-176]().
- **Positioning**: Uses smaller offsets (`OVERLAY_TOP_OFFSET: 4.0`) since there is no top-aligned system menu bar [src-tauri/src/overlay.rs:70-71]().

### Vulkan Loader Layer Suppression
To avoid overlay and capture layer crashes (#2049), Handy sets `VK_LOADER_LAYERS_DISABLE = "~implicit~"` during early startup before backend initialization, unless overridden by user environment variables (`HANDY_KEEP_VULKAN_IMPLICIT_LAYERS`) [src-tauri/src/main.rs:10-19]().

### VC++ Runtime DLL Staging
Handy's native stack links the Visual C++ runtime dynamically (`/MD`). During build time (`src-tauri/build.rs`), Handy stages required runtime DLLs (`msvcp140.dll`, `vcruntime140.dll`) beside `handy.exe` to ensure compatibility on machines lacking a current redistributable package [src-tauri/build.rs:70-133]().

Sources: [src-tauri/src/main.rs:10-19](), [src-tauri/src/overlay.rs:70-176](), [src-tauri/build.rs:70-133]()

---

## Linux-Specific Features

### Overlay and GTK Layer Shell
On Linux, Handy uses `gtk-layer-shell` to manage the recording overlay on Wayland and X11 compositors:
- **Layer Initialization**: `init_gtk_layer_shell` sets the window to the `Overlay` layer and sets keyboard interactivity to `None` [src-tauri/src/overlay.rs:121-146]().
- **Configuration**: Uses `set_size_request` and `resize(1, 1)` to enforce dimensions since layer surfaces derive sizing from GTK requests [src-tauri/src/overlay.rs:101-116]().
- **Environment Overrides**: Can be disabled via `HANDY_NO_GTK_LAYER_SHELL=1` [src-tauri/src/overlay.rs:122-125]().

### WebKitGTK Renderer Policy
WebKitGTK 2.54 composites only damaged regions. On the plain shared-memory path (`WEBKIT_DISABLE_DMABUF_RENDERER=1`), partial frames render with transparent backgrounds outside the damage region, causing ghosting on frameless overlay windows. Handy evaluates the linked WebKitGTK version (`src-tauri/src/webkit_renderer.rs`) and applies `WEBKIT_DMABUF_RENDERER_FORCE_SHM=1` for version `>= 2.54`, or falls back to `WEBKIT_DISABLE_DMABUF_RENDERER=1` for older releases [src-tauri/src/webkit_renderer.rs:23-50]().

### Rpath and Shared Library Staging
Build scripts bake an `$ORIGIN`-relative rpath (`-Wl,-rpath,$ORIGIN/../lib/Handy:$ORIGIN/../lib`) into the Linux binary so it locates `libtranscribe` and dynamic GGML backend modules co-located in package-private directories (`/usr/lib/Handy`) [src-tauri/build.rs:18-20]().

Sources: [src-tauri/src/overlay.rs:101-146](), [src-tauri/src/webkit_renderer.rs:1-65](), [src-tauri/build.rs:18-20]()

---

## System Integration Data Flow

**Title: Platform-Specific Window Management Flow**
```mermaid
graph TD
    subgraph "WindowManagementFlow"
        OverlayManager["OverlayManager"] --> |"Show Overlay"| OS_Check{"OS Check"}
        
        OS_Check --> |"target_os = 'macos'"| NSPanel["tauri_nspanel::PanelBuilder<br/>(Floating Panel)"]
        OS_Check --> |"target_os = 'windows'"| Win32["Win32 SetWindowPos<br/>(HWND_TOPMOST)"]
        OS_Check --> |"target_os = 'linux'"| GTKLayer["init_gtk_layer_shell<br/>(Layer::Overlay)"]

        NSPanel --> |"Positioning"| Offset_Mac["OVERLAY_TOP_OFFSET: 46.0"]
        Win32 --> |"Positioning"| Offset_Win["OVERLAY_TOP_OFFSET: 4.0"]
        GTKLayer --> |"Positioning"| Offset_Lin["OVERLAY_TOP_OFFSET: 4.0"]
    end
```

Sources: [src-tauri/src/overlay.rs:27-176]()

---

# Page: Core Backend Systems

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

# Page: Manager Architecture

# Manager Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/managers/mod.rs](src-tauri/src/managers/mod.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



## Purpose and Scope

This page details the Manager Pattern implementation in Handy's Rust backend (`src-tauri/src/managers/`), explaining how domain managers are initialized, wrapped in `Arc` for thread-safe shared state, stored in Tauri's managed state registry, and injected into commands and background coordinators. For specific functional domains, see [Audio Recording Manager](4.2), [Model Manager](4.3), [Transcription Manager](4.4), and [History Manager](4.5).

Sources: [src-tauri/src/lib.rs:43-47](), [src-tauri/src/managers/mod.rs:1-7]()

## Overview of the Manager Pattern

Handy's backend architecture isolates concerns across domain-specific managers and central coordinator modules:

| Component / Struct | Module Path | Primary Responsibility |
|-----------|-------------|------------------------|
| `AudioRecordingManager` | [src-tauri/src/managers/audio.rs]() | Microphone stream management, Voice Activity Detection (VAD) integration, and recording state machine. |
| `ModelManager` | [src-tauri/src/managers/model.rs]() | Model discovery, catalog seeding, download with resume capability, extraction handling, and lifecycle management. |
| `TranscriptionManager` | [src-tauri/src/managers/transcription.rs]() | Transcription engine orchestration, streaming vs batch inference, and model loading/unloading. |
| `TranscriptionJobManager` | [src-tauri/src/managers/transcription_jobs.rs]() | Managing background transcription job queues and worker execution. |
| `HistoryManager` | [src-tauri/src/managers/history.rs]() | SQLite-based history storage, audio and transcript persistence, retention policies, and query interfaces. |
| `TranscriptionCoordinator` | [src-tauri/src/transcription_coordinator.rs]() | Maintaining process state coherence and serializing lifecycle events. |

Each manager is a self-contained Rust module owning its respective domain state. The `TranscriptionCoordinator` coordinates state transitions across these managers and serializes inputs via background workers to prevent race conditions [src-tauri/src/transcription_coordinator.rs]().

Sources: [src-tauri/src/lib.rs:43-51](), [src-tauri/src/managers/mod.rs:1-7]()

## Manager Initialization Flow

Managers are initialized during application startup inside core initialization routines orchestrated by Tauri's setup lifecycle hook in `src-tauri/src/lib.rs`.

### Initialization Sequence

**Diagram: Manager Initialization Flow**

```mermaid
graph TB
    Setup["tauri::Builder::setup<br/>[src-tauri/src/lib.rs]"]
    ManageCoord["app.manage(TranscriptionCoordinator::new)<br/>[src-tauri/src/lib.rs]"]
    InitCore["initialize_core_logic(&app_handle)<br/>[src-tauri/src/lib.rs]"]
    CreateModel["ModelManager::new<br/>[src-tauri/src/managers/model.rs]"]
    CreateTrans["TranscriptionManager::new<br/>[src-tauri/src/managers/transcription.rs]"]
    CreateAudio["AudioRecordingManager::new<br/>[src-tauri/src/managers/audio.rs]"]
    CreateHistory["HistoryManager::new<br/>[src-tauri/src/managers/history.rs]"]
    ManageAudio["app_handle.manage(recording_manager)<br/>[src-tauri/src/lib.rs]"]
    ManageModel["app_handle.manage(model_manager)<br/>[src-tauri/src/lib.rs]"]
    ManageTrans["app_handle.manage(transcription_manager)<br/>[src-tauri/src/lib.rs]"]
    ManageHistory["app_handle.manage(history_manager)<br/>[src-tauri/src/lib.rs]"]
    Ready["Managers ready for command access"]
    
    Setup --> ManageCoord
    ManageCoord --> InitCore
    InitCore --> CreateModel
    CreateModel --> CreateTrans
    CreateTrans --> CreateAudio
    CreateAudio --> CreateHistory
    CreateHistory --> ManageAudio
    ManageAudio --> ManageModel
    ManageModel --> ManageTrans
    ManageTrans --> ManageHistory
    ManageHistory --> Ready
```

The initialization proceeds in two distinct phases:
1. The Tauri `setup` callback creates and registers the `TranscriptionCoordinator` into Tauri managed state [src-tauri/src/lib.rs]().
2. It invokes core initialization routines to instantiate domain managers [src-tauri/src/lib.rs]().

Within initialization:
- Each manager is instantiated and wrapped in an `Arc::new()` smart pointer [src-tauri/src/lib.rs:48-49]().
- `TranscriptionManager` is instantiated with references to coordinate model file resolution [src-tauri/src/managers/transcription.rs]().
- `AudioRecordingManager` is wired with stream routers provided by `TranscriptionManager` [src-tauri/src/managers/audio.rs]().
- All core managers are registered into Tauri's state container using `app_handle.manage()` [src-tauri/src/lib.rs]().

Sources: [src-tauri/src/lib.rs:43-54](), [src-tauri/src/managers/mod.rs:1-7]()

## Arc-Wrapped State Management

All managers are wrapped in `Arc<T>` (Atomic Reference Counted smart pointers) [src-tauri/src/lib.rs:49]() to allow thread-safe shared ownership across asynchronous Tauri commands, background worker threads, and event listeners.

### Why Arc is Required
Tauri commands execute concurrently across multiple threads in the Tokio runtime. Simultaneous operations require safe concurrent access. `Arc` provides:
- **Shared Ownership**: Multiple subsystems and command handlers hold references to the same manager instance without duplication.
- **Thread Safety**: Reference counting is atomic (`AtomicUsize`), ensuring safe drops and cloning across threads.
- **Zero-Cost Cloning**: `Arc::clone()` increments the reference counter rather than copying underlying heap data.

### Creation Pattern
Managers are wrapped during initialization:
```rust
let recording_manager = Arc::new(
    AudioRecordingManager::new(app_handle, transcription_manager.stream_router())
        .expect("Failed to initialize recording manager"),
);
```
Unwrapping via `.expect()` ensures fast failure if core hardware dependencies (such as microphone access or database files) fail to initialize.

Sources: [src-tauri/src/lib.rs:43-49](), [src-tauri/src/managers/audio.rs](), [src-tauri/src/managers/model.rs]()

## Manager Dependencies and Injection

Managers have explicit dependencies injected during construction, avoiding global variables and decoupling subsystems.

**Diagram: Manager Dependency Injection**

```mermaid
graph TB
    AppHandle["AppHandle<br/>[tauri::AppHandle]"]
    ARM["AudioRecordingManager<br/>[src-tauri/src/managers/audio.rs]"]
    MM["ModelManager<br/>[src-tauri/src/managers/model.rs]"]
    TM["TranscriptionManager<br/>[src-tauri/src/managers/transcription.rs]"]
    HM["HistoryManager<br/>[src-tauri/src/managers/history.rs]"]
    TC["TranscriptionCoordinator<br/>[src-tauri/src/transcription_coordinator.rs]"]
    
    AppHandle -->|"new(app_handle)"| MM
    AppHandle -->|"new(app_handle, model_manager)"| TM
    MM -->|"Arc clone"| TM
    AppHandle -->|"new(app_handle, stream_router)"| ARM
    TM -->|"stream_router()"| ARM
    AppHandle -->|"new(app_handle)"| HM
    AppHandle -->|"new(app_handle)"| TC
    
    TM -.->|"uses ModelManager for<br/>loading model files"| MM
    TC -.->|"coordinates state via<br/>managed state access"| TM
    TC -.->|"coordinates state via<br/>managed state access"| ARM
```

### Explicit Dependency Injection
The `TranscriptionManager` takes an `Arc<ModelManager>` reference so it can inspect and load model weights from disk [src-tauri/src/managers/transcription.rs](). The `AudioRecordingManager` accepts a stream router from `TranscriptionManager` to channel live audio frames into VAD and streaming pipelines [src-tauri/src/managers/audio.rs]().

### Implicit Dependency via Managed State
Coordinators and event handlers retrieve managers on-demand using Tauri's type-safe state extraction (`app.state::<Arc<T>>()`) rather than holding hard references [src-tauri/src/transcription_coordinator.rs]().

Sources: [src-tauri/src/lib.rs:43-51](), [src-tauri/src/transcription_coordinator.rs](), [src-tauri/src/managers/mod.rs:1-7]()

## Tauri Managed State and Command Injection

Tauri exposes managed state to backend command handlers via the `State<'_, T>` extractor parameter.

### Registration and Access Pattern

**Diagram: Command to Manager Access Flow**

```mermaid
graph LR
    Command["Tauri Command<br/>[#[tauri::command]]"]
    StateParam["State<'_, Arc<ModelManager>>"]
    ManagedState["Tauri Managed State<br/>[tauri::Manager::state]"]
    ManagerInstance["Arc<ModelManager>"]
    
    Command -->|"declares"| StateParam
    StateParam -->|"retrieves from"| ManagedState
    ManagedState -->|"returns reference"| ManagerInstance
    ManagerInstance -->|"invokes methods e.g. get_available_models()"| Command
```

Commands declare dependencies on `Arc<T>` wrapped managers directly in their function signatures:
```rust
#[tauri::command]
pub async fn get_available_models(
    model_manager: tauri::State<'_, Arc<ModelManager>>,
) -> Result<Vec<ModelInfo>, String> {
    Ok(model_manager.get_available_models())
}
```
Tauri's dependency injection container resolves the type `Arc<ModelManager>` from the managed state registry initialized during setup [src-tauri/src/lib.rs]().

Sources: [src-tauri/src/lib.rs:43-54](), [src-tauri/src/managers/model.rs]()

## Core Components Summary

| Component | Purpose | Key State Managed |
|-----------|---------|-------------------|
| `AudioRecordingManager` | Manages microphone streams and VAD | Active stream handles, VAD instance, recording state machine [src-tauri/src/managers/audio.rs]() |
| `ModelManager` | Handles catalog downloads and paths | Available models list, download tasks, file storage paths [src-tauri/src/managers/model.rs]() |
| `TranscriptionManager` | Orchestrates inference engines | Active engine state, stream router, loaded model instances [src-tauri/src/managers/transcription.rs]() |
| `TranscriptionJobManager` | Manages asynchronous job execution | Queue state, active background tasks [src-tauri/src/managers/transcription_jobs.rs]() |
| `HistoryManager` | Persists records to SQLite | Database connection pool, retention settings [src-tauri/src/managers/history.rs]() |
| `TranscriptionCoordinator` | Serializes lifecycle events | Current processing stage, debounce timers [src-tauri/src/transcription_coordinator.rs]() |

Sources: [src-tauri/src/lib.rs:43-51](), [src-tauri/src/managers/mod.rs:1-7](), [src-tauri/src/transcription_coordinator.rs]()

---

# Page: Audio Recording Manager

# Audio Recording Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/actions.rs](src-tauri/src/actions.rs)
- [src-tauri/src/audio_feedback.rs](src-tauri/src/audio_feedback.rs)
- [src-tauri/src/audio_toolkit/audio/device.rs](src-tauri/src/audio_toolkit/audio/device.rs)
- [src-tauri/src/audio_toolkit/audio/mod.rs](src-tauri/src/audio_toolkit/audio/mod.rs)
- [src-tauri/src/audio_toolkit/mod.rs](src-tauri/src/audio_toolkit/mod.rs)
- [src-tauri/src/audio_toolkit/utils.rs](src-tauri/src/audio_toolkit/utils.rs)
- [src-tauri/src/commands/audio.rs](src-tauri/src/commands/audio.rs)
- [src-tauri/src/managers/audio.rs](src-tauri/src/managers/audio.rs)
- [src-tauri/src/managers/transcription.rs](src-tauri/src/managers/transcription.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src/components/settings/MuteWhileRecording.tsx](src/components/settings/MuteWhileRecording.tsx)

</details>



## Purpose and Scope

The `AudioRecordingManager` handles microphone input capture, voice activity detection (VAD), and audio recording state management `[src-tauri/src/managers/audio.rs:1-20]`. It provides two operational modes (always-on and on-demand), system-wide audio muting during recording, and device selection including clamshell mode support for laptops `[src-tauri/src/managers/audio.rs:1-20]`. This manager is one of the core backend managers that comprise Handy's audio transcription pipeline `[src-tauri/src/managers/transcription.rs:1-15]`.

For model management and transcription inference, see [Transcription Manager](4.4). For the complete audio processing flow including resampling and VAD, see [Audio Processing Pipeline](3.4). For settings that configure audio behavior, see [Settings System](5.1).

Sources: [src-tauri/src/managers/audio.rs:1-20](), [src-tauri/src/managers/transcription.rs:1-15]()

---

## Architecture Overview

The `AudioRecordingManager` bridges high-level recording commands with the low-level `AudioRecorder` toolkit `[src-tauri/src/managers/audio.rs:1-50]`.

### Audio System Component Map

```mermaid
graph TB
    subgraph "AudioRecordingManager"
        ARM["AudioRecordingManager [src-tauri/src/managers/audio.rs]"]
        State["RecordingState"]
        Mode["MicrophoneMode"]
        Recorder["ArcMutexOptionAudioRecorder"]
    end
    
    subgraph "Audio Toolkit"
        AudioRec["AudioRecorder [src-tauri/src/audio_toolkit/audio/mod.rs]"]
        SmoothedVAD["SmoothedVad [src-tauri/src/audio_toolkit/vad/]"]
        SileroVAD["SileroVad [src-tauri/src/audio_toolkit/vad/]"]
    end
    
    subgraph "System Integration"
        Mute["set_mute [src-tauri/src/managers/audio.rs]"]
    end
    
    ARM --> State
    ARM --> Mode
    ARM --> Recorder
    Recorder --> AudioRec
    AudioRec --> SmoothedVAD
    SmoothedVAD --> SileroVAD
    ARM --> Mute
```

Sources: [src-tauri/src/managers/audio.rs:1-110](), [src-tauri/src/audio_toolkit/audio/mod.rs:1-13]()

---

## Core Data Structures

The `AudioRecordingManager` maintains several synchronized state variables wrapped in `Arc<Mutex<T>>` for thread-safe access `[src-tauri/src/managers/audio.rs:1-100]`:

| Field | Type | Purpose |
|-------|------|---------|
| `state` | `Arc<Mutex<RecordingState>>` | Current recording state (Idle or Recording with binding_id) `[src-tauri/src/managers/audio.rs:1-100]` |
| `mode` | `Arc<Mutex<MicrophoneMode>>` | Operating mode (AlwaysOn or OnDemand) `[src-tauri/src/managers/audio.rs:1-100]` |
| `app_handle` | `tauri::AppHandle` | Reference to Tauri application for settings and events `[src-tauri/src/managers/audio.rs:1-100]` |
| `recorder` | `Arc<Mutex<Option<AudioRecorder>>>` | Underlying audio recorder instance `[src-tauri/src/managers/audio.rs:1-100]` |
| `is_open` | `Arc<Mutex<bool>>` | Whether microphone stream is currently open `[src-tauri/src/managers/audio.rs:1-100]` |
| `is_recording` | `Arc<Mutex<bool>>` | Whether actively recording audio `[src-tauri/src/managers/audio.rs:1-100]` |
| `did_mute` | `Arc<Mutex<bool>>` | Whether system audio was muted by this manager `[src-tauri/src/managers/audio.rs:1-100]` |

### RecordingState Enum
The `binding_id` field tracks which keyboard shortcut initiated the recording, ensuring only that same shortcut can stop it `[src-tauri/src/managers/audio.rs:1-100]`.

### MicrophoneMode Enum
Controls whether the audio stream is kept alive continuously or opened on-demand `[src-tauri/src/managers/audio.rs:1-100]`.

Sources: [src-tauri/src/managers/audio.rs:1-100]()

---

## Microphone Modes

```mermaid
stateDiagram-v2
    [*] --> Closed: "OnDemandMode"
    [*] --> Open: "AlwaysOnMode"
    
    state OnDemand {
        Closed --> Open: "try_start_recording"
        Open --> Recording: "start"
        Recording --> Closed: "stop_recording"
    }
    
    state AlwaysOn {
        Open --> Recording: "try_start_recording"
        Recording --> Open: "stop_recording"
    }
```

### AlwaysOn Mode
In `AlwaysOn` mode, the microphone stream remains continuously open, providing the lowest possible latency (~0ms to start recording) `[src-tauri/src/managers/audio.rs:1-150]`.

### OnDemand Mode
In `OnDemand` mode, the microphone stream opens only during active recordings with a small startup delay (~50ms to open device) `[src-tauri/src/managers/audio.rs:1-150]`.

Sources: [src-tauri/src/managers/audio.rs:1-150]()

---

## Recording Lifecycle

```mermaid
sequenceDiagram
    participant Action as "TranscribeAction"
    participant ARM as "AudioRecordingManager"
    participant Rec as "AudioRecorder"
    
    Action->>ARM: "try_start_recording(binding_id)"
    ARM->>Rec: "start()"
    ARM->>ARM: "state = Recording"
    loop "While Recording"
        Rec->>ARM: "emit_levels()"
    end
    Action->>ARM: "stop_recording(binding_id)"
    ARM->>Rec: "stop()"
    Rec->>ARM: "Return samples"
    ARM->>ARM: "state = Idle"
```

### Starting and Stopping
The `try_start_recording()` method verifies the manager is `Idle`, ensures the stream is open (in `OnDemand` mode), and calls `recorder.start()` `[src-tauri/src/managers/audio.rs:1-150]`. The `stop_recording()` method validates the `binding_id` and stops the recorder `[src-tauri/src/managers/audio.rs:1-150]`. Cancellation is handled via utility routines `[src-tauri/src/utils.rs:100-134]`.

Sources: [src-tauri/src/managers/audio.rs:1-150](), [src-tauri/src/utils.rs:100-134]()

---

## System Muting and Audio Feedback

Handy can mute system audio output during recording and provide audio feedback via sounds `[src-tauri/src/managers/audio.rs:25-145]`, `[src-tauri/src/audio_feedback.rs:49-57]`.

### Platform-Specific Muting
- **Windows**: Uses `IAudioEndpointVolume` via COM `[src-tauri/src/managers/audio.rs:33-67]`, `[src-tauri/src/managers/audio.rs:120-145]`.
- **Linux**: Uses `wpctl`, `pactl`, or `amixer` `[src-tauri/src/managers/audio.rs:69-101]`, `[src-tauri/src/managers/audio.rs:147-197]`.
- **macOS**: Uses `osascript` to execute AppleScript `[src-tauri/src/managers/audio.rs:103-112]`.

### Audio Feedback
Handy plays sounds to signal recording start/stop asynchronously using the `rodio` crate based on the selected `SoundTheme` `[src-tauri/src/audio_feedback.rs:49-82]`, `[src-tauri/src/audio_feedback.rs:98-137]`.

Sources: [src-tauri/src/managers/audio.rs:25-197](), [src-tauri/src/audio_feedback.rs:49-137]()

---

## Audio Pipeline and VAD

Handy uses `SileroVad` and `SmoothedVad` for voice activity detection `[src-tauri/src/audio_toolkit/vad/]` and `FrameResampler` for sample rate conversion `[src-tauri/src/audio_toolkit/audio/mod.rs:1-13]`. Live frames can be fed into the `StreamRouter` for real-time transcription `[src-tauri/src/managers/transcription.rs:121-180]`.

Sources: [src-tauri/src/audio_toolkit/mod.rs:1-19](), [src-tauri/src/managers/transcription.rs:121-180]()

---

## Device Selection and Clamshell Mode

Device selection uses user settings or clamshell mode checks `[src-tauri/src/managers/audio.rs:1-200]`, falling back to the system default input device when necessary `[src-tauri/src/managers/audio.rs:1-200]`.

Sources: [src-tauri/src/managers/audio.rs:1-200]()

---

# Page: Model Manager

# Model Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/mirror_models.py](scripts/mirror_models.py)
- [src-tauri/src/catalog/catalog.json](src-tauri/src/catalog/catalog.json)
- [src-tauri/src/catalog/mod.rs](src-tauri/src/catalog/mod.rs)
- [src-tauri/src/commands/models.rs](src-tauri/src/commands/models.rs)
- [src-tauri/src/managers/model.rs](src-tauri/src/managers/model.rs)
- [src-tauri/src/managers/model/download.rs](src-tauri/src/managers/model/download.rs)
- [src-tauri/src/managers/model/download/tests.rs](src-tauri/src/managers/model/download/tests.rs)
- [src-tauri/src/managers/model_capabilities.rs](src-tauri/src/managers/model_capabilities.rs)
- [src-tauri/src/portable.rs](src-tauri/src/portable.rs)
- [src/components/settings/LanguageSelector.tsx](src/components/settings/LanguageSelector.tsx)
- [src/components/settings/general/ModelSettingsCard.tsx](src/components/settings/general/ModelSettingsCard.tsx)
- [src/lib/constants/languages.ts](src/lib/constants/languages.ts)

</details>



## Purpose and Scope

The `ModelManager` subsystem is responsible for model discovery, catalog synchronization, resumable downloads, integrity verification, archive extraction, custom model registration, and filesystem path resolution. It maintains metadata for available speech-to-text models and handles both file-based models (such as `.gguf`) and directory-based models. 

**Boundary of Responsibilities:**
- **`ModelManager`:** Download orchestration, archive extraction, Hugging Face Hub integration via `hf-hub`, metadata registry, catalog parsing, and disk status tracking [src-tauri/src/managers/model.rs:260-357]().
- **`TranscriptionManager`:** Engine instantiation, model loading into memory, and inference execution [src-tauri/src/managers/transcription.rs:65-76]().

Sources: [src-tauri/src/managers/model.rs:260-357](), [src-tauri/src/managers/transcription.rs:65-76]()

---

## Model Manager Architecture & State

The `ModelManager` struct coordinates model state, local storage paths, and lifecycle operations. It is initialized during application startup and registered into Tauri's managed state [src-tauri/src/commands/models.rs:11-152]().

When operating in portable mode, user data directories and Hugging Face home directories are relocated alongside the executable via `crate::portable` [src-tauri/src/portable.rs:14-53]().

```mermaid
graph TB
    subgraph ModelManagerStruct ["ModelManagerStructFields"]
        app_handle["app_handle: AppHandle"]
        models_dir["models_dir: PathBuf"]
        available_models["available_models: Mutex<HashMap<String, ModelInfo>>"]
        cancel_flags["cancel_flags: Arc<Mutex<HashMap<String, Arc<AtomicBool>>>>"]
        extracting_models["extracting_models: Arc<Mutex<HashSet<String>>>"]
    end
    
    subgraph PublicMethods ["CorePublicMethods"]
        get_available_models["get_available_models() -> Vec<ModelInfo>"]
        get_model_info["get_model_info(model_id) -> Option<ModelInfo>"]
        download_model["download_model(model_id) -> Result<()>"]
        delete_model["delete_model(model_id) -> Result<()>"]
        get_model_path["get_model_path(model_id) -> Result<PathBuf>"]
    end
    
    subgraph Initialization ["InitializationSequence"]
        new_constructor["ModelManager::new(app_handle)"]
        app_data["crate::portable::app_data_dir()"]
        update_status["update_download_status()"]
    end
    
    new_constructor --> app_data
    app_data --> update_status
    update_status --> available_models_map["available_models"]
    
    get_available_models --> available_models_map
    get_model_info --> available_models_map
    download_model --> models_dir
    delete_model --> models_dir
    get_model_path --> models_dir
```
Sources: [src-tauri/src/managers/model.rs:260-275](), [src-tauri/src/portable.rs:14-53](), [src-tauri/src/commands/models.rs:11-143]()

---

## Model Discovery, Catalog, and Capabilities

Handy utilizes a static catalog (`catalog.json`) embedded into the binary at build time [src-tauri/src/catalog/mod.rs:1-19](). Each entry is normalized into a `ModelDescriptor`, which combines with a live `DiskStatus` to yield frontend-facing `ModelInfo` objects [src-tauri/src/managers/model.rs:134-179]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
        HFCards["HuggingFaceCardMetadata"]
        GGUFHeaders["GGUFFileHeaders"]
        CurationRules["EditorialCurationRules"]
    end
    
    subgraph CodeEntitySpace ["CodeEntitySpace"]
        CatalogJson["src-tauri/src/catalog/catalog.json"]
        CatalogMod["src-tauri/src/catalog/mod.rs"]
        ModelDescriptor["ModelDescriptor"]
        HeaderProbe["GgufHeaderProber"]
    end
    
    HFCards --> CatalogJson
    GGUFHeaders --> CatalogJson
    CurationRules --> CatalogJson
    CatalogJson --> CatalogMod
    CatalogMod --> ModelDescriptor
    GGUFHeaders --> HeaderProbe
```
Sources: [src-tauri/src/catalog/mod.rs:1-19](), [src-tauri/src/catalog/mod.rs:117-120](), [src-tauri/src/managers/model.rs:134-179](), [src-tauri/src/managers/model_capabilities.rs:148-164]()

### Model Sources

Models are obtained via routing discriminants defined in `ModelSource` [src-tauri/src/managers/model.rs:27-42]():
- `ModelSource::Url`: Direct HTTP download from static mirrors (such as `blob.handy.computer`) with optional SHA-256 integrity verification [src-tauri/src/managers/model.rs:30-34]().
- `ModelSource::HuggingFace`: Fetched via the `hf-hub` crate into a shared local cache using pinned revisions [src-tauri/src/managers/model.rs:35-38]().
- `ModelSource::Local`: User-provided custom models or files already present on disk [src-tauri/src/managers/model.rs:39-41]().

Sources: [src-tauri/src/managers/model.rs:27-42](), [src-tauri/src/catalog/mod.rs:36-36]()

---

## Model Lifecycle & Resumable Downloads

### Model State Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotDownloaded: Application starts
    
    NotDownloaded --> Downloading: download_model() called
    Downloading --> NotDownloaded: cancel_download() / Error
    Downloading --> Extracting: Archive download complete
    Downloading --> Downloaded: .bin / .gguf download complete
    
    Extracting --> Downloaded: Extraction successful
    Extracting --> NotDownloaded: Extraction failed
    
    Downloaded --> Loading: TranscriptionManager::load_model()
    Loading --> Ready: Model loaded in memory
    
    Ready --> Unloaded: Idle timeout / Manual unload
    
    Downloaded --> NotDownloaded: delete_model()
```
Sources: [src-tauri/src/managers/model.rs:260-357](), [src-tauri/src/commands/models.rs:41-143]()

### Download System and Resume Capability

The `ModelManager` implements resumable downloads via HTTP `Range` headers and integrates with `hf-hub` [src-tauri/src/managers/model/download.rs:1-173]().
1. **Partial Detection:** For HTTP URL sources, the manager checks for an existing `.partial` file and uses its byte length to formulate a `Content-Range` resume request [src-tauri/src/managers/model/download.rs:80-84]().
2. **Integrity Validation:** SHA-256 verification is performed post-download. On hash mismatch, the corrupt partial file is purged immediately [src-tauri/src/managers/model/download.rs:108-136]().
3. **Stall Watchdog:** Transfers are bounded by `DOWNLOAD_STALL_TIMEOUT` (60 seconds) to guard against wedged connections [src-tauri/src/managers/model/download.rs:27]().
4. **Rate Metering:** `RateMeter` tracks transfer velocity across a rolling 5-second window [src-tauri/src/managers/model/download.rs:43-78]().

Sources: [src-tauri/src/managers/model/download.rs:27-136](), [src-tauri/src/managers/model.rs:108-136]()

---

## Custom Model Support & Header Probing

Handy allows users to supply custom models by placing them in the designated models directory [src-tauri/src/commands/models.rs:26-38]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
        LocalFile["CustomGGUFFileOnDisk"]
        HeaderTags["GGUFMetadataTags"]
    end
    
    subgraph CodeEntitySpace ["CodeEntitySpace"]
        ScanLocal["rescan_local_models()"]
        Prober["GgufHeaderProber"]
        ProbeTrait["CapabilityProber"]
        ProbeStruct["CapabilityProbe"]
    end
    
    LocalFile --> ScanLocal
    ScanLocal --> Prober
    Prober --> ProbeTrait
    HeaderTags --> Prober
    Prober --> ProbeStruct
```
Sources: [src-tauri/src/commands/models.rs:26-38](), [src-tauri/src/managers/model_capabilities.rs:146-165]()

- **Discovery:** `rescan_local_models` scans custom directories and shared HF caches for files added since application startup [src-tauri/src/commands/models.rs:26-38]().
- **Header Probing:** `GgufHeaderProber` parses local GGUF headers to extract architecture, supported languages, and capabilities (`general.architecture`, `general.languages`, `stt.capability.*`) without loading full multi-gigabyte tensor weights into memory [src-tauri/src/managers/model_capabilities.rs:54-165]().

Sources: [src-tauri/src/commands/models.rs:26-38](), [src-tauri/src/managers/model_capabilities.rs:54-165]()

---

## Frontend Integration & Language Alignment

Language settings and capability mappings between models and the frontend UI are synchronized via `LanguageSelector.tsx` and `ModelSettingsCard.tsx` [src/components/settings/LanguageSelector.tsx:34-70](), [src/components/settings/general/ModelSettingsCard.tsx:9-44](). The backend normalizes language aliases using helper functions like `recognition_language` and `canonical_language_code` (`zh-Hans` $\to$ `zh`, `no` $\to$ `nb`) [src-tauri/src/managers/model.rs:68-91]().

Sources: [src/components/settings/LanguageSelector.tsx:34-70](), [src/components/settings/general/ModelSettingsCard.tsx:9-44](), [src-tauri/src/managers/model.rs:68-91]()

---

# Page: Transcription Manager

# Transcription Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/actions.rs](src-tauri/src/actions.rs)
- [src-tauri/src/commands/transcription.rs](src-tauri/src/commands/transcription.rs)
- [src-tauri/src/managers/audio.rs](src-tauri/src/managers/audio.rs)
- [src-tauri/src/managers/transcription.rs](src-tauri/src/managers/transcription.rs)
- [src-tauri/src/managers/transcription/job.rs](src-tauri/src/managers/transcription/job.rs)
- [src-tauri/src/managers/transcription_jobs.rs](src-tauri/src/managers/transcription_jobs.rs)
- [src-tauri/src/transcription_hook.rs](src-tauri/src/transcription_hook.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)

</details>



## Purpose and Scope

The `TranscriptionManager` coordinates all transcription operations in Handy, serving as the primary interface between the application and machine learning inference engines. It manages the lifecycle of ML models (loading, unloading, idle timeout), executes streaming vs. batch inference, orchestrates real-time streaming routes via `StreamRouter` [src-tauri/src/managers/transcription.rs:127-134](), leverages hardware accelerators through the `EngineSupervisor` [src-tauri/src/engine_supervisor:7-10](), and handles background transcription jobs via `TranscriptionJobManager` [src-tauri/src/managers/transcription_jobs.rs:90-94]().

For audio capture and VAD functionality, see [Audio Recording Manager](4.2). For model file management and downloads, see [Model Manager](4.3). For text post-processing with LLMs, see [Post-Processing System](5.4).

**Sources:** [src-tauri/src/managers/transcription.rs:1-177](), [src-tauri/src/managers/transcription_jobs.rs:90-94](), [src-tauri/src/engine_supervisor:7-10]()

## Overview and Responsibilities

The `TranscriptionManager` struct is initialized during application startup and stored in Tauri's managed state as `Arc<TranscriptionManager>` [src-tauri/src/commands/transcription.rs:43-49](). It provides the following core responsibilities:

| Responsibility | Description | Code Entity / Mechanism |
|----------------|-------------|-------------------------|
| **Model Loading** | Loads transcription models on-demand or proactively before recording | `initiate_model_load()` [src-tauri/src/managers/transcription.rs:684-704]() |
| **Engine Orchestration** | Wraps multiple ML engines (Whisper via `transcribe-cpp`, Parakeet, Moonshine, SenseVoice) | `EngineSupervisor`, `LoadedEngine` [src-tauri/src/engine_supervisor:7-10]() |
| **Stream Routing** | Manages real-time audio frame forwarding from the recorder to active streaming workers | `StreamRouter` [src-tauri/src/managers/transcription.rs:127-134]() |
| **Batch & Chunked Inference** | Processes audio samples in chunks or full-file batch runs | `transcribe_in_chunks()` [src-tauri/src/managers/transcription/job.rs:38-42](), `batch_decode` [src-tauri/src/managers/transcription.rs:26-26]() |
| **Idle Unloading** | Automatically unloads models after configurable inactivity periods via an idle watcher thread | `ModelUnloadTimeout`, background watcher [src-tauri/src/managers/transcription.rs:356-431]() |
| **Panic Recovery** | Isolates inference panics by taking the engine out of the mutex safely | `catch_unwind`, `AssertUnwindSafe` [src-tauri/src/managers/transcription.rs:29-33]() |

**Sources:** [src-tauri/src/managers/transcription.rs:1-177](), [src-tauri/src/commands/transcription.rs:40-59]()

## Architecture and Component Structure

### Transcription Engine Orchestration

The diagram below maps natural language concepts to code entities within `TranscriptionManager`, `EngineSupervisor`, and the `StreamRouter`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        TM["TranscriptionManager"]
        SR["StreamRouter"]
        ES["EngineSupervisor"]
        LE["LoadedEngine"]
        JobMgr["TranscriptionJobManager"]
        CC["ChunkControl"]
        
        TM --> SR
        TM --> ES
        ES --> LE
        JobMgr --> TM
        JobMgr -.->|"Controls Chunks"| CC
    end
    
    subgraph "Natural Language Space"
        EngineOrch["Engine Orchestration & Supervision"]
        LiveRouting["Real-Time Stream Routing"]
        ModelLifecycle["Model Load / Unload & Idle Watcher"]
        BackgroundJobs["Background File & Retry Jobs"]
        
        EngineOrch -.-> TM
        LiveRouting -.-> SR
        ModelLifecycle -.-> TM
        BackgroundJobs -.-> JobMgr
    end
```

**Sources:** [src-tauri/src/managers/transcription.rs:1-177](), [src-tauri/src/engine_supervisor:7-10](), [src-tauri/src/managers/transcription_jobs.rs:90-94]()

## Streaming vs. Batch Inference

Handy supports two distinct inference paradigms depending on user settings and runtime context:

1. **Streaming Inference (`live_decode`)**:
   - Audio frames are streamed in real-time via `StreamRouter` [src-tauri/src/managers/transcription.rs:127-134]() using an `mpsc` channel (`StreamCmd::Feed`) [src-tauri/src/managers/transcription.rs:106-118]().
   - Emits incremental updates via `StreamTextEvent` (`committed` vs `tentative` text) [src-tauri/src/managers/transcription.rs:68-72]() and `StreamPhaseEvent` [src-tauri/src/managers/transcription.rs:95-101]().
   
2. **Batch & Chunked Inference (`batch_decode` / `transcribe_in_chunks`)**:
   - Used for file transcriptions and background processing jobs.
   - Splits audio into manageably sized chunks (`FEED_SAMPLES`) handled by a `Chunker` backed by Voice Activity Detection (VAD) [src-tauri/src/managers/transcription/job.rs:20-24]().
   - Implements retry policies per chunk (`MAX_CHUNK_ATTEMPTS = 3`) to yield gracefully to live dictation requests [src-tauri/src/managers/transcription/job.rs:18-28]().

**Sources:** [src-tauri/src/managers/transcription.rs:24-26](), [src-tauri/src/managers/transcription/job.rs:13-33]()

## Model Load/Unload and Idle Watcher

### Idle Watcher Thread
The `TranscriptionManager` spawns a background thread during initialization that monitors activity timestamps (`last_activity: AtomicU64`) [src-tauri/src/managers/transcription.rs:30-33,356-431](). It evaluates the `ModelUnloadTimeout` setting:
- **Never**: Disables idle unloading.
- **Immediately**: Triggered via `maybe_unload_immediately()` on session completion or cancellation [src-tauri/src/actions.rs:85-98]().
- **Timed Options**: Unloads the active model after 2, 5, 10, 15 minutes, or 1 hour of inactivity [src-tauri/src/commands/transcription.rs:18-22]().

### Loading Synchronization
Model loading is guarded to prevent race conditions. Concurrent requests to transcribe while a model is loading will wait on `loading_condvar` until initialization completes [src-tauri/src/managers/transcription.rs:31-34,684-704]().

**Sources:** [src-tauri/src/managers/transcription.rs:30-34](), [src-tauri/src/commands/transcription.rs:18-22](), [src-tauri/src/actions.rs:85-98]()

## Hardware Accelerators

Through `EngineSupervisor` and `DeviceSelector`, Handy queries available hardware accelerators (such as GPU acceleration via CoreML, CUDA, Vulkan, or DirectML) [src-tauri/src/engine_supervisor:7-10](). 
- Platform-specific checks (e.g., `is_windows_x64_emulated_on_arm64()`) ensure incompatible GPU backends are safely bypassed in emulated environments [src-tauri/src/utils.rs:55-68]().
- `DeviceInfo` and `DeviceSelector` structures determine whether to execute inference on specialized hardware or fall back to CPU execution [src-tauri/src/engine_supervisor:7-10]().

**Sources:** [src-tauri/src/engine_supervisor:7-10](), [src-tauri/src/utils.rs:55-68]()

## Transcription Jobs and Background Processing

The `TranscriptionJobManager` queue handles file transcriptions and history retries asynchronously [src-tauri/src/managers/transcription_jobs.rs:1-110]():
- **Queuing**: Files decoded via `decode_audio_file()` are saved as temporary WAV files and added to a prioritized queue (`retries` take precedence over `files`) [src-tauri/src/managers/transcription_jobs.rs:59-66,120-161]().
- **Chunked Control**: Background jobs implement the `ChunkControl` trait, allowing active dictation sessions to preempt background processing via `proceed()` checks [src-tauri/src/managers/transcription/job.rs:26-33]().

```mermaid
sequenceDiagram
    participant JMgr as TranscriptionJobManager
    participant TM as TranscriptionManager
    participant Chunker as Chunker
    participant ES as EngineSupervisor
    
    JMgr->>TM: "transcribe_in_chunks(audio, control)"
    TM->>TM: "initiate_model_load(false)"
    loop For each audio chunk
        JMgr->>Chunker: "push(piece) / finish()"
        Chunker-->>TM: "Chunk audio data"
        TM->>ES: "run_batch(mark, chunk, options, model)"
        ES-->>TM: "Transcript"
    end
    TM-->>JMgr: "Transcription result"
```

**Sources:** [src-tauri/src/managers/transcription_jobs.rs:90-187](), [src-tauri/src/managers/transcription/job.rs:38-137]()

## Panic Recovery and Post-Processing

### Panic Isolation
To prevent mutex poisoning if an inference engine panics, `TranscriptionManager` utilizes a take-and-replace pattern:
1. The engine instance is temporarily taken out of the `Mutex` [src-tauri/src/managers/transcription.rs:770-776]().
2. Execution occurs inside `std::panic::catch_unwind` with `AssertUnwindSafe` [src-tauri/src/managers/transcription.rs:29-33]().
3. If a panic occurs, the engine is dropped, a `ModelStateEvent` is emitted to notify the frontend, and an error is returned [src-tauri/src/managers/transcription.rs:57-63,871-913]().

### Post-Processing Integration
Once raw text is obtained from an engine, it flows through text transformation pipelines:
- Custom terminology correction via `apply_custom_words()` [src-tauri/src/audio_toolkit/mod.rs:3-5]().
- Output normalization and filler word removal via `normalize_transcription_output()` and `remove_filler_words()` [src-tauri/src/audio_toolkit/mod.rs:3-5]().
- Optional user-defined hooks located at `<app data dir>/hooks/transcription` [src-tauri/src/transcription_hook.rs:1-31]().

**Sources:** [src-tauri/src/managers/transcription.rs:29-33,57-63,770-913](), [src-tauri/src/audio_toolkit/mod.rs:3-5](), [src-tauri/src/transcription_hook.rs:1-31]()

---

# Page: History Manager

# History Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/history.rs](src-tauri/src/commands/history.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/managers/history.rs](src-tauri/src/managers/history.rs)
- [src/components/settings/HistoryLimit.tsx](src/components/settings/HistoryLimit.tsx)
- [src/components/settings/RecordingRetentionPeriod.tsx](src/components/settings/RecordingRetentionPeriod.tsx)

</details>



## Purpose and Scope

The **History Manager** manages the local SQLite database storage for transcription history, persistent audio files (`.wav`), record lifecycles, and retention policies. It coordinates database migrations via `rusqlite_migration`, paginated data retrieval for the UI, background job retries via the transcription job system, and disk cleanups.

For details on live transcription execution, see [Transcription Manager](4.4). For audio stream capturing, see [Audio Recording Manager](4.2).

---

## Architecture Overview

The `HistoryManager` struct is initialized at application startup [src-tauri/src/managers/history.rs:101-123]() and registered into Tauri's managed state. It coordinates storage between the SQLite file (`history.db`) and the recordings directory (`recordings/`) inside the application data directory [src-tauri/src/managers/history.rs:102-105]().

Title: History Manager System Context bridging Natural Language Space to Code Entity Space
```mermaid
graph TB
    subgraph "Initialization_Context"
        AppHandle["tauri::AppHandle"]
        NewFunc["HistoryManager::new() [src-tauri/src/managers/history.rs:101-123]"]
    end
    
    subgraph "Backend_Managers"
        HM["HistoryManager struct [src-tauri/src/managers/history.rs:86-90]"]
        InitDB["init_database() [src-tauri/src/managers/history.rs:125-160]"]
        MigrateSQL["migrate_from_tauri_plugin_sql() [src-tauri/src/managers/history.rs:132]"]
    end
    
    subgraph "Persistence_Layer"
        SQLiteDB["history.db [SQLite]"]
        WavFiles["recordings/*.wav [FS]"]
    end
    
    subgraph "Frontend_Commands"
        CmdGet["commands::history::get_history_entries [src-tauri/src/commands/history.rs:11-21]"]
        HistoryUI["HistorySettings [src/components/settings/history/HistorySettings.tsx]"]
    end
    
    AppHandle --> NewFunc
    NewFunc --> HM
    HM --> InitDB
    InitDB --> MigrateSQL
    InitDB --> SQLiteDB
    HM --> WavFiles
    HistoryUI --> CmdGet
    CmdGet --> HM
```

Sources: [src-tauri/src/managers/history.rs:86-123](), [src-tauri/src/commands/history.rs:11-21]()

---

## Database Schema and Migrations

Schema evolution is handled via `rusqlite_migration` [src-tauri/src/managers/history.rs:5](). The active migration set defines and incrementally updates the `transcription_history` table [src-tauri/src/managers/history.rs:22-36](), accompanied by auxiliary columns added via `ADDED_COLUMNS` [src-tauri/src/managers/history.rs:40]().

### Transcription History Table

| Column | Type | Description |
|-------|------|-------------|
| `id` | `INTEGER` | Primary Key (Autoincrement) [src-tauri/src/managers/history.rs:25]() |
| `file_name` | `TEXT` | WAV filename in the recordings folder [src-tauri/src/managers/history.rs:26]() |
| `timestamp` | `INTEGER` | Epoch timestamp of recording [src-tauri/src/managers/history.rs:27]() |
| `saved` | `BOOLEAN` | Protection flag against automatic cleanup [src-tauri/src/managers/history.rs:28]() |
| `title` | `TEXT` | Title or generated label [src-tauri/src/managers/history.rs:29]() |
| `transcription_text` | `TEXT` | Raw Whisper output text [src-tauri/src/managers/history.rs:30]() |
| `post_processed_text`| `TEXT` | Optional AI-refined text [src-tauri/src/managers/history.rs:74]() |
| `post_process_prompt`| `TEXT` | Prompt template applied during refinement [src-tauri/src/managers/history.rs:75]() |
| `post_process_requested`| `BOOLEAN` | Flag indicating if AI processing was requested [src-tauri/src/managers/history.rs:76]() |
| `source_name` | `TEXT` | Source filename for file-based transcriptions [src-tauri/src/managers/history.rs:79]() |
| `language` | `TEXT` | Detected language code [src-tauri/src/managers/history.rs:81]() |
| `language_source` | `TEXT` | Origin method of language selection [src-tauri/src/managers/history.rs:83]() |

Sources: [src-tauri/src/managers/history.rs:22-46](), [src-tauri/src/managers/history.rs:67-84]()

### Migration Handling
To support upgrades from older versions using `tauri-plugin-sql`, `init_database` invokes `migrate_from_tauri_plugin_sql` to reconcile the legacy `_sqlx_migrations` table with SQLite's `user_version` pragma [src-tauri/src/managers/history.rs:130-133](). Subsequent schema expansions are applied via `apply_migrations` [src-tauri/src/managers/history.rs:162-181]().

Sources: [src-tauri/src/managers/history.rs:125-181]()

---

## Retention Policies

Retention settings limit disk usage by purging database rows and unreferenced audio files. These are triggered via backend setting updates [src-tauri/src/commands/history.rs:98-141]() and configured through the frontend via `HistoryLimit` [src/components/settings/HistoryLimit.tsx:12-52]() and `RecordingRetentionPeriodSelector` [src/components/settings/RecordingRetentionPeriod.tsx:13-61]().

### Entry Limit Policy
`history_limit` dictates maximum database entries [src-tauri/src/commands/history.rs:98-112](). When exceeded or updated, unsaved entries (`saved = 0`) exceeding the cap are purged.

### Recording Retention Period
`recording_retention_period` (enum type `RecordingRetentionPeriod`) dictates file persistence [src-tauri/src/commands/history.rs:116-141]().

| Option | Behavior |
|--------|----------|
| `Never` | Files are removed immediately after processing |
| `PreserveLimit` | Files are kept in sync with `history_limit` |
| `Days3`, `Weeks2`, `Months3` | Files are pruned after the respective temporal window |

Sources: [src-tauri/src/commands/history.rs:98-141](), [src/components/settings/HistoryLimit.tsx:12-52](), [src/components/settings/RecordingRetentionPeriod.tsx:13-61]()

---

## Frontend Query Interface

The frontend fetches history via paginated queries using `PaginatedHistory` [src-tauri/src/managers/history.rs:47-51]() through Tauri commands exposed in `commands::history` [src-tauri/src/commands/history.rs:11-21](). Real-time update payloads are broadcast via `HistoryUpdatePayload` [src-tauri/src/managers/history.rs:53-64]().

Title: History Query Data Flow bridging Natural Language Space to Code Entity Space
```mermaid
sequenceDiagram
    participant UI as "HistorySettings [src/components/settings/history/HistorySettings.tsx]"
    participant Cmd as "commands::history::get_history_entries [src-tauri/src/commands/history.rs:11-21]"
    participant HM as "HistoryManager [src-tauri/src/managers/history.rs:86]"
    participant DB as "history.db [SQLite]"

    UI->>Cmd: "invoke get_history_entries(cursor, limit)"
    Cmd->>HM: "get_history_entries(cursor, limit)"
    HM->>DB: "SELECT query with LIMIT and cursor pagination"
    DB-->>HM: "Row results"
    HM-->>Cmd: "PaginatedHistory { entries, has_more }"
    Cmd-->>UI: "Result<PaginatedHistory, String>"
    UI->>UI: "setEntries([...prev, ...newEntries])"
```

Sources: [src-tauri/src/managers/history.rs:47-86](), [src-tauri/src/commands/history.rs:11-21]()

---

## Audio Playback Integration

Audio playback relies on resolving paths via `get_audio_file_path` [src-tauri/src/commands/history.rs:38-47](). 

1. **Path Resolution**: The frontend invokes `get_audio_file_path` with the history entry's `file_name`.
2. **Platform Backends**: 
   - **macOS / Windows**: Resolves via Tauri's asset protocol `convertFileSrc`.
   - **Linux**: Loads raw bytes using `@tauri-apps/plugin-fs` and constructs a temporary `Blob` URL.
3. **Memory Management**: Blob URLs are revoked on component unmount to prevent memory leaks.

Sources: [src-tauri/src/commands/history.rs:38-47]()

---

## Manual Retry and Transcription Job Integration

Existing audio recordings can be re-transcribed or canceled via `TranscriptionJobManager` commands [src-tauri/src/commands/history.rs:68-79](). Users can also ingest arbitrary files into history via `transcribe_file` [src-tauri/src/commands/history.rs:85-94]().

Title: Transcription Retry Pipeline bridging Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph "Tauri_Command_Layer"
        RetryCmd["commands::history::retry_history_entry_transcription [src-tauri/src/commands/history.rs:68]"]
    end
    
    subgraph "Manager_Execution_Flow"
        JobMgr["TranscriptionJobManager [src-tauri/src/managers/transcription_jobs.rs]"]
        GetEnt["HistoryManager::get_entry_by_id()"]
        RunTranscribe["TranscriptionManager::transcribe()"]
        UpdateDB["HistoryManager::update_transcription()"]
    end
    
    RetryCmd --> JobMgr
    JobMgr --> GetEnt
    GetEnt --> RunTranscribe
    RunTranscribe --> UpdateDB
```

Sources: [src-tauri/src/commands/history.rs:51-94]()

---

## File System Layout

The directory structure managed under the application data path [src-tauri/src/managers/history.rs:102-105]() can be accessed directly via `open_recordings_folder` [src-tauri/src/commands/mod.rs:81-93]().

```text
Handy/
├── history.db          # SQLite database storage
└── recordings/         # WAV file repository
    ├── 1700000000.wav  # Timestamped audio files
    └── 1700000001.wav
```

Sources: [src-tauri/src/managers/history.rs:101-106](), [src-tauri/src/commands/mod.rs:81-93]()

---

# Page: Feature Systems

# Feature Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



## Purpose and Scope

This document provides an overview of the six major feature subsystems that provide user-facing functionality on top of Handy's core managers. These systems translate user intent (via shortcuts, audio triggers, or settings UI) into orchestrated operations across the audio, transcription, post-processing, and input pipelines.

- For settings architecture and persistence, see [Settings System](#5.1)
- For shortcut registration and action handling, see [Actions and Shortcuts](#5.2)
- For clipboard and input simulation, see [Clipboard and Input System](#5.3)
- For AI-driven text refinement, see [Post-Processing System](#5.4)
- For recording overlay UI and platform-specific windows, see [Recording Overlay System](#5.5)
- For sound effects and audio feedback, see [Audio Feedback and Sound Themes](#5.6)

This overview explains how these systems relate to each other and integrate with the core backend managers described in [Core Backend Systems](#4).

Sources: [src-tauri/src/lib.rs:1-35](), [src-tauri/src/settings.rs:1-22]()

## Architecture Overview

The feature systems layer sits between the core backend managers and the user interface. They consume services from managers such as `AudioRecordingManager` and `TranscriptionManager` [src-tauri/src/lib.rs:43-46](), exposing user-configurable behavior through `AppSettings` [src-tauri/src/settings.rs:81-150]() and Zustand stores [src/stores/settingsStore.ts:17-77]().

Title: Feature Systems Architecture Overview
```mermaid
graph TB
    subgraph "Frontend Layer"
        useSettingsStore["useSettingsStore<br/>(settingsStore.ts)"]
        SettingsUI["Settings UI Components"]
    end
    
    subgraph "Tauri Commands Bridge"
        Commands["Tauri Commands<br/>change_binding<br/>change_paste_method_setting<br/>(bindings.ts)"]
    end
    
    subgraph "Backend Feature Systems"
        AppSettings["AppSettings struct<br/>(settings.rs)"]
        
        ShortcutHandler["Shortcut Handler<br/>(shortcut/mod.rs)"]
        
        ClipboardSystem["Clipboard & Input<br/>(clipboard/mod.rs)<br/>(input/mod.rs)"]
        
        PostProcess["Post-Processing System<br/>(actions.rs)<br/>(apple_intelligence.rs)<br/>(llm_client.rs)"]
        
        OverlaySystem["Overlay System<br/>(overlay/mod.rs)"]
    end
    
    subgraph "Core Managers"
        ARM["AudioRecordingManager"]
        TM["TranscriptionManager"]
        TC["TranscriptionCoordinator"]
    end
    
    SettingsUI --> useSettingsStore
    useSettingsStore --> Commands
    
    Commands --> AppSettings
    
    ShortcutHandler --> TC
    TC --> ARM
    TC --> TM
    
    TM --> PostProcess
    PostProcess --> ClipboardSystem
    
    ARM --> OverlaySystem
    TM --> OverlaySystem
    
    AppSettings -.->|"configures"| ShortcutHandler
    AppSettings -.->|"configures"| ClipboardSystem
```

Sources: [src-tauri/src/lib.rs:43-52](), [src/stores/settingsStore.ts:17-77](), [src-tauri/src/shortcut/mod.rs:34-61]()

### Subsystem Flow Mapping

To bridge natural language functionality to concrete code entities across the pipeline:

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    UserIntent["User Intent"] -->|"Shortcut Pressed"| ShortcutModule["shortcut::init_shortcuts<br/>(shortcut/mod.rs)"]
    ShortcutModule -->|"Trigger Action"| ActionTrait["ShortcutAction::start<br/>(actions.rs)"]
    ActionTrait -->|"Record Audio"| AudioMgr["AudioRecordingManager<br/>(managers/audio.rs)"]
    AudioMgr -->|"Transcribe"| TranscribeMgr["TranscriptionManager<br/>(managers/transcription.rs)"]
    TranscribeMgr -->|"Refine Text"| PostProc["post_process_transcription<br/>(actions.rs)"]
    PostProc -->|"Insert Text"| PasteModule["paste_text / simulate_typing<br/>(clipboard/mod.rs)"]
```

Sources: [src-tauri/src/shortcut/mod.rs:34-61](), [src-tauri/src/actions.rs:1-54]()

## Settings System

The Settings System provides centralized configuration management with a dual-layer architecture. The `AppSettings` struct in Rust defines the schema, while `useSettingsStore` in TypeScript manages the UI state and synchronization. For full implementation details, migration logic, and default values, see [Settings System](#5.1).

Sources: [src/stores/settingsStore.ts:1-77](), [src-tauri/src/settings.rs:81-150]()

## Actions and Shortcuts

The Actions and Shortcuts system provides a unified interface for keyboard shortcuts with multiple backend implementations (`Tauri` vs `handy_keys`) governed by `KeyboardImplementation` [src-tauri/src/shortcut/mod.rs:39-60](). Actions implement the action traits and are coordinated via the `TranscriptionCoordinator`. For details on global shortcut registration, the action registry, and cancellation handling, see [Actions and Shortcuts](#5.2).

Sources: [src-tauri/src/shortcut/mod.rs:34-61](), [src-tauri/src/lib.rs:29-52]()

## Clipboard and Input System

The Clipboard and Input System handles the final delivery of transcribed text into the focused application window using clipboard pasting, direct typing simulation, or platform-specific backends [src-tauri/src/settings.rs:164-172](). It also supports auto-submit capabilities [src-tauri/src/settings.rs:190-195](). For deep technical details on Linux native tool integration and paste pipelines, see [Clipboard and Input System](#5.3).

Sources: [src-tauri/src/settings.rs:164-172](), [src-tauri/src/settings.rs:190-195](), [src/bindings.ts:1-35]()

## Post-Processing System

The Post-Processing System refines raw transcripts using LLM APIs or platform intelligence bridges like Apple Intelligence before insertion [src-tauri/src/lib.rs:2-3](). It handles prompt templates, structured output parsing, and word correction thresholds. For details on provider architectures and prompt handling, see [Post-Processing System](#5.4).

Sources: [src-tauri/src/lib.rs:1-35](), [src-tauri/src/settings.rs:90-123]()

## Recording Overlay System

The Recording Overlay System provides visual feedback via platform-specific floating windows (such as `NSPanel` on macOS or equivalent windows) reflecting recording, streaming, and processing phases [src-tauri/src/lib.rs:21-22](). For information on window creation, positioning logic, and live text streaming panels, see [Recording Overlay System](#5.5).

Sources: [src-tauri/src/lib.rs:21-22](), [src-tauri/src/settings.rs:124-147]()

## Audio Feedback and Sound Themes

The Audio Feedback and Sound Themes subsystem manages start and stop sound effects, audio output device selection, volume controls, and bundled audio resources [src-tauri/src/lib.rs:4](). It allows users to configure custom sound themes or test feedback sounds directly from settings [src/stores/settingsStore.ts:43-46](). For details on sound synthesis, volume scaling, and audio resource bundling, see [Audio Feedback and Sound Themes](#5.6).

Sources: [src-tauri/src/lib.rs:4](), [src/stores/settingsStore.ts:17-77]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/resources/default_settings.json](src-tauri/resources/default_settings.json)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/components/settings/debug/DebugSettings.tsx](src/components/settings/debug/DebugSettings.tsx)
- [src/components/settings/index.ts](src/components/settings/index.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



## Purpose and Scope

The Settings System provides persistent configuration storage, platform-specific defaults, schema migration, and bidirectional synchronization between the Rust backend (`[src-tauri/src/settings.rs:1-2058]()`) and the React frontend (`[src/stores/settingsStore.ts:1-716]()`). It manages configurable settings including keyboard shortcuts, audio devices, model selection, post-processing configuration, and UI preferences. Settings are stored in JSON format using `tauri-plugin-store` and are initialized at application startup with platform-appropriate defaults.

Sources: `[src-tauri/src/settings.rs:1-2058](), [src/stores/settingsStore.ts:1-716]()`

## Architecture Overview

The system bridges the React frontend state (`[src/stores/settingsStore.ts:1-716]()`) with Rust backend persistence via Tauri IPC commands and events.

Title: Settings System Data Flow
```mermaid
graph TB
    subgraph Frontend["Frontend Layer (React/TS)"]
        UI["src/components/settings"]
        ZustandStore["src/stores/settingsStore.ts"]
        Bindings["src/bindings.ts"]
    end
    
    subgraph IPC["Tauri IPC Bridge"]
        Commands["src/bindings.ts"]
        Events["tauri://emit(settings-changed)"]
    end
    
    subgraph Backend["Rust Backend (Handy)"]
        GetSettings["src-tauri/src/settings.rs"]
        WriteSettings["src-tauri/src/settings.rs"]
        DefaultSettings["src-tauri/src/settings.rs"]
        Migration["src-tauri/src/settings.rs"]
        
        Store["tauri_plugin_store"]
        
        AppSettings["src-tauri/src/settings.rs"]
    end
    
    subgraph Consumers["Settings Consumers"]
        Audio["src-tauri/src/managers/audio.rs"]
        Trans["src-tauri/src/managers/transcription.rs"]
        Clipboard["src-tauri/src/clipboard.rs"]
        Shortcuts["src-tauri/src/shortcut/mod.rs"]
    end
    
    UI --> ZustandStore
    ZustandStore --> Bindings
    Bindings --> Commands
    
    Commands --> WriteSettings
    WriteSettings --> Store
    Store --> Migration
    Migration --> AppSettings
    
    GetSettings --> Store
    Store -.fallback.-> DefaultSettings
    GetSettings --> AppSettings
    
    WriteSettings --> Events
    Events --> UI
    
    Audio --> GetSettings
    Trans --> GetSettings
    Clipboard --> GetSettings
    Shortcuts --> GetSettings
```

Sources: `[src-tauri/src/settings.rs:1-2058](), [src/stores/settingsStore.ts:1-716](), [src-tauri/src/lib.rs:43-47]()`

## Settings Storage and Persistence Layer

Settings are persisted using `tauri-plugin-store` (`[src-tauri/src/settings.rs:9]()`), which stores configuration as JSON in `settings_store.json` located in the application's data directory.

| Component | Purpose | Code Entity / Location |
|-----------|---------|------------------------|
| `tauri-plugin-store` | JSON-based persistent storage | `[src-tauri/src/settings.rs:9]()` |
| `settings_store.json` | Physical storage file | App data directory |
| `load_or_create_app_settings()` | Initialization with migration | `[src-tauri/src/shortcut/mod.rs:36-36]()` |
| `get_settings()` | Read access with fallback | `[src-tauri/src/lib.rs:58-58]()` |
| `write_settings()` | Write access | `[src-tauri/src/shortcut/mod.rs:50-52]()` |

Title: Persistence and Migration Code Mapping
```mermaid
graph LR
    subgraph CodeSpace["Rust Code Entities"]
        LoadFunc["src-tauri/src/shortcut/mod.rs"]
        GetDef["src-tauri/src/settings.rs"]
        MigrateFunc["src-tauri/src/settings.rs"]
        StructDef["src-tauri/src/settings.rs"]
    end
    
    LoadFunc -->|Reads or Seeds| GetDef
    LoadFunc -->|Applies Schema Updates| MigrateFunc
    MigrateFunc -->|Populates| StructDef
```

Sources: `[src-tauri/src/settings.rs:1-2058](), [src-tauri/src/shortcut/mod.rs:36-60]()`

## Platform-Specific Defaults

Default settings are defined and resolved at runtime based on the target OS and environment conditions. For instance, keyboard shortcuts default to `alt+space` on macOS and `ctrl+space` on Windows/Linux (`[src-tauri/resources/default_settings.json:1-12]()`), while paste methods and keyboard implementations adapt to platform capabilities (`[src-tauri/src/settings.rs:1-2058]()`).

Sources: `[src-tauri/src/settings.rs:1-2058](), [src-tauri/resources/default_settings.json:1-12]()`

## Settings Schema Details

### Enum Types

The system uses strongly typed enums with custom serialization/deserialization:

*   **`LogLevel`**: Trace, Debug, Info, Warn, Error. Includes a custom visitor handling numeric formats (1-5) and string formats (`[src-tauri/src/settings.rs:14-67]()`).
*   **`OverlayPosition`**: Top, Bottom (`[src-tauri/src/settings.rs:124-134]()`).
*   **`OverlayStyle`**: None, Minimal, Live (`[src-tauri/src/settings.rs:140-146]()`).
*   **`ModelUnloadTimeout`**: Never, Immediately, Min2, Min5, Min10, Min15, Hour1, Sec15 (`[src-tauri/src/settings.rs:148-160]()`).
*   **`PasteMethod`**: CtrlV, Direct, None, ShiftInsert, CtrlShiftV, ExternalScript (`[src-tauri/src/settings.rs:162-171]()`).
*   **`ShortcutActivation`**: Toggle, PushToTalk, HoldOrToggle (`[src-tauri/src/settings.rs:174-186]()`).

### Complex Types

| Type | Purpose | Key Fields |
|------|---------|------------|
| `ShortcutBinding` | Key binding config | `id`, `name`, `description`, `default_binding`, `current_binding` (`[src-tauri/src/settings.rs:81-88]()`) |
| `LLMPrompt` | Prompt template | `id`, `name`, `prompt` (`[src-tauri/src/settings.rs:90-95]()`) |
| `PostProcessProvider` | AI service config | `id`, `label`, `base_url`, `allow_base_url_edit`, `models_endpoint`, `supports_structured_output`, `api_format` (`[src-tauri/src/settings.rs:110-122]()`) |

Sources: `[src-tauri/src/settings.rs:14-212]()`

## Frontend State Management

### Zustand Store Architecture

The `useSettingsStore` (`[src/stores/settingsStore.ts:1-716]()`) manages frontend configuration state:

*   **Initialization**: `initialize()` fetches settings and state via Tauri commands (`[src/stores/settingsStore.ts:30-36]()`).
*   **Optimistic Updates**: `updateSetting()` updates local Zustand state immediately prior to invoking backend commands (`[src/stores/settingsStore.ts:33-36]()`).

Sources: `[src/stores/settingsStore.ts:1-716]()`

### Settings Updaters Map

The frontend store relies on `settingUpdaters` to dispatch changes to Tauri commands:

| Setting Key | Backend Tauri Command |
|-------------|-----------------------|
| `audio_feedback` | `commands.changeAudioFeedbackSetting` (`[src/stores/settingsStore.ts:93-94]()`) |
| `shortcut_activation` | `commands.changeShortcutActivationSetting` (`[src/stores/settingsStore.ts:109-110]()`) |
| `paste_method` | `commands.changePasteMethodSetting` (`[src/stores/settingsStore.ts:155]()`) |
| `debug_mode` | `commands.changeDebugModeSetting` (`[src/stores/settingsStore.ts:145]()`) |

Sources: `[src/stores/settingsStore.ts:88-169]()`

## Settings Commands and Consumers

Settings are modified via Tauri commands exposed through `[src/bindings.ts:1-1611]()`.

*   **Binding Management**: `change_binding` updates shortcut configurations (`[src-tauri/src/shortcut/mod.rs:167-175]()`).
*   **Autostart**: `change_autostart_setting` updates persistent settings and toggles OS autostart (`[src/bindings.ts:80-87]()`).

Sources: `[src/bindings.ts:1-1611](), [src-tauri/src/shortcut/mod.rs:167-175]()`

---

# Page: Actions and Shortcuts

# Actions and Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/release-notes/0.9.7/shortcut-behavior.png](public/release-notes/0.9.7/shortcut-behavior.png)
- [src-tauri/src/actions.rs](src-tauri/src/actions.rs)
- [src-tauri/src/managers/audio.rs](src-tauri/src/managers/audio.rs)
- [src-tauri/src/managers/transcription.rs](src-tauri/src/managers/transcription.rs)
- [src-tauri/src/shortcut/handler.rs](src-tauri/src/shortcut/handler.rs)
- [src-tauri/src/shortcut/handy_keys.rs](src-tauri/src/shortcut/handy_keys.rs)
- [src-tauri/src/shortcut/tauri_impl.rs](src-tauri/src/shortcut/tauri_impl.rs)
- [src-tauri/src/signal_handle.rs](src-tauri/src/signal_handle.rs)
- [src-tauri/src/transcription_coordinator.rs](src-tauri/src/transcription_coordinator.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src/components/settings/ShortcutActivation.tsx](src/components/settings/ShortcutActivation.tsx)
- [src/components/settings/debug/KeyboardImplementationSelector.tsx](src/components/settings/debug/KeyboardImplementationSelector.tsx)

</details>



This document describes the action and shortcut system in Handy, which defines how keyboard shortcuts trigger application behaviors. The system uses a trait-based architecture where actions implement a common interface and are coordinated through a centralized manager to eliminate race conditions between hardware events and the transcription pipeline.

## Purpose and Scope

The actions and shortcuts system provides:
- A `ShortcutAction` trait defining the interface for keyboard-triggered actions `[src-tauri/src/actions.rs:102-105]()`.
- Concrete action implementations for transcription, cancellation, and debugging `[src-tauri/src/actions.rs:108-110]()`.
- A `TranscriptionCoordinator` to serialize lifecycle events and prevent race conditions `[src-tauri/src/transcription_coordinator.rs:19-24]()`.
- Global shortcut registration via `tauri-plugin-global-shortcut` or a custom `handy-keys` manager `[src-tauri/src/shortcut/handy_keys.rs:30-40]()`.
- Coordination between recording state, UI overlays, and audio feedback `[src-tauri/src/actions.rs:3-18]()`.

Sources: `[src-tauri/src/actions.rs:102-110]`, `[src-tauri/src/transcription_coordinator.rs:19-24]`, `[src-tauri/src/shortcut/handy_keys.rs:30-40]()`

## ShortcutAction Trait Architecture

The `ShortcutAction` trait defines a unified interface for all keyboard-triggered actions. Actions implement two lifecycle methods: `start()` when the shortcut is pressed and `stop()` when released `[src-tauri/src/actions.rs:102-105]()`.

Title: Action Trait and Registry Architecture
```mermaid
graph TB
    subgraph "Code Entity Space: Traits"
        ShortcutActionTrait["ShortcutAction [src-tauri/src/actions.rs:102]"]
        StartMethod["fn start(&self, app, binding_id, shortcut_str) [src-tauri/src/actions.rs:103]"]
        StopMethod["fn stop(&self, app, binding_id, shortcut_str) [src-tauri/src/actions.rs:104]"]
    end
    
    subgraph "Code Entity Space: Implementations"
        TranscribeAction["TranscribeAction [src-tauri/src/actions.rs:108]"]
        CancelAction["CancelAction [src-tauri/src/actions.rs]"]
    end
    
    subgraph "Code Entity Space: Registry"
        ActionMap["ACTION_MAP: Lazy<HashMap> [src-tauri/src/actions.rs]"]
        TranscribeKey[""transcribe" -> TranscribeAction"]
        CancelKey[""cancel" -> CancelAction"]
    end
    
    ShortcutActionTrait --> StartMethod
    ShortcutActionTrait --> StopMethod
    
    TranscribeAction -.implements.-> ShortcutActionTrait
    CancelAction -.implements.-> ShortcutActionTrait
    
    ActionMap --> TranscribeKey
    ActionMap --> CancelKey
    
    TranscribeKey --> TranscribeAction
    CancelKey --> CancelAction
```

Sources: `[src-tauri/src/actions.rs:102-110]`, `[src-tauri/src/actions.rs:100-106]()`

### Action Registry (`ACTION_MAP`)

The `ACTION_MAP` static uses `once_cell::sync::Lazy` to initialize the action registry with Arc-wrapped implementations `[src-tauri/src/actions.rs:20-26]()`.

| Action ID | Implementation | Purpose |
|-----------|---------------|---------|
| `transcribe` | `TranscribeAction { post_process: false }` | Standard recording and transcription |
| `transcribe_with_post_process` | `TranscribeAction { post_process: true }` | Transcription followed by LLM refinement |
| `cancel` | `CancelAction` | Aborts ongoing recording or transcription |

Sources: `[src-tauri/src/actions.rs:20-26]()`

## Transcription Coordination

To prevent race conditions (e.g., a shortcut release arriving before a press is fully processed), Handy uses a `TranscriptionCoordinator`. This component runs a dedicated thread that processes lifecycle commands sequentially through an MPSC channel `[src-tauri/src/transcription_coordinator.rs:7-12]()`.

Title: Coordinator Pipeline State Flow
```mermaid
graph TD
    subgraph "Natural Language Space: External Inputs"
        GlobalShortcut["Global Shortcut Event [src-tauri/src/shortcut/handler.rs:29]"]
        CLI["CLI / Signal Input [src-tauri/src/signal_handle.rs:18]"]
    end

    subgraph "Code Entity Space: TranscriptionCoordinator"
        MPSC["mpsc::Receiver<InputEvent> [src-tauri/src/transcription_coordinator.rs]"]
        StateLoop["CoordinatorState [src-tauri/src/transcription_coordinator.rs]"]
        Stage["Stage: Idle | Recording | Processing [src-tauri/src/transcription_coordinator.rs:153]"]
    end

    subgraph "Code Entity Space: Actions"
        AM["ACTION_MAP lookup [src-tauri/src/shortcut/handler.rs:53]"]
        Start["action.start() [src-tauri/src/actions.rs:103]"]
        Stop["action.stop() [src-tauri/src/actions.rs:104]"]
    end

    GlobalShortcut -->|send_input| MPSC
    CLI -->|send_external_input| MPSC
    MPSC --> StateLoop
    StateLoop --> Stage
    StateLoop --> AM
    AM -->|Stage: Idle -> Recording| Start
    AM -->|Stage: Recording -> Processing| Stop
```

Sources: `[src-tauri/src/shortcut/handler.rs:29-51]`, `[src-tauri/src/signal_handle.rs:18-24]`, `[src-tauri/src/transcription_coordinator.rs:153-157]()`

### Pipeline Lifecycle Stages

The coordinator manages the pipeline through three distinct stages `[src-tauri/src/transcription_coordinator.rs:153-157]()`:
1. **`Stage::Idle`**: System is waiting for input `[src-tauri/src/transcription_coordinator.rs:154]()`.
2. **`Stage::Recording(String)`**: The `AudioRecordingManager` is actively capturing audio for a specific `binding_id` `[src-tauri/src/transcription_coordinator.rs:155]()`.
3. **`Stage::Processing`**: Audio has stopped; the system is transcribing, post-processing, or pasting `[src-tauri/src/transcription_coordinator.rs:156]()`.

Sources: `[src-tauri/src/transcription_coordinator.rs:153-157]()`

## TranscribeAction Pipeline

The `TranscribeAction` manages the transition from audio capture to text insertion `[src-tauri/src/actions.rs:108-110]()`.

### Start Phase (Recording)
When `start()` is invoked `[src-tauri/src/actions.rs:103]()`:
1. **Model Pre-loading**: Initiates model loading in the background via `TranscriptionManager::maybe_initiate_load()`.
2. **UI Feedback**: Updates tray state and shows the recording overlay `[src-tauri/src/utils.rs:16-17]()`.
3. **Audio Capture**: Starts the microphone stream via `AudioRecordingManager` `[src-tauri/src/managers/audio.rs:1-8]()`.
4. **System Mute**: Mutes system output if configured.
5. **Cancel Registration**: Dynamically registers the `cancel` shortcut `[src-tauri/src/utils.rs:106]()`.

Sources: `[src-tauri/src/actions.rs:102-105]`, `[src-tauri/src/utils.rs:16-17]`, `[src-tauri/src/utils.rs:106-106]()`

### Stop Phase (Transcription & Post-Processing)
When `stop()` is invoked:
1. **Finalize Audio**: Stop the `AudioRecordingManager` and retrieve recorded PCM samples `[src-tauri/src/actions.rs:5-6]()`.
2. **Inference**: Invoke `TranscriptionManager::transcribe()` `[src-tauri/src/actions.rs:10]()`.
3. **Refinement**: Apply custom word dictionary mapping, Chinese script conversion, and LLM post-processing if enabled `[src-tauri/src/actions.rs:3-12]()`.
4. **Persistence**: Save entry to `HistoryManager` `[src-tauri/src/actions.rs:6]()`.
5. **Output**: Insert text via clipboard or direct typing backend `[src-tauri/src/utils.rs:11]()`.

Sources: `[src-tauri/src/actions.rs:3-12]`, `[src-tauri/src/utils.rs:11-11]()`

## Cancellation Coordination

The `CancelAction` and the centralized `cancel_current_operation()` function ensure the system returns to a clean state regardless of where it was in the pipeline `[src-tauri/src/utils.rs:102-134]()`.

Title: Cancellation Sequence Flow
```mermaid
sequenceDiagram
    participant User
    participant Action as "CancelAction [src-tauri/src/actions.rs]"
    participant Utils as "utils::cancel_current_operation [src-tauri/src/utils.rs]"
    participant ARM as "AudioRecordingManager [src-tauri/src/managers/audio.rs]"
    participant TM as "TranscriptionManager [src-tauri/src/managers/transcription.rs]"
    participant Coord as "TranscriptionCoordinator [src-tauri/src/transcription_coordinator.rs]"

    User->>Action: "Trigger Cancel"
    Action->>Utils: "cancel_current_operation(app)"
    activate Utils
    Utils->>ARM: "cancel_recording()"
    Utils->>TM: "cancel_stream()"
    Utils->>TM: "maybe_unload_immediately()"
    Utils->>Coord: "notify_cancel()"
    Note over Coord: "Reset Stage to Idle"
    deactivate Utils
```

Sources: `[src-tauri/src/utils.rs:102-134]`, `[src-tauri/src/transcription_coordinator.rs:1-12]()`

## Global Shortcut Registration

Handy supports two backends for global shortcuts `[src-tauri/src/shortcut/tauri_impl.rs:15-38]`, `[src-tauri/src/shortcut/handy_keys.rs:90-112]()`:
- **Tauri Implementation**: Uses `tauri-plugin-global-shortcut` for standard bindings across platforms `[src-tauri/src/shortcut/tauri_impl.rs:15-38]()`.
- **HandyKeys Implementation**: Uses a dedicated manager thread running `handy-keys` for advanced control and modifier-only hotkeys `[src-tauri/src/shortcut/handy_keys.rs:90-112]()`.

Sources: `[src-tauri/src/shortcut/tauri_impl.rs:15-38]`, `[src-tauri/src/shortcut/handy_keys.rs:90-112]()`

## Signal and CLI Integration

External triggers route into the transcription pipeline through the coordinator `[src-tauri/src/signal_handle.rs:18-24]`, `[src-tauri/src/signal_handle.rs:35-58]()`:
- **CLI Flags**: Routed via `send_transcription_input()` to the coordinator `[src-tauri/src/signal_handle.rs:18-24]()`.
- **Unix Signals**: `setup_signal_handler()` listens for `SIGUSR2` (and `SIGUSR1` on macOS) to trigger transcription remotely `[src-tauri/src/signal_handle.rs:35-58]()`.

Sources: `[src-tauri/src/signal_handle.rs:18-58]()`

---

# Page: Clipboard and Input System

# Clipboard and Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/clipboard.rs](src-tauri/src/clipboard.rs)
- [src-tauri/src/input.rs](src-tauri/src/input.rs)
- [src-tauri/src/paste_tx/macos.rs](src-tauri/src/paste_tx/macos.rs)
- [src-tauri/src/paste_tx/mod.rs](src-tauri/src/paste_tx/mod.rs)
- [src-tauri/src/paste_tx/windows.rs](src-tauri/src/paste_tx/windows.rs)
- [src/components/settings/PasteMethod.tsx](src/components/settings/PasteMethod.tsx)
- [src/components/settings/debug/PasteDelay.tsx](src/components/settings/debug/PasteDelay.tsx)
- [src/components/settings/debug/RecordingBuffer.tsx](src/components/settings/debug/RecordingBuffer.tsx)
- [src/components/settings/debug/WordCorrectionThreshold.tsx](src/components/settings/debug/WordCorrectionThreshold.tsx)
- [src/components/ui/Slider.tsx](src/components/ui/Slider.tsx)

</details>



## Purpose and Scope

The Clipboard and Input System is responsible for delivering transcribed text into the active user application window. Once speech-to-text transcription completes, this subsystem handles text insertion using platform-specific strategies. It manages clipboard manipulation, direct keyboard simulation, auto-submit functionality, Linux native input tools (`wtype`, `kwtype`, `dotool`, `ydotool`, `xdotool`), and a receipt-sequenced "Reliable Paste" mechanism for macOS and Windows to prevent race conditions during clipboard restoration.

Sources: `[src-tauri/src/clipboard.rs:1-118]`, `[src-tauri/src/paste_tx/mod.rs:1-33]`

---

## System Architecture and Entity Mapping

The architecture bridges user-facing text delivery concepts with Rust structs, Tauri state managed instances, and platform APIs.

### Natural Language to Code Entity Space: Core Execution

```mermaid
graph TB
    subgraph "Managed State Space"
        EnigoState["EnigoState<br/>src-tauri/src/input.rs"]
    end

    subgraph "Clipboard and Paste Coordination"
        PasteViaClip["paste_via_clipboard<br/>src-tauri/src/clipboard.rs"]
        WriteClipboard["write_text_to_clipboard<br/>src-tauri/src/clipboard.rs"]
        TrySendKey["try_send_key_combo_linux<br/>src-tauri/src/clipboard.rs"]
    end

    subgraph "Reliable Paste Backends"
        WinTx["windows::WinTxShared<br/>src-tauri/src/paste_tx/windows.rs"]
        MacProv["macos::HandyPasteProvider<br/>src-tauri/src/paste_tx/macos.rs"]
        TxMod["paste_tx::evaluate<br/>src-tauri/src/paste_tx/mod.rs"]
    end

    subgraph "System Integrations"
        TauriClip["tauri_plugin_clipboard_manager"]
        EnigoCrate["enigo::Enigo"]
    end

    PasteViaClip --> WriteClipboard
    PasteViaClip --> TrySendKey
    WriteClipboard --> TauriClip
    PasteViaClip --> EnigoState
    EnigoState --> EnigoCrate
    WinTx --> TxMod
    MacProv --> TxMod
```

Sources: `[src-tauri/src/clipboard.rs:17-101]`, `[src-tauri/src/input.rs:151-159]`, `[src-tauri/src/paste_tx/mod.rs:38-48]`

---

## Reliable Paste (Receipt-Sequenced)

The receipt-sequenced paste mechanism solves race conditions where an application restores the previous clipboard content before the target window reads the transcript. 

### Implementation Mechanics
1. **Lazy Promises**: Rather than immediately writing final data, the backend declares ownership and sets up promises (`SetClipboardData(CF_UNICODETEXT, NULL)` on Windows `[src-tauri/src/paste_tx/windows.rs:1-15]`; `declareTypes:owner:` on macOS `[src-tauri/src/paste_tx/macos.rs:1-8]`).
2. **Read Receipts**: The operating system triggers callbacks (`WM_RENDERFORMAT` on Windows `[src-tauri/src/paste_tx/windows.rs:140-159]`; `pasteboard:provideDataForType:` on macOS `[src-tauri/src/paste_tx/macos.rs:58-78]`) when a consumer actually reads the data.
3. **Quiet Period & Timeouts**: `paste_tx::evaluate` monitors receipts against `QUIET_PERIOD` (200ms) and `RESTORE_TIMEOUT` (8s) to safely determine when the target has finished consuming the text `[src-tauri/src/paste_tx/mod.rs:50-157]`.

Sources: `[src-tauri/src/paste_tx/mod.rs:1-157]`, `[src-tauri/src/paste_tx/windows.rs:1-50]`, `[src-tauri/src/paste_tx/macos.rs:1-87]`

---

## Paste Methods and Clipboard Handling

The legacy and standard clipboard insertion flows through `paste_via_clipboard` in `src-tauri/src/clipboard.rs` `[src-tauri/src/clipboard.rs:74-138]`.

### Natural Language to Code Entity Space: Input Strategies

```mermaid
graph TB
    subgraph "Settings and Selection"
        PasteSetting["PasteMethodSetting<br/>src/components/settings/PasteMethod.tsx"]
    end

    subgraph "Execution Routers"
        ClipboardPaste["paste_via_clipboard<br/>src-tauri/src/clipboard.rs"]
    end

    subgraph "Platform Backends"
        EnigoCrate["enigo::Enigo"]
    end

    PasteSetting --> ClipboardPaste
    ClipboardPaste --> TauriClip["tauri_plugin_clipboard_manager"]
    ClipboardPaste --> EnigoCrate
```

Sources: `[src-tauri/src/clipboard.rs:74-138]`, `[src/components/settings/PasteMethod.tsx:15-118]`

### Workflow steps:
1. **Read & Snapshot**: Captures existing text or image payloads from the clipboard `[src-tauri/src/clipboard.rs:81-90]`.
2. **Write Text**: Writes the transcription output to the clipboard buffer `[src-tauri/src/clipboard.rs:93]`.
3. **Inject Keystroke**: Sends platform-specific paste chords (`Ctrl+V`, `Cmd+V`, `Shift+Insert`, etc.) `[src-tauri/src/clipboard.rs:99-118]`.
4. **Restore**: Re-applies the saved clipboard snapshot or clears if nothing was present via `finish_clipboard_paste` `[src-tauri/src/clipboard.rs:63-71]`.

Sources: `[src-tauri/src/clipboard.rs:74-138]`

---

## Linux Native Tool Integration

On Linux, Wayland security isolation prevents standard clipboard or global key injection plugins from working universally. Handy implements a prioritized fallback hierarchy inside `try_send_key_combo_linux` `[src-tauri/src/clipboard.rs:140-167]`.

| Tool / Backend | Function Match | Purpose |
|----------------|----------------|---------|
| `wtype` | `send_key_combo_via_wtype` | Native Wayland virtual keyboard protocol |
| `dotool` | `send_key_combo_via_dotool` | uinput-based daemon insertion |
| `ydotool` | `send_key_combo_via_ydotool` | ydotool daemon virtual input |
| `xdotool` | `send_key_combo_via_xdotool` | X11 display server automation |

Sources: `[src-tauri/src/clipboard.rs:140-167]`

---

## Input Simulation with Enigo

Keyboard and mouse simulation are managed through the `EnigoState` wrapper stored in Tauri's managed state subsystem `[src-tauri/src/input.rs:149-159]`.

- **Layout-Aware Key Codes**: On macOS, `command_v_key()` uses Carbon APIs (`TISCopyCurrentKeyboardLayoutInputSource`, `UCKeyTranslate`) to map `Cmd+V` correctly across localized layouts (e.g., AZERTY, Dvorak, Russian) `[src-tauri/src/input.rs:7-146]`.
- **Cursor Tracking**: `get_cursor_position()` extracts active mouse coordinates via `enigo.location()` `[src-tauri/src/input.rs:163-167]`.

Sources: `[src-tauri/src/input.rs:1-171]`

---

## Frontend Settings Integration

Users configure paste behavior using the React component `PasteMethodSetting` (`[src/components/settings/PasteMethod.tsx:15-118]()`). These components synchronize state updates back to the Tauri backend settings manager.

Sources: `[src/components/settings/PasteMethod.tsx:1-118]`

---

# Page: Post-Processing System

# Post-Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/apple_intelligence.rs](src-tauri/src/apple_intelligence.rs)
- [src-tauri/src/audio_toolkit/text.rs](src-tauri/src/audio_toolkit/text.rs)
- [src-tauri/src/llm_client.rs](src-tauri/src/llm_client.rs)
- [src-tauri/swift/apple_intelligence.swift](src-tauri/swift/apple_intelligence.swift)
- [src-tauri/swift/apple_intelligence_bridge.h](src-tauri/swift/apple_intelligence_bridge.h)
- [src-tauri/swift/apple_intelligence_stub.swift](src-tauri/swift/apple_intelligence_stub.swift)
- [src/components/settings/CustomWords.tsx](src/components/settings/CustomWords.tsx)
- [src/components/settings/PostProcessingSettingsApi/usePostProcessProviderState.ts](src/components/settings/PostProcessingSettingsApi/usePostProcessProviderState.ts)
- [src/components/settings/PreferredLanguages.tsx](src/components/settings/PreferredLanguages.tsx)
- [src/components/settings/post-processing/PostProcessingSettings.tsx](src/components/settings/post-processing/PostProcessingSettings.tsx)
- [src/components/shared/LanguagePicker.tsx](src/components/shared/LanguagePicker.tsx)
- [src/components/shared/modelTable/ModelTable.tsx](src/components/shared/modelTable/ModelTable.tsx)
- [src/lib/utils/keyboard.test.ts](src/lib/utils/keyboard.test.ts)
- [src/lib/utils/keyboard.ts](src/lib/utils/keyboard.ts)

</details>



The Post-Processing System provides AI-driven text refinement of transcription output using Large Language Model (LLM) APIs. This system allows users to apply custom prompts to clean, format, punctuate, or otherwise transform raw transcription text before it is pasted. The system supports multiple LLM providers including OpenAI-compatible APIs, Apple Intelligence (on supported hardware), and custom endpoints. It also includes a fuzzy word correction mechanism to replace transcribed words with user-defined custom words.

For information about the transcription pipeline that produces the raw text, see [Transcription Manager](4.4). For clipboard integration and text insertion, see [Clipboard and Input System](5.3).

---

## Architecture Overview

The Post-Processing System operates as an optional step in the transcription pipeline, sitting between raw transcription output and clipboard insertion. It consists of a provider abstraction layer, prompt template system, and dual-mode operation (structured output vs legacy).

**Diagram: Post-Processing System Components**

```mermaid
graph TB
    subgraph "Entry Point Space"
        TranscribeAction["TranscribeAction::stop<br/>src-tauri/src/actions.rs"]
    end
    
    subgraph "Pipeline Code Entity Space"
        ChineseConv["maybe_convert_chinese_variant()<br/>src-tauri/src/actions.rs"]
        PostProcessMain["post_process_transcription()<br/>src-tauri/src/actions.rs"]
        CustomWordCorrection["apply_custom_words()<br/>src-tauri/src/audio_toolkit/text.rs"]
        StripChars["strip_invisible_chars()<br/>src-tauri/src/actions.rs"]
        BuildPrompt["build_system_prompt()<br/>src-tauri/src/actions.rs"]
    end
    
    subgraph "Provider Code Entity Space"
        AppleInt["apple_intelligence::process_text_with_system_prompt()<br/>src-tauri/src/apple_intelligence.rs"]
        StructuredOutput["send_chat_completion_with_schema()<br/>src-tauri/src/llm_client.rs"]
        LegacyMode["send_chat_completion()<br/>src-tauri/src/llm_client.rs"]
    end
    
    subgraph "Settings and State Space"
        Settings["AppSettings<br/>src-tauri/src/settings.rs"]
        Providers["post_process_providers<br/>PostProcessProvider"]
        Models["post_process_models<br/>HashMap<String, String>"]
        ApiKeys["post_process_api_keys<br/>HashMap<String, String>"]
        Prompts["post_process_prompts<br/>Vec<PostProcessPrompt>"]
        CustomWordsSetting["custom_words<br/>Vec<String>"]
    end
    
    subgraph "Frontend Code Entity Space"
        PostProcUI["PostProcessingSettingsApiComponent<br/>src/components/settings/post-processing/PostProcessingSettings.tsx"]
        ProviderState["usePostProcessProviderState()<br/>src/components/settings/PostProcessingSettingsApi/usePostProcessProviderState.ts"]
        CustomWordsUI["CustomWords<br/>src/components/settings/CustomWords.tsx"]
    end
    
    TranscribeAction --> ChineseConv
    ChineseConv --> PostProcessMain
    PostProcessMain --> CustomWordCorrection
    CustomWordCorrection --> BuildPrompt
    CustomWordCorrection --> AppleInt
    CustomWordCorrection --> StructuredOutput
    StructuredOutput -.fallback.-> LegacyMode
    AppleInt --> StripChars
    StructuredOutput --> StripChars
    LegacyMode --> StripChars
    
    PostProcessMain --> Settings
    Settings --> Providers
    Settings --> Models
    Settings --> ApiKeys
    Settings --> Prompts
    Settings --> CustomWordsSetting
    
    PostProcUI --> ProviderState
    CustomWordsUI --> Settings
```

Sources: [src-tauri/src/actions.rs:121-324](), [src-tauri/src/actions.rs:388-430](), [src-tauri/src/llm_client.rs:205-320](), [src/components/settings/post-processing/PostProcessingSettings.tsx:25-144](), [src-tauri/src/audio_toolkit/text.rs:151-154](), [src/components/settings/CustomWords.tsx:20-26]()

---

## Post-Processing Pipeline

The post-processing pipeline is invoked within the `TranscribeAction` stop sequence after successful transcription. The pipeline consists of Chinese variant conversion (if applicable), custom word correction, and LLM-based refinement.

**Diagram: Post-Processing Execution Flow**

```mermaid
sequenceDiagram
    participant TA as TranscribeAction<br/>src-tauri/src/actions.rs
    participant TM as TranscriptionManager<br/>src-tauri/src/transcription.rs
    participant Chinese as maybe_convert_chinese_variant<br/>src-tauri/src/actions.rs
    participant CustomWords as apply_custom_words<br/>src-tauri/src/audio_toolkit/text.rs
    participant PostProc as post_process_transcription<br/>src-tauri/src/actions.rs
    participant Provider as llm_client<br/>src-tauri/src/llm_client.rs
    participant Clipboard as paste()<br/>src-tauri/src/actions.rs
    
    TA->>TM: transcribe(samples)
    TM-->>TA: raw transcription
    
    Note over TA: final_text = transcription
    
    TA->>Chinese: Check language setting
    alt Language is zh-Hans or zh-Hant
        Chinese->>Chinese: Initialize OpenCC converter
        Chinese-->>TA: converted_text
        Note over TA: final_text = converted_text
    end
    
    alt custom_words is not empty
        TA->>CustomWords: apply_custom_words(final_text, custom_words, threshold)
        CustomWords-->>TA: corrected_text
        Note over TA: final_text = corrected_text
    end
    
    alt post_process == true
        TA->>TA: show_processing_overlay()
        TA->>PostProc: post_process_transcription(settings, final_text)
        
        PostProc->>PostProc: build_system_prompt()
        
        alt Provider is Apple Intelligence
            PostProc->>Provider: apple_intelligence::process_text_with_system_prompt
        else Provider supports structured output
            PostProc->>Provider: send_chat_completion_with_schema()
            alt Structured output fails
                PostProc->>Provider: Fallback to legacy send_chat_completion()
            end
        else Legacy mode
            PostProc->>Provider: send_chat_completion()
        end
        
        Provider-->>PostProc: refined_text
        PostProc->>PostProc: strip_invisible_chars()
        PostProc-->>TA: processed_text
        Note over TA: final_text = processed_text
    end
    
    TA->>Clipboard: paste(final_text)
```

Sources: [src-tauri/src/actions.rs:608-667](), [src-tauri/src/actions.rs:638-652](), [src-tauri/src/llm_client.rs:205-320](), [src-tauri/src/audio_toolkit/text.rs:151-154]()

---

## Provider System

The provider system abstracts different LLM backends behind a common interface. Each provider is identified by a unique `id` and contains configuration for API endpoints, authentication, and capabilities.

### Provider Types

| Provider Type | ID Pattern | Features | Platform Requirements |
|--------------|-----------|----------|----------------------|
| **OpenAI** | `openai` | Structured output, standard API | All platforms |
| **Anthropic** | `anthropic` | Specialized headers (`x-api-key`) | All platforms |
| **Custom OpenAI-Compatible** | `custom` | Configurable base URL | All platforms |
| **Apple Intelligence** | `apple_intelligence` | On-device processing, no API key | macOS 15.1+ (Swift check: 26.0), Apple Silicon |

### Provider Configuration

Providers are stored in `AppSettings` and accessed via the settings system. The system also handles specialized reasoning configurations for providers like OpenRouter and custom endpoints to avoid JSON pollution.

| Setting Field | Type | Purpose |
|--------------|------|---------|
| `post_process_providers` | `Vec<PostProcessProvider>` | List of available providers |
| `post_process_provider_id` | `Option<String>` | Currently selected provider ID |
| `post_process_api_keys` | `HashMap<String, String>` | Authentication keys per provider |
| `post_process_models` | `HashMap<String, String>` | Selected model name per provider |

**Reasoning Handling:**
The system explicitly manages `reasoning_effort`, `reasoning` (OpenRouter), and `thinking` (DeepSeek) configurations via `reasoning_disable_params` in `src-tauri/src/llm_client.rs` to ensure structured output remains valid and avoids polluting the final text with chain-of-thought tokens [src-tauri/src/llm_client.rs:61-86]().

Sources: [src-tauri/src/actions.rs:121-198](), [src-tauri/src/llm_client.rs:61-86](), [src-tauri/src/llm_client.rs:137-171]()

---

## Prompt System

The prompt system provides template-based text transformation instructions. Users can define multiple prompts and select which one to apply during post-processing.

### Prompt Structure

Prompts are stored as `PostProcessPrompt` objects containing an `id`, `name`, and `prompt` template text.

### Template Variables

| Variable | Replacement | Usage Mode |
|----------|------------|-----------|
| `${output}` | Transcription text | **Legacy mode**: Replaced inline in prompt |
| `${output}` | *(removed)* | **Structured mode**: Transcription sent as user message |

### System vs User Messages

The `build_system_prompt` function transforms prompt templates for structured output mode by removing the `${output}` placeholder, as the transcription is sent separately in the user content [src-tauri/src/actions.rs:84-86]().

Sources: [src-tauri/src/actions.rs:84-86](), [src-tauri/src/actions.rs:145-171](), [src-tauri/src/actions.rs:192-193]()

---

## Structured Output Mode

Structured output mode uses JSON schema validation to ensure LLM responses conform to a predictable format. This mode is available for providers that support structured output.

### JSON Schema Definition

The system defines a strict schema for transcription responses using the `TRANSCRIPTION_FIELD` constant [src-tauri/src/actions.rs:62](), requiring an object with a single string property containing the cleaned transcription text.

Sources: [src-tauri/src/actions.rs:62](), [src-tauri/src/actions.rs:225-235](), [src-tauri/src/llm_client.rs:252-259]()

### Structured Output Request Flow

**Diagram: Structured Output Processing**

```mermaid
graph TB
    CheckSupport["Check provider.supports_structured_output<br/>src-tauri/src/actions.rs"]
    BuildMessages["build_system_prompt(prompt)<br/>System message"]
    UserMsg["transcription → user message<br/>src-tauri/src/actions.rs"]
    Schema["Define JSON schema<br/>src-tauri/src/actions.rs"]
    SendRequest["send_chat_completion_with_schema()<br/>src-tauri/src/llm_client.rs"]
    ParseResponse["Parse JSON response<br/>src-tauri/src/actions.rs"]
    
    CheckSupport -->|true| BuildMessages
    BuildMessages --> UserMsg
    UserMsg --> Schema
    Schema --> SendRequest
    SendRequest --> ParseResponse
    
    ExtractField["Extract json['transcription']<br/>src-tauri/src/actions.rs"]
    StripInvis["strip_invisible_chars()<br/>src-tauri/src/actions.rs"]
    FallbackRaw["Return raw content if parse fails<br/>src-tauri/src/actions.rs"]
    FallbackLegacy["Fallback to legacy mode<br/>src-tauri/src/actions.rs"]
    
    ParseResponse --> ExtractField
    ExtractField --> StripInvis
    ParseResponse -.parse error.-> FallbackRaw
    SendRequest -.API error.-> FallbackLegacy
```

Sources: [src-tauri/src/actions.rs:189-324](), [src-tauri/src/llm_client.rs:205-320]()

---

## Legacy Mode

Legacy mode is used when structured output is unavailable or fails. This mode performs simple string substitution of `${output}` in the prompt template before invoking `send_chat_completion` [src-tauri/src/llm_client.rs:185-202]().

Sources: [src-tauri/src/actions.rs:320-324](), [src-tauri/src/llm_client.rs:185-202]()

---

## Chinese Variant Conversion

The `maybe_convert_chinese_variant` function handles Simplified ↔ Traditional Chinese conversion using the `ferrous_opencc` library. This runs **before** LLM post-processing based on the user's selected language setting (`zh-Hans` or `zh-Hant`) [src-tauri/src/actions.rs:388-430]().

Sources: [src-tauri/src/actions.rs:388-430]()

---

## Custom Word Correction

The system provides a fuzzy matching mechanism to correct transcribed words against a user-defined list of custom words via `apply_custom_words` [src-tauri/src/audio_toolkit/text.rs:151-154]() in `audio_toolkit::text`.

### Key Functions and Modules

*   `build_ngram`: Cleans and concatenates words for n-gram matching [src-tauri/src/audio_toolkit/text.rs:10-16]().
*   `build_match_key`: Normalizes words by stripping punctuation and lowercasing [src-tauri/src/audio_toolkit/text.rs:18-23]().
*   `find_best_match`: Compares a candidate word against custom words using Levenshtein distance and Soundex [src-tauri/src/audio_toolkit/text.rs:79-134]().
*   `is_supported_fuzzy_key`: Validates keys for fuzzy matching [src-tauri/src/audio_toolkit/text.rs:58-60]().
*   `supports_soundex`: Validates keys suitable for Soundex [src-tauri/src/audio_toolkit/text.rs:62-64]().

Sources: [src-tauri/src/audio_toolkit/text.rs:10-16](), [src-tauri/src/audio_toolkit/text.rs:18-23](), [src-tauri/src/audio_toolkit/text.rs:58-60](), [src-tauri/src/audio_toolkit/text.rs:62-64](), [src-tauri/src/audio_toolkit/text.rs:79-134](), [src-tauri/src/audio_toolkit/text.rs:151-154]()

---

## Apple Intelligence Integration

On Apple Silicon Macs running macOS 15.1+ (internally referenced as macOS 26.0 in Swift availability checks), the system can use on-device Apple Intelligence for post-processing via `apple_intelligence.swift` and `apple_intelligence.rs` [src-tauri/swift/apple_intelligence.swift:5-9](), [src-tauri/swift/apple_intelligence.swift:54-129]().

Sources: [src-tauri/swift/apple_intelligence.swift:5-9](), [src-tauri/swift/apple_intelligence.swift:54-129](), [src-tauri/src/apple_intelligence.rs:33-73](), [src-tauri/src/actions.rs:196-222](), [src-tauri/swift/apple_intelligence_stub.swift:1-45]()

---

## Frontend Integration

The frontend manages provider settings, model lists, and custom word configuration via `usePostProcessProviderState` [src/components/settings/PostProcessingSettingsApi/usePostProcessProviderState.ts:40-40](), `PostProcessingSettingsApiComponent` [src/components/settings/post-processing/PostProcessingSettings.tsx:25-25](), and the `CustomWords` component [src/components/settings/CustomWords.tsx:21-21]().

Sources: [src/components/settings/PostProcessingSettingsApi/usePostProcessProviderState.ts:33-210](), [src/components/settings/post-processing/PostProcessingSettings.tsx:25-144](), [src/components/settings/CustomWords.tsx:20-26]()

---

## Error Handling and Fallbacks

The system implements multiple fallback layers: validation, reasoning rejection caching via `reasoning_rejections` [src-tauri/src/llm_client.rs:91-94](), structured-to-legacy fallback, JSON parsing error recovery, and raw transcription fallback [src-tauri/src/actions.rs:121-324](), [src-tauri/src/actions.rs:638-652]().

Sources: [src-tauri/src/actions.rs:121-324](), [src-tauri/src/actions.rs:638-652](), [src-tauri/src/llm_client.rs:90-110]()

---

# Page: Recording Overlay System

# Recording Overlay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/src/overlay.rs](src-tauri/src/overlay.rs)
- [src/components/settings/MicrophoneSelector.tsx](src/components/settings/MicrophoneSelector.tsx)
- [src/components/settings/OutputDeviceSelector.tsx](src/components/settings/OutputDeviceSelector.tsx)
- [src/components/settings/ShowOverlay.tsx](src/components/settings/ShowOverlay.tsx)
- [src/components/ui/Dropdown.tsx](src/components/ui/Dropdown.tsx)
- [src/overlay/RecordingOverlay.css](src/overlay/RecordingOverlay.css)
- [src/overlay/RecordingOverlay.tsx](src/overlay/RecordingOverlay.tsx)

</details>



## Purpose and Scope

The Recording Overlay System provides visual feedback during transcription operations by displaying a small, non-intrusive floating window that shows the current state (recording, streaming, transcribing, or processing). The overlay automatically positions itself on the monitor containing the cursor and remains above all other windows without stealing focus.

This document covers overlay window creation, platform-specific implementations (`tauri-nspanel`, `gtk-layer-shell`, Win32 API), positioning logic, and the React-based state display.

Sources: `[src-tauri/src/overlay.rs:1-184]()`, `[src/overlay/RecordingOverlay.tsx:1-151]()`

---

## Architecture Overview

The overlay system implements three distinct platform-specific strategies to achieve always-on-top floating window behavior. Unlike the main application window, the overlay is designed to be transient and responsive to real-time audio input levels and transcription progress.

### Code Entity Space to System Names

```mermaid
graph TB
    subgraph "Backend (Rust) - src-tauri/src/overlay.rs"
        CreateOverlay["create_recording_overlay"]
        ShowStates["show_overlay_state"]
        HideOverlay["hide_recording_overlay"]
        UpdatePosition["update_overlay_position"]
        EmitLevels["emit_levels"]
    end
    
    subgraph "Frontend (React) - src/overlay/"
        Component["RecordingOverlay.tsx"]
        Styles["RecordingOverlay.css"]
        StateHook["useState: OverlayState"]
        LevelHook["useState: levels"]
        StreamHook["useState: streamText"]
    end

    subgraph "Platform Implementation"
        NSPanel["tauri-nspanel (macOS)"]
        LayerShell["gtk-layer-shell (Linux)"]
        Win32["SetWindowPos (Windows)"]
    end
    
    ShowStates -- "emit('show-overlay')" --> Component
    EmitLevels -- "emit('mic-level')" --> Component
    HideOverlay -- "emit('hide-overlay')" --> Component
    Component -- "commands.cancelOperation" --> Backend["utils.rs:cancel_current_operation"]
    
    CreateOverlay --> NSPanel
    CreateOverlay --> LayerShell
    CreateOverlay --> Win32
```

Sources: `[src-tauri/src/overlay.rs:1-10]`, `[src/overlay/RecordingOverlay.tsx:1-18]()`

---

## Window Creation and Geometry

The overlay window is a separate webview entry point (`recording_overlay`). It is created during initialization but remains hidden until a recording action is triggered.

### Window Properties and Sizing

The overlay uses two primary size profiles defined in Rust and synchronized with CSS variables:

| Profile | Dimensions (WxH) | Usage |
|----------|-------|---------|
| Compact | `266.0` x `50.0` | Minimal, Recording, Transcribing, Processing `[src-tauri/src/overlay.rs:51-53]()` |
| Stream | `400.0` x `120.0` | "Live" streaming text display `[src-tauri/src/overlay.rs:55-56]()` |

The `overlay_dimensions` function determines the required window size based on the UI state `[src-tauri/src/overlay.rs:79-85]()`. The window is configured to be frameless, transparent, and excluded from the taskbar.

Sources: `[src-tauri/src/overlay.rs:37-86]()`

---

## Platform-Specific Implementations

### macOS: NSPanel Integration
On macOS, the overlay uses `tauri-nspanel` to create a native `NSPanel` via the `tauri_panel!` macro `[src-tauri/src/overlay.rs:27-35]()`. This is critical for appearing over full-screen applications. The panel is configured with `can_become_key_window: false` and `is_floating_panel: true`.

Sources: `[src-tauri/src/overlay.rs:15-35]()`

### Linux: GTK Layer Shell
Linux implementations utilize `gtk-layer-shell` to anchor the window to the desktop's overlay layer `[src-tauri/src/overlay.rs:143-168]()`. It uses `Layer::Overlay` and `KeyboardMode::None`. The `configure_layer_shell_position` function adjusts the `Edge::Top` or `Edge::Bottom` anchors and margins based on user settings `[src-tauri/src/overlay.rs:105-115]`.

Sources: `[src-tauri/src/overlay.rs:21-26]`, `[src-tauri/src/overlay.rs:104-168]()`

### Windows: Win32 Z-Order Control
Windows uses the Win32 `SetWindowPos` API with `HWND_TOPMOST` and `SWP_NOACTIVATE` `[src-tauri/src/overlay.rs:173-184]()`. This ensures the window stays on top of other windows without taking focus from the user's active application.

Sources: `[src-tauri/src/overlay.rs:170-184]()`

---

## Positioning Logic

The overlay is dynamically positioned on the monitor where the user's cursor is currently located.

```mermaid
graph TD
    A["Trigger Overlay"] --> B["input::get_cursor_position"]
    B --> C["get_monitor_with_cursor"]
    C --> D["calculate_overlay_position"]
    D --> E["Apply Platform Offsets"]
    E --> F["overlay_window.set_position"]
```

Sources: `[src-tauri/src/overlay.rs:90-116]()`

**Vertical Offsets (Logical Pixels):**
- **macOS:** Top: `46.0`, Bottom: `15.0` `[src-tauri/src/overlay.rs:91-96]()`
- **Windows/Linux:** Top: `4.0`, Bottom: `40.0` `[src-tauri/src/overlay.rs:92-99]()`

Sources: `[src-tauri/src/overlay.rs:90-116]()`

---

## Frontend Implementation

The `RecordingOverlay.tsx` component manages the visual state and transitions.

### State Transitions
The overlay supports primary states defined as `OverlayState`: `recording`, `streaming`, `transcribing`, `processing`, `notice`, and `live_notice` `[src/overlay/RecordingOverlay.tsx:19-25]()`.

1. **Recording/Minimal:** Shows a small pill with a waveform and a cancel button `[src/overlay/RecordingOverlay.tsx:49]()`.
2. **Streaming (Live):** Expands into a larger panel showing committed and tentative text `[src/overlay/RecordingOverlay.tsx:66-70]()`.
3. **Transcribing/Processing:** The pill remains visible but changes the label to indicate background work `[src/overlay/RecordingOverlay.tsx:22-23]()`.

### Waveform Visualization
Audio levels are received via events as FFT buckets `[src/overlay/RecordingOverlay.tsx:32]()`. The frontend performs smoothing to ensure fluid animation of the visible bars `[src/overlay/RecordingOverlay.tsx:87-112]()`.

### Live Text Management
In the `streaming` state, the overlay handles text overflow and scrolling using `capRef` and `pinnedRef` to determine whether the view should auto-scroll or pause when the user scrolls up `[src/overlay/RecordingOverlay.tsx:88-91]()`.

Sources: `[src/overlay/RecordingOverlay.tsx:1-151]()`, `[src/overlay/RecordingOverlay.css:1-170]()`

---

# Page: Audio Feedback and Sound Themes

# Audio Feedback and Sound Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/resources/marimba_start.wav](src-tauri/resources/marimba_start.wav)
- [src-tauri/resources/marimba_stop.wav](src-tauri/resources/marimba_stop.wav)
- [src-tauri/resources/pop_start.wav](src-tauri/resources/pop_start.wav)
- [src-tauri/resources/pop_stop.wav](src-tauri/resources/pop_stop.wav)
- [src/components/settings/AlwaysOnMicrophone.tsx](src/components/settings/AlwaysOnMicrophone.tsx)
- [src/components/settings/AudioFeedback.tsx](src/components/settings/AudioFeedback.tsx)
- [src/components/settings/SoundPicker.tsx](src/components/settings/SoundPicker.tsx)
- [src/components/settings/VolumeSlider.tsx](src/components/settings/VolumeSlider.tsx)

</details>



This page details Handy's audio feedback system, covering the playback of start/stop sound effects, selection of output devices, volume control, and the management of bundled and custom sound resources.

## Overview of Audio Feedback System

Handy provides audio feedback to indicate when transcription starts and stops. Users can enable or disable this feature, choose from predefined sound themes, or use custom sound files. The system also allows selection of the audio output device and adjustment of the feedback volume.

### Core Components

The audio feedback system is primarily implemented in the Rust backend, leveraging the `rodio` and `cpal` crates for audio playback and device management.

*   **`audio_feedback.rs`**: Contains the core logic for playing sounds, resolving sound file paths, and interacting with audio devices. [src-tauri/src/audio_feedback.rs:1-137]()
*   **`audio.rs`**: Exposes Tauri commands for listing output devices, playing test sounds, and checking for custom sound files. [src-tauri/src/commands/audio.rs:1-380]()
*   **`settings.rs`**: Defines the `SoundTheme` enum and stores user preferences related to audio feedback.
*   **Frontend Components**: React components like `AudioFeedback.tsx` [src/components/settings/AudioFeedback.tsx:1-31]() and `SoundPicker.tsx` [src/components/settings/SoundPicker.tsx:1-73]() provide the user interface for configuring these settings.

### Sound Themes and Resources

Handy bundles two default sound themes: "Marimba" and "Pop".
*   **Marimba**: `marimba_start.wav` [src-tauri/resources/marimba_start.wav:1-1]() and `marimba_stop.wav` [src-tauri/resources/marimba_stop.wav:1-1]()
*   **Pop**: `pop_start.wav` [src-tauri/resources/pop_start.wav:1-1]() and `pop_stop.wav` [src-tauri/resources/pop_stop.wav:1-42]()

Users can also provide custom `custom_start.wav` and `custom_stop.wav` files, which are stored in the application's data directory.

Sources:
- [src-tauri/src/audio_feedback.rs:1-137]()
- [src-tauri/src/commands/audio.rs:1-380]()
- [src/components/settings/AudioFeedback.tsx:1-31]()
- [src/components/settings/SoundPicker.tsx:1-73]()
- [src-tauri/resources/marimba_start.wav:1-1]()
- [src-tauri/resources/marimba_stop.wav:1-1]()
- [src-tauri/resources/pop_start.wav:1-1]()
- [src-tauri/resources/pop_stop.wav:1-42]()

## Implementation Details

### Sound Playback Flow

The `play_feedback_sound` function [src-tauri/src/audio_feedback.rs:48-55]() is the entry point for playing a feedback sound.

1.  **Settings Check**: It first checks if `settings.audio_feedback` is enabled. If not, playback is skipped. [src-tauri/src/audio_feedback.rs:50-52]()
2.  **Path Resolution**: `resolve_sound_path` [src-tauri/src/audio_feedback.rs:21-29]() determines the correct path to the sound file based on the selected `SoundTheme` and `SoundType` (Start/Stop).
    *   For `Custom` themes, it resolves paths in the application's data directory using `crate::portable::resolve_app_data`. [src-tauri/src/audio_feedback.rs:25-27]()
    *   For bundled themes, it resolves paths from the application's resources using `app.path().resolve`. [src-tauri/src/audio_feedback.rs:28]()
3.  **Asynchronous Playback**: `play_sound_async` [src-tauri/src/audio_feedback.rs:75-81]() spawns a new thread to play the sound, preventing UI blocking.
4.  **Audio Output**: `play_sound_at_path` [src-tauri/src/audio_feedback.rs:90-94]() retrieves the `audio_feedback_volume` and `selected_output_device` from settings.
5.  **`rodio` Playback**: `play_audio_file` [src-tauri/src/audio_feedback.rs:97-137]() uses `rodio` to:
    *   Create an `OutputStreamBuilder`. If a `selected_output_device` is specified and found via `cpal`, it uses that device; otherwise, it falls back to the default device. [src-tauri/src/audio_feedback.rs:102-129]()
    *   Open the audio file using `std::fs::File` and `std::io::BufReader`. [src-tauri/src/audio_feedback.rs:134-135]()
    *   Play the sound through a `rodio::Sink` and apply the configured volume. [src-tauri/src/audio_feedback.rs:137]()
    *   `sink.sleep_until_end()` ensures the sound plays completely before the thread exits. [src-tauri/src/audio_feedback.rs:137]()

### Diagram: Audio Feedback Playback

```mermaid
graph TD
    A["User Action: Start/Stop Transcription"] --> B{"Audio Feedback Enabled?"};
    B -- No --> E["End"];
    B -- Yes --> C["play_feedback_sound(app, sound_type)"];
    C --> C1{"Get AppSettings"};
    C1 --> D["resolve_sound_path(app, settings, sound_type)"];
    D -- Path Found --> F["play_sound_async(app, path)"];
    D -- Path Not Found --> E;
    F --> G{"Spawn New Thread"};
    G --> H["play_sound_at_path(app, path)"];
    H --> H1{"Get AppSettings (volume, output device)"};
    H1 --> I["play_audio_file(path, selected_device, volume)"];
    I --> J{"cpal: List Output Devices"};
    J -- Device Found/Default --> K["rodio: OutputStreamBuilder::from_device/default"];
    J -- Device Not Found --> K["rodio: OutputStreamBuilder::from_default_device"];
    K --> L["rodio: Open Stream"];
    L --> M["rodio: Create Mixer"];
    M --> N["Open Sound File (BufReader)"];
    N --> O["rodio: Play Sound (Sink)"];
    O --> P["Set Sink Volume"];
    P --> Q["Sink: sleep_until_end()"];
    Q --> R["Thread Exits"];
    R --> E;
```
Sources:
- [src-tauri/src/audio_feedback.rs:48-55]()
- [src-tauri/src/audio_feedback.rs:50-52]()
- [src-tauri/src/audio_feedback.rs:21-29]()
- [src-tauri/src/audio_feedback.rs:25-27]()
- [src-tauri/src/audio_feedback.rs:28]()
- [src-tauri/src/audio_feedback.rs:75-81]()
- [src-tauri/src/audio_feedback.rs:90-94]()
- [src-tauri/src/audio_feedback.rs:97-137]()
- [src-tauri/src/audio_feedback.rs:102-129]()
- [src-tauri/src/audio_feedback.rs:134-135]()
- [src-tauri/src/audio_feedback.rs:137]()
- [src-tauri/src/audio_feedback.rs:137]()

### Output Device Selection

The `get_available_output_devices` Tauri command [src-tauri/src/commands/audio.rs:209-220]() lists all available audio output devices using `cpal::Host::output_devices`. The results are mapped to `AudioDevice` structs [src-tauri/src/commands/audio.rs:38-42]() which include an `index` (device ID), `name`, and `is_default` flag.

The `update_selected_output_device` command [src-tauri/src/commands/audio.rs:223-230]() updates the `selected_output_device` setting.

Sources:
- [src-tauri/src/commands/audio.rs:209-220]()
- [src-tauri/src/commands/audio.rs:38-42]()
- [src-tauri/src/commands/audio.rs:223-230]()

### Volume Control

The `audio_feedback_volume` setting, a `f32` value between 0.0 and 1.0, directly controls the volume of the `rodio::Sink` during playback [src-tauri/src/audio_feedback.rs:137](). The `VolumeSlider` component [src/components/settings/VolumeSlider.tsx:1-29]() provides the UI mechanism for adjusting this value in real time.

Sources:
- [src-tauri/src/audio_feedback.rs:137]()
- [src/components/settings/VolumeSlider.tsx:1-29]()

### Custom Sound Files

Users can place `custom_start.wav` and `custom_stop.wav` files in the application's data directory.
The `check_custom_sounds` Tauri command [src-tauri/src/commands/audio.rs:28-35]() checks for the existence of these files using `custom_sound_exists` [src-tauri/src/commands/audio.rs:23-26]() and returns a `CustomSounds` struct [src-tauri/src/commands/audio.rs:17-21]() to the frontend, which then enables the "Custom" sound theme option in the UI [src/components/settings/SoundPicker.tsx:37-39]().

Sources:
- [src-tauri/src/commands/audio.rs:28-35]()
- [src-tauri/src/commands/audio.rs:23-26]()
- [src-tauri/src/commands/audio.rs:17-21]()
- [src/components/settings/SoundPicker.tsx:37-39]()

### Diagram: Audio Device and Sound Theme Management

```mermaid
graph TD
    subgraph Frontend
        UI["User Interface: Settings Page"]
        SoundPickerComponent["SoundPicker.tsx"]
        VolumeSliderComponent["VolumeSlider.tsx"]
        AudioFeedbackToggle["AudioFeedback.tsx"]
    end

    subgraph Backend (Rust)
        AudioCommands["src-tauri/src/commands/audio.rs"]
        AudioFeedbackModule["src-tauri/src/audio_feedback.rs"]
        SettingsModule["src-tauri/src/settings.rs"]
        CpalHost["cpal::Host"]
        RodioStream["rodio::OutputStream"]
        RodioSink["rodio::Sink"]
    end

    subgraph Resources
        BundledSounds["src-tauri/resources/*.wav"]
        AppData["App Data Directory: custom_start.wav, custom_stop.wav"]
    end

    UI -- "Toggle Audio Feedback" --> AudioFeedbackToggle;
    AudioFeedbackToggle -- "updateSetting('audio_feedback', enabled)" --> SettingsModule;

    UI -- "Select Sound Theme" --> SoundPickerComponent;
    SoundPickerComponent -- "check_custom_sounds()" --> AudioCommands;
    AudioCommands -- "custom_sound_exists()" --> AppData;
    AudioCommands -- "Returns CustomSounds { start, stop }" --> SoundPickerComponent;
    SoundPickerComponent -- "updateSetting('sound_theme', theme)" --> SettingsModule;
    SoundPickerComponent -- "playTestSound('start'/'stop')" --> AudioCommands;
    AudioCommands -- "play_test_sound()" --> AudioFeedbackModule;

    UI -- "Adjust Volume" --> VolumeSliderComponent;
    VolumeSliderComponent -- "updateSetting('audio_feedback_volume', volume)" --> SettingsModule;

    UI -- "Select Output Device" --> AudioCommands;
    AudioCommands -- "get_available_output_devices()" --> CpalHost;
    CpalHost -- "Lists devices" --> AudioCommands;
    AudioCommands -- "Returns Vec<AudioDevice>" --> UI;
    UI -- "update_selected_output_device(device_id)" --> AudioCommands;
    AudioCommands -- "updateSetting('selected_output_device', device_id)" --> SettingsModule;

    AudioFeedbackModule -- "resolve_sound_path()" --> BundledSounds;
    AudioFeedbackModule -- "resolve_sound_path()" --> AppData;
    AudioFeedbackModule -- "play_audio_file()" --> RodioStream;
    RodioStream --> RodioSink;
    RodioSink -- "Set volume" --> SettingsModule;
    RodioSink -- "Play sound" --> CpalHost;

    SettingsModule -- "Reads/Writes settings" --> UI;
```
Sources:
- [src-tauri/src/commands/audio.rs:209-220]()
- [src-tauri/src/commands/audio.rs:38-42]()
- [src-tauri/src/commands/audio.rs:223-230]()
- [src-tauri/src/audio_feedback.rs:137]()
- [src-tauri/src/commands/audio.rs:28-35]()
- [src-tauri/src/commands/audio.rs:23-26]()
- [src-tauri/src/commands/audio.rs:17-21]()
- [src/components/settings/SoundPicker.tsx:27-29]()
- [src-tauri/resources/marimba_start.wav:1-1]()
- [src-tauri/resources/marimba_stop.wav:1-1]()
- [src-tauri/resources/pop_start.wav:1-1]()
- [src-tauri/resources/pop_stop.wav:1-42]()
- [src/components/settings/AudioFeedback.tsx:1-31]()
- [src/components/settings/SoundPicker.tsx:1-73]()

## Frontend Integration

The frontend provides a user-friendly interface for managing audio feedback settings.

*   **`AudioFeedback.tsx`**: A `ToggleSwitch` component [src/components/settings/AudioFeedback.tsx:19-27]() to enable or disable audio feedback globally, controlled by the `audio_feedback` setting.
*   **`VolumeSlider.tsx`**: A slider component [src/components/settings/VolumeSlider.tsx:14-27]() to adjust the `audio_feedback_volume`.
*   **`SoundPicker.tsx`**: A `Dropdown` component [src/components/settings/SoundPicker.tsx:54-61]() to select the `sound_theme` (Marimba, Pop, or Custom). It dynamically adds the "Custom" option if `custom_start.wav` and `custom_stop.wav` are detected [src/components/settings/SoundPicker.tsx:37-39](). A `PlayIcon` button [src/components/settings/SoundPicker.tsx:62-69]() allows users to preview the selected sound theme by calling `playTestSound` [src/components/settings/SoundPicker.tsx:19-19]().

Sources:
- [src/components/settings/AudioFeedback.tsx:19-27]()
- [src/components/settings/VolumeSlider.tsx:14-27]()
- [src/components/settings/SoundPicker.tsx:54-61]()
- [src/components/settings/SoundPicker.tsx:37-39]()
- [src/components/settings/SoundPicker.tsx:62-69]()
- [src/components/settings/SoundPicker.tsx:19-19]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/settings/general/GeneralSettings.tsx](src/components/settings/general/GeneralSettings.tsx)
- [src/components/ui/Input.tsx](src/components/ui/Input.tsx)
- [src/components/ui/Textarea.tsx](src/components/ui/Textarea.tsx)

</details>



This page documents Handy's React-based frontend UI components, navigation structures, and user interaction patterns. Handy's UI layer is built with React and TypeScript, leveraging Vite for bundling and Tailwind CSS for styling [package.json:21-62](). For specific details on sub-topics, see the child pages:
- Settings UI: [Settings Interface](#6.1)
- First-run experience: [Onboarding Flow](#6.2)
- State synchronization: [State Management](#6.3)
- Tray menu operations: [System Tray Integration](#6.4)
- History and release notes: [History, Updates and What's New](#6.5)

---

## Overview

The user interface consists of three primary desktop surfaces: the main settings window driven by a sidebar layout [src/components/Sidebar.tsx:84-126](), the floating recording overlay window, and the system tray menu. The frontend leverages Zustand for state management and `react-i18next` for multi-language support [src/components/Sidebar.tsx:2-6]().

```mermaid
graph TB
    subgraph "Frontend Code Entities"
        Sidebar["Sidebar.tsx"]
        General["GeneralSettings.tsx"]
        ModelCard["ModelSettingsCard.tsx"]
        Input["Input.tsx"]
        Textarea["Textarea.tsx"]
    end
    
    subgraph "Runtime Systems"
        Config["SECTIONS_CONFIG"]
        Store["useSettings Hook"]
    end
    
    Sidebar -->|"Renders via"| Config
    Config -->|"Points to"| General
    General -->|"Includes"| ModelCard
    General -->|"Uses"| Input
    General -->|"Uses"| Textarea
    General -->|"Reads state via"| Store
```
**Sources:** [src/components/Sidebar.tsx:1-126](), [src/components/settings/general/GeneralSettings.tsx:1-56](), [src/components/ui/Input.tsx:1-32](), [src/components/ui/Textarea.tsx:1-27]()

---

## Component Hierarchy and Navigation

Navigation across configuration views is centralized in the `Sidebar` component [src/components/Sidebar.tsx:84-126](). The sidebar dynamically filters available settings sections based on feature flags and settings defined in `SECTIONS_CONFIG` [src/components/Sidebar.tsx:34-77]().

```mermaid
graph LR
    subgraph "Navigation State"
        Active["activeSection State"]
        OnChange["onSectionChange Callback"]
    end
    
    subgraph "Code Components"
        Side["Sidebar.tsx"]
        Gen["GeneralSettings.tsx"]
        Mod["ModelsSettings.tsx"]
        Adv["AdvancedSettings.tsx"]
    end
    
    Side -->|"Reads"| Active
    Side -->|"Triggers"| OnChange
    OnChange -->|"Switches to"| Gen
    OnChange -->|"Switches to"| Mod
    OnChange -->|"Switches to"| Adv
```
**Sources:** [src/components/Sidebar.tsx:34-126]()

For comprehensive details on individual settings pages such as sidebar navigation primitives and debug sections, refer to [Settings Interface](#6.1). For setup and migration flows, see [Onboarding Flow](#6.2).

---

## Reusable UI Primitives

Handy implements a design system of atomic UI components to maintain visual consistency across settings panels and dialogs:
- **`Input`**: Styled form text inputs supporting `default` and `compact` variants with hover and focus ring transitions [src/components/ui/Input.tsx:7-32]().
- **`Textarea`**: Multi-line text inputs supporting customizable height and resizing options [src/components/ui/Textarea.tsx:8-27]().
- **`SettingsGroup`**: Grouping container used across `GeneralSettings` to organize configuration blocks [src/components/settings/general/GeneralSettings.tsx:29-53]().

**Sources:** [src/components/ui/Input.tsx:7-32](), [src/components/ui/Textarea.tsx:8-27](), [src/components/settings/general/GeneralSettings.tsx:29-53]()

---

## State Management and Platform Integration

The frontend synchronizes state asynchronously with the Rust backend via Tauri IPC commands. For details on Zustand stores, bindings, and optimistic updates, see [State Management](#6.3). For system tray icon states, quick actions, and secure input warnings, see [System Tray Integration](#6.4).

---

# Page: Settings Interface

# Settings Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/settings/StartHidden.tsx](src/components/settings/StartHidden.tsx)
- [src/components/settings/TranslateToEnglish.tsx](src/components/settings/TranslateToEnglish.tsx)
- [src/components/settings/advanced/AdvancedSettings.tsx](src/components/settings/advanced/AdvancedSettings.tsx)
- [src/components/settings/debug/index.ts](src/components/settings/debug/index.ts)
- [src/components/ui/Button.tsx](src/components/ui/Button.tsx)
- [src/components/ui/SettingContainer.tsx](src/components/ui/SettingContainer.tsx)
- [src/components/ui/ToggleSwitch.tsx](src/components/ui/ToggleSwitch.tsx)
- [src/components/ui/Tooltip.tsx](src/components/ui/Tooltip.tsx)
- [src/components/ui/index.ts](src/components/ui/index.ts)

</details>



This page documents the frontend UI components and interaction patterns that comprise Handy's settings interface. It covers the React component structure, reusable UI primitives, and how user configuration is presented and managed in the interface layer.

For the underlying settings data structure and persistence, see **5.1 Settings System**. For state management patterns and the Zustand store implementation, see **6.3 State Management**.

## Overview

The settings interface is organized into distinct pages accessible from navigation components. Each page uses a consistent set of reusable UI components (`SettingContainer`, `ToggleSwitch`, `Tooltip`, etc.) that connect to the backend via state hooks.

### Sidebar Navigation & Component Mapping
Navigation routes map directly to settings modules under `src/components/settings/`. The following diagram bridges the natural language conceptual space of settings sections to their implementing code entities.

**Title: Natural-to-Code Mapping for Settings Subsystems**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_Adv["Advanced Settings Module"]
        NS_Gen["General Settings & Toggles"]
        NS_UI["UI Primitives Library"]
    end

    subgraph "CodeEntitySpace [src/components/settings/]"
        CE_Adv["AdvancedSettings.tsx<br/>[src/components/settings/advanced/AdvancedSettings.tsx:30-85]()"]
        CE_Toggle["ToggleSwitch.tsx<br/>[src/components/ui/ToggleSwitch.tsx:17-50]()"]
        CE_Container["SettingContainer.tsx<br/>[src/components/ui/SettingContainer.tsx:17-113]()"]
        CE_StartHidden["StartHidden.tsx<br/>[src/components/settings/StartHidden.tsx:11-31]()"]
        CE_Translate["TranslateToEnglish.tsx<br/>[src/components/settings/TranslateToEnglish.tsx:11-30]()"]
    end

    NS_Adv --> CE_Adv
    NS_Gen --> CE_Toggle
    NS_UI --> CE_Container
    CE_Adv --> CE_StartHidden
    CE_Adv --> CE_Translate
    CE_Toggle --> CE_Container
```

Sources: [src/components/settings/advanced/AdvancedSettings.tsx:30-85](), [src/components/ui/SettingContainer.tsx:17-113](), [src/components/ui/ToggleSwitch.tsx:17-50]()

## UI Primitives

### SettingContainer
The `SettingContainer` component (`[src/components/ui/SettingContainer.tsx:17-113]()`) is the base wrapper for individual settings items. It handles:
- **Title and Description**: Supports `inline` text or `tooltip` info icons via `InfoTooltip` (`[src/components/ui/SettingContainer.tsx:28-33]()`).
- **Layout**: Supports `horizontal` (label left, control right) or `stacked` layouts (`[src/components/ui/SettingContainer.tsx:23]`, `[src/components/ui/SettingContainer.tsx:39]`).
- **Grouping**: The `grouped` prop adjusts borders and padding for rendering inside a `SettingsGroup` (`[src/components/ui/SettingContainer.tsx:35-37]()`, `[src/components/ui/SettingContainer.tsx:72-76]()`).
- **Growth & State**: Handles `grow` proportions (`[src/components/ui/SettingContainer.tsx:78-80]()`) and `disabled` opacities (`[src/components/ui/SettingContainer.tsx:45]`, `[src/components/ui/SettingContainer.tsx:88]()`).

Sources: [src/components/ui/SettingContainer.tsx:17-113]()

### ToggleSwitch and Switches
The `ToggleSwitch` component (`[src/components/ui/ToggleSwitch.tsx:17-50]`) pairs a `SettingContainer` with a `Switch` control (`[src/components/ui/ToggleSwitch.tsx:37-42]()`). It handles active updating spinners when persistence operations are in flight (`[src/components/ui/ToggleSwitch.tsx:43-47]()`).

Sources: [src/components/ui/ToggleSwitch.tsx:17-50]()

### Tooltip Architecture
The `Tooltip` component (`[src/components/ui/Tooltip.tsx:33-164]()`) provides asynchronous hover and keyboard focus hints (`[src/components/ui/Tooltip.tsx:53-57]()`). It mounts tooltips via portals (`[src/components/ui/Tooltip.tsx:136-160]()`), calculates viewport boundaries dynamically (`[src/components/ui/Tooltip.tsx:94-110]()`), and respects reduced-motion preferences (`[src/components/ui/Tooltip.tsx:111-118]()`).

Sources: [src/components/ui/Tooltip.tsx:33-164]()

### Button Primitives
The `Button` component (`[src/components/ui/Button.tsx:16-63]()`) provides styled buttons across multiple variants (`primary`, `secondary`, `outline`, `warning`, `danger`, `ghost`, etc.) and sizes (`sm`, `md`, `lg`) with built-in disabled and transition states (`[src/components/ui/Button.tsx:23-53]()`).

Sources: [src/components/ui/Button.tsx:16-63]()

## Settings Sections

### Advanced Settings Section
The `AdvancedSettings` component (`[src/components/settings/advanced/AdvancedSettings.tsx:30-85]()`) aggregates advanced configurations into categorized groups using `SettingsGroup`:
- **App Group**: Controls application startup, autostart, tray visibility, overlay behavior, model unload timeouts, and experimental toggles (`[src/components/settings/advanced/AdvancedSettings.tsx:37-44]()`).
- **Output Group**: Manages paste methods, typing tools, clipboard handling, and auto-submit (`[src/components/settings/advanced/AdvancedSettings.tsx:46-51]()`).
- **Transcription Group**: Configures VAD, chunking, filler word removal, custom words, and trailing spaces (`[src/components/settings/advanced/AdvancedSettings.tsx:53-59]()`).
- **History Group**: Manages history limits and recording retention periods (`[src/components/settings/advanced/AdvancedSettings.tsx:61-67]()`).
- **Experimental Group**: Dynamically unlocked when `experimental_enabled` is active, exposing post-processing toggles, keyboard implementations, acceleration selectors, and AirPods mode (`[src/components/settings/advanced/AdvancedSettings.tsx:69-82]()`).

Sources: [src/components/settings/advanced/AdvancedSettings.tsx:30-85]()

### Specific Setting Components
- **StartHidden**: Configures whether the application starts minimized or hidden to tray (`[src/components/settings/StartHidden.tsx:11-31]()`), updating the `start_hidden` setting (`[src/components/settings/StartHidden.tsx:21]()`).
- **TranslateToEnglish**: Toggles speech translation directly to English (`[src/components/settings/TranslateToEnglish.tsx:11-30]()`), updating the `translate_to_english` configuration key (`[src/components/settings/TranslateToEnglish.tsx:21]()`).

Sources: [src/components/settings/StartHidden.tsx:11-31](), [src/components/settings/TranslateToEnglish.tsx:11-30]()

## Data Flow and Rendering Pipeline

The UI components interact with persistent states via settings hooks, rendering structured rows wrapped by `SettingContainer` elements.

**Title: Settings Rendering and Interaction Flow**
```mermaid
graph TB
    subgraph "Rendering_Flow [src/components/settings/]"
        AS["AdvancedSettings<br/>[src/components/settings/advanced/AdvancedSettings.tsx:30-85]()"]
        TS["ToggleSwitch<br/>[src/components/ui/ToggleSwitch.tsx:17-50]()"]
        SC["SettingContainer<br/>[src/components/ui/SettingContainer.tsx:17-113]()"]
    end

    subgraph "Interaction_Primitives [src/components/ui/]"
        TT["Tooltip<br/>[src/components/ui/Tooltip.tsx:33-164]()"]
        BTN["Button<br/>[src/components/ui/Button.tsx:16-63]()"]
    end

    AS --> TS
    TS --> SC
    SC --> TT
    AS --> BTN
```

Sources: [src/components/settings/advanced/AdvancedSettings.tsx:30-85](), [src/components/ui/SettingContainer.tsx:17-113](), [src/components/ui/ToggleSwitch.tsx:17-50](), [src/components/ui/Tooltip.tsx:33-164](), [src/components/ui/Button.tsx:16-63]()

---

# Page: Onboarding Flow

# Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/model-selector/DownloadProgressDisplay.tsx](src/components/model-selector/DownloadProgressDisplay.tsx)
- [src/components/model-selector/ModelDropdown.tsx](src/components/model-selector/ModelDropdown.tsx)
- [src/components/model-selector/ModelSelector.tsx](src/components/model-selector/ModelSelector.tsx)
- [src/components/model-selector/ModelStatusButton.tsx](src/components/model-selector/ModelStatusButton.tsx)
- [src/components/model-selector/index.ts](src/components/model-selector/index.ts)
- [src/components/onboarding/ModelMigration.tsx](src/components/onboarding/ModelMigration.tsx)
- [src/components/settings/models/RetiredModelsNotice.tsx](src/components/settings/models/RetiredModelsNotice.tsx)
- [src/components/shared/GradeChip.tsx](src/components/shared/GradeChip.tsx)
- [src/components/shared/ProgressBar.tsx](src/components/shared/ProgressBar.tsx)
- [src/components/shared/index.ts](src/components/shared/index.ts)

</details>



## Purpose and Scope

This document describes the user onboarding process that runs when Handy is first launched or when required permissions are missing. The onboarding flow determines whether a user is new or returning, requests necessary system permissions (on macOS and Windows), guides users through model selection, handles retired/migrated models, and ensures all prerequisites are met before the main application interface becomes available.

Sources: [src/components/onboarding/ModelMigration.tsx:41-45]()

## Onboarding Architecture

The onboarding system uses a state machine approach with steps including `accessibility`, `model`, `migration`, and `done`. The flow branches based on whether the user has previously completed onboarding, whether required system permissions are granted, and if any retired models require migration.

### Onboarding Step Decision Tree

```mermaid
graph TB
    AppMount["AppMount src/App.tsx"]
    CheckStatus["checkOnboardingStatus src/App.tsx"]
    HasOnboarded{"settings.onboarding_completed?"}
    Platform{"Platform?"}
    CheckPermsMac["CheckMacPermissions src/App.tsx"]
    CheckPermsWin["CheckWinPermissions AccessibilityOnboarding.tsx"]
    PermsGranted{"All Permissions Granted?"}

    SetReturning["Set isReturningUser = true"]
    SetNew["Set isReturningUser = false"]

    ShowAccessibility["Render AccessibilityOnboarding.tsx"]
    ShowModel["Render Onboarding.tsx"]
    ShowMain["Render Main App onboardingStep = 'done'"]

    AppMount --> CheckStatus
    CheckStatus --> HasOnboarded

    HasOnboarded -->|"true"| SetReturning
    HasOnboarded -->|"false"| SetNew

    SetReturning --> Platform
    SetNew --> ShowAccessibility

    Platform -->|"macos"| CheckPermsMac
    Platform -->|"windows"| CheckPermsWin
    Platform -->|"linux/other"| ShowMain

    CheckPermsMac --> PermsGranted
    CheckPermsWin --> PermsGranted
    PermsGranted -->|"Yes"| ShowMain
    PermsGranted -->|"No"| ShowAccessibility

    ShowAccessibility -->|"onComplete"| ReturnCheck{"isReturningUser?"}
    ReturnCheck -->|"Yes"| ShowMain
    ReturnCheck -->|"No"| ShowModel

    ShowModel -->|"onModelSelected"| ShowMain
```

Sources: [src/components/onboarding/ModelMigration.tsx:41-91]()

## State Management

The onboarding flow maintains state to track the current phase and user history across React components and Zustand stores.

| State Variable | Type | Purpose |
|---|---|---|
| `onboardingStep` | `OnboardingStep \| null` | Current step: `null` (checking), `"accessibility"`, `"model"`, `"migration"`, or `"done"`. |
| `isReturningUser` | `boolean` | Whether user has completed onboarding previously; determines if model selection is skipped. |

### Onboarding State Machine

```mermaid
stateDiagram-v2
    [*] --> null: AppMount
    null --> accessibility: NewUserOrMissingPermissions
    null --> done: ReturningUserWithPermissions

    accessibility --> model: NewUserComplete
    accessibility --> done: ReturningUserComplete

    model --> migration: RetiredModelDetected
    model --> done: ModelSelectedAndReady

    migration --> done: MigrationCompleted

    done --> [*]: MainAppRendered
```

Sources: [src/components/onboarding/ModelMigration.tsx:37-67]()

## User Type Detection

The `checkOnboardingStatus` function executes on component mount and determines the appropriate onboarding path by inspecting the `onboarding_completed` flag in application settings fetched via Tauri commands.

### Detection Logic

```mermaid
graph LR
    Start["checkOnboardingStatus src/App.tsx"]
    CallCommand["commands.getAppSettings()"]
    ParseResult["settings.onboarding_completed === true"]

    IsReturning["isReturningUser = true"]
    IsNew["isReturningUser = false"]

    Start --> CallCommand
    CallCommand --> ParseResult
    ParseResult -->|"true"| IsReturning
    ParseResult -->|"false"| IsNew
```

Sources: [src/components/onboarding/ModelMigration.tsx:71-91]()

## Permission Handling

Handy requires specific system permissions to function. On macOS, both Microphone and Accessibility (for input simulation) are required. On Windows, Microphone access is verified.

### Permission Requirements by Platform

| Platform | Permission | Purpose | Implementation Code Entity |
|---|---|---|---|
| **macOS** | Accessibility | Keyboard simulation | `tauri-plugin-macos-permissions-api` |
| **macOS** | Microphone | Audio capture | `tauri-plugin-macos-permissions-api` |
| **Windows**| Microphone | Audio capture | `commands.getWindowsMicrophonePermissionStatus()` [src/components/onboarding/AccessibilityOnboarding.tsx:66-68]() |

Sources: [src/components/onboarding/ModelMigration.tsx:41-45]()

## Model Migration Flow

When upgrading the application, users who previously utilized legacy or retired models (such as older ONNX weights) are guided through the `ModelMigration` component [src/components/onboarding/ModelMigration.tsx:41-45]().

The migration sequence queries retired models via `commands.getRetiredModels()` [src/components/onboarding/ModelMigration.tsx:75-83](), matches them with valid replacements from the current catalog [src/components/onboarding/ModelMigration.tsx:93-102](), and manages parallel downloads and verification before updating the active model selection.

```mermaid
sequenceDiagram
    participant MM as ModelMigration.tsx
    participant Cmd as commands.getRetiredModels()
    participant Store as useModelStore.ts

    MM->>Cmd: Request retired models list
    Cmd-->>MM: Array of RetiredModel
    MM->>MM: Map retired models to replacements
    MM->>Store: downloadModel(replacementId)
    Store-->>MM: model-download-complete / progress events
    MM->>MM: Verify replacement ready
    MM->>Store: selectModel(targetId)
    MM-->>MM: onComplete() callback triggered
```

Sources: [src/components/onboarding/ModelMigration.tsx:71-185]()

## Onboarding Step Components

### AccessibilityOnboarding Component
Guides the user through permission request flows using polling intervals to detect external changes in system settings. It refreshes audio input and output devices upon completion [src/components/onboarding/ModelMigration.tsx:41-45]().

### Onboarding Component (Model Selection)
Rendered when transitioning to the model selection phase. It lists available models, filtering out legacy weights and highlighting recommendations.

| Component | Role |
|---|---|
| `Onboarding` | Container component managing model discovery and user selection workflow [src/components/model-selector/ModelSelector.tsx:31-40](). |
| `ModelMigration` | Handles migration of retired ONNX models to modern replacements [src/components/onboarding/ModelMigration.tsx:41-45](). |
| `RetiredModelsNotice` | Provides one-click cleanup for unused retired models in settings [src/components/settings/models/RetiredModelsNotice.tsx:16-18]() |

Sources: [src/components/onboarding/ModelMigration.tsx:41-45](), [src/components/settings/models/RetiredModelsNotice.tsx:16-18]()

## Key Design Decisions

### 1. Curated Model Selection & Migration
The onboarding and migration UI highlights top recommendations and maps retired models cleanly to current catalog equivalents without losing user context [src/components/onboarding/ModelMigration.tsx:93-102]().

### 2. Deferred Initialization
Input simulation (`Enigo`) and global shortcuts are initialized only after accessibility permissions are confirmed, preventing premature system prompts [src/components/onboarding/ModelMigration.tsx:41-45]().

### 3. Visual Feedback and Progress Tracking
The `ProgressBar` and `DownloadProgressDisplay` components provide real-time download speed (`MB/s`) and percentage tracking during onboarding downloads [src/components/shared/ProgressBar.tsx:10-22](), [src/components/model-selector/DownloadProgressDisplay.tsx:6-14]().

Sources: [src/components/shared/ProgressBar.tsx:10-22](), [src/components/model-selector/DownloadProgressDisplay.tsx:6-14](), [src/components/onboarding/ModelMigration.tsx:41-45]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src/App.css](src/App.css)
- [src/bindings.ts](src/bindings.ts)
- [src/components/icons/HandyTextLogo.tsx](src/components/icons/HandyTextLogo.tsx)
- [src/components/settings/debug/DebugSettings.tsx](src/components/settings/debug/DebugSettings.tsx)
- [src/components/settings/index.ts](src/components/settings/index.ts)
- [src/components/settings/models/ModelsSettings.tsx](src/components/settings/models/ModelsSettings.tsx)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/main.tsx](src/main.tsx)
- [src/stores/modelStore.ts](src/stores/modelStore.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)
- [src/styles/theme.css](src/styles/theme.css)

</details>



This page documents the React frontend's state management system, which uses Zustand to maintain application state and synchronize with the Rust backend. The architecture primarily centers on `useSettingsStore` for configuration and `useModelStore` for managing Whisper model lifecycles.

## Overview

Handy's frontend state management is built on Zustand, a lightweight React state management library. The architecture implements optimistic updates with rollback on error, specialized updaters for different setting types, and automatic synchronization with the Rust backend through Tauri commands. The stores use the `subscribeWithSelector` middleware to enable fine-grained subscriptions to state changes.

Sources: [src/stores/settingsStore.ts:1-3](), [src/stores/modelStore.ts:1-4]()

---

## Store Architecture

### SettingsStore Interface
The `SettingsStore` manages user configuration, audio device lists, and post-processing options. It handles the synchronization of the `AppSettings` object between the frontend and the persistent storage managed by the backend.

```typescript
interface SettingsStore {
  settings: Settings | null;
  defaultSettings: Settings | null;
  isLoading: boolean;
  isUpdating: Record<string, boolean>;
  audioDevices: AudioDevice[];
  outputDevices: AudioDevice[];
  customSounds: { start: boolean; stop: boolean };
  postProcessModelOptions: Record<string, string[]>;
  // ... Actions
}
```

Sources: [src/stores/settingsStore.ts:17-77]()

### ModelsStore Interface
The `ModelsStore` tracks the availability and download status of local transcription models, including progress tracking for downloads and extractions.

```typescript
interface ModelsStore {
  models: ModelInfo[];
  currentModel: string;
  downloadingModels: Record<string, true>;
  verifyingModels: Record<string, true>;
  downloadProgress: Record<string, DownloadProgress>;
  loading: boolean;
  // ... Actions
}
```

Sources: [src/stores/modelStore.ts:21-51]()

---

## State Synchronization Flow

### Diagram: Settings and Model Synchronization
This diagram maps frontend store entities to their corresponding backend managers and IPC command handlers, bridging natural language concepts to concrete code entities (`useSettingsStore`, `useModelStore`, `commands`, `ModelManager`).

```mermaid
graph TB
    subgraph "Frontend_React_Space"
        UI["Settings & Model UI Components"]
        S_Hook["useSettingsStore()"]
        M_Hook["useModelStore()"]
    end
    
    subgraph "Zustand_Code_Entities"
        S_State["useSettingsStore State<br/>settings: AppSettings<br/>isUpdating: Record"]
        M_State["useModelStore State<br/>downloadingModels<br/>downloadProgress"]
    end
    
    subgraph "Tauri_IPC_Layer"
        Commands["src/bindings.ts: commands<br/>updateMicrophoneMode()<br/>downloadModel()<br/>changeBinding()"]
        Events["tauri::Emitter Events<br/>'model-download-progress'<br/>'model-download-failed'"]
    end
    
    subgraph "Rust_Backend_Managers"
        SettingsLogic["src-tauri/src/settings.rs<br/>get_settings()<br/>write_settings()"]
        ModelManager["src-tauri/src/managers/model.rs<br/>ModelManager"]
    end
    
    UI --> S_Hook
    UI --> M_Hook
    S_Hook --> S_State
    M_Hook --> M_State
    
    S_State -->|"invoke"| Commands
    M_State -->|"invoke"| Commands
    
    Commands -->|"IPC Call"| SettingsLogic
    Commands -->|"IPC Call"| ModelManager
    
    ModelManager -->|"emit()"| Events
    Events -->|"listen()"| M_State
```

Sources: [src/stores/settingsStore.ts:33-77](), [src/stores/modelStore.ts:21-51](), [src/bindings.ts:7-177](), [src-tauri/src/settings.rs:1-8](), [src-tauri/src/lib.rs:43-56]()

---

## Optimistic Update Pattern

The `useSettingsStore` implements optimistic updates for immediate UI responsiveness. When a user toggles a setting, the store immediately updates the local state and then attempts to synchronize with the backend.

### Diagram: Optimistic Update Sequence
This sequence shows the interaction between the `updateSetting` action and the backend `commands`, utilizing code entities to trace the execution path.

```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant Store as "useSettingsStore"
    participant State as "Zustand State"
    participant Backend as "Rust Backend (Tauri)"
    
    UI->>Store: updateSetting('audio_feedback', true)
    Store->>State: setUpdating('audio_feedback', true)
    
    Note over Store, State: Optimistic Update
    Store->>State: settings.audio_feedback = true
    
    Store->>Backend: commands.changeAudioFeedbackSetting(true)
    
    alt Success
        Backend-->>Store: Ok(null)
        Store->>State: setUpdating('audio_feedback', false)
    else Error
        Backend-->>Store: Err(error_string)
        Note over Store, State: Rollback on Failure
        Store->>State: settings.audio_feedback = originalValue
        Store->>State: setUpdating('audio_feedback', false)
    end
```

Sources: [src/stores/settingsStore.ts:33-36](), [src/bindings.ts:40-47]()

---

## Specialized Setting Updaters

The `settingUpdaters` object in `src/stores/settingsStore.ts` maps specific setting keys to their corresponding backend commands. This allows the generic `updateSetting` function to handle diverse backend logic without massive switch statements.

| Setting Key | Backend Command Mapping (from `bindings.ts`) | Purpose |
| :--- | :--- | :--- |
| `always_on_microphone` | `commands.updateMicrophoneMode` | Toggles VAD-based always-on recording |
| `audio_feedback` | `commands.changeAudioFeedbackSetting` | Enables/disables sound effects |
| `shortcut_activation` | `commands.changeShortcutActivationSetting` | Changes how the transcribe shortcut behaves (Toggle, PushToTalk, HoldOrToggle) |
| `paste_method` | `commands.changePasteMethodSetting` | Changes how text is inserted (Direct vs Clipboard) |
| `log_level` | `commands.setLogLevel` | Updates backend logging verbosity |

Sources: [src/stores/settingsStore.ts:88-169](), [src/bindings.ts:24-177]()

---

## Binding and Shortcut Management

Shortcut bindings are handled with specialized logic in `updateBinding`. Because shortcuts require registration with the OS (via `tauri-plugin-global-shortcut` or `handy-keys`), the store must validate that the backend successfully registered the new key combination.

The backend implementation in `src-tauri/src/shortcut/mod.rs` handles the validation and registration via `change_binding`.

### Diagram: Shortcut Binding Architecture
This diagram illustrates the flow from `GlobalShortcutInput` through `settingsStore` to backend shortcut registration functions.

```mermaid
graph LR
    Input["GlobalShortcutInput Component"]
    Store["settingsStore: updateBinding()"]
    Command["bindings.ts: changeBinding()"]
    Backend["shortcut/mod.rs: change_binding()"]
    Registry["OS Global Shortcut Registry"]
    
    Input --> Store
    Store -->|"Optimistic State"| Store
    Store --> Command
    Command --> Backend
    Backend --> Registry
    Registry -->|"Success/Fail"| Backend
    Backend -->|"BindingResponse"| Store
    Store -->|"Rollback if success=false"| Store
```

Sources: [src/stores/settingsStore.ts:41-42](), [src-tauri/src/shortcut/mod.rs:167-175](), [src/bindings.ts:8-23]()

---

## Model Lifecycle Management

The `useModelStore` manages complex asynchronous operations including model downloading, hashing, and extraction.

### Download and Progress Tracking
The store listens for backend events to update download progress in real-time.

1. **`downloadModel(modelId)`**: Initiates the download via `commands.downloadModel`. [src/stores/modelStore.ts:155-194]()
2. **Event Listeners**: The initialization logic sets up listeners for progress events. [src/stores/modelStore.ts:4-5]()
3. **Progress Calculation**: The frontend calculates speed and ETA based on bytes received over time from the event payload. [src/stores/modelStore.ts:11-18]()

Sources: [src/stores/modelStore.ts:11-51](), [src/stores/modelStore.ts:155-194]()

---

## Initialization and Device Loading

The `initialize()` action orchestrates the startup sequence but purposefully handles audio device enumeration carefully to avoid premature permission prompts.

### Startup Sequence
1. **Fetch Defaults**: `commands.getDefaultSettings()` is called to get platform-specific defaults. [src/stores/settingsStore.ts:79-81]()
2. **Fetch User Settings**: Retrieves persisted configuration from storage. [src/stores/settingsStore.ts:1-3]()
3. **Check Custom Sounds**: Verifies if user-provided audio files exist for feedback. [src/stores/settingsStore.ts:45-46]()

Note on Audio Permissions: `refreshAudioDevices()` is typically called after the main window is shown or during onboarding. Enumerating devices on macOS triggers a microphone permission prompt, so this is avoided in the background initialization. [src/stores/settingsStore.ts:39-40]()

Sources: [src/stores/settingsStore.ts:30-46]()

---

## Post-Processing State

The store supports multiple AI providers (OpenAI, Apple Intelligence, Custom). It manages provider-specific settings and caches available models.

- **`setPostProcessProvider`**: Updates the active provider via `commands.setPostProcessProvider`. [src/stores/settingsStore.ts:47-47]()
- **`fetchPostProcessModels`**: Queries the backend for models available for a specific provider and caches them in `postProcessModelOptions`. [src/stores/settingsStore.ts:66-66]()
- **API Key Management**: Updating an API key via store methods automatically triggers a refresh of the model list. [src/stores/settingsStore.ts:61-64]()

Sources: [src/stores/settingsStore.ts:47-68]()

---

# Page: System Tray Integration

# System Tray Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/resources/tray_idle.png](src-tauri/resources/tray_idle.png)
- [src-tauri/resources/tray_recording.png](src-tauri/resources/tray_recording.png)
- [src-tauri/resources/tray_transcribing.png](src-tauri/resources/tray_transcribing.png)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/tray_i18n.rs](src-tauri/src/tray_i18n.rs)

</details>



This document describes the system tray icon and menu implementation in Handy. The tray provides quick access to common speech-to-text actions, displays model status, handles secure input warnings, and manages application visibility across macOS, Windows, and Linux.

## Purpose and Architecture Overview

The system tray integration consists of a native OS tray icon with a dynamic context menu that adapts to application states (`Idle`, `Recording`, `Transcribing`) and system themes. To mitigate the macOS tray disappearance bug (`tauri-apps/tauri#12060`, Handy `#1948`), Handy uses a *desired state* snapshot pattern (`TrayDesired`) [src-tauri/src/tray.rs:3-21](). Callers update intent via functions like `set_tray_state`, `refresh_tray_icon`, and `update_tray_menu`, which coalesce rapid bursts of state changes and schedule a single applier on the main thread [src-tauri/src/tray.rs:3-9]().

### Code Entity Mapping

The following diagram bridges the functional system concepts to the specific Rust entities in the codebase.

Title: "Tray System Code Entity Mapping"
```mermaid
graph TB
    subgraph "Tray Implementation [tray.rs]"
        TrayIconStateEnum["TrayIconState<br/>[src-tauri/src/tray.rs:40-44]"]
        TrayStateStruct["TrayState<br/>[src-tauri/src/tray.rs:124-124]"]
        TrayInnerStruct["TrayInner<br/>[src-tauri/src/tray.rs:100-121]"]
        ThemeDetect["get_current_theme<br/>[src-tauri/src/tray.rs:162-163]"]
    end
    
    subgraph "Internationalization [tray_i18n.rs]"
        GetTrayTranslationsFn["get_tray_translations<br/>[src-tauri/src/tray_i18n.rs:27-27]"]
    end
    
    subgraph "Resource Assets"
        IdleIcon["tray_idle.png<br/>[src-tauri/resources/tray_idle.png:1-12]"]
        RecordingIcon["tray_recording.png<br/>[src-tauri/resources/tray_recording.png:1-12]"]
        TranscribingIcon["tray_transcribing.png<br/>[src-tauri/resources/tray_transcribing.png:1-3]"]
    end

    TrayStateStruct --> TrayInnerStruct
    TrayInnerStruct --> TrayIconStateEnum
    ThemeDetect --> IdleIcon
    ThemeDetect --> RecordingIcon
    ThemeDetect --> TranscribingIcon
    GetTrayTranslationsFn --> TrayInnerStruct
```
Sources: [src-tauri/src/tray.rs:40-163](), [src-tauri/src/tray_i18n.rs:27-49](), [src-tauri/resources/tray_idle.png:1-12](), [src-tauri/resources/tray_recording.png:1-12](), [src-tauri/resources/tray_transcribing.png:1-3]()

## Initialization and Icon States

The tray owns a `TrayState` container managed by Tauri, wrapping a `Mutex<TrayInner>` structure that keeps track of the active icon state, desired snapshots, applied states, and cached icon images [src-tauri/src/tray.rs:100-124]().

### Icon States and Themes
The `TrayIconState` enum defines three primary modes [src-tauri/src/tray.rs:40-44]():
- `TrayIconState::Idle`: Ready for recording; shows standard icon resources.
- `TrayIconState::Recording`: Active microphone capture; displays recording state indicators.
- `TrayIconState::Transcribing`: Background inference processing; swaps out model selection menus for action cancellation controls.

Theme resolution via `get_current_theme` ensures that the tray icon matches the host environment [src-tauri/src/tray.rs:162-163](). On Linux, it defaults to `AppTheme::Colored` [src-tauri/src/tray.rs:163-165](). On Windows, it queries the taskbar theme to prevent visibility issues against custom taskbar configurations [src-tauri/src/tray.rs:172-175]().

Sources: [src-tauri/src/tray.rs:40-175](), [src-tauri/src/tray_i18n.rs:1-77]()

## Dynamic Menu System and Data Flow

The menu is rebuilt selectively based on `MenuInputs` snapshots, which track properties like busy status, model locks, secure input status, active notices, loaded models, and locales [src-tauri/src/tray.rs:57-75]().

### Menu Inputs Data Flow

Title: "Tray Menu Data Flow and State Synchronization"
```mermaid
graph LR
    MenuInputsStruct["MenuInputs<br/>[src-tauri/src/tray.rs:57-75]"] -->|Compared Against| AppliedMenu["applied_menu<br/>[src-tauri/src/tray.rs:111]"]
    TrayInnerStruct["TrayInner<br/>[src-tauri/src/tray.rs:100-121]"] -->|Coalesces Requests| MainThreadApplier["Main Thread Applier"]
    MainThreadApplier -->|Touches Native Tray Only If Changed| NativeTray["Native OS Tray"]
    GetTranslations["get_tray_translations<br/>[src-tauri/src/tray_i18n.rs:27]"] -->|Localized Strings| MenuInputsStruct
```
Sources: [src-tauri/src/tray.rs:57-121](), [src-tauri/src/tray_i18n.rs:27-49]()

### Secure Input Warnings and Quick Actions
- **Secure Input Warnings**: On macOS, if secure input blocks keyboard shortcuts, a warning notice or menu item is integrated into the tray menu inputs [src-tauri/src/tray.rs:63-64]().
- **Model Management**: Downloaded models and loaded states are reflected directly in the tray menu submenu, enabling quick switches or unloads unless locked by a background transcription task [src-tauri/src/tray.rs:59-70]().

Sources: [src-tauri/src/tray.rs:40-124]()

## Internationalization (i18n)

Tray menu internationalization is driven by `src-tauri/src/tray_i18n.rs` [src-tauri/src/tray_i18n.rs:1-4](). 

1. **Compile-Time Generation**: `build.rs` auto-generates the `TrayStrings` struct and `TRANSLATIONS` static map from frontend locale translation files (`src/i18n/locales/*/translation.json`) [src-tauri/src/tray_i18n.rs:3-22]().
2. **Runtime Resolution**: The `get_tray_translations` function resolves strings with a robust fallback order: exact locale match -> Chinese script/region fallback -> language code -> English default [src-tauri/src/tray_i18n.rs:24-49]().

Sources: [src-tauri/src/tray_i18n.rs:1-77]()

## Visibility Control

Visibility controls dictate whether the tray icon is shown or hidden according to user preferences, CLI flags (`--no-tray`), and platform window behaviors. When the tray is hidden or disabled, application window close events trigger an explicit exit to prevent orphaned background processes.

Sources: [src-tauri/src/tray.rs:1-174](), [src-tauri/src/tray_i18n.rs:1-77]()

---

# Page: History, Updates and What's New

# History, Updates and What's New

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ErrorBoundary.tsx](src/components/ErrorBoundary.tsx)
- [src/components/settings/UpdateChecksToggle.tsx](src/components/settings/UpdateChecksToggle.tsx)
- [src/components/settings/history/HistorySettings.tsx](src/components/settings/history/HistorySettings.tsx)
- [src/components/settings/history/transcribeFiles.ts](src/components/settings/history/transcribeFiles.ts)
- [src/components/ui/AudioPlayer.tsx](src/components/ui/AudioPlayer.tsx)
- [src/components/update-checker/UpdateChecker.tsx](src/components/update-checker/UpdateChecker.tsx)
- [src/components/whats-new/MarkdownContent.tsx](src/components/whats-new/MarkdownContent.tsx)
- [src/content/release-notes/README.md](src/content/release-notes/README.md)
- [src/lib/compat.ts](src/lib/compat.ts)

</details>



This page documents the history settings user interface with integrated audio playback, the application's update checking architecture, and the release notes / "What's New" presentation subsystem.

---

## 1. History Settings UI and Audio Playback

The history settings interface allows users to view, manage, and play back their recorded and transcribed audio entries. It leverages paginated loading via infinite scroll, real-time Tauri event synchronization, file dropping/picking handlers, and an encapsulated audio player component.

### Implementation and Data Flow

- **Pagination & Infinite Scroll**: The `HistorySettings` component fetches history entries in pages of 30 using `commands.getHistoryEntries()` [src/components/settings/history/HistorySettings.tsx:65-155](). Infinite scrolling is driven by an `IntersectionObserver` attached to a sentinel element at the bottom of the list [src/components/settings/history/HistorySettings.tsx:181-203]().
- **Real-Time Synchronization**: The frontend listens to backend mutations via `events.historyUpdatePayload.listen()`, dynamically prepending new entries or updating modified ones [src/components/settings/history/HistorySettings.tsx:206-226]().
- **Audio Playback**: Each entry features an `AudioPlayer` instance [src/components/ui/AudioPlayer.tsx:58-71]() wrapped inside an `AudioPlayerGroup` provider [src/components/ui/AudioPlayer.tsx:34-56](). The group ensures mutual exclusivity—playing one audio element automatically pauses any other active player [src/components/ui/AudioPlayer.tsx:38-46]().
- **File Ingestion**: Users can drop files or pick external media files via `transcribeFiles()` which queues them into `useFileReadsStore` while awaiting backend processing [src/components/settings/history/transcribeFiles.ts:32-71]().

```mermaid
graph TD
    subgraph Frontend["Frontend Components"]
        HS["HistorySettings.tsx"] -->|Fetch paginated data| CmdGet["commands.getHistoryEntries()"]
        HS -->|Listen to events| EventListen["events.historyUpdatePayload.listen()"]
        HS -->|Render audio| AP["AudioPlayer.tsx"]
        AP -->|Group context| APGroup["AudioPlayerGroup"]
        FileTrans["transcribeFiles.ts"] -->|Queue read state| FileStore["useFileReadsStore"]
    end

    subgraph Backend["Rust Backend Commands"]
        CmdGet --> HistoryMgr["HistoryManager"]
        HistoryMgr --> DB[(SQLite Database)]
    end

    style HS fill:none,stroke:#333,stroke-width:2px
    style AP fill:none,stroke:#333,stroke-width:2px
    style HistoryMgr fill:none,stroke:#333,stroke-width:2px
    style DB fill:none,stroke:#333,stroke-width:2px
```
Title: History and Audio Playback Architecture
Sources:
- [src/components/settings/history/HistorySettings.tsx:1-230]()
- [src/components/ui/AudioPlayer.tsx:1-219]()
- [src/components/settings/history/transcribeFiles.ts:1-88]()

---

## 2. Update Checker and Settings Integration

The application update mechanism relies on Tauri's official updater plugin coupled with React state management to provide automatic checks, progress tracking, and portable build accommodations.

### Core Mechanisms

- **Automatic vs. Manual Checks**: The `UpdateChecker` component evaluates `update_checks_enabled` from the settings hook alongside `updateChecksLocked` flags (controlled by system environment variables like `HANDY_DISABLE_UPDATER`) [src/components/update-checker/UpdateChecker.tsx:34-44]().
- **Portable Installation Support**: Portable builds cannot perform in-place updates. When `commands.isPortable()` returns true, the updater redirects the user to manual release manifests matching their platform and architecture [src/components/update-checker/UpdateChecker.tsx:91-128]().
- **Progress Tracking**: Download and installation events update local progress states (`downloadProgress`), rendering a `ProgressBar` before initiating a `relaunch()` [src/components/update-checker/UpdateChecker.tsx:143-162]().
- **Settings Toggle**: Users can toggle update checks on or off directly via the `UpdateChecksToggle` component [src/components/settings/UpdateChecksToggle.tsx:11-36]().

```mermaid
graph TD
    subgraph UI["Update Interface Layer"]
        UC["UpdateChecker.tsx"] -->|Check setting state| SettingsHook["useSettings()"]
        UC -->|Execute check| TauriCheck["check() (Plugin Updater)"]
        UC -->|Verify portable mode| IsPortable["commands.isPortable()"]
        UC -->|Download and install| InstallUpdate["update.downloadAndInstall()"]
        InstallUpdate --> Relaunch["relaunch()"]
    end

    subgraph Toggles["Settings and Toggles"]
        ToggleUI["UpdateChecksToggle.tsx"] -->|Update setting| SettingsHook
    end

    style UC fill:none,stroke:#333,stroke-width:2px
    style TauriCheck fill:none,stroke:#333,stroke-width:2px
    style InstallUpdate fill:none,stroke:#333,stroke-width:2px
```
Title: Update Checker Execution Flow
Sources:
- [src/components/update-checker/UpdateChecker.tsx:1-202]()
- [src/components/settings/UpdateChecksToggle.tsx:1-36]()

---

## 3. Release Notes and "What's New" Presentation

Release notes and "What's New" dialogs present version-specific feature announcements using a secure Markdown parsing pipeline.

### Markdown Rendering and Safety

- **Safe Content Isolation**: The `MarkdownContent` component wraps `react-markdown` with strict element allowlists (omitting raw HTML, scripts, or unsafe tags) [src/components/whats-new/MarkdownContent.tsx:9-26]().
- **URL Sanitization**: The `isSafeUrl` utility verifies that hyperlinks adhere to safe protocols (`http:`, `https:`, `mailto:`) before passing them to `@tauri-apps/plugin-opener` [src/components/whats-new/MarkdownContent.tsx:28-45]().
- **Local Asset Restrictions**: Images are restricted to absolute paths within `/release-notes/` to prevent path traversal vulnerabilities [src/components/whats-new/MarkdownContent.tsx:47-52]().
- **Compatibility Shims**: Because `react-markdown` depends on modern JavaScript APIs like `Object.hasOwn`, compatibility shims are installed during frontend initialization for older webview targets (e.g., Safari < 15.4) [src/lib/compat.ts:1-16]().
- **Release Note Conventions**: Markdown files are maintained per version under `src/content/release-notes/`, where update dialogs compare bundled notes against the persisted `whats_new_last_seen_version` [src/content/release-notes/README.md:1-23]().

```mermaid
graph TD
    subgraph MarkdownPipeline["Release Notes Pipeline"]
        RNFiles["src/content/release-notes/*.md"] --> MDComp["MarkdownContent.tsx"]
        MDComp --> SafeURL["isSafeUrl() check"]
        MDComp --> SafeImg["isSafeImageSrc() check"]
        SafeURL --> Opener["@tauri-apps/plugin-opener"]
    end

    subgraph Compatibility["App Initialization"]
        Compat["compat.ts"] -->|Install Object.hasOwn shim| MDComp
    end

    style MDComp fill:none,stroke:#333,stroke-width:2px
    style RNFiles fill:none,stroke:#333,stroke-width:2px
```
Title: Release Notes Markdown Rendering Pipeline
Sources:
- [src/components/whats-new/MarkdownContent.tsx:1-159]()
- [src/content/release-notes/README.md:1-23]()
- [src/lib/compat.ts:1-16]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING_TRANSLATIONS.md](CONTRIBUTING_TRANSLATIONS.md)
- [src/components/settings/AppLanguageSelector.tsx](src/components/settings/AppLanguageSelector.tsx)
- [src/i18n/index.ts](src/i18n/index.ts)
- [src/i18n/languages.ts](src/i18n/languages.ts)

</details>



This document describes Handy's internationalization (i18n) system, which provides multilingual support for the user interface. The system is built on `i18next` and currently supports 20+ languages with a hierarchical translation structure.

For information about application settings and user preferences (including language selection), see [Application Settings](). For details on the Settings UI component that displays language options, see [Settings Interface]().

## Overview

The i18n system enables Handy to present its user interface in multiple languages while maintaining a single codebase. All user-facing strings are externalized into structured JSON files, with runtime enforcement to prevent hardcoded text. The system supports dynamic content through variable interpolation and includes validation tooling to ensure translation completeness.

**Supported Languages:**
Handy supports 20+ locales including English (en), Simplified Chinese (zh), Traditional Chinese (zh-TW), Spanish (es), French (fr), German (de), Japanese (ja), Korean (ko), Vietnamese (vi), Polish (pl), Italian (it), Russian (ru), Ukrainian (uk), Portuguese (pt), Czech (cs), Turkish (tr), Arabic (ar), Hebrew (he), Swedish (sv), Bulgarian (bg), Dutch (nl), Nepali (ne), Hindi (hi), Danish (da), Catalan (ca), and Indonesian (id) [src/i18n/languages.ts:19-49]().

For details on the structure of translation files and the full list of supported locales, see [Translation File Structure](#7.1).
For information on how to contribute new translations or validate existing ones, see [Adding and Validating Translations](#7.2).

Sources: [src/i18n/languages.ts:10-49](), [src/i18n/locales/ca/translation.json:1-180](), [src/i18n/locales/id/translation.json:1-185]()

## Architecture

### File Structure

The system is organized into a central configuration file, a metadata registry, and a directory of locale-specific JSON files.

**i18n Organization**
```mermaid
graph TB
    subgraph "i18n_Directory [src/i18n/]"
        Index["index.ts<br/>Initialization & Config"]
        Languages["languages.ts<br/>LANGUAGE_METADATA"]
        
        subgraph "locales/"
            EN["en/translation.json<br/>Primary Source"]
            ZH["zh/translation.json"]
            IT["it/translation.json"]
            AR["ar/translation.json<br/>RTL Support"]
            CA["ca/translation.json"]
            ID["id/translation.json"]
            OTHERS["...18 other languages"]
        end
    end
    
    subgraph "Build_and_Validation"
        ESLint["eslint-plugin-i18next<br/>Enforcement"]
        Validator["check-translations.ts<br/>Key Consistency"]
        TrayI18nRs["tray_i18n.rs<br/>Backend Strings"]
    end
    
    subgraph "React_Entity_Space"
        Components["React Components<br/>useTranslation()"]
        I18nextEngine["i18next Engine<br/>i18n/index.ts"]
    end
    
    Index --> I18nextEngine
    Languages --> Index
    EN --> I18nextEngine
    ZH --> I18nextEngine
    IT --> I18nextEngine
    AR --> I18nextEngine
    CA --> I18nextEngine
    ID --> I18nextEngine
    
    I18nextEngine --> Components
    ESLint -.enforces.-> Components
    EN --> TrayI18nRs
```

Sources: [src/i18n/languages.ts:1-49](), [src/i18n/index.ts:1-10](), [src-tauri/src/tray_i18n.rs:1-13]()

### Natural Language to Code Entity Mapping

The following diagram bridges user-facing language concepts to the internal code entities that manage them.

**Language Mapping Logic**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserLang["User Preferred Language"]
        TransString["Translated UI Text"]
        RTL["Right-to-Left Layout"]
        SystemLocale["System Locale"]
    end

    subgraph "Code_Entity_Space"
        Meta["LANGUAGE_METADATA<br/>(src/i18n/languages.ts)"]
        TFunc["t() function<br/>(react-i18next)"]
        JSON["translation.json<br/>(src/i18n/locales/*)"]
        AppLanguageSetting["app_language<br/>(Settings)"]
        GetSupportedLanguage["getSupportedLanguage()<br/>(src/i18n/index.ts)"]
        I18nChangeLanguage["i18n.changeLanguage()<br/>(src/i18n/index.ts)"]
        TauriLocalePlugin["@tauri-apps/plugin-os::locale()<br/>(src/i18n/index.ts)"]
        TrayI18nGetTranslations["get_tray_translations()<br/>(src-tauri/src/tray_i18n.rs)"]
    end

    UserLang -->|Selected via| AppLanguageSetting
    AppLanguageSetting -->|Determines| GetSupportedLanguage
    SystemLocale -->|Fallback for| TauriLocalePlugin
    TauriLocalePlugin -->|Provides locale to| GetSupportedLanguage
    GetSupportedLanguage -->|Sets active language via| I18nChangeLanguage
    I18nChangeLanguage -->|Updates| TFunc
    TransString -->|Stored_in| JSON
    JSON -->|Accessed_via| TFunc
    Meta -->|Direction_property| RTL
    SystemLocale -->|Used by backend for| TrayI18nGetTranslations
    TrayI18nGetTranslations -->|Provides strings for| TrayI18nRs
```

Sources: [src/i18n/languages.ts:10-18](), [src/i18n/locales/ca/translation.json:1-5](), [src/i18n/index.ts:55-86,103-118](), [src-tauri/src/tray_i18n.rs:24-54](), [src/components/settings/AppLanguageSelector.tsx:22-23]()

## Translation Key Hierarchy

The translation system organizes keys into logical sections. The `onboarding` and `settings` sections are the most complex, containing model-specific descriptions and granular configuration labels.

| Section | Purpose | Example Key |
|---------|---------|-------------|
| `tray` | System tray menu items | `tray.copyLastTranscript` [src/i18n/locales/ca/translation.json:5]() |
| `sidebar` | Main navigation labels | `sidebar.postProcessing` [src/i18n/locales/ca/translation.json:16]() |
| `onboarding` | First-run setup and model cards | `onboarding.models.turbo.description` [src/i18n/locales/ca/translation.json:44]() |
| `modelSelector` | Status and download progress | `modelSelector.extracting` [src/i18n/locales/ca/translation.json:132]() |
| `settings` | Comprehensive app configuration | `settings.modelSettings.title` [src/i18n/locales/ca/translation.json:159]() |

For a detailed breakdown of the translation file structure and namespace schema, see [Translation File Structure](#7.1).

Sources: [src/i18n/locales/ca/translation.json:1-180](), [src/i18n/locales/id/translation.json:1-185]()

## Variable Interpolation

The system supports dynamic value insertion using double curly braces `{{variable}}`.

| Key | Template String | Usage Context |
|-----|-----------------|---------------|
| `onboarding.showAllModels` | `"Tampilkan semua {{total}} model"` | Dynamic model counts [src/i18n/locales/id/translation.json:25]() |
| `modelSelector.verifying` | `"Memverifikasi {{modelName}}..."` | Checksum verification [src/i18n/locales/id/translation.json:130]() |
| `modelSelector.downloading` | `"Mengunduh {{percentage}}%"` | Progress tracking [src/i18n/locales/id/translation.json:135]() |
| `modelSelector.downloadSpeed` | `"{{speed}} MB/s"` | Network throughput display [src/i18n/locales/id/translation.json:144]() |
| `settings.modelSettings.title` | `"Pengaturan {{model}}"` | Model-specific settings title [src/i18n/locales/id/translation.json:159]() |

For more details on interpolation conventions, see [Translation File Structure](#7.1).

Sources: [src/i18n/locales/id/translation.json:25,130,135,144,159](), [CONTRIBUTING_TRANSLATIONS.md:130-141]()

## Language Configuration

### Metadata Registry
The `LANGUAGE_METADATA` object in `src/i18n/languages.ts` defines the behavior of the language system beyond simple strings.

*   **Priority**: Numeric value determining the sort order in the language dropdown [src/i18n/languages.ts:15](). Lower priority values appear higher in the list [src/i18n/index.ts:44-46]().
*   **Direction**: Supports `rtl` (Right-to-Left) for languages like Arabic (`ar`) and Hebrew (`he`) [src/i18n/languages.ts:35-36](). The `getLanguageDirection` utility function determines the text direction, and `updateDocumentDirection` applies it to the HTML document [src/i18n/index.ts:7-8,128-131]().
*   **Native Names**: Stores native scripts (e.g., "简体中文", "Русский", "हिन्दी") to ensure users can identify their language even if the app is currently in a foreign tongue [src/i18n/languages.ts:20,30,41]().

### Integration Flow

**Translation Sequence**
```mermaid
sequenceDiagram
    participant UI as "React UI Component"
    participant Settings as "App Settings"
    participant Tauri as "Tauri Backend"
    participant i18n as "i18next Engine (src/i18n/index.ts)"
    participant Meta as "LANGUAGE_METADATA (src/i18n/languages.ts)"
    participant Locales as "translation.json (src/i18n/locales/*)"
    participant TrayI18n as "tray_i18n.rs (src-tauri/src/tray_i18n.rs)"

    UI->>Settings: User selects language (AppLanguageSelector)
    Settings->>Tauri: updateSetting("app_language", langCode)
    Tauri-->>Settings: Setting updated
    Settings->>i18n: syncLanguageFromSettings()
    i18n->>Tauri: commands.getAppSettings()
    Tauri-->>i18n: app_language from settings
    alt No saved preference
        i18n->>Tauri: @tauri-apps/plugin-os::locale()
        Tauri-->>i18n: System locale
    end
    i18n->>Meta: getSupportedLanguage(langCode)
    Meta-->>i18n: Supported language code (e.g., "fr")
    i18n->>i18n: i18n.changeLanguage("fr")
    i18n->>Locales: Load "fr/translation.json"
    i18n->>UI: Update UI with French strings
    i18n->>UI: Update HTML dir/lang attributes (RTL support)

    Tauri->>TrayI18n: get_tray_translations(system_locale)
    TrayI18n->>Locales: Lookup tray strings (auto-generated from en/translation.json)
    TrayI18n-->>Tauri: Localized tray strings
    Tauri->>Tauri: Display localized tray menu
```

Sources: [src/i18n/languages.ts:10-49](), [src/i18n/index.ts:7-8,44-46,55-86,103-118,128-131](), [src/components/settings/AppLanguageSelector.tsx:22-32](), [src-tauri/src/tray_i18n.rs:24-54]()

## Validation and Enforcement

### ESLint Enforcement
The project uses `eslint-plugin-i18next` to ensure that no hardcoded strings are present in the JSX/TSX files. This forces developers to add new strings to the master translation file before they can be used in components.

### Structural Validation
The project includes validation to ensure that all language files remain synchronized. It validates that:
1.  Every key present in the English master file exists in all other files.
2.  The nesting structure is identical across all locales.
3.  Interpolation variables (e.g., `{{count}}`) are preserved in translations [src/i18n/locales/ca/translation.json:133](), [src/i18n/locales/id/translation.json:135]().

For more details on ESLint enforcement and CI validation, see [Adding and Validating Translations](#7.2).

Sources: [src/i18n/locales/ca/translation.json:133](), [src/i18n/locales/id/translation.json:135]()

## Adding a New Language

To add a new language to Handy, follow these steps [src/i18n/languages.ts:4-9]():

1.  **Create Locale Folder**: Create `src/i18n/locales/{code}/` [src/i18n/languages.ts:5]().
2.  **Add Translation File**: Create `translation.json` within that folder [src/i18n/languages.ts:5]().
3.  **Register Metadata**: Add an entry to `LANGUAGE_METADATA` in `src/i18n/languages.ts` including the `name`, `nativeName`, and `priority` [src/i18n/languages.ts:6-7,10-18]().
4.  **Handle RTL**: If the language is Right-to-Left, set `direction: "rtl"` [src/i18n/languages.ts:8]().

For a step-by-step guide on contributing translations, including file structure, variable handling, and testing, see [Adding and Validating Translations](#7.2).

Sources: [src/i18n/languages.ts:1-49](), [CONTRIBUTING_TRANSLATIONS.md:28-95]()

---

# Page: Translation File Structure

# Translation File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/i18n/locales/ar/translation.json](src/i18n/locales/ar/translation.json)
- [src/i18n/locales/cs/translation.json](src/i18n/locales/cs/translation.json)
- [src/i18n/locales/de/translation.json](src/i18n/locales/de/translation.json)
- [src/i18n/locales/en/translation.json](src/i18n/locales/en/translation.json)
- [src/i18n/locales/es/translation.json](src/i18n/locales/es/translation.json)
- [src/i18n/locales/fr/translation.json](src/i18n/locales/fr/translation.json)
- [src/i18n/locales/it/translation.json](src/i18n/locales/it/translation.json)
- [src/i18n/locales/ja/translation.json](src/i18n/locales/ja/translation.json)
- [src/i18n/locales/ko/translation.json](src/i18n/locales/ko/translation.json)
- [src/i18n/locales/pl/translation.json](src/i18n/locales/pl/translation.json)
- [src/i18n/locales/pt/translation.json](src/i18n/locales/pt/translation.json)
- [src/i18n/locales/ru/translation.json](src/i18n/locales/ru/translation.json)
- [src/i18n/locales/tr/translation.json](src/i18n/locales/tr/translation.json)
- [src/i18n/locales/uk/translation.json](src/i18n/locales/uk/translation.json)
- [src/i18n/locales/vi/translation.json](src/i18n/locales/vi/translation.json)
- [src/i18n/locales/zh/translation.json](src/i18n/locales/zh/translation.json)

</details>



This page details the structure of translation files within the Handy codebase, covering the namespace schema, interpolation conventions, and the set of supported locales. Understanding this structure is crucial for maintaining existing translations and adding new ones.

## Translation File Organization

Handy uses JSON files to store translations, organized by locale within the `src/i18n/locales/` directory. Each locale has its own subdirectory, containing a `translation.json` file. For example, English translations are in `src/i18n/locales/en/translation.json` [src/i18n/locales/en/translation.json:1-191](), Italian in `src/i18n/locales/it/translation.json` [src/i18n/locales/it/translation.json:1-177](), and so on.

### Supported Locales

Handy supports a wide range of languages, each with its own `translation.json` file. The currently supported locales include:

*   `ar` (Arabic)
*   `cs` (Czech)
*   `de` (German) [src/i18n/locales/de/translation.json:1-174]()
*   `en` (English) [src/i18n/locales/en/translation.json:1-191]()
*   `es` (Spanish) [src/i18n/locales/es/translation.json:1-177]()
*   `fr` (French) [src/i18n/locales/fr/translation.json:1-172]()
*   `it` (Italian) [src/i18n/locales/it/translation.json:1-177]()
*   `ja` (Japanese) [src/i18n/locales/ja/translation.json:1-217]()
*   `ko` (Korean)
*   `pl` (Polish) [src/i18n/locales/pl/translation.json:1-177]()
*   `pt` (Portuguese) [src/i18n/locales/pt/translation.json:1-185]()
*   `ru` (Russian) [src/i18n/locales/ru/translation.json:1-177]()
*   `tr` (Turkish) [src/i18n/locales/tr/translation.json:1-184]()
*   `uk` (Ukrainian)
*   `vi` (Vietnamese) [src/i18n/locales/vi/translation.json:1-183]()
*   `zh` (Chinese) [src/i18n/locales/zh/translation.json:1-234]()

Sources:
- [src/i18n/locales/ar/translation.json]()
- [src/i18n/locales/cs/translation.json]()
- [src/i18n/locales/de/translation.json:1-174]()
- [src/i18n/locales/en/translation.json:1-191]()
- [src/i18n/locales/es/translation.json:1-177]()
- [src/i18n/locales/fr/translation.json:1-172]()
- [src/i18n/locales/it/translation.json:1-177]()
- [src/i18n/locales/ja/translation.json:1-217]()
- [src/i18n/locales/ko/translation.json]()
- [src/i18n/locales/pl/translation.json:1-177]()
- [src/i18n/locales/pt/translation.json:1-185]()
- [src/i18n/locales/ru/translation.json:1-177]()
- [src/i18n/locales/tr/translation.json:1-184]()
- [src/i18n/locales/uk/translation.json]()
- [src/i18n/locales/vi/translation.json:1-183]()
- [src/i18n/locales/zh/translation.json:1-234]()

## Translation Namespace Schema

The `translation.json` files are structured using a hierarchical namespace to logically group related strings. The top-level keys represent major application sections or components.

### Top-Level Namespaces

The primary namespaces found in `translation.json` are:

*   `tray`: Contains strings related to the system tray menu. [src/i18n/locales/en/translation.json:2-10]()
*   `sidebar`: Contains labels for the main navigation sidebar in the settings interface. [src/i18n/locales/en/translation.json:12-19]()
*   `onboarding`: Includes all strings used during the first-run onboarding process, such as model selection and permission requests. [src/i18n/locales/en/translation.json:21-121]()
*   `modelSelector`: Contains strings related to the model selection and management UI, including download and verification statuses. [src/i18n/locales/en/translation.json:123-155]()
*   `settings`: Encompasses all strings used within the application's settings panels, further subdivided into categories like `general`, `models`, `sound`, etc. [src/i18n/locales/en/translation.json:157-191]()
*   `errors`: General error messages that might appear across the application. [src/i18n/locales/en/translation.json:99-101]()

### Namespace Structure Diagram

```mermaid
graph TD
    A["translation.json"] --> B["tray"]
    A --> C["sidebar"]
    A --> D["onboarding"]
    A --> E["modelSelector"]
    A --> F["settings"]
    A --> G["errors"]

    D --> D1["subtitle"]
    D --> D2["existingModelsTitle"]
    D --> D3["downloadModelsTitle"]
    D --> D4["showAllModels"]
    D --> D5["modelCard"]
    D --> D6["models"]
    D --> D7["permissions"]

    E --> E1["custom"]
    E --> E2["streaming"]
    E --> E3["active"]
    E --> E4["verifying"]
    E --> E5["downloading"]
    E --> E6["capabilities"]

    F --> F1["modelSettings"]
    F --> F2["general"]
    F --> F3["models"]
    F --> F4["sound"]
    F --> F5["postProcessing"]
    F --> F6["history"]
    F --> F7["advanced"]
    F --> F8["debug"]
    F --> F9["about"]

    F2 --> F2_1["shortcut"]
    F2 --> F2_2["language"]
    F2 --> F2_3["shortcutActivation"]

    F3 --> F3_1["title"]
    F3 --> F3_2["description"]
    F3 --> F3_3["deleteConfirm"]
    F3 --> F3_4["filters"]
    F3 --> F3_5["yourModels"]
    F3 --> F3_6["availableModels"]
    F3 --> F3_7["searchPlaceholder"]
    F3 --> F3_8["rescan"]
```
Sources:
- [src/i18n/locales/en/translation.json:2-10]()
- [src/i18n/locales/en/translation.json:12-19]()
- [src/i18n/locales/en/translation.json:21-121]()
- [src/i18n/locales/en/translation.json:123-155]()
- [src/i18n/locales/en/translation.json:157-191]()
- [src/i18n/locales/en/translation.json:99-101]()

### Namespace-to-Code Entity Bridge Diagram

This diagram maps high-level translation namespaces to their corresponding frontend component files and i18next invocation contexts.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NS_Tray["tray Namespace"]
    NS_Sidebar["sidebar Namespace"]
    NS_Onboarding["onboarding Namespace"]
    NS_Settings["settings Namespace"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CE_Tray["SystemTrayMenu / tray_i18n.rs"]
    CE_Sidebar["SettingsSidebar.tsx"]
    CE_Onboarding["OnboardingView.tsx"]
    CE_Settings["SettingsPanel.tsx"]
    end

    NS_Tray --> CE_Tray
    NS_Sidebar --> CE_Sidebar
    NS_Onboarding --> CE_Onboarding
    NS_Settings --> CE_Settings
```
Sources:
- [src/i18n/locales/en/translation.json:2-191]()

## Interpolation Conventions

Handy uses `i18next` for internationalization, which supports variable interpolation within translation strings. Variables are denoted by double curly braces, e.g., `{{variableName}}`.

### Examples of Interpolation

*   **`{{total}}`**: Used for displaying counts, such as "Show all {{total}} models". [src/i18n/locales/en/translation.json:25]()
*   **`{{modelName}}`**: Used to dynamically insert a model's name into a string, for example, "Verifying {{modelName}}...". [src/i18n/locales/en/translation.json:130]()
*   **`{{percentage}}`**: Used for progress indicators, like "Downloading {{percentage}}%". [src/i18n/locales/en/translation.json:135]()
*   **`{{count}}`**: Used for pluralization, as seen in "Extracting {{count}} models...". [src/i18n/locales/en/translation.json:133]()
*   **`{{speed}}`**: Used to display download speeds, e.g., "{{speed}} MB/s". [src/i18n/locales/en/translation.json:144]()
*   **`{{language}}`**: Used to specify a particular language, such as "{{language}} only". [src/i18n/locales/en/translation.json:151]()
*   __`{{error}}`__: Used to display specific error messages, for example, "Failed to set shortcut: {{error}}". [src/i18n/locales/ja/translation.json:206]()

These interpolation variables are passed as part of the translation function call in the frontend.

Sources:
- [src/i18n/locales/en/translation.json:25]()
- [src/i18n/locales/en/translation.json:130]()
- [src/i18n/locales/en/translation.json:133]()
- [src/i18n/locales/en/translation.json:135]()
- [src/i18n/locales/en/translation.json:144]()
- [src/i18n/locales/en/translation.json:151]()
- [src/i18n/locales/ja/translation.json:206]()

### Interpolation and Translation Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    IT_Template["translation.json Template: 'Downloading {{percentage}}%'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CE_Hook["useTranslation() Hook"]
    CE_Call["t('modelSelector.downloading', { percentage: 45 })"]
    CE_Render["React Component DOM Output"]
    end

    IT_Template --> CE_Call
    CE_Hook --> CE_Call
    CE_Call --> CE_Render
```
Sources:
- [src/i18n/locales/en/translation.json:135]()

## Example Translation File Snippet

Below is a partial example from `src/i18n/locales/en/translation.json` [src/i18n/locales/en/translation.json:1-191]() to illustrate the structure and interpolation:

```json
{
  "tray": {
    "settings": "Settings...",
    "checkUpdates": "Check for Updates...",
    "copyLastTranscript": "Copy Last Transcript",
    "unloadModel": "Unload Model",
    "model": "Model",
    "quit": "Quit",
    "cancel": "Cancel",
    "secureInputWarning": "⚠ Shortcuts blocked by Secure Input"
  },
  "sidebar": {
    "general": "General",
    "models": "Models",
    "advanced": "Advanced",
    "postProcessing": "Post Process",
    "history": "History",
    "debug": "Debug",
    "about": "About"
  },
  "onboarding": {
    "subtitle": "To get started, choose a transcription model",
    "existingModelsTitle": "Compatible Models",
    "downloadModelsTitle": "Available to Download",
    "showAllModels": "Show all {{total}} models",
    "showFewerModels": "Show fewer models",
    "recommended": "Recommended",
    "customModelDescription": "Not officially supported",
    "modelCard": {
      "accuracy": "accuracy",
      "speed": "speed"
    },
    "models": {
      "small": {
        "name": "Whisper Small",
        "description": "Fast and fairly accurate."
      },
      "medium": {
        "name": "Whisper Medium",
        "description": "Good accuracy, medium speed"
      }
    },
    "errors": {
      "selectModel": "Failed to select model"
    },
    "permissions": {
      "title": "Permissions Required",
      "description": "Handy needs a couple of permissions to work properly.",
      "microphone": {
        "title": "Microphone Access",
        "description": "Required to hear your voice for transcription."
      },
      "accessibility": {
        "title": "Accessibility Access",
        "description": "Required to type transcribed text into your applications."
      },
      "grant": "Grant Permission",
      "granted": "Granted",
      "waiting": "Waiting...",
      "allGranted": "All set!",
      "errors": {
        "checkFailed": "Failed to check permissions. Please try again.",
        "requestFailed": "Failed to request permission. Please try again."
      }
    }
  },
  "modelSelector": {
    "custom": "Custom",
    "legacy": "Legacy",
    "streaming": "Streaming",
    "active": "Active",
    "switching": "Switching...",
    "noModelsAvailable": "No models available",
    "verifying": "Verifying {{modelName}}...",
    "verifyingGeneric": "Verifying...",
    "extracting": "Extracting {{modelName}}...",
    "extractingMultiple": "Extracting {{count}} models...",
    "extractingGeneric": "Extracting...",
    "downloading": "Downloading {{percentage}}%",
    "downloadingMultiple": "Downloading {{count}} models...",
    "modelReady": "Model Ready",
    "loading": "Loading {{modelName}}...",
    "loadingGeneric": "Loading...",
    "modelError": "Model Error",
    "modelUnloaded": "Model Unloaded",
    "noModelDownloadRequired": "No Model - Download Required",
    "deleteModel": "Delete {{modelName}}",
    "downloadSpeed": "{{speed}} MB/s",
    "cancel": "Cancel",
    "cancelDownload": "Cancel download",
    "capabilities": {
      "languageSelection": "Supports multiple input languages",
      "singleLanguage": "Supports this language only",
      "languageCount": "{{total}} languages",
      "languageOnly": "{{language}} only",
      "translation": "Can translate to English",
      "translate": "Translate",
      "streaming": "Shows live transcription as you speak"
    }
  },
  "settings": {
    "modelSettings": {
      "title": "{{model}} Settings"
    },
    "general": {
      "title": "General",
      "shortcut": {
        "title": "Handy Shortcuts",
        "description": "Configure keyboard shortcuts to trigger speech-to-text recording",
        "loading": "Loading shortcuts...",
        "none": "No shortcuts configured",
        "notFound": "Shortcut not found",
        "pressKeys": "Press keys...",
        "bindings": {
          "transcribe": {
            "name": "Transcribe Shortcut",
            "description": "The keyboard shortcut to record and transcribe your voice."
          },
          "cancel": {
            "name": "Cancel Shortcut",
            "description": "The keyboard shortcut to cancel the current recording."
          },
          "transcribe_with_post_process": {
            "name": "Post-Processing Hotkey",
            "description": "Optional: A dedicated hotkey that always applies AI post-processing to your transcription."
          }
        },
        "errors": {
          "restore": "Failed to restore original shortcut",
          "set": "Failed to set shortcut: {{error}}",
          "reset": "Failed to reset shortcut to original value"
        }
      },
      "language": {
        "title": "Language",
        "description": "Select the language for speech recognition. Auto will automatically determine the language, selecting a specific language may improve accuracy for that language.",
        "searchPlaceholder": "Search language...",
        "noResults": "No language found",
        "auto": "Auto"
      },
      "shortcutActivation": {
        "title": "Shortcut Behavior",
        "description": "Choose how the transcribe shortcut starts and stops recording.",
        "options": {
          "holdOrToggle": "Auto",
          "pushToTalk": "Push to Talk",
          "toggle": "Toggle"
        },
        "descriptions": {
          "hold_or_toggle": "Hold to record, or tap to toggle",
          "push_to_talk": "Record while holding the shortcut",
          "toggle": "Tap the shortcut to start recording, tap again to stop"
        }
      }
    },
    "sound": {
      "title": "Sound",
      "microphone": {
        "title": "Microphone",
        "description": "Select the microphone to use for speech recognition.",
        "default": "Default",
        "noMicrophones": "No microphones found"
      },
      "output": {
        "title": "Output Device",
        "description": "Select the audio output device for sound effects.",
        "default": "Default",
        "noOutputDevices": "No output devices found"
      },
      "volume": {
        "title": "Volume",
        "description": "Adjust the volume of sound effects."
      },
      "playSounds": {
        "title": "Play Sounds",
        "description": "Play sound effects for recording start/stop."
      }
    },
    "models": {
      "title": "Transcription Models",
      "description": "Select a transcription model or download additional models. Different models offer varying levels of accuracy and speed.",
      "deleteConfirm": "Are you sure you want to delete {{modelName}}? You will need to download it again to use it.",
      "deleteActiveConfirm": "{{modelName}} is your active model. Deleting it will stop transcriptions until you select a new model. Are you sure?",
      "deleteTitle": "Delete Model",
      "filters": {
        "allLanguages": "All Languages",
        "streaming": "Filter models supporting live transcription",
        "translation": "Filter models supporting translation to English"
      },
      "noModelsMatch": "No models match this filter.",
      "yourModels": "Downloaded Models",
      "availableModels": "Available to Download",
      "searchPlaceholder": "Search models by name…",
      "rescan": {
        "label": "Rescan",
        "tooltip": "Rescan models added to the models folder or Hugging Face cache outside of Handy"
      }
    },
    "postProcessing": {
      "title": "Post-Processing",
      "description": "Automatically refine your transcriptions using AI.",
      "provider": {
        "title": "AI Provider",
        "description": "Choose an AI provider for post-processing.",
        "options": {
          "none": "None",
          "openai": "OpenAI Compatible",
          "appleIntelligence": "Apple Intelligence"
        }
      },
      "apiKey": {
        "title": "API Key",
        "description": "Enter your API key for the selected AI provider.",
        "placeholder": "Enter API key..."
      },
      "model": {
        "title": "AI Model",
        "description": "Select the AI model to use for post-processing.",
        "placeholder": "Select AI model..."
      },
      "prompt": {
        "title": "Prompt",
        "description": "Customize the prompt used to refine your transcriptions. Use {{text}} as a placeholder for the transcribed text.",
        "placeholder": "Refine the following text: {{text}}"
      },
      "temperature": {
        "title": "Temperature",
        "description": "Controls the randomness of the AI's output. Lower values are more deterministic, higher values are more creative."
      },
      "maxTokens": {
        "title": "Max Tokens",
        "description": "The maximum number of tokens to generate in the AI's response."
      },
      "enabled": {
        "title": "Enable Post-Processing",
        "description": "Automatically apply AI post-processing to your transcriptions."
      },
      "errors": {
        "apiKeyRequired": "API Key is required for this provider.",
        "modelRequired": "AI Model is required for this provider."
      }
    },
    "history": {
      "title": "History",
      "description": "Manage your transcription history.",
      "retention": {
        "title": "Retention Policy",
        "description": "How long to keep transcription history.",
        "options": {
          "forever": "Forever",
          "30days": "30 Days",
          "7days": "7 Days",
          "1day": "1 Day"
        }
      },
      "clear": {
        "title": "Clear History",
        "description": "Delete all transcription history.",
        "confirm": "Are you sure you want to delete all transcription history? This action cannot be undone.",
        "button": "Clear History"
      },
      "export": {
        "title": "Export History",
        "description": "Export your transcription history to a file.",
        "button": "Export History"
      }
    },
    "advanced": {
      "title": "Advanced",
      "autoStart": {
        "title": "Launch at Login",
        "description": "Automatically launch Handy when you log in to your computer."
      },
      "hardwareAcceleration": {
        "title": "Hardware Acceleration",
        "description": "Use your GPU for faster transcription. Requires compatible hardware and drivers."
      },
      "overlayWindow": {
        "title": "Overlay Window",
        "description": "Show a small overlay window with the current transcription."
      },
      "debugLogging": {
        "title": "Debug Logging",
        "description": "Enable verbose logging for debugging purposes. This may impact performance."
      },
      "resetSettings": {
        "title": "Reset Settings",
        "description": "Reset all settings to their default values. This action cannot be undone.",
        "confirm": "Are you sure you want to reset all settings to their default values? This action cannot be undone.",
        "button": "Reset Settings"
      }
    },
    "debug": {
      "title": "Debug",
      "openLogs": {
        "title": "Open Logs Folder",
        "description": "Open the folder containing application logs."
      },
      "openModels": {
        "title": "Open Models Folder",
        "description": "Open the folder containing downloaded models."
      },
      "openCache": {
        "title": "Open Cache Folder",
        "description": "Open the folder containing application cache."
      },
      "clearCache": {
        "title": "Clear Cache",
        "description": "Clear application cache. This may resolve some issues.",
        "confirm": "Are you sure you want to clear the application cache? This may require re-downloading models.",
        "button": "Clear Cache"
      }
    },
    "about": {
      "title": "About",
      "version": "Version",
      "checkForUpdates": "Check for Updates",
      "license": "License",
      "privacyPolicy": "Privacy Policy",
      "website": "Website",
      "github": "GitHub"
    }
  }
}
```
Sources:
- [src/i18n/locales/en/translation.json:1-191]()

---

# Page: Adding and Validating Translations

# Adding and Validating Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [CONTRIBUTING_TRANSLATIONS.md](CONTRIBUTING_TRANSLATIONS.md)
- [scripts/check-model-language-coverage.ts](scripts/check-model-language-coverage.ts)
- [scripts/sync-catalog.ts](scripts/sync-catalog.ts)
- [src-tauri/src/tray_i18n.rs](src-tauri/src/tray_i18n.rs)
- [src/components/settings/AppLanguageSelector.tsx](src/components/settings/AppLanguageSelector.tsx)
- [src/i18n/index.ts](src/i18n/index.ts)
- [src/i18n/languages.ts](src/i18n/languages.ts)

</details>



This page details the implementation of internationalization (i18n) in Handy, covering the `i18next` setup, language registry, in-app language selector, backend system tray string handling via `src-tauri/src/tray_i18n.rs` [src-tauri/src/tray_i18n.rs:1-77](), and the validation checks enforced by ESLint and CI workflows in `.github/workflows/code-quality.yml` [.github/workflows/code-quality.yml:1-65]().

## i18next Setup and Language Registry

Handy uses `i18next` for its frontend internationalization. The core setup is managed in `src/i18n/index.ts` [src/i18n/index.ts:1-137]().

Translation files are automatically discovered using Vite's `import.meta.glob` feature, which eagerly loads all `translation.json` files from `./locales/*/translation.json` [src/i18n/index.ts:12-16](). These discovered modules are then processed to build the `resources` object that `i18next` uses [src/i18n/index.ts:18-25]().

The `LANGUAGE_METADATA` record in `src/i18n/languages.ts` [src/i18n/languages.ts:10-49]() defines metadata for each supported locale, including its English name, native name, optional UI sorting priority, and text direction (`ltr` or `rtl`). 

The `SUPPORTED_LANGUAGES` array is constructed by combining discovered locales with `LANGUAGE_METADATA`, sorting by priority first and then alphabetically [src/i18n/index.ts:27-50]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["src/i18n/index.ts"] -->|"import.meta.glob"| B["localeModules"]
        B --> C["resources"]
        D["src/i18n/languages.ts"] -->|"LANGUAGE_METADATA"| E["SUPPORTED_LANGUAGES"]
        C --> F["i18n.init()"]
        E --> F
    end
    subgraph "Natural Language Space"
        G["Locale Files"] -.-> A
        H["Language Definitions"] -.-> D
    end
```
**Diagram: Frontend i18n Initialization and Language Sync**
Sources: [src/i18n/index.ts:1-137](), [src/i18n/languages.ts:10-49]()

### Language Detection and Synchronization

Upon initialization, `syncLanguageFromSettings` checks the user settings via `commands.getAppSettings()` [src/i18n/index.ts:103-111](). If no saved preference exists, it falls back to system locale detection via `locale()` from `@tauri-apps/plugin-os` [src/i18n/index.ts:112-118](). 

The `getSupportedLanguage` helper normalizes codes and handles Chinese script variants (Traditional, Simplified, Cantonese) [src/i18n/index.ts:54-86](). The `i18n.on("languageChanged")` listener updates HTML document attributes (`dir` and `lang`) for RTL or LTR rendering [src/i18n/index.ts:127-132]().

Sources: [src/i18n/index.ts:1-137](), [src/i18n/languages.ts:10-49]()

## App Language Selector

The `AppLanguageSelector` component [src/components/settings/AppLanguageSelector.tsx:18-57]() provides the user interface for modifying application language settings. It invokes `useTranslation()` and `useSettings()` to retrieve state and dispatch changes [src/components/settings/AppLanguageSelector.tsx:20-21]().

Dropdown options are mapped from `SUPPORTED_LANGUAGES` with native and English names [src/components/settings/AppLanguageSelector.tsx:26-36](). Selecting a new option triggers `handleLanguageChange`, which updates `i18n.changeLanguage()` and persists the setting via `updateSetting("app_language", langCode)` [src/components/settings/AppLanguageSelector.tsx:38-41]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["AppLanguageSelector.tsx"] -->|"useTranslation()"| B["i18n.changeLanguage"]
        A -->|"useSettings()"| C["updateSetting"]
        D["SUPPORTED_LANGUAGES"] --> E["languageOptions"]
        E --> F["Dropdown"]
        F -->|"onSelect"| G["handleLanguageChange"]
        G --> B
        G --> C
    end
```
**Diagram: App Language Selector Data Flow**
Sources: [src/components/settings/AppLanguageSelector.tsx:1-59](), [src/i18n/index.ts:103-122]()

## `tray_i18n.rs` Backend Strings

For the Rust backend, system tray menu strings are localized via `src-tauri/src/tray_i18n.rs` [src-tauri/src/tray_i18n.rs:1-77](). 

The module includes auto-generated code produced at compile time by `build.rs` from frontend locale files [src-tauri/src/tray_i18n.rs:3-22](). The English translation acts as the single source of truth for the `TrayStrings` struct structure [src-tauri/src/tray_i18n.rs:6-8]().

The `get_tray_translations` function resolves strings by checking exact locale matches, Chinese script/region fallbacks, base language codes, and finally falling back to English [src/tauri/src/tray_i18n.rs:24-49]().

Sources: [src-tauri/src/tray_i18n.rs:1-77]()

## ESLint Enforcement and CI Validation

Handy ensures translation completeness and consistency through rigorous automated checks defined in the code quality workflow [.github/workflows/code-quality.yml:1-65]().

Key validation commands run during CI:
- `bun run check:translations`: Validates translation consistency across locale files.
- `bun run check:model-languages`: Executes `scripts/check-model-language-coverage.ts` to verify model language metadata coverage against frontend constants [scripts/check-model-language-coverage.ts:1-57]().
- `bun run check:catalog`: Ensures the bundled catalog matches `@handy-computer/models` via `scripts/sync-catalog.ts` [scripts/sync-catalog.ts:1-43]().
- `bun run lint` and `bun run format:check`: Enforces formatting and ESLint rules.

Contributors follow guidelines in `CONTRIBUTING_TRANSLATIONS.md` to add new locales or update existing ones without altering JSON keys or template variables [CONTRIBUTING_TRANSLATIONS.md:1-164]().

Sources: [.github/workflows/code-quality.yml:1-65](), [scripts/check-model-language-coverage.ts:1-57](), [scripts/sync-catalog.ts:1-43](), [CONTRIBUTING_TRANSLATIONS.md:1-164]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [src-tauri/.gitignore](src-tauri/.gitignore)

</details>



This page provides a high-level overview of Handy's build system, local development workflow, package configuration, CI/CD deployment pipeline, and Nix packaging. Handy employs a multi-stage build process integrating a React/TypeScript frontend built with Vite and a Rust backend managed through Cargo, packaged together using Tauri [BUILD.md:1-12]().

For detailed instructions and technical depth, see the child pages:
- [Development Setup](#8.1) — Guide developers through environment setup: Bun, Rust, platform-specific dependencies
- [Build Configuration](#8.2) — Document Vite build, build.rs and catalog generation, Cargo profiles, Tauri bundling, NSIS installer
- [CI/CD Pipeline](#8.3) — Detail GitHub Actions workflows: build matrix, reusable build workflow, tests, Playwright, signing, releases
- [Nix Packaging](#8.4) — Document flake.nix build, bun lockfile vendoring in .nix/, helper scripts, NixOS/home-manager modules

---

## Development Setup

Local development requires core runtime tools including **Bun** for frontend dependency management and script running, **Rust** with Cargo for compiling the backend, and Tauri CLI integration [BUILD.md:5-12](). Platform-specific dependencies vary across macOS, Windows, and Linux (such as ALSA development libraries, WebKit dependencies, and Vulkan SDK headers for GPU acceleration) [BUILD.md:13-73]().

```mermaid
graph TD
    subgraph "Frontend_Toolchain"
        Bun["bun install"]
        Vite["vite dev"]
    end
    
    subgraph "Backend_Toolchain"
        Rustup["rustup (stable)"]
        Cargo["cargo build"]
    end
    
    subgraph "Bundler"
        TauriCLI["tauri dev / tauri build"]
    end
    
    Bun --> TauriCLI
    Rustup --> Cargo
    Cargo --> TauriCLI
    Vite --> TauriCLI
```

For complete platform-specific prerequisites, troubleshooting steps for common compilation issues (such as Windows path limits or macOS accessibility re-grants), see [Development Setup](#8.1).

Sources: [BUILD.md:5-89]()

---

## Build Configuration

Handy's compilation pipeline coordinates frontend assets and native libraries through structured configuration files. The frontend is compiled using Vite [BUILD.md:96-100](), while the Rust backend relies on `build.rs` scripts for tasks like embedding model catalogs and staging shared runtime libraries such as `transcribe-cpp` dependencies [src-tauri/.gitignore:9-13]().

```mermaid
graph TD
    subgraph "Source_Code"
        TS["TypeScript/React (src/)"]
        RS["Rust Backend (src-tauri/src/)"]
    end
    
    subgraph "Build_Steps"
        ViteBuild["vite build"]
        CargoBuild["cargo build & build.rs"]
    end
    
    subgraph "Artifacts"
        Dist["dist/"]
        Target["src-tauri/target/"]
        Bundles["tauri.conf.json Bundles"]
    end
    
    TS --> ViteBuild --> Dist
    RS --> CargoBuild --> Target
    Dist --> Bundles
    Target --> Bundles
```

For detailed explanations of Cargo profiles, Tauri bundling rules, and installer configurations (like NSIS for Windows), see [Build Configuration](#8.2).

Sources: [BUILD.md:96-103](), [src-tauri/.gitignore:9-13]()

---

## CI/CD Pipeline

Continuous Integration and Continuous Deployment are orchestrated via GitHub Actions workflows. A centralized reusable workflow handles dependency caching, cross-platform compilation across a 7-target matrix, tests, and artifact publishing [.github/workflows/build.yml:1-46]().

```mermaid
graph TD
    subgraph "Trigger_Workflows"
        Release["release.yml"]
        BuildTest["build-test.yml"]
        PRTest["pr-test-build.yml"]
    end
    
    subgraph "Reusable_Workflow"
        BuildYml["build.yml (Matrix Build)"]
    end
    
    subgraph "Artifact_Publishing"
        GitHubReleases["GitHub Releases"]
        ArtifactComments["PR Comments"]
    end
    
    Release --> BuildYml
    BuildTest --> BuildYml
    PRTest --> BuildYml
    BuildYml --> GitHubReleases
    BuildYml --> ArtifactComments
```

For deep dives into the build matrix, Playwright test runs, code signing via Azure Trusted Signing, and release generation, see [CI/CD Pipeline](#8.3).

Sources: [.github/workflows/build.yml:1-46](), [.github/workflows/release.yml:1-81]()

---

## Nix Packaging

To support reproducible environments and NixOS/home-manager users, Handy provides a complete Nix packaging layer. It uses automated helper scripts to vendor Bun lockfile dependencies into Nix expressions and ensures sandbox-compatible builds [.github/workflows/build.yml:101-180]().

For details on `flake.nix`, lockfile vendoring mechanisms, and NixOS module configurations, see [Nix Packaging](#8.4).

Sources: [.github/workflows/build.yml:101-180]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.nix/bun-lock-hash](.nix/bun-lock-hash)
- [.nix/bun.nix](.nix/bun.nix)
- [BUILD.md](BUILD.md)
- [bun.lock](bun.lock)
- [src-tauri/.gitignore](src-tauri/.gitignore)

</details>



This page provides technical instructions for setting up the Handy development environment. It covers prerequisite toolchains, platform-specific dependencies, Nix-based reproducible builds, and the internal mapping between system signals and code entities.

---

## Purpose and Scope

Handy relies on a hybrid architecture combining a Rust backend (handling local ML inference, audio processing, and system integration via Tauri) with a React/TypeScript frontend. This guide details the environment setup required across macOS, Windows, and Linux platforms, alongside reproducible Nix configurations and build-time library staging.

Sources: [BUILD.md:1-12]()

---

## Prerequisites

Handy requires a dual-language toolchain (Rust/TypeScript) and specific package managers to handle the hybrid Tauri architecture.

### Core Toolchains

| Tool | Version | Purpose | Implementation Reference |
|------|---------|---------|--------------------------|
| **Rust** | Latest stable | Backend logic, ML inference, and system integration | [BUILD.md:9]() |
| **Bun** | Latest | Frontend package management and script execution | [BUILD.md:10](), [bun.lock:1-50]() |
| **Tauri CLI** | v2.x | Orchestrating build and dev cycles | [BUILD.md:11](), [BUILD.md:99-100]() |

Sources: [BUILD.md:7-11](), [bun.lock:1-50]()

---

## Platform-Specific Dependencies

Handy interacts deeply with system-level audio and windowing APIs, necessitating native build tools for each supported OS.

### macOS
- **Xcode Command Line Tools**: Required for compiling native Rust crates.
- **Installation**: `xcode-select --install` [BUILD.md:18]().
- **Intel Mac (x86_64)**: Prebuilt ONNX Runtime binaries are not available. Install via Homebrew and set environment variables:
  ```bash
  brew install onnxruntime
  ORT_LIB_LOCATION=$(brew --prefix onnxruntime)/lib ORT_PREFER_DYNAMIC_LINK=1 bun run tauri dev
  ```

### Windows
- **Microsoft C++ Build Tools**: Visual Studio 2019/2022 with C++ development tools [BUILD.md:20-23]().
- **CMake**: Must be on `PATH` [BUILD.md:24-28]().
- **Vulkan SDK**: Required for the Vulkan GPU backend (`vulkan-shaders-gen` needs headers and `glslc`) [BUILD.md:30-38]().
- **Note on Path Limits**: Windows has a 260-character limit (`MAX_PATH`). The `transcribe-cpp` native build mitigates this by using an NTFS junction under `%LOCALAPPDATA%\tcs` [BUILD.md:40-47]().

### Linux
Linux development requires headers for audio (ALSA), webview (WebKitGTK), and the recording overlay (GTK Layer Shell).

**Required Packages (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install build-essential clang libclang-dev libevdev-dev libasound2-dev pkg-config libssl-dev libvulkan-dev vulkan-tools glslc spirv-headers glslang-tools libgtk-3-dev libwebkit2gtk-4.1-dev libayatana-appindicator3-dev librsvg2-dev libgtk-layer-shell0 libgtk-layer-shell-dev patchelf cmake
```
[BUILD.md:58]()

Sources: [BUILD.md:13-74]()

---

## Reproducible Builds with Nix

For developers on NixOS or using the Nix package manager, Handy provides a `flake.nix` that defines a bit-reproducible environment.

### Nix Build Architecture

```mermaid
graph TD
    subgraph "Nix_Build_Sandbox"
        B2N["pkgs.bun2nix.hook"]
        RPB["rustPlatform.buildRustPackage"]
        BND["fetchBunDeps"]
    end

    subgraph "Source_Entities"
        BL["bun.lock"]
        CL["src-tauri/Cargo.lock"]
        BNX[".nix/bun.nix"]
    end

    BL --> B2N
    BNX --> BND
    CL --> RPB
    BND --> B2N
    B2N -->|"Sets up node_modules"| RPB
    RPB -->|"handy binary"| Output["/usr/bin/handy"]
```
Sources: [.nix/bun.nix:1-15]()

---

## System to Code Mapping

The development environment bridges physical system events and platform requirements to internal Rust logic and build-time staging.

### Data Flow: System Requirements to Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MicrophoneAccess["Microphone Access"]
        GlobalShortcuts["Global Shortcuts"]
        GPUAcceleration["GPU Acceleration"]
        NativeLibrarySearch["Native Library Search"]
        UITheming["UI Theming"]
    end

    subgraph "Code_Entity_Space"
        TL["src-tauri/transcribe-libs/"]
        BR["src-tauri/build.rs"]
        UT["src/lib/utils/theme.ts"]
        MT["src/main.tsx"]
    end

    MicrophoneAccess --> BR
    GlobalShortcuts --> BR
    GPUAcceleration --> BR
    NativeLibrarySearch --> TL
    UITheming --> UT
    
    BR -->|"stage_transcribe_runtime_libs"| TL
    BR -->|"stage_onnxruntime_dll"| TL
    UT -->|"applyTheme"| MT
    MT -->|"ReactDOM.createRoot"| Root["DOM Root"]
```
Sources: [src-tauri/.gitignore:9-13]()

---

## Initial Setup and Development Workflow

### 1. Repository Preparation
Clone the repository and install frontend dependencies using Bun:
```bash
git clone git@github.com:cjpais/Handy.git
cd Handy
bun install
```
[BUILD.md:77-88]()

### 2. Runtime Library Staging
On Windows and Linux, `src-tauri/build.rs` automatically stages shared libraries into `src-tauri/transcribe-libs/`. This directory is critical for the binary to locate required runtime dependencies (`libtranscribe`, `onnxruntime.dll`, etc.) [src-tauri/.gitignore:9-13]().

### 3. Common Development Commands
- **Start Dev Server**: `bun tauri dev` [BUILD.md:90-94]()
- **Build Production Binaries**: `bun run tauri build` [BUILD.md:96-100]()

Sources: [BUILD.md:75-103](), [src-tauri/.gitignore:9-13]()

---

## Troubleshooting

### macOS Accessibility remains enabled after a local rebuild
Local builds use the ad-hoc `signingIdentity: "-"`. A rebuild can introduce a new macOS code identity while the old **System Settings > Privacy & Security > Accessibility** entry remains visibly enabled, leaving Handy on `Waiting...`.

To resolve this, reset the TCC record for Accessibility:
```bash
osascript -e 'tell application id "com.pais.handy" to quit' || true
tccutil reset Accessibility com.pais.handy
open /Applications/Handy.app
```
[BUILD.md:132-150]()

### AppImage Build Failures on Rolling-Release Linux Distros
On rolling-release Linux distributions (e.g., Arch Linux), `linuxdeploy` may fail due to a mismatched `strip` binary toolchain. The recommended workaround is to target the `.deb` bundle instead:
```bash
bun run tauri build -- --bundles deb
```
[BUILD.md:168-189]()

### Windows Path Limits (`MSB3491` / `FTK1011`)
If building on Windows fails with path-limit errors exceeding 260 characters, Handy's native `transcribe-cpp` build script automatically utilizes a short NTFS junction under `%LOCALAPPDATA%\tcs` to bypass the limit [BUILD.md:40-47]().

Sources: [BUILD.md:132-205]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [index.html](index.html)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/nsis/installer.nsi](src-tauri/nsis/installer.nsi)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)
- [src/components/footer/Footer.tsx](src/components/footer/Footer.tsx)
- [src/overlay/index.html](src/overlay/index.html)
- [src/overlay/main.tsx](src/overlay/main.tsx)
- [tsconfig.json](tsconfig.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This document details the build configuration for Handy's frontend (`Vite`/TypeScript) and backend (`Rust`/Cargo) build processes, Tauri bundling setup, and platform-specific build requirements. It covers the orchestration of frontend assets, the optimization of the Rust core, the staging of native runtime libraries, and the multi-platform packaging requirements including portable mode support.

Sources: [src-tauri/Cargo.toml:1-171](), [src-tauri/tauri.conf.json:1-92](), [package.json:1-73](), [vite.config.ts:1-51](), [src-tauri/build.rs:1-149]()

---

## Build System Overview

Handy's build system integrates three primary configuration layers: frontend compilation via `Vite`, backend compilation via Cargo (including complex `build.rs` staging logic), and application packaging via Tauri's bundler.

**Diagram: Build System Architecture**

```mermaid
graph TB
    subgraph "Frontend_Build" ["Frontend Build"]
        PackageJSON["package.json"]
        ViteBuild["Vite Builder<br/>Rollup Multi-Entry"]
        DistOutput["dist/ (Main App)<br/>dist/src/overlay/ (Overlay)"]
    end
    
    subgraph "Backend_Build" ["Backend Build"]
        CargoToml["Cargo.toml<br/>Profiles & Deps"]
        BuildRS["build.rs<br/>Library Staging"]
        RustCompiler["rustc<br/>LTO + Strip"]
        BinaryOutput["handy binary"]
    end
    
    subgraph "Application_Packaging" ["Application Packaging"]
        TauriConf["tauri.conf.json<br/>Bundle Config"]
        TauriBundler["Tauri Bundler<br/>NSIS / DEB / DMG"]
        FinalArtifacts["Platform Packages<br/>.dmg, .deb, .msi, .exe"]
    end
    
    PackageJSON --> ViteBuild
    ViteBuild --> DistOutput
    DistOutput --> TauriBundler
    
    CargoToml --> BuildRS
    BuildRS --> RustCompiler
    RustCompiler --> BinaryOutput
    BinaryOutput --> TauriBundler
    
    TauriConf --> TauriBundler
    TauriBundler --> FinalArtifacts
```

Sources: [src-tauri/Cargo.toml:1-171](), [src-tauri/tauri.conf.json:1-92](), [package.json:1-73](), [vite.config.ts:21-28]()

---

## Frontend Build Configuration

The frontend uses `Bun` as the package manager and `Vite` as the build tool. Unlike standard single-page applications, Handy requires multiple entry points to support the recording overlay window.

### Build Scripts

The `package.json` defines scripts for development and production:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Start development server on port 1420 [package.json:7]() |
| `build` | `tsc && vite build` | Type-check and build production bundle [package.json:8]() |
| `tauri` | `tauri` | Execute Tauri CLI [package.json:10]() |

Sources: [package.json:6-27]()

### Vite Configuration and Entry Points

The Vite configuration [vite.config.ts:9-51]() defines two distinct entry points for the Rollup bundler:
1.  **Main App**: `index.html` [vite.config.ts:24]()
2.  **Recording Overlay**: `src/overlay/index.html` [vite.config.ts:25]()

This separation allows the recording overlay to remain lightweight, loading only the `RecordingOverlay` component and essential i18n logic.

Sources: [vite.config.ts:21-28](), [src/overlay/main.tsx:1-25]()

---

## Backend Build Configuration

The Rust backend uses Cargo with incremental compilation and a complex `build.rs` to manage native dependencies and staging.

### Build Profiles

The `Cargo.toml` defines incremental compilation for development to improve iteration speed [src-tauri/Cargo.toml:10-11](). The project utilizes a unique `handy_app_lib` name for the library target to avoid conflicts on Windows [src-tauri/Cargo.toml:15-20]().

**Diagram: Cargo Profile Configuration**

```mermaid
graph LR
    subgraph "Dev_Profile" ["profile.dev"]
        Inc["incremental: true"]
    end
    
    subgraph "Lib_Target" ["[lib]"]
        Name["name: handy_app_lib"]
        Types["crate-type: staticlib, cdylib, rlib"]
    end
    
    Inc --> DevOutput["Fast Iteration Binary"]
    Name --> LibOutput["Cross-Platform Lib"]
    Types --> LibOutput
```

Sources: [src-tauri/Cargo.toml:10-20]()

### Native Library Staging (`build.rs`)

Handy relies on `transcribe-cpp` and platform-specific native runtimes. Because these are distributed as shared libraries or need special linking flags, `build.rs` orchestrates staging.

1.  **Linux RPATH**: Bakes an `$ORIGIN`-relative rpath into the binary so it finds `libtranscribe` next to it in the package [src-tauri/build.rs:18-20]().
2.  **macOS Framework Weak-Linking**: Weak-links `CoreAudio` to ensure compatibility across macOS versions [src-tauri/build.rs:22-28]().
3.  **Clang Runtime Linking**: Links clang's compiler runtime `libclang_rt.osx.a` on macOS when version checks require it [src-tauri/build.rs:50-68]().
4.  **Windows MSVC Runtime**: `stage_vc_runtime_dlls()` copies `msvcp140.dll`, `vcruntime140.dll`, and `vcomp140.dll` into `transcribe-libs/` to ensure the app runs on machines without a current VC++ redistributable [src-tauri/build.rs:79-133]().

Sources: [src-tauri/build.rs:1-149]()

---

## Platform-Specific Build Steps

### macOS (Apple Silicon & Intel)
On Apple Silicon (`aarch64`), the build process links `transcribe-cpp` statically via the `metal` feature [src-tauri/Cargo.toml:154-155]() and triggers Apple Intelligence bridge compilation [src-tauri/build.rs:2-3](). Intel Macs (`x86_64`) default to a CPU-only build to avoid shader compilation issues on certain AMD/Intel hybrid setups [src-tauri/Cargo.toml:157-158]().

### Windows
Windows builds support both `x86_64` (shipping the Vulkan GPU backend with dynamic backends) and `aarch64` (CPU-only static build) [src-tauri/Cargo.toml:139-146](). The build automatically stages MSVC runtime DLLs into `transcribe-libs/` when `HANDY_VC_REDIST_DIRS` is provided [src-tauri/build.rs:79-133]().

### Linux
Linux packaging relies on `dynamic-backends` where `libtranscribe` and loadable `ggml` backend modules are co-located [src-tauri/build.rs:7-15](). Production builds generate `.deb`, `.rpm`, or AppImage packages placing these libraries into `/usr/lib/Handy` [src-tauri/tauri.conf.json:46-75]().

Sources: [src-tauri/Cargo.toml:139-171](), [src-tauri/build.rs:1-149](), [src-tauri/tauri.conf.json:46-75]()

---

## Tauri and Packaging Configuration

### Tauri Configuration (`tauri.conf.json`)

The Tauri configuration defines build hooks, bundle targets, resource inclusions, and platform-specific settings [src-tauri/tauri.conf.json:1-92](). 
- **Commands**: `beforeDevCommand` runs `bun run dev`, and `beforeBuildCommand` runs `bun run build` [src-tauri/tauri.conf.json:7-9]().
- **Resources**: Bundles all files under `resources/**/*` [src-tauri/tauri.conf.json:30]().
- **Windows Sign Command**: Uses `trusted-signing-cli` for Windows binary signing [src-tauri/tauri.conf.json:77]().
- **NSIS Template**: Configures a custom NSIS script `nsis/installer.nsi` for the Windows installer [src-tauri/tauri.conf.json:78-81]().

**Diagram: Tauri Configuration to Bundler Flow**

```mermaid
graph TD
    subgraph "Code_Entities" ["Configuration Files"]
        TauriConf["tauri.conf.json"]
        NsisScript["nsis/installer.nsi"]
        Entitlements["Entitlements.plist"]
    end

    subgraph "Bundling_Targets" ["Tauri Bundler Targets"]
        WindowsBundle["Windows (.msi / .exe + NSIS)"]
        MacOSBundle["macOS (.dmg + Hardened Runtime)"]
        LinuxBundle["Linux (.deb / .rpm / AppImage)"]
    end

    TauriConf --> WindowsBundle
    TauriConf --> MacOSBundle
    TauriConf --> LinuxBundle
    NsisScript --> WindowsBundle
    Entitlements --> MacOSBundle
```

Sources: [src-tauri/tauri.conf.json:1-92]()

### Security and Protocols
- **Asset Protocol**: Enabled with an open scope (`**`) to allow loading local media and models [src-tauri/tauri.conf.json:17-23]().
- **CSP**: Set to `null` to facilitate asset protocol operations [src-tauri/tauri.conf.json:16]().
- **Updater**: Configured with a public key and endpoint pointing to the GitHub releases latest JSON [src-tauri/tauri.conf.json:84-91]().

Sources: [src-tauri/tauri.conf.json:1-92]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/main-build.yml](.github/workflows/main-build.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-test-build.yml](.github/workflows/pr-test-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [playwright.config.ts](playwright.config.ts)
- [scripts/check-model-language-coverage.ts](scripts/check-model-language-coverage.ts)
- [scripts/sync-catalog.ts](scripts/sync-catalog.ts)
- [src/components/settings/AccelerationSelector.tsx](src/components/settings/AccelerationSelector.tsx)
- [tests/app.spec.ts](tests/app.spec.ts)

</details>



Handy utilizes a robust CI/CD architecture built on GitHub Actions to automate testing, building, code signing, and multi-platform distribution. The pipeline supports a complex build matrix covering 7 platform/architecture combinations, ensuring that every release is consistently packaged and signed for macOS, Windows, and Linux.

## Pipeline Architecture

The system follows a modular design centered around a reusable build workflow. This allows the same build logic to be triggered by different events (releases, manual tests, or pull requests) while maintaining configuration consistency.

**Workflow Hierarchy:**
- `release.yml`: Triggered via `workflow_dispatch`. Orchestrates the creation of a GitHub Release and invokes the build matrix to attach signed assets. [.github/workflows/release.yml:1-83]()
- `build-test.yml`: Triggered via `workflow_dispatch`. Runs the full build matrix but uploads assets as workflow artifacts instead of creating a release. [.github/workflows/build-test.yml:1-44]()
- `pr-test-build.yml`: Triggered via `workflow_dispatch` with a `pr_number` input. Builds the merge commit of a PR and comments on the PR with download links. [.github/workflows/pr-test-build.yml:1-69]()
- `main-build.yml`: Triggered on every push to the `main` branch. Ensures continuous integration by building all platforms and storing artifacts for 30 days. [.github/workflows/main-build.yml:1-52]()
- `build.yml` (Reusable): The core engine containing the actual build steps, dependency management, and signing logic. [.github/workflows/build.yml:1-50]()

**Workflow Data Flow**

```mermaid
graph TD
    subgraph "Triggers"
        T1["release.yml<br/>(Manual Release)"]
        T2["build-test.yml<br/>(Manual Test)"]
        T3["pr-test-build.yml<br/>(PR Verification)"]
        T4["main-build.yml<br/>(Push to Main)"]
    end

    subgraph "Core Logic"
        C1["build.yml<br/>(Reusable Workflow)"]
    end

    subgraph "Execution"
        E1["Build Matrix<br/>(7 Platforms)"]
        E2["Build Steps:<br/>1. Setup Bun/Rust<br/>2. Install System Deps<br/>3. Code Signing<br/>4. Tauri Build<br/>5. Post-Processing"]
    end

    T1 -->|"workflow_call<br/>release-id: ID"| C1
    T2 -->|"workflow_call<br/>upload-artifacts: true"| C1
    T3 -->|"workflow_call<br/>ref: refs/pull/N/merge"| C1
    T4 -->|"workflow_call<br/>upload-artifacts: true"| C1

    C1 --> E1
    E1 --> E2
```
Sources: [.github/workflows/release.yml:71-82](), [.github/workflows/build-test.yml:35-44](), [.github/workflows/pr-test-build.yml:41-51](), [.github/workflows/main-build.yml:45-52](), [.github/workflows/build.yml:1-50]()

## Build Matrix Strategy

The pipeline targets 7 distinct configurations to ensure native performance across all supported desktop environments.

| Platform | Runner | Target Triple | Bundle Formats | Special Notes |
|----------|--------|---------------|----------------|---------------|
| macOS ARM | `macos-26` | `aarch64-apple-darwin` | `.dmg`, `.app` | Required for Apple Intelligence SDK. [.github/workflows/release.yml:49-51]() |
| macOS Intel | `macos-latest` | `x86_64-apple-darwin` | `.dmg`, `.app` | [.github/workflows/release.yml:52-54]() |
| Ubuntu 22.04 | `ubuntu-22.04` | `x86_64-unknown-linux-gnu` | `.deb` | Baseline Linux support. [.github/workflows/release.yml:55-57]() |
| Ubuntu 24.04 | `ubuntu-24.04` | `x86_64-unknown-linux-gnu` | `.AppImage`, `.rpm` | [.github/workflows/release.yml:58-60]() |
| Ubuntu ARM | `ubuntu-24.04-arm` | `aarch64-unknown-linux-gnu` | `.AppImage`, `.deb`, `.rpm` | [.github/workflows/release.yml:61-63]() |
| Windows x64 | `windows-latest` | `x86_64-pc-windows-msvc` | `.msi`, `.exe` | [.github/workflows/release.yml:64-66]() |
| Windows ARM | `windows-11-arm` | `aarch64-pc-windows-msvc` | `.msi`, `.exe` | [.github/workflows/release.yml:67-69]() |

Sources: [.github/workflows/release.yml:45-70](), [.github/workflows/build-test.yml:9-34]()

## Dependency Management and Environment Setup

The `build.yml` workflow manages a complex set of system-level dependencies required for audio processing (ALSA), UI rendering (WebKit2GTK), and GPU acceleration (Vulkan).

### Linux Dependencies
On Ubuntu runners, specific libraries are installed to support recording and overlay capabilities.
- **Package Pinning**: On Ubuntu 24.04, `libwebkit2gtk-4.1` and `libjavascriptcoregtk-4.1` are pinned to version `2.44.0-2` to ensure ABI compatibility. [.github/workflows/build.yml:125-130]()
- **Overlay Support**: `libgtk-layer-shell-dev` is required for the floating recording UI. [.github/workflows/build.yml:124-125]()
- **Audio Support**: `libasound2-dev` provides the ALSA headers needed by audio recording subsystems. [.github/workflows/build.yml:124]()

### Windows Vulkan SDK
For Windows x64, the workflow installs the Vulkan SDK to support GPU-accelerated transcription via `ggml-vulkan`. Windows ARM builds skip this as they link statically without the `vulkan` feature. [.github/workflows/build.yml:159-165]()

### Rust Optimization
The Rust backend is compiled with a high-performance release profile.
- **Build Profile Determination**: The workflow determines whether to use `debug` or `release` profiles based on the `is-debug-build` input. [.github/workflows/build.yml:89-99]()
- **Target Installation**: macOS runners specifically install both `aarch64-apple-darwin` and `x86_64-apple-darwin` targets. [.github/workflows/build.yml:104-108]()
- **Caching**: `swatinem/rust-cache` is used to cache the `target` directory across runs, keyed by platform and target triple. [.github/workflows/build.yml:110-119]()

Sources: [.github/workflows/build.yml:89-183]()

## Code Signing Implementation

Code signing is mandatory for production builds to avoid OS security warnings (SmartScreen, Gatekeeper).

### macOS Signing
The workflow creates a temporary keychain to store the Apple Developer certificate for signing and notarization.
1. Decodes the application certificate secret. [.github/workflows/build.yml:214]()
2. Creates and unlocks a temporary keychain. [.github/workflows/build.yml:217-220]()
3. Imports the P12 certificate and sets the key partition list to allow the `codesign` tool access without a UI prompt. [.github/workflows/build.yml:223-224]()

### Windows Signing (Azure Trusted Signing)
Handy uses Azure Trusted Signing, which is integrated into the Tauri build process.
- **CLI Tool**: `trusted-signing-cli` (v0.9.0) is installed via Cargo and cached to reduce build times. [.github/workflows/build.yml:166-177]()
- **Environment**: Authentication is handled via Azure tenant, client ID, and client secret secrets. [.github/workflows/build.yml:240-244]()

**Code Signing Data Flow**

```mermaid
graph TD
    subgraph "Secrets (GitHub)"
        S1["APPLE_CERTIFICATE<br/>(P12 Base64)"]
        S2["AZURE_CLIENT_ID<br/>AZURE_CLIENT_SECRET"]
        S3["TAURI_SIGNING_PRIVATE_KEY"]
    end

    subgraph "macOS Process"
        M1["Temporary Keychain"]
        M2["CERT_ID Extraction"]
        M3["tauri-action<br/>(Codesign + Notarize)"]
    end

    subgraph "Windows Process"
        W1["trusted-signing-cli"]
        W2["tauri-action<br/>(signCommand)"]
    end

    S1 --> M1
    M1 --> M2
    M2 --> M3

    S2 --> W1
    W1 --> W2

    S3 --> U1["Update Manifest Signing<br/>(latest.json)"]
```
Sources: [.github/workflows/build.yml:165-244](), [.github/workflows/build.yml:272-276]()

## Quality Assurance Workflows

In addition to the build pipeline, several workflows ensure code health:

### Rust Tests
The `test.yml` workflow runs `cargo test` on Ubuntu 24.04.
- **System Dependencies**: Installs `libvulkan-dev`, `glslc`, and `spirv-headers` to allow native sys-crates to build the Vulkan backend during testing. [.github/workflows/test.yml:22-29]()
- **Execution**: Runs tests within the `src-tauri` directory. [.github/workflows/test.yml:35-37]()

### Frontend Quality
The `code-quality.yml` workflow performs:
- **Translation Check**: `bun run check:translations` ensures i18n files are consistent. [.github/workflows/code-quality.yml:49-50]()
- **Model Language Coverage**: `bun run check:model-languages` verifies that all catalog model languages map to exactly one frontend language intent. This check ensures consistency between the catalog metadata and frontend language definitions, verifying equivalent language codes like `nb` and `fil`. [.github/workflows/code-quality.yml:52-54](), [scripts/check-model-language-coverage.ts:1-57]()
- **Catalog Consistency Check**: `bun run check:catalog` verifies that the local catalog copy matches `@handy-computer/models`. [scripts/sync-catalog.ts:1-43]()
- **Linting & Formatting**: `bun run lint` and `bun run format:check` execute ESLint and Prettier. [.github/workflows/code-quality.yml:61-65]()

### Playwright Tests
The `playwright.yml` workflow runs end-to-end tests using Playwright.
- **Setup**: Installs dependencies and Playwright browsers. [.github/workflows/playwright.yml:26-31]()
- **Execution**: Runs `bun run test:playwright`. [.github/workflows/playwright.yml:32-33]()
- **Artifacts**: Uploads reports on test failure. [.github/workflows/playwright.yml:35-41]()

**CI Entity Association**

```mermaid
graph LR
    subgraph "CI Space"
        W_TEST["test.yml"]
        W_QUAL["code-quality.yml"]
        W_PLAY["playwright.yml"]
    end

    subgraph "Code Space"
        C_CARGO["cargo test<br/>src-tauri"]
        C_I18N["check:translations<br/>package.json"]
        C_MODEL_LANG["check:model-languages<br/>scripts/check-model-language-coverage.ts"]
        C_CATALOG["check:catalog<br/>scripts/sync-catalog.ts"]
        C_LINT["eslint.config.*"]
        C_PLAYWRIGHT_TESTS["tests/app.spec.ts"]
        C_PLAYWRIGHT_CONFIG["playwright.config.ts"]
    end

    W_TEST -- "triggers" --> C_CARGO
    W_QUAL -- "executes" --> C_I18N
    W_QUAL -- "executes" --> C_MODEL_LANG
    W_QUAL -- "executes" --> C_CATALOG
    W_QUAL -- "uses" --> C_LINT
    W_PLAY -- "executes" --> C_PLAYWRIGHT_TESTS
    W_PLAY -- "uses" --> C_PLAYWRIGHT_CONFIG
```
Sources: [.github/workflows/test.yml:17-37](), [.github/workflows/code-quality.yml:37-65](), [.github/workflows/playwright.yml:17-41](), [scripts/check-model-language-coverage.ts:1-57](), [scripts/sync-catalog.ts:1-43]()

---

# Page: Nix Packaging

# Nix Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nix-check.yml](.github/workflows/nix-check.yml)
- [.gitignore](.gitignore)
- [.nix/scripts/canonicalize-node-modules.ts](.nix/scripts/canonicalize-node-modules.ts)
- [.nix/scripts/heal-peer-dep-bins.ts](.nix/scripts/heal-peer-dep-bins.ts)
- [.nix/scripts/normalize-bun-binaries.ts](.nix/scripts/normalize-bun-binaries.ts)
- [.nix/scripts/normalize-install.ts](.nix/scripts/normalize-install.ts)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/hm-module.nix](nix/hm-module.nix)
- [nix/module.nix](nix/module.nix)
- [scripts/check-nix-deps.ts](scripts/check-nix-deps.ts)

</details>



This page details the Nix packaging for Handy, covering the `flake.nix` build process [flake.nix:1-183](), how `bun.lock` dependencies are vendored via `bun2nix` [flake.nix:11-14](), helper scripts for reproducibility under `.nix/scripts/` [/.nix/scripts/normalize-install.ts:1-36](), NixOS and Home Manager modules [nix/module.nix:1-47](), [nix/hm-module.nix:1-41](), and the `nix-check` workflow in CI [.github/workflows/nix-check.yml:1-130](). The goal is to provide a fully reproducible and declarative build environment for Handy using Nix.

## Flake.nix Build

The `flake.nix` file [flake.nix:1-183]() defines how Handy is built and packaged using Nix. It specifies inputs, outputs, and the build process for the `handy` package.

### Inputs

The flake relies on two primary inputs:
*   `nixpkgs`: The main Nix package collection, pinned to `nixos-unstable` [flake.nix:5]().
*   `bun2nix`: A utility for generating Nix expressions from `bun.lock` files [flake.nix:11-14](). This is crucial for vendoring Bun dependencies in a reproducible manner.

### Outputs

The `outputs` section defines the `packages` attribute set, which includes the `handy` application for supported platforms (`x86_64-linux` and `aarch64-linux`) [flake.nix:17-27, 67-85]().

### `handy` Package Definition

The `handy` package is built using `pkgs.rustPlatform.buildRustPackage` [flake.nix:86](), leveraging Nix's Rust toolchain. Key aspects of its definition include:

*   **Version**: Extracted dynamically from `src-tauri/Cargo.toml` [flake.nix:30-31]().
*   **Source**: The entire repository (`self`) is used as the source [flake.nix:89]().
*   **Cargo Configuration**: Specifies `src-tauri` as the `cargoRoot` and `buildAndTestSubdir` [flake.nix:91-92]().
*   **Tauri Bundle Type**: Set to `deb` [flake.nix:93]().
*   **Cargo Lock**: Uses `src-tauri/Cargo.lock` and enables `allowBuiltinFetchGit` for automatic fetching of Git dependencies [flake.nix:95-102]().

### Native Dependencies

A set of `commonNativeDeps` and `gstPlugins` are defined to ensure all necessary native libraries for Handy's functionality (e.g., WebKitGTK, GTK3, ALSA, GStreamer) are available during the build and at runtime [flake.nix:33-58](). These are included in `buildInputs` [flake.nix:156-159]().

### Environment Variables

`commonEnv` sets environment variables required for Rust/native builds, such as `GST_PLUGIN_SYSTEM_PATH_1_0` for GStreamer plugins [flake.nix:60-63](). `OPENSSL_NO_VENDOR` is also explicitly set to `1` [flake.nix:162-163]().

### Post-Patch Operations

The `postPatch` hook performs several modifications to the source tree before compilation [flake.nix:104-128]():
*   Disables updater artifact creation in `tauri.conf.json` [flake.nix:105-107]().
*   Strips the `postinstall` hook from `package.json` to prevent `check-nix-deps.ts` from running inside the Nix sandbox [flake.nix:109-113]().
*   Substitutes the `libappindicator-sys` path to point to the Nix store package [flake.nix:115-120]().
*   Disables `cbindgen` in `ferrous-opencc` to avoid sandbox failures [flake.nix:122-127]().

### Bun Dependencies and Reproducibility

Bun dependencies are fetched per-package using `pkgs.bun2nix.fetchBunDeps` and the `.nix/bun.nix` expression file [flake.nix:134-136](). 

To ensure bit-reproducibility of the `node_modules` directory, which is critical for Fixed-Output Derivations (FODs) in Nix, normalization scripts orchestrate sorting and repairing symlinks:
*   `heal-peer-dep-bins.ts`: Fixes missing `.bin/<peer>` symlinks caused by timing races in Bun's installer for circular peer dependencies [/.nix/scripts/heal-peer-dep-bins.ts:1-169]().
*   `canonicalize-node-modules.ts`: Recreates symlinks in `node_modules/.bun/node_modules/` in lexicographic order to ensure stable hashes [/.nix/scripts/canonicalize-node-modules.ts:1-97]().
*   `normalize-bun-binaries.ts`: Recreates `.bin` symlinks within each package's `node_modules/.bun/` directory in lexicographic order [/.nix/scripts/normalize-bun-binaries.ts:1-102]().

These scripts are orchestrated by `normalize-install.ts` [/.nix/scripts/normalize-install.ts:30-36](), which is invoked during the Bun dependency fetching workflow.

### Build Inputs and Pre-Fixup Hook

*   `nativeBuildInputs`: Includes tools like `cargo-tauri.hook`, `pkg-config`, `wrapGAppsHook4`, `bun`, `bun2nix.hook`, `jq`, `cmake`, `rustPlatform.bindgenHook`, and `shaderc` [flake.nix:138-150]().
*   `doCheck`: Set to `false` because tests require runtime resources not available in the Nix build sandbox [flake.nix:152-154]().
*   `preFixup`: Sets additional environment variables for the wrapped application wrapper args, such as `ALSA_PLUGIN_DIR` and `HANDY_DISABLE_UPDATER` [flake.nix:165-177]().

```mermaid
graph TD
    subgraph "flake_nix"
        A["flake.nix"] --> B["cargoToml"]
        A --> C["commonNativeDeps"]
        A --> D["pkgs.rustPlatform.buildRustPackage"]
        D --> E["postPatch"]
        E --> F["bunDeps"]
        F --> G["normalize_install_ts"]
        G --> H["canonicalize_node_modules_ts"]
        G --> I["heal_peer_dep_bins_ts"]
        G --> J["normalize_bun_binaries_ts"]
        D --> K["nativeBuildInputs"]
        D --> L["buildInputs"]
        D --> M["preFixup"]
    end

    subgraph "check_nix_deps_ts"
        N["bun.lock"] --> O["check_nix_deps_ts"]
        O --> P{"Hash Matches?"}
        P -- "No" --> Q["bunx bun2nix"]
        Q --> R[".nix/bun.nix"]
    end

    style A fill:#none,stroke:#333,stroke-width:2px
    style O fill:#none,stroke:#333,stroke-width:2px
```
**Diagram 1: Flake Build and Dependency Flow**
Sources: [flake.nix:1-183](), [/scripts/check-nix-deps.ts:1-84](), [/.nix/scripts/normalize-install.ts:1-36]()

## Bun Lockfile Vendoring in `.nix/`

Handy uses `bun2nix` to generate Nix expressions for its Bun dependencies. This approach ensures that frontend dependencies are managed declaratively via Nix.

The `bun.lock` file is processed to create `.nix/bun.nix` [flake.nix:134-136](). This file contains Nix fetcher expressions for each Bun package.

### Helper Scripts for Reproducibility

To overcome non-deterministic behaviors of Bun's `isolated` linker, TypeScript scripts located in `.nix/scripts/` and `scripts/` are executed:

*   **`scripts/check-nix-deps.ts`**: Keeps `.nix/bun.nix` in sync with `bun.lock` [/scripts/check-nix-deps.ts:1-84](). It computes the SHA256 hash of `bun.lock`, compares it with a stored hash in `.nix/bun-lock-hash`, and regenerates `.nix/bun.nix` using `bunx bun2nix` if they differ [/scripts/check-nix-deps.ts:42-60]().
*   **`normalize-install.ts`**: Main entry point for normalizing Bun's `node_modules` output [/.nix/scripts/normalize-install.ts:30-36](). It invokes:
    *   **`canonicalize-node-modules.ts`**: Sorts and recreates symlinks within `node_modules/.bun/node_modules/` [/.nix/scripts/canonicalize-node-modules.ts:66-93]().
    *   **`heal-peer-dep-bins.ts`**: Identifies and creates missing `.bin/<peer>` symlinks that Bun's installer might skip due to timing races with circular peer dependencies [/.nix/scripts/heal-peer-dep-bins.ts:142-169]().
    *   **`normalize-bun-binaries.ts`**: Sorts and recreates `.bin` symlinks within each package's private `node_modules/.bun/` directory [/.nix/scripts/normalize-bun-binaries.ts:68-98]().

Sources: [flake.nix:134-136](), [/scripts/check-nix-deps.ts:1-84](), [/.nix/scripts/normalize-install.ts:1-36](), [/.nix/scripts/canonicalize-node-modules.ts:1-93](), [/.nix/scripts/heal-peer-dep-bins.ts:1-169](), [/.nix/scripts/normalize-bun-binaries.ts:1-98]()

## NixOS and Home Manager Modules

Handy provides NixOS and Home Manager modules to simplify its integration into Nix-managed environments.

### NixOS Module

The `nix/module.nix` file defines the system-level NixOS module [nix/module.nix:1-47]():
*   **`programs.handy.enable`**: Option to enable Handy system-wide [nix/module.nix:29]().
*   **`programs.handy.package`**: Option to specify the Handy package [nix/module.nix:31-35]().
*   **udev Rule for `/dev/uinput`**: Configures kernel permissions for `rdev` virtual input grabs by setting `KERNEL=="uinput", GROUP="input", MODE="0660"` [nix/module.nix:43-45]().

### Home Manager Module

The `nix/hm-module.nix` file provides user-level configuration via Home Manager [nix/hm-module.nix:1-41]():
*   **`services.handy.enable`**: Option to enable the user service [nix/hm-module.nix:17]().
*   **`systemd.user.services.handy`**: Configures a user systemd service to start `handy` automatically under `graphical-session.target` [nix/hm-module.nix:26-39]().

```mermaid
graph TD
    subgraph "module_nix"
        A["nix/module.nix"] --> B["programs.handy.enable"]
        B --> C["environment.systemPackages"]
        B --> D["services.udev.extraRules"]
        D --> E["uinput_rule"]
    end

    subgraph "hm_module_nix"
        F["nix/hm-module.nix"] --> G["services.handy.enable"]
        G --> H["systemd.user.services.handy"]
        H --> I["ExecStart"]
        H --> J["WantedBy"]
    end

    style A fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
**Diagram 2: NixOS and Home Manager Module Integration**
Sources: [nix/module.nix:1-47](), [nix/hm-module.nix:1-41]()

## Nix-Check Workflow

The `.github/workflows/nix-check.yml` GitHub Actions workflow [.github/workflows/nix-check.yml:1-130]() ensures Nix packaging remains functional and reproducible through quick evaluation checks and full builds.

### Workflow Steps

1.  **Checkout Code** [.github/workflows/nix-check.yml:41]().
2.  **Setup Bun & Nix**: Installs Bun and Nix via official actions [.github/workflows/nix-check.yml:43-50]().
3.  **Cachix Setup**: Configures Cachix caching for `handy-computer` [.github/workflows/nix-check.yml:51-55]().
4.  **Check `bun.nix` Sync**: Runs `bunx bun2nix -o .nix/bun.nix` and verifies with `git diff` that `.nix/bun.nix` is up to date [.github/workflows/nix-check.yml:59-84]().
5.  **Check Flake Evaluation**: Evaluates `nix eval .#packages.x86_64-linux.handy.drvPath` to catch syntax errors or missing dependency hashes [.github/workflows/nix-check.yml:90-97]().
6.  **Build Handy**: Runs `nix build .#handy -L --show-trace` conditionally on file changes, manual dispatch, or pushes to `main` [.github/workflows/nix-check.yml:111-130]().

Sources: [.github/workflows/nix-check.yml:1-130]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)

</details>



This document provides high-level reference documentation for all configuration files, build settings, runtime options, dependencies, and model catalog schemas in Handy. 

As a parent page, this document outlines the overarching configuration architecture and delegates deep technical specifics to the dedicated child pages:
- For Tauri build settings, windows, security, bundling, and the updater configuration, see [Tauri Configuration](#9.1).
- For a complete reference of all runtime application settings, types, defaults, and platform overrides, see [Application Settings](#9.2).
- For detailed lists of frontend and backend dependencies, package managers, and Tauri plugins, see [Dependencies](#9.3).
- For reference on `catalog.json` schema, supported engines, model families, and catalog scripts, see [Model Catalog Reference](#9.4).

---

## Configuration Architecture Overview

Handy relies on a multi-layered configuration system bridging compile-time build parameters, runtime environment flags, user preferences, and platform-specific defaults.

### Configuration System Bridge
```mermaid
graph TB
    subgraph "CompileTimeSpace"
        TauriConf["tauri.conf.json"]
        CargoToml["src-tauri/Cargo.toml"]
        PackageJson["package.json"]
    end

    subgraph "RuntimeConfigSpace"
        CliArgs["CliArgs struct"]
        Store["tauri-plugin-store"]
        DefaultSettings["default_settings.json"]
    end

    subgraph "ApplicationInitialization"
        LibRun["lib.rs run()"]
        AppSettings["settings.rs load_or_create_app_settings()"]
    end

    TauriConf --> LibRun
    CargoToml --> LibRun
    PackageJson --> LibRun
    CliArgs --> AppSettings
    Store --> AppSettings
    DefaultSettings --> AppSettings
    AppSettings --> LibRun
```
Sources: [src-tauri/tauri.conf.json:1-92](), [src-tauri/Cargo.toml:1-171](), [package.json:1-73]()

---

## Tauri Configuration

Tauri build-time configuration is managed centrally via `src-tauri/tauri.conf.json` [src-tauri/tauri.conf.json:1-92]() alongside platform capability files. It defines application metadata, bundle formats, native window parameters, code-signing directives, and updater endpoints.

For comprehensive details on Tauri windows, security policies, permissions, bundling configurations, and auto-update setups, see [Tauri Configuration](#9.1).

Sources: [src-tauri/tauri.conf.json:1-92]()

---

## Application Settings

Runtime settings control user preferences such as global keyboard shortcuts, selected models, language filters, push-to-talk behaviors, and post-processing AI configurations. Settings are persisted via `tauri-plugin-store` and synchronized with the React frontend through type-safe bindings generated by `tauri-specta`.

For a granular breakdown of every setting key, default value, platform override, and state migration rule, see [Application Settings](#9.2).

Sources: [src-tauri/Cargo.toml:40-40](), [package.json:41-41]()

---

## Dependencies

Handy's architecture rests on a robust ecosystem of Rust crates on the backend and NPM packages on the frontend. Key integrations include Tauri v2.11.5 [src-tauri/Cargo.toml:32-37](), `transcribe-cpp` for GGUF/ggml model execution [src-tauri/Cargo.toml:82-84](), React [package.json:46-48](), and Zustand [package.json:54-54]().

For detailed analysis of backend dependencies, cargo features, frontend packages, lockfiles, and Tauri plugins, see [Dependencies](#9.3).

Sources: [src-tauri/Cargo.toml:32-171](), [package.json:28-73]()

---

## Model Catalog Reference

The speech-to-text engines and downloadable models available within Handy are governed by the model catalog schema (`catalog.json`) and automated synchronization scripts (`scripts/sync-catalog.ts`) [package.json:22-23](). 

For full details on the catalog schema, supported engine families (such as Whisper), language coverage maps, and catalog validation scripts, see [Model Catalog Reference](#9.4).

Sources: [package.json:20-25]()

---

# Page: Tauri Configuration

# Tauri Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/overlay.rs](src-tauri/src/overlay.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)
- [src/overlay/RecordingOverlay.css](src/overlay/RecordingOverlay.css)
- [src/overlay/RecordingOverlay.tsx](src/overlay/RecordingOverlay.tsx)

</details>



## Purpose and Scope

This document provides a comprehensive reference for Tauri's configuration system in Handy, covering the `tauri.conf.json` file structure, bundle settings, security capabilities, and plugin configuration. It explains how these settings influence runtime behavior and the interaction between the Rust backend and the Tauri framework. For information about application-level logic (transcription modes, VAD settings), see [Application Settings](9.2).

Sources: [src-tauri/tauri.conf.json:1-92]()

## Configuration File Overview

Handy utilizes the Tauri 2.x configuration schema, defined in [src-tauri/tauri.conf.json:1-92](). The configuration is divided into sections that control metadata, build pipelines, security, and platform-specific bundling.

**Configuration Structure Overview**
```mermaid
graph TB
    Config["tauri.conf.json"]
    
    Config --> ProductMeta["Product Metadata<br/>productName, version, identifier"]
    Config --> Build["build<br/>Dev/Build Commands"]
    Config --> App["app<br/>Security & Core"]
    Config --> Bundle["bundle<br/>Packaging & Distribution"]
    Config --> Plugins["plugins<br/>Updater Configuration"]
    
    ProductMeta --> Version["version: '0.10.0'"]
    ProductMeta --> ID["identifier: 'com.pais.handy'"]
    
    Build --> DevCmd["beforeDevCommand: 'bun run dev'"]
    Build --> BuildCmd["beforeBuildCommand: 'bun run build'"]
    
    App --> Security["security<br/>Asset protocol scope"]
    App --> MacOSAPI["macOSPrivateApi: true"]
    
    Bundle --> Resources["resources: ['resources/**/*']"]
    Bundle --> Platform["macOS/Linux/Windows<br/>Platform-specific config"]
    
    Plugins --> Updater["updater<br/>Pubkey & Endpoints"]
```

Sources: [src-tauri/tauri.conf.json:1-92]()

## Product Metadata

The top-level metadata identifies the application across all platforms and build systems:

| Field | Value | Purpose |
|-------|-------|---------|
| `$schema` | `https://schema.tauri.app/config/2` | JSON schema for validation and IDE integration [src-tauri/tauri.conf.json:2]() |
| `productName` | `"Handy"` | Human-readable application name [src-tauri/tauri.conf.json:3]() |
| `version` | `"0.10.0"` | Semantic version (must match [src-tauri/Cargo.toml:3]() and [package.json:4]()) [src-tauri/tauri.conf.json:4]() |
| `identifier` | `"com.pais.handy"` | Unique reverse-domain identifier for OS integration [src-tauri/tauri.conf.json:5]() |

Sources: [src-tauri/tauri.conf.json:2-5](), [src-tauri/Cargo.toml:2-3](), [package.json:4]()

## Build Configuration

The `build` section defines the frontend pipeline and how Tauri interacts with the development server. Handy uses `bun` for frontend package management and script execution.

```json
{
  "build": {
    "beforeDevCommand": "bun run dev",
    "devUrl": "http://localhost:1420",
    "beforeBuildCommand": "bun run build",
    "frontendDist": "../dist"
  }
}
```

- **`beforeDevCommand`**: Starts the Vite development server via `bun run dev` [package.json:7]().
- **`devUrl`**: The local URL where Vite serves the React frontend during development [src-tauri/tauri.conf.json:8]().
- **`beforeBuildCommand`**: Triggers the production build (`tsc && vite build`) [package.json:8]().
- **`frontendDist`**: The directory where built assets are located for embedding into the final binary [src-tauri/tauri.conf.json:10]().

Sources: [src-tauri/tauri.conf.json:6-11](), [package.json:6-10]()

## Application and Security

The `app` section handles low-level system integration and security boundaries.

### macOS Private API
Handy sets `macOSPrivateApi: true` [src-tauri/tauri.conf.json:13](). This is required to support the `tauri-nspanel` integration [src-tauri/Cargo.toml:161](), allowing the recording overlay to behave as an `NSPanel`. This enables the window to appear above full-screen applications and avoid appearing in the Dock or `Cmd+Tab` switcher.

### Security and Asset Protocol
```json
{
  "security": {
    "csp": null,
    "assetProtocol": {
      "enable": true,
      "scope": {
        "allow": ["**"],
        "requireLiteralLeadingDot": false
      }
    }
  }
}
```
Handy enables the `assetProtocol` to allow the frontend to load local resources (like icons or cached models) using the `asset://` scheme [src-tauri/tauri.conf.json:17-18](). The scope is set to `**` to allow recursive access to the bundled resource directory [src-tauri/tauri.conf.json:19-23]().

Sources: [src-tauri/tauri.conf.json:12-25](), [src-tauri/Cargo.toml:32-37]()

## Capabilities and Permissions

In Tauri 2.0, permissions are defined in the `capabilities/` directory. These files map frontend/backend commands to specific security scopes.

### Desktop-Specific Capabilities
The `desktop.json` file defines capabilities specifically for desktop platforms (macOS, Windows, Linux) [src-tauri/capabilities/desktop.json:3](), including:
- **`autostart`**: Access to the autostart plugin [src-tauri/capabilities/desktop.json:6]().
- **`global-shortcut`**: Permission to register system-wide hotkeys [src-tauri/capabilities/desktop.json:7]().
- **`updater`**: Permission to check for and apply application updates [src-tauri/capabilities/desktop.json:10]().
- **`windows`**: These permissions are scoped to the `main` window [src-tauri/capabilities/desktop.json:4]().

Sources: [src-tauri/capabilities/desktop.json:1-12]()

### Default Capabilities
The `default.json` capability file defines the core permissions required by the application [src-tauri/capabilities/default.json:1-25]().
- **`windows`**: Specifies that the `main` and `recording_overlay` windows are allowed to use these capabilities [src-tauri/capabilities/default.json:5]().
- **`permissions`**:
    - `core:default`: Basic Tauri core functionalities [src-tauri/capabilities/default.json:7]().
    - `opener:default`: Allows opening external paths and URLs [src-tauri/capabilities/default.json:8]().
    - `store:default`: Access to the `tauri-plugin-store` for persistent settings [src-tauri/capabilities/default.json:9]().
    - `updater:default`: Allows the application to check for and apply updates [src-tauri/capabilities/default.json:10]().
    - `process:default`: Permissions related to process management [src-tauri/capabilities/default.json:11]().
    - `dialog:default`: Access to native dialogs [src-tauri/capabilities/default.json:12]().
    - `global-shortcut:allow-is-registered`, `global-shortcut:allow-register`, `global-shortcut:allow-unregister`, `global-shortcut:allow-unregister-all`: Granular control over global shortcut management [src-tauri/capabilities/default.json:13-16]().
    - `macos-permissions:default`: Specific permissions for macOS, related to accessibility and microphone access [src-tauri/capabilities/default.json:17]().
    - `fs:read-files`, `fs:allow-resource-read-recursive`: File system read access, particularly for resources [src-tauri/capabilities/default.json:18-19]().
    - `fs:scope`: Defines a specific scope for file system access, allowing read/write within the application's data directory (`$APPDATA`) [src-tauri/capabilities/default.json:20-23]().

Sources: [src-tauri/capabilities/default.json:1-25]()

## Bundle and Platform Configuration

The `bundle` section controls how the application is packaged for distribution.

### Resource Management
Handy includes the `resources/**/*` directory in the bundle [src-tauri/tauri.conf.json:30](). This directory typically contains bundled model files or default configuration assets.

### Platform-Specific Settings

| Platform | Key Configuration Features |
|----------|----------------------------|
| **macOS** | Hardened runtime enabled; uses `Entitlements.plist` for microphone access; minimum version 10.15 [src-tauri/tauri.conf.json:39-45](). |
| **Linux** | Defines `libgtk-layer-shell0`, `libopenblas0`, and `libssl3` as `.deb` dependencies for the overlay and transcription systems [src-tauri/tauri.conf.json:48-52](). Bundles `transcribe-libs` to `/usr/lib/Handy` [src-tauri/tauri.conf.json:54](). |
| **Windows** | Configures `signCommand` for Azure Trusted Signing using `trusted-signing-cli` [src-tauri/tauri.conf.json:77](); uses a custom NSIS installer template [src-tauri/tauri.conf.json:78-81](). |

Sources: [src-tauri/tauri.conf.json:26-83]()

## Updater Configuration

The updater plugin is configured to check for releases on GitHub:

```json
{
  "plugins": {
    "updater": {
      "pubkey": "dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEJBQjcyMDk1MjA2NjAxRjkKUldUNUFXWWdsU0MzdXRRZi8zYzhqV2FaNUVDbDd2Rk5VM1IvWWowVXdmRFNKQ1BrMXF5RFFsLy8K",
      "endpoints": [
        "https://github.com/cjpais/Handy/releases/latest/download/latest.json"
      ]
    }
  }
}
```

- **`pubkey`**: The Minisign public key used to verify the integrity of update artifacts [src-tauri/tauri.conf.json:86]().
- **`endpoints`**: Points to the `latest.json` file generated during the CI build process [src-tauri/tauri.conf.json:87-90]().

Sources: [src-tauri/tauri.conf.json:84-91]()

## Data Flow: Configuration to Runtime

The following diagram illustrates how the `tauri.conf.json` settings and `Cargo.toml` features manifest as active system components.

**Configuration to Entity Mapping**
```mermaid
graph LR
    subgraph "Configuration_Space"
        TConf["tauri.conf.json"]
        CToml["Cargo.toml"]
        CapDesk["capabilities/desktop.json"]
        CapDefault["capabilities/default.json"]
    end

    subgraph "Code_Entity_Space"
        TApp["tauri::App"]
        Overlay["RecordingOverlayPanel"]
        UpdaterPlugin["tauri_plugin_updater"]
        GSPlugin["tauri_plugin_global_shortcut"]
        FSPlugin["tauri_plugin_fs"]
        StorePlugin["tauri_plugin_store"]
    end

    TConf -- "identifier: com.pais.handy" --> TApp
    TConf -- "pubkey / endpoints" --> UpdaterPlugin
    CToml -- "feature: macos-private-api" --> TApp
    CToml -- "feature: tray-icon" --> TApp
    TConf -- "macOSPrivateApi: true" --> Overlay
    CToml -- "tauri-nspanel dependency" --> Overlay
    CapDesk -- "global-shortcut:default" --> GSPlugin
    CapDefault -- "fs:read-files, fs:scope" --> FSPlugin
    CapDefault -- "store:default" --> StorePlugin
```

Sources: [src-tauri/tauri.conf.json:5, 13, 86](), [src-tauri/Cargo.toml:32-37, 161](), [src-tauri/capabilities/desktop.json:7](), [src-tauri/capabilities/default.json:9-10, 14-23]()

## Configuration Dependencies

The configuration relies on specific features and plugins defined in `Cargo.toml` and `package.json`:

| Feature/Plugin | Backend Dependency (Cargo.toml) | Frontend Dependency (package.json) | Purpose |
|----------------|--------------------------------|-----------------------------------|---------|
| **Tray Icon** | `tauri = { features = ["tray-icon"] }` [src-tauri/Cargo.toml:35]() | N/A | Enables the system tray menu. |
| **Store** | `tauri-plugin-store` [src-tauri/Cargo.toml:40]() | `@tauri-apps/plugin-store` [package.json:41]() | Persistent JSON storage for settings. |
| **Permissions** | `tauri-plugin-macos-permissions` [src-tauri/Cargo.toml:43]() | `tauri-plugin-macos-permissions-api` [package.json:52]() | Handles macOS-specific permission prompts. |
| **Vulkan/Metal** | `transcribe-cpp = { features = [...] }` [src-tauri/Cargo.toml:82, 140, 154]() | N/A | Enables GPU acceleration based on target OS. |
| **Updater** | `tauri-plugin-updater` [src-tauri/Cargo.toml:103]() | `@tauri-apps/plugin-updater` [package.json:42]() | Enables self-update functionality. |
| **Autostart** | `tauri-plugin-autostart` [src-tauri/Cargo.toml:100]() | `@tauri-apps/plugin-autostart` [package.json:32]() | Allows app to start on login. |
| **Clipboard Manager** | `tauri-plugin-clipboard-manager` [src-tauri/Cargo.toml:42]() | `@tauri-apps/plugin-clipboard-manager` [package.json:33]() | Manages clipboard interactions. |
| **Dialog** | `tauri-plugin-dialog` [src-tauri/Cargo.toml:91]() | `@tauri-apps/plugin-dialog` [package.json:34]() | Provides native dialogs. |
| **FS** | `tauri-plugin-fs` [src-tauri/Cargo.toml:46]() | `@tauri-apps/plugin-fs` [package.json:35]() | File system access. |
| **Global Shortcut** | `tauri-plugin-global-shortcut` [src-tauri/Cargo.toml:101]() | `@tauri-apps/plugin-global-shortcut` [package.json:36]() | Registers global keyboard shortcuts. |
| **Opener** | `tauri-plugin-opener` [src-tauri/Cargo.toml:39]() | `@tauri-apps/plugin-opener` [package.json:37]() | Opens files and URLs with default applications. |
| **OS** | `tauri-plugin-os` [src-tauri/Cargo.toml:41]() | `@tauri-apps/plugin-os` [package.json:38]() | Provides OS-specific information. |
| **Process** | `tauri-plugin-process` [src-tauri/Cargo.toml:44]() | `@tauri-apps/plugin-process` [package.json:39]() | Process management utilities. |

Sources: [src-tauri/Cargo.toml:31-171](), [package.json:28-55]()

---

# Page: Application Settings

# Application Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/resources/default_settings.json](src-tauri/resources/default_settings.json)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/components/settings/AppDataDirectory.tsx](src/components/settings/AppDataDirectory.tsx)
- [src/components/settings/debug/LogDirectory.tsx](src/components/settings/debug/LogDirectory.tsx)
- [src/components/settings/debug/LogLevelSelector.tsx](src/components/settings/debug/LogLevelSelector.tsx)
- [src/components/ui/PathDisplay.tsx](src/components/ui/PathDisplay.tsx)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



This page provides a complete reference for all user-configurable settings in Handy. It documents the `AppSettings` struct, enum types, default values, and persistence mechanisms. For information about how settings are managed in the frontend state or how setting changes are synchronized, see [Settings System](#5.1).

## Overview

Application settings in Handy are stored in a JSON file managed by `tauri-plugin-store` and accessed through the `AppSettings` struct defined in [src-tauri/src/settings.rs:245-318](). Settings include global shortcuts, audio configuration, transcription preferences, post-processing options, and debugging controls. The backend serves as the source of truth, with the frontend maintaining a synchronized copy via Zustand state management in `useSettingsStore` [src/stores/settingsStore.ts:12-65]().

Sources: [src-tauri/src/settings.rs:1-740](), [src/stores/settingsStore.ts:1-161]()

## Settings Persistence

Settings are persisted to `settings_store.json` in the application data directory using `tauri-plugin-store` [src-tauri/src/settings.rs:8-9](). The file location is managed internally by the store plugin, while the initialization logic is handled in `settings.rs`.

### Persistence Data Flow
Title: Settings Data Flow and Persistence
```mermaid
graph LR
    subgraph "Backend Persistence [src-tauri/src/settings.rs]"
        Store["tauri-plugin-store StoreExt"]
        JSON["settings_store.json (Internal Path)"]
        AppSettings["AppSettings struct"]
    end
    
    subgraph "Load/Save Functions [src-tauri/src/settings.rs]"
        LoadOrCreate["load_or_create_app_settings()"]
        GetSettings["get_settings()"]
        WriteSettings["write_settings()"]
    end
    
    subgraph "Frontend Access [src/stores/settingsStore.ts]"
        GetAppSettingsCmd["get_app_settings command"]
        ChangeSettingCmds["change_*_setting commands"]
        SettingsStore["useSettingsStore Zustand"]
    end
    
    Store -->|"reads/writes"| JSON
    LoadOrCreate -->|"uses"| Store
    GetSettings -->|"uses"| Store
    WriteSettings -->|"uses"| Store
    
    LoadOrCreate -->|"returns"| AppSettings
    GetSettings -->|"returns"| AppSettings
    WriteSettings -->|"receives"| AppSettings
    
    GetAppSettingsCmd -->|"invokes"| GetSettings
    ChangeSettingCmds -->|"invokes"| WriteSettings
    
    SettingsStore -->|"calls"| GetAppSettingsCmd
    SettingsStore -->|"calls"| ChangeSettingCmds
```
Sources: [src-tauri/src/settings.rs:497-715](), [src-tauri/src/lib.rs:47-51]()

Three primary functions manage settings persistence:

| Function | Purpose | Location |
|----------|---------|----------|
| `load_or_create_app_settings()` | Initialize settings on app startup, create defaults if missing | [src-tauri/src/settings.rs:634-683]() |
| `get_settings()` | Read current settings from store | [src-tauri/src/settings.rs:685-707]() |
| `write_settings()` | Write settings to store | [src-tauri/src/settings.rs:709-715]() |

The `ensure_post_process_defaults()` function automatically migrates settings when new post-processing providers are added, ensuring backward compatibility [src-tauri/src/settings.rs:497-534]().

Sources: [src-tauri/src/settings.rs:497-715](), [src-tauri/src/lib.rs:47-51]()

## AppSettings Structure

The `AppSettings` struct contains all user-configurable settings. Below is the technical breakdown of the entity relationships:

Title: AppSettings Code Entity Map
```mermaid
graph TB
    AppSettings["AppSettings struct [src-tauri/src/settings.rs:245-318]"]
    
    subgraph "Shortcuts and Input"
        Bindings["bindings: HashMap<String, ShortcutBinding>"]
        ShortcutActivation["shortcut_activation: ShortcutActivation"]
        HoldThreshold["hold_threshold_ms: u64"]
        KeyboardImpl["keyboard_implementation: KeyboardImplementation"]
        PasteMethod["paste_method: PasteMethod"]
        ClipboardHandling["clipboard_handling: ClipboardHandling"]
        AutoSubmit["auto_submit: bool"]
        AutoSubmitKey["auto_submit_key: AutoSubmitKey"]
        TypingTool["typing_tool: TypingTool"]
        ExternalScriptPath["external_script_path: Option<String>"]
        PasteDelayMs["paste_delay_ms: u64"]
        PasteDelayAfterMs["paste_delay_after_ms: u64"]
        ReliablePaste["reliable_paste: bool"]
        AppendTrailingSpace["append_trailing_space: bool"]
    end
    
    subgraph "Audio Pipeline"
        AudioFeedback["audio_feedback: bool"]
        AudioVolume["audio_feedback_volume: f32"]
        SoundTheme["sound_theme: SoundTheme"]
        AlwaysOnMic["always_on_microphone: bool"]
        SelectedMic["selected_microphone: Option<String>"]
        SelectedChannel["selected_channel: Option<u32>"]
        ClamshellMic["clamshell_microphone: Option<String>"]
        SelectedOutputDevice["selected_output_device: Option<String>"]
        MuteWhileRec["mute_while_recording: bool"]
        ExtraRecordingBuffer["extra_recording_buffer_ms: u32"]
        VadBackend["vad_backend: VadBackend"]
    end
    
    subgraph "Transcription Engine"
        SelectedModel["selected_model: String"]
        TranslateToEng["translate_to_english: bool"]
        SelectedLang["selected_language: String"]
        WordThreshold["word_correction_threshold: f64"]
        ModelTimeout["model_unload_timeout: ModelUnloadTimeout"]
        TranscribeAccel["transcribe_accelerator: TranscribeAcceleratorSetting"]
        TranscribeGpuDevice["transcribe_gpu_device: i32"]
        OrtAccel["ort_accelerator: OrtAcceleratorSetting"]
        CustomWords["custom_words: Vec<String>"]
    end
    
    subgraph "Post-Processing LLM"
        PPEnabled["post_process_enabled: bool"]
        PPProviderId["post_process_provider_id: String"]
        PPProviders["post_process_providers: Vec<PostProcessProvider>"]
        PPPrompts["post_process_prompts: Vec<LLMPrompt>"]
        PPSelectedPromptId["post_process_selected_prompt_id: String"]
    end

    subgraph "UI and General"
        StartHidden["start_hidden: bool"]
        AutostartEnabled["autostart_enabled: bool"]
        UpdateChecksEnabled["update_checks_enabled: bool"]
        ShowWhatsNew["show_whats_new_on_update: bool"]
        WhatsNewLastSeen["whats_new_last_seen_version: String"]
        ShowTrayIcon["show_tray_icon: bool"]
        OverlayPosition["overlay_position: OverlayPosition"]
        OverlayStyle["overlay_style: OverlayStyle"]
        Theme["theme: Theme"]
        AppLanguage["app_language: String"]
        DebugMode["debug_mode: bool"]
        LogLevel["log_level: LogLevel"]
        HistoryLimit["history_limit: u32"]
        RecordingRetention["recording_retention_period: RecordingRetentionPeriod"]
    end
    
    AppSettings --> Bindings
    AppSettings --> ShortcutActivation
    AppSettings --> HoldThreshold
    AppSettings --> KeyboardImpl
    AppSettings --> PasteMethod
    AppSettings --> ClipboardHandling
    AppSettings --> AutoSubmit
    AppSettings --> AutoSubmitKey
    AppSettings --> TypingTool
    AppSettings --> ExternalScriptPath
    AppSettings --> PasteDelayMs
    AppSettings --> PasteDelayAfterMs
    AppSettings --> ReliablePaste
    AppSettings --> AppendTrailingSpace

    AppSettings --> AudioFeedback
    AppSettings --> AudioVolume
    AppSettings --> SoundTheme
    AppSettings --> AlwaysOnMic
    AppSettings --> SelectedMic
    AppSettings --> SelectedChannel
    AppSettings --> ClamshellMic
    AppSettings --> SelectedOutputDevice
    AppSettings --> MuteWhileRec
    AppSettings --> ExtraRecordingBuffer
    AppSettings --> VadBackend

    AppSettings --> SelectedModel
    AppSettings --> TranslateToEng
    AppSettings --> SelectedLang
    AppSettings --> WordThreshold
    AppSettings --> ModelTimeout
    AppSettings --> TranscribeAccel
    AppSettings --> TranscribeGpuDevice
    AppSettings --> OrtAccel
    AppSettings --> CustomWords

    AppSettings --> PPEnabled
    AppSettings --> PPProviderId
    AppSettings --> PPProviders
    AppSettings --> PPPrompts
    AppSettings --> PPSelectedPromptId

    AppSettings --> StartHidden
    AppSettings --> AutostartEnabled
    AppSettings --> UpdateChecksEnabled
    AppSettings --> ShowWhatsNew
    AppSettings --> WhatsNewLastSeen
    AppSettings --> ShowTrayIcon
    AppSettings --> OverlayPosition
    AppSettings --> OverlayStyle
    AppSettings --> Theme
    AppSettings --> AppLanguage
    AppSettings --> DebugMode
    AppSettings --> LogLevel
    AppSettings --> HistoryLimit
    AppSettings --> RecordingRetention
```
Sources: [src-tauri/src/settings.rs:245-318](), [src/bindings.ts:706-815]()

## Setting Categories

### General and System Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `start_hidden` | `bool` | `false` | Start application in background/tray [src-tauri/src/settings.rs:254]() |
| `autostart_enabled` | `bool` | `false` | Launch application on system startup [src-tauri/src/settings.rs:255]() |
| `update_checks_enabled` | `bool` | `true` | Enable automatic update checking [src-tauri/src/settings.rs:256]() |
| `show_whats_new_on_update` | `bool` | `true` | Show "What's New" dialog after update [src-tauri/src/settings.rs:257]() |
| `whats_new_last_seen_version` | `String` | `""` | Last seen version for "What's New" dialog [src-tauri/src/settings.rs:258]() |
| `app_language` | `String` | System locale | UI language (e.g., "en", "it", "fr") [src-tauri/src/settings.rs:311]() |
| `keyboard_implementation` | `KeyboardImplementation` | Platform-specific* | Shortcut capture backend [src-tauri/src/settings.rs:313]() |
| `show_tray_icon` | `bool` | `true` | Whether to display the system tray icon [src-tauri/src/settings.rs:315]() |
| `debug_mode` | `bool` | `false` | Enables debug features and logging [src-tauri/src/settings.rs:316]() |
| `log_level` | `LogLevel` | `Info` | Minimum log level for file logging [src-tauri/src/settings.rs:317]() |
| `theme` | `Theme` | `System` | Application UI theme (Light, Dark, System) [src-tauri/src/settings.rs:312]() |

*Default keyboard implementation: `HandyKeys` on macOS/Windows, `Tauri` on Linux [src-tauri/src/settings.rs:192-199]().

Sources: [src-tauri/src/settings.rs:254-259](), [src-tauri/src/settings.rs:311-318](), [src-tauri/src/lib.rs:181-187]()

### Audio Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `audio_feedback` | `bool` | `false` | Play sounds when recording starts/stops [src-tauri/src/settings.rs:249]() |
| `audio_feedback_volume` | `f32` | `1.0` | Volume for audio feedback (0.0-1.0) [src-tauri/src/settings.rs:250]() |
| `sound_theme` | `String` | `"Marimba"` | Theme ID for UI sounds [src-tauri/src/settings.rs:251]() |
| `always_on_microphone` | `bool` | `false` | Keep mic stream open (reduces start lag) [src-tauri/src/settings.rs:262]() |
| `selected_microphone` | `Option<String>` | `None` | ID of the selected input audio device [src-tauri/src/settings.rs:263]() |
| `selected_channel` | `Option<u32>` | `None` | Selected channel index for the microphone [src-tauri/src/settings.rs:264]() |
| `clamshell_microphone` | `Option<String>` | `None` | (macOS) Microphone to use when clamshell mode is active [src-tauri/src/settings.rs:265]() |
| `selected_output_device` | `Option<String>` | `None` | ID of the selected output audio device for feedback [src-tauri/src/settings.rs:266]() |
| `mute_while_recording` | `bool` | `false` | Mute system audio during recording [src-tauri/src/settings.rs:307]() |
| `extra_recording_buffer_ms` | `u32` | `250` | Buffer added to recording to prevent cutoff [src-tauri/src/settings.rs:318]() |
| `vad_backend` | `VadBackend` | `Silero` | Voice Activity Detection backend [src-tauri/src/settings.rs:267]() |

Sources: [src-tauri/src/settings.rs:249-253](), [src-tauri/src/settings.rs:262-269](), [src-tauri/src/settings.rs:318]()

### Transcription and Hardware Acceleration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `selected_model` | `String` | `""` | Active model ID (e.g., "whisper-turbo") [src-tauri/src/settings.rs:260]() |
| `translate_to_english` | `bool` | `false` | Enable automatic translation to English [src-tauri/src/settings.rs:281]() |
| `selected_language` | `String` | `"auto"` | Language hint for transcription [src-tauri/src/settings.rs:282]() |
| `word_correction_threshold` | `f64` | `0.18` | Levenshtein distance for fuzzy matching [src-tauri/src/settings.rs:285]() |
| `model_unload_timeout` | `ModelUnloadTimeout` | `Min5` | Idle time before unloading model [src-tauri/src/settings.rs:286]() |
| `transcribe_accelerator` | `TranscribeAcceleratorSetting` | `auto` | Backend for whisper transcription (CPU/GPU) [src-tauri/src/settings.rs:271]() |
| `transcribe_gpu_device` | `i32` | `-1` | Specific GPU device index for transcription [src-tauri/src/settings.rs:272]() |
| `ort_accelerator` | `OrtAcceleratorSetting` | `auto` | ONNX Runtime accelerator (CUDA, DirectML, etc.) [src-tauri/src/settings.rs:273]() |
| `custom_words` | `Vec<String>` | `[]` | Custom words to improve transcription accuracy [src-tauri/src/settings.rs:284]() |

Sources: [src-tauri/src/settings.rs:260-286](), [src/stores/settingsStore.ts:156-170]()

### Output and Typing Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `paste_method` | `PasteMethod` | Platform-specific* | Method for text insertion (CtrlV, Direct, etc.) [src-tauri/src/settings.rs:291]() |
| `clipboard_handling` | `ClipboardHandling` | `DontModify` | Whether to copy text to clipboard [src-tauri/src/settings.rs:293]() |
| `append_trailing_space` | `bool` | `false` | Add space after pasted text [src-tauri/src/settings.rs:308]() |
| `auto_submit` | `bool` | `false` | Automatically press enter after pasting [src-tauri/src/settings.rs:292]() |
| `auto_submit_key` | `AutoSubmitKey` | `Enter` | Key to press for auto-submit [src-tauri/src/settings.rs:294]() |
| `typing_tool` | `TypingTool` | `Auto` | (Linux) Tool for direct typing (wtype, xdotool, etc.) [src-tauri/src/settings.rs:288]() |
| `external_script_path` | `Option<String>` | `None` | (Linux) Path to script for custom paste handling [src-tauri/src/settings.rs:289]() |
| `paste_delay_ms` | `u64` | `0` | Delay before pasting text [src-tauri/src/settings.rs:290]() |
| `paste_delay_after_ms` | `u64` | `0` | Delay after pasting text [src-tauri/src/settings.rs:290]() |
| `reliable_paste` | `bool` | `false` | Use a more reliable (but slower) paste method [src-tauri/src/settings.rs:290]() |

*Default paste method: `CtrlV` on macOS/Windows, `Direct` on Linux [src-tauri/src/settings.rs:201-209]().

Sources: [src-tauri/src/settings.rs:288-294](), [src-tauri/src/settings.rs:201-209]()

### Post-Processing (AI Refinement)

Title: Post-Processing Provider Logic
```mermaid
graph TB
    subgraph "Provider Configuration [src-tauri/src/settings.rs]"
        PPEnabled["post_process_enabled bool"]
        PPProviderId["post_process_provider_id String"]
    end
    
    subgraph "Provider Registry"
        PPProviders["post_process_providers Vec<PostProcessProvider>"]
        AI_Apple["Apple Intelligence APPLE_INTELLIGENCE_PROVIDER_ID"]
        AI_OpenAI["OpenAI"]
        AI_Custom["Custom Ollama / LM Studio"]
    end
    
    subgraph "Prompt System"
        PPPrompts["post_process_prompts Vec<LLMPrompt>"]
        SelectedPrompt["post_process_selected_prompt_id"]
    end
    
    PPEnabled -->|"if true"| PPProviderId
    PPProviderId -->|"maps to"| PPProviders
    PPProviders --> AI_Apple
    PPProviders --> AI_OpenAI
    PPProviders --> AI_Custom
    PPPrompts -->|"contains"| Default["Improve Transcriptions"]
```
Sources: [src-tauri/src/settings.rs:294-308](), [src-tauri/src/settings.rs:397-495]()

Handy includes several built-in providers, including `apple_intelligence` for macOS ARM64 users [src-tauri/src/settings.rs:10-11]().

Sources: [src-tauri/src/settings.rs:294-308](), [src-tauri/src/settings.rs:397-495]()

### History and Overlay

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `history_limit` | `u32` | `100` | Maximum number of transcription history entries [src-tauri/src/settings.rs:309]() |
| `recording_retention_period` | `RecordingRetentionPeriod` | `PreserveLimit` | How long to keep audio recordings [src-tauri/src/settings.rs:310]() |
| `overlay_position` | `OverlayPosition` | Platform-specific* | Position of the recording overlay [src-tauri/src/settings.rs:305]() |
| `overlay_style` | `OverlayStyle` | `Minimal` | Style of the recording overlay (None, Minimal, Live) [src-tauri/src/settings.rs:306]() |

*Default overlay position: `Bottom` on macOS/Windows, `Top` on Linux [src-tauri/src/settings.rs:538-609]().

Sources: [src-tauri/src/settings.rs:305-310]()

## Enum Reference

### ModelUnloadTimeout
Defines the duration the `TranscriptionManager` keeps a model in VRAM/RAM after the last transcription [src-tauri/src/settings.rs:133-146]().

| Variant | Minutes |
|---------|---------|
| `Never` | None |
| `Immediately` | 0 |
| `Min2` | 2 |
| `Min5` | 5 (Default) |
| `Min10` | 10 |
| `Min15` | 15 |
| `Hour1` | 60 |
| `Sec15` | 0.25 (Debug only) |

Sources: [src-tauri/src/settings.rs:133-146]()

### LogLevel
Handy uses a custom deserializer to support legacy numeric levels (1-5) and modern string levels ("trace", "debug", etc.) [src-tauri/src/settings.rs:24-65]().

| String | Numeric (Legacy) | Rust Log Level |
|--------|------------------|----------------|
| `trace`| 1                | `Trace`        |
| `debug`| 2                | `Debug`        |
| `info` | 3                | `Info`         |
| `warn` | 4                | `Warn`         |
| `error`| 5                | `Error`        |

Sources: [src-tauri/src/settings.rs:13-21](), [src-tauri/src/settings.rs:68-78]()

### KeyboardImplementation
Determines which backend is used for capturing global shortcuts [src-tauri/src/settings.rs:187-190]().

| Variant | Backend | Platform Usage |
|---------|---------|----------------|
| `Tauri` | `tauri-plugin-global-shortcut` | Linux (Default) |
| `HandyKeys` | Native `handy-keys` crate | macOS, Windows (Default) |

Sources: [src-tauri/src/settings.rs:187-199](), [src-tauri/src/shortcut/mod.rs:33-56]()

### OverlayPosition
Defines where the recording overlay window appears on the screen [src-tauri/src/settings.rs:110-120]().

| Variant | Description |
|---------|-------------|
| `Top` | Overlay appears at the top of the screen. |
| `Bottom` | Overlay appears at the bottom of the screen. |

Sources: [src-tauri/src/settings.rs:110-120]()

### OverlayStyle
Controls the visual style and verbosity of the recording overlay [src-tauri/src/settings.rs:126-132]().

| Variant | Description |
|---------|-------------|
| `None` | Overlay is hidden. |
| `Minimal` | Displays a small pill-shaped indicator. |
| `Live` | Displays the pill and a panel showing live transcription text. |

Sources: [src-tauri/src/settings.rs:126-132]()

### PasteMethod
Specifies the technique used to insert transcribed text into other applications [src-tauri/src/settings.rs:149-157]().

| Variant | Description |
|---------|-------------|
| `CtrlV` | Uses Ctrl+V (or Cmd+V) to paste from clipboard. |
| `Direct` | Simulates direct keyboard typing. |
| `None` | No text insertion. |
| `ShiftInsert` | Uses Shift+Insert to paste. |
| `CtrlShiftV` | Uses Ctrl+Shift+V to paste. |
| `ExternalScript` | Uses a user-defined external script for pasting. |

Sources: [src-tauri/src/settings.rs:149-157]()

### ShortcutActivation
Determines how the transcribe shortcut key behaves [src-tauri/src/settings.rs:160-172]().

| Variant | Description |
|---------|-------------|
| `Toggle` | Press to start recording, press again to stop. |
| `PushToTalk` | Hold the key to record, release to stop. |
| `HoldOrToggle` | (Default) Hold to record, release to stop; tap to toggle recording. |

Sources: [src-tauri/src/settings.rs:160-172]()

### ClipboardHandling
Controls how the clipboard is used during transcription output [src-tauri/src/settings.rs:176-180]().

| Variant | Description |
|---------|-------------|
| `DontModify` | (Default) Clipboard content is not changed. |
| `CopyToClipboard` | Transcribed text is copied to the clipboard. |

Sources: [src-tauri/src/settings.rs:176-180]()

### AutoSubmitKey
Specifies which key is simulated after auto-submitting transcribed text [src-tauri/src/settings.rs:183-189]().

| Variant | Description |
|---------|-------------|
| `Enter` | (Default) Simulates the Enter key. |
| `CtrlEnter` | Simulates Ctrl+Enter. |
| `CmdEnter` | Simulates Cmd+Enter. |

Sources: [src-tauri/src/settings.rs:183-189]()

### RecordingRetentionPeriod
Defines the policy for how long audio recordings are kept in history [src-tauri/src/settings.rs:192-199]().

| Variant | Description |
|---------|-------------|
| `Never` | Recordings are never saved. |
| `PreserveLimit` | Recordings are kept as long as they fit within the history limit. |
| `Days3` | Recordings are kept for 3 days. |
| `Weeks2` | Recordings are kept for 2 weeks. |
| `Months3` | Recordings are kept for 3 months. |

Sources: [src-tauri/src/settings.rs:192-199]()

## Platform-Specific Defaults

The `get_default_settings()` function dynamically calculates defaults based on the compilation target [src-tauri/src/settings.rs:538-609]():

| Setting | macOS | Windows | Linux |
|---------|-------|---------|-------|
| `bindings["transcribe"]` | `alt+space` | `ctrl+space` | `ctrl+space` |
| `paste_method` | `CtrlV` | `CtrlV` | `Direct` |
| `overlay_position` | `Bottom` | `Bottom` | `Top` |
| `keyboard_implementation` | `HandyKeys` | `HandyKeys` | `Tauri` |

Sources: [src-tauri/src/settings.rs:538-609](), [src-tauri/resources/default_settings.json:1-12]()

## Validation and Migration

The system performs automatic migration of `PostProcessProvider` objects during startup to ensure users always have the latest default providers without losing their custom API keys [src-tauri/src/settings.rs:497-534]().

### Migration Process
1. **Load**: `load_or_create_app_settings` reads the JSON store [src-tauri/src/settings.rs:634-640]().
2. **Merge**: `ensure_post_process_defaults` iterates through internal defaults.
3. **Update**: If a provider is missing or has an empty model ID, it is updated in the user's `AppSettings` [src-tauri/src/settings.rs:504-530]().
4. **Persist**: If changes occurred, `write_settings` is called immediately [src-tauri/src/settings.rs:679-681]().

Sources: [src-tauri/src/settings.rs:497-534](), [src-tauri/src/settings.rs:634-683]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nix/bun-lock-hash](.nix/bun-lock-hash)
- [.nix/bun.nix](.nix/bun.nix)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)

</details>



This page provides a comprehensive reference of all frontend and backend dependencies used in Handy, including Tauri plugins, development tools, and platform-specific libraries. For configuration of these dependencies, see [src-tauri/tauri.conf.json:1-92]() and [9.1 Tauri Configuration](). For how settings integrate with Tauri plugins, see [9.2 Application Settings]().

---

## Frontend Dependencies Overview

Handy's frontend is built with React and TypeScript, managed through the Bun package manager. Dependencies are defined in `package.json` [package.json:1-73]() and locked in `bun.lock` [bun.lock:1-34]().

### Dependency Categories

Tauri's architecture separates the UI (Frontend) from the System (Backend), reflected in the dependency structure.

```mermaid
graph TB
    subgraph "Frontend_Runtime"["Runtime Dependencies"]
        Core["React Ecosystem<br/>react, react-dom"]
        Tauri["Tauri Plugins<br/>@tauri-apps/*"]
        State["State Management<br/>zustand, immer"]
        UI["UI Libraries<br/>lucide-react, react-select, react-markdown"]
        Style["Styling<br/>tailwindcss, @tailwindcss/vite"]
        I18n["Internationalization<br/>i18next, react-i18next"]
        Utils["Utilities<br/>zod, @handy-computer/models"]
    end
    
    subgraph "Frontend_Dev"["Development Dependencies"]
        Build["Build Tools<br/>vite, @vitejs/plugin-react"]
        TS["TypeScript<br/>typescript, @types/*"]
        Quality["Code Quality<br/>eslint, prettier"]
        Test["Testing<br/>@playwright/test"]
        CLI["Tauri CLI<br/>@tauri-apps/cli"]
    end
```

Sources: [package.json:28-55](), [package.json:56-72]()

---

## Frontend Runtime Dependencies

### React and Core Framework

Handy utilizes React 18 for the user interface, alongside modern build plugins and styling engines [package.json:28-55]().

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | ^18.3.1 | Core UI library [package.json:46]() |
| `react-dom` | ^18.3.1 | DOM rendering [package.json:47]() |
| `@vitejs/plugin-react` | ^4.7.0 | Vite integration for React [package.json:65]() |
| `tailwindcss` | ^4.1.16 | Utility-first CSS styling framework [package.json:51]() |
| `@tailwindcss/vite` | ^4.1.16 | Vite plugin for Tailwind CSS v4 [package.json:30]() |

Sources: [package.json:30](), [package.json:46-47](), [package.json:51](), [package.json:65]()

### Tauri Integration

Handy leverages the Tauri v2 plugin ecosystem to access native system features through a secure IPC bridge.

```mermaid
graph LR
    API["@tauri-apps/api<br/>IPC Bridge"]
    
    API --> Store["plugin-store<br/>Settings Storage"]
    API --> Shortcut["plugin-global-shortcut<br/>Keyboard Bindings"]
    API --> FS["plugin-fs<br/>File System"]
    API --> OS["plugin-os<br/>Platform Info"]
    API --> Dialog["plugin-dialog<br/>Native Dialogs"]
    API --> Clipboard["plugin-clipboard-manager<br/>Clipboard Ops"]
    API --> Autostart["plugin-autostart<br/>Boot Launch"]
    API --> Updater["plugin-updater<br/>Auto-Updates"]
    API --> Opener["plugin-opener<br/>Shell Integration"]
    API --> Process["plugin-process<br/>Lifecycle Management"]
    API --> SQL["plugin-sql<br/>Database Access"]
    API --> MacOS["tauri-plugin-macos-permissions-api<br/>Permission Checks"]
```

**Core Tauri Packages:**

| Package | Version | Purpose |
|---------|---------|---------|
| `@tauri-apps/api` | ^2.11.0 | IPC communication and event listening [package.json:31]() |
| `@tauri-apps/plugin-store` | ~2.4.1 | Persistent key-value storage for application settings [package.json:41]() |
| `@tauri-apps/plugin-global-shortcut` | ~2.3.2 | System-wide hotkey registration for transcription [package.json:36]() |
| `@tauri-apps/plugin-fs` | ~2.4.4 | Sandboxed file system access for model management [package.json:35]() |
| `@tauri-apps/plugin-os` | ~2.3.2 | Platform detection used for CSS scoping [package.json:38]() |
| `@tauri-apps/plugin-dialog` | ~2.6 | Native file and folder pickers [package.json:34]() |
| `@tauri-apps/plugin-clipboard-manager` | ~2.3.2 | Clipboard operations for transcript insertion [package.json:33]() |
| `@tauri-apps/plugin-autostart` | ~2.5.1 | Configuring the app to launch on system boot [package.json:32]() |
| `@tauri-apps/plugin-updater` | ~2.10.1 | Built-in update mechanism [package.json:42]() |
| `@tauri-apps/plugin-opener` | ^2.5.2 | Opening external URLs and file paths [package.json:37]() |
| `@tauri-apps/plugin-process` | ~2.3.1 | Managing application lifecycle and restarts [package.json:39]() |
| `@tauri-apps/plugin-sql` | ~2.3.1 | SQLite frontend access for history queries [package.json:40]() |
| `tauri-plugin-macos-permissions-api` | 2.3.0 | macOS-specific permission checks (Mic/Accessibility) [package.json:52]() |

Sources: [package.json:31-42](), [package.json:52]()

### State and Utilities

| Package | Version | Purpose |
|---------|---------|---------|
| `zustand` | ^5.0.8 | State management for settings and stores [package.json:54]() |
| `immer` | ^11.1.3 | Simplifying immutable state updates in stores [package.json:44]() |
| `zod` | ^3.25.76 | Runtime schema validation for settings and events [package.json:53]() |
| `i18next` | ^25.7.2 | Internationalization core framework [package.json:43]() |
| `react-i18next` | ^16.4.1 | React bindings for translation hooks [package.json:48]() |
| `lucide-react` | ^0.542.0 | Icon set for UI components [package.json:45]() |
| `react-markdown` | ^10.1.0 | Renders Markdown content, used for release notes [package.json:49]() |
| `react-select` | ^5.8.0 | Advanced select dropdown primitives [package.json:50]() |
| `@handy-computer/models` | 0.2.3 | Shared model catalog metadata definitions [package.json:29]() |

Sources: [package.json:29-54]()

---

## Backend Dependencies Overview

Handy's backend is written in Rust, providing high-performance audio processing and ML inference. Dependencies are defined in `src-tauri/Cargo.toml` [src-tauri/Cargo.toml:1-171]() and locked in `src-tauri/Cargo.lock` [src-tauri/Cargo.lock:1-244]().

### Dependency Categories

```mermaid
graph TB
    subgraph "Backend_Core"["Core Framework"]
        Tauri["tauri 2.11.5<br/>App Framework"]
        Plugins["Tauri Plugins<br/>Official & Custom"]
    end
    
    subgraph "Audio_Stack"["Audio Stack"]
        Recorder["handy-recorder<br/>Mic Capture"]
        Earshot["earshot 1.2.2<br/>VAD & Audio"]
        Rodio["rodio 0.23.0<br/>Playback"]
        Rubato["rubato 5<br/>Resampling"]
        Symphonia["symphonia 0.5.5<br/>File Decoding"]
    end
    
    subgraph "ML_Engine"["Transcription System"]
        TransCPP["transcribe-cpp 0.4.0<br/>Whisper GGUF / Native"]
        HfHub["hf-hub<br/>Model Downloads"]
    end
    
    subgraph "Data_Layer"["Data & Storage"]
        Rusqlite["rusqlite 0.37<br/>SQLite Storage"]
        Migration["rusqlite_migration 2.3<br/>Migrations"]
    end
```

Sources: [src-tauri/Cargo.toml:27-94]()

---

## Backend Core Dependencies

### Tauri Framework and Plugins

| Package | Version | Purpose |
|---------|---------|---------|
| `tauri` | 2.11.5 | Core Rust framework with asset protocol, tray, and private APIs [src-tauri/Cargo.toml:32-37]() |
| `tauri-plugin-log` | 2.7.1 | Unified logging plugin [src-tauri/Cargo.toml:38]() |
| `tauri-plugin-opener` | 2.5.2 | Opens URLs and files using the default system application [src-tauri/Cargo.toml:39]() |
| `tauri-plugin-store` | 2.4.1 | Backend settings persistence [src-tauri/Cargo.toml:40]() |
| `tauri-plugin-os` | 2.3.2 | Provides OS-specific information [src-tauri/Cargo.toml:41]() |
| `tauri-plugin-clipboard-manager` | 2.3.2 | Manages clipboard operations [src-tauri/Cargo.toml:42]() |
| `tauri-plugin-macos-permissions` | 2.3.0 | Native macOS permission management logic [src-tauri/Cargo.toml:43]() |
| `tauri-plugin-process` | 2.3.1 | Manages application processes [src-tauri/Cargo.toml:44]() |
| `rusqlite_migration` | 2.3 | SQLite database migration management [src-tauri/Cargo.toml:45]() |
| `tauri-plugin-fs` | 2.4.4 | Provides file system access [src-tauri/Cargo.toml:46]() |
| `tauri-plugin-dialog` | 2.6 | Provides native dialogs [src-tauri/Cargo.toml:91]() |
| `tauri-plugin-autostart` | 2.5.1 | Platform-agnostic autostart implementation [src-tauri/Cargo.toml:100]() |
| `tauri-plugin-global-shortcut` | 2.3.1 | Backend hotkey event handling [src-tauri/Cargo.toml:101]() |
| `tauri-plugin-single-instance` | 2.3.2 | Ensuring only one Handy process runs [src-tauri/Cargo.toml:102]() |
| `tauri-plugin-updater` | 2.10.1 | Backend logic for update checks and installation [src-tauri/Cargo.toml:103]() |

Sources: [src-tauri/Cargo.toml:32-46](), [src-tauri/Cargo.toml:91](), [src-tauri/Cargo.toml:100-103]()

---

## Audio and Transcription Dependencies

### Transcription Engine and Audio Stack

Handy utilizes `transcribe-cpp` for GGUF/Whisper native model inference, coupled with `handy-recorder` and `earshot` for capture and VAD processing.

| Package | Version | Purpose |
|---------|---------|---------|
| `transcribe-cpp` | 0.4.0 | Whisper native backend with GGUF/ggml support [src-tauri/Cargo.toml:82-84]() |
| `handy-recorder` | 0.1 | Microphone capture and stream management [src-tauri/Cargo.toml:64]() |
| `earshot` | 1.2.2 | Voice Activity Detection (VAD) and audio utility [src-tauri/Cargo.toml:55]() |
| `rodio` | 0.23.0 | Audio playback for feedback sounds (WAV, FLAC, MP3, Vorbis) [src-tauri/Cargo.toml:58]() |
| `symphonia` | 0.5.5 | Decoding files for transcription (AAC, ALAC, MP3, AIFF) [src-tauri/Cargo.toml:61]() |
| `rubato` | 5 | High-quality audio resampling to 16 kHz [src-tauri/Cargo.toml:63]() |
| `hf-hub` | git (cancellable branch) | Cancellable model downloads from HuggingFace [src-tauri/Cargo.toml:92-94]() |
| `handy-keys` | 0.3.4 | Global shortcut registration and parsing [src-tauri/Cargo.toml:85]() |
| `ferrous-opencc` | 0.2.3 | Open Chinese Convert for Simplified/Traditional conversion [src-tauri/Cargo.toml:86]() |
| `rusqlite` | 0.37 (bundled) | SQLite database storage for transcription history [src-tauri/Cargo.toml:76]() |

Sources: [src-tauri/Cargo.toml:55](), [src-tauri/Cargo.toml:58](), [src-tauri/Cargo.toml:61](), [src-tauri/Cargo.toml:63-64](), [src-tauri/Cargo.toml:76](), [src-tauri/Cargo.toml:82-86](), [src-tauri/Cargo.toml:92-94]()

---

## Platform-Specific Dependencies

Handy includes specific dependencies based on the target operating system and architecture to optimize performance and windowing.

### macOS
- `tauri-nspanel`: Integration for the non-activating, high-level overlay window [src-tauri/Cargo.toml:161]().
- `transcribe-cpp`: Configured with the `metal` feature on Apple Silicon (`aarch64`) for GPU acceleration [src-tauri/Cargo.toml:154-155](). Intel Macs (`x86_64`) default to portable CPU execution [src-tauri/Cargo.toml:157-158]().
- `objc2`, `objc2-foundation`, `objc2-app-kit`, `objc2-service-management`: Objective-C bindings for reliable paste promises on `NSPasteboard` [src-tauri/Cargo.toml:164-167]().

Sources: [src-tauri/Cargo.toml:154-167]()

### Linux
- `gtk-layer-shell`: Wayland layer shell support for overlay positioning [src-tauri/Cargo.toml:170]().
- `signal-hook`: Unix signal handling for graceful process management [src-tauri/Cargo.toml:96-97]().

Sources: [src-tauri/Cargo.toml:96-97](), [src-tauri/Cargo.toml:170]()

### Windows
- `webview2-com`: Used to reach `ICoreWebView2Settings3` through the webview's controller for disabling browser accelerator keys [src-tauri/Cargo.toml:109]().
- `windows`: Win32 API bindings for audio endpoints, COM, system memory, threading, and UI messaging [src-tauri/Cargo.toml:110-123]().
- `winreg`: Windows Registry access for configuration integration [src-tauri/Cargo.toml:124]().
- **x86_64**: `transcribe-cpp` with `vulkan` and `dynamic-backends` features for runtime ISA scoring and GPU acceleration [src-tauri/Cargo.toml:139-143]().
- **aarch64**: `transcribe-cpp` linked statically (CPU-only) to avoid external DLL signing constraints [src-tauri/Cargo.toml:145-146]().

Sources: [src-tauri/Cargo.toml:109-124](), [src-tauri/Cargo.toml:139-146]()

---

## Nix Build Environment

Handy provides a comprehensive Nix Flake configuration for reproducible builds and development sandboxes, validated via lock hashes and vendored package mappings.

| Component | Purpose |
|-----------|---------|
| `.nix/bun.nix` | Autogenerated set of Bun packages for the Nix sandbox [.nix/bun.nix:1-15]() |
| `.nix/bun-lock-hash` | Hash of the `bun.lock` file to verify Nix store consistency [.nix/bun-lock-hash:1]() |

Sources: [.nix/bun.nix:1-15](), [.nix/bun-lock-hash:1]()

---

# Page: Model Catalog Reference

# Model Catalog Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [scripts/check-model-language-coverage.ts](scripts/check-model-language-coverage.ts)
- [scripts/mirror_models.py](scripts/mirror_models.py)
- [scripts/sync-catalog.ts](scripts/sync-catalog.ts)
- [src-tauri/src/catalog/catalog.json](src-tauri/src/catalog/catalog.json)
- [src-tauri/src/catalog/mod.rs](src-tauri/src/catalog/mod.rs)
- [src-tauri/src/commands/models.rs](src-tauri/src/commands/models.rs)
- [src-tauri/src/managers/model.rs](src-tauri/src/managers/model.rs)
- [src-tauri/src/managers/model_capabilities.rs](src-tauri/src/managers/model_capabilities.rs)
- [src-tauri/src/portable.rs](src-tauri/src/portable.rs)
- [src/components/settings/LanguageSelector.tsx](src/components/settings/LanguageSelector.tsx)
- [src/components/settings/general/ModelSettingsCard.tsx](src/components/settings/general/ModelSettingsCard.tsx)
- [src/lib/constants/languages.ts](src/lib/constants/languages.ts)

</details>



This page provides a comprehensive technical reference for the **Model Catalog** system in the Handy application. It details the schema and structure of the `catalog.json` file, the supported speech-to-text engines and their model families, language coverage representation, normalization rules, synchronization scripts, and Rust backend integration.

---

## Purpose and Scope

Handy embeds an offline model catalog to manage speech-to-text models without network dependencies at runtime. This catalog:
- Lists all supported transcription models, their capabilities, and per-quantization file hashes.
- Coordinates with external package definitions (`@handy-computer/models`) via automated sync and verification scripts [scripts/sync-catalog.ts:1-43]().
- Defines normalization rules for multi-lingual speech models and maps them cleanly into frontend-facing UI primitives [src-tauri/src/managers/model.rs:66-105]().

This reference covers:
- The `catalog.json` schema version 2 format and entries [src-tauri/src/catalog/catalog.json:1-120]().
- Supported model architectures and families (`KNOWN_ARCHES`) [src-tauri/src/managers/model_capabilities.rs:29-52]().
- Language code normalization and validation scripts [scripts/check-model-language-coverage.ts:1-57]().
- Rust catalog parser implementation and data structures (`ModelDescriptor`, `CapabilityProbe`) [src-tauri/src/catalog/mod.rs:1-169]().
- Build-time synchronization and S3/R2 mirroring utilities [scripts/sync-catalog.ts:1-43](), [scripts/mirror_models.py:1-160]().

---

## 1. Model Catalog Schema (`catalog.json`)

The model catalog is synchronized from `@handy-computer/models` into `src-tauri/src/catalog/catalog.json` and compiled directly into the binary [src-tauri/src/catalog/mod.rs:1-19]().

### Top-Level Structure and Fields

The catalog JSON file adheres to schema version `2` and contains methodology configurations, benchmark defaults, and a model array [src-tauri/src/catalog/catalog.json:1-120]():
- `schema`: Integer representing the catalog format version (currently `2`) [src-tauri/src/catalog/catalog.json:2]().
- `transcribeCpp`: Pinned version string of the underlying `transcribe.cpp` engine [src-tauri/src/catalog/catalog.json:3]().
- `methodology`: Dictation timing parameters and error percentage thresholds [src-tauri/src/catalog/catalog.json:4-14]().
- `benchmarks`: Quantization, dataset split, and backend runner metadata [src-tauri/src/catalog/catalog.json:15-31]().
- `languageDetector`: Catalog ID for the spoken-language identification model (`lang-id-voxlingua107-ecapa`) [src-tauri/src/catalog/catalog.json:32]().
- `models`: Array of model definition objects [src-tauri/src/catalog/catalog.json:33]().

### Model Entry Schema

Each element in the `models` array defines a model family variant, pinned revision, license, and available quantizations [src-tauri/src/catalog/catalog.json:33-120]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | string | Stable package ID (e.g., `parakeet-unified-en-0.6b`) [src-tauri/src/catalog/catalog.json:35](). |
| `name` | string | Human-readable name [src-tauri/src/catalog/catalog.json:36](). |
| `description` | string | Editorial summary of model suitability [src-tauri/src/catalog/catalog.json:37](). |
| `repository` | string | Hugging Face repository ID [src-tauri/src/catalog/catalog.json:38](). |
| `revision` | string | Pinned commit SHA hash [src-tauri/src/catalog/catalog.json:39](). |
| `family` | string | Architecture family tag (e.g., `"parakeet"`, `"canary"`) [src-tauri/src/catalog/catalog.json:42](). |
| `parameters` | string | Parameter count label (e.g., `"618M"`) [src-tauri/src/catalog/catalog.json:43](). |
| `languages` | string[] | Supported BCP-47 language tags [src-tauri/src/catalog/catalog.json:44-46](). |
| `capabilities` | object | Flags for `streaming`, `translate`, `languageDetection`, and `timestamps` [src-tauri/src/catalog/catalog.json:47](). |
| `quant` | string | Default quantization level [src-tauri/src/catalog/catalog.json:48](). |
| `role` | string | Functional role (`asr`, `langid`, `vad`, `diarize`) [src-tauri/src/catalog/catalog.json:49](). |
| `files` | object | Map of quantization names (`F32`, `F16`, `Q8_0`, `Q4_K_M`, etc.) to file metadata (`filename`, `size`, `sha256`) [src-tauri/src/catalog/catalog.json:52-59](). |

Sources: `src-tauri/src/catalog/catalog.json:1-120`, `src-tauri/src/catalog/mod.rs:55-117`

---

## 2. Supported Engines and Model Families

Model compatibility and loader logic depend on `transcribe.cpp` recognizing specific architecture strings (`general.architecture`) parsed during header probing [src-tauri/src/managers/model_capabilities.rs:25-52]().

### Known Architectures (`KNOWN_ARCHES`)
The backend maintains an explicit list of supported model architectures that evaluate to `Compatibility::Compatible` [src-tauri/src/managers/model_capabilities.rs:29-52]():
- `"whisper"` [src-tauri/src/managers/model_capabilities.rs:30]()
- `"parakeet"` [src-tauri/src/managers/model_capabilities.rs:31]()
- `"qwen3_asr"` [src-tauri/src/managers/model_capabilities.rs:32]()
- `"voxtral"`, `"voxtral_realtime"` [src-tauri/src/managers/model_capabilities.rs:33-34]()
- `"cohere"`, `"cohere_asr"` [src-tauri/src/managers/model_capabilities.rs:35-36]()
- `"canary"`, `"canary_qwen"` [src-tauri/src/managers/model_capabilities.rs:37-38]()
- `"moonshine"`, `"moonshine_streaming"` [src-tauri/src/managers/model_capabilities.rs:39-40]()
- `"sensevoice"`, `"gigaam"`, `"granite"`, `"funasr_nano"`, etc. [src-tauri/src/managers/model_capabilities.rs:41-51]()

Sources: `src-tauri/src/managers/model_capabilities.rs:25-52`

---

## 3. Language Coverage and Normalization

Languages declared in `catalog.json` undergo canonicalization to guarantee parity between backend transcription engines and frontend selectors [src-tauri/src/managers/model.rs:66-105](), [src/lib/constants/languages.ts:1-85]().

### Normalization Rules
- **Chinese Dialects**: `zh-Hans` and `zh-Hant` map to `zh` for speech recognition routing via `recognition_language()` [src-tauri/src/managers/model.rs:68-73]().
- **Base Language Subtags**: BCP-47 region/script suffixes are stripped using `base_language()` (`en-US` → `en`) [src-tauri/src/managers/model.rs:77-79]().
- **Language Identities**: Code mappings align standard equivalents (e.g., `no` → `nb`, `tl` → `fil`, `iw` → `he`, `jw` → `jv`) via `canonical_language_code()` [src-tauri/src/managers/model.rs:83-91]().

### Language Coverage Verification
Integrity checks run during CI via `scripts/check-model-language-coverage.ts` to ensure that every catalog language maps unambiguously to a frontend language definition [scripts/check-model-language-coverage.ts:1-57](), [.github/workflows/code-quality.yml:49-57]().

Sources: `src-tauri/src/managers/model.rs:66-105`, `src/lib/constants/languages.ts:1-85`, `scripts/check-model-language-coverage.ts:1-58`, [.github/workflows/code-quality.yml:49-57]

---

## 4. Rust Catalog Module and Data Flow

The Rust backend parses `catalog.json` into static descriptors using `once_cell::sync::Lazy` [src-tauri/src/catalog/mod.rs:20-25]().

### Key Code Entities
- `CatalogRoot` & `CatalogModel`: Serde deserialization targets for raw JSON payloads [src-tauri/src/catalog/mod.rs:55-100]().
- `ModelDescriptor`: Normalized specification combining source, capabilities probe, and quantization arrays [src-tauri/src/managers/model.rs:146-164]().
- `CapabilityProbe`: Struct parsed from GGUF header metadata via `GgufHeaderProber` before download [src-tauri/src/managers/model_capabilities.rs:93-144]().

Diagram: Natural Language & Catalog Processing to Code Entities

```mermaid
flowchart TD
  CatalogJson["CatalogJson (src-tauri/src/catalog/catalog.json)"] -->|deserialize| CatalogRoot["CatalogRoot (src-tauri/src/catalog/mod.rs)"]
  CatalogRoot -->|normalize| ModelDescriptor["ModelDescriptor (src-tauri/src/managers/model.rs)"]
  ModelDescriptor -->|render_model_info| ModelInfo["ModelInfo Struct"]
  ModelInfo -->|managed state| ModelManager["ModelManager Rust Struct"]
  ModelManager -->|tauri commands| TauriCmdModels["commands::models (src-tauri/src/commands/models.rs)"]
  TauriCmds -->|consumed by| LanguageSelector["LanguageSelector (src/components/settings/LanguageSelector.tsx)"]

  subgraph "Code Entity Space"
    CatalogRoot
    ModelDescriptor
    ModelManager
    TauriCmds
    LanguageSelector
  end

  subgraph "Natural Language Space"
    CatalogJson
    ModelInfo
  end
```

Sources: `src-tauri/src/catalog/mod.rs:1-169`, `src-tauri/src/managers/model.rs:27-179`, `src-tauri/src/managers/model_capabilities.rs:93-165`

---

## 5. Catalog Synchronization and Mirror Scripts

Because Cargo-only builds do not execute Node.js installation steps, the package's catalog is explicitly synced and audited [scripts/sync-catalog.ts:1-43](), [.github/workflows/code-quality.yml:55-57]().

### Sync Script (`sync-catalog.ts`)
- Resolves `@handy-computer/models/catalog.json` and copies it to `src-tauri/src/catalog/catalog.json` [scripts/sync-catalog.ts:13-17]().
- Supports `--check` flags used in CI to fail builds if the embedded copy drifts from the pinned npm package [scripts/sync-catalog.ts:35-39]().

### Mirror Script (`mirror_models.py`)
- Pushes GGUF files to S3-compatible R2 storage (`https://blob.handy.computer`) with immutable cache controls (`public, max-age=31536000, immutable`) [scripts/mirror_models.py:60-64]().
- Validates downloaded bytes against catalog SHA-256 hashes prior to upload [scripts/mirror_models.py:127-153]().

Sources: `scripts/sync-catalog.ts:1-44`, `scripts/mirror_models.py:1-160`, [.github/workflows/code-quality.yml:49-57]

---

## 6. Model Manager Integration and Tauri Commands

Runtime model discovery, downloading, and state switching are exposed to the frontend via Tauri commands defined in `src-tauri/src/commands/models.rs` [src-tauri/src/commands/models.rs:1-185]().

### Key Tauri Commands
- `get_available_models`: Queries `ModelManager` to return all catalog entries paired with local `DiskStatus` [src-tauri/src/commands/models.rs:11-15]().
- `download_model`: Triggers resumable asynchronous downloads with event emission (`model-download-failed`) [src-tauri/src/commands/models.rs:42-63]().
- `switch_active_model`: Validates model availability, claims loading slots on `TranscriptionManager`, updates persisted settings, and eagerly or lazily loads weights [src-tauri/src/commands/models.rs:151-185]().

Diagram: Frontend Language and Model Selection Flow

```mermaid
flowchart TD
  UserSelection["User Language & Model Choice"] --> LanguageSelector["LanguageSelector.tsx (src/components/settings/LanguageSelector.tsx)"]
  LanguageSelector -->|getLanguageStatus| TauriCommands["commands::models (src-tauri/src/commands/models.rs)"]
  TauriCommands --> ModelManager["ModelManager (src-tauri/src/managers/model.rs)"]
  ModelManager --> ModelDescriptor["ModelDescriptor & DiskStatus"]
  ModelDescriptor --> CatalogStore["catalog.json (Embedded)"]

  subgraph "Code Entity Space"
    LanguageSelector
    TauriCommands
    ModelManager
    ModelDescriptor
  end

  subgraph "Natural Language & Storage Space"
    UserSelection
    CatalogStore
  end
```

Sources: `src-tauri/src/commands/models.rs:1-185`, `src-tauri/src/managers/model.rs:1-180`, `src/components/settings/LanguageSelector.tsx:1-79`

---

## Sources
- `src-tauri/src/catalog/catalog.json:1-120`
- `src-tauri/src/catalog/mod.rs:1-169`
- `src-tauri/src/managers/model.rs:27-179`
- `src-tauri/src/managers/model_capabilities.rs:25-165`
- `src-tauri/src/commands/models.rs:1-185`
- `src/components/settings/LanguageSelector.tsx:1-79`
- `src/lib/constants/languages.ts:1-85`
- `scripts/sync-catalog.ts:1-44`
- `scripts/check-model-language-coverage.ts:1-58`
- `scripts/mirror_models.py:1-160`
- `.github/workflows/code-quality.yml:49-57`

---

# Page: Glossary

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