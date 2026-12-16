# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_zh.md
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/shared/workbench.ts

</details>



yovoice is an open-source, local-first desktop audio and music creation workbench designed for macOS and Windows [README.md:32-35](). It provides a unified environment to transform text into expressive speech, cloned voices, vocal songs, and multi-track MIDI scores [README.md:34](). The system architecture integrates a Go backend service [internal/workbench/workbench.go:22-43](), a React/TypeScript web UI (`web/src`), native desktop shells, and the C++ [audio.cpp](https://github.com/0xShug0/audio.cpp) inference engine [README.md:44]().

Sources: [README.md:32-44](), [internal/workbench/workbench.go:22-43]()

## High-Level System Architecture

The following diagram maps the high-level functional components of yovoice to their corresponding codebase paths and entities.

Title: System Component Architecture Map

```mermaid
graph TD
    UI[""React Web UI (web/src)""] -->|HTTP / SSE / RPC| API[""Go HTTP & Desktop Server (internal/desktop, internal/remote)""]
    API --> WB[""Workbench Service (internal/workbench/workbench.go)""]
    WB --> ST[""SQLite Store & State (internal/store)""]
    WB --> ENG[""Audio Engine Wrapper (internal/engine)""]
    ENG --> CXX[""audio.cpp C++ Binary (audiocpp_server)""]
    WB --> SC[""Score Engine & MIDI (internal/score)""]
    WB --> LLM[""AI Provider Client (internal/llm)""]
    
    subgraph Desktop Shells
        MAC[""macOS Host (internal/desktop/darwin)""]
        WIN[""Windows Host (internal/desktop/windows)""]
    end
    
    MAC -.-> API
    WIN -.-> API
```

Sources: [internal/workbench/workbench.go:22-43](), [web/src/shared/workbench.ts:32-33]()

---

## Architecture and Process Topology

The desktop host manages the lifecycle of the `yovoice-service` Go backend, which runs as a local HTTP and RPC server [internal/workbench/workbench.go:45-74](). The web UI communicates with the backend via loopback HTTP and Server-Sent Events (SSE) for real-time task state updates and activity tracking. Audio generation and model execution are offloaded to the standalone `audiocpp_server` inference engine.

For detailed information on process supervision, data roots, authentication tokens, loopback binding, and SSE state channels, see [Architecture and Process Topology](#1.1).

Sources: [internal/workbench/workbench.go:45-74](), [internal/workbench/workbench.go:102-202]()

---

## Getting Started and Development Workflow

Local development relies on a standard Go and pnpm toolchain managed through a central `Makefile`. Developers use `make install` and `make app-run` to build dependencies and launch the workbench [README_zh.md:140-143](). Code quality and formatting are enforced via CI check pipelines and strict repository conventions outlined in development guides.

For instructions on setting up your local environment, running browser tests, and executing CI checks, see [Getting Started and Development Workflow](#1.2).

Sources: [README_zh.md:140-145](), [CHANGELOG.md:151-152]()

---

## Release History and Feature Evolution

yovoice has evolved rapidly from early single-file state management (`state.json`) toward a robust transactional SQLite store with automated backups and migration routines [CHANGELOG.md:14-23](). Recent releases added comprehensive score projects, MIDI import/export workflows, remote speech services with MCP support, and direct model downloads from Hugging Face and ModelScope [CHANGELOG.md:11-32]().

For a complete breakdown of version milestones, schema upgrades, and feature deprecations, see [Release History and Feature Evolution](#1.3).

Sources: [CHANGELOG.md:7-46]()

---

## Control and Data Flow Entity Mapping

The following diagram illustrates how user actions in the interface trace through the Go backend service to storage and execution modules.

Title: Request and Control Flow Entity Map

```mermaid
graph LR
    User[""Web UI Action""] -->|SaveDraft() / StartGeneration()| WB[""Workbench.begin() (internal/workbench/workbench.go)""]
    WB -->|Update State| ST[""Store.Update() (internal/store)""]
    WB -->|Build Inference Request| EG[""engine.BuildRequest() (internal/workbench/workbench_test.go)""]
    EG -->|Subprocess / IPC| CLI[""audiocpp_server""]
    ST -->|Persist Metadata| SQL[""SQLite DB (yovoice.db)""]
```

Sources: [internal/workbench/workbench.go:77-80](), [internal/workbench/workbench_test.go:31-74]()

---

# Page: Architecture and Process Topology

# Architecture and Process Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice-service/main.go
- desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift
- desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift
- desktop/macos/Sources/VoiceWorkbenchMac/main.swift
- desktop/windows/VoiceWorkbench/App.xaml.cs
- desktop/windows/VoiceWorkbench/LocalService.cs
- desktop/windows/VoiceWorkbench/MainWindow.xaml.cs
- internal/desktop/rpc.go
- internal/msg/msg.go
- internal/schema/schema.go
- internal/store/store.go
- internal/store/store_test.go
- internal/workbench/media.go
- web/src/features/settings/storage-settings.tsx
- web/src/shared/lib/preview-backend.ts

</details>



## Purpose and Scope
This document details the multi-process architecture and runtime topology of `yovoice`. It explains how the native desktop hosts (macOS AppKit and Windows WPF), the Go backend service (`yovoice-service`), the React TypeScript web user interface, and the audio inference engine (`audiocpp_server`) interact. It covers process lifecycles, loopback HTTP transport, secret token verification, Server-Sent Events (SSE) state synchronization, and SQLite data root resolution.

---

## 1. Multi-Process Topology and Core Components

`yovoice` runs as a decoupled local-first application comprising four distinct runtime layers:
1. **Native Desktop Host**: Manages window geometry, application menus, native file dialogs, auto-updates, and spawns the local backend process.
2. **Go Backend Service (`yovoice-service`)**: Implements application logic, data persistence via SQLite, REST/RPC routing, model management, and coordinates tasks with the inference engine.
3. **Web UI (`web`)**: A single-page React application hosted locally over HTTP and rendered inside a native WebKit (`WKWebView`) or WebView2 container.
4. **Inference Engine (`audiocpp_server`)**: A native backend server responsible for heavy tensor operations, token generation, and audio synthesis.

```mermaid
graph TD
    subgraph NativeHost["Native Desktop Host"]
        Mac["AppDelegate (VoiceWorkbenchMac)\n[desktop/macos/Sources/VoiceWorkbenchMac/main.swift:6-72]()"]
        Win["MainWindow (VoiceWorkbench)\n[desktop/windows/VoiceWorkbench/MainWindow.xaml.cs:13-60]()"]
    end

    subgraph GoService["Go Backend Service"]
        Main["run()\n[cmd/yovoice-service/main.go:28-142]()"]
        Store["Store\n[internal/store/store.go:25-81]()"]
        RPC["Call()\n[internal/desktop/rpc.go:17-48]()"]
    end

    subgraph WebUI["Web UI Container"]
        WebView["WKWebView / WebView2"]
    end

    subgraph Engine["Inference Engine"]
        Audiocpp["audiocpp_server"]
    end

    Mac -->|spawns & pipes| Main
    Win -->|spawns & pipes| Main
    Main -->|initializes| Store
    Main -->|starts HTTP listener| RPC
    WebView -->|HTTP / SSE / RPC| Main
    Main -->|subprocess / IPC| Audiocpp
```
Sources: [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:6-72](), [desktop/windows/VoiceWorkbench/MainWindow.xaml.cs:13-60](), [cmd/yovoice-service/main.go:28-142](), [internal/store/store.go:25-81](), [internal/desktop/rpc.go:17-48]()

---

## 2. Data Root Resolution and Storage Layout

The application data root dictates where SQLite state databases, audio assets, voices, downloaded models, and diagnostic logs reside. The host determines this directory through environment variables or CLI service introspection.

- **Environment Override**: If `WORKBENCH_DATA` is set, it takes precedence [`desktop/windows/VoiceWorkbench/LocalService.cs:53-56]().
- **Service Query**: The native host queries the service using the `--data-root` argument [`desktop/windows/VoiceWorkbench/LocalService.cs:59-63](), which executes `printDataRoot()` (`cmd/yovoice-service/main.go:151-157`).
- **Default Fallback**: Defaults to `~/.yovoice` or migrates legacy paths from `LocalApplicationData/VoiceWorkbench` via `--prepare-data` [`desktop/windows/VoiceWorkbench/LocalService.cs:65-106]().

```go
// Data directory structure initialized by store.New()
root/
├── yovoice.db           // SQLite transactional state database
├── yovoice.backup.db    // Periodic state backup
├── host-preferences.json // Native UI locale cache
├── voices/              // Custom cloned voice WAV files
├── outputs/             // Generated audio and character previews
├── downloads/           // Model weight downloads
├── runtime/             // Engine runtimes
├── models/              // Installed AI models
└── logs/                // Diagnostic log files
```
Sources: [desktop/windows/VoiceWorkbench/LocalService.cs:53-106](), [cmd/yovoice-service/main.go:151-157](), [internal/store/store.go:44-50]()

---

## 3. Loopback HTTP, Security Tokens, and IPC Bridge

The Go backend listens strictly on a loopback interface TCP port (`127.0.0.1:0`) assigned by the operating system (`cmd/yovoice-service/main.go:107-110`). 

- **Session Tokens**: Communication between the desktop host/web UI and the Go server requires a cryptographically secure token passed via the `WORKBENCH_TOKEN` environment variable (`cmd/yovoice-service/main.go:43-46`).
- **Cookie Authentication**: The native host injects a secure session cookie (`vw-<token-prefix>`) into the web view container to authorize incoming HTTP requests and WebSocket/SSE channels.

```mermaid
sequenceDiagram
    participant Host as Desktop Host
    participant Service as Go Server [cmd/yovoice-service/main.go]
    participant RPC as RPC Dispatcher [internal/desktop/rpc.go]
    participant Store as SQLite Store [internal/store/store.go]

    Host->>Service: HTTP POST /rpc (with WORKBENCH_TOKEN cookie)
    Service->>RPC: Call(ctx, workbench, method, data)
    RPC->>Store: Store.Update(change, persist)
    Store-->>RPC: Transaction Committed
    RPC-->>Service: JSON Result Payload
    Service-->>Host: HTTP 200 OK + SSE Broadcast State
```
Sources: [cmd/yovoice-service/main.go:43-110](), [internal/desktop/rpc.go:17-48](), [internal/store/store.go:204-252]()

---

## 4. State Synchronization and SSE Event Lifecycle

State modifications flow through transactional updates in `store.Store`. When a mutation occurs via `Store.Update()`, changes are committed to SQLite and broadcasted to all active client subscribers over Server-Sent Events (SSE).

- **Activity Settlement**: When the service boots, `settleActivity()` inspects previous running tasks (`internal/store/store.go:178-194`). Any task marked as `running` from an ungraceful shutdown is transitioned to `interrupted`.
- **Diagnostics**: Slow RPC calls exceeding 10 seconds or failures are logged through `diag.Log()` (`internal/desktop/rpc.go:20-29`).

Sources: [internal/store/store.go:178-252](), [internal/desktop/rpc.go:17-29]()

---

# Page: Getting Started and Development Workflow

# Getting Started and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/check.yml
- AGENTS.md
- Makefile
- desktop/macos/README.md
- docs/development.md
- docs/development_zh.md
- go.mod
- go.sum
- scripts/release-notes.py
- scripts/test-release-notes.py
- web/eslint.config.js
- web/pnpm-lock.yaml
- web/src/features/media/use-audio-panel.ts

</details>



## Purpose and Scope

This document details the local development setup, toolchain requirements, build and automation routines via `Makefile`, testing protocols, Continuous Integration (CI) checks, and architectural conventions enforced across the codebase. It serves as the definitive guide for developers and AI agents setting up a local development environment for `yovoice` [docs/development.md:1-5] [AGENTS.md:1-4].

---

## Prerequisites and Toolchain Environment

Building `yovoice` from source requires a specific set of toolchain versions and platform dependencies. The core service is written in Go, the frontend in TypeScript/React with `pnpm`, and packaging relies on Python utilities and native toolchains.

| Requirement | Version / Specification | Purpose |
| --- | --- | --- |
| **Node.js** | `22+` | Frontend JavaScript runtime [docs/development.md:9-9] |
| **pnpm** | `9.15.2` | Fast, disk-space-efficient package manager for `web/` [docs/development.md:9-9] |
| **Go** | `126+` (`go 1.26.0`) | Backend service compiler and runtime [docs/development.md:9-9] [go.mod:3-3] |
| **Python** | `3.12+` | Build scripts, ffmpeg converter builder, and release note validators [docs/development.md:9-9] |
| **Make** | GNU Make | Task automation via repository root `Makefile` [docs/development.md:10-12] |
| **macOS Host** | Apple Silicon, macOS 14+, Xcode CLI Tools | Native macOS builds via SwiftPM and AppKit `[desktop/macos/README.md:3-3]` |
| **Windows Host** | Windows 10/11 x64, .NET SDK 8, WebView2, MSYS2 MinGW64 | Native Windows builds via WPF/WebView2 and PowerShell scripts [docs/development.md:12-12] |

On Windows, audio tools and helper packages must be installed within the MSYS2 MinGW64 terminal [docs/development.md:14-19]:
```sh
pacman -Syu
pacman -S --needed make curl diffutils mingw-w64-x86_64-gcc mingw-w64-x86_64-python
```

Sources: `[docs/development.md:7-22]`, `[go.mod:1-11]`, `[desktop/macos/README.md:1-5]`

---

## Makefile Targets and Local Build Workflow

Task orchestration is handled by the root `[Makefile]`. Developers execute common workflows directly via `make` commands.

```
+--------------------------------------------------------------------------+
|                      Natural Language / Make Command                     |
|                   ("make install", "make app-run", etc.)                 |
+--------------------------------------------------------------------------+
                                     |
                                     v
+--------------------------------------------------------------------------+
|                        Code Entity Space Execution                       |
|  - [Makefile:10-41]() (Orchestration targets: install, dev, app-run)     |
|  - [cmd/yovoice]() (Backend entry point for CLI and local service)       |
|  - [web/] (Frontend workspace built via Vite & pnpm)                     |
|  - [scripts/desktop/]() (Platform build scripts for macOS and Windows)   |
+--------------------------------------------------------------------------+
```

### Key Make Targets

* `make install`: Installs pinned frontend dependencies using `pnpm --dir web install --frozen-lockfile` [Makefile:10-12].
* `make dev`: Launches the Vite development server for browser-only UI work at `http://127.0.0.1:5173` [Makefile:13-14] [docs/development.md:34-34].
* `make build`: Compiles the frontend application bundle into `web/dist/` [Makefile:16-17].
* `make check`: Executes both frontend verification (`check-web`) and backend code checks (`check-core`) [Makefile:19-19].
* `make app-run`: Builds the desktop application binary and launches the native runtime host (`scripts/desktop/run-macos.sh` or Windows PowerShell launcher) [Makefile:31-38]. Logs are written to `~/.yovoice/logs` [docs/development.md:32-32].
* `make cli-build`: Compiles the standalone CLI executable and compiles the bundled audio tools into `artifacts/tools/` [Makefile:50-53].

Sources: `[Makefile:1-56]`, `[docs/development.md:23-57]`

---

## Architecture Conventions and Code Layering

To maintain separation of concerns, both the frontend and backend enforce strict unidirectional dependency hierarchies. Violations are caught by automated tests or static analysis.

### Frontend Layering
Frontend source files under `web/src/` strictly follow an inward-pointing dependency rule:
`app → features → shared`
The `shared` library package is prohibited from importing any modules from `features` or `app` [docs/development.md:80-80].

### Backend Layering
The Go backend under `internal/` is partitioned into strict horizontal layers. Dependencies must only point downward [docs/development.md:81-89]:

```mermaid
graph TD
    subgraph Natural Language Space
        T["Transport Layer"]
        A["Application Layer"]
        I["Infrastructure Layer"]
        M["Model Layer"]
        L["Leaf Layer"]
    end

    subgraph Code Entity Space
        T --> T1["desktop / remote packages"]
        A --> A1["workbench package"]
        I --> I1["engine / store / download / audio packages"]
        M --> M1["schema / catalog packages"]
        L --> L1["msg / diag / platform packages"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Bridging Architectural Layers to Go Package Names*

Sources: `[docs/development.md:78-98]`, `[AGENTS.md:35-46]`

---

## Testing and Quality Assurance Framework

Local quality checks can be invoked via specific Makefile targets or direct tool execution [docs/development.md:58-65].

### Core Go Checks (`make check-core`)
1. **Formatting**: Ensures all Go files under `cmd/` and `internal/` are properly formatted via `gofmt` [Makefile:25-25].
2. **Static Analysis**: Runs `go vet ./...` to catch common code correctness issues [Makefile:26-26].
3. **Race Detection**: Executes unit tests with the Go race detector enabled: `go test -race ./...` [Makefile:27-27]. This validates that the `workbench` edit locks and concurrency models operate correctly without data races [docs/development.md:92-92].

### Frontend and Browser Tests (`make check-web`)
1. Runs linter checks via `pnpm --dir web run lint` [web/eslint.config.js:1-21].
2. Builds the frontend bundle and executes Playwright end-to-end browser tests located in `web/browser-tests/` [docs/development.md:65-65].

Sources: `[Makefile:19-28]`, `[docs/development.md:58-66]`, `[web/eslint.config.js:1-21]`

---

## Continuous Integration and Release Workflows

Automated CI checks run on every push and pull request via GitHub Actions workflow definitions in `.github/workflows/check.yml` [`.github/workflows/check.yml:1-15`].

```
+--------------------------------------------------------------------------+
|                        Natural Language / CI Stage                       |
|                   (GitHub Actions Check & Release Pipeline)              +
+--------------------------------------------------------------------------+
                                     |
                                     v
+--------------------------------------------------------------------------+
|                        Code Entity Space Execution                       |
|  - [.github/workflows/check.yml:23-35]() (Workflow matrix & runners)     |
|  - [scripts/release-notes.py:10-32]() (Changelog & version parser)       |
|  - [scripts/test-release-notes.py]() (Release note unit test suite)      |
+--------------------------------------------------------------------------+
```

### CI Pipeline Steps
* **Matrix Build**: Evaluates matrix runners across `windows-latest` (`windows-x64`) and `macos-15` (`macos-arm64`) [`.github/workflows/check.yml:25-33`].
* **Tool Setup**: Configures Node.js 22, Go via `go.mod`, pnpm, and .NET 8 (for Windows host checks) [`.github/workflows/check.yml:42-57`].
* **Validation & Testing**: Runs frozen pnpm installs, frontend linting, Go race-detector tests (`go test -race ./...`), and Swift package tests [`.github/workflows/check.yml:69-84`].
* **Caching**: Caches audio.cpp runtimes and ffmpeg archives based on configuration hashes [`.github/workflows/check.yml:85-97`].

### Release Notes and Bilingual Compliance
Starting from version `v0.1.7`, release notes extraction is strictly enforced by `[scripts/release-notes.py]` [scripts/release-notes.py:26-27]. The script ensures that:
* The specified version tag exists in `CHANGELOG.md` with a non-empty body [scripts/release-notes.py:10-24].
* The entry contains both `### English` and `### 简体中文` sections containing valid bullet points [scripts/release-notes.py:27-31].
* Pull requests and release workflows fail if either language block is missing [scripts/test-release-notes.py:25-33].

Sources: `[.github/workflows/check.yml:1-105]`, `[scripts/release-notes.py:1-48]`, `[scripts/test-release-notes.py:1-38]`

---

## AI Agent Conventions (`AGENTS.md`)

When contributing via AI coding agents or automated assistants, strict project conventions must be adhered to:
* **Frontend Component Rules**: Rely strictly on UI component libraries (e.g., Astryx design tokens and components). Avoid raw `<div>` or inline hex/pixel values; leverage design tokens (`var(--color-*)`, `var(--spacing-*)`) [AGENTS.md:18-24].
* **File Naming**: Frontend filenames must use lowercase `kebab-case` (e.g., `voice-editor.tsx`), while component and type names use `PascalCase` [AGENTS.md:38-38].
* **Language Guidelines**: Always reply in Chinese for agent interactions and use Chinese comments in code modifications when appropriate, keeping public documentation synchronized in both English and Chinese (`*.md` and `*_zh.md`) [AGENTS.md:40-40] [docs/development.md:100-100].

Sources: `[AGENTS.md:1-53]`, `[docs/development.md:100-102]`

---

# Page: Release History and Feature Evolution

# Release History and Feature Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md

</details>



## Purpose and Scope
This document records the chronological feature evolution and architectural milestones of `yovoice` as tracked in `CHANGELOG.md`. It highlights major design transitions—such as the migration from legacy JSON file persistence to transactional SQLite storage, the introduction of advanced Score and Music composition engines, the expansion into remote HTTP/MCP speech services, and the ongoing integration of diverse neural speech and music synthesis models.

Sources: `CHANGELOG.md:1-160` ()

---

## 1. Version Lineage and Core Milestones

The evolution of `yovoice` spans multiple phases, transitioning from a localized single-model desktop wrapper into a comprehensive local-first audio, speech, and music creation workbench.

```mermaid
graph TD
    subgraph "Natural Language Feature"
        NL_Init["Initial Release & Local TTS"]
        NL_Multi["Character Library & Story Dubbing"]
        NL_Remote["Remote Speech Service & MCP"]
        NL_MusicScore["Music & Score Projects"]
        NL_SQLite["SQLite Storage & Model Hub"]
    end

    subgraph "Code Entity Space"
        CE_Index["cmd/yovoice & internal/catalog"]
        CE_Workbench["internal/workbench"]
        CE_Remote["internal/remote/api.go & mcp.go"]
        CE_Score["internal/score & features/score"]
        CE_SQLite["internal/workbench/store.go"]
    end

    NL_Init --> CE_Index
    NL_Multi --> CE_Workbench
    NL_Remote --> CE_Remote
    NL_MusicScore --> CE_Score
    NL_SQLite --> CE_SQLite

    classDef default stroke:#333,fill:none;
```
*Diagram 1: Mapping high-level product evolution milestones to underlying Go package implementations.*

Sources: `CHANGELOG.md:1-160` ()

---

## 2. Deep-Dive: Key Architectural Evolutions

### Storage Subsystem: From `state.json` to Transactional SQLite
* **Milestone (`v0.2.1`)**: Projects, voices, models, and application settings were migrated from flat JSON files (`state.json`) to a fully transactional SQLite storage layer (`CHANGELOG.md:14-14` ()).
* **Implementation Details**: The new storage backend supports automated backups, fallback migration routines from legacy `state.json` formats, storage directory relocation, data recovery safeguards, and lifecycle cleanup routines (`CHANGELOG.md:14-14` ()).
* **Data Flow**: When the application initializes, storage managers inspect the data root, verify schema integrity, execute pending migrations, and open transaction-safe handles for read/write operations across workbench components.

```mermaid
sequenceDiagram
    participant App as "yovoice-service"
    participant Store as "StoreManager"
    participant Legacy as "state.json"
    participant DB as "SQLiteDatabase"

    App->>Store: Initialize Storage
    Store->>DB: Check Existing DB File
    alt DB Exists
        Store->>DB: Open Transactional Connection
    else Legacy state.json Exists
        Store->>Legacy: Read Flat JSON
        Store->>DB: Migrate Schema & Records
        Store->>Legacy: Archive/Backup Legacy File
    end
    DB-->>Store: Ready
    Store-->>App: Storage Online
```
*Diagram 2: Storage initialization and legacy `state.json` migration data flow.*

Sources: `CHANGELOG.md:7-26` (), `CHANGELOG.md:14-14` ()

### Composition Engines: Music and Score Projects
* **Milestone (`v0.2.0`)**: Introduced dedicated Music projects powered by ACE-Step 1.5 Turbo / XL Turbo or YuE2 3B (`CHANGELOG.md:31-31` ()), and Score projects supporting MIDI import/export, General MIDI sound font rendering, and programmatic arrangement (`CHANGELOG.md:32-32` ()).
* **Code Integration**:
  * Score manipulation and General MIDI sound font rendering are handled via `internal/score` (`CHANGELOG.md:32-32` ()).
  * The CLI exposes score operations via `yovoice score render|midi|from-midi` (`CHANGELOG.md:32-32` ()).
  * Remote and agent capabilities expose the `render_score` MCP tool (`CHANGELOG.md:32-32` ()).

Sources: `CHANGELOG.md:27-46` ()

### Remote Speech Service and MCP Integration
* **Milestone (`v0.1.7`)**: Added remote speech service capabilities featuring standard HTTP APIs and Model Context Protocol (MCP) support (`CHANGELOG.md:51-51` ()).
* **Capabilities**: Task submission, status querying, cancellation, and audio artifact downloads protected by authentication, retry deduplication, and configurable execution timeouts (`CHANGELOG.md:51-51` ()). Designed for integration with AI coding assistants via `skills/yovoice` (`CHANGELOG.md:58-58` ()).

Sources: `CHANGELOG.md:47-60` ()

### Model Ecosystem and Runtime Additions
* **Evolution**: Across releases `v0.1.0` through `v0.2.1`, the inference engine (`audio.cpp`) and model catalog expanded rapidly:
  * *v0.1.0*: IndexTTS 2.0 / 2.5 (`CHANGELOG.md:156-156` ()).
  * *v0.1.1*: VoxCPM2 Q8 / BF16 with voice design and cloning (`CHANGELOG.md:139-139` ()).
  * *v0.1.2*: OmniVoice and Qwen3-TTS (`CHANGELOG.md:124-124` ()).
  * *v0.1.4*: Kokoro official Q8 and BF16 model variants (`CHANGELOG.md:97-97` ()).
  * *v0.2.1*: Direct Kokoro-82M 1.1-zh downloads from Hugging Face / ModelScope and Breeze TTS 2 integration (`CHANGELOG.md:11-16` ()).

Sources: `CHANGELOG.md:7-160` ()

---

# Page: Go Backend Service

# Go Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice-service/main.go
- desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift
- desktop/windows/VoiceWorkbench/App.xaml.cs
- internal/msg/msg.go
- internal/store/store.go
- internal/store/store_test.go
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/shared/workbench.ts

</details>



The Go backend service (`yovoice-service`) provides the core application logic, state management, audio generation pipelines, and local API coordination for yovoice. Implemented within the `cmd/` and `internal/` packages, it runs as a local background service supervised by the desktop native hosts or CLI commands, communicating state changes through SQLite-backed storage and Server-Sent Events (SSE).

For a complete breakdown of the backend packages, see the child pages below:
- [Workbench Service Core](#2.1)
- [Models, Catalog and Runtimes](#2.2)
- [AI Provider Integration](#2.3)
- [Score Engine and MIDI](#2.4)

---

## Architecture and Control Flow

The backend coordinates concurrent activities, handles data durability through SQLite, and manages lifecycle operations for inference engines and models.

```mermaid
graph TD
    sub5["Desktop Host / CLI"] -->|"HTTP / SSE"| sub4["desktop.Server"]
    sub4 -->|"RPC / Commands"| sub1["workbench.Workbench"]
    sub1 -->|"Short Transactions & State"| sub2["store.Store"]
    sub1 -->|"Process Supervision"| sub3["engine.Engine"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: System-to-Code mapping connecting entrypoints, the service coordinator (`workbench.Workbench`), persistence (`store.Store`), and the inference subprocess (`engine.Engine`).*

Sources: `cmd/yovoice-service/main.go:43-145`, `internal/workbench/workbench.go:22-38`, `internal/store/store.go:23-36` [cmd/yovoice-service/main.go:43-145](), [internal/workbench/workbench.go:22-38](), [internal/store/store.go:23-36]()

---

## 2.1 Workbench Service Core

The `internal/workbench` package acts as the central service layer. It orchestrates projects, drafts, media assets, character definitions, model runtimes, and speech generation [internal/workbench/workbench.go:1-3]. Concurrency is managed via two distinct mutexes: an `edit` mutex for short transactional reads/validations, and an `mu` mutex protecting background processes such as model downloads and inference engine tasks [internal/workbench/workbench.go:22-37].

For full implementation details, see [Workbench Service Core](#2.1).

Sources: `internal/workbench/workbench.go:1-43` [internal/workbench/workbench.go:1-43]()

---

## 2.2 Models, Catalog and Runtimes

Model packaging, remote catalog definitions, verification checks, and backend process installation are handled by the catalog and runtime subsystems. These ensure that GGUF models and platform-specific execution engines (such as CPU, CUDA, or Metal runtimes) are securely downloaded, verified via SHA256 checksums, and correctly mapped into the inference subprocess.

For full implementation details, see [Models, Catalog and Runtimes](#2.2).

Sources: `internal/workbench/workbench.go:58-72`, `cmd/yovoice-service/main.go:83-106` [internal/workbench/workbench.go:58-72](), [cmd/yovoice-service/main.go:83-106]()

---

## 2.3 AI Provider Integration

The `internal/llm` package along with workbench composition components manage integration with remote and local Large Language Models. This subsystem powers AI-assisted lyric writing, multi-provider API routing through `OrcaRouter`, style preset management, and automated score arrangement.

For full implementation details, see [AI Provider Integration](#2.3).

Sources: `internal/workbench/workbench.go:41` [internal/workbench/workbench.go:41]()

---

## 2.4 Score Engine and MIDI

Music composition and score rendering are processed through the `internal/score` package. It handles MIDI file parsing and export, schema definitions for musical notes and tracks (`schema.Score`), and SoundFont-based audio rendering leveraging `go-meltysynth`.

For full implementation details, see [Score Engine and MIDI](#2.4).

Sources: `web/src/shared/workbench.ts:24-31` [web/src/shared/workbench.ts:24-31]()

---

# Page: Workbench Service Core

# Workbench Service Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/diag/diag.go
- internal/diag/diag_test.go
- internal/engine/engine.go
- internal/workbench/bundled_test.go
- internal/workbench/cleanup.go
- internal/workbench/diagnostics_test.go
- internal/workbench/drafts.go
- internal/workbench/preferences.go
- internal/workbench/reconcile.go
- internal/workbench/runtime_install.go
- internal/workbench/storage.go
- internal/workbench/storage_test.go
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/app/use-draft-session.ts
- web/src/shared/workbench.ts

</details>



## Purpose and Scope

The `internal/workbench` package serves as the core application service layer for yovoice. It orchestrates user projects, media assets, character definitions, model runtimes, and audio synthesis tasks [internal/workbench/workbench.go:1-3](). 

This parent page provides a high-level architectural overview of the `Workbench` struct, its concurrency model, background activities, draft persistence, preferences, and helper systems. For detailed technical specifications, refer to the child pages:
- [Generation Pipeline](#2.1.1)
- [Library, Media and Project Archives](#2.1.2)
- [Storage, Cleanup and Diagnostics](#2.1.3)

---

## Workbench Struct and Concurrency Architecture

The central orchestrator is the `Workbench` struct, which encapsulates database storage [internal/store/store.go](), the `engine.Engine` runtime [internal/engine/engine.go](), network transport settings, and background operation controls [internal/workbench/workbench.go:22-43]().

To safely manage concurrent API requests and long-running background operations, `Workbench` implements a dual-mutex concurrency pattern:
1. **`edit` (`sync.Mutex`)**: Serializes short-lived transactions involving "read state -> validate references -> write". Holding `edit` guarantees that data integrity checks remain valid during writes, but it does not block on time-consuming tasks like transcoding, downloading, or inference [internal/workbench/workbench.go:24-26]().
2. **`mu` (`sync.Mutex`)**: Protects background operation states, cancellation functions, and completion channels. It separates heavy inference engine workloads (`cancel`/`done`) from model downloads and imports (`installCancel`/`installDone`), allowing users to generate speech with already installed models while downloading large packages in parallel [internal/workbench/workbench.go:27-34]().

```mermaid
graph TD
    Client["HTTP/RPC Client"] -->|Calls API| Workbench["workbench.Workbench"]
    Workbench -->|Short Transaction| EditLock["edit sync.Mutex"]
    Workbench -->|Background Task| MuLock["mu sync.Mutex"]
    EditLock --> Store["store.Store"]
    MuLock --> Engine["engine.Engine"]
    MuLock --> Downloader["download package"]

    sub5["Sources: internal/workbench/workbench.go:22-43"]
    style sub5 fill:none,stroke:none
```
Sources: [internal/workbench/workbench.go:22-43]()

---

## Activities and Background Operations

Long-running actions such as audio generation, model installation, and storage relocation are managed asynchronously via `Workbench.start()` and `Workbench.begin()` [internal/workbench/workbench.go:76-102](). 

When an operation begins:
1. A cancelable context is created and registered to the appropriate slot (`Activity` or `ModelActivity`) in the global `schema.State` [internal/workbench/workbench.go:109-123]().
2. The state is updated with a `"running"` status and logged via the diagnostic subsystem [internal/workbench/workbench.go:110-131]().
3. A background goroutine executes the action, catching completions, cancellations, or errors to update the activity status and record execution metrics [internal/workbench/workbench.go:135-200]().

```mermaid
graph TD
    Start["Workbench.begin()"] --> Acquire["Workbench.start()"]
    Acquire --> UpdateState["Store.Update (Status: running)"]
    UpdateState --> Launch["Go Routine: action(ctx)"]
    Launch --> CheckResult{Result?}
    CheckResult -->|Success| Completed["Status: completed"]
    CheckResult -->|Canceled| Cancelled["Status: cancelled"]
    CheckResult -->|Error| Failed["Status: failed"]
    Completed --> Save["Store.Update & Log"]
    Cancelled --> Save
    Failed --> Save

    sub6["Sources: internal/workbench/workbench.go:76-202"]
    style sub6 fill:none,stroke:none
```
Sources: [internal/workbench/workbench.go:76-202]()

---

## Drafts and Project Lifecycle

User compositions are modeled as `Draft` objects [web/src/shared/workbench.ts:33]() and managed via `SaveDraft()` and `DeleteDraft()` [internal/workbench/drafts.go:12-85](). 

The save pipeline ensures that incoming drafts pass strict validation rules:
- Verifies project kind categories (`text`, `story`, `subtitle`, `music`, `score`) [internal/workbench/drafts.go:26-28]().
- Validates timeline assets, timeline structural integrity against generation history, and subtitle formatting [internal/workbench/drafts.go:29-40]().
- Enforces strict length and parameter boundaries (e.g., text length $\le 12,000$ characters, title $\le 120$ characters) [internal/workbench/drafts.go:41-44]().
- Implements no-op checks (`sameDraft()`) to skip disk writes when content is unchanged, protecting against write failures on read-only volumes during session autosaves [internal/workbench/drafts.go:45-50]().

For deeper details on project archiving and media referencing, see [Library, Media and Project Archives](#2.1.2).

Sources: [internal/workbench/drafts.go:12-128](), [web/src/shared/workbench.ts:33-36]()

---

## Preferences and Runtime Management

Application settings and inference engine runtimes are managed by `preferences.go` and `runtime_install.go`. 

- **Preferences**: `SavePreferences()` validates proxy settings, backend identifiers (e.g., `cpu`, `cuda`, `vulkan`), download sources, and UI locale catalogs before persisting changes [internal/workbench/preferences.go:16-59]().
- **Runtimes**: `InstallRuntime()` handles downloading, archive extraction, executable permission configuration, and cleanup of audio.cpp server binaries [internal/workbench/runtime_install.go:117-203](). `UseBundled()` handles pre-packaged runtimes supplied with desktop installations [internal/workbench/runtime_install.go:46-79]().

Sources: [internal/workbench/preferences.go:16-104](), [internal/workbench/runtime_install.go:1-203]()

---

## Sub-Topics and Child Navigation

The workbench service core coordinates several specialized subsystems. Detailed architectural information is documented in the respective child pages:

1. **Generation Pipeline ([Generation Pipeline](#2.1.1))**: Covers `generation.go`, `segments.go`, `output_name.go`, engine request building, parameter validation, and end-to-end synthesis execution.
2. **Library, Media and Project Archives ([Library, Media and Project Archives](#2.1.2))**: Covers `library.go`, `media.go`, `voices.go`, `project_archive.go`, media lifecycles, rollback safety mechanisms, and import/export flows.
3. **Storage, Cleanup and Diagnostics ([Storage, Cleanup and Diagnostics](#2.1.3))**: Covers the SQLite store implementation, legacy `state.json` migration, storage relocation, residual file garbage collection (`CleanupResiduals`), and diagnostic logging.

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/catalog/generation_options.json
- internal/engine/request.go
- internal/engine/request_test.go
- internal/schema/validate.go
- internal/workbench/generation.go
- internal/workbench/generation_test.go
- internal/workbench/output_name.go
- internal/workbench/output_name_test.go
- internal/workbench/score.go
- internal/workbench/segments.go
- web/browser-tests/draft-lifecycle.spec.ts
- web/browser-tests/library.spec.ts
- web/src/shared/lib/generation-options.json

</details>



## Purpose and Scope
This page details the end-to-end audio and music synthesis pipeline in the `yovoice` Go backend service. It covers draft entrypoints (`generation.go`) [internal/workbench/generation.go:1](), segment splitting and pre-flight validation (`segments.go`) [internal/workbench/segments.go:1](), human-readable artifact naming (`output_name.go`) [internal/workbench/output_name.go:1](), model-specific engine request compilation (`engine/request.go`) [internal/engine/request.go:1](), and score rendering (`score.go`) [internal/workbench/score.go:1]().

---

## 1. Task Orchestration and Entrypoints

The generation process is initiated through several methods on the `Workbench` struct in `internal/workbench/generation.go`:
* `Generate(d schema.Draft)`: Asynchronous full-project generation [internal/workbench/generation.go:15]().
* `GenerateCue(d schema.Draft, cueID, clipID string)`: Re-generates a specific subtitle cue or replaces a timeline clip [internal/workbench/generation.go:18-23]().
* `Synthesize(ctx context.Context, d schema.Draft) (schema.Generation, error)`: Synchronous generation method used by API endpoints that blocks until completion and returns the resulting `schema.Generation` record without saving persistent project drafts [internal/workbench/generation.go:27-60]().

When a generation task starts, `startGeneration` acquires the exclusive edit mutex (`w.edit.Lock()`), records a diagnostic audit log (`diag.Log`), splits multi-speaker subtitle cues if present, and invokes `prepareSynthesis` [internal/workbench/generation.go:115-161]().

```
Sources: [internal/workbench/generation.go:15-161](), [internal/workbench/segments.go:1-71]()
```

---

## 2. Pre-Flight Validation and Synthesis Preparation

Before invoking the inference engine, `prepareSynthesis` inspects the draft and ensures all constraints are met [internal/workbench/segments.go:24-71]():
1. **Subtitle Parsing**: Translates multi-cue text drafts into a slice of `synthesisPart` structs via `d.SubtitleDrafts()` [internal/workbench/segments.go:26]().
2. **Model Availability**: Verifies that the required model (`draft.ModelID`) exists in `state.Models`, raising `msg.ErrModelRequired` if missing [internal/workbench/segments.go:38-41]().
3. **Voice Media Resolution**: If `draft.RequiresVoice()` is true, it resolves the voice ID to an absolute path in the data root via `w.MediaFile("voices", ...)` [internal/workbench/segments.go:53-58]().
4. **Engine Request Validation**: Calls `engine.BuildRequest` early to catch schema errors before starting the worker thread [internal/workbench/segments.go:62-64]().

```
Sources: [internal/workbench/segments.go:24-71]()
```

---

## 3. Engine Request Building and Payload Schema

The `engine.BuildRequest` function in `internal/engine/request.go` transforms a `schema.Draft` and reference audio paths into the JSON-RPC-like payload expected by `audio.cpp` [internal/engine/request.go:12-202](). It branches based on the model family (`m.Family`):

* **`ace_step`**: Configures music generation routes (`text2music`), formatting lyrics and handling instrumentation flags [internal/engine/request.go:17-33]().
* **`yue2`**: Maps lyrics as the primary body and styles as model options [internal/engine/request.go:34-42]().
* **`kokoro_tts`**: Selects speaker mappings (`d.KokoroSpeaker`) and sets default text chunk sizes [internal/engine/request.go:43-52]().
* **`omnivoice` & `qwen3_tts`**: Handles speed parameters, custom speakers (`Vivian`), language normalization, reference audio (`voice_ref`), and `x_vector_only_mode` flags [internal/engine/request.go:53-93]().
* **`breeze_tts`**: Clamps text chunk sizes and token counts to prevent repetition loops during long-form synthesis [internal/engine/request.go:94-120]().
* **`voxcpm2`**: Applies guidance scale, inference steps, chunk strategies (`continuation` vs `stateless`), and optional reference transcription [internal/engine/request.go:121-157]().
* **Legacy Models**: Constructs sampling parameters (`temperature`, `top_p`, `top_k`, `repetition_penalty`) and emotion vectors (`emotion_vector`, `emotion_alpha`) [internal/engine/request.go:158-201]().

```
Sources: [internal/engine/request.go:12-202]()
```

---

## 4. End-to-End Synthesis Flow

```mermaid
sequenceDiagram
    participant UI as "Web UI / API Client"
    participant WB as "Workbench (generation.go)"
    participant SEG as "Segments (segments.go)"
    participant REQ as "Engine Request (request.go)"
    participant ENG as "audio.cpp Engine"
    participant Store as "SQLite State Store"

    UI->>WB: Generate(d schema.Draft)
    WB->>WB: startGeneration() [Lock]
    WB->>SEG: prepareSynthesis(d, state)
    SEG->>REQ: BuildRequest(draft, voice, emotion)
    REQ-->>SEG: payload map[string]any
    SEG-->>WB: []synthesisPart
    WB->>ENG: engine.Generate(ctx, model, backend, ...)
    ENG-->>WB: Rendered .wav file path
    WB->>Store: Update history & append generation record
    Store-->>UI: Broadcast SSE state update
```
```
Sources: [internal/workbench/generation.go:115-225](), [internal/workbench/segments.go:25-129](), [internal/engine/request.go:12-202]()
```

---

## 5. Artifact Naming and History Management

Generated audio files are stored in the `outputs/` directory [internal/workbench/generation.go:192](). Their filenames are generated by `outputFileName` in `output_name.go`:

```go
func outputFileName(id string, at time.Time, summary string) string
```
* **Format**: `YYYYMMDD-HHMMSS_<summary>_<id_prefix>.wav` [internal/workbench/output_name.go:30-34]()
* **Summary Rules**: Strips non-alphanumeric characters, replaces spaces with hyphens, and truncates to 20 characters [internal/workbench/output_name.go:11-29](). Falls back to the project title via `outputSummary` if the text body is empty [internal/workbench/output_name.go:38-43]().

### History Pruning
To prevent state files and storage from expanding indefinitely during rapid iteration:
* **Text Versions**: `pruneTextVersions` caps history versions per draft at `textVersionLimit` (10), while preserving any older generations actively referenced by audio timelines [internal/workbench/generation.go:81-100]().
* **Orphan History**: `pruneOrphanHistory` cleans up unassociated API generations beyond 50 items, keeping a 24-hour grace period for remote downloads [internal/workbench/generation.go:64-79]().

```
Sources: [internal/workbench/output_name.go:1-43](), [internal/workbench/generation.go:64-100]()
```

---

## 6. Score Rendering Workflow

For drafts where `Kind == "score"`, generation bypasses the AI inference engine entirely [internal/workbench/score.go:15](). Instead, `startScore` executes a direct MIDI-to-audio rendering pipeline [internal/workbench/score.go:34-71]():
1. Verifies that the SoundFont model (`.sf2`) is installed and accessible on disk [internal/workbench/score.go:21-28]().
2. Loads the SoundFont via `score.LoadSoundFont` [internal/workbench/score.go:35]().
3. Renders the arrangement notes to a WAV output file using `score.Render` with real-time progress callbacks [internal/workbench/score.go:51-53]().
4. Measures the resulting audio duration and appends a `schema.Generation` entry to the SQLite store [internal/workbench/score.go:57-67]().

```
Sources: [internal/workbench/score.go:15-72]()
```

---

# Page: Library, Media and Project Archives

# Library, Media and Project Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/desktop/rpc.go
- internal/schema/references.go
- internal/schema/schema.go
- internal/workbench/library.go
- internal/workbench/media.go
- internal/workbench/performances_test.go
- internal/workbench/project_archive.go
- internal/workbench/project_archive_test.go
- internal/workbench/voices.go
- web/src/shared/lib/preview-backend.ts

</details>



## Purpose and Scope
This section details the backend implementation of media asset management, voice cataloging, character profile configuration, and project archive packaging within the `yovoice` Go service. These components are defined across `internal/workbench/library.go`, `internal/workbench/media.go`, `internal/workbench/voices.go`, and `internal/workbench/project_archive.go`, relying on underlying schema definitions in `internal/schema/schema.go` and `internal/schema/references.go`. The document covers media lifecycle enforcement, rollback safety, voice cloning imports, reference validation, and atomic project zip import/export workflows.

---

## 1. Media Lifecycle and Asset Management

Media assets in `yovoice` encompass user-imported voices (`voices/`), synthesis outputs (`outputs/`), and character previews. Management operations are coordinated by `internal/workbench/media.go` [internal/workbench/media.go:1-206]() and `internal/workbench/voices.go` [internal/workbench/voices.go:1-119]().

### Voice Import and Validation Pipeline
User-provided audio files for voice cloning or reference are processed via `Workbench.ImportVoice` and `Workbench.importVoice` [internal/workbench/voices.go:15-87](). 
1. **Size and Regularity Checks**: Files are checked via `os.Stat` [internal/workbench/voices.go:20-26]() to ensure they are regular files not exceeding 20 MB (`maxUpload` limit at `internal/workbench/voices.go:119`).
2. **Duration and Format Conversion**: `audio.Duration` [internal/workbench/voices.go:30]() evaluates the input. If the format requires decoding or lacks direct duration parsing, `Workbench` provisions a temporary directory under `downloads/` and invokes `audio.Convert` [internal/workbench/voices.go:32-44]() using an external converter executable. 
3. **Boundary Enforcement**: Voice durations must fall strictly within `1` to `60` seconds [internal/workbench/voices.go:50](). Shorter or longer audio files reject with `msg.ErrAudioDuration`.
4. **Persistence**: A unique identifier is generated via `schema.NewID()` [internal/workbench/schema.go:12](), storing the audio file as `<id>.wav` in the `voices` directory and appending a `schema.Voice` record to the SQLite-backed state via `Store.Update` [internal/workbench/voices.go:63-85]().

### Media Renaming, Lyrics Calibration, and Deletion Safety
* **Renaming**: `Workbench.RenameMedia` [internal/workbench/media.go:50-75]() validates that target identifiers match valid IDs and new names do not exceed 120 characters or contain control characters, updating `schema.Voice` or `schema.Generation` records.
* **Lyric Times**: `Workbench.SetLyricTimes` [internal/workbench/media.go:81-110]() records timestamps for generated singing/speech lines, enforcing monotonic sequence constraints and ensuring time bounds do not exceed track duration plus one second.
* **Deletion & Rollback**: `Workbench.DeleteMedia` [internal/workbench/media.go:111-206]() implements safe deletion guardrails:
  - Checks if a voice is currently referenced by any active character or draft via `State.VoiceUsers` [internal/workbench/media.go:135-139]() (defined in `internal/schema/references.go:4`).
  - Blocks deletion if an active generation task utilizes the voice [internal/workbench/media.go:141-143]() or if an output clip is embedded in any draft timeline [internal/workbench/media.go:144-155]().
  - **Rollback Safety**: Physical files are renamed with a `.deleted` extension prior to state updates [internal/workbench/media.go:162-170](). If state updates fail, the file is restored [internal/workbench/media.go:191-195](). If other records still share the same file reference, the `.deleted` file is restored rather than destroyed [internal/workbench/media.go:198-204]().

Diagram: Media Deletion and Rollback Flow

```mermaid
graph TD
    Start["Call DeleteMedia(kind, id)"] --> Validate["Verify ID and locate file path in media.go"]
    Validate --> CheckRef["Check State.VoiceUsers() / Timeline usage in references.go"]
    CheckRef -->|In Use| Error["Return ErrVoiceReferenced / ErrTimelineInUse"]
    CheckRef -->|Unused| Rename["Rename physical file to path.deleted"]
    Rename --> StateUpdate["Update Store state deleting Voice/Generation record"]
    StateUpdate -->|Failure| Rollback["Restore file from path.deleted"]
    StateUpdate -->|Success| SharedCheck["Check MediaRefs() for shared file use"]
    SharedCheck -->|Shared| RestoreShared["Restore file from path.deleted"]
    SharedCheck -->|Exclusive| RemoveDeleted["Permanent os.Remove(path.deleted)"]
```

Sources: `internal/workbench/media.go`, `internal/workbench/voices.go`, `internal/schema/references.go`

---

## 2. Library and Character Management

Character profiles, preset performances, and voice cloning mappings are managed in `internal/workbench/library.go` [internal/workbench/library.go:1-238]().

### Character Previews and CRUD Operations
* **`PreviewCharacter`**: Generates a temporary character preview audio file by executing the generation pipeline without committing records to project history [internal/workbench/library.go:14-20]().
* **`SaveCharacter`**: Validates character names, demo texts, and performance variation settings (`schema.CharacterPerformance`) [internal/workbench/library.go:23-70](). It ensures all referenced `VoiceID` and `EmotionVoiceID` pointers exist in `state.Voices` [internal/workbench/library.go:42-46, 64-68](). If a preview exists, it copies the preview audio into the persistent `outputs` directory with a new unique filename [internal/workbench/library.go:79-119]().
* **`DeleteCharacter`**: Removes character records and detaches associated character IDs from drafts via `detachCharacter` [internal/workbench/library.go:140-162]().
* **`VoiceFromGeneration`**: Promotes a completed generation output in history to a permanent cloning voice reference via `importVoice` [internal/workbench/library.go:192-211]().

Sources: `internal/workbench/library.go`

---

## 3. Project Archives and Import/Export

Standalone project containers (`.yovoice` files) aggregate drafts, linked histories, voices, characters, and assets into a zipped archive. This functionality is implemented in `internal/workbench/project_archive.go` [internal/workbench/project_archive.go:1-564]().

### Archive Structure and Selective Export
The `projectArchive` struct defines the serialization format [internal/workbench/project_archive.go:23-29]():
```go
type projectArchive struct {
	Version    int                 `json:"version"`
	Draft      schema.Draft        `json:"draft"`
	History    []schema.Generation `json:"history"`
	Voices     []schema.Voice      `json:"voices"`
	Characters []schema.Character  `json:"characters"`
}
```
`Workbench.ExportProject` [internal/workbench/project_archive.go:54-173]() builds a self-contained archive by:
1. Locating the target draft by ID.
2. Traversing timeline clips, subtitles, and synthesis settings to recursively collect dependent generations, characters, and voice references.
3. Enforcing a strict aggregate size limit (`projectArchiveLimit` set to 500 MB) [internal/workbench/project_archive.go:21]().
4. Writing `project.json` manifest and associated audio assets into a temporary ZIP file before atomically renaming it to the target destination path [internal/workbench/project_archive.go:115-172]().

### Safe Import and Deduplication
`Workbench.ImportProject` [internal/workbench/project_archive.go:176-564]() handles ingestion with strict security and deduplication checks:
* **Zip Bombs and Path Traversal**: Scans all zip entries to reject directory traversal attempts (e.g., `../`), symbolic links, uncompressed size anomalies exceeding 500 MB, and file counts greater than 10,000 [internal/workbench/project_archive.go:183-197]().
* **Staging Area**: Extracts media files into a secure temporary directory (`os.MkdirTemp`) under the store root [internal/workbench/project_archive.go:216-241]().
* **Asset Deduplication**: When importing voices or generations, if an identical file content hash already exists in the destination workbench store, the existing asset is reused rather than duplicated on disk.

Diagram: Project Archive Import and Deduplication Dataflow

```mermaid
graph TD
    ZipFile["Incoming .yovoice Zip File"] --> OpenReader["zip.OpenReader() in project_archive.go"]
    OpenReader --> ValidateEntries["Inspect file headers, check path traversal & size limits"]
    ValidateEntries -->|Invalid| Reject["Return bad archive error"]
    ValidateEntries -->|Valid| ExtractStage["Extract to temporary staging dir (os.MkdirTemp)"]
    ExtractStage --> ReadManifest["Decode project.json into projectArchive struct"]
    ReadManifest --> VerifyAssets["Verify referenced outputs/ and voices/ files"]
    VerifyAssets --> Deduplicate["Compare hashes with existing store assets"]
    Deduplicate --> ImportState["Merge unique voices, characters & draft into SQLite store"]
    ImportState --> Success["Return imported schema.Draft"]
```

Sources: `internal/workbench/project_archive.go`

---

## 4. Schema References and Dependency Tracing

Dependency verification relies heavily on traversal functions implemented in `internal/schema/references.go` [internal/schema/references.go:1-126]().

### Key Reference Methods
* **`State.VoiceUsers(id string) []string`**: Scans all characters, performances, character previews, and draft settings to identify which entities reference a specific voice ID, returning their human-readable names for UI blocking prompts [internal/schema/references.go:4-35]().
* **`Draft.AllSettings() []SynthesisSettings`**: Extracts base settings, performance overrides, speaker configurations, and individual cue settings [internal/schema/references.go:38-56]().
* **`Draft.VisibleSettings() []SynthesisSettings`**: Filters settings based on whether base settings are hidden by independent speaker definitions [internal/schema/references.go:58-75]().
* **`Draft.EachSettings(fn func(*SynthesisSettings))`**: Iterates mutably over every synthesis settings block contained within a draft to clean up orphaned voice references upon asset deletion [internal/schema/references.go:91-108]().

Sources: `internal/schema/references.go`

---

# Page: Storage, Cleanup and Diagnostics

# Storage, Cleanup and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice-service/main.go
- desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift
- desktop/windows/VoiceWorkbench/App.xaml.cs
- internal/diag/diag.go
- internal/diag/diag_test.go
- internal/engine/engine.go
- internal/msg/msg.go
- internal/store/db.go
- internal/store/legacy.go
- internal/store/store.go
- internal/store/store_test.go
- internal/workbench/bundled_test.go
- internal/workbench/cleanup.go
- internal/workbench/preferences.go
- internal/workbench/runtime_install.go

</details>



## Purpose and Scope
This document details the persistence, migration, directory management, residual resource reclamation, and diagnostic logging subsystems within the `yovoice` Go backend service. It covers the SQLite-based state store (`internal/store`), legacy `state.json` migration, storage path relocation handlers (`cmd/yovoice-service`), garbage collection of stale artifacts (`internal/workbench`), and structured process logging (`internal/diag`).

Sources: [internal/store/store.go:1-36](), [cmd/yovoice-service/main.go:1-42](), [internal/workbench/cleanup.go:1-25]()

---

## 1. SQLite Store and Snapshot Persistence

State persistence is managed by the `Store` struct in `internal/store/store.go`. Rather than persisting unstructured blobs on every mutation, `Store` maintains an in-memory `schema.State` synchronized with a single SQLite database (`yovoice.db`) via transactional snapshots (`internal/store/db.go`).

### Architecture and Data Flow
The database uses `DELETE` journal mode and `FULL` synchronous pragmas to ensure reliability on network or external storage volumes [internal/store/db.go:143-156()]. Connection pooling is strictly limited (`db.SetMaxOpenConns(1)`) to serialize access and release file handles for corruption recovery or directory migration [internal/store/db.go:163-165()].

```mermaid
graph TD
    subgraph "Memory Space"
        A["Store.Update"] --> B["clone(schema.State)"]
        B --> C["encode(next)"]
    end
    
    subgraph "Database Operations"
        C --> D["commit(db.db, s.saved, snap)"]
        D --> E["PRAGMA quick_check"]
        D --> F["yovoice.db"]
        D --> G["yovoice.backup.db"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: SQLite snapshot serialization and transactional commit pipeline.*

Sources: [internal/store/store.go:23-36](), [internal/store/db.go:18-55](), [internal/store/db.go:143-171]()

### Key Classes and Functions
- `store.Store`: Holds the database connection `db`, root directory `Root`, execution mutex `mu`, and `snapshot` structures tracking dirty rows [internal/store/store.go:25-36()].
- `store.Update(change func(*schema.State), persist bool)`: Clones the current state, applies modifications, encodes entity maps (`table`), and writes modified rows within a single database transaction [internal/store/store.go:203-252()].
- `store.openDB(path string)`: Opens SQLite with custom DSN parameters (`busy_timeout`, `journal_mode=DELETE`, `synchronous=FULL`) and executes schema migrations [internal/store/db.go:143-171()].

Sources: [internal/store/store.go:23-36](), [internal/store/store.go:203-252](), [internal/store/db.go:143-171]()

---

## 2. Legacy `state.json` Migration and Recovery

When upgrading from older versions, `Store.open()` checks for the presence of the SQLite database [internal/store/store.go:83-86()]. If `yovoice.db` does not exist, it triggers legacy ingestion.

### Migration Lifecycle
1. `readLegacy(s.Root)` imports configuration, drafts, voices, and history from legacy JSON files (`state.json` and `state.backup.json`) [internal/store/store.go:86-88()].
2. `createDB(path, state, nil)` initializes a fresh SQLite database and populates tables (`settings`, `characters`, `drafts`, `voices`, `models`, `history`, `ai_providers`) [internal/store/db.go:27-36()].
3. `retireLegacy(s.Root)` archives or removes the old JSON persistence files once SQLite verification succeeds [internal/store/store.go:112-113()].
4. If corruption is detected via `checkDB()` (`PRAGMA quick_check`), `Store.restore()` isolates the corrupted file into a timestamped `yovoice.corrupt-*.db` artifact and falls back to `yovoice.backup.db` [internal/store/store.go:101-108(), internal/store/store.go:133-153()].

Sources: [internal/store/store.go:83-114](), [internal/store/db.go:27-36](), [internal/store/db.go:200-210]()

---

## 3. Storage Relocation and Configuration

The data root directory can be relocated by desktop hosts or CLI arguments. Service initialization handles path validation and locking via command-line flags.

### Startup Execution Path
```mermaid
graph TD
    subgraph "CLI Entrypoint"
        A["os.Args"] --> B{"--prepare-data?"}
        B -- Yes --> C["store.PrepareDefault()"]
        B -- No --> D{"--data-root?"}
        D -- Yes --> E["printDataRoot()"]
        D -- No --> F{"--set-data-root?"}
        F -- Yes --> G["setDataRoot(path)"]
        F -- No --> H["run() main service loop"]
    end

    subgraph "Service Initialization"
        H --> I["os.MkdirAll(root)"]
        I --> J["platform.Lock(service.lock)"]
        J --> K["workbench.New(root)"]
        K --> L["wb.Reconcile()"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Service bootstrap workflow handling storage relocation parameters and file-locking.*

Sources: [cmd/yovoice-service/main.go:28-56](), [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:1-40]()

### Key Functions
- `main.run()`: Evaluates command-line arguments `--prepare-data`, `--data-root`, and `--set-data-root` before initializing the environment variables (`WORKBENCH_DATA`, `WORKBENCH_TOKEN`, `WORKBENCH_WEB`) [cmd/yovoice-service/main.go:28-46()].
- `DataRoot.resolve()` (macOS Swift Host): Resolves the active data directory by checking environment variables, querying `yovoice-service --data-root`, or defaulting to `~/.yovoice` [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:5-13()].
- `DataRoot.confirmAvailable()`: Protects against silent data loss if an external or relocated storage volume is unmounted, displaying a native modal prompt [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:45-84()].

Sources: [cmd/yovoice-service/main.go:28-46](), [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:5-84]()

---

## 4. Residual Cleanup and Stale Resource Reclamation

The workbench automatically sweeps temporary files, orphaned generations, and unreferenced media upon startup or through periodic background calls.

### Cleanup Subroutines
- `Workbench.removeStale()`: Purges temporary directory markers (`.project-*`, `.state-*`), incomplete downloads (`audio-*`), and temporary upload segments (`upload-`, `api-upload-`, `[0-9a-f]{32}.wav`) [internal/workbench/cleanup.go:19-43()].
- `Workbench.removeStaleRuntimes()`: Scans the `runtime/` folder matching `vX.Y.Z-backend-nonce` patterns, removing engine binaries that are no longer referenced by `State.RuntimePath` or `State.Runtimes` [internal/workbench/cleanup.go:45-67(), internal/workbench/cleanup.go:14()].
- `Workbench.CleanupResiduals()`: Enforces a 24-hour grace period (`orphanHistoryGrace`) on unreferenced history versions and superseded story script takes, calculating freed disk space via `CleanupReport` [internal/workbench/cleanup.go:75-76(), internal/workbench/cleanup.go:200-246()].

| Target Artifact | Rule / Grace Period | Code Reference |
| :--- | :--- | :--- |
| **Temporary Uploads** | Immediately purged on startup if unmatched or left over from crashed sessions | [internal/workbench/cleanup.go:37-41]() |
| **Orphaned History** | Retained for 24 hours (`orphanHistoryGrace`), then removed if not bound to an active draft timeline | [internal/workbench/cleanup.go:75-76(), internal/workbench/cleanup.go:208-214]() |
| **Superseded Takes** | Replaced sentence-level audio versions removed from timeline tracks | [internal/workbench/cleanup.go:174-198(), internal/workbench/cleanup.go:217-219]() |
| **Unreferenced Media** | Evaluated against `State.MediaRefs()` maps for `outputs` and `voices` | [internal/workbench/cleanup.go:115-130]() |

Sources: [internal/workbench/cleanup.go:14-67](), [internal/workbench/cleanup.go:75-130](), [internal/workbench/cleanup.go:200-245]()

---

## 5. Diagnostic Logging

The `internal/diag` package provides structured logging facilities that capture service events, storage migrations, engine stderr streams, and panic recoveries into rotating log files inside the data root's `logs/` directory.

### Implementation Details
- `diag.Log(root string, event string, keysAndValues ...any)`: Appends structured entries with timestamps to the central diagnostic log.
- `diag.OpenProcessLog(path string, prefix string)`: Connects subprocess standard error and output streams (such as `audio.cpp` instances managed by `engine.Engine`) to disk log targets for offline debugging [internal/engine/engine.go:157-167()].

Sources: [cmd/yovoice-service/main.go:65-81](), [internal/engine/engine.go:157-167]()

---

# Page: Models, Catalog and Runtimes

# Models, Catalog and Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- THIRD_PARTY_NOTICES.md
- docs/models.md
- docs/models_zh.md
- internal/catalog/catalog.go
- internal/catalog/catalog.json
- internal/catalog/catalog_test.go
- internal/diag/diag.go
- internal/diag/diag_test.go
- internal/engine/engine.go
- internal/workbench/bundled_test.go
- internal/workbench/cleanup.go
- internal/workbench/model_install.go
- internal/workbench/preferences.go
- internal/workbench/runtime_install.go
- scripts/prepare-kokoro-models.py
- web/src/features/settings/model-list.tsx
- web/src/shared/lib/catalog.json

</details>



This page details how `yovoice` manages inference runtimes, model files, catalog definitions, and engine process lifecycles. It bridges the Go backend's model coordination logic (`internal/catalog`, `internal/workbench`, and `internal/engine`) with the underlying `audio.cpp` execution binaries.

---

## 1. Model Catalog and Definitions (`internal/catalog`)

The model catalog serves as the central registry for supported audio generation models, voice libraries, soundfonts, and their download descriptors. It is statically embedded into the Go binary using `catalog.json` and `engine.json` [internal/catalog/catalog.go:53-60]().

### Model Package Structure

Every model entry is represented by the `ModelPackage` struct, which defines model constraints, multi-file layouts, and distribution metadata [internal/catalog/catalog.go:16-44]().

- **`ID` / `Family` / `Name` / `Version`**: Identifies the model type (e.g., `index-2.5-q8`, `family: index_tts2`).
- **`Precision`**: Quantization tier such as `Q8`, `BF16`, `F16`, or `ORIG`.
- **`Repo` / `ModelScope`**: Hugging Face repository and ModelScope mirror paths for downloading weights.
- **`LoadOptions` / `SessionOptions`**: Engine configurations passed during model startup (e.g., DiT variants for ACE-Step or main model targets).
- **`Files` / `Directory`**: For multi-file models (like certain complex speech models), listing individual component file paths, sizes, and SHA256 checksums [internal/catalog/catalog.go:31-34]().

### Version Requirements and URL Resolution

The catalog initializes by parsing `engine.json` to extract `EngineVersion`, `EngineMinimum`, and backend runtime archive checksums [internal/catalog/catalog.go:67-83](). The function `VersionAtLeast` evaluates semantic compatibility between installed runtimes and minimum requirements [internal/catalog/catalog.go:103-109]().

```go
func VersionAtLeast(v, minimum string) bool { ... }
```

When downloading files, `FileURL` dynamically builds mirror-aware URLs depending on the selected download source (`huggingface`, `modelscope`, or `mirror`) [internal/catalog/catalog.go:143-174]().

```mermaid
graph TD
    subcode["Model Lookup & URL Resolution"]
    A["Lookup(id)"] --> B["Match ModelPackage"]
    B --> C["FileURL(source, path)"]
    C --> D{"Source Type?"}
    D -->|"huggingface"| E["huggingface.co/Repo/resolve/Revision/Path"]
    D -->|"modelscope"| F["modelscope.cn/models/ModelScope/..."]
    D -->|"mirror"| G["hf-mirror.com/Repo/resolve/..."]

    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [internal/catalog/catalog.go:16-174](), [internal/catalog/catalog.json:1-12]()*.

---

## 2. Runtime Installation and Backend Selection (`runtime_install.go`)

`yovoice` decouples application logic from heavy inference operations by delegating tasks to `audiocpp_server`, the companion `audio.cpp` process. 

### Backend Archives & Platform Mapping

Depending on the host operating system and accelerator hardware, `RuntimeArchives` maps preferences to specific distribution packages [internal/catalog/catalog.go:178-213](). Supported targets include Metal on macOS ARM64, and CPU, Vulkan, CUDA 12.4, or CUDA 13.3 on Windows/Linux.

### Runtime Readiness and Bundled Kernels

The workbench tracks runtime availability through state validators:
- `RuntimeReady(s schema.State)`: Verifies that the active runtime path exists, matches the requested backend preference, and satisfies `EngineMinimum` [internal/workbench/runtime_install.go:17-21]().
- `UseBundled(path)`: Registers fallback runtimes packed directly inside distribution installers using metadata stored in `yovoice-engine.json` [internal/workbench/runtime_install.go:46-79]().
- `selectRuntime(s)`: Iterates through current, previously installed, and bundled runtimes to select the optimal executable [internal/workbench/runtime_install.go:83-100]().

### Runtime Installation Workflow

When a user requests a runtime upgrade or initial download, `InstallRuntime` executes a safe staging and extraction procedure [internal/workbench/runtime_install.go:117-203]():

```mermaid
graph TD
    subcode["Runtime Install Flow"]
    A["InstallRuntime()"] --> B["Fetch RuntimeArchives()"]
    B --> C["MkdirTemp under runtime/"]
    C --> D["Download Archive with Progress"]
    D --> E["Extract Archive via download.Extract()"]
    E --> F["Walk Staging Directory for audiocpp_server & DLLs"]
    F --> G["Chmod Executable 0755"]
    G --> H["Update schema.State & removeStaleRuntimes()"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [internal/workbench/runtime_install.go:17-203](), [internal/catalog/catalog.go:178-213]()*.

---

## 3. Model Management: Downloading, Verification and Storage

The workbench handles external downloads, local model registration, and residual cleanup through dedicated worker procedures.

### Download Lifecycle (`model_install.go`)

`DownloadModel(id string)` coordinates single or multi-file downloads with integrity checks [internal/workbench/model_install.go:28-97]():
1. **Lookup & Validation**: Resolves the model ID via `catalog.Lookup` [internal/workbench/model_install.go:29-32]() and checks for busy state conflicts.
2. **Space Check**: Queries available disk space using `platform.FreeSpace` against anticipated payload sizes plus safety buffers [internal/workbench/model_install.go:70-80]().
3. **Sequential Streaming**: Iterates through `m.PackageFiles()`, streaming files via `download.File` while verifying cryptographic SHA256 sums and reporting byte-level progress [internal/workbench/model_install.go:82-94]().
4. **Registration**: Registers the installed layout inside `schema.State` through `w.register(id, dest, true)` [internal/workbench/model_install.go:95]().

### Adopting and Forgetting Models

- **`adoptModels(dir)`**: Scans user-specified model directories, matching file structures against known catalog fingerprints to auto-register unmanaged local assets [internal/workbench/preferences.go:75-104]().
- **`ForgetModel(id)`**: Unregisters a model from state. If the model was managed (downloaded by the application inside the models directory and not shared elsewhere), physical files are purged via `os.RemoveAll` to reclaim disk space [internal/workbench/model_install.go:101-121]().

*Sources: [internal/workbench/model_install.go:18-159](), [internal/workbench/preferences.go:61-104]()*.

---

## 4. Engine Process Management (`internal/engine/engine.go`)

The `Engine` type inside `internal/engine` manages the lifecycle of the `audiocpp_server` subprocess, handling port assignment, configuration generation, and crash recovery [internal/engine/engine.go:31-43]().

### Orphan Process Recovery

If the Go service terminates abnormally, lingering inference processes can hold system ports or GPU VRAM. `ReapOrphan(root string)` scans for old `engine.pid` entries, matches process command-lines against the data root's `server.json`, and safely terminates orphan process groups [internal/engine/engine.go:50-67]().

### Configuration and Spawning

When starting an inference session, `Engine.start(...)` builds a JSON configuration payload written to `server.json` [internal/engine/engine.go:84-177]():

```json
{
  "host": "127.0.0.1",
  "port": 51234,
  "backend": "cuda",
  "device": 0,
  "threads": 4,
  "lazy_load": true,
  "max_loaded_models": 1,
  "idle_unload_ms": 300000,
  "models": [...]
}
```

For specialized models like `kokoro_tts`, `Engine.start` injects mandatory environment pointers for external linguistic libraries (e.g., `AUDIOCPP_ESPEAK_LIBRARY`, `AUDIOCPP_MECAB_LIBRARY`, and `AUDIOCPP_ESPEAK_DATA`) [internal/engine/engine.go:137-155]().

```mermaid
graph TD
    subcode["Engine Startup & Health Checking"]
    A["Engine.start()"] --> B["Find Free TCP Port"]
    B --> C["Write server.json Configuration"]
    C --> D["Configure Subprocess & Env for Kokoro/eSpeak"]
    D --> E["c.Start() & TieToParent()"]
    E --> F["Write PID File engine.pid"]
    F --> G["Loop: Poll /health Endpoint"]
    G -->|"Healthy (200 OK)"| H["Ready for Generation"]
    G -->|"Timeout / Crash"| I["Return EngineStartTimeout Error"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [internal/engine/engine.go:31-217]()*.

---

## 5. Generation Options Schema

Generation options exposed to the UI and CLI translate directly into query parameters and request bodies consumed by `audiocpp_server`. These options vary by model family:

| Model Family | Key Supported Parameters | Description / Constraints |
| --- | --- | --- |
| `index_tts2` | `--emotion-text`, `--emotion-reference`, `--emotion-vector`, `--speed` | Controls tone vectors (8 dimensions: happy, angry, sad, etc.) and speech rate. |
| `voxcpm2` | `--voice-description`, `--guidance-scale`, `--inference-steps`, `--seed` | Guides autoregressive framing; supports chunk-level continuation strategies. |
| `omnivoice` | `--speed`, `--language`, `--guidance-scale`, `--inference-steps` | Attribute-based designs (gender, age, pitch) and audio tag inserts (`[laughter]`). |
| `qwen3_tts` | `--language`, `--speaker`, `--voice-description` | CustomVoice speakers, VoiceDesign descriptions, and base cloning. |
| `breeze_tts` | `--voice-description`, `text_chunk_size`, `max_tokens` | BF16 preference on GPUs to prevent trailing silences and looping text degradation. |

*Sources: [docs/models.md:1-126](), [docs/models_zh.md:1-126]()*.

---

# Page: AI Provider Integration

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/llm/client.go
- internal/llm/client_test.go
- internal/llm/presets.json
- internal/workbench/ai.go
- internal/workbench/ai_connect.go
- internal/workbench/ai_connect_test.go
- web/src/shared/lib/ai-presets.json

</details>



## Purpose and Scope

This page documents the AI provider integration subsystem in `yovoice`, which handles configuration management, multi-protocol LLM communication, secure local credential storage, and one-click OAuth authentication via OrcaRouter. It bridges the Go backend service packages (`internal/llm` and `internal/workbench`) with frontend AI composer and settings interfaces.

---

## LLM Client and Preset Engine (`internal/llm`)

The `internal/llm` package provides a protocol-agnostic client for communicating with Large Language Models, supporting Chat Completions, Anthropic Messages, and OpenAI Responses formats [internal/llm/client.go:66-77]().

### Preset Configurations

Model provider defaults and endpoint templates are synchronized between the backend (`internal/llm/presets.json`) and the web client (`web/src/shared/lib/ai-presets.json`) [internal/llm/client_test.go:19-24](). Each preset defines:
- `key`: Unique identifier (e.g., `orcarouter`, `deepseek`, `ollama`) [internal/llm/presets.json:3-10]()
- `format`: API protocol schema (`chat_completions`, `anthropic_messages`) [internal/llm/presets.json:5]()
- `baseURL`: Root API endpoint [internal/llm/presets.json:6]()
- `endpoint`: Classification type (`fixed`, `local`, `custom`) [internal/llm/presets.json:9]()

### Request Dispatch and Protocol Adaptation

The `Complete` function dispatches non-streaming chat requests, handles endpoint joining via `Join`, injects protocol-specific authentication headers (`Authorization: Bearer`, `x-api-key`, `api-key`), and strips reasoning output blocks (``) from LLM responses [internal/llm/client.go:49-150]().

```mermaid
title "NaturalLanguageSpaceToCodeEntitySpace:AIRequestRouting"
graph TD
    UserAction["User AI Request"] --> WorkbenchAI["Workbench.aiConfig() internal/workbench/ai.go:178-195"]
    WorkbenchAI --> LLMComplete["llm.Complete() internal/llm/client.go:129-150"]
    LLMComplete --> SelectProtocol{"Endpoint Format"}
    SelectProtocol -->|chat_completions| ChatEndpoint["endpoint() /chat/completions internal/llm/client.go:76"]
    SelectProtocol -->|anthropic_messages| AnthropicEndpoint["endpoint() /v1/messages internal/llm/client.go:74"]
    SelectProtocol -->|responses| ResponsesEndpoint["endpoint() /responses internal/llm/client.go:69"]
    ChatEndpoint --> SendReq["send() internal/llm/client.go:137"]
    AnthropicEndpoint --> SendReq
    ResponsesEndpoint --> SendReq
    SendReq --> ParseResult["parse() internal/llm/client.go:154-234"]
    ParseResult --> CleanThink["Strip <think> blocks internal/llm/client.go:145"]
```
Sources: `internal/llm/client.go`, `internal/workbench/ai.go`

---

## Workbench AI State and Configuration (`internal/workbench/ai.go`)

The `Workbench` struct manages AI provider records, active provider state, and private credentials.

### Secret Management

AI API keys are isolated from public state broadcasts. They are stored securely in the state library's private settings bucket under the `aiKeysPrivate` key (`aiKeys`), mapped by provider ID [internal/workbench/ai.go:33-68]().

### CRUD Operations & Validation

- `SaveAIProvider`: Validates endpoints, formats, and name lengths. It updates or appends to `schema.AIProvider` lists [internal/workbench/ai.go:76-138]().
- `UseAIProvider`: Sets the active generation provider and optional model override [internal/workbench/ai.go:162-175]().
- `aiConfig`: Resolves active credentials and returns a populated `llm.Config` for execution [internal/workbench/ai.go:177-195]().

Sources: `internal/workbench/ai.go`

---

## OrcaRouter OAuth PKCE Integration (`internal/workbench/ai_connect.go`)

`yovoice` implements a zero-friction PKCE (Proof Key for Code Exchange) authorization flow for OrcaRouter. This allows users to authenticate and receive a free-tier API key without manually copying tokens [internal/workbench/ai_connect.go:26-36]().

### Loopback Authentication Flow

1. `ConnectOrcaRouter` generates a cryptographically secure `verifier` and `state`, opens a temporary TCP listener on `127.0.0.1:0`, and constructs the authorization URL with an S256 code challenge [internal/workbench/ai_connect.go:61-124]().
2. The system browser opens the authorization page. Upon success, OrcaRouter redirects to the local loopback server at `/cb` with a `code` and `state` [internal/workbench/ai_connect.go:87-94]().
3. `finishOrcaRouter` validates the state parameter using constant-time comparison, exchanges the `code` and `verifier` via `exchangeOrcaCode`, saves the returned key to private secrets, and sets OrcaRouter as the active provider [internal/workbench/ai_connect.go:140-205]().

```mermaid
title "NaturalLanguageSpaceToCodeEntitySpace:OrcaRouterPKCEFlow"
graph TD
    UI["Frontend UI"] --> ConnectCall["Workbench.ConnectOrcaRouter() internal/workbench/ai_connect.go:61-124"]
    ConnectCall --> ListenLoop["net.Listen('tcp', '127.0.0.1:0') internal/workbench/ai_connect.go:70"]
    ListenLoop --> OpenBrowser["Return Auth URL with S256 Challenge"]
    OpenBrowser --> UserAuth["User Authenticates in Browser"]
    UserAuth --> LoopbackCB["HTTP GET /cb?code=X&state=Y internal/workbench/ai_connect.go:87"]
    LoopbackCB --> ValidateState["subtle.ConstantTimeCompare() internal/workbench/ai_connect.go:90"]
    ValidateState -->|Valid| ExchangeCode["Workbench.finishOrcaRouter() internal/workbench/ai_connect.go:140-168"]
    ExchangeCode --> PostKeys["Workbench.exchangeOrcaCode() internal/workbench/ai_connect.go:170-205"]
    PostKeys --> SaveSecret["Workbench.writeSecret() internal/workbench/ai.go:55-68"]
    SaveSecret --> SetActive["Workbench.SaveAIProvider() & UseAIProvider() internal/workbench/ai.go:76,162"]
```
Sources: `internal/workbench/ai_connect.go`, `internal/workbench/ai.go`

---

## Sources

- `internal/llm/client.go`
- `internal/llm/client_test.go`
- `internal/llm/presets.json`
- `internal/workbench/ai.go`
- `internal/workbench/ai_connect.go`
- `internal/workbench/ai_connect_test.go`
- `web/src/shared/lib/ai-presets.json`

---

# Page: Score Engine and MIDI

# Score Engine and MIDI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/score.md
- docs/score_zh.md
- internal/schema/score.go
- internal/score/midi.go
- internal/score/score_test.go
- internal/workbench/output_name.go
- internal/workbench/output_name_test.go
- internal/workbench/score.go
- internal/workbench/segments.go
- skills/yovoice/references/score.md

</details>



The score engine and MIDI subsystem provides deterministic music composition, parsing, export, and SoundFont rendering without relying on generative AI inference models. This leaf page details the implementation of score schemas (`internal/schema/score.go`), MIDI conversion and event sequencing (`internal/score/midi.go`), SoundFont rendering via `go-meltysynth`, and workbench integration (`internal/workbench/score.go`).

Sources: [internal/schema/score.go:1-12](), [internal/score/midi.go:1-16](), [internal/workbench/score.go:1-13]()

---

## 1. Score Schema and Validation Model

Music composition projects in `yovoice` are structured around a hierarchical schema defined in `internal/schema/score.go`. A `Score` object encapsulates a global tempo, time signature, key, optional structural sections, and a collection of instrument tracks containing individual notes.

### Core Data Structures
- **`Score`**: The root composition structure containing `Tempo`, `TimeSignature` (`[]int`), `Key`, `Sections` (`[]ScoreSection`), and `Tracks` (`[]ScoreTrack`) [internal/schema/score.go:13-19]().
- **`ScoreSection`**: Defines structural blocks with a `Name`, `Start` bar, `End` bar, and optional local `Tempo` override [internal/schema/score.go:21-27]().
- **`ScoreTrack`**: Represents a single instrument channel with an `ID`, `Name`, `Role`, General MIDI `Program` (0–127), `Drums` flag, target `Level` (dBFS), `Pan`, `Reverb`, `Mute`, `Humanize` settings, and `Dynamics` ramps [internal/schema/score.go:31-44]().
- **`ScoreNote`**: Specifies notes by `Bar`, fractional `Beat` (starting at 1), MIDI `Pitch`, `Length` in beats, and `Velocity` (1–127) [internal/schema/score.go:60-67]().

### Limits and Validation
The schema enforces strict structural boundaries to prevent malformed compositions or excessive resource consumption:
- Limits: Maximum 512 bars (`ScoreMaxBars`), 32 tracks (`ScoreMaxTracks`), 20,000 notes (`ScoreMaxNotes`), and 10 minutes duration (`ScoreMaxSeconds`) [internal/schema/score.go:69-74]().
- Validation functions `ValidateScore` and `scoreIssue` verify tempo ranges (30–300 BPM), time signature denominators, unique track IDs, program numbers (0–127), and bounds for pan (-1 to 1) and reverb (0 to 1) [internal/schema/score.go:150-212]().

```mermaid
graph TD
    A["schema.Score"] --> B["schema.ScoreSection"]
    A --> C["schema.ScoreTrack"]
    C --> D["schema.Humanize"]
    C --> E["schema.ScoreRamp"]
    C --> F["schema.ScoreNote"]
    
    sub:Validation["Validation & Metrics"]
    A --> G["schema.ValidateScore"]
    A --> H["schema.Bars"]
    A --> I["schema.Seconds"]
```
Sources: [internal/schema/score.go:13-212]()

---

## 2. MIDI Parsing and Serialization

The `internal/score/midi.go` package handles bidirectional conversion between `schema.Score` structures and standard type-1 MIDI binary streams.

### MIDI Export (`MIDI`)
The `MIDI(s schema.Score)` function generates standard type-1 MIDI files [internal/score/midi.go:17-80]():
- **Conductor Track**: Emits time signature meta-events (`0xFF 0x58`) and tempo change meta-events (`0xFF 0x51`) calculated from bar positions [internal/score/midi.go:23-31]().
- **Instrument Tracks**: Maps each `ScoreTrack` to a MIDI channel (reserving channel 10 for drums (`Drums: true`), cycling melodic channels 0–15) [internal/score/midi.go:34-40](). Inserts track name meta-events, program change bytes (`0xC0`), pan control change (CC 10), and reverb control change (CC 91) [internal/score/midi.go:41-46]().
- **Event Delta Compression & Sorting**: Converts note start and end ticks (using a PPQ resolution of 480 ticks per quarter note) and sorts simultaneous events to ensure note-off messages precede note-on messages at identical ticks [internal/score/midi.go:14](), [internal/score/midi.go:60-66]().

### MIDI Import (`FromMIDI`)
The `FromMIDI(data []byte)` function parses standard type-0 or type-1 MIDI files back into a `schema.Score` struct [internal/score/midi.go:111-233]():
- Reads header chunks (`MThd`) and track chunks (`MTrk`) [internal/score/midi.go:114-141]().
- Extracts initial tempo from the first meta-event (`0x51`) and meter from the initial time signature (`0x58`) [internal/score/midi.go:183-186]().
- Reconstructs notes by pairing note-on (`0x90`) and note-off (`0x80`) events across track and channel pairs [internal/score/midi.go:213-224]().

```mermaid
graph TD
    NL_Export["Score Object Export"] --> Code_MIDI["score.MIDI()"]
    Code_MIDI --> File_MID["Standard MIDI File (.mid)"]
    
    File_MID --> Code_FromMIDI["score.FromMIDI()"]
    Code_FromMIDI --> NL_Import["Score Object Import"]
    
    sub:Engine["Internal Representation"]
    Code_MIDI --> Schema["schema.Score"]
    Code_FromMIDI --> Schema
```
Sources: [internal/score/midi.go:14-233]()

---

## 3. SoundFont Rendering and Workbench Integration

Audio rendering utilizes `go-meltysynth` to synthesize `.sf2` SoundFont instrument patches directly into uncompressed PCM audio streams without external synthesizer binaries.

### Rendering Pipeline (`score.Render`)
The rendering process executed by `score.Render` performs the following steps:
1. **SoundFont Loading**: Loads the `.sf2` file into memory via `score.LoadSoundFont()` [internal/workbench/score.go:35-38]().
2. **Track Synthesis**: Each track is rendered independently into floating-point buffers. Humanization offsets (timing and velocity jitters) and dynamic ramps (`ScoreRamp`) are applied deterministically based on track settings [internal/score/midi.go:14](), [internal/schema/score.go:46-58]().
3. **Level Alignment & Stems**: Tracks are scaled to their designated target loudness (determined by their `Role` or explicit `Level` override) [internal/schema/score.go:77-89](). Individual stems can be exported to disk if requested [skills/yovoice/references/score.md:46-49]().
4. **Mastering & Limiting**: Individual track buffers are summed, peak-limited to `-1 dBFS`, and padded with a 2-second reverb tail [docs/score.md:89-91]().

### Workbench Integration (`internal/workbench/score.go`)
The workbench service coordinates score rendering tasks via `startScore()` [internal/workbench/score.go:15-72]():
- Validates the draft and verifies that the referenced SoundFont model path exists on disk [internal/workbench/score.go:17-28]().
- Asynchronously invokes `score.Render()` within a cancellable `context.Context`, reporting progress back to the client event stream [internal/workbench/score.go:34-56]().
- Calculates the resulting audio duration via `audio.Duration()` and persists the generated file reference as a new workbench project history generation [internal/workbench/score.go:57-67]().

```mermaid
graph TD
    NL_Workspace["Desktop Workbench UI / CLI"] --> Code_StartScore["workbench.startScore()"]
    Code_StartScore --> Code_LoadSF["score.LoadSoundFont()"]
    Code_LoadSF --> Code_Render["score.Render()"]
    
    sub:Rendering["SoundFont Synthesis Pipeline"]
    Code_Render --> AudioBuffer["PCM Audio Buffers"]
    AudioBuffer --> LevelNorm["Target Level Alignment by Role"]
    LevelNorm --> MasterSum["Master Sum & Peak Limiting"]
    MasterSum --> WAVFile["Mixed Output WAV File"]
    
    WAVFile --> History["schema.Generation Record"]
```
Sources: [internal/workbench/score.go:15-72](), [skills/yovoice/references/score.md:1-53](), [docs/score.md:1-123]()

---

## 4. System Mapping: Concepts to Code Entities

To bridge natural language operations and configuration formats to exact codebase locations, the mapping below links system features to their implementing packages and functions.

| Natural Language Concept / User Action | Implementing Go Package | Key Structs & Functions |
| :--- | :--- | :--- |
| **Score Validation & Limits** | `internal/schema` | `Score`, `ScoreTrack`, `ValidateScore()`, `ScoreIssue()` [internal/schema/score.go:13-162]() |
| **MIDI File Conversion** | `internal/score` | `MIDI()`, `FromMIDI()`, `ppq` [internal/score/midi.go:14-111]() |
| **SoundFont Synthesis & Mixing** | `internal/score` | `LoadSoundFont()`, `Render()` [internal/score/score_test.go:117-125]() |
| **Workbench Score Execution** | `internal/workbench` | `startScore()`, `Workbench` [internal/workbench/score.go:15-72]() |
| **CLI Score Commands** | `cmd/yovoice` | `score render`, `score midi`, `score from-midi` [docs/score.md:103-113]() |

Sources: [internal/schema/score.go:13-162](), [internal/score/midi.go:14-111](), [internal/workbench/score.go:15-72](), [docs/score.md:103-113]()

---

# Page: Interfaces: CLI, HTTP API, MCP and Agent Skill

# Interfaces: CLI, HTTP API, MCP and Agent Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice/main.go
- docs/cli.md
- docs/cli_zh.md
- internal/desktop/server.go
- internal/remote/api.go

</details>



This page provides a high-level overview of the non-GUI entrypoints exposed by yovoice [cmd/yovoice/main.go:29-58](). These interfaces allow headless execution, remote orchestration, local automation, and integration with AI coding assistants without relying on the React desktop workbench UI.

For deep technical details, implementation specifics, and parameter schemas, please refer to the child pages:
- [Command Line Interface](#3.1)
- [Remote HTTP API and MCP Server](#3.2)
- [Local API and Desktop RPC Bridge](#3.3)
- [Agent Skill](#3.4)

---

## Architecture and Interface Topology

yovoice exposes multiple orthogonal entrypoints that route commands and requests into the core `workbench.Workbench` [internal/remote/api.go:22-23]() and `desktop.Server` [internal/desktop/server.go:16-17]() layers. 

### Diagram: Interface Entrypoints and Core Execution Routes
```mermaid
graph TD
    CLI["CLI Command Execution"] -->|cmd/yovoice/main.go| WB[workbench.Workbench]
    RemoteHTTP["Remote HTTP API & MCP"] -->|internal/remote/api.go| WB
    DesktopUI["Desktop App WebView"] -->|internal/desktop/server.go| WB
    AgentSkill["Agent Skill SKILL.md"] -->|skills/yovoice| CLI
    AgentSkill -->|HTTP / MCP| RemoteHTTP
```
*Sources: [cmd/yovoice/main.go:1-70](), [internal/remote/api.go:21-34](), [internal/desktop/server.go:16-27]()*

---

## 3.1. Command Line Interface

The standalone Command Line Interface (CLI) is implemented in `cmd/yovoice` [cmd/yovoice/main.go:1-58]() and documented in `docs/cli.md` [docs/cli.md:1-116](). It provides complete headless control over model setup, voice importing, speech generation, and music score rendering.

Key capabilities include:
- **Service & Daemon Management**: Commands like `serve` and `mcp` enable running yovoice as a persistent HTTP/MCP server or a stdio-based Model Context Protocol subprocess [cmd/yovoice/main.go:29-32]().
- **Model and Voice Operations**: `setup`, `models list`, `models download`, `voices list`, and `voices import` manage local model weights and custom reference audio voices [cmd/yovoice/main.go:34-38]().
- **Headless Generation**: The `generate` command accepts text files or inline arguments, handling automatic audio conversion and output writing [cmd/yovoice/main.go:39-58]().
- **Music Score Rendering**: The `score` subcommand (`render`, `midi`, `from-midi`) processes music notation independently of the neural TTS inference engine [cmd/yovoice/main.go:40]().

For installation instructions, platform-specific binaries, flag definitions, and usage examples, see [Command Line Interface](#3.1).

*Sources: [cmd/yovoice/main.go:1-58](), [docs/cli.md:1-116]()*

---

## 3.2. Remote HTTP API and MCP Server

The remote API package (`internal/remote`) implements an authenticated HTTP server and an integrated Model Context Protocol (MCP) endpoint [internal/remote/api.go:1-52](). It is designed for secure headless deployments and remote machine orchestration.

Key design attributes:
- **Token Authentication**: Requires a minimum 32-character `YOVOICE_API_TOKEN` passed via the `Authorization: Bearer` header [internal/remote/api.go:39]() and rejects browser cross-origin requests [internal/remote/api.go:44-46]().
- **Asynchronous Task Management**: Supports submission, querying, cancellation, and downloading of generation jobs via `/v1/jobs/` and audio endpoints [internal/remote/api.go:53-64]().
- **MCP Integration**: Exposes model context protocol tools (such as score rendering and speech synthesis) via `/mcp` [internal/remote/api.go:48-51]().

### Diagram: Remote API and MCP Request Lifecycle
```mermaid
graph TD
    Client[RemoteClient] -->|Bearer Token & HTTP| Server[remote.API.ServeHTTP]
    Server -->|Auth OK & Non-Browser| Router{Request Path}
    Router -->|"/v1/generate"| Gen[remote.API.generate]
    Router -->|"/mcp"| MCP[remote.API.newMCPHandler]
    Router -->|"/v1/status"| Status[workbench.RuntimeReady]
    Gen -->|Call| WB[workbench.Workbench.Synthesize]
```
*Sources: [internal/remote/api.go:36-80](), [internal/remote/api.go:148-158]()*

For endpoint schemas, authentication rules, job states, and MCP tool declarations, see [Remote HTTP API and MCP Server](#3.2).

*Sources: [internal/remote/api.go:1-171]()*

---

## 3.3. Local API and Desktop RPC Bridge

The desktop server package (`internal/desktop`) bridges the native desktop host applications (macOS WKWebView and Windows WebView2) with the Go backend [internal/desktop/server.go:1-27](). 

Key characteristics:
- **Secured Local IPC**: Uses cookie-based secrets (`vw-...`) and strict loopback validation (`127.0.0.1`) to process frontend RPC calls (`/api/call`) [internal/desktop/server.go:55-60]() and Server-Sent Events (`/api/state-events`) [internal/desktop/server.go:90-113]().
- **Desktop RPC Methods**: Translates workbench operations and manages local API toggle settings (`localApi.enabled`, `localApi.port`) through `desktop.Server.call` [internal/desktop/server.go:35-53]().

For server configuration, IPC protocol details, and UI integration settings, see [Local API and Desktop RPC Bridge](#3.3).

*Sources: [internal/desktop/server.go:1-149]()*

---

## 3.4. Agent Skill

The Agent Skill package (`skills/yovoice`) provides standardized instructions and context templates for AI coding assistants (such as Claude Code, Cursor, and Claude Desktop) [docs/cli.md:112-116](). 

It packages CLI usage workflows, score formatting rules, and remote service connection guides, allowing AI agents to autonomously read text files, select voices, generate audio, and render musical arrangements [docs/cli.md:112-116]().

For setup instructions and agent skill definitions, see [Agent Skill](#3.4).

*Sources: [docs/cli.md:112-116]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice/main.go
- cmd/yovoice/main_test.go
- cmd/yovoice/score.go
- docs/cli.md
- docs/cli_zh.md
- scripts/package-cli.py
- skills/yovoice/SKILL.md

</details>



The Command Line Interface (CLI) provides a standalone, non-GUI entrypoint to `yovoice` for batch audio generation, music rendering, model catalog management, and Model Context Protocol (MCP) server integration. It enables local voice synthesis, score editing, and agentic workflows without requiring the React web UI or desktop host wrapper.

Sources: [cmd/yovoice/main.go:1-58](), [docs/cli.md:1-25]()

## Command Structure and Execution Flow

The CLI entrypoint is defined in `cmd/yovoice/main.go`, handling arguments, flags, process signaling, and JSON output formatting.

```mermaid
graph TD
    A["os.Args"] --> B["main() cmd/yovoice/main.go"]
    B --> C["run() cmd/yovoice/main.go"]
    C --> D{"Command Type"}
    D -->|"serve / mcp / status / setup / generate"| E["Parse Flags & data-dir"]
    D -->|"score"| F["runScore() cmd/yovoice/score.go"]
    D -->|"models / voices"| G["Parse Subcommand List/Download/Import"]
    E --> H["platform.Lock() Data Directory"]
    F --> I["score.Read() / score.Render()"]
    H --> J["Execute Workbench Action"]
    J --> K["JSON to stdout / Errors to stderr"]
```

Sources: [cmd/yovoice/main.go:60-101](), [cmd/yovoice/score.go:28-114]()

## Core Commands and Options

The CLI supports several primary verbs and subcommands, each mapping to underlying Go packages like `workbench`, `catalog`, and `score`.

| Command | Subcommands / Arguments | Description |
| --- | --- | --- |
| `serve` | `--listen`, `--tls-cert`, `--tls-key`, `--generation-timeout` | Starts a persistent HTTP API and `/mcp` server using `YOVOICE_API_TOKEN` [cmd/yovoice/main.go:31](). |
| `mcp` | `--generation-timeout` | Spawns a Model Context Protocol server over `stdio` for local AI agents [cmd/yovoice/main.go:32](). |
| `status` | `--data-dir`, `--json` | Reports system and storage lock status. |
| `setup` | `--backend metal\|cpu\|vulkan\|cuda\|cuda13` | Configures inference hardware backends [cmd/yovoice/main.go:34](). |
| `models` | `list`, `download MODEL` | Manages model catalogs and downloads from ModelScope, HuggingFace, or mirrors [cmd/yovoice/main.go:35-36](). |
| `voices` | `list`, `import FILE --name` | Manages reference voices for voice cloning [cmd/yovoice/main.go:37-38](). |
| `generate` | `--text`, `--text-file`, `--reference`, `--voice`, `--output` | Executes speech synthesis tasks [cmd/yovoice/main.go:39](). |
| `score` | `render`, `midi`, `from-midi` | Renders musical scores or converts between JSON scores and MIDI [cmd/yovoice/main.go:40](). |

Sources: [cmd/yovoice/main.go:29-58](), [docs/cli.md:26-84]()

### Speech Generation Flags

The `generate` command accepts comprehensive flags mapped to engine capabilities and model families (IndexTTS, VoxCPM2, OmniVoice, Breeze TTS 2, Qwen3-TTS, Kokoro):

- **Text Inputs**: `--text TEXT` or `--text-file FILE` (UTF-8 encoded text files) [cmd/yovoice/main.go:150-151]().
- **Cloning & Voices**: `--reference FILE` (1–60 seconds audio) or `--voice ID` [cmd/yovoice/main.go:152-153]().
- **Model Parameters**: `--model ID`, `--language zh|en|ja|es|ar`, `--speed 0.5–2` [cmd/yovoice/main.go:155-157]().
- **Advanced Options**: `--option KEY=JSON` (repeatable for custom engine knobs like `guidance_scale`) [cmd/yovoice/main.go:137-148]().

Sources: [cmd/yovoice/main.go:137-172](), [docs/cli.md:46-56]()

## Score Rendering Pipeline

The `score` command group (`cmd/yovoice/score.go`) handles music arrangement projects, rendering sound fonts via `go-meltysynth` without requiring the heavy AI inference engine process.

```mermaid
graph LR
    A["Score JSON / MIDI"] -->|"score.Read()"| B["score.Score Struct cmd/yovoice/score.go"]
    B --> C["installedSoundFont() catalog.Lookup()"]
    C -->|"score.LoadSoundFont()"| D["meltysynth SoundFont"]
    B --> E["score.Render()"]
    D --> E
    E -->|"Atomic link"| F["Temporary WAV .part"]
    F --> G["Final Output WAV & Stems"]
```

Sources: [cmd/yovoice/score.go:69-109]()

Key functions in `cmd/yovoice/score.go`:
- `runScore`: Validates subcommands (`render`, `midi`, `from-midi`), verifies extensions, and coordinates conversion [cmd/yovoice/score.go:28-114]().
- `installedSoundFont`: Ensures the SoundFont catalog item (e.g., `musescore-general-sf2`) is downloaded and acquired through `workbench.New` and `platform.Lock` [cmd/yovoice/score.go:116-149]().
- Atomic writing guards against partial outputs by rendering to `*output + ".part"` before linking [cmd/yovoice/score.go:102-106]().

Sources: [cmd/yovoice/score.go:28-149]()

## Packaging the Standalone CLI

Standalone CLI archives are packaged via `scripts/package-cli.py`, which compiles the Go binary with stripped debug symbols, packs bundled FFmpeg converters, Kokoro runtimes, documentation, and agent skills.

```mermaid
graph TD
    A["scripts/package-cli.py"] --> B["go build -trimpath -ldflags '-s -w'"]
    B --> C["scripts/build-ffmpeg.py (tools/ffmpeg)"]
    C --> D["scripts/package-kokoro-runtime.py (tools/kokoro)"]
    D --> E["Zip artifacts/yovoice-cli-<platform>.zip"]
    E --> F["Includes: Executable, tools/, docs/*.md, skills/yovoice/"]
```

Sources: [scripts/package-cli.py:1-44]()

The release script ensures that target binaries are built on matching hosts to bundle platform-native FFmpeg binaries correctly [scripts/package-cli.py:17-19](). The zip structure exposes `tools/` right beside the `yovoice` executable, enabling standalone execution without external dependencies [docs/cli.md:17-24]().

Sources: [scripts/package-cli.py:1-44](), [docs/cli.md:17-24]()

Sources: [cmd/yovoice/main.go:1-58](), [docs/cli.md:1-116](), [cmd/yovoice/score.go:1-165](), [scripts/package-cli.py:1-44]()

---

# Page: Remote HTTP API and MCP Server

# Remote HTTP API and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice/serve.go
- cmd/yovoice/serve_test.go
- docs/api.md
- docs/api_zh.md
- internal/desktop/server.go
- internal/remote/api.go
- internal/remote/api_test.go
- internal/remote/jobs.go
- internal/remote/mcp.go
- internal/remote/mcp_test.go
- web/browser-tests/product-ux.spec.ts

</details>



The `internal/remote` package provides a standalone remote HTTP API and Model Context Protocol (MCP) server [internal/remote/api.go:1](), [internal/remote/mcp.go:1](). It exposes speech and score synthesis engines to network clients and local integrations without requiring the full desktop React UI shell.

---

## 1. Authentication and Request Guardrails

Remote endpoints rely on pre-shared token authentication and security guardrails to restrict unauthorized access, cross-site interaction, and resource exhaustion [internal/remote/api.go:36]().

- **Bearer Token Verification**: Incoming requests must provide an `Authorization` header containing a valid token of at least 32 characters [internal/remote/api.go:39](). Verification uses constant-time comparison (`subtle.ConstantTimeCompare`) to mitigate timing attacks [internal/remote/api.go:6](), [internal/remote/api.go:39]().
- **CORS Block**: Requests bearing an `Origin` header are rejected with `403 Forbidden` to prevent browser-based cross-site request forgery [internal/remote/api.go:44]().
- **Content Limits**: Request bodies are capped (e.g., 1 MB for generation parameters [internal/remote/api.go:104](), 20 MB for voice uploads [internal/remote/api.go:88]()) to safeguard memory stability.

```mermaid
graph TD
    IncomingReq[""Incoming HTTP Request""] --> CheckAuth[""API.ServeHTTP (api.go:36)""]
    CheckAuth -->|"Token Length < 32 or Mismatch"| Unauthorized[""401 Unauthorized""]
    CheckAuth -->|"Origin Header Present"| Forbidden[""403 Forbidden""]
    CheckAuth -->|"Valid Token & No Origin"| RouteDispatch[""Route Handler Dispatch""]
```

Sources: [internal/remote/api.go:36-47]()

---

## 2. HTTP API Endpoints and Request Routing

The `API` struct implements `http.Handler`, routing endpoints under the `/v1/` namespace [internal/remote/api.go:22](), [internal/remote/api.go:36]().

| Method | Path | Handler Role |
| :--- | :--- | :--- |
| `GET` | `/v1/status` | Returns engine version, model activity, runtime state, and readiness [internal/remote/api.go:56]() |
| `GET` | `/v1/models` | Lists catalog metadata, installed weights, and parameter options [internal/remote/api.go:59]() |
| `GET` | `/v1/voices` | Returns saved reference voices [internal/remote/api.go:61]() |
| `POST` | `/v1/voices` | Imports binary audio payload as a reference voice (`ImportVoiceFrom`) [internal/remote/api.go:73](), [internal/remote/api.go:87]() |
| `POST` | `/v1/generate` | Synchronously generates audio, returning the resulting WAV file directly [internal/remote/api.go:75](), [internal/remote/api.go:103]() |
| `GET` | `/v1/audio/{id}` | Downloads a generated WAV file by ID [internal/remote/api.go:63](), [internal/remote/api.go:160]() |
| `PUT/GET/DELETE` | `/v1/jobs/{requestId}` | Submits, queries, or cancels asynchronous generation tasks [internal/remote/api.go:54](), [internal/remote/jobs.go:129]() |

The inference pipeline enforces single-engine execution concurrency via `API.busy` (`sync.Mutex`), returning `409 Conflict` (`errBusy`) when an inference request overlaps with an active generation or download operation [internal/remote/api.go:31](), [internal/remote/api.go:67](), [internal/remote/api.go:146]().

Sources: [internal/remote/api.go:36-171]()

---

## 3. Asynchronous Job Lifecycle and Task Queue

Long-running speech generation tasks can be managed asynchronously via `/v1/jobs/{requestId}` [internal/remote/api.go:54](), [internal/remote/jobs.go:16]().

- **Idempotency & Fingerprinting**: When a client submits a job via `PUT /v1/jobs/{requestId}`, the body is parsed and hashed via SHA-256 (`fingerprint`) [internal/remote/jobs.go:43](), [internal/remote/jobs.go:54](). Retrying with an identical `requestId` and identical parameters returns the existing job status [internal/remote/jobs.go:57](); reusing an ID with differing parameters results in `409 Conflict` (`errJobConflict`) [internal/remote/jobs.go:58](), [internal/remote/jobs.go:149]().
- **Memory Buffer**: Completed or terminated tasks are tracked in a fixed-size map (`API.jobs`) capped at 100 entries, evicting the oldest non-running job when full [internal/remote/jobs.go:30](), [internal/remote/jobs.go:70]().
- **Status States**: Jobs progress through `running`, `completed`, `failed`, `cancelled`, or `timed_out` [internal/remote/jobs.go:17](), [internal/remote/jobs.go:94]().

```mermaid
stateDiagram-v2
    [*] --> running : PUT /v1/jobs/{requestId} (submitJob)
    running --> completed : Synthesize finishes successfully
    running --> failed : Inference error or exception
    running --> timed_out : Context deadline exceeded
    running --> cancelled : DELETE /v1/jobs/{requestId}
    completed --> [*]
    failed --> [*]
    timed_out --> [*]
    cancelled --> [*]
```

Sources: [internal/remote/jobs.go:16-159]()

---

## 4. Model Context Protocol (MCP) Server and Tool Integration

The package embeds a Model Context Protocol server, accessible via HTTP (`/mcp`) or standard I/O streams for CLI use (`yovoice mcp`) [internal/remote/api.go:48](), [internal/remote/mcp.go:18](), [internal/remote/mcp.go:23]().

- **Transport Handling**: `API.newMCPHandler` initializes a streamable HTTP handler with stateless JSON responses and request cancellation propagation [internal/remote/mcp.go:18]().
- **Exposed Tools**:
  - `status`: Queries engine version and current operational activity [internal/remote/mcp.go:47]().
  - `list_models` & `list_voices`: Inspects available capabilities [internal/remote/mcp.go:51](), [internal/remote/mcp.go:54]().
  - `upload_voice`: Accepts Base64-encoded audio or a local file path (in stdio mode) [internal/remote/mcp.go:57]().
  - `generate` & `submit_generation`: Invokes synchronous or asynchronous speech synthesis [internal/remote/mcp.go:84](), [internal/remote/mcp.go:113]().
  - `render_score`: Parses a musical score schema (`schema.Score`), renders multi-track SoundFont audio using `go-meltysynth`, and returns download metrics [internal/remote/mcp.go:136]().

Sources: [internal/remote/mcp.go:1-175]()

---

## 5. Architecture-to-Code Mappings

### Bridge 1: HTTP API Request Lifecycle to Code Entities

```mermaid
graph TD
    UserClient[""HTTP Client / curl""] -->|"/v1/generate"| APIHandler[""API.ServeHTTP (api.go:36)""]
    APIHandler -->|"Parse & Validate JSON"| DecodeGen[""decodeGeneration (api.go:124)""]
    DecodeGen -->|"Check Concurrency Lock"| BusyLock[""API.busy.TryLock (api.go:67)""]
    BusyLock -->|"Execute Inference"| Synth[""API.generateAudio (api.go:148)""]
    Synth -->|"Call Workbench Core"| WorkbenchSyn[""Workbench.Synthesize (workbench/generation.go)""]
    WorkbenchSyn -->|"Serve WAV Output"| AudioStream[""API.audio (api.go:160)""]
```

Sources: [internal/remote/api.go:36-171]()

### Bridge 2: MCP Tool Invocation to Code Functions

```mermaid
graph TD
    MCPClient[""MCP Protocol Client""] -->|"/mcp (Streamable HTTP)"| MCPHandler[""API.newMCPHandler (mcp.go:18)""]
    MCPHandler -->|"Dispatch Tool Call"| ToolRouter[""mcp.AddTool Registry (mcp.go:39)""]
    ToolRouter -->|"render_score tool"| ScoreRender[""Score Parsing & SoundFont Render (mcp.go:136)""]
    ToolRouter -->|"submit_generation tool"| JobSubmit[""API.submitJob (jobs.go:43)""]
    ToolRouter -->|"upload_voice tool"| VoiceImport[""Workbench.ImportVoiceFrom (api.go:87)""]
```

Sources: [internal/remote/mcp.go:18-175](), [internal/remote/jobs.go:43-114]()

---

# Page: Local API and Desktop RPC Bridge

# Local API and Desktop RPC Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/desktop/concurrency_test.go
- internal/desktop/local_api.go
- internal/desktop/local_api_test.go
- internal/desktop/rpc.go
- internal/desktop/rpc_test.go
- internal/schema/schema.go
- internal/workbench/concurrency_test.go
- internal/workbench/local_api.go
- internal/workbench/media.go
- web/src/features/settings/local-api-settings.tsx
- web/src/shared/lib/preview-backend.ts

</details>



The Local API and Desktop RPC Bridge provides the core communication infrastructure linking the React web user interface and external HTTP/MCP clients to the Go backend service (`yovoice-service`). This page covers the implementation of the desktop RPC dispatcher (`internal/desktop/rpc.go`), the local HTTP API runner (`internal/desktop/local_api.go`), persistent token and port management (`internal/workbench/local_api.go`), and the matching React settings UI (`web/src/features/settings/local-api-settings.tsx`).

---

## 1. Desktop RPC Dispatcher (`rpc.go`)

The desktop IPC and RPC layer coordinates messages from native host wrappers (macOS Swift / Windows WPF) or local webviews. The entrypoint is the `Call` function located in `internal/desktop/rpc.go`, which decodes incoming JSON payloads, routes them to the `workbench.Workbench` service methods, records execution duration, and handles error diagnostics.

```go
func Call(ctx context.Context, w *workbench.Workbench, method string, data json.RawMessage) (result any, callErr error)
```

If a method invocation exceeds 10 seconds or fails, it writes structured logs to the diagnostics engine via `diag.Log`. Supported methods include state queries (`state.get`), draft persistence (`draft.save`), media management (`media.rename`, `media.delete`), and score operations (`score.import`, `score.export`).

```mermaid
graph TD
    UI["Frontend Client UI"] -->|"POST /api/call"| Server["desktop.Server"]
    Server -->|"desktop.Call(ctx, w, method, data)"| Dispatcher{{"Switch method"}}
    Dispatcher -->|"state.get"| StateGet["w.Store.Read()"]
    Dispatcher -->|"draft.save"| DraftSave["w.SaveDraft(d)"]
    Dispatcher -->|"score.import"| ScoreImport["score.read(p.Path)"]
    Dispatcher -->|"media.delete"| MediaDelete["w.DeleteMedia(kind, id)"]
    Dispatcher -->|Unsupported| Err["msg.ErrMethodUnsupported"]

    style Dispatcher fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Desktop RPC Bridge Data Flow from UI to Backend Code Entities.*

Sources: [internal/desktop/rpc.go:17-195](), [internal/workbench/media.go:50-206]()

---

## 2. Local API Server and Lifecycle (`local_api.go`)

The `LocalAPI` struct manages a secondary HTTP server bound to `127.0.0.1` on a configurable port. This enables external scripts, CLI utilities, and AI coding assistants to submit audio generation jobs programmatically using Bearer token authentication.

```go
type LocalAPI struct {
	Workbench *workbench.Workbench
	Context context.Context
	mu      sync.Mutex
	server  *http.Server
	stop    context.CancelFunc
	port    int
	token   string
	failure error
	closed  bool
}
```

The `Apply()` method inspects saved settings, provisions a `net.Listen` listener on `tcp4`, and initializes an `http.Server` running `remote.API` handlers with a 90-second read timeout. If a port collision occurs, it traps the network error, sets `ErrLocalAPIPortInUse`, and records a `local_api.listen_failed` diagnostic event.

```mermaid
graph TD
    Client["External HTTP/MCP Client"] -->|"GET /v1/status (Bearer Token)"| HTTPServer["http.Server (remote.API)"]
    HTTPServer -->|"Auth Check"| TokenValidation{"Token Match?"}
    TokenValidation -->|Yes| WorkbenchExec["workbench.Workbench"]
    TokenValidation -->|No| Unauthorized["401 Unauthorized"]

    style TokenValidation fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Local HTTP API Authentication and Request Routing.*

Sources: [internal/desktop/local_api.go:16-122](), [internal/desktop/local_api_test.go:45-122]()

---

## 3. Persistent Settings and Token Management (`workbench/local_api.go`)

Local API configurations—including the enabled flag, port number, and secret bearer token—are stored inside the SQLite-backed state store's private key-value bucket under the `localAPIPrivate` key (`localApi`).

```go
type LocalAPISettings struct {
	Enabled bool   `json:"enabled"`
	Port    int    `json:"port"`
	Token   string `json:"token"`
}
```

When `LocalAPI()` is called for the first time, if no token exists, a cryptographically secure 32-byte random hex string is generated via `crypto/rand`:

```go
func newAPIToken() (string, error) {
	b := make([]byte, 32)
	if _, e := rand.Read(b); e != nil {
		return "", e
	}
	return hex.EncodeToString(b), nil
}
```

The token is intentionally excluded from the main state broadcast objects to prevent accidental exposure to frontend clients or logs.

Sources: [internal/workbench/local_api.go:1-83](), [internal/desktop/local_api_test.go:45-66]()

---

## 4. Web UI Settings Component (`local-api-settings.tsx`)

The React settings panel located at `web/src/features/settings/local-api-settings.tsx` provides controls for managing the local API service directly from the UI. It queries the backend via `call('localApi.get')` and issues updates through `localApi.save` and `localApi.resetToken`.

Key features implemented in the settings component:
- **Status Indicator**: Uses `<StatusDot>` to reflect whether the service is running successfully or encountering a port collision error.
- **Port Validation**: Restricts input fields to numeric values up to 5 digits, triggering saves on blur or enter keys.
- **Token Management**: Exposes a masked password input paired with a one-click clipboard copy hook (`useClipboard`) and a token reset action.
- **Example Command Generator**: Renders a pre-formatted `<CodeBlock>` displaying a curl command configured with the active port and bearer token.

Sources: [web/src/features/settings/local-api-settings.tsx:1-62]()

---

# Page: Agent Skill

# Agent Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice/main_test.go
- cmd/yovoice/score.go
- skills/yovoice/SKILL.md
- skills/yovoice/references/remote.md
- skills/yovoice/references/setup.md

</details>



The `skills/yovoice/` directory houses the agent skill pack designed for AI coding assistants and autonomous agents interacting with `yovoice` [skills/yovoice/SKILL.md:1-4](). This page documents the instruction manifest (`SKILL.md`), setup guidelines, remote HTTP/MCP integration protocols, and score rendering routines that enable agents to execute speech synthesis, voice cloning, and music composition tasks without requiring a full desktop graphical interface installation [skills/yovoice/SKILL.md:3]().

---

## Skill Manifest and Execution Directives

The core skill definition is established in `skills/yovoice/SKILL.md`, which structures agent decision-making across two primary execution paradigms: **Remote Services** (via MCP or HTTP APIs) and **Local CLI execution** [skills/yovoice/SKILL.md:8-13]().

### Execution Mode Selection
1. **Remote-First Strategy**: If a user specifies a remote service endpoint or an available MCP connection is active, the agent reuses that remote service, referencing `references/remote.md` [skills/yovoice/SKILL.md:10](). In this mode, clients do not need local CLI binaries, audio runtimes, or heavy GGUF models.
2. **Local CLI Strategy**: When local inference is chosen, the agent verifies CLI availability via `yovoice --help` and checks system status with `yovoice status --json` [skills/yovoice/SKILL.md:16](). 
3. **Data Directory Isolation**: Agents respect existing user data roots (defaulting to `~/.yovoice`) or isolated directories designated via `--data-dir` [skills/yovoice/SKILL.md:33](). If an existing workspace is locked by another instance or the desktop application, agents instantiate a separate path without terminating background user tasks [skills/yovoice/SKILL.md:33]().

### Batch Text Input Handling
To prevent shell escaping errors and command-line length limits when handling extended narration scripts, agents write long plain-text bodies to UTF-8 encoded files before passing them to the generation CLI:

```sh
yovoice generate --text-file narration.txt --reference voice.wav --model index-2.5-q8 --language zh --speed 1 --output narration.wav --json
```
[skills/yovoice/SKILL.md:42-46]()

Sources: `skills/yovoice/SKILL.md`

---

## Engine, Model, and Runtime Setup Reference

Detailed configuration procedures for local backends and model weights are specified in `skills/yovoice/references/setup.md`.

### Runtime Engine Setup
The `yovoice setup` command downloads and verifies the `audio.cpp` inference engine (targeting `v0.9.1`) without pulling heavy model weights [skills/yovoice/references/setup.md:9-12](). 

| Platform | Supported Backends | Invocation Flag |
| --- | --- | --- |
| macOS Apple Silicon | Metal, CPU | `yovoice setup --backend metal` or `--backend cpu` [skills/yovoice/references/setup.md:16]() |
| Windows x64 | CPU, Vulkan, CUDA 12.4, CUDA 13.3 | `yovoice setup --backend cpu`, `--backend vulkan`, `--backend cuda`, or `--backend cuda13` [skills/yovoice/references/setup.md:17]() |
| Linux x64 | CPU, Vulkan | `yovoice setup --backend cpu` or `--backend vulkan` [skills/yovoice/references/setup.md:18]() |

The CLI automatically handles platform-specific binary extraction, checksum verification via SHA-256, and runtime validation [skills/yovoice/references/setup.md:20]().

### Model Catalog and Downloads
Model registries are managed via explicit subcommands:
* `yovoice models list --json`: Inspects installed models and catalogs [skills/yovoice/references/setup.md:27]()
* `yovoice models download <model-id>`: Pulls weights from designated sources (`modelscope`, `huggingface`, or `mirror`) with resume support and SHA-256 validation [skills/yovoice/references/setup.md:28-46]()

Bundled within both desktop applications and standalone CLI archives is a custom-stripped build of FFmpeg (version `8.1.2`), located in the `tools/` sibling directory, restricted to offline audio decoding, resampling, and WAV generation [skills/yovoice/references/setup.md:52-55]().

Sources: `skills/yovoice/references/setup.md`

---

## Remote Operations and MCP Reference

When operating in remote environments, agents interact with `yovoice` servers via Streamable HTTP Model Context Protocol (MCP) endpoints or RESTful HTTP APIs, detailed in `skills/yovoice/references/remote.md`.

### MCP Server Configuration
A running `yovoice serve` instance exposes its MCP transport at `/mcp` [skills/yovoice/references/remote.md:34](). Agents configure clients using Streamable HTTP JSON structures:

```json
{
  "mcpServers": {
    "yovoice": {
      "type": "http",
      "url": "http://服务器地址:8080/mcp",
      "headers": {
        "Authorization": "Bearer 服务端Token"
      }
    }
  }
}
```
[skills/yovoice/references/remote.md:34-46]()

### HTTP Job Lifecycle
For standard HTTP interactions, asynchronous generation follows a strict job lifecycle using a 32-character hexadecimal `requestId` generated via random sampling:

1. **Upload Reference Voice**: `POST /v1/voices` with binary payload or multipart data to acquire a unique voice identifier [skills/yovoice/references/remote.md:57-60]().
2. **Submit Job**: `PUT /v1/jobs/$REQUEST_ID` passing JSON configuration parameters (`text`, `modelId`, `voiceId`) [skills/yovoice/references/remote.md:70-73]().
3. **Poll Status**: `GET /v1/jobs/$REQUEST_ID` until the state transitions to `completed`, `failed`, `cancelled`, or `timed_out` [skills/yovoice/references/remote.md:26]().
4. **Download Audio**: Retrieve the resulting media stream via `GET /v1/audio/$ID` using the identical `Authorization: Bearer` token [skills/yovoice/references/remote.md:81-82]().

Sources: `skills/yovoice/references/remote.md`

---

## Score Rendering and Music Composition

Music composition and MIDI-to-audio rendering workflows are governed by `cmd/yovoice/score.go` alongside score documentation [skills/yovoice/score.go:20-26]().

### Score CLI Subcommands
The `yovoice score` namespace exposes three fundamental actions:
* `yovoice score render FILE --output WAV`: Renders a score JSON or MIDI file into a master mix WAV and optional individual stems [skills/yovoice/score.go:21,50]()
* `yovoice score midi FILE --output MID`: Converts score JSON into standard MIDI files [skills/yovoice/score.go:22]()
* `yovoice score from-midi FILE --output JSON`: Ingests standard MIDI files and exports structured score JSON [skills/yovoice/score.go:23]()

### SoundFont Resolution and Atomic Rendering
Before a score can be rendered, the SoundFont package (`musescore-general-sf2`) must be installed [skills/yovoice/score.go:25](). The internal function `installedSoundFont()` validates the target data directory lock via `platform.Lock()` and inspects installed items in the workbench store [cmd/yovoice/score.go:116-149]():

```go
func installedSoundFont(root, id string) (string, error) {
	if m, err := catalog.Lookup(id); err != nil || m.Family != "soundfont" {
		return "", fmt.Errorf("未知音色库：%s", id)
	}
    // ... validates directory lock and scans store models ...
}
```
[cmd/yovoice/score.go:116-149]()

To prevent corrupted files during rendering failure or cancellation, `runScore` writes output data to a temporary staging file (`.part`) before executing an atomic link operation to the final output path [cmd/yovoice/score.go:102-108]():

```go
temp := *output + ".part"
defer os.Remove(temp)
e = score.Render(ctx, sf, s, temp, stems, progressCallback)
if e == nil {
    e = os.Link(temp, *output)
}
```
[cmd/yovoice/score.go:102-108]()

Sources: `cmd/yovoice/score.go`, `skills/yovoice/SKILL.md`

---

## Architecture Bridges: Natural Language Space to Code Entity Space

The following diagrams bridge high-level natural language agent workflows with exact Go functions, CLI flags, and HTTP endpoints implemented in the codebase.

### Diagram 1: Score Rendering & CLI Command Mapping

Title: "Natural Language Score Commands to Go Execution Flow"

```mermaid
graph TD
    A["Agent Natural Language Request"] -->|"yovoice score render"| B["runScore() cmd/yovoice/score.go:29"]
    B --> C["installedSoundFont() cmd/yovoice/score.go:116"]
    C --> D["catalog.Lookup() internal/catalog"]
    C --> E["platform.Lock() internal/platform"]
    B --> F["score.LoadSoundFont() internal/score"]
    B --> G["score.Render() internal/score"]
    G --> H["Atomic File Link (.part -> .wav) cmd/yovoice/score.go:102"]
    
    sub5["Code Entity Space"]
    B
    C
    D
    E
    F
    G
    H
```
Sources: `cmd/yovoice/score.go`, `skills/yovoice/SKILL.md`

### Diagram 2: Remote Job Lifecycle & API Dispatch Mapping

Title: "Agent Remote Tool Calls to HTTP Server Endpoints"

```mermaid
graph TD
    NL1["Agent Tool: upload_voice"] -->|"POST /v1/voices"| API1["api.go handleUploadVoice"]
    NL2["Agent Tool: submit_generation"] -->|"PUT /v1/jobs/$REQUEST_ID"| API2["jobs.go SubmitJob"]
    NL3["Agent Tool: get_generation"] -->|"GET /v1/jobs/$REQUEST_ID"| API3["jobs.go QueryJob"]
    NL4["Agent Tool: Download Audio"] -->|"GET /v1/audio/$ID"| API4["api.go DownloadAudio"]
    
    API2 --> WB["workbench.New() internal/workbench"]
    API3 --> MEM["In-Memory Task Registry"]
    
    sub6["Code Entity Space"]
    API1
    API2
    API3
    API4
    WB
    MEM
```
Sources: `skills/yovoice/references/remote.md`, `cmd/yovoice/main_test.go`

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/browser-tests/performances.spec.ts
- web/src/app/app.tsx
- web/src/app/workbench-chrome.tsx
- web/src/features/library/characters.tsx
- web/src/features/library/projects.tsx

</details>



The `web/src` directory contains the React and TypeScript workbench UI for `yovoice`. It serves as the primary graphical interface for local-first audio and music creation, communicating with the Go backend service over HTTP and Server-Sent Events (SSE). 

This is a parent page providing a high-level overview of the workbench architecture, app shell, creation studios, project types, asset management, and design systems. Detailed technical breakdowns are maintained in the respective child pages linked below.

---

## 4.1 App Shell, Navigation and State Session

The application entry point initializes global state subscriptions and restores the active drafting session before mounting the chrome layout. The shell provides collapsible sidebar navigation, top-level routing, notification banners, and draft persistence through local storage and backend synchronization.

For details, see [App Shell, Navigation and State Session](#4.1).

Sources:
- `web/src/app/app.tsx:1-40`
- `web/src/app/workbench-chrome.tsx:1-102`

---

## 4.2 Speech Creation Studio

The speech creation studio (`features/create`) manages text and story-based synthesis workflows. It provides a rich text editing interface, speaker assignment avatars, subtitle parsing tools, pronunciation customization, and model-specific configuration parameters for backends such as Kokoro and Vox.

For details, see [Speech Creation Studio](#4.2).

Sources:
- `web/src/app/workbench-chrome.tsx:1-102`
- `web/src/features/library/projects.tsx:22-65`

---

## 4.3 Media Timeline and Playback

The media feature set (`features/media`) implements a multi-track timeline editor supporting audio clip splitting, ripple deletion, audio ducking, snapping, and timeline rendering. It integrates with a waveform audio player, voice picker dialogs, and real-time level meters.

For details, see [Media Timeline and Playback](#4.3).

Sources:
- `web/src/app/workbench-chrome.tsx:78-81`

---

## 4.4 Music Projects

Music projects (`features/music`) provide an editing workspace tailored for song creation. This includes lyric alignment, style preset management, history takes, instrumental toggles, and a now-playing stage with specialized song cover graphics.

For details, see [Music Projects](#4.4).

Sources:
- `web/src/features/library/projects.tsx:78-85`

---

## 4.5 Score Projects

Score projects (`features/score`) deliver a MIDI-compatible arrangement canvas and score inspector. Users can edit multi-track musical compositions, adjust tempos, handle SoundFont assignments, and execute import/export workflows directly from the browser UI.

For details, see [Score Projects](#4.5).

Sources:
- `web/src/features/library/projects.tsx:81-85`

---

## 4.6 Library, Projects and Characters

The library module (`features/library`) coordinates media archives, project templates, character definitions, and voice editors. It features specialized visual metaphors such as ticket stamps, record covers, and tape sleeves to distinguish content categories.

For details, see [Library, Projects and Characters](#4.6).

Sources:
- `web/src/features/library/projects.tsx:22-135`
- `web/src/features/library/characters.tsx:21-91`

---

## 4.7 Settings and AI Composer UI

The settings module (`features/settings`) manages general application preferences, AI provider connections, model package catalogs, storage locations, and software update channels. It also exposes shared AI composer widgets and Orca integration controls.

For details, see [Settings and AI Composer UI](#4.7).

Sources:
- `web/src/app/workbench-chrome.tsx:42-76`

---

## 4.8 Design System, Styles and i18n

The UI is styled using CSS cascade layers, layout tokens, and the `yovoice-paper` theme (`styles.css`). It relies on a shared primitive library from `@astryxdesign/core` and provides dual-language localization catalogs (`en` and `zh-cn`) with specialized formatting utilities.

For details, see [Design System, Styles and i18n](#4.8).

Sources:
- `web/src/app/workbench-chrome.tsx:47`
- `web/src/features/library/projects.tsx:26-59`

---

## UI Architecture & Code Mapping

The following diagram bridges the natural language space of the workbench interface to the underlying React component structure.

Title: Workbench Component Topology

```mermaid
graph TD
  App["App"] --> LocaleShell["LocaleShell"]
  LocaleShell --> WorkbenchChrome["WorkbenchChrome"]
  
  WorkbenchChrome --> SidebarNav["SidebarNav"]
  WorkbenchChrome --> NewProject["NewProject"]
  WorkbenchChrome --> ProjectsView["Projects"]
  WorkbenchChrome --> CharacterEditor["CharacterEditor"]
  WorkbenchChrome --> Settings["Settings"]
  
  CharacterEditor --> Studio["Studio"]
  CharacterEditor --> Inspector["Inspector"]
  CharacterEditor --> Player["Player"]

  classDef component fill:#fff,stroke:#000,stroke-width:1px;
  class App,LocaleShell,WorkbenchChrome,SidebarNav,NewProject,ProjectsView,CharacterEditor,Settings,Studio,Inspector,Player component;
```

Sources:
- `web/src/app/app.tsx:11-40`
- `web/src/app/workbench-chrome.tsx:46-102`
- `web/src/features/library/projects.tsx:22-97`
- `web/src/features/library/characters.tsx:21-91`

---

## Library and Editing Workflow Mapping

This second diagram illustrates how the project management and character editing layers map to their respective module implementations.

Title: Library and Character Entity Flow

```mermaid
graph LR
  UserAction["User Action"] --> NewProj["NewProject"]
  NewProj --> ReadImport["readImport"]
  NewProj --> CreateDraft["createDraft"]
  
  UserAction --> ProjList["Projects"]
  ProjList --> FilterDrafts["Filtered Drafts"]
  ProjList --> SaveDraft["save()"]
  
  UserAction --> CharEdit["CharacterEditor"]
  CharEdit --> GenPreview["character.preview"]
  CharEdit --> SaveChar["character.save"]

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class UserAction,NewProj,ReadImport,CreateDraft,ProjList,FilterDrafts,SaveDraft,CharEdit,GenPreview,SaveChar codeEntity;
```

Sources:
- `web/src/features/library/projects.tsx:22-97`
- `web/src/features/library/characters.tsx:21-91`

---

# Page: App Shell, Navigation and State Session

# App Shell, Navigation and State Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/workbench/diagnostics_test.go
- internal/workbench/drafts.go
- internal/workbench/reconcile.go
- internal/workbench/storage.go
- internal/workbench/storage_test.go
- web/browser-tests/performances.spec.ts
- web/src/app/app.tsx
- web/src/app/notifications.tsx
- web/src/app/pronunciation-dialog.tsx
- web/src/app/use-draft-session.ts
- web/src/app/workbench-chrome.tsx
- web/src/features/library/characters.tsx
- web/src/features/library/projects.tsx
- web/src/shared/lib/bridge.ts
- web/src/shared/lib/client.ts

</details>



This page documents the web application shell and core runtime architecture implemented under `web/src/app/`. The app shell is responsible for application initialization, reactive view layout chrome, page navigation routing, debounced draft session persistence, notification handling, and client-server communication bridging between the React frontend and the backend Go service (or preview mock environment).

---

## 1. Application Bootstrapping and Entrypoint

The application entrypoint (`App`) handles initial state loading, subscription to reactive state changes, default project restoration, and UI locale bootstrapping [web/src/app/app.tsx:10-40]().

When mounted, `App` invokes `subscribe(setState)` to listen for real-time state broadcasts and fetches the initial application state using `call('state.get')` [web/src/app/app.tsx:18-19](). It normalizes the active UI locale, resolves the default voice model identifier from the active model catalog, and attempts to restore the last active draft ID stored in `localStorage` under `yovoice-active-project` [web/src/app/app.tsx:21-32](). If no saved draft exists, it falls back to the most recently updated project or initializes a new default text draft [web/src/app/app.tsx:31-32]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ApplicationEntrypoint"]
    B["BackendStateSubscriber"]
    C["LocaleShellBootstrapper"]
  end
  subgraph "CodeEntitySpace"
    D["App(web/src/app/app.tsx:11)"]
    E["subscribe(web/src/shared/lib/client.ts:10)"]
    F["LocaleShell(web/src/app/locale-shell.tsx)"]
  end
  A --> D
  B --> E
  C --> F
```

Sources: `[web/src/app/app.tsx:1-40]`, `[web/src/shared/lib/client.ts:10-16]()`

---

## 2. Layout Chrome and Navigation (`workbench-chrome.tsx` & `sidebar-nav.tsx`)

`WorkbenchChrome` coordinates the main workbench UI, including sidebar resizing, page navigation, active view rendering, and inspector panel management [web/src/app/workbench-chrome.tsx:46-102](). 

The workbench supports multiple views (`text`, `story`, `music`, `score`, `characters`, `settings`) with the active page state synchronized into `localStorage` under `yovoice-active-page` [web/src/app/workbench-chrome.tsx:57-71](). The component updates draft session activity status via `setActive` whenever the user navigates into or out of primary authoring workspaces (`'create'` or `'history'`) [web/src/app/workbench-chrome.tsx:72-73]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["WorkbenchLayoutChrome"]
    B["ResizableSidebarNavigator"]
    C["InspectorPanelToggle"]
  end
  subgraph "CodeEntitySpace"
    D["WorkbenchChrome(web/src/app/workbench-chrome.tsx:46)"]
    E["SidebarNav(web/src/app/sidebar-nav.tsx)"]
    F["toggleInspectorPanel(web/src/app/workbench-chrome.tsx:94)"]
  end
  A --> D
  B --> E
  C --> F
```

Sources: `[web/src/app/workbench-chrome.tsx:1-102]`, `[web/src/app/app.tsx:1-40]()`

---

## 3. Draft State Management and Persistence (`use-draft-session.ts`)

The `useDraftSession` hook manages draft auto-saving, explicit persistence triggers, and deletion workflows with strict write sequencing [web/src/app/use-draft-session.ts:8-93]().

To prevent excessive disk writes during rapid typing or parameter adjustment, modifications are debounced using a `setTimeout` timer (350ms) [web/src/app/use-draft-session.ts:33-37](). A sequence counter (`saveSequence`) and a promise chain (`pendingSave`) serialize concurrent update requests to ensure updates are flushed in order without race conditions [web/src/app/use-draft-session.ts:22-25](). When an authoring session becomes inactive or unmounts, any pending unpersisted modifications are written immediately via `window.__workbenchDraft` [web/src/app/use-draft-session.ts:41-53]().

```mermaid
sequenceDiagram
  participant UI as "WorkbenchChrome"
  participant Session as "useDraftSession"
  participant Backend as "ClientRPC(draft.save)"
  UI->>Session: "change(patch)"
  Session->>Session: "setDraft() & setDraftPersisted(true)"
  Session->>Session: "setTimeout(350ms)"
  Note over Session: "Debounce Window Expires"
  Session->>Backend: "call('draft.save', draft)"
  Backend-->>Session: "Promise Resolved"
  Session->>Session: "setSaving(false)"
```

Sources: `[web/src/app/use-draft-session.ts:1-96]`, `[internal/workbench/drafts.go:12-71]()`

---

## 4. Notifications, Errors, and Activity Progress (`notifications.tsx`)

The `Notifications` component renders global alerts, error banners, background model download/import progress meters, and AI composition status notices [web/src/app/notifications.tsx:33-52]().

Dismissed notifications and model tasks are persisted in `localStorage` (`yovoice-dismissed-task` and `yovoice-dismissed-model-task`) to prevent repetitive alerts from reappearing across reloads after a user closes them [web/src/app/notifications.tsx:35-43]().

Sources: `[web/src/app/notifications.tsx:1-52]()`

---

## 5. Client/Bridge Transport Layer (`client.ts` & `bridge.ts`)

The transport layer abstracts communication between the React web UI and the backend service. Depending on whether the application runs inside a native desktop shell (WebView2 or WKWebView) or a browser preview environment, `client.ts` routes requests dynamically [web/src/shared/lib/client.ts:7-16]().

`bridge.ts` inspects `window.chrome?.webview` to determine desktop availability (`isDesktop`) [web/src/shared/lib/bridge.ts:7-8](). It manages asynchronous RPC round-trips by generating unique correlation IDs (`crypto.randomUUID()`), tracking pending promises with a 120-second timeout mechanism (except for long-running operations like storage directory relocation), and dispatching inbound state broadcasts [web/src/shared/lib/bridge.ts:11-41]().

Sources: `[web/src/shared/lib/client.ts:1-43]`, `[web/src/shared/lib/bridge.ts:1-51]()`

---

# Page: Speech Creation Studio

# Speech Creation Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/workbench/library_test.go
- internal/workbench/product_test.go
- internal/workbench/subtitles_test.go
- internal/workbench/timeline.go
- internal/workbench/timeline_test.go
- web/browser-tests/workbench.spec.ts
- web/src/features/create/inspector.tsx
- web/src/features/create/kokoro-controls.tsx
- web/src/features/create/reference-controls.tsx
- web/src/features/create/setup-checklist.tsx
- web/src/features/create/subtitle-parser.ts
- web/src/features/create/subtitles.tsx
- web/src/features/create/vox-controls.tsx
- web/src/features/music/music-inspector.tsx
- web/src/features/score/score-inspector.tsx

</details>



The Speech Creation Studio (`web/src/features/create`) is the primary authoring workspace in yovoice. It provides a real-time text-to-speech workbench featuring a dynamic inspector panel, multi-speaker subtitle editing, structured parsing for external subtitle files, model-specific parameter adjustments (Kokoro, Vox, Reference, and Breeze models), and an inline setup checklist that resolves missing dependencies directly within the UI.

Sources: [web/src/features/create/inspector.tsx:1-94](), [web/src/features/create/setup-checklist.tsx:10-78]()

---

## 1. Studio Layout and Inspector Architecture

The core orchestration of the creation studio is managed by the `Inspector` component [web/src/features/create/inspector.tsx:50-54](). It consumes the current draft object (`Draft`), application state (`State`), and model catalog (`ModelPackage[]`) to render context-aware parameter groups. 

The inspector dynamically adjusts based on the selected model family and generation mode. It supports four primary expression modes: speaker-following, reference audio演绎, vector/emotion adjustment, and direct text guidance [web/browser-tests/workbench.spec.ts:7-45](). It also monitors background generation tasks, computing elapsed time via reactive effects and displaying real-time progress indicators [web/src/features/create/inspector.tsx:58-84]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Speech Creation Studio"] --> B["Inspector Panel"]
      B --> C["Model Selector"]
      B --> D["Emotion/Expression Tuning"]
      B --> E["Generation Action & Status"]
    end
    subgraph "Code Entity Space"
      B --> F["Inspector(web/src/features/create/inspector.tsx:50-54)"]
      C --> G["ModelSelector(web/src/features/create/model-selector.tsx)"]
      D --> H["emotionPresets(web/src/features/create/inspector.tsx:24-37)"]
      E --> I["generate / cancel(web/src/features/create/inspector.tsx:50-54)"]
    end
```
*Figure 1: Component topology bridging the inspector UI to underlying code artifacts.*

Sources: [web/src/features/create/inspector.tsx:50-94](), [web/browser-tests/workbench.spec.ts:7-45]()

---

## 2. Dynamic Setup Checklist

Before initiating synthesis, the `SetupChecklist` component evaluates prerequisites using the `setupSteps` function [web/src/features/create/setup-checklist.tsx:10-23](). It validates three distinct dependency categories:
1. **Model Presence**: Checks whether the target model (or multi-speaker substitute) is present in `state.models` [web/src/features/create/setup-checklist.tsx:16-19]().
2. **Inference Engine**: Verifies if the runtime environment is usable and the model engine version is satisfied (`runtimeUsable` and `modelEngineReady`) [web/src/features/create/setup-checklist.tsx:20]() (skipped for score projects).
3. **Voice Selection**: Ensures a valid voice reference is bound if required by text-to-speech modes [web/src/features/create/setup-checklist.tsx:21]().

If any condition fails, inline action buttons let users trigger downloads (`model.download`) or runtime installation (`runtime.install`) directly from the creation view without navigating away [web/src/features/create/setup-checklist.tsx:45-61]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Setup Checklist Validation"] --> B["Check Model Download Status"]
      A --> C["Check Inference Engine Compatibility"]
      A --> D["Check Voice Reference Binding"]
    end
    subgraph "Code Entity Space"
      B --> E["setupSteps(web/src/features/create/setup-checklist.tsx:10-23)"]
      C --> F["runtimeUsable / modelEngineReady(web/src/features/create/setup-checklist.tsx:20)"]
      D --> G["requiresVoice(web/src/features/create/setup-checklist.tsx:21)"]
      E --> H["call('model.download')(web/src/features/create/setup-checklist.tsx:57)"]
    end
```
*Figure 2: Setup validation flow mapping state inspection to backend execution triggers.*

Sources: [web/src/features/create/setup-checklist.tsx:10-78]()

---

## 3. Subtitle Management and Parsing

For narrative projects and multi-speaker audio dramas, the studio provides `SubtitleEditor` and `CueText` components (`web/src/features/create/subtitles.tsx`) [web/src/features/create/subtitles.tsx:17-36,60-60](). Subtitle entries are synchronized with the draft's text buffer while preserving granular speaker metadata, cue timings, and audio status markers [web/src/features/create/subtitles.tsx:68-80]().

External subtitle ingestion is handled by `SubtitleParser` (`web/src/features/create/subtitle-parser.ts`) [web/src/features/create/subtitle-parser.ts:6-63](). It accepts multiple subtitle formats:
* **SubRip (`.srt`) & WebVTT (`.vtt`)**: Parses timestamp blocks and extracts inline speaker tags (`<v Name>`) [web/src/features/create/subtitle-parser.ts:40-59]().
* **Advanced SubStation Alpha (`.ass` / `.ssa`)**: Inspects `[Events]` sections, maps format fields (`start`, `end`, `actor`/`name`, `text`), strips styling tags (`{...}`), and normalizes line breaks [web/src/features/create/subtitle-parser.ts:24-39]().

Parsed structures are validated against strict length boundaries (maximum 2,000 cues, 100 speakers, and 12,000 total characters) before committing to the document state [web/src/features/create/subtitle-parser.ts:60-60]().

Sources: [web/src/features/create/subtitles.tsx:17-80](), [web/src/features/create/subtitle-parser.ts:6-81]()

---

## 4. Model-Specific Controls and Expression Parameters

Model capabilities are modulated through specialized widget components rendered inside the inspector:
* **Kokoro Controls (`kokoro-controls.tsx`)**: Exposes language variants, speed modifiers, and voice style selections tailored for Kokoro-family checkpoints.
* **Vox Controls (`vox-controls.tsx`)**: Configures zero-shot voice design settings, semantic prompt styling, and custom description fields for VoxCPM architectures.
* **Reference Controls (`reference-controls.tsx`)**: Manages reference audio clip bindings, transcript alignments, and similarity weight parameters for voice cloning workflows.
* **Breeze Controls (`breeze-controls.tsx`)**: Handles multilingual phrasing options and prosody adjustments.

Advanced generation parameters—such as `temperature`, `topP`, `topK`, `repetitionPenalty`, `maxTokens`, `intervalSilenceMs`, `numBeams`, and `lengthPenalty`—are managed through structured definitions (`web/src/features/create/inspector.tsx:39-48`) [web/src/features/create/inspector.tsx:39-48]().

Sources: [web/src/features/create/inspector.tsx:1-20,39-48]()

---

## 5. File Import and Audio Processing

The studio supports importing external audio files directly into timelines or converting source media for reference clips. When files are dropped or selected via file inputs (`web/src/features/create/file-import.ts`), the client dispatches raw streams to backend handlers like `ImportTimelineFrom` (`internal/workbench/timeline.go`) [internal/workbench/timeline.go:87-95](). 

The backend validates asset bounds against real file durations using `audio.Duration` and enforces strict filename sanitization (`import-<id>.wav`) to prevent directory traversal or duration spoofing attacks [internal/workbench/timeline.go:61-85]().

Sources: [internal/workbench/timeline.go:61-95](), [web/browser-tests/workbench.spec.ts:57-70]()

---

# Page: Media Timeline and Playback

# Media Timeline and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/browser-tests/css-tokens.spec.ts
- web/browser-tests/project-actions.ts
- web/browser-tests/score.spec.ts
- web/browser-tests/subtitles.spec.ts
- web/browser-tests/timeline-logic.spec.ts
- web/browser-tests/timeline.spec.ts
- web/src/features/library/voice-editor.tsx
- web/src/features/library/voice-target.tsx
- web/src/features/media/media-actions.tsx
- web/src/features/media/playback-toolbar.tsx
- web/src/features/media/player.tsx
- web/src/features/media/timeline-editor.tsx
- web/src/features/media/timeline.ts
- web/src/features/score/score-arrangement.tsx
- web/src/shared/i18n/format.ts
- web/src/shared/lib/call-error.ts

</details>



This page details the implementation of the media timeline management, multi-track audio clip handling, editing operations (such as splitting, edge-trimming, rippling, snapping, and generation acceptance), waveform visualization, and real-time playback synchronization located in `web/src/features/media/`.

---

## 1. Timeline Editor Architecture and State Management

The `TimelineEditor` component manages multi-track audio layouts, track zooming, panning gestures, undo/redo history stacks, and audio rendering bindings. It orchestrates user interactions across tracks, lanes, clips, and rulers.

`TimelineEditor` maintains component state using React hooks and ref-based gesture trackers to achieve smooth 60fps dragging, scaling, and panning without excessive re-rendering. It instantiates a `TimelineHistory` instance to track mutation operations [web/src/features/media/timeline-editor.tsx:55()]. 

```
+---------------------------------------------------------------------------------+
|                          TimelineEditor Component                               |
|  [timeline-editor.tsx]                                                          |
+---------------------------------------------------------------------------------+
       |                  |                     |                   |
       v                  v                     v                   v
+--------------+   +---------------+     +--------------+   +-----------------+
| Timeline     |   | Timeline      |     | Player/      |   | PlaybackToolbar |
| History Stack|   | Audio Engine  |     | AudioContext |   | & TrackZoom     |
| [timeline.ts]|   | [timeline.ts] |     | [player.tsx] |   | [playback-...   |
+--------------+   +---------------+     +--------------+   +-----------------+
```
*Diagram 1: Timeline Editor Subsystem Component Map*

Sources: `web/src/features/media/timeline-editor.tsx:24-102`, `web/src/features/media/timeline.ts:1-50`

---

## 2. Timeline Core Engine and Operations

The `Timeline` class in `web/src/features/media/timeline.ts` implements the pure business logic for audio clip manipulation, ensuring that source audio assets remain immutable while structural clips are edited, split, moved, trimmed, or re-ordered.

### Key Static Methods
* `Timeline.sourceKey(clip)`: Returns either an asset reference string (`asset:<id>`) or a generation ID (`clip.generationId`) [web/src/features/media/timeline.ts:4-7()].
* `Timeline.duration(value)`: Computes the maximum end-time across all tracks and clips [web/src/features/media/timeline.ts:9-11()].
* `Timeline.split(value, id, time)`: Splits an `AudioClip` at a specific time index, creating a new clip object with offset adjustment while preserving original asset data [web/src/features/media/timeline.ts:13-21()].
* `Timeline.trimEdge(value, id, edge, delta, sourceDuration, ripple)`: Adjusts either the `start` or `end` edge of a clip, with optional ripple shifting for subsequent clips on the same track [web/src/features/media/timeline.ts:31-45()].
* `Timeline.accept(draft, history)`: Synchronizes generated speech segments into the draft's audio timeline automatically, handling deduplication via accepted generation trackers [web/src/features/media/timeline.ts:48-86()].
* `Timeline.snap(value, ids, edges, threshold, cursor)`: Computes magnetic snap alignments against playheads, cursors, and neighbor clip edges [web/src/features/media/timeline.ts:98-105()].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Split Audio Clip"]
        B["Trim Edge with Ripple"]
        C["Accept Generations"]
        D["Magnetic Snapping"]
    end

    subgraph "Code Entity Space"
        E["Timeline.split(value, id, time)"]
        F["Timeline.trimEdge(value, id, edge, delta, sourceDuration, ripple)"]
        G["Timeline.accept(draft, history)"]
        H["Timeline.snap(value, ids, edges, threshold, cursor)"]
    end

    A ==> E
    B ==> F
    C ==> G
    D ==> H
```
*Diagram 2: Bridging Timeline Natural Language Concepts to Code Entities*

Sources: `web/src/features/media/timeline.ts:1-106`, `web/browser-tests/timeline-logic.spec.ts:1-50`

---

## 3. Player Waveform and Audio Buffering

The `Player` component in `web/src/features/media/player.tsx` handles audio playback, progressive timeline scrolling, and HTML5 audio element synchronization. It decodes audio buffers using `AudioContext` to draw custom waveform peak representations.

### Key Behaviors
* **Media URL Resolution**: Asynchronous fetching of media descriptors via `mediaUrl(kind, fileName)` [web/src/features/media/player.tsx:41-44()].
* **Waveform Decoding**: Uses `AudioContext.decodeAudioData` to analyze loaded audio arrays and compute normalized peak arrays [web/src/features/media/player.tsx:50-60()].
* **Playback Controls & Fallbacks**: Automatically manages `HTMLAudioElement` play/pause states, catching `NotAllowedError` exceptions when browser auto-play policies restrict unmuted playback [web/src/features/media/player.tsx:63-69()].
* **Playhead Center Scrolling**: Tracks playback time progression and automatically scrolls viewport containers to keep playheads centered [web/src/features/media/player.tsx:84-96()].

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Load Audio URL"]
        J["Decode Buffer & Calculate Peaks"]
        K["Manage Play/Pause State"]
        L["Center Playhead on Time Update"]
    end

    subgraph "Code Entity Space"
        M["mediaUrl(kind, fileName)"]
        N["audioContext.decodeAudioData(arrayBuffer)"]
        O["play(element: HTMLAudioElement)"]
        P["centerPlayhead() & useLayoutEffect"]
    end

    I ==> M
    J ==> N
    K ==> O
    L ==> P
```
*Diagram 3: Bridging Player Actions to Code Functions*

Sources: `web/src/features/media/player.tsx:16-127`

---

## 4. Playback Toolbar and Track Zooming

The playback toolbar and scaling controls are modularized in `web/src/features/media/playback-toolbar.tsx`. 

### Components
* `PlaybackToolbar`: Renders playback time indicators (`formatTime`), play/pause action buttons with loading states, and custom slot extensions (`beforePlay`, `afterPlay`, and child render nodes) [web/src/features/media/playback-toolbar.tsx:8-22()].
* `TrackZoom`: Provides zooming controls (zoom in, zoom out, fit-to-view percentage buttons) constrained between configured `min` and `max` factors [web/src/features/media/playback-toolbar.tsx:24-31()].

Sources: `web/src/features/media/playback-toolbar.tsx:1-32`

---

## 5. Audio Level and Peak Metering

Audio level monitoring and clipping prevention components provide visual feedback on multi-track volume thresholds during editing and rendering phases [web/src/features/media/timeline-editor.tsx:52-53()]. Peak levels are evaluated to warn users against potential audio distortion or clipping in master outputs.

Sources: `web/src/features/media/timeline-editor.tsx:52-53()`, `web/src/features/media/audio-level.tsx`

---

# Page: Music Projects

# Music Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/browser-tests/music.spec.ts
- web/browser-tests/shared-logic.spec.ts
- web/browser-tests/synthetic-song.ts
- web/src/features/library/media-library.tsx
- web/src/features/music/lyric-align.ts
- web/src/features/music/lyric-timing.ts
- web/src/features/music/music-draft.ts
- web/src/features/music/music-editor.tsx
- web/src/features/music/now-playing.tsx
- web/src/features/music/song-cover.tsx

</details>



The music projects feature set (`features/music`) provides an integrated workbench for AI-assisted song creation, style preset management, structure-aware lyric editing, automatic audio-based lyric alignment, a fullscreen now-playing stage with generative canvas art, and history take versioning.

---

## 1. Music Editor and Style Configuration

The music editor interface is structured around a top-down workflow consisting of an AI prompt input, a tag-based style selector, and a section-aware lyric text area. The component is managed by `MusicEditor` in `web/src/features/music/music-editor.tsx`. 

Draft initialization and domain structures are handled in `web/src/features/music/music-draft.ts`, which sets default constants like `musicModelId` (`ace-step-1.5-turbo-bf16`) and organizes style tokens into `styleTags` categories: `genre`, `mood`, `instrument`, and `vocal`.

```mermaid
graph TD
    A["UserAction"] --> B["MusicEditor: web/src/features/music/music-editor.tsx"]
    B --> C["createMusicDraft: web/src/features/music/music-draft.ts"]
    B --> D["AIComposer: web/src/shared/ui/ai-composer.tsx"]
    B --> E["styleTags: web/src/features/music/music-draft.ts"]
    B --> F["lyricsPatch: web/src/features/music/music-draft.ts"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

Sources: `web/src/features/music/music-editor.tsx:1-127` `web/src/features/music/music-draft.ts:1-119`

---

## 2. Lyric Timing, Syllable Estimation and Audio Alignment

Music tracks generated by underlying neural engines do not natively emit word-level timestamps. To synchronize lyrics with playback, `yovoice` employs two strategies: structural syllable estimation and real-time Web Audio API signal alignment.

### Syllable Analysis and Timeline Distribution
`web/src/features/music/lyric-timing.ts` parses lyrics into structured lines and estimates syllable count (`syllables`) for CJK and Latin scripts. The `lyricTimeline` function computes proportional start and end times across a track's duration.

```mermaid
graph TD
    A["RawLyricsText"] --> B["lyricItems: web/src/features/music/lyric-timing.ts"]
    B --> C["syllables: web/src/features/music/lyric-timing.ts"]
    C --> D["lyricRows: web/src/features/music/lyric-timing.ts"]
    D --> E["lyricTimeline: web/src/features/music/lyric-timing.ts"]
    E --> F["activeLyric: web/src/features/music/lyric-timing.ts"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

Sources: `web/src/features/music/lyric-timing.ts:1-83`

### Audio Signal Alignment
When an audio track is loaded, `vocalActivity` in `web/src/features/music/lyric-align.ts` decodes the buffer, computes the center-minus-side spectral difference via `fft`, applies Otsu thresholding (`otsu`), and extracts vocal segments. `alignLyrics` maps these segments to lyric rows using dynamic programming.

Sources: `web/src/features/music/lyric-align.ts:1-145` `web/src/features/music/now-playing.tsx:23-38`

---

## 3. Now-Playing Stage and Generative Song Covers

The `NowPlaying` component (`web/src/features/music/now-playing.tsx`) provides an immersive, Apple Music-style fullscreen player stage. It integrates an `AudioContext` frequency analyzer to drive amplitude-reactive UI scaling alongside seed-based generative artwork.

```mermaid
graph TD
    A["GenerationItem"] --> B["NowPlaying: web/src/features/music/now-playing.tsx"]
    B --> C["analyse: web/src/features/music/now-playing.tsx"]
    B --> D["SongCover: web/src/features/music/song-cover.tsx"]
    D --> E["drawCover: web/src/features/music/song-cover.tsx"]
    D --> F["coverPalette: web/src/features/music/song-cover.tsx"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

The `drawCover` function in `web/src/features/music/song-cover.tsx` uses a deterministic pseudorandom number generator derived from the item ID (`seed`) to paint unique gradient backgrounds, concentric rings, and audio waveform lines.

Sources: `web/src/features/music/now-playing.tsx:1-246` `web/src/features/music/song-cover.tsx:1-61`

---

## 4. History Takes, Versions and Library Integration

Completed music generations are stored as historical takes associated with a project ID. In `web/src/features/library/media-library.tsx`, history filters retrieve takes scoped specifically to the active music draft, sorted chronologically.

```mermaid
graph TD
    A["StateHistory"] --> B["MediaLibrary: web/src/features/library/media-library.tsx"]
    B --> C["RecordCover: web/src/features/library/record-cover.tsx"]
    B --> D["Player: web/src/features/media/player.tsx"]
    B --> E["NowPlaying: web/src/features/music/now-playing.tsx"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

Playwright browser tests in `web/browser-tests/music.spec.ts` validate version browsing, take reuse, deletion, and parameter persistence for music projects.

Sources: `web/src/features/library/media-library.tsx:32-44` `web/browser-tests/music.spec.ts:94-116`

---

# Page: Score Projects

# Score Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/workbench/ai_compose.go
- internal/workbench/ai_test.go
- web/browser-tests/score.spec.ts
- web/src/features/create/inspector.tsx
- web/src/features/media/player.tsx
- web/src/features/music/music-inspector.tsx
- web/src/features/score/score-arrangement.tsx
- web/src/features/score/score-draft.ts
- web/src/features/score/score-editor.tsx
- web/src/features/score/score-inspector.tsx

</details>



## Purpose and Scope
This section covers the implementation of musical score projects (`kind: 'score'`) within yovoice. It details the React-based score editor interface, the DAW-style arrangement canvas, track inspectors, score drafting utilities, MIDI/JSON import/export workflows, and backend AI-assisted score composition.

Sources: [web/browser-tests/score.spec.ts:1-106](), [web/src/features/score/score-editor.tsx:1-86](), [web/src/features/score/score-draft.ts:1-88]()

---

## 1. Score Data Model and Draft Lifecycle
Score projects encapsulate a structured musical composition composed of a global tempo, time signature, musical key, structural sections, and a collection of tracks.

### Key Data Structures and Functions
- **`Score` and `ScoreTrack`**: Defined via frontend and backend schema definitions. Tracks specify a role (`ScoreRole` like `melody`, `piano`, `strings`, `bass`, `drums`, `pad`, `arp`), a General MIDI program number, mixing metadata (`pan`, `reverb`, `level`), humanization parameters, and an array of notes (`ScoreNote`) expressed as `[bar, beat, pitch, length, velocity]` arrays or structured objects.
- **Duration and Timing**: Time calculations are handled deterministically via helper functions in `web/src/features/score/score-draft.ts`:
  - `beatsPerBar(score)` computes quarter-note beats per bar based on the time signature [web/src/features/score/score-draft.ts:19-19]().
  - `barTempo(score, bar)` resolves section-specific tempo changes [web/src/features/score/score-draft.ts:20-20]().
  - `scoreBars(score)` determines the maximum bar index across tracks and sections [web/src/features/score/score-draft.ts:21-26]().
  - `scoreSeconds(score, bar, beat)` accumulates bar durations to compute absolute elapsed seconds [web/src/features/score/score-draft.ts:28-32]().
  - `scoreDuration(score)` calculates the total duration [web/src/features/score/score-draft.ts:34-34]().
- **Draft Initialization**: `createScoreDraft(locale, example)` builds a fresh score project, defaulting to an example tech-explainer underscore (`exampleScore`) or an empty score [web/src/features/score/score-draft.ts:82-88]().

```mermaid
graph TD
    A["createScoreDraft"] -->|example=true| B["exampleScore"]
    A -->|example=false| C["emptyScore"]
    B --> D["Score Structure"]
    C --> D
    D --> E["scoreBars"]
    D --> F["scoreDuration"]
    D --> G["noteCount"]
```
Sources: [web/src/features/score/score-draft.ts:1-88]()

---

## 2. Score Editor Workbench and Import/Export
The `ScoreEditor` component provides the top-level container for managing arrangement-level metadata, file conversions, and AI composition triggers.

### Implementation Details
- **`ScoreEditor` Component**: Located in `web/src/features/score/score-editor.tsx:30-86`. It renders the arrangement header, summary metrics (`score-summary`), and handles file operations.
- **Import/Export Workflows**:
  - In desktop mode, exports delegate to backend IPC calls (`score.export`) for native file writing [web/src/features/score/score-editor.tsx:43-45](). In browser mode, files are serialized using `scoreToMidi` or JSON stringification and triggered via blob object URLs (`download`) [web/src/features/score/score-editor.tsx:46-47]().
  - Import workflows support `.mid`, `.midi`, and `.json` files, parsing them via `midiToScore` or `parseScore` respectively [web/src/features/score/score-editor.tsx:38-74]().

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]
    sub5 -->|UserClicksExport| sub6
    sub6 --> A["ScoreEditor (web/src/features/score/score-editor.tsx)"]
    A -->|Desktop Environment| B["call(score.export)"]
    A -->|Browser Environment| C["scoreToMidi / download"]
    A -->|Import Action| D["midiToScore / parseScore"]
```
Sources: [web/src/features/score/score-editor.tsx:1-86](), [web/src/features/score/score-draft.ts:1-88]()

---

## 3. Arrangement Canvas and DAW Interface
The arrangement view mimics Digital Audio Workstation (DAW) interfaces, providing a track-by-track visual representation of notes against a global timeline.

### Canvas Architecture and Rendering (`ScoreArrangement`)
- **`ScoreArrangement` & `ScoreLane`**: Defined in `web/src/features/score/score-arrangement.tsx:15-62`. Each track renders an HTML5 `<canvas>` element via `ScoreLane`.
- **Canvas Rendering Loop**:
  - `ResizeObserver` monitors canvas dimension changes [web/src/features/score/score-arrangement.tsx:56-57]().
  - The 2D rendering context maps bar intervals, structural section alternating backgrounds, and individual note rectangles scaled by pitch span, velocity opacity, and zoom factors [web/src/features/score/score-arrangement.tsx:21-54]().
- **Interactive Scroller and Playhead**:
  - Manages horizontal and vertical scrolling, wheel event handling (intercepting `Ctrl`/`Cmd` + wheel for zooming), and boundary checks to hide playheads behind fixed-width track headers [web/src/features/score/score-arrangement.tsx:76-132]().

```mermaid
graph TD
    sub3["Natural Language Space"]
    sub4["Code Entity Space"]
    sub3 -->|RenderCanvas| sub4
    sub4 --> A["ScoreArrangement (web/src/features/score/score-arrangement.tsx)"]
    A --> B["ScoreLane"]
    B --> C["ResizeObserver"]
    B --> D["Canvas 2D Context getContext('2d')"]
    D --> E["Draw Section Backgrounds"]
    D --> F["Draw Measure Gridlines"]
    D --> G["Draw Note Rectangles (Velocity Opacity)"]
```
Sources: [web/src/features/score/score-arrangement.tsx:1-132](), [web/browser-tests/score.spec.ts:1-106]()

---

## 4. Score Inspector and SoundFont Integration
The sidebar inspector manages rendering actions, SoundFont asset selection, and global rhythm configurations.

### Inspector Features (`ScoreInspector`)
- **Component Structure**: Located in `web/src/features/score/score-inspector.tsx:16-64`.
- **SoundFont Selection**: Lists available SoundFont models (filtered via `isSoundFont`), checking installation status and prompting downloads if required [web/src/features/score/score-inspector.tsx:33-47]().
- **Rhythm Controls**: Provides inputs for tempo (BPM), time signature meter configuration (`[4,4]`, `[3,4]`, etc.), and musical key descriptions [web/src/features/score/score-inspector.tsx:55-61]().
- **Rendering Trigger**: The `generate` action invokes score synthesis through the backend workbench service.

Sources: [web/src/features/score/score-inspector.tsx:1-64]()

---

## 5. AI-Assisted Score Composition
yovoice integrates LLM-based score composition to generate multi-track musical arrangements from natural language prompts.

### Backend Implementation (`ai_compose.go`)
- **`ScoreBrief` & `ComposeScore`**: Defined in `internal/workbench/ai_compose.go:17-162`.
- **Prompt Engineering**: `scorePrompt` instructs the LLM to output compact JSON containing tempo, key, sections, and tracks with dense note arrays [internal/workbench/ai_compose.go:24-42]().
- **Repeat Expansion (`expandRepeats`)**: Models can specify repeated bars using `repeats` clauses (`from`, `to`, `at`), which the backend expands into individual notes while respecting note budget caps (`ScoreMaxNotes`) [internal/workbench/ai_compose.go:68-105]().
- **Self-Correction & Validation**: `ComposeScore` decodes the JSON using `decodeScore`, runs `schema.ScoreIssue`, and if validation fails, feeds the error back to the LLM for a single repair pass [internal/workbench/ai_test.go:125-154]().

```mermaid
sequenceDiagram
    participant UI as ScoreEditor (React)
    participant WB as Workbench (Go)
    participant LLM as LLM Provider (internal/llm)

    UI->>WB: ComposeScore(ScoreBrief)
    WB->>LLM: Send scorePrompt + User Brief
    LLM-->>WB: Return raw JSON string
    WB->>WB: decodeScore() & expandRepeats()
    alt Validation Fails
        WB->>LLM: Send validation error for repair
        LLM-->>WB: Return corrected JSON
    end
    WB->>WB: schema.ScoreIssue() check
    WB-->>UI: ComposedScore result
```
Sources: [internal/workbench/ai_compose.go:1-275](), [internal/workbench/ai_test.go:125-154]()

---

# Page: Library, Projects and Characters

# Library, Projects and Characters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/browser-tests/performances.spec.ts
- web/browser-tests/shared-logic.spec.ts
- web/browser-tests/synthetic-song.ts
- web/src/app/app.tsx
- web/src/features/library/characters.tsx
- web/src/features/library/library-layout.tsx
- web/src/features/library/media-library.tsx
- web/src/features/library/projects.tsx
- web/src/features/library/record-cover.tsx
- web/src/features/library/tape-cover.tsx
- web/src/features/library/wave-ring.tsx
- web/src/features/music/lyric-align.ts
- web/src/features/music/lyric-timing.ts
- web/src/features/music/now-playing.tsx

</details>



## Purpose and Scope
The `features/library` module and its associated sub-components provide the core asset management, project organization, and character workspace for the yovoice web workbench. This page details the implementation of the media library, multi-format project lists, character definitions with independent performance configurations, generative visual art components (record covers, ticket layouts, tape covers, and wave rings), and the audio analysis/lyric synchronization pipelines that drive playback stages.

---

## 1. Media Library and History UI
The media library interface (`MediaLibrary`) handles two primary views: reference voices (`voices`) and generation history (`history`). It supplies searching, sorting, batch operations with reference safety checks, and structured ticket-based visual layouts.

```mermaid
graph TD
    A["MediaLibrary"] --> B{Voices Mode?}
    B -->|Yes| C["state.voices"]
    B -->|No| D["state.history"]
    C --> E["Batch Deletion & call media.delete"]
    E --> F["Reference Check: @yovoice.error.voiceReferenced"]
    D --> G["Filtered Generation List"]
    G --> H["Ticket & TicketStamp Components"]

    classDef default stroke:#000,fill:none;
```
*Sources: [web/src/features/library/media-library.tsx:23-76](), [web/src/features/library/library-layout.tsx:6-52]()*

The component tracks batch selection using `picked` states and validates deletions against backend reference constraints:
- `deletePicked()` iterates through selected voice items, executing `call('media.delete', { kind: 'voices', id: voice.id })` [web/src/features/library/media-library.tsx:54-62]().
- If a voice is referenced by an active character or draft, it intercepts the `CallError` with code `@yovoice.error.voiceReferenced`, preserving selection while surfacing warning summaries [web/src/features/library/media-library.tsx:61-65]().

*Sources: [web/src/features/library/media-library.tsx:54-67]()*, [web/src/features/library/library-layout.tsx:28-47]()*

---

## 2. Project Archive Management
The `Projects` component (`projects.tsx`) manages segmented lists of project drafts categorized by kind: `text`, `story`, `music`, and `score` [web/src/features/library/projects.tsx:67-77]().

### Project Creation and Import Workflow
- `NewProject` supports starting empty drafts via `createMusicDraft()`, `createScoreDraft()`, or standard configuration templates [web/src/features/library/projects.tsx:22-47]().
- File imports run through `readImport(file)` to parse external text or subtitle formats into structured drafts [web/src/features/library/projects.tsx:30-39]().
- Desktop environments (`isDesktop === true`) expose native JSON project imports via `call('project.import')` [web/src/features/library/projects.tsx:58]().

```mermaid
graph TD
    A["NewProject Component"] -->|Kind Select| B{Draft Type?}
    B -->|Music| C["createMusicDraft()"]
    B -->|Score| D["createScoreDraft()"]
    B -->|Text/Story| E["createDraft(locale, modelId)"]
    B -->|File Import| F["readImport(file)"]
    F --> G["Parsed Draft Object"]
    E --> H["save(draft) / create(draft)"]
    C --> H
    D --> H
    G --> H

    classDef default stroke:#000,fill:none;
```
*Sources: [web/src/features/library/projects.tsx:22-64]()*

*Sources: [web/src/features/library/projects.tsx:22-93]()*, [web/src/app/app.tsx:17-36]()*

---

## 3. Character Editor and Multiple Performances
Characters are managed via `CharacterEditor` (`characters.tsx`), allowing users to define persistent voice models, demo texts, and multiple independent `performances` [web/src/features/library/characters.tsx:21-45]().

### Performance Configuration Flow
- Each performance contains its own parameter overrides (`synthesisSettings`) layered over the character's base configuration [web/src/features/library/characters.tsx:27]().
- Previews are asynchronously generated via `call('character.preview', ...)` and tracked through temporary session IDs [web/src/features/library/characters.tsx:69-73]().
- Unsaved temporary previews are discarded upon closing or exiting via `character.discardPreview` [web/src/features/library/characters.tsx:54]().

```mermaid
graph TD
    A["CharacterEditor State"] --> B["activeSettings = performanceSettings()"]
    B --> C["synthesisSettings(draft + patch)"]
    C --> D["character.preview RPC"]
    D --> E["state.previews Array Match"]
    E --> F["Demo Track Player Update"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [web/src/features/library/characters.tsx:21-53], [web/src/shared/workbench.ts]() (implied)*

*Sources: [web/src/features/library/characters.tsx:21-84](), [web/browser-tests/performances.spec.ts:5-85]()*

---

## 4. Generative Visuals: Record Covers, Tape Covers, and Wave Rings
To give unique visual identity to media items without storing external image assets, yovoice implements procedural canvas renderers keyed to item and draft IDs.

### Record Cover Generator (`record-cover.tsx`)
- Uses a deterministic pseudo-random number generator seeded by item IDs (`random(seed)`) [web/src/features/library/record-cover.tsx:5-9]().
- Selects from curated color palettes (`Palette`) containing paper backgrounds and ink hex values [web/src/features/library/record-cover.tsx:11-24]().
- Applies vector and raster styles (`styles` array) including topographic elevation contours, fluid flow vector fields, blurred soft gradients, halftone dot screens, opop wave distortions, and Swiss constructivist grids [web/src/features/library/record-cover.tsx:33-119]().

```mermaid
graph TD
    A["Generation / Draft ID"] --> B["random(seed) Hash Function"]
    B --> C["Select Palette (Paper + Inks)"]
    B --> D["Select Procedural Style Index"]
    C & D --> E["CanvasRenderingContext2D Execution"]
    E --> F["Topography / Flow / Halftone / Swiss Grid"]
    F --> G["HTMLCanvasElement Cover Output"]

    classDef default stroke:#000,fill:none;
```
*Sources: [web/src/features/library/record-cover.tsx:5-120]()*

*Sources: [web/src/features/library/record-cover.tsx:1-132]()*

---

## 5. Music Playback and Lyric Synchronization
The music feature set includes an Apple Music-style immersive stage (`NowPlaying`) that coordinates audio playback with dynamic lyric scrolling and audio envelope analysis [web/src/features/music/now-playing.tsx:44-72]().

### Audio Analysis & Lyric Timeline Alignment
- `analyse(url)` decodes audio files via `AudioContext`, extracting channel energy envelopes at 50ms intervals (`envelopeStep`) and detecting vocal segments via `vocalActivity()` [web/src/features/music/now-playing.tsx:23-38]().
- `lyricTimeline()` calculates timing cues either from user-saved alignments (`times`), automatically aligned points (`auto`), or fallback proportional syllable distributions (`syllables`) [web/src/features/music/lyric-timing.ts:6-75]().
- Calibration routines (`startSync()`, `mark()`, `undo()`) permit real-time line timestamp marking during playback [web/src/features/music/now-playing.tsx:117-133]().

```mermaid
graph TD
    A["NowPlaying Component"] --> B["mediaUrl('outputs', fileName)"]
    B --> C["analyse(url) via AudioContext"]
    C --> D["Extract RMS Envelope & vocalActivity()"]
    D --> E["lyricTimeline(lyrics, duration, times/auto)"]
    E --> F["Active Lyric Index Tracking"]
    F --> G["DOM CSS Variable Update (--envelope)"]

    classDef default stroke:#000,fill:none;
```
*Sources: [web/src/features/music/now-playing.tsx:23-87, 136-140](), [web/src/features/music/lyric-timing.ts:6-82](), [web/src/features/music/lyric-align.ts:73-131]()*

*Sources: [web/src/features/music/now-playing.tsx:23-140](), [web/src/features/music/lyric-timing.ts:1-82](), [web/src/features/music/lyric-align.ts:1-145]()*

---

# Page: Settings and AI Composer UI

# Settings and AI Composer UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift
- desktop/macos/Sources/VoiceWorkbenchMac/main.swift
- desktop/windows/VoiceWorkbench/LocalService.cs
- desktop/windows/VoiceWorkbench/MainWindow.xaml.cs
- docs/ai.md
- docs/ai_zh.md
- web/browser-tests/ai.spec.ts
- web/src/features/create/studio.tsx
- web/src/features/settings/ai-settings.tsx
- web/src/features/settings/settings.tsx
- web/src/features/settings/storage-settings.tsx
- web/src/features/update/update-settings.tsx
- web/src/shared/ui/ai-composer.tsx
- web/src/shared/ui/orca-connect.tsx

</details>



## Purpose and Scope

This page documents the technical implementation of the settings feature module (`web/src/features/settings/`) and the shared AI writing widgets (`web/src/shared/ui/ai-composer.tsx` and `web/src/shared/ui/orca-connect.tsx`). These components form the unified configuration center of yovoice and provide re-usable interface elements for prompt-based AI generation (such as lyrics and score composition) across different workbench workspaces.

---

## 1. Settings Hub Architecture and Tabs

The settings interface is anchored by the root `Settings` component defined in `web/src/features/settings/settings.tsx`. It provides a tabbed navigation structure containing General Preferences, Model catalogs, Soundfonts, Engine runtimes, and AI Provider configurations.

```mermaid
title "Settings Hub Component and RPC Topology"
graph TD
    sub[SettingsComponent] --> tabList[TabList component]
    tabList --> genTab["General Tab"]
    tabList --> modTab["Models Tab"]
    tabList --> aiTab["AI Services Tab"]

    genTab --> updateSettings[UpdateSettings]
    genTab --> storageSettings[StorageSettings]
    genTab --> localApi[LocalAPISettings]

    modTab --> modelGroups[ModelGroups]
    aiTab --> aiSettings[AISettings]

    storageSettings -->|RPC call| storageInfo["storage.info"]
    storageSettings -->|RPC call| storageCleanup["storage.cleanup"]
    aiSettings -->|RPC call| aiProviderSave["ai.provider.save"]
    aiSettings -->|RPC call| aiTest["ai.test"]
```
*Sources: [web/src/features/settings/settings.tsx:22-88](), [web/src/features/settings/storage-settings.tsx:16-148](), [web/src/features/settings/ai-settings.tsx:45-82]()*

The component tracks the active tab state (`general`, `models`, `soundfonts`, `engine`, `ai`) via React state and supports deep-linking via a `focus` prop that scrolls target model rows into view [web/src/features/settings/settings.tsx:22-31](). Proxy settings and UI localization preferences (`uiLocale`) directly invoke `preferences.save` through the client bridge [web/src/features/settings/settings.tsx:36-61]().

---

## 2. Storage Settings and Diagnostics

The `StorageSettings` component (`web/src/features/settings/storage-settings.tsx`) manages the local data root directory (`WORKBENCH_DATA`), monitors disk space allocations, and executes residual garbage collection.

```mermaid
title "Storage Settings Lifecycle and Migration Flow"
graph TD
    StorageSettings[StorageSettings] -->|Mount / Refresh| rpcInfo["storage.info"]
    rpcInfo -->|Returns StorageInfo| displayMetrics["Display Root Path & Breakdown"]
    
    StorageSettings -->|Click Change Location| rpcDir["storage.directory"]
    rpcDir --> stateRelocate["Activity state: relocate"]
    stateRelocate --> progressModal["AppDialog with ProgressBar"]

    StorageSettings -->|Click Cleanup Residuals| rpcCleanup["storage.cleanup"]
    rpcCleanup --> refreshInfo["refresh() info metrics"]
```
*Sources: [web/src/features/settings/storage-settings.tsx:16-148]()*

### Key Functions and State
- **`refresh()`**: Dispatches an asynchronous `storage.info` call to fetch total bytes, model footprint, output sizes, voice files, and download caches [web/src/features/settings/storage-settings.tsx:25-27]().
- **`changeLocation()`**: Triggers `storage.directory`, which prompts the OS folder picker, moves database/media state, and displays an indeterminate or percentage-based `ProgressBar` inside an `AppDialog` while `state.activity.kind === 'relocate'` [web/src/features/settings/storage-settings.tsx:41-49, 82-146]().
- **`cleanup()`**: Invokes `storage.cleanup` to purge orphaned temporary assets and returns a `CleanupReport` with freed byte metrics [web/src/features/settings/storage-settings.tsx:55-72]().

---

## 3. AI Provider Integration and Model Management

The `AISettings` subsystem (`web/src/features/settings/ai-settings.tsx`) and preset registry (`web/src/shared/lib/ai-presets.json`) manage connections to external Large Language Models (LLMs) such as DeepSeek, Ollama, OpenAI, and Anthropic.

```mermaid
title "AI Provider Configuration and Testing Pipeline"
graph TD
    AIConfig[AISettings UI] -->|Select Preset| ProviderDetail[ProviderDetail Component]
    ProviderDetail -->|Edit Endpoint/Key/Model| saveCall["ai.provider.save"]
    saveCall --> dbStore["SQLite Private Table (0600)"]

    ProviderDetail -->|Click Sync Models| modelsCall["ai.models"]
    modelsCall --> apiEndpoint["Remote LLM /v1/models"]

    ProviderDetail -->|Click Test Connection| testCall["ai.test"]
    testCall --> testResult["AITest Result (ok/code/params)"]
```
*Sources: [web/src/features/settings/ai-settings.tsx:45-82](), [docs/ai.md:9-27]()*

### Credential Handling and Presets
- **Masked Keys**: Stored credentials are never returned in plain text to the client interface; the service provides a `keyMask` string (e.g. `••••••••`) [web/src/features/settings/ai-settings.tsx:96-102]().
- **Protocols**: Custom providers support three underlying payload formats: `chat_completions`, `responses`, and `anthropic_messages` [web/src/features/settings/ai-settings.tsx:20]().
- **Security**: API keys are isolated in a private database table with owner-only file permissions (`0600`) within the data root (`yovoice.db`) [docs/ai.md:26]().

---

## 4. Shared AI Composer Widget

The `AIComposer` component (`web/src/shared/ui/ai-composer.tsx`) provides an inline prompt workbench for generation tasks like lyrics creation or score arrangement [docs/ai.md:5].

```mermaid
title "AI Composer Execution States and Task Lifecycle"
graph TD
    Idle[Idle State: Brief Input & Model Selector] -->|Click Submit| Run["start(brief) -> aiTask"]
    Run --> Running["Status: running (Elapsed Timer & progress bar)"]
    
    Running -->|Success| Completed["Status: completed (Apply Result / Discard)"]
    Running -->|Error / Timeout| Failed["Status: failed (Error Message / Retry / Logs)"]
    Running -->|User Action| Cancel["ai.cancel"]
```
*Sources: [web/src/shared/ui/ai-composer.tsx:31-102]()*

### Implementation Details
- **Background Execution**: Tasks run asynchronously in the Go backend. Leaving the active view preserves task progression through global session state (`state.aiTask`) [web/src/shared/ui/ai-composer.tsx:36-38]().
- **Elapsed Time Tracking**: The `useElapsed` hook monitors execution duration against timeouts (defaulting to a maximum limit such as 4 minutes) using a 1-second interval timer [web/src/shared/ui/ai-composer.tsx:13-25, docs/ai.md:39]().
- **Model Selector**: Groups available models across all configured providers using hierarchical options (`choice(p.id, model)`) [web/src/shared/ui/ai-composer.tsx:45-48]().

---

## 5. Orca Connect Widget

The `OrcaConnect` component (`web/src/shared/ui/orca-connect.tsx`) streamlines onboarding for OrcaRouter's free tier without requiring manual API key copy-pasting [docs/ai.md:17].

```mermaid
title "OrcaRouter OAuth and Local Token Exchange"
graph TD
    OrcaWidget[OrcaConnect Component] -->|Click Connect| rpcConnect["ai.connect"]
    rpcConnect -->|Returns Auth URL| openBrowser["window.open(url)"]
    
    openBrowser --> externalAuth["User signs in & approves in browser"]
    externalAuth --> localCallback["Local service receives token on 127.0.0.1"]
    localCallback --> autoAdd["Automatically registers provider & free model"]
```
*Sources: [web/src/shared/ui/orca-connect.tsx:16-24](), [docs/ai.md:17]()*

### Flow Mechanism
1. The user clicks **Connect OrcaRouter for free** [web/src/shared/ui/orca-connect.tsx:26]().
2. The component invokes the `ai.connect` RPC method, which yields an authentication gateway URL [web/src/shared/ui/orca-connect.tsx:19]().
3. The host opens the URL in the system browser (`window.open`) [web/src/shared/ui/orca-connect.tsx:20]().
4. Upon browser sign-in approval, the local backend captures the returned bearer token over a loopback listener, automatically registers the provider profile, and assigns the free model `orcarouter/free` [docs/ai.md:17].

---

## Sources
- [desktop/macos/Sources/VoiceWorkbenchMac/main.swift](), [desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift]()
- [desktop/windows/VoiceWorkbench/MainWindow.xaml.cs](), [desktop/windows/VoiceWorkbench/LocalService.cs]()
- [web/src/features/settings/settings.tsx]()
- [web/src/features/settings/ai-settings.tsx]()
- [web/src/features/settings/storage-settings.tsx]()
- [web/src/shared/ui/ai-composer.tsx]()
- [web/src/shared/ui/orca-connect.tsx]()
- [web/browser-tests/ai.spec.ts]()
- [docs/ai.md](), [docs/ai_zh.md]()

---

# Page: Design System, Styles and i18n

# Design System, Styles and i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/patches/.gitattributes
- web/patches/@astryxdesign__core@0.6.1.patch
- web/patches/README.md
- web/src/app/paper-theme.ts
- web/src/app/styles.css
- web/src/app/yovoice-paper.css
- web/src/app/yovoice-paper.d.ts
- web/src/app/yovoice-paper.js
- web/src/app/yovoice-paper.variants.d.ts
- web/src/shared/i18n/catalogs/en.json
- web/src/shared/i18n/catalogs/zh-cn.json
- web/src/shared/selector.tsx
- web/src/shared/ui/settings-group.tsx

</details>



This wiki page covers the implementation details of yovoice's design system, CSS cascade structures, the `yovoice-paper` theme engine, shared React UI primitives, and the internationalization (i18n) catalog system (`en` and `zh-cn`).

---

## 1. CSS Cascade Layers and Layout Tokens (`styles.css`)

The application styling relies on native CSS cascade layers declared in `web/src/app/styles.css` to govern specificity between framework bases and application-specific rules [web/src/app/styles.css:1-2]().

### Layer Ordering and Architecture
The layer hierarchy is defined upfront:
```css
@layer reset, astryx-base, astryx-theme, app;
```
- `reset`: Normalizes baseline HTML element styles.
- `astryx-base`: Supplies foundational design primitives from `@astryxdesign/core`.
- `astryx-theme`: Applies theme-specific custom properties (e.g., `yovoice-paper`).
- `app`: Houses workbench-specific layout rules, custom scrollbar hiding, and component overrides [web/src/app/styles.css:2-41]().

### Layout Tokens and Custom Properties
Within the `.app` layer [web/src/app/styles.css:2](), `:root` defines fixed element sizes, workbench dimensions, color aliases, and typography tokens [web/src/app/styles.css:6-36]():
- **Element Sizing**: `--size-element-sm` (`var(--spacing-8)`), `--size-element-md` (`var(--spacing-10)`), `--size-element-lg` (`var(--spacing-12)`) [web/src/app/styles.css:7-9]().
- **Workbench Layout Dimensions**: `--app-nav` (7x spacing-8), `--app-inspector` (11x spacing-8), `--app-player` (2x spacing-10), `--app-titlebar` (`var(--spacing-9)`) [web/src/app/styles.css:13-16]().
- **Visual Texture & Film Styles**: `--app-film` (inverted background), `--app-on-film`, and `--app-grain` (an embedded SVG fractal noise filter data-URI) used for audio block overviews and card headers [web/src/app/styles.css:29-32]().

Global scrollbars are explicitly suppressed across all elements while maintaining wheel and touch scrolling:
```css
* { scrollbar-width: none; }
*::-webkit-scrollbar { display: none; }
```
*(Sources: [web/src/app/styles.css:1-40]())*

---

## 2. The `yovoice-paper` Theme System

The design system is branded under the `yovoice-paper` theme, built using `@astryxdesign/core/theme` [web/src/app/paper-theme.ts:1-10]().

### Theme Configuration (`paper-theme.ts`)
The theme extends `@astryxdesign/theme-neutral`, pinning values to a clean, light-mode-first neutral palette featuring ink-colored text (`#18181A`), light gray body surfaces (`#F7F7F7`), and high-contrast surface cards (`#FFFFFF`) [web/src/app/paper-theme.ts:9-17]() with subtle orange accents (`--color-icon-orange: #E0651C`) [web/src/app/paper-theme.ts:31]().

```typescript
export const paperTheme = defineTheme({
  name: 'yovoice-paper',
  extends: neutralTheme,
  tokens: {
    '--color-background-body': '#F7F7F7',
    '--color-background-surface': '#FFFFFF',
    '--color-accent': ink,
    '--color-text-primary': ink,
    '--color-icon-orange': '#E0651C',
    ...
  }
});
```
*(Sources: [web/src/app/paper-theme.ts:1-43]())*

### Compilation Workflow
Theme definitions are compiled via the Astryx CLI toolchain into distribution assets:
1. `src/app/paper-theme.ts` (Source) [web/src/app/yovoice-paper.js:3]()
2. `pnpm exec astryx theme build` (Command) [web/src/app/yovoice-paper.js:4]()
3. Generates `yovoice-paper.js`, `yovoice-paper.css`, and TypeScript declaration modules (`yovoice-paper.d.ts`, `yovoice-paper.variants.d.ts`) [web/src/app/yovoice-paper.js:1-15](), [web/src/app/yovoice-paper.css:1-8](), [web/src/app/yovoice-paper.variants.d.ts:1-16]()

---

## 3. Shared UI Primitives and Component Architecture

Shared components wrap upstream `@astryxdesign/core` primitives while providing robust fallbacks for desktop WebKit and non-popover environments.

### The `Selector` Component (`web/src/shared/selector.tsx`)
The `Selector` primitive checks for native `showPopover` API support. If available, it renders an `<AstryxSelector>` with `"below"` placement [web/src/shared/selector.tsx:18-20](). Otherwise, it falls back to a native `<select>` element wrapped in a vertical stack (`<VStack>`) [web/src/shared/selector.tsx:21-32]().

```mermaid
graph TD
    A["SelectorCall"] --> B{"supportsPopup?"}
    B -- "Yes" --> C["AstryxSelector"]
    B -- "No" --> D["NativeSelectFallback"]
    D --> E["nativeOptionsMapping"]
    
    sub5["Sources: web/src/shared/selector.tsx"]
    style sub5 fill:none,stroke:none
```
*(Sources: [web/src/shared/selector.tsx:1-33]())*

### WebKit Floating UI Patch (`@astryxdesign__core@0.6.1.patch`)
In WebKit environments lacking CSS anchor positioning support (`anchor-name` / `position-area`), a patch bridges dropdown positioning using `@floating-ui/dom` (`computePosition`, `autoUpdate`, `flip`, `shift`, `size`) via `positionLegacyLayer` [web/patches/@astryxdesign__core@0.6.1.patch:1-66](), [web/patches/README.md:1-5]().

### Settings Layout Primitives (`settings-group.tsx`)
Settings panels rely on structural layout helpers:
- `SettingsGroup`: Renders section headers, optional action slots, and groups option rows inside a container [web/src/shared/ui/settings-group.tsx:5-15]().
- `SettingsRow`: Implements a flex row with a title/hint label on the left and control inputs on the right, wrapping automatically on narrow viewports [web/src/shared/ui/settings-group.tsx:17-23]().

```mermaid
graph TD
    UI["Workbench UI Workspace"] --> SG["SettingsGroup"]
    SG --> SR["SettingsRow"]
    SR --> SEL["Selector Component"]
    SEL --> AST["AstryxSelector or Native Select"]
    
    sub4["Sources: web/src/shared/ui/settings-group.tsx, web/src/shared/selector.tsx"]
    style sub4 fill:none,stroke:none
```
*(Sources: [web/src/shared/ui/settings-group.tsx:1-23](), [web/src/shared/selector.tsx:1-33]())*

---

## 4. Internationalization (i18n) Catalogs and Formatting

Localization in yovoice is managed through structured JSON catalog files stored under `web/src/shared/i18n/catalogs/` for English (`en.json`) and Simplified Chinese (`zh-cn.json`).

### Catalog Structure and Namespace Conventions
All translation keys follow a namespaced dot notation grouping actions, settings, app states, and generation activities:
- Settings: `@yovoice.settings.proxy`, `@yovoice.settings.proxyEnabled` [web/src/shared/i18n/catalogs/en.json:2-7](), [web/src/shared/i18n/catalogs/zh-cn.json:2-7]()
- Actions: `@yovoice.action.apply`, `@yovoice.action.cancel`, `@yovoice.action.save` [web/src/shared/i18n/catalogs/en.json:14-37](), [web/src/shared/i18n/catalogs/zh-cn.json:14-37]()
- Activities: `@yovoice.activity.engineStart`, `@yovoice.activity.synthesizing` [web/src/shared/i18n/catalogs/en.json:50-76](), [web/src/shared/i18n/catalogs/zh-cn.json:50-76]()
- Creation Studio: `@yovoice.create.generate`, `@yovoice.create.mode.speaker` [web/src/shared/i18n/catalogs/en.json:203-229](), [web/src/shared/i18n/catalogs/zh-cn.json:203-229]()

### Parameter Interpolation
Catalogs support runtime parameters using bracketed format specifiers, such as `{name}` for file downloads [web/src/shared/i18n/catalogs/en.json:45-48]() and `{count}` for character counts [web/src/shared/i18n/catalogs/en.json:86-88]().

```mermaid
graph TD
    JSON["en.json / zh-cn.json"] --> PARSE["TranslationCatalogLoader"]
    PARSE --> KEY["NamespacedKeyLookup"]
    KEY --> INTERP["ParameterInterpolation"]
    INTERP --> RENDER["ReactUILocalizedText"]
    
    sub6["Sources: web/src/shared/i18n/catalogs/en.json, web/src/shared/i18n/catalogs/zh-cn.json"]
    style sub6 fill:none,stroke:none
```
*(Sources: [web/src/shared/i18n/catalogs/en.json:1-232](), [web/src/shared/i18n/catalogs/zh-cn.json:1-260]())*

---

# Page: Desktop Hosts

# Desktop Hosts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift
- desktop/macos/Sources/VoiceWorkbenchMac/main.swift
- desktop/windows/VoiceWorkbench/LocalService.cs
- desktop/windows/VoiceWorkbench/MainWindow.xaml.cs
- web/src/features/settings/storage-settings.tsx

</details>



This page provides a high-level overview of the native macOS and Windows desktop shells that wrap the `yovoice-service` Go backend and the React web user interface. These native shells provide window management, local process supervision, system tray integration, auto-updates, and native menus while delegating all application logic and state management to the local backend service.

For detailed technical documentation, refer to the child pages:
- [macOS Host](#5.1)
- [Windows Host](#5.2)
- [Packaging, Icons and Installers](#5.3)

---

## Architecture and Process Topology

The desktop hosts operate by spawning and supervising a local instance of the Go service (`yovoice-service` or `yovoice-service.exe`) upon launch, communicating with it over a loopback HTTP connection secured by a runtime-generated authentication token.

```mermaid
graph TD
    subgraph "Native Shell"
    A["AppDelegate / MainWindow"] -->|Spawns| B["LocalService / Process"]
    A -->|Renders UI| C["WKWebView / WebView2"]
    end
    subgraph "Go Backend Service"
    B -->|REST/SSE| D["yovoice-service"]
    D -->|Manages| E["audiocpp_server"]
    end
    C -->|Loopback HTTP + Token| D

    classDef default stroke:#000,fill:none;
```
*Figure 1: Desktop Host Process Topology bridging native shells and the Go service backend.*

> **Sources:**
> - `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:6-72`
> - `desktop/windows/VoiceWorkbench/LocalService.cs:9-113`

---

## 5.1 macOS Host

The macOS host is implemented using Swift, AppKit, and `WKWebView` (`desktop/macos/Sources/VoiceWorkbenchMac/main.swift`). It manages single-instance application activation, native menus, window state restoration, localization support via `HostL10n`, and an automated background update checker (`AppUpdater`).

```mermaid
graph TD
    subgraph "macOS Host Code Entities"
    M[main.swift] -->|Delegates to| A["AppDelegate"]
    A -->|Manages Window & Menu| W["NSWindow & NSMenu"]
    A -->|Loads UI Strings| L["HostL10n"]
    A -->|Spawns Backend| P["Process"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: macOS Host components and entry points.*

For deep technical details on the AppKit lifecycle, data root resolution, IPC bridge messaging, and Sparkle-based or direct auto-updates, see [macOS Host](#5.1).

> **Sources:**
> - `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:1-72`
> - `desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:20-53`

---

## 5.2 Windows Host

The Windows host is built on WPF and WebView2 (`desktop/windows/VoiceWorkbench/MainWindow.xaml.cs`). It coordinates with a `LocalService` supervisor (`desktop/windows/VoiceWorkbench/LocalService.cs`) to manage the Go service process, handle data root directory validation and recovery, persist window placement, and provide system tray integration with custom context menus and balloon tips.

```mermaid
graph TD
    subgraph "Windows Host Code Entities"
    MW["MainWindow.xaml.cs"] -->|Controls Lifecycle| LS["LocalService"]
    MW -->|Hosts UI| WV["WebView2CompositionControl"]
    LS -->|Validates Path| DR["DetermineDataRoot"]
    MW -->|Notifies User| TI["NotifyIcon"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Windows Host process supervision and UI integration.*

For details on draft recovery during unexpected shutdowns, Inno Setup integration, and local RPC routing, see [Windows Host](#5.2).

> **Sources:**
> - `desktop/windows/VoiceWorkbench/MainWindow.xaml.cs:13-60`
> - `desktop/windows/VoiceWorkbench/LocalService.cs:10-92`

---

## 5.3 Packaging, Icons and Installers

Cross-platform distribution requires specialized packaging scripts, code signing configurations, icon generation pipelines, and installer definitions (such as Inno Setup scripts for Windows and disk image bundling for macOS). These scripts ensure that binaries like `audiocpp_server` and `yovoice-service` are bundled correctly alongside the React web assets (`web/src/`).

For details on build scripts, code-signing workflows, and automated smoke checks, see [Packaging, Icons and Installers](#5.3).

> **Sources:**
> - `desktop/windows/VoiceWorkbench/LocalService.cs:37-112`
> - `web/src/features/settings/storage-settings.tsx:41-72`

---

# Page: macOS Host

# macOS Host

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift
- desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift
- desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift
- desktop/macos/Sources/VoiceWorkbenchMac/main.swift
- desktop/macos/Tests/VoiceWorkbenchMacTests/FrameOriginTests.swift
- desktop/macos/Tests/VoiceWorkbenchMacTests/UpdateReleaseTests.swift
- desktop/windows/VoiceWorkbench/LocalService.cs
- desktop/windows/VoiceWorkbench/MainWindow.xaml.cs
- web/src/features/settings/storage-settings.tsx

</details>



## Purpose and Scope
This page details the implementation of the macOS native shell (`VoiceWorkbenchMac`) for `yovoice`. Written in Swift using AppKit, `WKWebView`, and `WebKit`, the macOS host manages the application lifecycle, launches and monitors the background Go service process, enforces single-instance execution, coordinates native menu localization via `HostL10n`, establishes a secure IPC bridge, manages window geometry and custom titlebar accessories, and executes automated updates via GitHub Releases.

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:1-72` [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:1-72]()

---

## 1. Application Lifecycle and Window Management (`AppDelegate`)

The `AppDelegate` class acts as the central `NSApplicationDelegate` and `NSWindowDelegate` handler. Upon launch (`applicationDidFinishLaunching`), it enforces a single-instance check by locating other running instances with the same bundle identifier, activating existing windows, and terminating duplicates.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Start[ApplicationDidFinishLaunching] --> CheckSingle["NSRunningApplication.runningApplications"]
    CheckSingle -->|Duplicate Found| Terminate["NSApp.terminate"]
    CheckSingle -->|Unique Instance| SetupWin["NSWindow (1280x840)"]
    SetupWin --> MakeMenu["makeMenu()"]
    SetupWin --> StartSvc["try startService()"]
    StartSvc --> StartUpd["updater?.start()"]
end
```
*Figure 1: AppDelegate initialization flow and single-instance verification.*

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:6-72` [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:6-72]()

Window placement is initialized at a default dimension of `1280x840` with a minimum size restriction of `960x600`. The titlebar is customized using transparent styling (`titlebarAppearsTransparent = true`, `titlebarSeparatorStyle = .none`) and populated with left and right `NSTitlebarAccessoryViewController` instances hosting native buttons for sidebar and inspector toggling (`toggleSidebar`, `toggleInspector`) [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:39-61]().

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:39-61` [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:39-61]()

---

## 2. Service Process and Security Bridge

The host maintains a managed `Process` running the local backend service, communicating via loopback HTTP with a cryptographically secure authorization token (`UUID().uuidString`) and localized cookies (`cookieName`) [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:12-27]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    WebView["WKWebView"] -->|Script Message| MsgHandler["WKScriptMessageHandler"]
    MsgHandler --> TrustCheck["AppDelegate.trusted(securityOrigin, localOrigin)"]
    TrustCheck -->|Valid| ExecuteAction["Process / IPC Bridge"]
    TrustCheck -->|Invalid| Deny["Deny Request"]
    MediaReq["webView(requestMediaCapturePermissionFor:)"] --> CheckState["Verify Local Service Running"]
    CheckState -->|Not Running| DenyMedia["decision(.deny)"]
end
```
*Figure 2: WKWebView security origin verification and IPC request handling.*

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:12-27` [desktop/macos/Sources/VoiceWorkbenchMac/main.swift:12-27](), `desktop/macos/Tests/VoiceWorkbenchMacTests/FrameOriginTests.swift:15-38` [desktop/macos/Tests/VoiceWorkbenchMacTests/FrameOriginTests.swift:15-38]()

The application secures JavaScript-to-native communication by validating `WKSecurityOrigin` instances against the designated local service loopback origin via `AppDelegate.trusted`, preventing unauthorized frame access or cross-site leakage. Media capture requests (such as microphone access) are intercepted and denied if the underlying local service has not completed initialization [desktop/macos/Tests/VoiceWorkbenchMac/FrameOriginTests.swift:15-38]().

Sources: `desktop/macos/Tests/VoiceWorkbenchMacTests/FrameOriginTests.swift:15-38` [desktop/macos/Tests/VoiceWorkbenchMacTests/FrameOriginTests.swift:15-38]()

---

## 3. Localization and Internationalization (`HostL10n`)

Native menus, about panels, and alert dialogs are localized independently from the React web UI using `HostL10n` and `HostUiLocale` [desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:3-21]().

| Component | Enum / Class | Description |
| :--- | :--- | :--- |
| Locale Identifier | `HostUiLocale` | Parses and manages `.zhCN` and `.en` options [desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:4-18]() |
| String Table | `HostL10n` | Key-value dictionary containing native template strings with format argument support [desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:21-42]() |
| Preference Sync | `readStoredUiLocale()` | Reads persisted UI language from `host-preferences.json` or legacy `state.json` in the data root directory [desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:44-53]() |

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:3-53` [desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:3-53]()

---

## 4. Auto-Update Subsystem (`AppUpdater` and `UpdateRelease`)

Automated updates are managed by the `AppUpdater` class in coordination with `UpdateRelease`, polling the GitHub Releases API every four hours or upon manual trigger from the application menu [desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift:25-62]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Check["AppUpdater.check()"] --> FetchAPI["URLSession.shared.data(api.github.com)"]
    FetchAPI --> Decode["JSONDecoder().decode(UpdateRelease.self)"]
    Decode --> MatchPkg["release.package(newerThan: currentVersion)"]
    MatchPkg --> VerifySign["AppUpdater.signingTeam(target)"]
    MatchPkg --> FetchSum["SHA256SUMS.txt download"]
    FetchSum --> Checksum["UpdateRelease.checksum(_:for:)"]
    Checksum --> Extract["Prepare and Extract Archive"]
end
```
*Figure 3: Background auto-update inspection and cryptographic validation pipeline.*

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift:96-152` [desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift:96-152](), `desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:3-58` [desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:3-58]()

The update pipeline ensures strict integrity:
1. **Version Parsing**: Validates semantic versioning components through `UpdateRelease.parts(_:)` [desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:60-64]().
2. **Asset Inspection**: Confirms that release assets originate securely from `github.com/leemysw/yovoice` over HTTPS without extraneous query parameters or credentials [desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:29-41]().
3. **Checksum Verification**: Asserts exact filename matching and SHA-256 hash length within `UpdateRelease.checksum(_:for:)` [desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:43-58]().
4. **Code Signing**: Validates application bundle developer identity matching (`signingTeam`) before staging installation [desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift:145-146]().

Sources: `desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift:25-152` [desktop/macos/Sources/VoiceWorkbenchMac/AppUpdater.swift:25-152](), `desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:3-68` [desktop/macos/Sources/VoiceWorkbenchMac/UpdateRelease.swift:3-68]()

---

# Page: Windows Host

# Windows Host

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/windows/ServiceChecks/Program.cs
- desktop/windows/ServiceChecks/ServiceChecks.csproj
- desktop/windows/UpdateChecks/Program.cs
- desktop/windows/VoiceWorkbench/AppDialog.xaml
- desktop/windows/VoiceWorkbench/AppDialog.xaml.cs
- desktop/windows/VoiceWorkbench/AppUpdater.cs
- desktop/windows/VoiceWorkbench/DraftRecovery.cs
- desktop/windows/VoiceWorkbench/HostLog.cs
- desktop/windows/VoiceWorkbench/MainWindow.xaml
- desktop/windows/VoiceWorkbench/ServiceCallException.cs
- desktop/windows/VoiceWorkbench/ServiceWire.cs
- desktop/windows/VoiceWorkbench/UpdateRelease.cs
- desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj
- desktop/windows/VoiceWorkbench/WindowPlacement.cs
- desktop/windows/WindowPlacementChecks/Program.cs
- desktop/windows/WindowPlacementChecks/WindowPlacementChecks.csproj
- internal/workbench/cleanup_test.go
- scripts/desktop/build-macos.sh
- web/package.json

</details>



This wiki page documents the architecture, implementation, and operational behavior of the Windows desktop host for `yovoice`. The Windows host is implemented as a modern .NET 8 WPF application (`VoiceWorkbench`) leveraging Microsoft WebView2 for the React-based frontend shell, coupled with a supervisor that manages the local Go backend (`yovoice-service`). It handles inter-process communication (IPC) via local HTTP/RPC bridges, crash resilience through automated draft backups and structured diagnostic logging, robust multi-monitor window placement, and self-contained updates.

---

## 1. WPF Project Topology and WebView2 Integration

The Windows host project is defined in `desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj` [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:1-10](). It targets `.NET 8` (`net8.0-windows10.0.19041.0`) with WPF and Windows Forms integration enabled (`<UseWPF>true</UseWPF><UseWindowsForms>true</UseWindowsForms>`) [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:2()]. 

The UI surface embeds the `Microsoft.Web.WebView2` package (version `1.0.3967.48`) [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:5()] to host the compiled frontend assets (`web/dist/**/*`), which are bundled directly into the build output using directory preservation rules [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:6()]. Localization catalogs (`zh-cn.json`, `en.json`) are embedded as application resources [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:9()] to support host-level dialogs, menus, and exception translations independently of the web server runtime.

### Component Architecture Map

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        WPFApp["Windows Desktop Shell"]
        WebView["Web View Frontend UI"]
        GoService["Local Go Backend Service"]
        Win32API["Win32 Window Placement API"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MainWindow["VoiceWorkbench.Desktop.MainWindow"]
        WebView2Ctrl["Microsoft.Web.WebView2.Wpf"]
        ServiceWire["VoiceWorkbench.Desktop.ServiceWire"]
        WindowPlacement["VoiceWorkbench.Desktop.WindowPlacement"]
        AppUpdater["VoiceWorkbench.Desktop.AppUpdater"]
    end

    WPFApp --> MainWindow
    WebView --> WebView2Ctrl
    GoService --> ServiceWire
    Win32API --> WindowPlacement
    WPFApp --> AppUpdater
```
Sources: [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:1-10](), [desktop/windows/VoiceWorkbench/MainWindow.xaml:1-10](), [desktop/windows/VoiceWorkbench/WindowPlacement.cs:1-12]()

---

## 2. Inter-Process Communication and Service Supervision

The Windows host coordinates lifecycle events with the local Go service (`yovoice-service`) using `ServiceWire` and manages API request forwarding. When runtime errors occur, the host captures service-level errors using `ServiceCallException` [desktop/windows/VoiceWorkbench/ServiceCallException.cs:7-32]().

`ServiceCallException` extends `IOException` and parses structured error payloads returned from the Go backend [desktop/windows/VoiceWorkbench/ServiceCallException.cs:7-13](). It correlates error codes against embedded localization files (`yovoice.messages.zh-cn.json` / `yovoice.messages.en.json`) to render localized messages matching the user's active locale [desktop/windows/VoiceWorkbench/ServiceCallException.cs:20-24](). It dynamically replaces interpolation tokens (e.g., `{detail}`) in error templates [desktop/windows/VoiceWorkbench/ServiceCallException.cs:25-29]().

```mermaid
sequenceDiagram
    participant UI as WebView / UI Thread
    participant SW as ServiceWire
    participant GS as Go Local Service

    UI->>SW: Invoke Request ("draft.save", payload)
    Note over SW: Preserves timezones (e.g., +08:00) & JSON integrity
    SW->>GS: HTTP POST /api/v1/rpc
    GS-->>SW: JSON Response or Error Wire Object
    alt Error Object Returned
        SW->>SW: Throw ServiceCallException
        SW->>UI: Render Localized Message via Catalogs
    else Success
        SW-->>UI: Return Data Payload
    end
```
Sources: [desktop/windows/ServiceService/Program.cs:1-20](), [desktop/windows/VoiceWorkbench/ServiceCallException.cs:1-32]()

---

## 3. Crash Resilience, Draft Recovery, and Logging

To prevent data loss during abnormal terminations, power outages, or backend panics, the Windows host implements a local draft recovery and log rotation mechanism tested via `ServiceChecks` [desktop/windows/ServiceChecks/Program.cs:21-40]().

- **Draft Recovery (`DraftRecovery`)**: Unsaved workbench state is backed up locally. The recovery mechanism verifies write operations, ensuring that fallback recovery files are safely written and never overwritten by empty or null payloads [desktop/windows/ServiceChecks/Program.cs:32-38]().
- **Host Logging (`HostLog`)**: Diagnostic events and exit statuses are written to `host.log` under the application data directory [desktop/windows/ServiceChecks/Program.cs:25-27]() with automatic size-based log rotation (e.g., appending `.1` when logs exceed size thresholds) [desktop/windows/ServiceChecks/Program.cs:28-30]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Fault Recovery & Logging"]
        Recovery["Draft Backup Service"]
        Diagnostics["Host Diagnostic Logger"]
    end

    subgraph CodeEntitySpace ["Code Implementation"]
        DraftRecovery["VoiceWorkbench.Desktop.DraftRecovery"]
        HostLog["VoiceWorkbench.Desktop.HostLog"]
        ServiceChecks["ServiceChecks.Program"]
    end

    Recovery --> DraftRecovery
    Diagnostics --> HostLog
    ServiceChecks --> DraftRecovery
    ServiceChecks --> HostLog
```
Sources: [desktop/windows/ServiceChecks/Program.cs:21-40](), [desktop/windows/VoiceWorkbench/ServiceCallException.cs:1-32]()

---

## 4. Window Placement, Win32 Layouts, and Multi-Monitor Safety

Window bounds, maximized states, and multi-monitor transitions are managed by `WindowPlacement` [desktop/windows/WindowPlacement.cs:10-88](), which interfaces directly with Win32 window management APIs (`GetWindowPlacement` and `SetWindowPlacement`) [desktop/windows/WindowPlacement.cs:81-87]().

### Window Placement Layout Lifecycle

```mermaid
flowchart TD
    Start([App Startup]) --> LoadJSON["WindowPlacement.Load(path)"]
    LoadJSON --> CheckValid{Valid Dimensions?}
    CheckValid -- Yes --> FitScreen["Fit(left, top, width, height)"]
    CheckValid -- No --> DefaultLayout["Use Default Layout (1440x920)"]
    FitScreen --> ApplyWin32["ApplyWindowPlacement (Win32)"]
    DefaultLayout --> ApplyWin32
    ApplyWin32 --> RunApp[Running Workbench]
    RunApp --> CloseApp([App Shutdown])
    CloseApp --> CaptureWin32["WindowPlacement.Capture(handle)"]
    CaptureWin32 --> SaveJSON["Save(path) with .tmp atomic move"]
```
Sources: [desktop/windows/WindowPlacement.cs:21-55](), [desktop/windows/WindowPlacementChecks/Program.cs:1-44]()

`WindowPlacement` handles edge cases such as:
- **Screen Resolution Changes & Disconnected Displays**: The `Fit()` method clamps window dimensions to ensure windows remain fully visible within current work areas, handling negative coordinates for secondary monitors placed to the left of the primary display [desktop/windows/WindowPlacement.cs:57-65](), [desktop/windows/WindowPlacementChecks/Program.cs:14-21]().
- **Maximized/Minimized Recovery**: `PrepareRestore()` normalizes `ShowCommand` and `Flags` state to ensure proper restoration upon restart without retaining accidental minimized states [desktop/windows/WindowPlacement.cs:73-79](), [desktop/windows/WindowPlacementChecks/Program.cs:22-28]().
- **Atomic Persistence**: Layout configurations are written to a `.tmp` file and moved atomically to prevent corruption [desktop/windows/WindowPlacement.cs:45-49]().

Sources: [desktop/windows/WindowPlacement.cs:1-88](), [desktop/windows/WindowPlacementChecks/Program.cs:1-44]()

---

## 5. Application Updates, Release Verification, and Tray Integration

The background update mechanism is encapsulated in `AppUpdater` [desktop/windows/VoiceWorkbench/AppUpdater.cs:20-282](). It polls GitHub releases (`https://api.github.com/repos/leemysw/yovoice/releases/latest`) on a periodic interval (`DispatcherTimer` set to 4 hours) or via manual menu triggers [desktop/windows/VoiceWorkbench/AppUpdater.cs:27-59]().

### Update Verification Flow

```mermaid
sequenceDiagram
    participant AU as AppUpdater
    participant GH as GitHub Releases API
    participant FS as Local File System

    AU->>GH: GET /releases/latest
    GH-->>AU: Release Metadata & Asset URLs
    AU->>GH: GET SHA256SUMS.txt
    GH-->>AU: Checksum Catalog
    AU->>FS: Download Update Package (.zip/.exe) to /updates/{tag}
    AU->>AU: Compute SHA256 Hash & Compare with Catalog
    alt Hash Matches
        AU->>FS: Store Ready Update State
        AU->>UI: Raise Ready Event & Prompt Restart
    else Hash Mismatch
        AU->>FS: Delete Corrupted Package
        AU->>UI: Publish Error Snapshot
    end
```
Sources: [desktop/windows/VoiceWorkbench/AppUpdater.cs:98-142]()

`AppUpdater` records launch versions (`last-version.txt`) to determine whether the application has just completed an update, enabling the web frontend to display release notes or "What's New" dialogs upon reboot [desktop/windows/VoiceWorkbench/AppUpdater.cs:69-80]().

Sources: [desktop/windows/VoiceWorkbench/AppUpdater.cs:20-282](), [desktop/windows/VoiceWorkbench/VoiceWorkbench.csproj:1-10]()

---

# Page: Packaging, Icons and Installers

# Packaging, Icons and Installers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- desktop/macos/Resources/AppIcon.icns
- desktop/windows/UpdateChecks/UpdateChecks.csproj
- desktop/windows/VoiceWorkbench/Resources/AppIcon.ico
- desktop/windows/installer/yovoice.iss
- scripts/desktop/build-macos-icon.swift
- scripts/desktop/build-windows.ps1
- scripts/desktop/check-macos-run.py
- scripts/desktop/check-signing.py
- scripts/desktop/check-windows-setup.ps1
- scripts/desktop/clean-app-icon.swift
- scripts/desktop/package-windows.ps1
- scripts/desktop/run-macos.sh
- scripts/desktop/sign-macos.sh
- scripts/desktop/smoke-macos.js
- web/public/icon/voice-workbench-app-icon-v1.png
- web/public/icon/voice-workbench-app-icon-v1.prompt.txt

</details>



## Purpose and Scope
This page documents the technical implementation of yovoice's desktop packaging, asset generation, installation scripts, and post-build smoke verification pipelines. It covers platform-specific asset compilation (macOS `.icns` and Windows `.ico`), Windows compilation and distribution via `scripts/desktop/build-windows.ps1` and `scripts/desktop/package-windows.ps1`, Inno Setup script definitions (`desktop/windows/installer/yovoice.iss`), and runtime environment verification (`scripts/desktop/smoke-macos.js`, `scripts/desktop/run-macos.sh`).

---

## App Icon Generation and Asset Pipeline

yovoice generates cross-platform application icons from a high-resolution source master graphic (`web/public/icon/voice-workbench-app-icon-v1.png`) [scripts/desktop/build-macos-icon.swift:8] using automated Swift and platform-native graphic manipulation utilities. 

For macOS, `scripts/desktop/build-macos-icon.swift` loads the source image, asserts its exact dimensions (`1254x1254`), crops asymmetric padding to isolate the artwork, and scales it across standard iconset resolutions (`16x16` up to `512x512` at `1x` and `2x` scales) [scripts/desktop/build-macos-icon.swift:13-24]. It applies Apple's traditional rounded-square layout constraints (calculating specific pixel insets) and validates edge transparency before invoking the system `iconutil` command to compile an `.icns` bundle [scripts/desktop/build-macos-icon.swift:30-63].

```mermaid
graph TD
    A["Source PNG: voice-workbench-app-icon-v1.png"] -->| "swift build-macos-icon.swift" | B["Crop & Inset Artwork"]
    B --> C["Generate AppIcon.iconset"]
    C -->| "iconutil -c icns" | D["AppIcon.icns"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/desktop/build-macos-icon.swift:1-67`*

---

## Windows Build and Package Script Architecture

The Windows build workflow is orchestrated via PowerShell scripts (`scripts/desktop/build-windows.ps1` and `scripts/desktop/package-windows.ps1`). 

`build-windows.ps1` performs pre-flight verification of build directory safety (preventing reparse points and checking for running instances of `yovoice`), locates the `.NET 8 SDK`, validates Python 3.12+ and MSYS2 toolchains for audio processing libraries, compiles the React frontend (`pnpm --dir web run build`), publishes the WPF/WebView2 host (`desktop/windows/VoiceWorkbench`), and cross-compiles the Go backend service (`cmd/yovoice-service`) [scripts/desktop/build-windows.ps1:1-69]. It then fetches and verifies the cryptographic SHA256 checksums of the `audio.cpp` runtime binaries (CPU or CUDA variants) from `internal/catalog/engine.json` [scripts/desktop/build-windows.ps1:71-91].

```mermaid
graph TD
    subgraph BuildPipeline ["build-windows.ps1"]
        A["Assert-BuildDirectoryAvailable"] --> B["Locate .NET SDK & MSYS2 Python"]
        B --> C["pnpm --dir web run build"]
        C --> D["dotnet publish VoiceWorkbench"]
        D --> E["go build yovoice-service.exe"]
        E --> F["Download & Verify audio.cpp Runtime"]
        F --> G["sign-windows.ps1"]
    end
    
    subgraph PackageScript ["package-windows.ps1"]
        G --> H["ISCC.exe yovoice.iss"]
        H --> I["Artifacts Setup EXE"]
    end

    style BuildPipeline fill:#fff,stroke:#333,stroke-width:2px
    style PackageScript fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/desktop/build-windows.ps1:1-124`, `scripts/desktop/package-windows.ps1:1-79`*

---

## Inno Setup Windows Installer Configuration

Windows desktop installation packages are generated using Inno Setup via `desktop/windows/installer/yovoice.iss`. The installer configures per-user installations (`PrivilegesRequired=lowest`), default target directories (`{localappdata}\Programs\yovoice`), and mutual exclusion via application mutexes (`AppId=yovoice.Desktop`, `AppMutex=Local\VoiceWorkbench.Desktop`) [desktop/windows/installer/yovoice.iss:8-18].

A key mechanism in `yovoice.iss` is the handling of Microsoft Edge WebView2 runtime dependencies. During installation preprocessing (`PrepareToInstall`), the script checks system registry keys for existing WebView2 runtimes [desktop/windows/installer/yovoice.iss:60-72]. If missing, it extracts and executes the bundled authenticated bootstrapper (`MicrosoftEdgeWebView2Setup.exe`) silently [desktop/windows/installer/yovoice.iss:74-86].

```mermaid
graph TD
    A["User Runs Setup EXE"] --> B["Check WebView2 Runtime Installation"]
    B -- "Installed" --> C["Extract Application Files"]
    B -- "Missing" --> D["Extract MicrosoftEdgeWebView2Setup.exe"]
    D --> E["Silent Install WebView2 Runtime"]
    E --> C
    C --> F["Create Desktop & Program Shortcuts"]
    F --> G["Post-Install Launch yovoice.exe"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `desktop/windows/installer/yovoice.iss:1-87`*

---

## macOS Launch and Smoke Check Validation

Post-packaging verification on macOS is validated via script wrappers (`scripts/desktop/run-macos.sh`, `scripts/desktop/check-macos-run.py`, and `scripts/desktop/smoke-macos.js`). 

`run-macos.sh` sets up localized runtime data directories, configures log redirection pipes (`host.log`, `host-service.log`, `engine.log`), and launches the macOS application bundle via `open -W` under LaunchServices to ensure correct OS-level microphone permission associations [scripts/desktop/run-macos.sh:1-21]. 

The headless integration test `smoke-macos.js` communicates with the application through the `window.chrome.webview` RPC bridge to assert backend initialization state, inject synthesized test audio buffers, verify WAV header integrity, drive DOM UI interactions, and confirm atomic draft persistence [scripts/desktop/smoke-macos.js:1-50].

```mermaid
graph TD
    subgraph Execution ["scripts/desktop/run-macos.sh"]
        A["Set WORKBENCH_DATA Logs"] --> B["Tail Host and Engine Logs"]
        B --> C["open -W yovoice.app"]
    end

    subgraph Verification ["scripts/desktop/smoke-macos.js"]
        C --> D["Assert WKWebView RPC Bridge"]
        D --> E["Record / Import Test Audio"]
        E --> F["Verify DOM Player & Draft Save"]
    end

    style Execution fill:#fff,stroke:#333,stroke-width:2px
    style Verification fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/desktop/run-macos.sh:1-22`, `scripts/desktop/smoke-macos.js:1-50`, `scripts/desktop/check-macos-run.py:1-36`*

---

# Page: Testing and Quality

# Testing and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/check.yml
- desktop/macos/README.md
- docs/development.md
- docs/development_zh.md

</details>



## Purpose and Scope

The testing and quality assurance strategy for `yovoice` encompasses automated Go unit and integration tests, Playwright browser-based UI validation, native platform checks, and automated GitHub Actions continuous integration (CI) workflows. This parent page provides a high-level overview of the test topology across the Go backend service, React frontend, and desktop shell environments.

For granular details on specific test suites and asset pipelines, refer to the child pages:
- [Browser Test Suite](#6.1)
- [Go Tests and CI Pipelines](#6.2)
- [Build and Asset Scripts](#6.3)

```mermaid
graph TD
    TestStrategy["Testing and Quality Strategy"] --> GoBackend["Go Unit & Integration Tests"]
    TestStrategy --> BrowserUI["Playwright Browser Tests"]
    TestStrategy --> CIPipelines["GitHub Actions CI Pipelines"]
    TestStrategy --> BuildScripts["Build & Asset Scripts"]

    GoBackend -->|Verified by| GoTestCmd["go test -race ./..."]
    BrowserUI -->|Executed via| PlaywrightCmd["playwright install chromium"]
    CIPipelines -->|Orchestrated in| CheckWorkflow[".github/workflows/check.yml"]
    BuildScripts -->|Maintained in| ScriptsDir["scripts/"]

    classDef default stroke:#000,fill:none;
```
Sources: [.github/workflows/check.yml:1-75](), [docs/development.md:60-77]()

---

## 6.1. Browser Test Suite

Frontend verification relies on Playwright to run end-to-end and integration specs against the React application bundle (`web/src/`). Developers execute browser tests locally or in CI pipelines using designated tooling commands [docs/development.md:61-63]().

For detailed information on the Playwright configuration, seeding helpers, project actions, and specific assertions per feature spec, see [Browser Test Suite](#6.1).

Sources: [docs/development.md:61-63]()

---

## 6.2. Go Tests and CI Pipelines

Go backend logic—including the workbench state, generation pipelines, and remote APIs—is validated using standard testing frameworks alongside race detection [docs/development.md:65-66](). Continuous integration is managed via GitHub Actions workflow definitions [.github/workflows/check.yml:1-35]().

```mermaid
graph TD
    Trigger["GitHub Actions trigger"] --> MatrixJob["Matrix Job: package"]
    MatrixJob --> RunWin["Runner: windows-latest"]
    MatrixJob --> RunMac["Runner: macos-15"]

    RunWin --> GoTest["go test -race ./..."]
    RunWin --> WebTest[".github/workflows/check.yml"]
    RunMac --> SwiftTest["swift test --package-path desktop/macos"]

    classDef default stroke:#000,fill:none;
```
Sources: [.github/workflows/check.yml:1-81](), [docs/development.md:65-66]()

For details on `internal/testkit`, store and remote test patterns, CI check and publish pipelines, and release notes extraction scripts, see [Go Tests and CI Pipelines](#6.2).

Sources: [.github/workflows/check.yml:1-164](), [docs/development.md:65-66]()

---

## 6.3. Build and Asset Scripts

Asset preparation, dependency compilation, and cross-platform packaging are driven by standalone scripts located under `scripts/` [docs/development.md:76-76](). These scripts handle tasks such as FFmpeg conversion compilation, CLI packaging, Kokoro model runtime preparation, and license verification.

For details on build scripts, model preparation routines, and packaging parameters, see [Build and Asset Scripts](#6.3).

Sources: [docs/development.md:76-76]()

---

# Page: Browser Test Suite

# Browser Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice/serve.go
- cmd/yovoice/serve_test.go
- docs/api.md
- docs/api_zh.md
- web/browser-tests/product-ux.spec.ts
- web/browser-tests/seed.ts
- web/browser-tests/workbench.spec.ts
- web/playwright.config.ts

</details>



## Purpose and Scope

The `web/browser-tests/` directory houses the end-to-end browser test suite for the `yovoice` React web user interface [web/browser-tests/workbench.spec.ts:1-4](). Powered by Playwright, the suite validates critical frontend behaviors including draft persistence, audio waveform rendering, multi-format file and subtitle imports, expression tuning protocols, setup checklists, and local API management settings.

Sources: `web/playwright.config.ts:1-3`, `web/browser-tests/workbench.spec.ts:1-5`, `web/browser-tests/product-ux.spec.ts:1-4`

---

## 1. Playwright Configuration and Environment

The test environment is configured via `web/playwright.config.ts` [web/playwright.config.ts:1-2](). It specifies the test directory, parallel execution behavior, default browser viewport dimensions, and an integrated development web server.

- **Test Directory**: Points to `./browser-tests` matching `*.spec.ts` files [web/playwright.config.ts:2]().
- **Execution**: Fully parallelized (`fullyParallel: true`) [web/playwright.config.ts:2]().
- **Viewport**: Fixed desktop resolution of `1440x920` [web/playwright.config.ts:2]().
- **Web Server**: Automatically spins up the Vite development server using `pnpm run dev --port 4173 --strictPort` and waits for readiness at `http://127.0.0.1:4173` [web/playwright.config.ts:2]().

```mermaid
graph TD
    A["defineConfig"] --> B["testDir: ./browser-tests"]
    A --> C["baseURL: http://127.0.0.1:4173"]
    A --> D["viewport: 1440x920"]
    A --> E["webServer: pnpm run dev"]
    E --> F["Vite Dev Server"]
    F --> G["Playwright Browser Test Execution"]

    sub5["Sources: web/playwright.config.ts:1-3"]
    style A fill:none
    style F fill:none
    style G fill:none
```

Sources: `web/playwright.config.ts:1-3`

---

## 2. State Seeding Helpers

To test components against pre-existing user data without navigating manual setup steps in every test case, the test suite utilizes a helper function defined in `web/browser-tests/seed.ts` [web/browser-tests/seed.ts:5-11]().

The `seedState` function injects an initialization script via `page.addInitScript` [web/browser-tests/seed.ts:7-10](). This script writes a serialized workbench state object directly into `localStorage` under the key `'voice-workbench-v1'` before page navigation occurs [web/browser-tests/seed.ts:9](). Using `sessionStorage` ensures the seeding logic executes precisely once per page context [web/browser-tests/seed.ts:8-9]().

```mermaid
graph TD
    A["seedState(page, state)"] --> B["page.addInitScript"]
    B --> C["sessionStorage check"]
    C -->|Not Seeded| D["localStorage.setItem(voice-workbench-v1, JSON.stringify(state))"]
    D --> E["Page Navigation / Reload"]

    sub6["Sources: web/browser-tests/seed.ts:1-11"]
    style A fill:none
    style D fill:none
    style E fill:none
```

Sources: `web/browser-tests/seed.ts:1-11`

---

## 3. Workbench and Speech Studio Test Specs

The core speech creation and workbench capabilities are validated in `web/browser-tests/workbench.spec.ts` [web/browser-tests/workbench.spec.ts:1-102](). Key test suites assert the following behaviors:

### Expression Modes and Draft Persistence
- Asserts the four expression modes: Follow Timbre ("跟随音色"), Reference Performance ("参考演绎"), Mood Adjustment ("情绪调节"), and Text Guidance ("文字指导") [web/browser-tests/workbench.spec.ts:11-45]().
- Verifies emotional slider adjustments, preset buttons, reset behaviors, and model agreement popup dialogs (e.g., IndexTTS protocol inspection) [web/browser-tests/workbench.spec.ts:30-54]().
- Confirms client-side draft persistence and input value recovery across page reloads [web/browser-tests/workbench.spec.ts:46-47]().

### WAV Import, Timeline Playback, and Setup Checklist
- Tests importing synthetic WAV audio buffers (`input[type=file][accept^="audio/"]`) [web/browser-tests/workbench.spec.ts:60-64]().
- Validates the new user setup checklist (`setup-checklist`), ensuring completed steps (models, inference engine, selected voice) update their `data-done` attribute and status text [web/browser-tests/workbench.spec.ts:65-71]().
- Evaluates timeline waveform scaling (`.waveform`), horizontal scrolling (`.timeline-lane`), playback time synchronization (`footer audio`), volume muting, and voice picker dialog constraints [web/browser-tests/workbench.spec.ts:72-102]().

```mermaid
graph TD
    A["test: 四种表达方式、草稿持久化与模型协议"] --> B["Check Expression Radio Buttons"]
    A --> C["Validate Mood Sliders & Presets"]
    A --> D["Test Draft Persistence & Reload"]
    A --> E["Inspect Model Protocols"]
    
    F["test: 真实 WAV 导入、播放、裁剪和空状态"] --> G["Simulate WAV File Buffer Input"]
    F --> H["Verify Setup Checklist Completion"]
    F --> I["Test Timeline Zoom & Scrolling"]
    F --> J["Verify Audio Playback & Volume State"]

    sub7["Sources: web/browser-tests/workbench.spec.ts:1-102"]
    style A fill:none
    style F fill:none
```

Sources: `web/browser-tests/workbench.spec.ts:1-102`

---

## 4. Product UX and Local API Test Specs

Project management, file format handling, local API configuration, and storage settings are validated in `web/browser-tests/product-ux.spec.ts` [web/browser-tests/product-ux.spec.ts:1-115]().

### Project Management and Subtitle Import
- Verifies project creation menus (`nav-new`), story project navigation, card action dropdown menus, independent title renaming, and VTT subtitle file imports [web/browser-tests/product-ux.spec.ts:3-54]().

### Local API Settings
- Tests the local API toggle switch under General settings (`local-api-status`) [web/browser-tests/product-ux.spec.ts:56-62]().
- Validates port boundary error messages (requiring values between 1024 and 65535) and dynamic URL status updates [web/browser-tests/product-ux.spec.ts:63-69]().
- Asserts token generation and reset functionality [web/browser-tests/product-ux.spec.ts:71-74]().

### Multi-Format File and Text Imports
- Asserts parsing of plain text files, Windows GBK-encoded text buffers (`[0xc4, 0xe3, 0xba, 0xc3]`), Markdown syntax cleanup, SRT subtitle extraction, and edge-case validations (empty files or text exceeding 12,000 characters) [web/browser-tests/product-ux.spec.ts:79-100]().

### Storage Settings
- Validates storage path inspection, disk usage summary rendering, and residual file cleanup triggers [web/browser-tests/product-ux.spec.ts:102-112]().

```mermaid
graph TD
    A["test: 新建四种作品、取消导入、卡片菜单与重命名独立保存"] --> B["nav-new Actions & Menu"]
    A --> C["Card Rename & VTT Import"]
    
    D["test: 本机接口：开关、端口与令牌"] --> E["Toggle Local API Switch"]
    D --> F["Port Validation 1024-65535"]
    D --> G["Token Reset & curl Snippet"]

    H["test: 导入文件配音"] --> I["Plain Text, GBK, Markdown, SRT Parsing"]
    H --> J["Boundary Checks: Empty & >12k Chars"]

    K["test: 存储设置"] --> L["Storage Path & Usage Stats"]
    K --> M["Residual Cleanup Trigger"]

    sub8["Sources: web/browser-tests/product-ux.spec.ts:1-116"]
    style A fill:none
    style D fill:none
    style H fill:none
    style K fill:none
```

Sources: `web/browser-tests/product-ux.spec.ts:1-116`

---

## 5. Architecture to Code Entity Mapping

The following diagrams bridge the natural language concepts of the browser test suite to their concrete implementations and code entities within the repository.

### Diagram: Test Runner and Infrastructure Mapping
```mermaid
graph TD
    A["Playwright Test Configuration"] -->|Configures| B["web/playwright.config.ts"]
    C["Initial State Seeding"] -->|Implemented in| D["web/browser-tests/seed.ts::seedState"]
    E["Workbench & Expression Tests"] -->|Validated in| F["web/browser-tests/workbench.spec.ts"]
    G["Product UX & Local API Tests"] -->|Validated in| H["web/browser-tests/product-ux.spec.ts"]

    sub9["Sources: web/playwright.config.ts:1-3, web/browser-tests/seed.ts:1-11, web/browser-tests/workbench.spec.ts:1-5, web/browser-tests/product-ux.spec.ts:1-5"]
    style A fill:none
    style C fill:none
    style E fill:none
    style G fill:none
```

Sources: `web/playwright.config.ts:1-3`, `web/browser-tests/seed.ts:1-11`, `web/browser-tests/workbench.spec.ts:1-5`, `web/browser-tests/product-ux.spec.ts:1-5`

### Diagram: UI Assertions to DOM Elements Mapping
```mermaid
graph TD
    A["Setup Checklist Verification"] -->|Queries selector| B[".setup-checklist"]
    C["Audio Waveform Scaling"] -->|Queries selector| D[".waveform"]
    E["Timeline Lane Scrolling"] -->|Queries selector| F[".timeline-lane"]
    G["Local API Status Indicator"] -->|Queries testId| H["getByTestId('local-api-status')"]
    I["Project Row Library Management"] -->|Queries selector| J[".project-library-row"]

    sub10["Sources: web/browser-tests/workbench.spec.ts:66-83, web/browser-tests/product-ux.spec.ts:22-62"]
    style A fill:none
    style C fill:none
    style E fill:none
    style G fill:none
    style I fill:none
```

Sources: `web/browser-tests/workbench.spec.ts:66-83`, `web/browser-tests/product-ux.spec.ts:22-62`

---

# Page: Go Tests and CI Pipelines

# Go Tests and CI Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/check.yml
- .github/workflows/publish.yml
- AGENTS.md
- desktop/macos/README.md
- docs/development.md
- docs/development_zh.md
- internal/desktop/concurrency_test.go
- internal/desktop/rpc_test.go
- internal/workbench/concurrency_test.go
- scripts/release-notes.py
- scripts/test-release-notes.py

</details>



## Purpose and Scope

This page covers the technical implementation of testing suites, continuous integration (CI) workflows, and release automation scripts for `yovoice`. It details the Go testing patterns (including concurrency and race detection), the GitHub Actions pipelines defined in `.github/workflows/check.yml` and `.github/workflows/publish.yml`, and the release validation logic implemented in Python scripts.

---

## 1. Go Test Framework and Concurrency Patterns

Go tests across `workbench`, `store`, `remote`, and `desktop` validate state isolation, transaction safety under load, and API endpoint correctness. The test runner executes all tests with the Go race detector enabled (`go test -race ./...`) as enforced by development conventions and CI configurations [docs/development.md:58-74](), [AGENTS.md:42]().

### Test Organization and Concurrency Verification

Test suites utilize temporary directories via `t.TempDir()` and helper setups to isolate state modifications. 
- **RPC and State Decoupling**: `TestCallDecodesAndLogsFailures` [internal/desktop/rpc_test.go:17-53]() validates method dispatching, error mapping to `msg.CallError` codes (e.g., `msg.ErrRequestInvalid`, `msg.ErrMethodUnsupported`), draft persistence, and diagnostic logging (`service.log`).
- **Score File Round-Tripping**: `TestScoreFilesRoundTrip` [internal/desktop/rpc_test.go:55-87]() checks JSON-to-MIDI export and import integrity.
- **Concurrent Server and Method Execution**: `TestConcurrentCalls` [internal/desktop/concurrency_test.go:55-95]() spawns multiple worker goroutines performing simultaneous draft saves, voice recordings, and state reads against an `httptest.Server` instance. `TestShutdownWaitsForCalls` [internal/desktop/concurrency_test.go:98-141]() verifies non-blocking request handling and graceful shutdown synchronization.
- **Workbench Concurrency Lock Isolation**: `TestLongImportDoesNotBlockEdits` [internal/workbench/concurrency_test.go:16-44]() and `TestConcurrentSaveAndDeleteKeepReferences` [internal/workbench/concurrency_test.go:47-76]() ensure that long-running operations (such as audio streaming and transcoding imports) do not block edit transactions or break reference consistency between timelines and deleted generated media.

```mermaid
graph TD
    sub5 ["Test Entry Points"]
        sub5 --> A["TestCallDecodesAndLogsFailures\ninternal/desktop/rpc_test.go"]
        sub5 --> B["TestConcurrentCalls\ninternal/desktop/concurrency_test.go"]
        sub5 --> C["TestLongImportDoesNotBlockEdits\ninternal/workbench/concurrency_test.go"]

    sub5 --> D["TestScoreFilesRoundTrip\ninternal/desktop/rpc_test.go"]

    sub6 ["Core Execution Units"]
        A --> E["desktop.Call()\ninternal/desktop/rpc.go"]
        B --> F["workbench.Workbench\ninternal/workbench/"]
        C --> F
        D --> E

    sub7 ["Persistence & Diagnostics"]
        E --> G["schema.State\ninternal/schema/"]
        F --> G
        E --> H["diag.Log\ninternal/diag/"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub7 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Natural Language to Code Entity mapping for Go test execution flows.*

Sources: `internal/desktop/rpc_test.go`, `internal/desktop/concurrency_test.go`, `internal/workbench/concurrency_test.go`, `docs/development.md`

---

## 2. GitHub Actions CI Pipelines

Continuous integration and packaging are orchestrated via two primary GitHub Actions workflows: `.github/workflows/check.yml` and `.github/workflows/publish.yml`.

### Check and Package Workflow (`check.yml`)

The `check.yml` workflow triggers on pushes to `main`, pull requests, workflow dispatches, and workflow calls [.github/workflows/check.yml:1-7](). 
- **Concurrency Control**: PRs are grouped by workflow and branch/PR number, automatically cancelling in-progress runs for non-release builds [.github/workflows/check.yml:17-22].
- **Matrix Strategy**: Runs across `windows-latest` (`windows-x64`) and `macos-15` (`macos-arm64`) with a 90-minute timeout [.github/workflows/check.yml:25-34].
- **Step Execution**:
  1. Checks out code using `actions/checkout@v4` [.github/workflows/check.yml:36].
  2. Sets up pnpm (`pnpm/action-setup@v4`), Node.js 22 (`actions/setup-node@v4`), Go via `go-version-file: go.mod` (`actions/setup-go@v5`), and .NET 8 on Windows [.github/workflows/check.yml:42-57].
  3. Validates release notes extraction on macOS (`python3 scripts/test-release-notes.py`) [.github/workflows/check.yml:39-41].
  4. Runs frontend checks (`pnpm --dir web install --frozen-lockfile`, `pnpm --dir web run lint`, `pnpm --dir web test`) and Go race tests (`go test -race ./...`) [.github/workflows/check.yml:69-84].
  5. Caches and restores audio.cpp runtimes and ffmpeg archives based on configuration hashes (`internal/catalog/engine.json`, `scripts/build-ffmpeg.py`) [.github/workflows/check.yml:85-97].
  6. Builds platform packages using MSYS2/MinGW64 and PowerShell scripts (`scripts/desktop/build-windows.ps1`, `scripts/desktop/build-macos.sh`) [.github/workflows/check.yml:98-126].
  7. Executes post-build checks and updater verifications (`desktop/windows/ServiceChecks`, `desktop/windows/UpdateChecks`, `scripts/desktop/check-windows-update.ps1`) [.github/workflows/check.yml:127-143].

### Publish Release Workflow (`publish.yml`)

The `publish.yml` workflow automates tagging, asset collection, and GitHub Release publication [.github/workflows/publish.yml:1-16].
- **Version Validation**: Validates git tag formats (`v*`) and invokes `scripts/release-notes.py` to ensure changelog completeness prior to build execution [.github/workflows/publish.yml:17-34].
- **Build Integration**: Calls `check.yml` with `release: true` [.github/workflows/publish.yml:35-41].
- **Asset Preparation**: Downloads multi-platform artifacts, renames them with the release tag prefix, and generates a `SHA256SUMS.txt` manifest [.github/workflows/publish.yml:55-72].
- **Draft Creation & Upload**: Uses GitHub CLI (`gh release`) to create draft releases, upload build archives, and edit the release state to remove draft status (marking as a pre-release if the tag contains a hyphen) [.github/workflows/publish.yml:73-90].

```mermaid
graph TD
    sub1 ["Workflow Triggers"]
        sub1 --> A[".github/workflows/check.yml"]
        sub1 --> B[".github/workflows/publish.yml"]

    sub2 ["Validation & Build"]
        A --> C["go test -race ./...\n.github/workflows/check.yml:74"]
        A --> D["pnpm --dir web run test\n.github/workflows/check.yml:83"]
        B --> E["scripts/release-notes.py\n.github/workflows/publish.yml:34"]

    sub3 ["Packaging & Artifacts"]
        A --> F["build-windows.ps1\n.github/workflows/check.yml:123"]
        A --> G["build-macos.sh\n.github/workflows/check.yml:81"]
        B --> H["gh release upload\n.github/workflows/publish.yml:86"]

    style sub1 fill:none,stroke:#000,stroke-width:1px
    style sub2 fill:none,stroke:#000,stroke-width:1px
    style sub3 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Natural Language to Code Entity mapping for CI workflows and validation pipelines.*

Sources: `.github/workflows/check.yml`, `.github/workflows/publish.yml`, `docs/development.md`

---

## 3. Release Notes Validation and Extraction Scripts

Release notes integrity is enforced by Python tooling located in `scripts/release-notes.py` and tested via `scripts/test-release-notes.py`.

### Implementation Details

`extract_notes(changelog: str, tag: str) -> str` in `scripts/release-notes.py` performs strict syntactic and semantic validations on `CHANGELOG.md` [scripts/release-notes.py:10-32]():
1. **Tag Format Verification**: Validates that the tag matches the regex pattern `v?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?` [scripts/release-notes.py:12-13].
2. **Section Boundary Matching**: Splits the changelog by headers (`## `) and extracts the exact version section corresponding to `[{version}] - ` [scripts/release-notes.py:15-18].
3. **Non-Empty Body Check**: Ensures the extracted body contains actual text content beyond comments and headers [scripts/release-notes.py:21-24].
4. **Bilingual Enforcement**: For versions `>= 0.1.7`, it verifies the presence of non-empty `### English` and `### 简体中文` sub-sections containing bullet points (`- `) [scripts/release-notes.py:25-31].

Unit tests in `scripts/test-release-notes.py` (`ReleaseNotesTest`) validate version boundary constraints, error handling for malformed or missing sections, and mandatory bilingual release notes compliance [scripts/test-release-notes.py:10-34].

Sources: `scripts/release-notes.py`, `scripts/test-release-notes.py`, `docs/development.md`

---

# Page: Build and Asset Scripts

# Build and Asset Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- THIRD_PARTY_NOTICES.md
- internal/catalog/catalog.json
- scripts/build-ffmpeg.py
- scripts/package-cli.py
- scripts/prepare-kokoro-models.py
- web/src/shared/lib/catalog.json

</details>



## Purpose and Scope

This page documents the build automation, asset preparation scripts, and third-party licensing infrastructure located in the `scripts/` directory and root configuration files of `yovoice`. These scripts handle the deterministic compilation of trimmed system binaries (such as a stripped FFmpeg build), packaging of native inference runtimes and models (such as Kokoro GGUF generation), bundling standalone CLI archives, and satisfying compliance via `THIRD_PARTY_NOTICES.md`.

Sources: `scripts/build-ffmpeg.py:1-81` [scripts/build-ffmpeg.py:1-80](), `scripts/prepare-kokoro-models.py:1-114` [scripts/prepare-kokoro-models.py:1-113](), `scripts/package-cli.py:1-45` [scripts/package-cli.py:1-44](), `THIRD_PARTY_NOTICES.md:1-38` [THIRD_PARTY_NOTICES.md:1-37]()

---

## Trimmed FFmpeg Build Pipeline (`build-ffmpeg.py`)

The script `scripts/build-ffmpeg.py` compiles FFmpeg from fixed source archives with a heavily minimized feature set restricted strictly to audio decoding, resampling, and WAV output [scripts/build-ffmpeg.py:1-32]().

### Configuration and Digest Verification

The script targets FFmpeg version `8.1.2` and verifies the downloaded source tarball against a hardcoded SHA-256 digest (`464beb5e7bf0c311e68b45ae2f04e9cc2af88851abb4082231742a74d97b524c`) [scripts/build-ffmpeg.py:13-14](). 

It disables video, networking, documentation, debugging symbols, and all external dependencies via configure flags [scripts/build-ffmpeg.py:23-32]():
- `--disable-everything` `--disable-autodetect` `--disable-network` `--disable-doc` `--disable-debug`
- Enables demuxers for `wav,mp3,mov,aac,flac,ogg,aiff,asf,matroska` [scripts/build-ffmpeg.py:28]()
- Enables decoders for standard PCM formats, MP3, AAC, FLAC, Vorbis, Opus, WMA, and ALAC [scripts/build-ffmpeg.py:29]()
- Restricts encoders strictly to `pcm_s16le` and multiplexers to `wav` [scripts/build-ffmpeg.py:30]()

Platform-specific adjustments handle Windows MinGW static linkage (`--target-os=mingw32 --extra-ldflags=-static`) and macOS minimum deployment target constraints (`-mmacosx-version-min=14.0`) [scripts/build-ffmpeg.py:33-37]().

```mermaid
graph TD
    A["build-ffmpeg.py"] --> B["DownloadFFmpegArchive"]
    B --> C["VerifySHA256Digest"]
    C --> D["ConfigureFFmpegFlags"]
    D --> E["CompileStaticBinary"]
    E --> F["GenerateSourceBundle"]
    
    sub: "Code Entities"
    A --- S1["scripts/build-ffmpeg.py"]
    C --- S2["hashlib.sha256"]
    D --- S3["flags array"]
    F --- S4["artifacts/yovoice-ffmpeg-source.tar.gz"]
```
*Figure 1: FFmpeg build data flow bridging script logic to file outputs.*

Sources: `scripts/build-ffmpeg.py:1-81` [scripts/build-ffmpeg.py:1-80]()

---

## Kokoro Model and Runtime Preparation (`prepare-kokoro-models.py`)

The script `scripts/prepare-kokoro-models.py` uses Python bindings, `misaki`, and upstream `audio.cpp` tools to package native Kokoro GGUF models (`kokoro-82m-1.1-zh-multilingual-q8_0.gguf`) along with required pronunciation dictionaries [scripts/prepare-kokoro-models.py:1-113]().

### Frontend and G2P Customization

The script implements `chinese_v11` to build word-level pronunciation tables using `misaki.zh_frontend`, preserving intra-word tone sandhi and erhua retroflexion while ensuring compatibility with model vocabularies [scripts/prepare-kokoro-models.py:17-42](). It dynamically patches the upstream converter module (`tools/prepare_kokoro_gguf.py`) to inject custom G2P JSON tables and bundle `espeak-ng-data` assets along with component licenses [scripts/prepare-kokoro-models.py:51-100]().

```mermaid
graph TD
    A["prepare-kokoro-models.py"] --> B["LoadOfficialWeights"]
    B --> C["chinese_v11 Frontend"]
    C --> D["PatchResourceWriter"]
    D --> E["BundleEspeakNgData"]
    E --> F["ExportGGUFAndSpecJson"]

    sub: "Code Entities"
    A --- C1["scripts/prepare-kokoro-models.py"]
    C --- C2["chinese_v11()"]
    D --- C3["Writer class"]
    F --- C4["kokoro-82m-1.1-zh-multilingual-q8_0.gguf"]
```
*Figure 2: Kokoro model preparation pipeline.*

Sources: `scripts/prepare-kokoro-models.py:1-114` [scripts/prepare-kokoro-models.py:1-113]()

---

## Standalone CLI Packaging (`package-cli.py`)

The script `scripts/package-cli.py` automates the end-to-end assembly of standalone CLI release zip archives (`yovoice-cli-<platform>.zip`) without requiring Node.js or heavy GUI toolchains [scripts/package-cli.py:1-44]().

### Compilation and Archiving Workflow

1. **Environment Verification:** Detects or validates `GOOS` and `GOARCH` parameters, ensuring cross-platform builds match the local host when integrating compiled native binaries [scripts/package-cli.py:12-19]().
2. **Binary Compilation:** Compiles `cmd/yovoice` with stripped symbol tables and version injection (`-trimpath -ldflags "-s -w -X main.version=..."`) and `CGO_ENABLED="0"` [scripts/package-cli.py:25]().
3. **Tool Dependencies:** Invokes `build-ffmpeg.py` and Kokoro runtime packaging scripts to populate the tools directory [scripts/package-cli.py:26-27]().
4. **Archive Assembly:** Bundles the executable, `tools/`, root licenses (`LICENSE`, `THIRD_PARTY_NOTICES.md`, `model-license.txt`), documentation files (`docs/*.md`), and AI agent skill definitions (`skills/yovoice/**/*.md`) into a zip archive [scripts/package-cli.py:32-43]().

Sources: `scripts/package-cli.py:1-45` [scripts/package-cli.py:1-44]()

---

## Third-Party Component Licensing (`THIRD_PARTY_NOTICES.md`)

The file `THIRD_PARTY_NOTICES.md` documents legal attributions, repository URLs, and license terms for all embedded binaries, third-party libraries, models, and runtimes distributed with `yovoice` [THIRD_PARTY_NOTICES.md:1-37](). 

Key components tracked include:
- **audio.cpp v0.9.1:** Apache-2.0, providing inference runtimes for macOS (Metal) and Windows (CPU) [THIRD_PARTY_NOTICES.md:4]().
- **FFmpeg 8.1.2:** LGPL-2.1-or-later, compiled with static audio-only filters [THIRD_PARTY_NOTICES.md:8]().
- **go-meltysynth:** MIT, pure Go SoundFont synthesizer compiled directly into the Go backend service and CLI [THIRD_PARTY_NOTICES.md:24]().
- **eSpeak-ng 1.52.0 & MeCab:** GPL-3.0 and BSD/LGPL/GPL dependencies loaded by independent audio inference subprocesses [THIRD_PARTY_NOTICES.md:30-31]().
- **MCP Go SDK v1.8.0:** Apache-2.0 / MIT Model Context Protocol implementation [THIRD_PARTY_NOTICES.md:36]().

Sources: `THIRD_PARTY_NOTICES.md:1-38` [THIRD_PARTY_NOTICES.md:1-37]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_zh.md
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/shared/i18n/catalogs/en.json
- web/src/shared/i18n/catalogs/zh-cn.json
- web/src/shared/workbench.ts

</details>



## Purpose and Scope

This page provides technical definitions for yovoice-specific domain concepts, architectural components, data structures, and AI models. Each term maps directly to its underlying implementation in the Go backend service, React web UI, or inference engine layers.

---

## Core Domain Terms

### audio.cpp
The native C++ inference engine responsible for executing local text-to-speech, voice cloning, music generation, and sound synthesis models. It communicates with the Go backend through process management and IPC protocols, executing models on Apple Silicon Metal or NVIDIA CUDA.
- **Code Pointers**: `internal/engine/engine.go`, `internal/workbench/workbench.go`
- **Sources**: `internal/workbench/workbench.go:37-58`

### Draft
The core document and project entity representing an editable workspace session. A `Draft` holds synthesis settings, text scripts, subtitle cues, timeline structures, and score definitions depending on the project kind (`text`, `story`, `music`, `score`).
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/schema/draft.go`
- **Sources**: `web/src/shared/workbench.ts:32-33`

### Take (Generation)
A versioned, point-in-time record of generated audio output. Every time a user executes a generation task, yovoice preserves the output as a `Generation` (Take) that includes its own unique ID, file name, duration, and a snapshot of the `SynthesisSettings` used to produce it. This enables side-by-side comparison, auditioning, and reuse.
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/schema/state.go`
- **Sources**: `web/src/shared/workbench.ts:63`

### Stem
An individual audio track or discrete channel component (e.g., vocals, drums, bass, or individual instrument parts) exported separately from a multi-track score or timeline project.
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/score/`
- **Sources**: `web/src/shared/workbench.ts:28-29`

### Activity
The backend representation of an asynchronous, long-running background operation (such as model downloading, runtime installation, or speech synthesis). Activities track progress, status (`running`, `completed`, `failed`, `cancelled`), error metadata, and are broadcast to the client via state synchronization events.
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/workbench/workbench.go`
- **Sources**: `internal/workbench/workbench.go:110-123`, `web/src/shared/workbench.ts:69-71`

### Data Root
The local-first storage directory (`~/.yovoice` by default) containing the SQLite transaction store (`yovoice.db`), uploaded voice samples, generated media assets, downloaded models, logs, and runtimes.
- **Code Pointers**: `internal/store/store.go`, `internal/workbench/workbench.go`
- **Sources**: `internal/workbench/workbench.go:45-74`

### SoundFont
A General MIDI sound bank file (`.sf2` / `.sf3`) utilized by the score rendering engine via `go-meltysynth` to synthesize multi-track MIDI arrangements into audio waveforms.
- **Code Pointers**: `internal/score/`, `web/src/shared/workbench.ts`
- **Sources**: `web/src/shared/workbench.ts:29-31`

### Ripple Delete / Regenerate Mode
A timeline editing behavior where modifying, inserting, or deleting audio clips or timeline segments automatically shifts subsequent clips forward or backward in time (`ripple`), as opposed to leaving gaps or overwriting existing clips (`preserve`).
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/schema/`
- **Sources**: `web/src/shared/workbench.ts:23`, `web/src/shared/workbench.ts:62`

### Ducking
An audio engineering parameter (`duckDb`) assigned to an `AudioLane` that automatically attenuates (lowers) the volume level of background music or accompaniment tracks when a primary voice or dialogue track is active.
- **Code Pointers**: `web/src/shared/workbench.ts`
- **Sources**: `web/src/shared/workbench.ts:20`

### MCP (Model Context Protocol)
A standardized protocol implementation integrated into yovoice’s remote and local service layers, enabling AI assistants (such as Cursor or Claude Code) to directly discover and execute tools like `render_score` or speech generation tasks.
- **Code Pointers**: `internal/remote/mcp.go`, `docs/api.md`
- **Sources**: `CHANGELOG.md:16-51`

### OrcaRouter
The internal AI provider client and routing layer that handles connections to external LLM providers (DeepSeek, Qwen, Zhipu, OpenAI, Anthropic, OpenRouter, and local Ollama) for AI-assisted lyrics, title, and score composition.
- **Code Pointers**: `internal/llm/`, `CHANGELOG.md`
- **Sources**: `CHANGELOG.md:16-33`

---

## Model Families

### Kokoro
An ultra-lightweight, high-speed text-to-speech model family (e.g., Kokoro-82M) requiring minimal RAM/CPU resources, offering millisecond-latency synthesis across multiple voices and languages.
- **Code Pointers**: `internal/catalog/`, `README.md`
- **Sources**: `README.md:67-88`

### IndexTTS
A robust voice cloning and speech synthesis model family (IndexTTS 2.0 / 2.5) supporting multi-lingual cloning, fine-grained emotion control, and pronunciation adjustments.
- **Code Pointers**: `internal/catalog/`, `internal/engine/`
- **Sources**: `README.md:77-79`

### VoxCPM2
A 2-billion parameter model family providing text-guided voice design, zero-shot voice cloning, and transcript-assisted cloning with 48 kHz multi-lingual output.
- **Code Pointers**: `internal/catalog/`, `README.md`
- **Sources**: `README.md:79-85`

### ACE-Step
A music and song generation model family (ACE-Step 1.5 Turbo / XL Turbo) that produces complete vocal songs and instrumentals from style descriptions and lyric prompts.
- **Code Pointers**: `internal/catalog/`, `README.md`
- **Sources**: `README.md:31-89`

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: Data Root & Persistence Mapping
Bridging the conceptual data root storage space to concrete Go store structs and file paths.

```mermaid
graph TD
  DataRoot[""Data Root (~/.yovoice)""] --> Store[""store.Store (internal/store/store.go)""]
  Store --> DB[""Database File (yovoice.db)""]
  Store --> Voices[""Media Assets (voices/)""]
  Store --> Outputs[""Generated Audio (outputs/)""]
  Store --> Logs[""Diagnostics & Logs (logs/)""]
  Store --> Models[""Model Files (models/)""]
```
*Sources: `internal/workbench/workbench.go:45-74`, `internal/store/store.go`*

### Diagram 2: Generation & Take Lifecycle Mapping
Bridging the natural language concept of audio creation and takes to the Go execution pipeline and schema entities.

```mermaid
graph TD
  Create[""User Creation Request""] --> WB[""Workbench.begin (internal/workbench/workbench.go)""]
  WB --> EngineReq[""engine.BuildRequest (internal/engine/engine.go)""]
  EngineReq --> Inference[""audio.cpp Inference Engine""]
  Inference --> OutputAsset[""WAV Output File""]
  OutputAsset --> Generation[""schema.Generation / Take (web/src/shared/workbench.ts)""]
  Generation --> Timeline[""AudioTimeline / AudioLane (web/src/shared/workbench.ts)""]
```
*Sources: `internal/workbench/workbench.go:77-138`, `internal/workbench/workbench_test.go:31-36`, `web/src/shared/workbench.ts:19-23`*