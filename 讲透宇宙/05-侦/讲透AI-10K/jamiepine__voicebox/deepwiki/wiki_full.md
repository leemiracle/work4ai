# Page: Voicebox Overview

# Voicebox Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [app/package.json](app/package.json)
- [app/src/components/ServerSettings/ModelManagement.tsx](app/src/components/ServerSettings/ModelManagement.tsx)
- [app/src/lib/api/client.ts](app/src/lib/api/client.ts)
- [app/src/lib/api/types.ts](app/src/lib/api/types.ts)
- [backend/__init__.py](backend/__init__.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [docs/content/docs/overview/quick-start.mdx](docs/content/docs/overview/quick-start.mdx)
- [landing/package.json](landing/package.json)
- [landing/src/app/download/[platform]/route.ts](landing/src/app/download/[platform]/route.ts)
- [landing/src/app/download/page.tsx](landing/src/app/download/page.tsx)
- [package.json](package.json)
- [tauri/package.json](tauri/package.json)
- [tauri/src-tauri/Cargo.toml](tauri/src-tauri/Cargo.toml)
- [tauri/src-tauri/tauri.conf.json](tauri/src-tauri/tauri.conf.json)
- [web/package.json](web/package.json)

</details>



Voicebox is a local-first, open-source voice synthesis studio designed as a private alternative to cloud-based services like ElevenLabs and WisprFlow [README.md:68-72](). It enables users to clone voices from short audio samples, generate speech in 23 languages across 7 different TTS engines, and compose complex multi-voice narratives using a timeline editor [README.md:70-81]().

The system is built on a "local-first" philosophy where all model weights, voice data, and generation processes remain on the user's hardware, ensuring complete privacy [README.md:72-74]().

## System Architecture

Voicebox utilizes a hybrid architecture consisting of a **Rust-based Tauri shell**, a **React frontend**, and a **FastAPI Python backend** (running as a bundled sidecar process) [README.md:85-86](), [tauri/src-tauri/tauri.conf.json:16-16]().

### High-Level Component Interaction
The diagram below illustrates how the major subsystems communicate. The Tauri shell manages the lifecycle of the Python server and provides native OS hooks, while the React frontend communicates with the Python backend via a REST API.

```mermaid
graph TD
    subgraph "Desktop Shell (Rust)"
        [TauriApp]
        [SidecarManager]
        [NativeAudioEngine]
    end

    subgraph "Frontend (React / TS)"
        [ReactUI]
        [ZustandStores]
        [ApiClient]
    end

    subgraph "Backend (Python / FastAPI)"
        [FastAPIApp]
        [TaskQueue]
        [TTSEngines]
        [SQLiteDB]
    end

    [ReactUI] <--> [ApiClient]
    [ApiClient] <--> [FastAPIApp]
    [TauriApp] -- "Spawns voicebox-server" --> [FastAPIApp]
    [SidecarManager] -- "Monitors /health" --> [FastAPIApp]
    [FastAPIApp] -- "Schedules Tasks" --> [TaskQueue]
    [TaskQueue] -- "Inference" --> [TTSEngines]
    [TTSEngines] -- "Persists Data" --> [SQLiteDB]
    [TauriApp] -- "Exposes Native APIs" --> [ReactUI]
```
**Sources:** [tauri/src-tauri/tauri.conf.json:16-16](), [package.json:15-15](), [app/src/lib/api/client.ts:73-97](), [backend/main.py:38-45](), [README.md:85-87]()

## Key Features

*   **Multi-Engine Synthesis:** Support for 7 engines including Qwen3-TTS, LuxTTS, Chatterbox, HumeAI TADA, and Kokoro [README.md:110-122]().
*   **Voice Cloning:** Zero-shot cloning from reference audio or use of curated preset voices [README.md:75-76]().
*   **Expressive Control:** Paralinguistic tags (e.g., `[laugh]`, `[sigh]`) via Chatterbox Turbo and natural language delivery instructions via Qwen3-TTS [README.md:112-120]().
*   **Post-Processing:** Integrated effects chain including pitch shift, reverb, and compression [README.md:78-78](), [backend/models.py:39-39]().
*   **Stories Editor:** A non-linear, multi-track timeline for composing long-form audio [README.md:81-81]().
*   **MCP Server:** A built-in Model Context Protocol server allowing AI agents to speak and transcribe audio via tools like `voicebox.speak` [README.md:83-85]().
*   **Global Dictation:** A global hotkey system for speech-to-text input with auto-paste capabilities [README.md:82-82]().

## Code Entity Mapping

The following diagram bridges the conceptual "Natural Language Space" to the "Code Entity Space" by mapping system responsibilities to specific files and identifiers.

```mermaid
graph LR
    subgraph "Frontend Layer (@voicebox/app)"
        [useServerStore]
        [ApiClient]
        [GenerationRequest]
    end

    subgraph "Native Layer (@voicebox/tauri)"
        [tauri.conf.json]
        [keytap]
        [voicebox-mcp]
    end

    subgraph "Backend Layer (Python)"
        [backend/app.py]
        [VoiceProfileCreate]
        [backend/main.py]
    end

    [ApiClient] -- "POST /generate" --> [backend/app.py]
    [tauri.conf.json] -- "externalBin" --> [backend/main.py]
    [useServerStore] -- "serverUrl" --> [ApiClient]
    [ApiClient] -- "Validates Body" --> [GenerationRequest]
    [backend/main.py] -- "init_db" --> [backend/app.py]
    [backend/app.py] -- "Validates Profile" --> [VoiceProfileCreate]
```
**Sources:** [tauri/src-tauri/tauri.conf.json:16-16](), [app/src/lib/api/client.ts:73-97](), [backend/main.py:10-45](), [backend/models.py:15-29](), [backend/models.py:79-103](), [tauri/src-tauri/Cargo.toml:63-63]()

## Project Organization

The Voicebox codebase is managed as a Bun monorepo, separating the core application logic from the desktop distribution and web landing pages [package.json:5-10]().

| Package | Role | Key Technologies |
| :--- | :--- | :--- |
| `app` | Core React application logic and UI [app/package.json:2-2]() | React, Zustand, TanStack Query |
| `tauri` | Desktop shell and native OS integration [tauri/package.json:2-4]() | Rust, Tauri |
| `backend` | Python server for ML inference and data management [backend/main.py:1-5]() | FastAPI, PyTorch, MLX, SQLAlchemy |
| `landing` | Public-facing website (voicebox.sh) [landing/package.json:2-4]() | Next.js, Tailwind CSS |
| `web` | Browser-compatible version of the app [web/package.json:2-4]() | Vite, React |

For details, see [Monorepo Structure](#1.2).

## Getting Started

To begin developing or running Voicebox from source, you will need Bun and Python installed. The project uses a unified setup script to configure the environment and sidecar binaries.

*   **Development:** `bun run dev` starts the Tauri development environment and sets up the sidecar [package.json:12-12]().
*   **Production Build:** `./scripts/build-server.sh` compiles the Python backend into a binary, followed by `tauri build` [package.json:17-17]().
*   **API Generation:** `./scripts/generate-api.sh` synchronizes the TypeScript types with the Python Pydantic models [package.json:21-21]().

For details, see [Getting Started](#1.1).

**Sources:** [package.json:1-34](), [README.md:91-102](), [tauri/src-tauri/tauri.conf.json:6-11](), [.bumpversion.cfg:1-40]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backend/README.md](backend/README.md)
- [backend/STYLE_GUIDE.md](backend/STYLE_GUIDE.md)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/services/__init__.py](backend/services/__init__.py)
- [docs/content/docs/overview/quick-start.mdx](docs/content/docs/overview/quick-start.mdx)
- [landing/src/app/download/[platform]/route.ts](landing/src/app/download/[platform]/route.ts)
- [landing/src/app/download/page.tsx](landing/src/app/download/page.tsx)
- [scripts/setup-dev-sidecar.js](scripts/setup-dev-sidecar.js)

</details>



This page provides a technical guide for setting up Voicebox, covering both end-user installation and the development environment configuration. Voicebox is a local-first voice synthesis studio built with a **Tauri (Rust)** desktop shell, a **React** frontend, and a **FastAPI (Python)** backend [README.md:68-87]().

## System Requirements

| Component | Requirement |
| :--- | :--- |
| **Operating System** | macOS 11+, Windows 10+, Linux, Docker [README.md:87-98]() |
| **Python** | 3.12+ [backend/pyproject.toml:4](), [CONTRIBUTING.md:21-24]() |
| **Node.js Runtime** | Bun [CONTRIBUTING.md:16-19]() |
| **Rust** | Latest stable (for Tauri/Rust builds) [CONTRIBUTING.md:26-29]() |
| **GPU (Optional)** | NVIDIA (CUDA), Apple Silicon (MLX), AMD (ROCm), Intel Arc [README.md:87-88](), [backend/README.md:62-72]() |

**Sources:** [README.md:87-98](), [CONTRIBUTING.md:16-29](), [backend/pyproject.toml:4](), [backend/README.md:62-72]()

---

## User Installation

Users can download pre-built binaries from [voicebox.sh](https://voicebox.sh).

### Platform-Specific Setup
*   **macOS**: Available for both Apple Silicon (`mac-arm`) and Intel (`mac-intel`). The download route handles normalization of these aliases [landing/src/app/download/[platform]/route.ts:10-16]().
*   **Windows**: Distributed as an `.msi` installer [README.md:97]().
*   **Linux**: Pre-built binaries are not yet available; users are redirected to build-from-source instructions [README.md:102](), [landing/src/app/download/[platform]/route.ts:38-41]().
*   **Docker**: Supports deployment via `docker compose up` [README.md:98]().

### First-Run Model Downloads
Models are automatically downloaded from HuggingFace Hub on first use to the local data directory [CONTRIBUTING.md:72-78](), [backend/README.md:110-121]():
*   **Whisper**: Used for STT (Speech-to-Text) transcription [CONTRIBUTING.md:75]().
*   **Qwen3-TTS**: ~2GB - 4GB, required for high-quality voice cloning [CONTRIBUTING.md:76]().
*   **Kokoro**: A tiny 82M parameter model used for fast CPU-based inference with preset voices [README.md:122]().

**Sources:** [README.md:95-122](), [CONTRIBUTING.md:72-78](), [landing/src/app/download/[platform]/route.ts:10-41](), [backend/README.md:110-121]()

---

## Development Environment Setup

Voicebox uses a `justfile` to automate environment orchestration across Windows, macOS, and Linux.

### 1. Clone and Initialize
```bash
git clone https://github.com/jamiepine/voicebox.git
cd voicebox
just setup
```
The `just setup` command handles the following [CONTRIBUTING.md:46-50]():
1.  **Python Virtual Environment**: Creates a `venv` and installs dependencies. On Windows with an NVIDIA GPU, it automatically installs CUDA-enabled PyTorch [CONTRIBUTING.md:70]().
2.  **MLX Setup**: On Apple Silicon, it installs MLX-specific dependencies for hardware acceleration [CONTRIBUTING.md:49]().
3.  **JavaScript Dependencies**: Installs all workspace packages using Bun [CONTRIBUTING.md:50]().

### 2. Development Execution
To start the full stack for development:
```bash
just dev
```
In development mode, the app connects to a manually-started Python server (`just dev-backend`) rather than the bundled production sidecar [CONTRIBUTING.md:52-65](). To support Tauri compilation without a full production build, `scripts/setup-dev-sidecar.js` creates minimal placeholder binaries in `tauri/src-tauri/binaries/` to satisfy Tauri's `externalBin` requirements [scripts/setup-dev-sidecar.js:4-11, 48-52]().

### 3. Build Process
To create a production-ready bundle:
```bash
just build
```
This command builds the CPU server binary (via PyInstaller) and the Tauri installer [CONTRIBUTING.md:85](). On Windows, `just build-local` can be used to include the CUDA binary for local GPU testing [CONTRIBUTING.md:88-94]().

---

## Technical Architecture Overview

The following diagram illustrates the relationship between the development environment entities and the runtime system.

### System Connectivity and Code Entities
"This diagram bridges the Natural Language concepts of 'Frontend' and 'Backend' to the specific code entry points and communication protocols."

```mermaid
graph TD
    subgraph "Frontend_Space_(React/Tauri)"
        ["app/src/main.tsx"] --> ["ApiClient_(client.ts)"]
        ["ApiClient_(client.ts)"] -- "REST/SSE_:17493" --> ["FastAPI_Routes"]
    end

    subgraph "Backend_Space_(Python/FastAPI)"
        ["FastAPI_Routes"] --> ["backend/app.py"]
        ["backend/app.py"] --> ["backend/services/generation.py"]
        ["backend/services/generation.py"] --> ["TTSBackend_Protocol"]
        ["TTSBackend_Protocol"] --> ["MLXTTSBackend"]
        ["TTSBackend_Protocol"] --> ["PyTorchTTSBackend"]
    end

    subgraph "Storage_Space"
        ["backend/app.py"] --> ["SQLite_(voicebox.db)"]
        ["backend/app.py"] --> ["Filesystem_(generations/)"]
    end

    subgraph "Build_&_Lifecycle"
        ["justfile"] -- "starts" --> ["backend/main.py"]
        ["tauri/src-tauri/src/main.rs"] -- "spawns" --> ["voicebox-server_Sidecar"]
        ["scripts/setup-dev-sidecar.js"] -- "placeholders" --> ["tauri/src-tauri/binaries/"]
    end
```
**Sources:** [CONTRIBUTING.md:238-247](), [backend/README.md:21-45](), [scripts/setup-dev-sidecar.js:4-11](), [backend/main.py:1-25]()

---

## Quick Start: Creating Your First Voice

The workflow for generating audio involves creating a `VoiceProfile` and submitting a generation task [docs/content/docs/overview/quick-start.mdx:12-47]().

### Data Flow: Generation Lifecycle
"This diagram maps the functional steps of generating speech to the internal class methods and database models."

```mermaid
sequenceDiagram
    participant UI as [GenerationForm.tsx]
    participant API as [backend/routes/generations.py]
    participant TQ as [backend/services/task_queue.py]
    participant SVC as [backend/services/generation.py]
    participant ENG as [TTSBackend_Implementation]
    participant DB as [SQLAlchemy_Models]

    UI->>API: POST /generate (text, profile_id)
    API->>TQ: enqueue_task()
    TQ->>SVC: run_generation()
    SVC->>DB: Query VoiceProfile
    SVC->>ENG: generate(text, voice_prompt)
    ENG-->>SVC: return audio_data
    SVC->>DB: Save Generation & Version
    SVC-->>UI: SSE Status Updates
    API-->>UI: 200 OK (generation_id)
```
**Sources:** [backend/README.md:49-60](), [docs/content/docs/overview/quick-start.mdx:53-97](), [backend/services/generation.py:1-51]()

### Core Implementation Details

| Concept | Implementation Detail |
| :--- | :--- |
| **Task Queue** | A serial asyncio queue in `backend/services/task_queue.py` ensures only one GPU inference runs at a time to prevent VRAM contention [backend/README.md:53](). |
| **Sidecar Binary** | Production builds package the backend into a `voicebox-server` binary. In dev, placeholders created by `scripts/setup-dev-sidecar.js` allow the Tauri app to compile while connecting to a manual Python process [scripts/setup-dev-sidecar.js:4-11](). |
| **API Client** | The frontend `ApiClient` is generated from the FastAPI OpenAPI schema. Developers can update it by running `./scripts/generate-api.sh` while the server is active [CONTRIBUTING.md:118-125](). |
| **Python Style** | The backend follows a strict style guide enforced by `ruff`, targeting Python 3.12 features like native union types (`X | Y`) and built-in generics [backend/STYLE_GUIDE.md:1-73](), [backend/pyproject.toml:10-39](). |

---
**Sources:**
* [README.md:68-123]()
* [CONTRIBUTING.md:16-125, 238-247]()
* [backend/README.md:1-136]()
* [backend/STYLE_GUIDE.md:1-216]()
* [backend/pyproject.toml:1-84]()
* [scripts/setup-dev-sidecar.js:1-55]()
* [docs/content/docs/overview/quick-start.mdx:1-122]()
* [landing/src/app/download/[platform]/route.ts:1-46]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [app/package.json](app/package.json)
- [app/src/lib/queryClient.ts](app/src/lib/queryClient.ts)
- [app/src/main.tsx](app/src/main.tsx)
- [app/src/stores/serverStore.ts](app/src/stores/serverStore.ts)
- [backend/__init__.py](backend/__init__.py)
- [bun.lock](bun.lock)
- [landing/package.json](landing/package.json)
- [landing/src/app/page.tsx](landing/src/app/page.tsx)
- [landing/src/components/ApiSection.tsx](landing/src/components/ApiSection.tsx)
- [landing/src/components/Footer.tsx](landing/src/components/Footer.tsx)
- [landing/src/components/Navbar.tsx](landing/src/components/Navbar.tsx)
- [package.json](package.json)
- [tauri/package.json](tauri/package.json)
- [tauri/src-tauri/Cargo.toml](tauri/src-tauri/Cargo.toml)
- [tauri/src-tauri/tauri.conf.json](tauri/src-tauri/tauri.conf.json)
- [web/package.json](web/package.json)
- [web/src/platform/lifecycle.ts](web/src/platform/lifecycle.ts)

</details>



Voicebox is organized as a monorepo managed by **Bun Workspaces**. This structure facilitates the development of a unified codebase that powers a cross-platform desktop application (Tauri), a web-based interface, a landing page, and a high-performance Python backend for AI inference.

## Workspace Layout

The repository uses a flat directory structure where each major component resides in its own workspace, sharing a root configuration for linting, formatting, and versioning [package.json:5-10]().

| Workspace | Path | Primary Role |
| :--- | :--- | :--- |
| **Root** | `/` | Dependency management (Bun), CI/CD orchestration, and global scripts [package.json:1-49](). |
| **App** | `/app` | Core React/TypeScript frontend logic and UI components [app/package.json:2-3](). |
| **Tauri** | `/tauri` | Rust-based desktop shell, native OS integration, and sidecar management [tauri/src-tauri/Cargo.toml:1-4](). |
| **Backend** | `/backend` | Python/FastAPI server for TTS engine execution and audio processing [backend/__init__.py:1-3](). |
| **Web** | `/web` | Web-optimized entry point for the React application [web/package.json:2-4](). |
| **Landing** | `/landing` | Next.js website (voicebox.sh) for marketing and downloads [landing/package.json:2-4](). |

### Dependency & Script Orchestration
The root `package.json` defines the workspace members and provides global commands to start the entire stack [package.json:5-10]().
- `bun run dev`: Bootstraps the development environment, including the sidecar setup via `scripts/setup-dev-sidecar.js`, and launches the Tauri development window [package.json:12-16]().
- `bun run build`: Compiles the Python backend into a binary via `scripts/build-server.sh` and then triggers the Tauri build process [package.json:17-23]().
- `bun run generate:api`: Executes `scripts/generate-api.sh` to synchronize TypeScript types with the FastAPI OpenAPI schema [package.json:21]().

**Sources:** [package.json:1-49](), [app/package.json:1-15]()

---

## Workspace Roles & Implementation

### 1. Backend (`/backend`)
The backend is a **FastAPI** application that serves as the "brain" of Voicebox. It orchestrates TTS engines, manages the SQLite database, and provides a **Model Context Protocol (MCP)** server for agentic integrations [CHANGELOG.md:43-58]().

- **Entry Point**: The server is typically started via `uvicorn backend.main:app` during development [package.json:15]().
- **Versioning**: Tracked in `backend/__init__.py` as `__version__` [backend/__init__.py:3]().
- **Distribution**: Packaged into standalone executables (`voicebox-server` and `voicebox-mcp`) using PyInstaller, which are referenced as external binaries in the Tauri configuration [tauri/src-tauri/tauri.conf.json:16]().
- **MCP Server**: Mounted at `/mcp`, it provides tools like `voicebox.speak` and `voicebox.transcribe` for external agents [CHANGELOG.md:45-50]().

### 2. Tauri (`/tauri`)
The Tauri workspace provides the native desktop wrapper. It uses **Rust** to interface with the OS for features like global hotkeys (via the `keytap` crate) and system audio capture via `screencapturekit` (macOS) or `wasapi` (Windows) [tauri/src-tauri/Cargo.toml:30-63]().

- **Configuration**: `tauri.conf.json` defines the `voicebox-server` and `voicebox-mcp` as `externalBin` sidecars, allowing Tauri to manage their lifecycle [tauri/src-tauri/tauri.conf.json:16]().
- **Build Chain**: Tauri's `beforeBuildCommand` triggers `bun run build` in the root, which compiles the frontend assets into `../dist` [tauri/src-tauri/tauri.conf.json:8-9]().

### 3. App (`/app`)
The core UI logic. It is a Vite-powered React project containing the bulk of the application's business logic, including **Zustand** stores for state management and **TanStack Router** for navigation [app/package.json:37-59](). It is designed to be platform-agnostic, allowing it to be consumed by both the desktop shell and web targets.

### 4. Landing (`/landing`)
A **Next.js** application that serves the `voicebox.sh` website [landing/package.json:2-4](). It utilizes specialized components like `Navbar`, `Features`, and `VoiceCreator` to showcase the application [landing/src/app/page.tsx:5-18](). It also fetches live release data from an internal API to display version and download counts [landing/src/app/page.tsx:25-38]().

**Sources:** [tauri/src-tauri/tauri.conf.json:1-66](), [tauri/src-tauri/Cargo.toml:1-63](), [CHANGELOG.md:43-58](), [backend/__init__.py:1-4](), [landing/src/app/page.tsx:1-127]()

---

## Data Flow & Integration

The following diagram illustrates how the workspaces interact during a typical user session, specifically highlighting the relationship between the frontend API client and the backend sidecar.

### System Integration Map
```mermaid
graph TD
    subgraph "Frontend_Space"
        APP["@voicebox/app"] -- "client.ts" --> API["ApiClient"]
        WEB["@voicebox/web"] -- "imports" --> APP
    end

    subgraph "Desktop_Shell"
        TAURI["@voicebox/tauri"] -- "Mounts" --> APP
        TAURI -- "externalBin" --> SERVER_BIN["voicebox-server"]
        TAURI -- "externalBin" --> MCP_BIN["voicebox-mcp"]
    end

    subgraph "Backend_Space"
        SERVER_BIN -- "FastAPI" --> ROUTES["backend/routes/"]
        ROUTES -- "asyncio" --> QUEUE["task_queue.py"]
        QUEUE -- "TTSBackend" --> ENGINES["backends/"]
        MCP_BIN -- "FastMCP" --> MCP_ROUTES["/mcp"]
    end

    API -- "REST / SSE" --> ROUTES
    API -- "HTTP MCP" --> MCP_ROUTES
```
**Sources:** [package.json:5-10](), [tauri/src-tauri/tauri.conf.json:16](), [app/package.json:35-38](), [CHANGELOG.md:41-45]()

---

## Versioning & Synchronization

Voicebox uses a centralized versioning strategy managed by `.bumpversion.cfg`. This ensures that the frontend, backend, Tauri manifest, and Cargo crates all stay in sync during a release [CHANGELOG.md:1-4]().

| File Path | Entity Updated |
| :--- | :--- |
| `package.json` | Root Monorepo Version [package.json:3]() |
| `tauri/src-tauri/tauri.conf.json` | Desktop App Bundle Version [tauri/src-tauri/tauri.conf.json:4]() |
| `tauri/src-tauri/Cargo.toml` | Rust Crate Version [tauri/src-tauri/Cargo.toml:3]() |
| `backend/__init__.py` | Python Server Version [backend/__init__.py:3]() |
| `app/package.json` | Frontend Logic Version [app/package.json:3]() |
| `landing/package.json` | Marketing Site Version [landing/package.json:3]() |
| `web/package.json` | Web Target Version [web/package.json:4]() |

### Code Entity Versioning Flow
```mermaid
sequenceDiagram
    participant BV as ".bumpversion.cfg"
    participant PJ as "package.json (Root)"
    participant TC as "tauri.conf.json"
    participant PY as "backend/__init__.py"
    participant AP as "app/package.json"
    participant LP as "landing/package.json"

    Note over BV: User runs bumpversion
    BV ->> PJ: Update "version": "0.5.0"
    BV ->> TC: Update "version": "0.5.0"
    BV ->> PY: Update __version__ = "0.5.0"
    BV ->> AP: Update "version": "0.5.0"
    BV ->> LP: Update "version": "0.5.0"
```
**Sources:** [.bumpversion.cfg:1-40](), [package.json:3](), [tauri/src-tauri/tauri.conf.json:4](), [backend/__init__.py:3](), [landing/package.json:3]()

---

# Page: Desktop Application (Tauri Layer)

# Desktop Application (Tauri Layer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [app/package.json](app/package.json)
- [backend/__init__.py](backend/__init__.py)
- [backend/server.py](backend/server.py)
- [landing/package.json](landing/package.json)
- [package.json](package.json)
- [tauri/package.json](tauri/package.json)
- [tauri/src-tauri/Cargo.lock](tauri/src-tauri/Cargo.lock)
- [tauri/src-tauri/Cargo.toml](tauri/src-tauri/Cargo.toml)
- [tauri/src-tauri/src/main.rs](tauri/src-tauri/src/main.rs)
- [tauri/src-tauri/tauri.conf.json](tauri/src-tauri/tauri.conf.json)
- [web/package.json](web/package.json)

</details>



The Desktop Application layer provides a native OS wrapper for the Voicebox ecosystem using the [Tauri](https://tauri.app/) framework. It serves as the orchestration layer that binds the React-based user interface to the local system, managing the lifecycle of the Python inference server and exposing low-level hardware capabilities—such as system audio loopback capture and global hotkeys—that are unavailable to standard web browsers.

## Architecture Overview

Voicebox follows a "Sidecar" architecture. The Tauri Core (written in Rust) acts as the host process, which spawns and monitors bundled executables (the `voicebox-server` and `voicebox-mcp`). The React frontend communicates with this backend via a local REST API, while Tauri provides native primitives for window management, file system access, and audio processing.

### System Components Diagram

The following diagram illustrates how the Tauri layer bridges the gap between the TypeScript frontend and the native OS/Python environment, including the specialized "Dictate" window.

**Tauri Orchestration Layer**
```mermaid
graph TD
    subgraph "Frontend (React / @voicebox/app)"
        [App.tsx] -- "calls" --> [PlatformContext]
        [DictateWindow.tsx] -- "renders in" --> DW["DICTATE_WINDOW_LABEL"]
    end

    subgraph "Tauri Core (Rust / src-tauri)"
        [PlatformContext] -- "invokes" --> [main.rs]
        [main.rs] -- "manages" --> S["SERVER_PORT (17493)"]
        [main.rs] -- "spawns" --> E["externalBin: voicebox-server"]
        [main.rs] -- "controls" --> DW
        [main.rs] -- "utilizes" --> F["audio_capture.rs"]
        [main.rs] -- "utilizes" --> G["audio_output.rs"]
        [main.rs] -- "monitors" --> HK["hotkey_monitor.rs"]
    end

    subgraph "Native OS"
        E -- "Process" --> H["voicebox-server (FastAPI)"]
        F -- "API" --> I["ScreenCaptureKit / WASAPI"]
        G -- "API" --> J["CPAL / CoreAudio"]
        HK -- "Global Tap" --> K["keytap crate"]
    end

    H -- "REST API" --> [App.tsx]
```
Sources: [tauri/src-tauri/src/main.rs:19-25](), [tauri/src-tauri/src/main.rs:124-124](), [tauri/src-tauri/tauri.conf.json:16-16](), [tauri/src-tauri/Cargo.toml:63-63]()

### Native Logic and Command Mapping
The following diagram maps the high-level application features to their specific Rust modules and internal function calls within the Tauri layer.

**Native Feature Mapping**
```mermaid
graph LR
    subgraph "Native Capabilities"
        [Dictation Overlay] --> BW["build_dictate_window"]
        [Dictation Overlay] --> ED["ensure_dictate_window"]
        [Global Hotkeys] --> HM["hotkey_monitor.rs"]
        [Process Health] --> CH["check_health"]
        [Process Health] --> FP["find_voicebox_pid_on_port"]
        [System Audio] --> AC["audio_capture.rs"]
        [System Audio] --> AO["audio_output.rs"]
    end

    subgraph "Code Entity (Rust)"
        BW --- [tauri/src-tauri/src/main.rs:32-61]
        ED --- [tauri/src-tauri/src/main.rs:75-81]
        HM --- [tauri/src-tauri/src/hotkey_monitor.rs]
        CH --- [tauri/src-tauri/src/main.rs:175-189]
        FP --- [tauri/src-tauri/src/main.rs:134-165]
        AC --- [tauri/src-tauri/src/audio_capture.rs]
        AO --- [tauri/src-tauri/src/audio_output.rs]
    end
```
Sources: [tauri/src-tauri/src/main.rs:32-81](), [tauri/src-tauri/src/main.rs:134-189](), [tauri/src-tauri/src/main.rs:4-16]()

## Core Responsibilities

### 1. Server Lifecycle and Sidecar Management
Tauri is responsible for the "cold start" of the application. On launch, `main.rs` defines the default port `17493` [tauri/src-tauri/src/main.rs:124-124]() and manages the bundled `voicebox-server` and `voicebox-mcp` binaries defined in `tauri.conf.json` [tauri/src-tauri/tauri.conf.json:16-16](). It implements a watchdog protocol to ensure the backend exits when the UI is closed.

*   **Key Files:** `tauri/src-tauri/src/main.rs`, `tauri/src-tauri/tauri.conf.json`
*   **Details:** For more information on process monitoring, port discovery, and the sentinel file protocol, see [Server Lifecycle and Sidecar Management](#2.1).

### 2. Native Audio Hardware Access
While the browser can play audio, it cannot easily capture system-wide loopback audio or perform low-latency multi-device routing. The Tauri layer includes a dedicated Rust audio subsystem that handles:
*   **Capture:** Utilizing `screencapturekit` (macOS) [tauri/src-tauri/Cargo.toml:31]() and `wasapi` (Windows) [tauri/src-tauri/Cargo.toml:37]() for loopback.
*   **Output:** Managing `cpal` streams [tauri/src-tauri/Cargo.toml:26]() for multi-channel audio playback.

*   **Key Files:** `tauri/src-tauri/src/audio_capture.rs`, `tauri/src-tauri/src/audio_output.rs`
*   **Details:** For technical details on resampling pipelines and platform-specific capture drivers, see [Native Audio: Capture and Output](#2.2).

### 3. Platform Abstraction Layer (PAL)
The React application is designed to be "platform agnostic." It interacts with a `PlatformContext` which detects if the app is running inside a Tauri shell or a standard browser.
*   **In Tauri:** The context maps calls to native `invoke()` commands or `tauri-plugin-shell` [tauri/package.json:11-18]().
*   **In Web/Docker:** The context provides mock implementations or direct fetch calls to a remote server.

*   **Key Files:** `app/src/platform/PlatformContext.ts`
*   **Details:** For the implementation of the TypeScript-to-Rust bridge, see [Platform Abstraction Layer](#2.3).

### 4. Global Input and Overlays
Voicebox implements global hotkey capture using the `keytap` crate [tauri/src-tauri/Cargo.toml:63](). This allows users to trigger recording from any application. When active, Tauri manages a specialized transparent window (`DICTATE_WINDOW_LABEL`) [tauri/src-tauri/src/main.rs:23-23]() that displays a floating "pill" UI with specific dimensions [tauri/src-tauri/src/main.rs:24-25]().

## Configuration and Tooling

The Tauri layer is configured via `tauri.conf.json`, which defines the build pipeline, updater endpoints, and security permissions.

| Feature | Configuration Detail | Source |
| :--- | :--- | :--- |
| **Product Name** | `Voicebox` | [tauri/src-tauri/tauri.conf.json:3]() |
| **Version** | `0.5.0` | [tauri/src-tauri/tauri.conf.json:4]() |
| **Sidecar Binaries** | `voicebox-server`, `voicebox-mcp` | [tauri/src-tauri/tauri.conf.json:16]() |
| **Update Endpoint** | GitHub Releases | [tauri/src-tauri/tauri.conf.json:64]() |
| **Server Port** | `17493` | [tauri/src-tauri/src/main.rs:124]() |

### Native Command Mapping
The frontend interacts with the Rust core via several registered modules and window management functions defined in `main.rs`:

| Module/Function | Description | Source |
| :--- | :--- | :--- |
| `hotkey_monitor` | Manages global keyboard chords for dictation. | [tauri/src-tauri/src/main.rs:10]() |
| `ensure_dictate_window` | Idempotent creation of the floating pill overlay. | [tauri/src-tauri/src/main.rs:75]() |
| `check_health` | Verifies the Python server is responding correctly with `HealthResponse`. | [tauri/src-tauri/src/main.rs:175]() |

## Dependency Map

The Tauri layer relies on several critical Rust crates for its native capabilities:
*   `tauri`: The core framework [tauri/src-tauri/Cargo.toml:16]().
*   `cpal`: Cross-platform audio I/O library [tauri/src-tauri/Cargo.toml:26]().
*   `reqwest`: Used for health-checking the Python server [tauri/src-tauri/Cargo.toml:23]().
*   `keytap`: Global keyboard monitoring [tauri/src-tauri/Cargo.toml:63]().
*   `screencapturekit`: macOS system audio capture [tauri/src-tauri/Cargo.toml:31]().

---

**Next Steps:**
*   To understand how the Python process is managed, visit [Server Lifecycle and Sidecar Management](#2.1).
*   To explore the audio processing engine, visit [Native Audio: Capture and Output](#2.2).
*   To see how the React app bridges to these native features, visit [Platform Abstraction Layer](#2.3).

---

# Page: Server Lifecycle and Sidecar Management

# Server Lifecycle and Sidecar Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/lib/queryClient.ts](app/src/lib/queryClient.ts)
- [app/src/main.tsx](app/src/main.tsx)
- [app/src/stores/serverStore.ts](app/src/stores/serverStore.ts)
- [backend/server.py](backend/server.py)
- [tauri/src-tauri/Cargo.lock](tauri/src-tauri/Cargo.lock)
- [tauri/src-tauri/src/main.rs](tauri/src-tauri/src/main.rs)
- [tauri/src/platform/filesystem.ts](tauri/src/platform/filesystem.ts)
- [web/src/platform/filesystem.ts](web/src/platform/filesystem.ts)
- [web/src/platform/lifecycle.ts](web/src/platform/lifecycle.ts)

</details>



This page details the coordination between the Tauri desktop application (Rust) and the Python-based `voicebox-server`. It covers how the application ensures the correct server version is running, manages port allocation, implements a robust watchdog for clean shutdowns, and handles the "keep running" persistence mode.

## Architecture Overview

Voicebox operates as a multi-process application. The Tauri frontend acts as the orchestrator, while the Python sidecar handles the heavy lifting of TTS inference, model management, and audio processing.

### Lifecycle Flow
The lifecycle is managed primarily through `tauri/src-tauri/src/main.rs` and the platform abstraction layer used by the frontend.

1.  **Startup**: Tauri attempts to locate or spawn the sidecar via the `startServer` call in the platform implementation [web/src/platform/lifecycle.ts:7-12]().
2.  **Handshake**: Verification of version and health via the `/health` endpoint [tauri/src-tauri/src/main.rs:175-189]().
3.  **Monitoring**: A bidirectional watchdog ensures both processes are alive [backend/server.py:114-125]().
4.  **Shutdown**: Graceful termination or transition to background mode based on the `keepServerRunningOnClose` setting [app/src/stores/serverStore.ts:15-16]().

## Sidecar Discovery and Port Management

Voicebox defaults to port `17493` [tauri/src-tauri/src/main.rs:124](). Before spawning a new sidecar process, the application checks if a server is already active on that port to support development workflows or "Keep Running" mode.

### Port Occupancy Logic
The discovery mechanism varies by platform to ensure reliability:
*   **Windows**: Uses PowerShell `Get-NetTCPConnection` to find the PID owning the port, followed by a `tasklist` check to verify the process name contains "voicebox" [tauri/src-tauri/src/main.rs:134-165](). This replaces older `netstat` methods that failed on systems with corrupted DLLs [tauri/src-tauri/src/main.rs:131-132]().
*   **Unix**: Uses standard socket connection attempts to identify the listening process.

### Health Validation
To prevent connecting to an unrelated service on the same port, the app performs a strict health check via `check_health`. It validates that the `/health` endpoint returns a JSON payload matching the `HealthResponse` schema: `status` must be `"healthy"`, and both `model_loaded` and `gpu_available` must be present as booleans [tauri/src-tauri/src/main.rs:175-189](). The frontend store `isLoopbackVoiceboxServerUrl` also enforces this specific port for local instances [app/src/stores/serverStore.ts:49-62]().

**Sources:** [tauri/src-tauri/src/main.rs:124-189](), [app/src/stores/serverStore.ts:49-62]()

## Startup and Version Matching

The startup process is triggered by `startServer` in the platform abstraction layer. In a Tauri environment, this invokes the native sidecar execution logic.

### The Version Check Optimization
The Python server contains a "fast path" for versioning. When called with `--version`, it imports only `__version__` from the `backend` package, prints it, and exits immediately [backend/server.py:46-49](). This allows the Rust side to verify compatibility without waiting for heavy libraries like `torch` or `transformers` to initialize, which can take 30+ seconds [backend/server.py:44-45]().

### Sequence Diagram: Server Initialization
This diagram bridges the **App Startup Logic** to the **Rust/Python Interaction**.

```mermaid
sequenceDiagram
    participant UI as "App.tsx / serverStore"
    participant LC as "PlatformContext (tauriLifecycle)"
    participant RS as "main.rs (Rust)"
    participant PY as "voicebox-server (Python)"

    UI->>LC: startServer(isRemote, customModelsDir)
    LC->>RS: invoke("start_server")
    RS->>RS: find_voicebox_pid_on_port(17493)
    alt Port Free
        RS->>PY: shell.sidecar("voicebox-server")
        PY->>PY: check --version (Fast Path)
        PY-->>RS: "voicebox-server 0.5.0"
        RS->>PY: Spawn full process with --parent-pid
    else Port Occupied
        RS->>RS: check_health(17493)
    end
    RS-->>LC: "http://127.0.0.1:17493"
    LC-->>UI: setIsConnected(true)
```
**Sources:** [backend/server.py:44-49](), [tauri/src-tauri/src/main.rs:124-165](), [web/src/platform/lifecycle.ts:7-12](), [app/src/stores/serverStore.ts:64-92]()

## Watchdog Protocol

To prevent "zombie" Python processes, the server implements a parent watchdog [backend/server.py:114]().

1.  **PID Monitoring**: The server starts a background thread `_watch` that polls the parent process ID (Tauri's PID) using cross-platform checks [backend/server.py:176-180](). On Windows, it uses `OpenProcess` with `PROCESS_QUERY_LIMITED_INFORMATION` and checks `GetExitCodeProcess` for `STILL_ACTIVE` [backend/server.py:147-161](). On Unix, it uses `os.kill(pid, 0)` [backend/server.py:171]().
2.  **The Keep-Running Sentinel**: The Tauri app can signal the server to remain alive. The server monitors for a `.keep-running` sentinel file in the `data_dir` [backend/server.py:121-125]().
3.  **Watchdog Disabling**: The `disable_watchdog` function can be called to stop the monitoring thread [backend/server.py:102-105](). On Unix, this also ignores `SIGHUP` to survive when the parent's session leader exits [backend/server.py:109-111]().

**Sources:** [backend/server.py:102-190]()

## Shutdown and Persistence

The shutdown behavior is determined by the `keepServerRunningOnClose` state stored in the `useServerStore` [app/src/stores/serverStore.ts:15-16]().

### Window Close Handler
The `setupWindowCloseHandler` coordinates the exit. In Tauri, this ensures that the server's lifecycle is tied to the window unless persistence is requested.

| Condition | Action | Implementation |
| :--- | :--- | :--- |
| `keepRunning` is `false` | Stop sidecar immediately | `platform.lifecycle.stopServer()` (via watchdog exit) [web/src/platform/lifecycle.ts:14-16]() |
| `keepRunning` is `true` | Allow Close & Persist | Sentinel file created; watchdog disabled [backend/server.py:121-125]() |

### Data Flow: Persistence Management
This diagram maps **Frontend Settings** to **Server Runtime State**.

```mermaid
graph TD
    subgraph "Frontend Space"
        SS["useServerStore (Zustand)"]
        LC["PlatformContext (Lifecycle)"]
    end

    subgraph "Rust Layer (main.rs)"
        KS["set_keep_server_running"]
        EV["window-close-requested listener"]
    end

    subgraph "Python Sidecar (server.py)"
        WD["_start_parent_watchdog"]
        SN[".keep-running sentinel"]
    end

    SS -->|keepServerRunningOnClose| LC
    LC -->|invoke| KS
    KS -->|Update State| EV
    EV -->|If Persist| SN
    SN -->|Check in _watch| WD
    WD -->|If exists| STOP_POLLING["Graceful Watchdog Exit"]
    WD -->|If missing & Parent Dead| EXIT_PROC["sys.exit(0)"]
```

**Sources:** [app/src/stores/serverStore.ts:15-16](), [backend/server.py:114-190](), [tauri/src-tauri/src/main.rs:124-165](), [web/src/platform/lifecycle.ts:23-25]()

---

# Page: Native Audio: Capture and Output

# Native Audio: Capture and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/App.tsx](app/src/App.tsx)
- [app/src/components/AudioPlayer/AudioPlayer.tsx](app/src/components/AudioPlayer/AudioPlayer.tsx)
- [app/src/components/History/HistoryTable.tsx](app/src/components/History/HistoryTable.tsx)
- [app/src/components/Sidebar.tsx](app/src/components/Sidebar.tsx)
- [app/src/lib/hooks/useSystemAudioCapture.ts](app/src/lib/hooks/useSystemAudioCapture.ts)
- [app/src/platform/types.ts](app/src/platform/types.ts)
- [tauri/src-tauri/build.rs](tauri/src-tauri/build.rs)
- [tauri/src-tauri/src/audio_capture/linux.rs](tauri/src-tauri/src/audio_capture/linux.rs)
- [tauri/src-tauri/src/audio_capture/macos.rs](tauri/src-tauri/src/audio_capture/macos.rs)
- [tauri/src-tauri/src/audio_capture/mod.rs](tauri/src-tauri/src/audio_capture/mod.rs)
- [tauri/src-tauri/src/audio_capture/windows.rs](tauri/src-tauri/src/audio_capture/windows.rs)
- [tauri/src-tauri/src/audio_output.rs](tauri/src-tauri/src/audio_output.rs)
- [tauri/src-tauri/src/lib.rs](tauri/src-tauri/src/lib.rs)
- [tauri/src-tauri/tests/audio_capture_test.rs](tauri/src-tauri/tests/audio_capture_test.rs)
- [tauri/src/platform/audio.ts](tauri/src/platform/audio.ts)
- [web/src/platform/audio.ts](web/src/platform/audio.ts)

</details>



The native audio subsystem in Voicebox handles two primary responsibilities: capturing system audio loopback (for voice cloning and sample creation) and routing generated audio to specific hardware output devices. While the web version of the application uses standard Web Audio APIs [web/src/platform/audio.ts:3-27](), the desktop (Tauri) version leverages Rust-side implementations to bypass browser limitations, such as the inability to capture system-wide audio or address specific hardware channels independently.

## System Audio Loopback Capture

Voicebox provides a cross-platform implementation for capturing "what you hear" (loopback) without requiring external virtual cables. This is primarily used in the `useSystemAudioCapture` hook for recording voice samples from other applications [app/src/lib/hooks/useSystemAudioCapture.ts:13-16]().

### Platform Implementations

The capture logic is abstracted behind the `PlatformAudio` interface [app/src/platform/types.ts:44-51](). On the Rust side, the `AudioCaptureState` struct manages the shared state of the recording session, including sample buffers, sample rate, and stop signals [tauri/src-tauri/src/audio_capture/mod.rs:20-28]().

| Platform | Technology | Implementation Details |
| :--- | :--- | :--- |
| **macOS** | `ScreenCaptureKit` | Uses `SCStream` with `SCContentFilter` configured for audio-only capture [tauri/src-tauri/src/audio_capture/macos.rs:43-54](). Requires macOS 12.3+ for full functionality [tauri/src-tauri/src/audio_capture/macos.rs:151-153](). |
| **Windows** | `WASAPI` | Uses `IAudioClient` in loopback mode (`AUDCLNT_STREAMFLAGS_LOOPBACK`) on a dedicated COM thread [tauri/src-tauri/src/audio_capture/windows.rs:102-108](). |
| **Linux** | `PulseAudio`/`PipeWire` | Attempts to find a `.monitor` source via `pactl` [tauri/src-tauri/src/audio_capture/linux.rs:13-17]() and selects the matching `cpal` input device by name [tauri/src-tauri/src/audio_capture/linux.rs:104-108](). |

### Data Flow: Capture to Frontend

The capture process follows a "Start -> Buffer -> Stop -> Base64" flow to transfer binary data across the Tauri bridge.

**Title: System Audio Capture Data Flow**
```mermaid
graph TD
    subgraph "Frontend (TypeScript)"
        A["useSystemAudioCapture.ts"] -- "invoke('start_system_audio_capture')" --> B["tauriAudio.ts"]
        G["tauriAudio.ts"] -- "atob() + Blob" --> H["UI Component"]
    end

    subgraph "Native (Rust)"
        B -- "start_capture()" --> C["AudioCaptureState"]
        C -- "Spawn Thread" --> D["Platform Capture Loop"]
        D -- "push samples" --> E["Arc<Mutex<Vec<f32>>>"]
        F["stop_capture()"] -- "samples_to_wav()" --> G
    end

    E -- "on stop" --> F
```
Sources: [app/src/lib/hooks/useSystemAudioCapture.ts:67-110](), [tauri/src-tauri/src/audio_capture/mod.rs:20-28](), [tauri/src-tauri/src/audio_capture/windows.rs:157-175](), [tauri/src-tauri/src/audio_capture/linux.rs:113-120]()

## Multi-Device Output Routing

Voicebox allows users to route audio to multiple hardware devices simultaneously. This is used for advanced setups where different "Channels" (configured in the UI) target specific hardware outputs (e.g., routing a specific voice to a virtual mixer input).

### The AudioOutputState Pipeline

The `AudioOutputState` struct [tauri/src-tauri/src/audio_output.rs:13-16]() manages the `cpal` host and global playback state. When `play_audio_to_devices` is called, the system performs the following steps:

1.  **Decoding**: The raw bytes (usually WAV) are decoded into `f32` samples using the `symphonia` crate [tauri/src-tauri/src/audio_output.rs:123-146]().
2.  **Device Discovery**: Hardware devices are matched against stable IDs generated from device names [tauri/src-tauri/src/audio_output.rs:47-49]().
3.  **Resampling**: The `play_to_device` function handles resampling the input audio to match the specific hardware's native sample rate [tauri/src-tauri/src/audio_output.rs:114-115]().
4.  **Parallel Streams**: A separate `cpal::Stream` is opened for every target device, all consuming from the same sample buffer [tauri/src-tauri/src/audio_output.rs:111-117]().

### Frontend Integration

The `AudioPlayer` component determines whether to use the browser's `WaveSurfer` (Web Audio) or the native Rust pipeline based on whether the profile has assigned native channels [app/src/components/AudioPlayer/AudioPlayer.tsx:52-65]().

**Title: Native Audio Playback Routing**
```mermaid
graph TD
    subgraph "Frontend Entities"
        P["playerStore.ts"] -- "audioUrl + profileId" --> AP["AudioPlayer.tsx"]
        AP -- "check" --> UC["useQuery(['profile-channels'])"]
    end

    subgraph "Tauri Bridge"
        AP -- "invoke('play_audio_to_devices')" --> TA["tauriAudio.ts"]
    end

    subgraph "Rust Backend Entities"
        TA -- "play_audio_to_devices()" --> AOS["AudioOutputState"]
        AOS -- "decode_wav()" --> D["Symphonia Decoder"]
        AOS -- "spawn stream" --> C1["cpal::Device (Monitor)"]
        AOS -- "spawn stream" --> C2["cpal::Device (Virtual Cable)"]
    end
```
Sources: [app/src/components/AudioPlayer/AudioPlayer.tsx:36-65](), [tauri/src-tauri/src/audio_output.rs:65-71](), [tauri/src-tauri/src/audio_output.rs:111-117]()

## Key Components and Functions

### Rust (Native)
*   **`AudioOutputState::list_output_devices`**: Enumerates system output devices and generates stable IDs like `device_speakers_realtek` [tauri/src-tauri/src/audio_output.rs:33-63]().
*   **`AudioOutputState::stop_all_playback`**: Sets an `AtomicBool` flag that causes all active `cpal` callback loops to output silence and terminate [tauri/src-tauri/src/audio_output.rs:26-31]().
*   **`AudioCaptureState::reset`**: Clears internal sample buffers and error states before a new recording session [tauri/src-tauri/src/audio_capture/mod.rs:43-46]().
*   **`decode_wav`**: Uses `symphonia` to extract samples, sample rate, and channel count from raw binary data [tauri/src-tauri/src/audio_output.rs:123-146]().

### TypeScript (Frontend)
*   **`useSystemAudioCapture`**: React hook managing the state (duration, recording status) of a capture session [app/src/lib/hooks/useSystemAudioCapture.ts:13-25]().
*   **`AudioPlayer` routing**: Logic that decides between `wavesurfer.play()` and `platform.audio.playToDevices()` based on the existence of non-default device assignments [app/src/components/AudioPlayer/AudioPlayer.tsx:52-65]().

## Build Considerations (macOS)
On macOS, `ScreenCaptureKit` is a weak-linked framework because it is not available on versions older than 12.3. The `build.rs` script handles this linking and ensures the Swift runtime paths are correctly added to the RPATH to allow the app to launch on older systems while gating features at runtime [tauri/src-tauri/build.rs:5-15]().

Sources: [tauri/src-tauri/build.rs:5-15](), [tauri/src-tauri/src/audio_capture/macos.rs:151-153]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/platform/types.ts](app/src/platform/types.ts)
- [tauri/src-tauri/src/audio_capture/macos.rs](tauri/src-tauri/src/audio_capture/macos.rs)
- [tauri/src/platform/audio.ts](tauri/src/platform/audio.ts)
- [tauri/src/platform/filesystem.ts](tauri/src/platform/filesystem.ts)
- [tauri/src/platform/updater.ts](tauri/src/platform/updater.ts)
- [web/src/platform/audio.ts](web/src/platform/audio.ts)
- [web/src/platform/filesystem.ts](web/src/platform/filesystem.ts)

</details>



The Platform Abstraction Layer (PAL) provides a unified TypeScript interface that allows the Voicebox React application to run across disparate environments: as a native desktop application (via Tauri) and as a web-based application (via Browser/Docker). By decoupling the UI from environment-specific APIs—such as file system access, native audio capture, and update management—the codebase maintains a single frontend source while leveraging native capabilities when available.

### Architecture Overview

The PAL is structured around a `PlatformContext` that injects environment-specific implementations at the root of the application. This allows components to call methods like `saveFile` without knowing whether they are interacting with the Tauri `fs` plugin or the browser's Download API.

#### Platform Abstraction Flow

This diagram illustrates how a UI component interacts with the abstraction layer to perform platform-specific actions, specifically focusing on audio and filesystem entities.

```mermaid
graph TD
    subgraph "React Application Space"
        [App] -- "uses" --> [PlatformContext]
        [GpuPage] -- "uses" --> [PlatformContext]
    end

    subgraph "Abstraction Layer (Interfaces)"
        [PlatformContext] -- "Interface" --> [PlatformFilesystem]
        [PlatformContext] -- "Interface" --> [PlatformAudio]
        [PlatformContext] -- "Interface" --> [PlatformUpdater]
        [PlatformContext] -- "Interface" --> [PlatformLifecycle]
    end

    subgraph "Tauri Implementation"
        [tauriFilesystem] -- "wraps" --> [Tauri_Plugins]
        [tauriLifecycle] -- "invokes" --> [Tauri_Commands]
        [tauriAudio] -- "invokes" --> [Tauri_Commands]
        [Tauri_Plugins] --> [plugin-fs]
        [Tauri_Plugins] --> [plugin-dialog]
        [Tauri_Plugins] --> [plugin-shell]
    end

    subgraph "Web Implementation"
        [webLifecycle] -- "simulates" --> [Web_Environment]
        [webFilesystem] -- "wraps" --> [Browser_APIs]
        [webAudio] -- "throws" --> [NotSupportedError]
    end

    [App] -.-> [PlatformContext]
```
**Sources:** [app/src/platform/types.ts:74-80](), [tauri/src/platform/filesystem.ts:3-38](), [tauri/src/platform/audio.ts:4-44](), [web/src/platform/audio.ts:3-27]()

---

### Implementation Details

The abstraction is divided into functional areas defined by TypeScript interfaces in [app/src/platform/types.ts:1-80](). The primary implementations reside in `tauri/src/platform/` and `web/src/platform/`.

#### 1. Filesystem Abstraction (`PlatformFilesystem`)
The `tauriFilesystem` implementation utilizes Tauri's plugin system to provide native "Save As" dialogs and direct disk writes.

| Function | Tauri Implementation | Web Implementation |
| :--- | :--- | :--- |
| `saveFile` | Uses `@tauri-apps/plugin-dialog` to pick a path and `@tauri-apps/plugin-fs` to write `Uint8Array` [tauri/src/platform/filesystem.ts:4-24](). | Creates a temporary `<a>` tag with a Blob URL and triggers `.click()` [web/src/platform/filesystem.ts:4-14](). |
| `openPath` | Uses `@tauri-apps/plugin-shell` to open the file/folder in the OS explorer [tauri/src/platform/filesystem.ts:26-29](). | No-op [web/src/platform/filesystem.ts:16-18](). |
| `pickDirectory` | Uses `open` from `@tauri-apps/plugin-dialog` with `directory: true` [tauri/src/platform/filesystem.ts:31-37](). | Returns `null` [web/src/platform/filesystem.ts:20-22](). |

**Sources:** [tauri/src/platform/filesystem.ts:1-38](), [web/src/platform/filesystem.ts:1-23](), [app/src/platform/types.ts:11-15]()

#### 2. Native Audio Abstraction (`PlatformAudio`)
The `PlatformAudio` interface handles complex audio routing and system-level capture. 

*   **`isSystemAudioSupported`**: Checks if the platform supports loopback capture. On Tauri, this invokes the Rust command `is_system_audio_supported` [tauri/src/platform/audio.ts:5-7](). On macOS, this specifically checks for OS version >= 12.3 [tauri/src-tauri/src/audio_capture/macos.rs:151-153]().
*   **`startSystemAudioCapture`**: Triggers Rust-side capture using native APIs (e.g., `SCShareableContent` on macOS) [tauri/src-tauri/src/audio_capture/macos.rs:20-117]().
*   **`playToDevices`**: Allows routing audio to multiple hardware output devices simultaneously via `invoke('play_audio_to_devices', ...)` [tauri/src/platform/audio.ts:32-37]().
*   **Web Fallback**: The `webAudio` implementation throws errors for native routing and system capture as these APIs are not available in standard browsers [web/src/platform/audio.ts:3-27]().

**Sources:** [app/src/platform/types.ts:44-51](), [tauri/src/platform/audio.ts:1-45](), [web/src/platform/audio.ts:1-28](), [tauri/src-tauri/src/audio_capture/macos.rs:20-168]()

#### 3. Update Management (`PlatformUpdater`)
The `PlatformUpdater` interface provides a reactive update state to the UI, abstracting the Tauri updater plugin.

*   **`TauriUpdater`**: Implements the `PlatformUpdater` interface, managing a local `UpdateStatus` state and notifying subscribers on changes [tauri/src/platform/updater.ts:10-20]().
*   **`checkForUpdates`**: Wraps the `@tauri-apps/plugin-updater` `check()` function. It handles "404/not found" errors gracefully by treating them as "no update available" [tauri/src/platform/updater.ts:39-81]().
*   **`downloadAndInstall`**: Manages the download lifecycle, providing `downloadProgress` and `downloadedBytes` updates to the status object [tauri/src/platform/updater.ts:83-143]().
*   **`restartAndInstall`**: Calls the installer. On macOS and Linux, it explicitly calls `relaunch()` from `@tauri-apps/plugin-process`, whereas on Windows, the NSIS installer handles the restart [tauri/src/platform/updater.ts:145-167]().

**Sources:** [app/src/platform/types.ts:17-36](), [tauri/src/platform/updater.ts:1-170]()

---

### Implementation Flow: Native File Saving

This diagram shows the sequence of operations when the frontend requests to save a file via the PAL.

```mermaid
sequenceDiagram
    participant UI as React Component
    participant PAL as tauriFilesystem
    participant Dialog as @tauri-apps/plugin-dialog
    participant FS as @tauri-apps/plugin-fs

    UI->>PAL: saveFile(filename, blob, filters)
    PAL->>Dialog: save({ defaultPath: filename, filters })
    Dialog-->>PAL: filePath (string | null)
    
    alt User Selected Path
        PAL->>FS: writeFile(resolvedPath, Uint8Array)
        FS-->>PAL: success
        PAL-->>UI: Promise<void>
    else User Cancelled
        PAL-->>UI: return
    end
```
**Sources:** [tauri/src/platform/filesystem.ts:4-24](), [app/src/platform/types.ts:12]()

---

### Implementation Flow: System Audio Capture (macOS)

The capture process bridges the TypeScript PAL to the Rust `screencapturekit` implementation.

```mermaid
sequenceDiagram
    participant PAL as tauriAudio
    participant Rust as audio_capture/macos.rs
    participant SCK as ScreenCaptureKit (macOS)

    PAL->>Rust: invoke("start_system_audio_capture")
    Rust->>SCK: SCShareableContent::get()
    Rust->>SCK: SCStream::new(&filter, &config)
    Rust->>SCK: stream.start_capture()
    
    Note over Rust: Capturing Float32 samples into AudioHandler
    
    PAL->>Rust: invoke("stop_system_audio_capture")
    Rust->>SCK: stream.stop_capture()
    Rust->>Rust: samples_to_wav(&samples)
    Rust-->>PAL: base64_wav_data
    PAL-->>PAL: atob() & new Blob()
```
**Sources:** [tauri/src/platform/audio.ts:9-26](), [tauri/src-tauri/src/audio_capture/macos.rs:20-149]()

---

# Page: React Frontend

# React Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/AppFrame/AppFrame.tsx](app/src/components/AppFrame/AppFrame.tsx)
- [app/src/components/AudioPlayer/AudioKeepAlive.tsx](app/src/components/AudioPlayer/AudioKeepAlive.tsx)
- [app/src/components/MainEditor/MainEditor.tsx](app/src/components/MainEditor/MainEditor.tsx)
- [app/src/lib/queryClient.ts](app/src/lib/queryClient.ts)
- [app/src/main.tsx](app/src/main.tsx)
- [app/src/stores/serverStore.ts](app/src/stores/serverStore.ts)
- [app/src/stores/uiStore.ts](app/src/stores/uiStore.ts)
- [web/src/platform/lifecycle.ts](web/src/platform/lifecycle.ts)

</details>



The Voicebox React frontend is a modern, single-page application built with **React**, **TypeScript**, and **Vite**. It serves as the primary user interface for both the Tauri desktop application and the web-based version. The architecture emphasizes real-time feedback, non-linear audio editing, and a modular state management system.

## Application Structure

The application is initialized in `main.tsx` [app/src/main.tsx:10-17]() and managed by `App.tsx`, which handles the server bootstrap lifecycle for the Tauri environment and defines the core view logic. Routing is handled by `TanStack Router` with a centralized route tree.

### Core Layout Components
*   **Sidebar**: Provides access to major feature tabs (Generate, Stories, Captures, Voices, Effects, Models, Settings).
*   **AppFrame**: Manages the global layout shell, including the `AudioKeepAlive` mechanism to prevent OS audio session dormancy by looping a silent WAV file [app/src/components/AppFrame/AppFrame.tsx:26-39](), [app/src/components/AudioPlayer/AudioKeepAlive.tsx:13-35]().
*   **AudioPlayer**: A persistent global component for visual waveform playback, displayed when the user is not in the multi-track story editor [app/src/components/AppFrame/AppFrame.tsx:35-35]().
*   **MainEditor**: The default view (`/`) combining `ProfileList`, `HistoryTable`, and the `FloatingGenerateBox` [app/src/components/MainEditor/MainEditor.tsx:81-125]().
*   **DictateWindow**: A specialized, transparent webview used for the floating dictation pill.

### Navigation and Code Mapping
The following diagram maps high-level UI concepts to their respective code entities and routes.

**UI to Code Mapping**
```mermaid
graph TD
    subgraph "Routing (router.tsx)"
        ROOT["RootLayout"] -- "/" --> GE["MainEditor (Generate)"]
        ROOT -- "/stories" --> ST["StoriesTab"]
        ROOT -- "/captures" --> CP["CapturesTab"]
        ROOT -- "/voices" --> VO["VoicesTab"]
        ROOT -- "/effects" --> EF["EffectsTab"]
        ROOT -- "/settings" --> SE["SettingsLayout"]
    end

    subgraph "Feature Components"
        GE --> HT["HistoryTable.tsx"]
        GE --> FGB["FloatingGenerateBox.tsx"]
        ST --> STE["StoryTrackEditor.tsx"]
        VO --> PL["ProfileList.tsx"]
    end

    subgraph "Global Shell"
        MAIN["main.tsx"] --> APP["App.tsx"]
        APP --> AFRAME["AppFrame.tsx"]
        AFRAME --> AKA["AudioKeepAlive.tsx"]
        AFRAME --> APL["AudioPlayer.tsx"]
        AFRAME --> STE2["StoryTrackEditor.tsx"]
    end
```
Sources: [app/src/main.tsx:10-17](), [app/src/components/AppFrame/AppFrame.tsx:15-39](), [app/src/components/MainEditor/MainEditor.tsx:81-125](), [app/src/components/AudioPlayer/AudioKeepAlive.tsx:37-85]()

## State Management and Data Flow

Voicebox uses **Zustand** for client-side state management and **TanStack Query** for server-state synchronization.

*   **Zustand Stores**: Manage transient UI state and persistent settings. Key stores include `useServerStore` for connection URLs and server modes [app/src/stores/serverStore.ts:64-92](), `useUIStore` for modal states and theme persistence [app/src/stores/uiStore.ts:66-109](), and stores for audio playback and effects. For details, see [State Management (Zustand Stores)](#3.1).
*   **API Client**: A centralized `apiClient` handles communication with the FastAPI backend. It is used alongside custom hooks for data fetching and mutations, with a shared `queryClient` managing cache invalidation when server URLs change [app/src/lib/queryClient.ts:10-19](), [app/src/stores/serverStore.ts:26-28](). For details, see [API Client and Type System](#3.2).

### Lifecycle and Platform Abstraction
The frontend interacts with the backend through a platform abstraction layer. In the web version, `webLifecycle` assumes the server is managed externally and defaults to a loopback address or environment variable [web/src/platform/lifecycle.ts:7-12](), [app/src/stores/serverStore.ts:30-47]().

**Startup Lifecycle**
```mermaid
graph LR
    subgraph "Frontend Bootstrap (App.tsx)"
        START["MainApp Mount"] --> CHECK["isTauri?"]
        CHECK -- "Yes" --> SIDE["platform.lifecycle.startServer"]
        CHECK -- "No" --> WEB["webLifecycle (External)"]
        SIDE --> READY["setServerReady(true)"]
        WEB --> READY
    end

    subgraph "Data Sync (serverStore.ts)"
        READY --> URL["useServerStore.setServerUrl"]
        URL --> INV["invalidateAllServerData"]
        INV --> QC["queryClient.invalidateQueries"]
    end
```
Sources: [web/src/platform/lifecycle.ts:4-39](), [app/src/stores/serverStore.ts:26-28](), [app/src/stores/serverStore.ts:68-74](), [app/src/lib/queryClient.ts:10-19]()

## Major Feature Areas

### Speech Generation and History
The generation interface is anchored by the `FloatingGenerateBox`. The `HistoryTable` provides management of previous generations, including infinite scroll and playback synchronization [app/src/components/MainEditor/MainEditor.tsx:121-124]().
For details, see [Speech Generation UI](#3.3) and [Generation History and Audio Player](#3.5).

### Voice Profiles and Samples
Users manage voice identities through the Voices tab and `ProfileList`. This includes importing profiles via `.voicebox.zip` files [app/src/components/MainEditor/MainEditor.tsx:39-53]() and managing draft state for new profiles [app/src/stores/uiStore.ts:18-29]().
For details, see [Voice Profiles UI](#3.4).

### Stories (Multi-Track Editor)
The Stories tab provides a non-linear editor. The `AppFrame` dynamically switches from the standard `AudioPlayer` to the `StoryTrackEditor` when a story is active [app/src/components/AppFrame/AppFrame.tsx:32-36]().
For details, see [Stories Editor (Multi-Track Timeline)](#3.6).

### Audio Effects
The effects system allows users to build post-processing chains. The UI is accessible via the `/effects` route.
For details, see [Effects Chain UI](#3.7).

### Captures and Dictation
The captures subsystem handles system-wide audio capture and transcription. It includes a dedicated `CapturesTab` and a specialized `DictateWindow` webview.
For details, see [Captures and Dictation](#3.9).

### Server Settings and Auto-Updater
The settings interface provides controls for GPU acceleration, model management, and server connectivity [app/src/stores/serverStore.ts:5-20](). It also manages the application theme (light/dark/system) [app/src/stores/uiStore.ts:92-97]().
For details, see [Server Settings and Auto-Updater](#3.8).

## Technical Child Pages
- [State Management (Zustand Stores)](#3.1)
- [API Client and Type System](#3.2)
- [Speech Generation UI](#3.3)
- [Voice Profiles UI](#3.4)
- [Generation History and Audio Player](#3.5)
- [Stories Editor (Multi-Track Timeline)](#3.6)
- [Effects Chain UI](#3.7)
- [Server Settings and Auto-Updater](#3.8)
- [Captures and Dictation](#3.9)

Sources: [app/src/main.tsx:1-17](), [app/src/components/AppFrame/AppFrame.tsx:1-39](), [app/src/components/MainEditor/MainEditor.tsx:1-158](), [app/src/stores/serverStore.ts:1-92](), [app/src/stores/uiStore.ts:1-109](), [web/src/platform/lifecycle.ts:1-41]()

---

# Page: State Management (Zustand Stores)

# State Management (Zustand Stores)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/ui/select.tsx](app/src/components/ui/select.tsx)
- [app/src/lib/hooks/useGenerationProgress.ts](app/src/lib/hooks/useGenerationProgress.ts)
- [app/src/lib/hooks/useRestoreActiveTasks.tsx](app/src/lib/hooks/useRestoreActiveTasks.tsx)
- [app/src/lib/queryClient.ts](app/src/lib/queryClient.ts)
- [app/src/main.tsx](app/src/main.tsx)
- [app/src/stores/audioChannelStore.ts](app/src/stores/audioChannelStore.ts)
- [app/src/stores/generationStore.ts](app/src/stores/generationStore.ts)
- [app/src/stores/playerStore.ts](app/src/stores/playerStore.ts)
- [app/src/stores/serverStore.ts](app/src/stores/serverStore.ts)
- [app/src/stores/uiStore.ts](app/src/stores/uiStore.ts)
- [web/src/platform/lifecycle.ts](web/src/platform/lifecycle.ts)

</details>



Voicebox utilizes **Zustand** for lightweight, decentralized state management. Each store is responsible for a specific domain—such as server connectivity, audio playback, or the multi-track story editor—and provides actions to manipulate that state. Several stores utilize the `persist` middleware to maintain user preferences and session state in `localStorage`.

## Overview of Stores

The following diagram illustrates how the various stores interact with the React components and the backend API.

### Store Interaction Architecture
```mermaid
graph TD
    subgraph "React Components"
        A["GenerationForm"]
        B["StoryTrackEditor"]
        C["ConnectionForm"]
        D["AudioPlayer"]
        E["EffectsDetail"]
    end

    subgraph "Zustand Stores"
        GS["useGenerationStore"]
        SS["useServerStore"]
        STS["useStoryStore"]
        PS["usePlayerStore"]
        ES["useEffectsStore"]
        ACS["useAudioChannelStore"]
    end

    subgraph "Backend API"
        API["FastAPI Server"]
    end

    C -->|setServerUrl| SS
    SS -->|invalidateAllServerData| API
    A -->|addPendingGeneration| GS
    GS -->|SSE Progress| API
    B -->|setSelectedClipId| STS
    D -->|setAudioWithAutoPlay| PS
    E -->|setWorkingChain| ES
    ACS -->|setChannels| API
    STS -->|playbackItems| PS
```
**Sources:** [app/src/stores/generationStore.ts:18-58](), [app/src/lib/hooks/useGenerationProgress.ts:26-33](), [app/src/stores/uiStore.ts:66-109](), [app/src/stores/audioChannelStore.ts:20-42]()

---

## 1. serverStore (`useServerStore`)

The `serverStore` is the source of truth for the backend connection. It determines where the frontend sends requests and manages the lifecycle preferences for the Python sidecar.

### Key Responsibilities:
- **Server Discovery:** Calculates the default URL via `getDefaultServerUrl()`, prioritizing the window location in web builds or `127.0.0.1:17493` as a fallback [app/src/stores/serverStore.ts:30-47]().
- **Cache Invalidation:** When `setServerUrl` is called, it triggers `invalidateAllServerData()`, which calls `queryClient.invalidateQueries()` to ensure stale data from a previous server is cleared [app/src/stores/serverStore.ts:22-28](), [app/src/stores/serverStore.ts:68-74]().
- **Lifecycle Settings:** Persists user preferences like `keepServerRunningOnClose` and `customModelsDir` [app/src/stores/serverStore.ts:82-86]().
- **Connectivity State:** Tracks `isConnected` to allow the UI to react to server availability [app/src/stores/serverStore.ts:76-77]().

**Sources:** [app/src/stores/serverStore.ts:1-92](), [app/src/lib/queryClient.ts:10-19]()

---

## 2. generationStore (`useGenerationStore`)

The `generationStore` tracks the lifecycle of asynchronous TTS requests and background tasks.

### Key Responsibilities:
- **Pending Tasks:** Maintains a `Set` of `pendingGenerationIds` [app/src/stores/generationStore.ts:5-5](). This is used by the `useGenerationProgress` hook to manage SSE connections [app/src/lib/hooks/useGenerationProgress.ts:29-30](), [app/src/lib/hooks/useGenerationProgress.ts:68-73]().
- **Task Restoration:** The `useRestoreActiveTasks` hook polls the backend via `apiClient.getActiveTasks()` and populates this store with tasks that were already running, such as after a page refresh [app/src/lib/hooks/useRestoreActiveTasks.tsx:24-33]().
- **Story Queuing:** Manages `pendingStoryAdds`, a `Map<string, string>` associating `generationId` with a `storyId` [app/src/stores/generationStore.ts:9-9](). When a generation completes, the `useGenerationProgress` hook uses `removePendingStoryAdd` to retrieve the ID and automatically call `apiClient.addStoryItem` [app/src/lib/hooks/useGenerationProgress.ts:88-108]().
- **Active Selection:** Tracks `activeGenerationId` to highlight the current task in the UI [app/src/stores/generationStore.ts:15-15]().

**Sources:** [app/src/stores/generationStore.ts:1-58](), [app/src/lib/hooks/useGenerationProgress.ts:26-164](), [app/src/lib/hooks/useRestoreActiveTasks.tsx:16-40]()

---

## 3. uiStore (`useUIStore`)

The `uiStore` handles global UI state, modal visibility, and form drafts. It persists theme and selected profile preferences [app/src/stores/uiStore.ts:98-108]().

### Key Responsibilities:
- **Modal Orchestration:** Controls `profileDialogOpen`, `generationDialogOpen`, and the `editingProfileId` [app/src/stores/uiStore.ts:37-43]().
- **Form Persistence:** Stores `profileFormDraft`, which allows the "Create Voice" modal to persist user input (including base64 encoded audio samples in `sampleFileData`) even if the modal is closed or the app reloads [app/src/stores/uiStore.ts:18-29](), [app/src/stores/uiStore.ts:58-59]().
- **Theme Management:** Manages the `Theme` ('light' | 'dark' | 'system') and applies the corresponding CSS classes to the `document.documentElement` [app/src/stores/uiStore.ts:4-15](), [app/src/stores/uiStore.ts:93-96]().
- **Engine Selection:** Syncs `selectedEngine` (defaulting to 'qwen') across the generation interface [app/src/stores/uiStore.ts:50-51](), [app/src/stores/uiStore.ts:83-84]().

**Sources:** [app/src/stores/uiStore.ts:31-64](), [app/src/stores/uiStore.ts:66-109]()

---

## 4. playerStore (`usePlayerStore`)

The `playerStore` controls the global audio player and coordinates playback across the application.

### Key Responsibilities:
- **Global Playback:** Manages the current `audioUrl`, `audioId`, and `isPlaying` state [app/src/stores/playerStore.ts:4-8]().
- **Auto-Play Orchestration:** The `setAudioWithAutoPlay` action is consumed by the AudioPlayer component to trigger playback immediately after a generation completes [app/src/lib/hooks/useGenerationProgress.ts:122-125](), [app/src/stores/playerStore.ts:56-66]().
- **Source Filtering:** `useGenerationProgress` checks `AGENT_SOURCES` (mcp, rest) to avoid double-playback if the generation was initiated by an external agent rather than the UI [app/src/lib/hooks/useGenerationProgress.ts:17-19](), [app/src/lib/hooks/useGenerationProgress.ts:121-125]().
- **State Reset:** Provides a `reset()` function to clear all playback metadata and flags [app/src/stores/playerStore.ts:76-89]().

**Sources:** [app/src/lib/hooks/useGenerationProgress.ts:32-33](), [app/src/stores/playerStore.ts:1-90]()

---

## 5. audioChannelStore (`useAudioChannelStore`)

The `audioChannelStore` manages the user's defined output channels, which map logical names to physical hardware device IDs.

### Key Responsibilities:
- **Persistence:** Uses `persist` middleware to store channel configurations locally under the name `voicebox-audio-channels` [app/src/stores/audioChannelStore.ts:38-41]().
- **Channel CRUD:** Provides actions for adding, updating, and removing `AudioChannel` objects [app/src/stores/audioChannelStore.ts:15-17]().
- **Device Mapping:** Each `AudioChannel` contains a `device_ids` array, allowing one logical channel to route to multiple physical outputs [app/src/stores/audioChannelStore.ts:8-8]().

**Sources:** [app/src/stores/audioChannelStore.ts:1-43]()

---

## 6. Specialized Stores

| Store | Responsibility | Key File |
| :--- | :--- | :--- |
| **storyStore** | Manages multi-track timeline state, clip selection, and Web Audio sync anchors. | `app/src/stores/storyStore.ts` |
| **effectsStore** | Stores the `workingChain` of audio effects currently being edited in the Effects tab. | `app/src/stores/effectsStore.ts` |
| **logStore** | Buffers `ServerLogEntry` objects received via Tauri/Web lifecycle for the log viewer. | `app/src/stores/logStore.ts` |

---

## Interaction: The Generation Lifecycle

The following diagram maps the flow of state across stores during a TTS generation, highlighting the handoff between the generation store and the player store.

```mermaid
sequenceDiagram
    participant UI as GenerationForm
    participant GS as useGenerationStore
    participant API as ApiClient
    participant Hook as useGenerationProgress
    participant PS as usePlayerStore

    UI->>API: postGeneration(...)
    API-->>UI: { id: "gen_123" }
    UI->>GS: addPendingGeneration("gen_123")
    Hook->>Hook: Detects "gen_123" in pendingIds
    Hook->>API: EventSource(/generations/gen_123/status)
    Note over API, Hook: SSE Stream
    API-->>Hook: data: { status: "completed" }
    Hook->>GS: removePendingGeneration("gen_123")
    Note over Hook, PS: If autoplay is enabled and not agent-initiated
    Hook->>PS: setAudioWithAutoPlay(url, "gen_123")
```

**Sources:** [app/src/lib/hooks/useGenerationProgress.ts:68-79](), [app/src/lib/hooks/useGenerationProgress.ts:122-125](), [app/src/stores/generationStore.ts:24-29](), [app/src/stores/playerStore.ts:56-66]()

---

# Page: API Client and Type System

# API Client and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/ServerSettings/ModelManagement.tsx](app/src/components/ServerSettings/ModelManagement.tsx)
- [app/src/lib/api/client.ts](app/src/lib/api/client.ts)
- [app/src/lib/api/models/ModelStatus.ts](app/src/lib/api/models/ModelStatus.ts)
- [app/src/lib/api/types.ts](app/src/lib/api/types.ts)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [scripts/generate-api.sh](scripts/generate-api.sh)

</details>



The Voicebox communication layer bridges the TypeScript React frontend and the FastAPI Python backend. It utilizes a combination of hand-written logic for flexibility and generated types for strict schema synchronization.

## Architecture Overview

The system is built on three primary pillars:
1.  **Pydantic Models**: Defined in the backend to enforce request/response validation and serve as the source of truth for the OpenAPI schema [backend/models.py:15-128]().
2.  **Generated Types**: A TypeScript representation of the backend models, synchronized via a generation script [scripts/generate-api.sh:63-72]() [app/src/lib/api/types.ts:1-4]().
3.  **ApiClient**: A central class in the frontend that encapsulates all HTTP communication, error handling, and URL management [app/src/lib/api/client.ts:73-97]().

### Data Flow Diagram: Frontend to Backend

This diagram illustrates how a user action (e.g., generating speech) flows through the type-safe client to the FastAPI server.

Title: API Request Lifecycle
```mermaid
graph TD
    subgraph "Frontend (Code Entity Space)"
        A["useGenerationForm (Hook)"] --> B["ApiClient.generateSpeech()"]
        B --> C["ApiClient.request<T>()"]
        C --> D["fetch()"]
    end

    subgraph "Type System"
        E["GenerationRequest (TS Interface)"] -.-> B
        F["GenerationResponse (TS Interface)"] -.-> B
    end

    subgraph "Backend (Code Entity Space)"
        D --> G["FastAPI Router (/generate)"]
        G --> H["GenerationRequest (Pydantic Model)"]
        H --> I["run_generation (Service)"]
        I --> J["GenerationResponse (Pydantic Model)"]
    end

    J --> D
```
Sources: [app/src/lib/api/client.ts:256-268](), [app/src/lib/api/types.ts:68-89](), [backend/models.py:79-103](), [backend/models.py:105-128]()

## The ApiClient Class

The `ApiClient` is a singleton-style class located in `app/src/lib/api/client.ts`. It provides a high-level, method-based interface for every REST endpoint.

### Key Implementation Details
-   **Base URL Management**: Dynamically retrieves the server URL from the `useServerStore` to handle local vs. remote backend instances [app/src/lib/api/client.ts:74-77]().
-   **Error Formatting**: Includes a robust `formatErrorDetail` utility that parses FastAPI's structured validation errors (from Pydantic) into human-readable strings [app/src/lib/api/client.ts:58-71]().
-   **Request Wrapper**: A private `request<T>` method handles JSON serialization, headers, and response status checking [app/src/lib/api/client.ts:79-97]().

### Core Method Groups

| Category | Key Methods | Implementation |
| :--- | :--- | :--- |
| **Profiles** | `createProfile`, `listProfiles`, `importProfile`, `composeWithPersonality` | [app/src/lib/api/client.ts:105-135](), [app/src/lib/api/client.ts:207-225](), [app/src/lib/api/client.ts:142-146]() |
| **Generation** | `generateSpeech`, `retryGeneration`, `cancelGeneration` | [app/src/lib/api/client.ts:256-280]() |
| **History** | `listHistory`, `deleteGeneration`, `exportGeneration` | [app/src/lib/api/client.ts:283-310]() |
| **System** | `getHealth`, `getModelStatus`, `downloadModel`, `getModelsCacheDir` | [app/src/lib/api/client.ts:100-102](), [app/src/lib/api/client.ts:375-390](), [app/src/lib/api/client.ts:392-394]() |
| **Captures/Dictation** | `listCaptures`, `refineCapture`, `retranscribeCapture`, `getCaptureReadiness` | [app/src/lib/api/client.ts:407-444](), [app/src/lib/api/client.ts:468-470]() |
| **MCP** | `listMCPBindings`, `upsertMCPBinding` | [app/src/lib/api/client.ts:490-502]() |

Sources: [app/src/lib/api/client.ts:73-502]()

## Type Synchronization

The project uses `openapi-typescript-codegen` to ensure frontend interfaces match backend Pydantic models.

### Generation Workflow
The `scripts/generate-api.sh` script automates the process:
1.  Starts the Python backend temporarily if not running [scripts/generate-api.sh:28-30]().
2.  Downloads the schema from `http://localhost:17493/openapi.json` [scripts/generate-api.sh:55]().
3.  Runs the generator to produce the files in `app/src/lib/api` [scripts/generate-api.sh:66-72]().

### Entity Mapping (Code Entity Space)

| Backend Pydantic Model | Frontend TypeScript Interface | File Path |
| :--- | :--- | :--- |
| `VoiceProfileCreate` | `VoiceProfileCreate` | [backend/models.py:15](), [app/src/lib/api/types.ts:6]() |
| `GenerationRequest` | `GenerationRequest` | [backend/models.py:79](), [app/src/lib/api/types.ts:68]() |
| `CaptureResponse` | `CaptureResponse` | [backend/models.py:193](), [app/src/lib/api/types.ts:162]() |
| `CaptureReadinessResponse` | `CaptureReadinessResponse` | [backend/models.py:239](), [app/src/lib/api/types.ts:239]() |
| `HealthResponse` | `HealthResponse` | [backend/models.py:246](), [app/src/lib/api/types.ts:263]() |

Sources: [backend/models.py:1-300](), [app/src/lib/api/types.ts:1-300]()

## Real-time Updates and Task Monitoring

Voicebox uses two patterns for monitoring long-running operations like model downloads or speech generation.

### 1. Polling with React Query
For general status updates, the frontend uses `useQuery` with `refetchInterval`. For example, `ModelManagement.tsx` polls the `activeTasks` and `modelStatus` endpoints to update the UI state [app/src/components/ServerSettings/ModelManagement.tsx:154-161](), [app/src/components/ServerSettings/ModelManagement.tsx:169-175]().

### 2. Task Progress Tracking
The `ActiveTasksResponse` interface provides structured data for both downloads and generations. This allows the UI to display progress bars for HuggingFace model downloads or generation queue status [app/src/lib/api/types.ts:291-312]().

Title: Task Progress Flow
```mermaid
graph LR
    subgraph "Backend State"
        A["Task Queue"] --> B["ActiveDownloadTask"]
        A --> C["ActiveGenerationTask"]
    end

    subgraph "API Surface"
        B --> D["/tasks/active"]
        C --> D
    end

    subgraph "Frontend UI"
        D --> E["useQuery('activeTasks')"]
        E --> F["ModelManagement Progress Bar"]
        E --> G["FloatingGenerateBox Status"]
    end
```
Sources: [app/src/lib/api/types.ts:291-312](), [app/src/components/ServerSettings/ModelManagement.tsx:169-175]()

## Platform Abstraction in API
While `ApiClient` handles the networking, it often works in tandem with the `PlatformContext` for file operations. For instance, `ModelManagement` uses `usePlatform` to handle directory selection and file path resolution for custom model storage [app/src/components/ServerSettings/ModelManagement.tsx:132-134](). The `ApiClient` also provides endpoints for managing these local paths, such as `getModelsCacheDir` [app/src/lib/api/client.ts:392-394]().

Sources: [app/src/components/ServerSettings/ModelManagement.tsx:128-150](), [app/src/lib/api/client.ts:392-394]()

---

# Page: Speech Generation UI

# Speech Generation UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/Generation/EngineModelSelector.tsx](app/src/components/Generation/EngineModelSelector.tsx)
- [app/src/components/Generation/FloatingGenerateBox.tsx](app/src/components/Generation/FloatingGenerateBox.tsx)
- [app/src/components/Generation/ParalinguisticInput.tsx](app/src/components/Generation/ParalinguisticInput.tsx)
- [app/src/lib/constants/languages.ts](app/src/lib/constants/languages.ts)
- [app/src/lib/hooks/useGenerationForm.ts](app/src/lib/hooks/useGenerationForm.ts)
- [backend/database/migrations.py](backend/database/migrations.py)
- [backend/database/seed.py](backend/database/seed.py)
- [backend/routes/profiles.py](backend/routes/profiles.py)
- [backend/services/profiles.py](backend/services/profiles.py)

</details>



The Speech Generation UI provides the primary interface for users to compose text-to-speech (TTS) requests, select voice profiles, configure engine parameters, and manage the generation lifecycle. It is built using a combination of specialized React components and a central logic hook that coordinates with the backend API and local state stores.

## Core Architecture

The generation interface is centered around the `useGenerationForm` hook, which abstracts validation, model status checking, and API submission logic. This hook is utilized by two primary UI entries: the main dashboard and the `FloatingGenerateBox` (a persistent, expandable overlay).

### Data Flow Diagram: Composition to Submission

The following diagram illustrates how user input travels from the UI components through the validation layer and into the asynchronous generation pipeline.

"Composition to Submission Data Flow"
```mermaid
graph TD
    subgraph "UI_Layer [React Components]"
        FGB["FloatingGenerateBox.tsx"]
        EMS["EngineModelSelector.tsx"]
        PI["ParalinguisticInput.tsx"]
    end

    subgraph "Logic_Layer [useGenerationForm.ts]"
        VAL["Zod Validation (generationSchema)"]
        MSC["Model Status Check (apiClient.getModelStatus)"]
        SUB["Submit (generation.mutateAsync)"]
    end

    subgraph "State_and_API"
        GS["generationStore (addPendingGeneration)"]
        API["FastAPI (/generations)"]
        SSE["useGenerationProgress (SSE Listener)"]
    end

    FGB --> EMS
    FGB --> PI
    FGB --> VAL
    VAL --> MSC
    MSC --> SUB
    SUB --> API
    SUB --> GS
    API -- "Status Updates" --> SSE
    SSE -- "On Success" --> GS
```
Sources: [app/src/lib/hooks/useGenerationForm.ts:15-181](), [app/src/components/Generation/FloatingGenerateBox.tsx:81-99](), [app/src/components/Generation/EngineModelSelector.tsx:116-151](), [app/src/components/Generation/ParalinguisticInput.tsx:125-141]()

## Key Components

### FloatingGenerateBox
A persistent UI element that allows users to generate speech regardless of their current route. It handles complex synchronization between the selected voice profile and the appropriate TTS engine.

*   **Engine Syncing**: When a profile is selected, the component automatically updates the form's engine and language to match the profile's `default_engine` or `preset_engine` [app/src/components/Generation/FloatingGenerateBox.tsx:155-170]().
*   **Effect Integration**: It matches the profile's `effects_chain` against known `effectPresets` to pre-fill the UI dropdown [app/src/components/Generation/FloatingGenerateBox.tsx:172-188]().
*   **Story Integration**: If the user is on the `/stories` route, the box defers adding the resulting audio to the story timeline until the generation is complete via `addPendingStoryAdd` [app/src/components/Generation/FloatingGenerateBox.tsx:85-87]().
*   **Personality Composition**: Includes a "Magic Wand" button that calls `apiClient.composeWithPersonality(selectedProfileId)` to automatically generate text based on the voice's defined personality [app/src/components/Generation/FloatingGenerateBox.tsx:58-70]().

Sources: [app/src/components/Generation/FloatingGenerateBox.tsx:35-188]()

### EngineModelSelector
A specialized selector that manages the relationship between engines (e.g., Qwen, TADA, Kokoro) and their specific model sizes (e.g., 1.7B, 0.6B).

*   **Compatibility Logic**: It filters available options based on the selected profile's `voice_type`. "Cloned" profiles (using reference audio) are only compatible with engines in the `CLONING_ENGINES` set [app/src/components/Generation/EngineModelSelector.tsx:46-51](), [app/src/components/Generation/EngineModelSelector.tsx:162-170]().
*   **State Mapping**: It maps combined select values like `qwen:1.7B` into separate `engine` and `modelSize` fields in the `react-hook-form` state via the `applyEngineSelection` helper [app/src/components/Generation/EngineModelSelector.tsx:60-108]().
*   **Language Enforcement**: Some engines like `luxtts` and `chatterbox_turbo` are English-only and force the language selection to `en` upon being selected [app/src/components/Generation/EngineModelSelector.tsx:43](), [app/src/components/Generation/EngineModelSelector.tsx:97-98]().

Sources: [app/src/components/Generation/EngineModelSelector.tsx:19-108](), [app/src/components/Generation/EngineModelSelector.tsx:162-170]()

### ParalinguisticInput
A `contentEditable` rich-text input used specifically for the `chatterbox_turbo` engine. It allows users to insert non-verbal cues (tags) as visual badges.

*   **Trigger**: Typing `/` opens an autocomplete menu defined by `PARALINGUISTIC_TAGS` (e.g., `[laugh]`, `[cough]`, `[gasp]`) [app/src/components/Generation/ParalinguisticInput.tsx:16-26](), [app/src/components/Generation/ParalinguisticInput.tsx:131-137]().
*   **Serialization**: It converts badge elements back into plain-text tags before sending the data to the API using `htmlToText` [app/src/components/Generation/ParalinguisticInput.tsx:53-73]().
*   **Pasting**: When text is pasted, it automatically converts standard tag patterns (e.g. `[laugh]`) into badge HTML using `textToHTML` [app/src/components/Generation/ParalinguisticInput.tsx:45-51]().

Sources: [app/src/components/Generation/ParalinguisticInput.tsx:16-73](), [app/src/components/Generation/ParalinguisticInput.tsx:125-170]()

## Generation Logic (`useGenerationForm`)

The `useGenerationForm` hook manages the lifecycle of a TTS request.

| Functionality | Implementation Details |
| :--- | :--- |
| **Validation** | Uses `zodResolver` with `generationSchema` to enforce character limits (50k for text, 500 for instruct) [app/src/lib/hooks/useGenerationForm.ts:15-32](). |
| **Model Pre-flight** | Calls `apiClient.getModelStatus()` to check if the required weights are downloaded; triggers `useModelDownloadToast` if missing [app/src/lib/hooks/useGenerationForm.ts:127-138](). |
| **Submission** | Orchestrates the call to `generation.mutateAsync` (via `useGeneration` hook) with parameters like `max_chunk_chars` and `crossfade_ms` [app/src/lib/hooks/useGenerationForm.ts:147-160](). |
| **Async Tracking** | Adds the resulting ID to `generationStore.addPendingGeneration` to initiate SSE monitoring [app/src/lib/hooks/useGenerationForm.ts:163](). |

Sources: [app/src/lib/hooks/useGenerationForm.ts:43-186]()

## Real-time Updates and Autoplay

Once a request is submitted, the system monitors progress via Server-Sent Events (SSE).

"Generation Lifecycle and SSE Flow"
```mermaid
sequenceDiagram
    participant UI as FloatingGenerateBox.tsx
    participant Hook as useGenerationForm.ts
    participant Store as generationStore.ts
    participant API as FastAPI Backend

    UI->>Hook: handleSubmit(data)
    Hook->>API: POST /generations
    API-->>Hook: { id: "gen_123", status: "generating" }
    Hook->>Store: addPendingGeneration("gen_123")
    
    Note over Store, API: SSE connection monitors status...
    
    API-->>Store: event: message { status: "completed" }
    Store->>Store: removePendingGeneration("gen_123")
    
    alt autoplayOnGenerate is true
        Store->>UI: Trigger Audio Playback
    end
```
Sources: [app/src/lib/hooks/useGenerationForm.ts:147-163](), [app/src/components/Generation/FloatingGenerateBox.tsx:81-88]()

## Profile and Engine Compatibility

The UI strictly enforces engine selection based on the `VoiceProfile` configuration and supported languages.

*   **Cloned Profiles**: Support reference-based cloning via engines like `qwen`, `luxtts`, `chatterbox`, `chatterbox_turbo`, and `tada` [backend/services/profiles.py:27]().
*   **Preset Profiles**: Locked to a specific `preset_engine` (e.g., `kokoro` or `qwen_custom_voice`) and `preset_voice_id` [backend/services/profiles.py:87-96]().
*   **Designed Profiles**: Require a `design_prompt` and do not support preset metadata [backend/services/profiles.py:98-103]().
*   **Language Constraints**: The `ENGINE_LANGUAGES` constant maps which engines support which `LanguageCode`. For example, `luxtts` and `chatterbox_turbo` are English-only [app/src/lib/constants/languages.ts:41-73]().

Sources: [backend/services/profiles.py:79-137](), [app/src/components/Generation/EngineModelSelector.tsx:43-51](), [app/src/lib/constants/languages.ts:41-73]()

---

# Page: Voice Profiles UI

# Voice Profiles UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [SECURITY.md](SECURITY.md)
- [app/src/components/AudioTab/AudioTab.tsx](app/src/components/AudioTab/AudioTab.tsx)
- [app/src/components/VoiceProfiles/AudioSampleRecording.tsx](app/src/components/VoiceProfiles/AudioSampleRecording.tsx)
- [app/src/components/VoiceProfiles/AudioSampleSystem.tsx](app/src/components/VoiceProfiles/AudioSampleSystem.tsx)
- [app/src/components/VoiceProfiles/AudioSampleUpload.tsx](app/src/components/VoiceProfiles/AudioSampleUpload.tsx)
- [app/src/components/VoiceProfiles/ProfileCard.tsx](app/src/components/VoiceProfiles/ProfileCard.tsx)
- [app/src/components/VoiceProfiles/ProfileForm.tsx](app/src/components/VoiceProfiles/ProfileForm.tsx)
- [app/src/components/VoiceProfiles/ProfileList.tsx](app/src/components/VoiceProfiles/ProfileList.tsx)
- [app/src/components/VoiceProfiles/SampleList.tsx](app/src/components/VoiceProfiles/SampleList.tsx)
- [app/src/components/VoiceProfiles/SampleUpload.tsx](app/src/components/VoiceProfiles/SampleUpload.tsx)
- [app/src/components/VoicesTab/VoicesTab.tsx](app/src/components/VoicesTab/VoicesTab.tsx)
- [app/src/hooks/useAutoUpdater.ts](app/src/hooks/useAutoUpdater.ts)
- [app/src/hooks/useAutoUpdater.tsx](app/src/hooks/useAutoUpdater.tsx)
- [tauri/src-tauri/Info.plist](tauri/src-tauri/Info.plist)
- [web/src/platform/updater.ts](web/src/platform/updater.ts)

</details>



The Voice Profiles UI provides the interface for managing synthetic voice identities. It allows users to create cloned voices from audio samples, select from built-in preset voices, manage multiple audio samples per profile, and configure default audio effects for specific voices.

## Architecture Overview

The voice profile system is built around a centralized management hub in the **Voices** tab. The UI is divided into two primary views:
1.  **Grid/Table View**: A list of all available profiles with filtering and searching capabilities [app/src/components/VoicesTab/VoicesTab.tsx:108-168]().
2.  **Voice Inspector**: A side panel for detailed management of a specific voice, including sample management and channel assignments [app/src/components/VoicesTab/VoicesTab.tsx:171-175]().

### Data Flow: Profile Creation & Management

The creation of a voice profile involves a multi-step process where audio is either uploaded, recorded, or captured from the system.

Title: "Voice Profile Data Flow"
```mermaid
graph TD
    subgraph "Frontend (React)"
        [ProfileForm] -- "Submit" --> [useCreateProfile]
        [AudioSampleRecording] -- "WAV Blob" --> [ProfileForm]
        [AudioSampleSystem] -- "WAV Blob" --> [ProfileForm]
        [AudioSampleUpload] -- "File" --> [ProfileForm]
    end

    subgraph "API Client"
        [useCreateProfile] -- "POST /profiles" --> [apiClient.createProfile]
    end

    subgraph "Backend (Python)"
        [apiClient.createProfile] -- "Multipart Form" --> [profiles_route]
        [profiles_route] -- "Save DB & Audio" --> [ProfileService]
        [ProfileService] -- "SQLAlchemy" --> [VoiceProfile_Table]
    end
```
Sources: [app/src/components/VoiceProfiles/ProfileForm.tsx:132-150](), [app/src/components/VoiceProfiles/AudioSampleRecording.tsx:78-90]()

## Core Components

### ProfileList and ProfileCard
The `ProfileList` component [app/src/components/VoiceProfiles/ProfileList.tsx:14-114]() renders the collection of voices. It automatically sorts profiles so that those supported by the currently selected engine (e.g., Kokoro, Qwen CustomVoice) appear first [app/src/components/VoiceProfiles/ProfileList.tsx:61-69]().

Each `ProfileCard` [app/src/components/VoiceProfiles/ProfileCard.tsx:32-182]() provides:
*   **Selection**: Clicking a card sets the `selectedProfileId` in the `uiStore` [app/src/components/VoiceProfiles/ProfileCard.tsx:45-52]().
*   **Visual Indicators**: Badges for language and voice type (`preset`, `designed`, or cloned) [app/src/components/VoiceProfiles/ProfileCard.tsx:113-132]().
*   **Quick Actions**: Export (ZIP), Edit, and Delete buttons [app/src/components/VoiceProfiles/ProfileCard.tsx:133-154]().

### ProfileForm
`ProfileForm` [app/src/components/VoiceProfiles/ProfileForm.tsx:132-176]() is a complex modal used for both creating and editing profiles. It uses `react-hook-form` with a Zod schema to validate inputs like name, language, and audio duration [app/src/components/VoiceProfiles/ProfileForm.tsx:75-97]().

Key features include:
*   **Voice Source Selection**: Toggle between "Clone" (user-provided audio) and "Built-in" (engine presets) [app/src/components/VoiceProfiles/ProfileForm.tsx:150]().
*   **Engine Filtering**: Restricts options based on compatibility; for example, `kokoro` and `qwen_custom_voice` are marked as `PRESET_ONLY_ENGINES` [app/src/components/VoiceProfiles/ProfileForm.tsx:64]().
*   **Effects Integration**: Allows attaching a default `EffectConfig` chain directly to the profile via `EffectsChainEditor` [app/src/components/VoiceProfiles/ProfileForm.tsx:161-162]().

Sources: [app/src/components/VoiceProfiles/ProfileForm.tsx:1-176](), [app/src/components/VoiceProfiles/ProfileList.tsx:14-114](), [app/src/components/VoiceProfiles/ProfileCard.tsx:32-182]()

## Audio Sample Acquisition

Voice cloning requires high-quality audio samples. The UI provides three distinct methods for acquiring these samples, managed via specialized components.

| Method | Component | Hook Source |
| :--- | :--- | :--- |
| **Microphone** | `AudioSampleRecording` | `useAudioRecording` [app/src/components/VoiceProfiles/SampleUpload.tsx:69-93]() |
| **System Audio** | `AudioSampleSystem` | `useSystemAudioCapture` [app/src/components/VoiceProfiles/SampleUpload.tsx:95-120]() |
| **File Upload** | `AudioSampleUpload` | Standard browser `File` API [app/src/components/VoiceProfiles/AudioSampleUpload.tsx]() |

### Recording Implementation
The `useAudioRecording` hook manages the `MediaRecorder` lifecycle. The `AudioSampleRecording` component provides visual feedback including a waveform visualizer using `react-sound-visualizer` [app/src/components/VoiceProfiles/AudioSampleRecording.tsx:9-23](). To ensure compatibility, recorded durations are tracked manually to bypass metadata reading issues on certain platforms [app/src/components/VoiceProfiles/SampleUpload.tsx:84-86]().

Native OS permissions for these features are defined in the Tauri configuration [tauri/src-tauri/Info.plist:9-12]().

### Transcription
Users can automatically generate the required "Reference Text" for a sample using the `useTranscription` hook [app/src/components/VoiceProfiles/SampleUpload.tsx:144-167](). This calls the backend transcription service to process the audio file based on the profile's language [app/src/components/VoiceProfiles/SampleUpload.tsx:156-157]().

Sources: [app/src/components/VoiceProfiles/AudioSampleRecording.tsx:39-173](), [app/src/components/VoiceProfiles/SampleUpload.tsx:144-167](), [app/src/components/VoiceProfiles/SampleUpload.tsx:69-120](), [tauri/src-tauri/Info.plist:9-12]()

## Sample Management

Once a profile is created, users can manage its samples via the `SampleList` [app/src/components/VoiceProfiles/SampleList.tsx:152-219]().

*   **Mini Player**: A lightweight `MiniSamplePlayer` [app/src/components/VoiceProfiles/SampleList.tsx:27-146]() allows previewing samples using a dedicated `Audio` object [app/src/components/VoiceProfiles/SampleList.tsx:36-37]() without interrupting the main application audio player.
*   **CRUD Operations**: Samples can be added via `SampleUpload`, deleted via `useDeleteSample`, or their reference text can be edited via `useUpdateSample` [app/src/components/VoiceProfiles/SampleList.tsx:155-156]().
*   **Validation**: The system enforces a maximum duration (30 seconds) for samples to ensure engine performance [app/src/components/VoiceProfiles/ProfileForm.tsx:63]().

Sources: [app/src/components/VoiceProfiles/SampleList.tsx:27-219](), [app/src/components/VoiceProfiles/ProfileForm.tsx:63]()

## Technical Entity Mapping

Title: "Profile UI to Code Entity Mapping"
```mermaid
classDiagram
    class VoicesTab {
        +useProfiles()
        +setSelectedVoiceId()
    }
    class VoiceInspector {
        +profileId: string
        +SampleList
        +MultiSelect (Channels)
    }
    class ProfileForm {
        +useForm(ProfileFormValues)
        +useCreateProfile()
        +useUpdateProfile()
    }
    class useAudioRecording {
        +startRecording()
        +stopRecording()
        +onRecordingComplete(blob)
    }
    class apiClient {
        +createProfile(data)
        +addProfileSample(id, file)
        +setProfileChannels(id, channelIds)
    }

    VoicesTab *-- VoiceInspector
    VoicesTab *-- ProfileForm
    VoiceInspector *-- SampleList
    ProfileForm ..> useAudioRecording : uses
    ProfileForm ..> apiClient : calls
    SampleList ..> apiClient : calls
```
Sources: [app/src/components/VoicesTab/VoicesTab.tsx:28-180](), [app/src/components/VoiceProfiles/ProfileForm.tsx:132-176]()

## Audio Channel Integration

Voice profiles can be mapped to specific hardware output channels through the `VoicesTab` and `AudioTab`.

1.  **Channel Assignment**: The `VoicesTab` fetches channel assignments via `apiClient.getProfileChannels` [app/src/components/VoicesTab/VoicesTab.tsx:64-80]().
2.  **Multi-Select**: Users can assign a voice to multiple channels using the `MultiSelect` component in the `VoiceRow` [app/src/components/VoicesTab/VoicesTab.tsx:149-163]().
3.  **Persistence**: Changes are saved immediately to the backend using `apiClient.setProfileChannels` [app/src/components/VoicesTab/VoicesTab.tsx:88-95]().
4.  **Hardware Mapping**: The `AudioTab` manages the underlying `AudioDevice` objects provided by the platform [app/src/components/AudioTab/AudioTab.tsx:30-65](). It allows creating new channels and assigning them to specific hardware output IDs [app/src/components/AudioTab/AudioTab.tsx:72-78]().

Sources: [app/src/components/VoicesTab/VoicesTab.tsx:63-95](), [app/src/components/AudioTab/AudioTab.tsx:30-101]()

---

# Page: Generation History and Audio Player

# Generation History and Audio Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/App.tsx](app/src/App.tsx)
- [app/src/components/AudioPlayer/AudioPlayer.tsx](app/src/components/AudioPlayer/AudioPlayer.tsx)
- [app/src/components/History/HistoryTable.tsx](app/src/components/History/HistoryTable.tsx)
- [app/src/components/Sidebar.tsx](app/src/components/Sidebar.tsx)
- [app/src/lib/hooks/useHistory.ts](app/src/lib/hooks/useHistory.ts)
- [app/src/lib/hooks/useProfiles.ts](app/src/lib/hooks/useProfiles.ts)
- [app/src/stores/playerStore.ts](app/src/stores/playerStore.ts)
- [backend/routes/history.py](backend/routes/history.py)
- [backend/services/history.py](backend/services/history.py)
- [tauri/src-tauri/Entitlements.plist](tauri/src-tauri/Entitlements.plist)
- [tauri/src-tauri/src/audio_output.rs](tauri/src-tauri/src/audio_output.rs)

</details>



This section covers the implementation of the generation history management system and the global audio playback infrastructure. It details how the frontend manages large datasets of historical generations via infinite scrolling, handles versioning and post-processing effects, and synchronizes playback between standard WebAudio and native platform output.

## Generation History Management

The history system is centered around the `HistoryTable` component, which provides a unified interface for viewing, filtering, and managing past speech generations [app/src/components/History/HistoryTable.tsx:61]().

### Infinite Scroll and Data Synchronization
The `HistoryTable` implements infinite scrolling to handle large history sets efficiently [app/src/components/History/HistoryTable.tsx:170-192](). It utilizes `useHistory` (a wrapper around TanStack Query) to fetch paginated data from the `apiClient.listHistory` endpoint [app/src/lib/hooks/useHistory.ts:6-11]().

*   **Accumulation Logic**: When new pages are fetched, the component appends items to the `allHistory` state while filtering for duplicates using a `Set` of IDs [app/src/components/History/HistoryTable.tsx:130-145]().
*   **State Reset**: The history list is cleared and reset to page 0 upon successful deletion, import, or completion of a new generation to ensure data consistency [app/src/components/History/HistoryTable.tsx:150-168]().
*   **Intersection Observer**: A `loadMoreRef` div at the bottom of the list triggers the next page fetch when it enters the viewport, using a `rootMargin` of 100px for pre-fetching [app/src/components/History/HistoryTable.tsx:171-191]().
*   **Backend Querying**: The backend `list_history` route [backend/routes/history.py:17-32]() delegates to `history.list_generations` [backend/services/history.py:164-225](), which builds a SQLAlchemy query joining `DBGeneration` with `DBVoiceProfile` to include profile names.

### Versioning and Effects Application
Each generation can have multiple versions (e.g., original vs. effect-applied).
*   **Version Expansion**: Users can expand a generation row to see all associated `GenerationVersionResponse` objects, allowing playback of specific iterations [app/src/components/History/HistoryTable.tsx:78-84]().
*   **Effects Workflow**: The `EffectsChainEditor` is integrated into the history view [app/src/components/History/HistoryTable.tsx:20](). When a user applies effects to an existing generation version, the frontend sends the `EffectConfig[]` to the backend to create a new `GenerationVersion` via the `apiClient` [app/src/components/History/HistoryTable.tsx:78-83]().
*   **Metadata Storage**: Versions store their specific `effects_chain` as a JSON string in the database [backend/services/history.py:33-40]().

### History Actions
The table supports several mutations via `useHistory.ts`:

| Action | Hook / Function | Description |
| :--- | :--- | :--- |
| **Delete** | `useDeleteGeneration` | Removes the generation and invalidates the 'history' query [app/src/lib/hooks/useHistory.ts:21-30](). |
| **Export ZIP** | `useExportGeneration` | Downloads a `.voicebox.zip` containing metadata and audio via `platform.filesystem.saveFile` [app/src/lib/hooks/useHistory.ts:43-67](). |
| **Export WAV** | `useExportGenerationAudio` | Exports only the audio file as a `.wav` [app/src/lib/hooks/useHistory.ts:69-93](). |
| **Import** | `useImportGeneration` | Uploads a previously exported ZIP to the server via `apiClient.importGeneration` [app/src/lib/hooks/useHistory.ts:95-104](). |
| **Cancel** | `cancelGeneration` | Mutation that calls `apiClient.cancelGeneration` to stop active GPU tasks [app/src/components/History/HistoryTable.tsx:104-120](). |
| **Clear Failed** | `useClearFailedGenerations` | Deletes all generations with a "failed" status [app/src/lib/hooks/useHistory.ts:32-41](). |

**Sources:** [app/src/components/History/HistoryTable.tsx:61-203](), [app/src/lib/hooks/useHistory.ts:1-104](), [backend/routes/history.py:17-194](), [backend/services/history.py:164-225]()

## Global Audio Player

The `AudioPlayer` is a global component that provides a unified playback interface for generations, voice samples, and story previews.

### WaveSurfer Integration
The player uses `wavesurfer.js` for waveform visualization and WebAudio-based playback [app/src/components/AudioPlayer/AudioPlayer.tsx:4-11]().
*   **Persistent Instance**: To prevent flickering and initialization overhead, the `WaveSurfer` instance is created once when `audioUrl` is first set and reused for subsequent tracks [app/src/components/AudioPlayer/AudioPlayer.tsx:79-82]().
*   **Custom Styling**: Waveform colors are dynamically pulled from CSS variables (e.g., `--muted`, `--accent`) using `getComputedStyle` on the root element [app/src/components/AudioPlayer/AudioPlayer.tsx:110-123]().
*   **Seeking Optimization**: To prevent "popping" during drag-to-seek, the player applies a micro-fade using a `GainNode` and `setTargetAtTime` on the WebAudio context [app/src/components/AudioPlayer/AudioPlayer.tsx:180-195]().

### Playback State Flow
The system uses `usePlayerStore` (Zustand) to synchronize state between the `HistoryTable` and the `AudioPlayer` [app/src/stores/playerStore.ts:31-90]().

1.  **Trigger**: User clicks "Play" in `HistoryTable`.
2.  **State Update**: `HistoryTable` calls `setAudioWithAutoPlay` in `playerStore` [app/src/components/History/HistoryTable.tsx:122]().
3.  **Store Logic**: `playerStore` updates `audioUrl`, `audioId`, and sets `shouldAutoPlay: true` [app/src/stores/playerStore.ts:56-66]().
4.  **Player Sync**: `AudioPlayer` detects `audioUrl` change, loads the audio into `wavesurfer.js`, and triggers playback upon the `ready` event if `shouldAutoPlay` is true [app/src/components/AudioPlayer/AudioPlayer.tsx:149-170]().

**Sources:** [app/src/components/AudioPlayer/AudioPlayer.tsx:13-200](), [app/src/components/History/HistoryTable.tsx:122-127](), [app/src/stores/playerStore.ts:1-90]()

## Dual Playback Pipeline: WebAudio vs. Native

Voicebox supports a dual-track playback system. While the UI always uses WebAudio for visualization, the actual audio output may be routed through the Rust-based native layer in Tauri environments for multi-device support.

### Native Routing Logic
The `AudioPlayer` determines whether to use native playback based on the profile's channel assignments [app/src/components/AudioPlayer/AudioPlayer.tsx:52-65]().
*   **Channel Check**: It queries `apiClient.getProfileChannels(profileId)` and `apiClient.listChannels()` [app/src/components/AudioPlayer/AudioPlayer.tsx:38-47]().
*   **Trigger Condition**: Native playback is used if the profile is assigned to a channel that has specific hardware `device_ids` and is not the default system output [app/src/components/AudioPlayer/AudioPlayer.tsx:60-64]().
*   **Bypass Execution**: In Native Mode, the `AudioPlayer` runs `wavesurfer.js` (muted) for visuals but calls the Tauri command `play_audio_to_devices` [tauri/src-tauri/src/audio_output.rs:65-69]().

### Native Audio Implementation (Rust)
The native playback is handled by the `AudioOutputState` struct using the `cpal` crate [tauri/src-tauri/src/audio_output.rs:13-24]().
1.  **Decoding**: Audio data (WAV) is decoded using `symphonia` into raw samples [tauri/src-tauri/src/audio_output.rs:123-146]().
2.  **Device Discovery**: Hardware devices are identified via `host.output_devices()` and mapped to stable IDs [tauri/src-tauri/src/audio_output.rs:33-63]().
3.  **Concurrent Playback**: The system can play the same audio stream across multiple hardware devices simultaneously by iterating through matched devices and calling `play_to_device` [tauri/src-tauri/src/audio_output.rs:111-117]().
4.  **Stop Protocol**: Active streams are stopped by setting a shared `stop_flag` (`Arc<AtomicBool>`), causing output threads to emit silence [tauri/src-tauri/src/audio_output.rs:26-31]().

**Sources:** [app/src/components/AudioPlayer/AudioPlayer.tsx:35-65](), [tauri/src-tauri/src/audio_output.rs:1-121]()

## System Architecture Diagrams

### Playback Synchronization Flow
This diagram illustrates how the `playerStore` bridges the UI interactions in the history table with the audio engine, including the native bypass.

```mermaid
sequenceDiagram
    participant HT as "HistoryTable.tsx"
    participant PS as "playerStore.ts"
    participant AP as "AudioPlayer.tsx"
    participant WS as "WaveSurfer (WebAudio)"
    participant AO as "audio_output.rs (Native)"

    HT->>PS: "setAudioWithAutoPlay(url, id, profileId)"
    PS-->>AP: "Observe audioUrl & shouldAutoPlay"
    AP->>WS: "load(url)"
    WS-->>AP: "on('ready')"
    
    alt "Native Mode Required (useNativePlayback == true)"
        AP->>AO: "invoke('play_audio_to_devices', { audio_data, device_ids })"
        AP->>WS: "setMuted(true)"
        AP->>WS: "play() (visual sync only)"
    else "Standard Mode"
        AP->>WS: "setMuted(false)"
        AP->>WS: "play() (audible output)"
    end
    
    WS->>PS: "on('timeupdate') -> setCurrentTime(time)"
    PS-->>HT: "Update Progress UI (AudioBars)"
```
**Sources:** [app/src/components/History/HistoryTable.tsx:122-127](), [app/src/components/AudioPlayer/AudioPlayer.tsx:131-170](), [tauri/src-tauri/src/audio_output.rs:65-75](), [app/src/stores/playerStore.ts:56-66]()

### History Data Entities and Operations
This diagram maps the history UI concepts to the underlying API client and platform capabilities.

```mermaid
graph TD
    subgraph "Frontend UI (React)"
        HT["HistoryTable.tsx"]
        PC["ProfileCard.tsx"]
    end

    subgraph "Logic & State"
        UH["useHistory.ts"]
        UP["useProfiles.ts"]
        AC["apiClient (client.ts)"]
        PS["playerStore.ts"]
    end

    subgraph "Backend / Native"
        HS["History Routes (Python)"]
        AO["AudioOutputState (Rust)"]
        FS["Platform Filesystem"]
    end

    HT -->|calls| UH
    PC -->|manages| UP
    UH -->|invokes| AC
    UP -->|invokes| AC
    HT -->|triggers| PS
    
    AC -->|GET /history| HS
    AC -->|DELETE /history/{id}| HS
    
    HT -->|Export ZIP| FS
    FS -->|Native Save| AO
    
    style HT stroke-width:2px
    style AC stroke-dasharray: 5 5
```
**Sources:** [app/src/components/History/HistoryTable.tsx:19-58](), [app/src/lib/hooks/useHistory.ts:1-104](), [app/src/lib/hooks/useProfiles.ts:6-19](), [tauri/src-tauri/src/audio_output.rs:13-31](), [backend/routes/history.py:17-132]()

---

# Page: Stories Editor (Multi-Track Timeline)

# Stories Editor (Multi-Track Timeline)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/EffectsTab/EffectsTab.tsx](app/src/components/EffectsTab/EffectsTab.tsx)
- [app/src/components/StoriesTab/StoriesTab.tsx](app/src/components/StoriesTab/StoriesTab.tsx)
- [app/src/components/StoriesTab/StoryChatItem.tsx](app/src/components/StoriesTab/StoryChatItem.tsx)
- [app/src/components/StoriesTab/StoryContent.tsx](app/src/components/StoriesTab/StoryContent.tsx)
- [app/src/components/StoriesTab/StoryList.tsx](app/src/components/StoriesTab/StoryList.tsx)
- [app/src/components/StoriesTab/StoryTrackEditor.tsx](app/src/components/StoriesTab/StoryTrackEditor.tsx)
- [app/src/components/ui/alert-dialog.tsx](app/src/components/ui/alert-dialog.tsx)
- [app/src/components/ui/popover.tsx](app/src/components/ui/popover.tsx)
- [app/src/lib/hooks/useStories.ts](app/src/lib/hooks/useStories.ts)
- [app/src/lib/hooks/useStoryPlayback.ts](app/src/lib/hooks/useStoryPlayback.ts)
- [app/src/platform/PlatformContext.tsx](app/src/platform/PlatformContext.tsx)
- [app/src/stores/storyStore.ts](app/src/stores/storyStore.ts)
- [backend/config.py](backend/config.py)
- [backend/routes/audio.py](backend/routes/audio.py)
- [backend/routes/effects.py](backend/routes/effects.py)
- [backend/services/export_import.py](backend/services/export_import.py)
- [backend/services/stories.py](backend/services/stories.py)
- [backend/services/versions.py](backend/services/versions.py)
- [backend/tests/test_audio_failed_generation.py](backend/tests/test_audio_failed_generation.py)
- [docs/app/global.css](docs/app/global.css)
- [docs/app/og/docs/[...slug]/route.tsx](docs/app/og/docs/[...slug]/route.tsx)

</details>



The Stories Editor is a non-linear, multi-track audio composition environment within Voicebox. It allows users to arrange, trim, and layer speech generations into complex narratives, functioning similarly to a Digital Audio Workstation (DAW).

## Overview and Architecture

The system is built on a "Generation-First" principle: every clip in a story originates from the `Generation` history. The editor manages `StoryItem` entities which are spatial and temporal pointers to these generations.

### Core Components
- **`StoryList`**: Manages story CRUD operations, searching, and selection [app/src/components/StoriesTab/StoryList.tsx:54-211]().
- **`StoryContent`**: The primary container for the vertical chat-like view and the horizontal timeline. It manages drag-and-drop reordering of the chat view via `@dnd-kit` [app/src/components/StoriesTab/StoryContent.tsx:40-116]().
- **`StoryTrackEditor`**: The multi-track timeline canvas using `wavesurfer.js` for clip visualization [app/src/components/StoriesTab/StoryTrackEditor.tsx:218-223]().
- **`useStoryPlayback`**: A custom hook managing sample-accurate synchronization via the Web Audio API [app/src/lib/hooks/useStoryPlayback.ts:20-36]().
- **`storyStore`**: The Zustand store orchestrating playback state, selection, and UI dimensions like `trackEditorHeight` [app/src/stores/storyStore.ts:36-148]().

### Data Flow: Generation to Story
The following diagram illustrates how a speech generation is promoted into a story track.

**Story Item Integration Flow**
```mermaid
graph TD
    subgraph "Frontend Space (React/Zustand)"
        ["StoryContent.tsx"] -- "handleAddGeneration(id)" --> ["useAddStoryItem (useStories.ts)"]
        ["useAddStoryItem (useStories.ts)"] -- "POST /stories/{id}/items" --> ["apiClient (client.ts)"]
        ["useStoryStore (storyStore.ts)"] -- "selectedStoryId" --> ["StoryContent.tsx"]
    end

    subgraph "Backend Space (FastAPI/SQLAlchemy)"
        ["apiClient (client.ts)"] -- "REST Request" --> ["routes/stories.py"]
        ["routes/stories.py"] -- "Service Logic" --> ["services/stories.py"]
        ["services/stories.py"] -- "ORM Operation" --> ["StoryItem Model"]
        ["StoryItem Model"] -- "ForeignKey" --> ["Generation Model"]
    end
```
Sources: [app/src/components/StoriesTab/StoryContent.tsx:57-73](), [app/src/lib/hooks/useStories.ts:66-77](), [app/src/stores/storyStore.ts:38-41](), [backend/services/stories.py:249-266]()

## The Multi-Track Timeline (`StoryTrackEditor`)

The `StoryTrackEditor` provides a visual canvas where clips can be dragged across tracks or moved in time.

### Implementation Details
- **Coordinate Mapping**: Time is mapped to pixels using `pixelsPerSecond`. The editor calculates a `fullWaveformWidth` based on the original duration to allow for trimming visualization [app/src/components/StoriesTab/StoryTrackEditor.tsx:65-71]().
- **Clip Trimming**: Users can adjust `trimStartMs` and `trimEndMs`. The `ClipWaveform` component uses CSS `translateX` to offset the waveform inside an overflow-hidden container to hide trimmed sections [app/src/components/StoriesTab/StoryTrackEditor.tsx:127-135]().
- **Waveform Rendering**: Uses `WaveSurfer.create` with a muted `<audio>` element to prevent double-playback while providing visual feedback [app/src/components/StoriesTab/StoryTrackEditor.tsx:91-107]().
- **Per-Clip Volume**: Managed by `ClipVolumePopover`, allowing volume adjustment from 0% to 200% via `onValueCommit` to prevent excessive API calls [app/src/components/StoriesTab/StoryTrackEditor.tsx:141-197]().

### Track Management
The editor defaults to three tracks defined by `DEFAULT_TRACKS` [app/src/components/StoriesTab/StoryTrackEditor.tsx:214](). Items are assigned a `track` index in the database, allowing for overlapping audio and non-linear arrangement.

Sources: [app/src/components/StoriesTab/StoryTrackEditor.tsx:45-137](), [app/src/components/StoriesTab/StoryTrackEditor.tsx:204-217]()

## Playback Engine (`useStoryPlayback`)

The playback engine uses the Web Audio API instead of standard HTML5 Audio tags to ensure sample-accurate synchronization across multiple overlapping clips.

### Synchronization Logic
The hook maintains `playbackStartContextTime` (the `AudioContext.currentTime` when play was triggered) and `playbackStartStoryTime` (the story position in ms) [app/src/lib/hooks/useStoryPlayback.ts:23-24]().

**Playback Synchronization Logic**
```mermaid
graph LR
    subgraph "Web Audio API Entities"
        ["AudioContext"]
        ["MasterGainNode"]
        ["AudioBufferSourceNode"]
        ["ClipGainNode"]
    end

    subgraph "Store & Hook Logic"
        ["useStoryStore.ts"]
        ["useStoryPlayback.ts"]
    end

    ["useStoryStore.ts"] -- "play(storyId, items)" --> ["useStoryPlayback.ts"]
    ["useStoryPlayback.ts"] -- "fetch & decodeAudioData" --> ["AudioBuffer"]
    ["useStoryPlayback.ts"] -- "schedule start(time)" --> ["AudioBufferSourceNode"]
    ["AudioBufferSourceNode"] -- "connect" --> ["ClipGainNode"]
    ["ClipGainNode"] -- "volume" --> ["MasterGainNode"]
    ["MasterGainNode"] -- "output" --> ["AudioContext"]
    
    ["useStoryPlayback.ts"] -- "requestAnimationFrame" --> ["Visual Playhead Sync"]
    ["Visual Playhead Sync"] -- "currentTimeMs" --> ["useStoryStore.ts"]
```
Sources: [app/src/lib/hooks/useStoryPlayback.ts:39-59](), [app/src/lib/hooks/useStoryPlayback.ts:181-195](), [app/src/stores/storyStore.ts:57-96]()

### Key Functions
- **`getAudioContext()`**: Initializes the singleton `AudioContext` and `MasterGainNode`. It handles browser autoplay policies by calling `resume()` [app/src/lib/hooks/useStoryPlayback.ts:39-59]().
- **`findActiveItems()`**: Filters the item list to find which clips should be audible at a specific millisecond timestamp, accounting for `trim_start_ms` and `trim_end_ms` to determine effective duration [app/src/lib/hooks/useStoryPlayback.ts:181-195]().
- **Preloading**: Uses `fetch` and `decodeAudioData` to cache `AudioBuffers` by `generation_id` or `version_id`, ensuring zero-latency starts [app/src/lib/hooks/useStoryPlayback.ts:103-151]().
- **`stopSource()`**: Explicitly disconnects nodes from the audio graph to prevent "bleeding" of long audio clips [app/src/lib/hooks/useStoryPlayback.ts:62-90]().

## Story Item Management

Story items are manipulated via specialized hooks that interface with the `apiClient`.

| Hook | Operation | Implementation Detail |
| :--- | :--- | :--- |
| `useAddStoryItem` | Create | Adds a generation to the story [app/src/lib/hooks/useStories.ts:66-77](). |
| `useTrimStoryItem` | Edit | Updates `trim_start_ms` and `trim_end_ms` [app/src/lib/hooks/useStories.ts:138-156](). |
| `useSplitStoryItem` | Edit | Splits one clip into two at a specific timestamp [app/src/lib/hooks/useStories.ts:178-196](). |
| `useMoveStoryItem` | Arrange | Updates `start_time_ms` and `track` index [app/src/lib/hooks/useStories.ts:118-136](). |
| `useSetStoryItemVersion` | Versioning | Pins a clip to a specific generation version [app/src/lib/hooks/useStories.ts:211-229](). |

### Story Content Interaction
The `StoryContent` component provides a "Chat View" of the story. It uses `useMemo` to sort items by `start_time_ms` for display [app/src/components/StoriesTab/StoryContent.tsx:113-116](). It also implements auto-scrolling to the currently playing item by comparing `currentTimeMs` against item temporal bounds [app/src/components/StoriesTab/StoryContent.tsx:119-142]().

### Audio Serving and Errors
The backend routes serve audio files based on `generation_id` or `version_id`.
- **`get_audio`**: Serves the default version for a generation [backend/routes/audio.py:47-67]().
- **`get_version_audio`**: Serves a specific version pinned to a story item [backend/routes/audio.py:27-44]().
- **Error Handling**: Failed generations (empty `audio_path`) return a 404 with a specific detail message to prevent 500 errors in `FileResponse` [backend/routes/audio.py:55-61](), [backend/tests/test_audio_failed_generation.py:127-133]().

## UI and Store Integration
The `storyStore` serves as the central hub for editor state. It manages:
- **Selection**: `selectedStoryId` and `selectedClipId` [app/src/stores/storyStore.ts:38-41]().
- **UI Scaling**: `trackEditorHeight` which defaults to 250px and is used by `StoriesTab` to position the `FloatingGenerateBox` [app/src/stores/storyStore.ts:44-45](), [app/src/components/StoriesTab/StoriesTab.tsx:23-24]().
- **Playback Control**: `play`, `pause`, `stop`, and `seek` actions that calculate `totalDurationMs` by finding the maximum `start_time_ms + duration` across all items [app/src/stores/storyStore.ts:57-126]().

Sources: [app/src/components/StoriesTab/StoryContent.tsx:101-142](), [app/src/lib/hooks/useStories.ts:1-230](), [app/src/stores/storyStore.ts:1-148](), [backend/routes/audio.py:1-88]()

---

# Page: Effects Chain UI

# Effects Chain UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/EffectsTab/EffectsDetail.tsx](app/src/components/EffectsTab/EffectsDetail.tsx)
- [app/src/components/EffectsTab/EffectsTab.tsx](app/src/components/EffectsTab/EffectsTab.tsx)
- [app/src/components/StoriesTab/StoryChatItem.tsx](app/src/components/StoriesTab/StoryChatItem.tsx)
- [app/src/components/ui/alert-dialog.tsx](app/src/components/ui/alert-dialog.tsx)
- [app/src/platform/PlatformContext.tsx](app/src/platform/PlatformContext.tsx)
- [app/src/stores/effectsStore.ts](app/src/stores/effectsStore.ts)
- [docs/app/global.css](docs/app/global.css)
- [docs/app/og/docs/[...slug]/route.tsx](docs/app/og/docs/[...slug]/route.tsx)

</details>



The Effects Chain UI provides a comprehensive interface for users to build, preview, and manage audio post-processing effect presets. It bridges the frontend React state with the backend audio processing service, allowing for real-time manipulation of audio characteristics such as reverb, compression, and pitch.

## Component Architecture

The Effects UI is organized into a primary tab structure that separates preset management from detailed parameter editing.

### EffectsTab
The top-level container for the Effects subsystem. It utilizes a two-pane layout: a sidebar for the preset list and a main area for the active editor [app/src/components/EffectsTab/EffectsTab.tsx:4-21]().

### EffectsList
A sidebar component that fetches and displays all available `EffectPreset` objects. It allows users to switch between built-in system presets and user-created custom presets [app/src/components/EffectsTab/EffectsTab.tsx:10]().

### EffectsDetail
The primary workspace for effect modification. It manages the lifecycle of a "working chain" and provides the following capabilities:
*   **Metadata Editing**: Modifying the name and description of custom presets [app/src/components/EffectsTab/EffectsDetail.tsx:37-38]().
*   **Previewing**: Sending the current `workingChain` and a selected generation ID to the backend to generate a processed audio blob [app/src/components/EffectsTab/EffectsDetail.tsx:113-139]().
*   **Persistence**: Saving changes to existing presets via `apiClient.updateEffectPreset` or creating new ones via `apiClient.createEffectPreset` [app/src/components/EffectsTab/EffectsDetail.tsx:145-196]().

### EffectsChainEditor
A low-level component that renders the actual sequence of effects. It utilizes `@dnd-kit` to allow users to reorder effects in the processing chain. It dynamically renders controls based on the `AvailableEffect` definitions provided by the backend API [app/src/components/EffectsTab/EffectsDetail.tsx:6]().

**Sources:** [app/src/components/EffectsTab/EffectsTab.tsx:4-21](), [app/src/components/EffectsTab/EffectsDetail.tsx:1-54](), [app/src/stores/effectsStore.ts:1-26]()

## Data Flow and State Management

The Effects UI relies on a combination of local component state, the global `effectsStore` (Zustand), and `react-query` for server-side data synchronization.

### System Interaction Diagram
The following diagram illustrates how user interactions in the UI translate into API calls and state updates.

Title: Effects UI Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Interface"]
        Action["'Preview' Click"]
        Save["'Save' Click"]
    end

    subgraph "Code Entity Space"
        EffectsTab["EffectsTab.tsx"]
        EffectsDetail["EffectsDetail.tsx"]
        EffectsStore["useEffectsStore"]
        ApiClient["apiClient"]
        Backend["FastAPI Effects Service"]
    end

    User --> EffectsTab
    EffectsTab --> EffectsDetail
    EffectsDetail -- "reads/writes" --> EffectsStore
    
    Action --> EffectsDetail
    EffectsDetail -- "apiClient.previewEffects(genId, chain)" --> ApiClient
    ApiClient -- "POST /effects/preview" --> Backend
    
    Save --> EffectsDetail
    EffectsDetail -- "apiClient.createEffectPreset(payload)" --> ApiClient
    ApiClient -- "POST /effects/presets" --> Backend
    
    Backend -- "Blob (Audio)" --> ApiClient
    ApiClient -- "setAudioWithAutoPlay(url)" --> EffectsDetail
end
```
**Sources:** [app/src/components/EffectsTab/EffectsDetail.tsx:113-139](), [app/src/components/EffectsTab/EffectsDetail.tsx:145-173](), [app/src/components/EffectsTab/EffectsTab.tsx:1-21](), [app/src/stores/effectsStore.ts:17-26]()

## Implementation Details

### State Synchronization
The `useEffectsStore` manages the active selection and the `workingChain` (an array of `EffectConfig`) [app/src/stores/effectsStore.ts:4-15](). When a user selects a preset in `EffectsList`, the `selectedPresetId` is updated, which triggers a `useQuery` in `EffectsDetail` to fetch the preset details [app/src/components/EffectsTab/EffectsDetail.tsx:65-75]().

### Preview Mechanism
The preview functionality allows users to hear the result of their effects chain before committing to a save:
1.  **Selection**: The UI automatically selects the most recent successful generation from history as the source [app/src/components/EffectsTab/EffectsDetail.tsx:57-63]().
2.  **Processing**: The `apiClient.previewEffects` function sends the generation ID and the current `workingChain` to the server [app/src/components/EffectsTab/EffectsDetail.tsx:118]().
3.  **Playback**: The server returns an audio blob, which is converted to a local URL using `URL.createObjectURL`. The `blobUrlRef` is used to track and revoke URLs to prevent memory leaks [app/src/components/EffectsTab/EffectsDetail.tsx:125-126](). The audio is loaded into the global `AudioPlayer` via `setAudioWithAutoPlay` [app/src/components/EffectsTab/EffectsDetail.tsx:129]().

### UI Components and Feedback
The UI utilizes several shared components for user interaction:
*   **Dialogs**: The `SaveAs` flow uses `Dialog` components to capture new metadata [app/src/components/EffectsTab/EffectsDetail.tsx:10-16]().
*   **Toasts**: Success and error messages are displayed using the `useToast` hook [app/src/components/EffectsTab/EffectsDetail.tsx:21]().
*   **Loading States**: `previewLoading`, `saving`, and `deleting` states provide visual feedback via `Loader2` icons [app/src/components/EffectsTab/EffectsDetail.tsx:39-49]().

### Component Hierarchy and State Mapping

Title: Effects UI Entity Mapping
```mermaid
graph LR
    subgraph "UI Component"
        ET["EffectsTab.tsx"]
        EL["EffectsList.tsx"]
        ED["EffectsDetail.tsx"]
        ECE["EffectsChainEditor.tsx"]
    end

    subgraph "Logic / Data"
        ES["useEffectsStore.ts"]
        AC["apiClient.ts"]
        RQ["useQuery (effect-preset)"]
    end

    ET --> EL
    ET --> ED
    ED --> ECE
    
    EL -- "setSelectedPresetId" --> ES
    ED -- "setWorkingChain" --> ES
    
    EL -- "listEffectPresets" --> AC
    ED -- "previewEffects" --> AC
    ED -- "fetch preset" --> RQ
    
    AC -- "POST /effects/presets" --> Backend["voicebox-server"]
end
```
**Sources:** [app/src/components/EffectsTab/EffectsTab.tsx:4-21](), [app/src/components/EffectsTab/EffectsDetail.tsx:28-54](), [app/src/stores/effectsStore.ts:17-26]()

## Key Functions and Classes

| Entity | Role | Location |
| :--- | :--- | :--- |
| `useEffectsStore` | Global Zustand store managing `selectedPresetId`, `workingChain`, and `isCreatingNew` status. | [app/src/stores/effectsStore.ts:17]() |
| `handlePreview` | Orchestrates the preview pipeline from API call to `setAudioWithAutoPlay`. | [app/src/components/EffectsTab/EffectsDetail.tsx:113]() |
| `handleSaveNew` | Validates input and calls `apiClient.createEffectPreset` to persist a new chain. | [app/src/components/EffectsTab/EffectsDetail.tsx:145]() |
| `EffectsDetail` | Manages the editing lifecycle, including "Save As" dialogs and preview state. | [app/src/components/EffectsTab/EffectsDetail.tsx:28]() |
| `apiClient.previewEffects` | API wrapper for generating a temporary audio blob with effects applied. | [app/src/components/EffectsTab/EffectsDetail.tsx:118]() |
| `setAudioWithAutoPlay` | Store action that loads a blob URL into the global player and starts playback. | [app/src/components/EffectsTab/EffectsDetail.tsx:129]() |

**Sources:** [app/src/components/EffectsTab/EffectsDetail.tsx:113-173](), [app/src/stores/effectsStore.ts:1-26](), [app/src/lib/api/client.ts]()

---

# Page: Server Settings and Auto-Updater

# Server Settings and Auto-Updater

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [SECURITY.md](SECURITY.md)
- [app/src/components/AudioTab/AudioTab.tsx](app/src/components/AudioTab/AudioTab.tsx)
- [app/src/components/ServerSettings/ConnectionForm.tsx](app/src/components/ServerSettings/ConnectionForm.tsx)
- [app/src/components/ServerSettings/GpuAcceleration.tsx](app/src/components/ServerSettings/GpuAcceleration.tsx)
- [app/src/components/ServerSettings/ModelProgress.tsx](app/src/components/ServerSettings/ModelProgress.tsx)
- [app/src/components/ServerSettings/ServerStatus.tsx](app/src/components/ServerSettings/ServerStatus.tsx)
- [app/src/components/ServerSettings/UpdateStatus.tsx](app/src/components/ServerSettings/UpdateStatus.tsx)
- [app/src/components/ServerTab/CloudSection.tsx](app/src/components/ServerTab/CloudSection.tsx)
- [app/src/components/ServerTab/GeneralPage.tsx](app/src/components/ServerTab/GeneralPage.tsx)
- [app/src/components/ServerTab/GenerationPage.tsx](app/src/components/ServerTab/GenerationPage.tsx)
- [app/src/components/ServerTab/ServerTab.tsx](app/src/components/ServerTab/ServerTab.tsx)
- [app/src/components/VoicesTab/VoicesTab.tsx](app/src/components/VoicesTab/VoicesTab.tsx)
- [app/src/hooks/useAutoUpdater.ts](app/src/hooks/useAutoUpdater.ts)
- [app/src/hooks/useAutoUpdater.tsx](app/src/hooks/useAutoUpdater.tsx)
- [app/src/lib/hooks/useModelDownloadToast.tsx](app/src/lib/hooks/useModelDownloadToast.tsx)
- [app/src/router.tsx](app/src/router.tsx)
- [backend/database/__init__.py](backend/database/__init__.py)
- [backend/database/models.py](backend/database/models.py)
- [backend/routes/__init__.py](backend/routes/__init__.py)
- [backend/routes/cloud.py](backend/routes/cloud.py)
- [backend/services/cloud.py](backend/services/cloud.py)
- [web/src/platform/updater.ts](web/src/platform/updater.ts)

</details>



This page documents the management of the Voicebox backend connection, application-wide generation settings, and the automated binary update system. These features are primarily housed within the **Settings** tab and powered by the `useAutoUpdater` hook.

## Server Settings Architecture

The settings interface is organized into a modular layout defined in `SettingsLayout` [app/src/components/ServerTab/ServerTab.tsx:34-78](). It utilizes `@tanstack/react-router` for sub-navigation between different configuration categories [app/src/components/ServerTab/ServerTab.tsx:23-32]().

### Connection and Lifecycle Management
The `ConnectionForm` [app/src/components/ServerSettings/ConnectionForm.tsx:31]() and `ServerStatus` [app/src/components/ServerSettings/ServerStatus.tsx:7]() components manage the link between the React frontend and the FastAPI backend.

*   **Server URL**: Users can specify a custom backend URL, which is persisted in the `useServerStore` [app/src/components/ServerSettings/ConnectionForm.tsx:33-34]().
*   **Keep Server Running**: A setting that controls the "keep-running" sentinel file on the native side. When enabled, it calls `platform.lifecycle.setKeepServerRunning(checked)` [app/src/components/ServerSettings/ConnectionForm.tsx:131]() to ensure the Python sidecar persists after the GUI closes.
*   **Network Access**: For Tauri builds, users can toggle `mode` between `local` and `remote` [app/src/components/ServerSettings/ConnectionForm.tsx:164](). This adjusts the host binding of the sidecar to allow external connections.
*   **Health Monitoring**: The settings pages use the `useServerHealth` hook [app/src/components/ServerSettings/ConnectionForm.tsx:40]() to monitor GPU availability, VRAM usage, and model readiness via the `health` data object [app/src/components/ServerSettings/ConnectionForm.tsx:106-120]().

### Data Flow: Server Settings and State
The following diagram illustrates how server settings flow from the UI components into the persistent `serverStore` and interact with the platform layer.

**Server Configuration Flow**
```mermaid
graph TD
    subgraph "UI_Layer"
        CF["ConnectionForm.tsx"]
        GP["GeneralPage.tsx"]
        SS["ServerStatus.tsx"]
    end

    subgraph "State_Management"
        SS_STORE["useServerStore (Zustand)"]
        USH["useServerHealth (React Query)"]
    end

    subgraph "Platform_Layer"
        PC["PlatformContext.ts"]
        RL["Rust Lifecycle (Tauri)"]
    end

    CF -- "setServerUrl(url)" --> SS_STORE
    GP -- "setKeepServerRunning(bool)" --> PC
    PC -- "platform.lifecycle.setKeepServerRunning" --> RL
    USH -- "fetches /health" --> SS
    SS_STORE -- "provides serverUrl" --> USH
    SS_STORE -- "persists settings" --> CF
```
Sources: [app/src/components/ServerTab/ServerTab.tsx:34-78](), [app/src/components/ServerSettings/ConnectionForm.tsx:31-155](), [app/src/components/ServerTab/GeneralPage.tsx:30-71](), [app/src/components/ServerSettings/ServerStatus.tsx:7-55]()

## Auto-Updater System

The auto-updater provides a cross-platform mechanism for updating the application binary. It is implemented as a React hook `useAutoUpdater` that abstracts platform-specific updater logic.

### The useAutoUpdater Hook
The hook [app/src/hooks/useAutoUpdater.ts:13]() manages the lifecycle of an update by subscribing to the `platform.updater` [app/src/hooks/useAutoUpdater.ts:22-26]():
1.  **Checking**: Calls `platform.updater.checkForUpdates()` [app/src/hooks/useAutoUpdater.ts:31-34]().
2.  **Downloading**: Executes `platform.updater.downloadAndInstall()` [app/src/hooks/useAutoUpdater.ts:36-39]().
3.  **Installing**: Triggers `platform.updater.restartAndInstall()` which closes the app and applies the binary patch [app/src/hooks/useAutoUpdater.ts:41-44]().

The hook also supports optional toast notifications for background updates [app/src/hooks/useAutoUpdater.tsx:17-209]().

### UI Implementation and Progress Tracking
The `UpdateStatus` component [app/src/components/ServerSettings/UpdateStatus.tsx:10]() provides a dedicated UI card for checking versions and triggering updates manually.
*   **Progress Tracking**: When `status.downloading` is true, the UI displays a `Progress` bar [app/src/components/ServerSettings/UpdateStatus.tsx:97]() and byte counts [app/src/components/ServerSettings/UpdateStatus.tsx:101-105]().
*   **Interactive Actions**: The component includes a "Download Update" button [app/src/components/ServerSettings/UpdateStatus.tsx:79]() and a "Restart Now" button [app/src/components/ServerSettings/UpdateStatus.tsx:123]() when ready.

**Update Lifecycle State Machine**
```mermaid
stateDiagram-v2
    [*] --> "Idle"
    "Idle" --> "Checking": "checkForUpdates()"
    "Checking" --> "Idle": "No Update"
    "Checking" --> "Available": "Update Found"
    "Available" --> "Downloading": "downloadAndInstall()"
    "Downloading" --> "ReadyToInstall": "Download Complete"
    "ReadyToInstall" --> [*]: "restartAndInstall()"
    
    "Checking" --> "Error": "Failure"
    "Downloading" --> "Error": "Network Error"
    "Error" --> "Idle": "Reset"
```
Sources: [app/src/hooks/useAutoUpdater.ts:13-61](), [app/src/components/ServerSettings/UpdateStatus.tsx:10-140](), [app/src/hooks/useAutoUpdater.tsx:17-209]()

## Settings Pages Detail

The settings are divided into specialized sub-pages:

| Page | Component | Purpose |
| :--- | :--- | :--- |
| **General** | `GeneralPage` | Basic app behavior, UI preferences, and connection settings [app/src/components/ServerTab/GeneralPage.tsx](). |
| **GPU** | `GpuAcceleration` | Manages CUDA/ROCm library installation and GPU acceleration status [app/src/components/ServerSettings/GpuAcceleration.tsx](). |
| **Cloud** | `CloudSection` | Handles Voicebox Cloud device-pairing login flow [app/src/components/ServerTab/CloudSection.tsx](). |
| **MCP** | `MCPPage` | Configuration for Model Context Protocol voice bindings. |

### GPU Acceleration Management
The `GpuAcceleration` component [app/src/components/ServerSettings/GpuAcceleration.tsx:15]() allows users to manage platform-specific GPU backends:
*   **CUDA Status**: Fetches status via `apiClient.getCudaStatus()` [app/src/components/ServerSettings/GpuAcceleration.tsx:36]().
*   **ROCm Status**: Fetches status via `apiClient.getRocmStatus()` [app/src/components/ServerSettings/GpuAcceleration.tsx:49]().
*   **Dynamic Download**: Triggers library downloads via `downloadCudaBackend` [app/src/components/ServerSettings/GpuAcceleration.tsx:175]() or `downloadRocmBackend` [app/src/components/ServerSettings/GpuAcceleration.tsx:190]().
*   **Progress Tracking**: Uses SSE streams (e.g., `/backend/cuda-progress`) to track download and extraction progress [app/src/components/ServerSettings/GpuAcceleration.tsx:79-108]().

### Model Management and Progress
When a user triggers a model download, the application uses `useModelDownloadToast` [app/src/lib/hooks/useModelDownloadToast.tsx:20]() or the `ModelProgress` component [app/src/components/ServerSettings/ModelProgress.tsx:15]() to show real-time feedback.
*   **SSE Subscription**: These components connect to a Server-Sent Events (SSE) stream at `${serverUrl}/models/progress/${modelName}` [app/src/components/ServerSettings/ModelProgress.tsx:34]().
*   **Connection Limits**: To prevent HTTP/1.1 connection exhaustion, `ModelProgress` only connects to SSE when `isDownloading` is active [app/src/components/ServerSettings/ModelProgress.tsx:27-29]().

### Cloud Pairing and Login
The `CloudSection` [app/src/components/ServerTab/CloudSection.tsx]() implements the device-pairing login flow. It interacts with the backend `cloud` routes [backend/routes/cloud.py]() and service [backend/services/cloud.py]() to link a local installation with a Voicebox Cloud account. This enables synchronization features and cloud-based services.

Sources: [app/src/components/ServerTab/GeneralPage.tsx](), [app/src/components/ServerSettings/GpuAcceleration.tsx:15-202](), [app/src/components/ServerSettings/ModelProgress.tsx:15-60](), [app/src/lib/hooks/useModelDownloadToast.tsx:20-175](), [app/src/components/ServerTab/CloudSection.tsx](), [backend/routes/cloud.py]()

---

# Page: Captures and Dictation

# Captures and Dictation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/lib/hooks/useAudioRecording.ts](app/src/lib/hooks/useAudioRecording.ts)
- [app/src/lib/hooks/useTranscription.ts](app/src/lib/hooks/useTranscription.ts)
- [app/src/lib/utils/audio.ts](app/src/lib/utils/audio.ts)
- [backend/server.py](backend/server.py)
- [tauri/src-tauri/Cargo.lock](tauri/src-tauri/Cargo.lock)
- [tauri/src-tauri/src/hotkey_monitor.rs](tauri/src-tauri/src/hotkey_monitor.rs)
- [tauri/src-tauri/src/main.rs](tauri/src-tauri/src/main.rs)
- [tauri/src-tauri/src/synthetic_keys.rs](tauri/src-tauri/src/synthetic_keys.rs)
- [web/vite.config.ts](web/vite.config.ts)

</details>



The Captures and Dictation subsystem provides a system-wide, hotkey-driven speech-to-text (STT) pipeline. It allows users to record audio via global "Push-to-Talk" or "Toggle-to-Talk" chords, transcribe the audio using Whisper, refine the text using a Large Language Model (LLM), and automatically paste the result into the previously focused application.

## System Architecture and Data Flow

The dictation pipeline spans the Rust (Tauri) layer for hardware and OS integration, the React frontend for state management and UI overlays, and the Python backend for heavy-lift inference (STT and LLM).

### Dictation Pipeline Sequence

The following diagram illustrates the flow from a physical keypress to text appearing in an external application.

**Diagram: Dictation Pipeline Flow**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant RS as "tauri/src-tauri/src/hotkey_monitor.rs"
    participant FE as "app/src/components/Dictate/DictateWindow.tsx"
    participant BE as "backend/routes/captures.py"

    OS->>RS: "Global Hotkey Pressed (Chord)"
    RS->>RS: "focus_capture::get_focus_snapshot()"
    RS->>FE: "Emit dictate:start (FocusSnapshot)"
    RS->>RS: "audio_capture::start_recording()"
    
    Note over RS, FE: "User is speaking..."
    
    OS->>RS: "Global Hotkey Released"
    RS->>RS: "audio_capture::stop_recording() -> WAV File"
    RS->>FE: "Emit dictate:stop (Audio Path)"
    
    FE->>BE: "POST /captures (WAV Path)"
    BE->>BE: "Whisper STT (transcript_raw)"
    BE-->>FE: "CaptureCreateResponse"
    
    alt "auto_refine is enabled"
        FE->>BE: "POST /captures/{id}/refine"
        BE->>BE: "Qwen LLM (transcript_refined)"
        BE-->>FE: "CaptureResponse"
    end
    
    FE->>RS: "tauri::command paste_final_text"
    RS->>RS: "synthetic_keys::send_paste()"
    RS->>OS: "Emit Cmd+V / Ctrl+V"
```
Sources: [tauri/src-tauri/src/hotkey_monitor.rs:1-19](), [tauri/src-tauri/src/main.rs:27-30](), [tauri/src-tauri/src/synthetic_keys.rs:1-18]()

## Backend Services and Refinement

The backend handles the transformation of raw audio into structured text. It uses a two-stage pipeline: transcription followed by optional LLM-based refinement.

### Transcription and STT
The `/captures` endpoint receives recorded audio. The frontend utilizes the `useTranscription` hook to interface with the backend [app/src/lib/hooks/useTranscription.ts:6-18](). Transcription is typically performed using Whisper models, with support for various sizes (base, turbo, large).

### LLM Refinement
If refinement is triggered, the system uses the **Qwen3 LLM** (via `backend/services/llm.py` and `backend/services/refinement.py`) to perform "Smart Cleanup".

The refinement is governed by flags that control the personality engine and cleanup logic:
| Flag | Purpose |
| :--- | :--- |
| `smart_cleanup` | Removes filler words (um, ah), stutters, and redundant repetitions. |
| `self_correction` | Detects when a user says "no, I meant..." and applies the correction. |
| `preserve_technical` | Ensures jargon, code snippets, and proper nouns are not "hallucinated" away. |

Sources: [app/src/lib/hooks/useTranscription.ts:1-18](), [backend/server.py:51-60]()

## Frontend Components

### DictateWindow and CapturePill
The `DictateWindow` is a specialized, transparent, "always-on-top" Tauri window [tauri/src-tauri/src/main.rs:23-50](). It renders the `CapturePill` overlay. 
*   **Initialization:** The window is built at setup to avoid races [tauri/src-tauri/src/main.rs:27-30]().
*   **Positioning:** It is centered horizontally and placed at 4% from the top of the current monitor [tauri/src-tauri/src/main.rs:52-58]().
*   **Behavior:** It follows the user across macOS Spaces via `visible_on_all_workspaces(true)` [tauri/src-tauri/src/main.rs:45]().

The window is shown via `show_dictate_window`, which also resets the `ignore_cursor_events` flag on non-Linux platforms to ensure it can receive interactions if needed [tauri/src-tauri/src/main.rs:84-121]().

### Audio Recording Logic
The `useAudioRecording` hook manages the browser-side `MediaRecorder` API [app/src/lib/hooks/useAudioRecording.ts:10-13](). 
*   **Format:** It records in `audio/webm;codecs=opus` [app/src/lib/hooks/useAudioRecording.ts:73-75]().
*   **WAV Pipeline:** To ensure backend compatibility without requiring `ffmpeg`, it converts the resulting WebM blob to WAV using the Web Audio API [app/src/lib/hooks/useAudioRecording.ts:112-114](), [app/src/lib/utils/audio.ts:77-94]().
*   **Permissions:** It handles the `getUserMedia` request and provides detailed error messages for macOS TCC permission failures [app/src/lib/hooks/useAudioRecording.ts:53-58]().

Sources: [tauri/src-tauri/src/main.rs:32-61](), [app/src/lib/hooks/useAudioRecording.ts:10-132](), [app/src/lib/utils/audio.ts:77-94]()

## Native Integration (Tauri/Rust)

### Hotkey and Chord Monitoring
The `HotkeyMonitor` in Rust manages global listeners using the `keytap` crate [tauri/src-tauri/src/hotkey_monitor.rs:74-77]().
*   **Modes:** It supports `PushToTalk` (momentary) and `ToggleToTalk` (sticky) [tauri/src-tauri/src/hotkey_monitor.rs:47-51]().
*   **Upgrades:** It detects when a PTT chord is upgraded to a Toggle chord mid-hold, emitting an `Effect::RestartRecording` to allow the host to discard transition noise [tauri/src-tauri/src/hotkey_monitor.rs:56-63]().
*   **Lifecycle:** The monitor runs on a dedicated thread named `voicebox-hotkey-dispatcher` [tauri/src-tauri/src/hotkey_monitor.rs:131-132]().

### Synthetic Paste Pipeline
To insert text into external apps, the system simulates keyboard events [tauri/src-tauri/src/synthetic_keys.rs:1-5]().
*   **macOS:** Uses `CGEventPost` at the `kCGHIDEventTap` level. It explicitly carries the Command flag on the Cmd-down event to satisfy Electron/Chromium's modifier tracking [tauri/src-tauri/src/synthetic_keys.rs:108-118]().
*   **Windows:** Uses `SendInput` with `VK_V`. This works across different keyboard layouts because most Windows apps interpret the virtual keycode directly [tauri/src-tauri/src/synthetic_keys.rs:27-30]().
*   **Layout Awareness:** On macOS, `keyboard_layout::paste_keycode_v()` is used to find the physical key corresponding to 'V' in the user's current layout (e.g., Dvorak vs QWERTY) [tauri/src-tauri/src/synthetic_keys.rs:98-99]().

**Diagram: Code Entity Mapping (Hotkey and Input)**
```mermaid
classDiagram
    class HotkeyMonitor {
        +spawn(app, bindings)
        +update_bindings(bindings)
    }
    class ChordAction {
        <<enumeration>>
        PushToTalk
        ToggleToTalk
    }
    class Effect {
        <<enumeration>>
        StartRecording
        StopRecording
        RestartRecording
    }
    class synthetic_keys {
        +send_paste()
    }

    HotkeyMonitor --> ChordAction : manages
    HotkeyMonitor --> Effect : dispatches
    Effect ..> synthetic_keys : triggers (via FE)
```
Sources: [tauri/src-tauri/src/hotkey_monitor.rs:47-63](), [tauri/src-tauri/src/hotkey_monitor.rs:74-91](), [tauri/src-tauri/src/synthetic_keys.rs:89-95]()

## Readiness and Gating

The system implements several "Gates" to ensure the environment is ready for dictation:
1.  **InputMonitoringGate:** Checks if the app has macOS permissions to listen for global hotkeys.
2.  **AccessibilityGate:** Checks if the app can read the focused window PID for auto-pasting.
3.  **Model Readiness:** Ensures Whisper (STT) and Qwen (LLM) models are downloaded and loaded in the Python backend.

Sources: [tauri/src-tauri/src/main.rs:4-11](), [app/src/lib/hooks/useAudioRecording.ts:53-58]()

---

# Page: Python Backend

# Python Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/ServerSettings/ModelManagement.tsx](app/src/components/ServerSettings/ModelManagement.tsx)
- [app/src/lib/api/client.ts](app/src/lib/api/client.ts)
- [app/src/lib/api/types.ts](app/src/lib/api/types.ts)
- [backend/README.md](backend/README.md)
- [backend/STYLE_GUIDE.md](backend/STYLE_GUIDE.md)
- [backend/app.py](backend/app.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/services/__init__.py](backend/services/__init__.py)
- [backend/utils/cache.py](backend/utils/cache.py)

</details>



The Voicebox backend is a high-performance **FastAPI** application designed to orchestrate local inference for multiple Text-to-Speech (TTS) and Speech-to-Text (STT) engines. It manages the lifecycle of heavy machine learning models, handles concurrent generation requests via a serialized task queue, and provides a persistent storage layer for voice profiles and generation history. It is designed to run either as a standalone server or as a sidecar managed by the Tauri desktop application [backend/main.py:1-5]().

## Architecture Overview

The backend follows a service-oriented architecture where the FastAPI routes act as a thin interface over a dedicated service layer. This separation ensures that complex logic—such as GPU memory management and audio post-processing—is isolated from the HTTP request handling [backend/app.py:111-116]().

### System Map: Request to Code Entity
The following diagram maps high-level system components to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "API Layer (FastAPI)"
        A["app_factory [backend/app.py]"] --> B["register_routers [backend/routes/__init__.py]"]
        B --> C["Pydantic_Models [backend/models.py]"]
    end

    subgraph "Service Layer"
        B --> D["tts_service [backend/services/tts.py]"]
        B --> E["profile_service [backend/services/profiles.py]"]
        B --> F["task_queue [backend/services/task_queue.py]"]
        B --> LLM["llm_service [backend/services/llm.py]"]
    end

    subgraph "Infrastructure"
        D --> G["TTSBackend_Protocol [backend/backends/__init__.py]"]
        E --> H["SQLAlchemy_ORM [backend/database.py]"]
        F --> I["asyncio_worker_loop"]
    end

    subgraph "Storage Space"
        H --> J[("voicebox.db SQLite")]
        G --> K["HF_HUB_CACHE"]
        D --> L["generations_dir"]
        LLM --> M["llm_cache"]
    end
```
**Sources:** [backend/app.py:130-174](), [backend/main.py:38-45](), [backend/models.py:1-13]()

---

## Core Subsystems

### FastAPI Application and Routes
The application is initialized via a factory function `create_app` in `backend/app.py`. It includes comprehensive CORS configuration to support both local development and native Tauri environments [backend/app.py:177-181](). The server exposes a REST API surface for all core features including generation, profiles, and hardware management.

Key route modules include:
*   `generations`: Orchestrates TTS requests using `GenerationRequest` [backend/models.py:79-102]().
*   `profiles`: Manages voice identities via `VoiceProfileCreate` [backend/models.py:15-29]().
*   `models`: Handles HuggingFace model downloads and status monitoring [app/src/components/ServerSettings/ModelManagement.tsx:154-161]().
*   `health`: Provides detailed hardware telemetry and server status [backend/routes/health.py:56-191]().

For details, see [FastAPI Application and Routes](#4.1).

### Generation Service and Task Queue
To prevent VRAM exhaustion and race conditions on the GPU, Voicebox uses a serial asyncio task queue. All generation requests are wrapped in a task and executed one-by-one [backend/app.py:115-115](). The service supports real-time status updates and handles complex long-form text splitting with crossfading between chunks [backend/models.py:93-98]().

For details, see [Generation Service and Task Queue](#4.2).

### Voice Profile Service
Voice profiles are the central entity for managing "who" is speaking. This service manages the association between a profile and its reference audio samples, custom effects chains, and engine-specific metadata [backend/models.py:31-52](). It handles the logic for `cloned`, `preset`, and `designed` voice types [backend/models.py:23-23]().

For details, see [Voice Profile Service](#4.3).

### Database Layer
Voicebox uses **SQLAlchemy** with a SQLite backend for persistence [backend/main.py:38-45](). The schema includes models for voice profiles, generations, and story timelines. Database initialization and migrations are handled at startup [backend/main.py:38-38]().

For details, see [Database Layer](#4.4).

### Audio Utilities and Effects
The backend includes a robust audio processing pipeline. This includes:
*   **Preprocessing**: Resampling and normalizing reference audio for cloning [backend/backends/base.py:203-218]().
*   **Post-processing**: Applying user-defined `EffectConfig` chains (reverb, EQ, compression) to generated speech [backend/models.py:100-102]().
*   **Caching**: Aggressive caching of encoded voice prompts to speed up repeated generations [backend/utils/cache.py:77-93]().

For details, see [Audio Utilities and Effects Service](#4.5).

### MCP Server
Voicebox implements a **FastMCP** server mounted at `/mcp` [backend/app.py:170-171](). This allows external tools to consume Voicebox capabilities like `voicebox.speak` and `voicebox.transcribe`. It binds clients via `ClientIdMiddleware` [backend/app.py:168-168]().

For details, see [MCP Server](#4.6).

### LLM Service and Personality Engine
The backend integrates a local LLM (Qwen3) to handle personality-driven text rewriting and STT refinement [backend/models.py:185-191](). This service allows profiles to "compose" text in-character or "refine" messy transcripts into clean prose [app/src/lib/api/client.ts:142-146]().

For details, see [LLM Service and Personality Engine](#4.7).

---

## Hardware and Backend Detection

Voicebox automatically detects the best available hardware accelerator at runtime. It specifically handles environment configuration for AMD GPUs (ROCm) by detecting `gfx` versions via `rocminfo` to set `HSA_OVERRIDE_GFX_VERSION` where necessary [backend/app.py:45-94]().

### Backend Compatibility Matrix
| Platform | Detection Mechanism | Primary Device |
| :--- | :--- | :--- |
| **macOS (Apple Silicon)** | `backend_type == "mlx"` | Metal [backend/routes/health.py:112-113]() |
| **Windows / Linux (NVIDIA)** | `torch.cuda.is_available()` | CUDA [backend/routes/health.py:105-109]() |
| **Windows / Linux (AMD)** | `torch.version.hip` | ROCm [backend/routes/health.py:106-107]() |
| **Intel Arc** | `ipex.xpu.is_available()` | XPU [backend/routes/health.py:114-115]() |
| **Windows (Universal)** | `torch_directml` | DirectML [backend/routes/health.py:116-117]() |

**Sources:** [backend/app.py:45-105](), [backend/routes/health.py:62-118](), [backend/backends/base.py:80-126]()

---

## Data Management

The backend requires a data directory to store its SQLite database, generated audio files, and voice profile avatars. This path is configured via the `--data-dir` CLI argument [backend/main.py:28-32]().

```mermaid
graph LR
    subgraph "Data Directory [VOICEBOX_DATA_DIR]"
        DB["voicebox.db"]
        P["/profiles"]
        G["/generations"]
        C["/cache"]
        CAP["/captures"]
    end
    
    P --> P1["avatars/"]
    P --> P2["samples/"]
    G --> G1["*.wav"]
    C --> C1["*.prompt"]
    CAP --> CAP1["*.wav"]
```

| Component | Purpose |
| :--- | :--- |
| `voicebox.db` | Primary SQLite persistence [backend/main.py:38-38](). |
| `/profiles` | Storage for voice reference samples and profile avatars [backend/routes/health.py:202-202](). |
| `/generations` | Output directory for all synthesized audio [backend/routes/health.py:200-200](). |
| `/cache` | Persistent disk cache for encoded voice prompts [backend/utils/cache.py:92-93](). |
| `/captures` | Storage for system audio recordings and dictation [backend/routes/health.py:201-201](). |

**Sources:** [backend/main.py:28-37](), [backend/routes/health.py:199-204](), [backend/utils/cache.py:64-67]()

---

# Page: FastAPI Application and Routes

# FastAPI Application and Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app.py](backend/app.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/config.py](backend/config.py)
- [backend/routes/audio.py](backend/routes/audio.py)
- [backend/routes/effects.py](backend/routes/effects.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/routes/models.py](backend/routes/models.py)
- [backend/routes/transcription.py](backend/routes/transcription.py)
- [backend/services/export_import.py](backend/services/export_import.py)
- [backend/services/stories.py](backend/services/stories.py)
- [backend/services/versions.py](backend/services/versions.py)
- [backend/tests/test_audio_failed_generation.py](backend/tests/test_audio_failed_generation.py)
- [backend/tests/test_model_status_pending_downloads.py](backend/tests/test_model_status_pending_downloads.py)
- [backend/utils/cache.py](backend/utils/cache.py)
- [backend/utils/tasks.py](backend/utils/tasks.py)

</details>



The Voicebox backend is built on FastAPI, providing a high-performance REST API for speech synthesis, voice profile management, and audio processing. It serves as the orchestration layer between the React frontend and the underlying TTS engines, database, and task queue.

## Application Factory and Lifecycle

The FastAPI application is instantiated via a factory pattern in `backend/app.py` [backend/app.py:130-174](). This setup handles CORS configuration, router registration, and lifecycle events such as database initialization and Model Context Protocol (MCP) server mounting.

### Implementation Details
- **Entry Point**: The server is typically started via `uvicorn` using the re-exported `app` in `backend/main.py`.
- **CORS Configuration**: Supports local development (Vite), production Tauri schemes (`tauri://localhost`), and environment-defined origins via `VOICEBOX_CORS_ORIGINS` [backend/app.py:177-192]().
- **Startup Events**: The `voicebox_lifespan` context manager handles `_run_startup`, which initializes the SQLite database and configures data directories [backend/app.py:141-150]().
- **AMD GPU Optimization**: On startup, `backend/app.py` detects AMD hardware via `rocminfo` and automatically sets `HSA_OVERRIDE_GFX_VERSION` for RDNA 2 and older GPUs to ensure ROCm compatibility [backend/app.py:45-94]().
- **MCP Integration**: The application builds an MCP server and mounts it at `/mcp` [backend/app.py:138-140](). It uses `compose_lifespan` to ensure that FastMCP teardown occurs before the backend unloads models, preventing crashes during active requests [backend/app.py:152-158]().

### GPU Detection and Health Status
The health endpoint provides real-time status of the hardware acceleration backend [backend/routes/health.py:56-191]():
- **CUDA/ROCm**: Detected via `torch.cuda.is_available()`. It distinguishes ROCm via `torch.version.hip` [backend/routes/health.py:105-109]().
- **Apple Silicon**: Identifies `MPS` or `Metal` via MLX [backend/routes/health.py:110-113]().
- **Intel XPU**: Support for Intel GPUs via `intel_extension_for_pytorch` [backend/routes/health.py:68-80]().
- **DirectML**: Support for Windows-native GPU acceleration via `torch_directml` [backend/routes/health.py:82-94]().
- **Compatibility Checks**: For NVIDIA GPUs, it validates compute capability against the installed PyTorch build [backend/routes/health.py:97-100]().

Sources: [backend/app.py:45-174](), [backend/routes/health.py:56-191]()

## API Route Modules

The API is partitioned into specialized routers registered in `backend/app.py` via `register_routers` [backend/app.py:169]().

### 1. Generations (`/generate`)
Handles the core TTS pipeline. Requests are validated against `GenerationRequest`.
- **Data Flow**: `POST /generate` -> `history.create_generation` -> `enqueue_generation(run_generation(...))`.
- **Modes**: Supports `generate` (standard), `retry` (failed tasks), and `regenerate` (creates a new version/take).
- **Engine Resolution**: Logic in `_resolve_generation_engine` determines the engine based on request data or profile defaults.

### 2. History and Stories (`/history`, `/stories`)
- **History**: Paginated access to past generations with search and filtering. Supports ZIP export/import and favoriting.
- **Stories**: Manages multi-track timelines where generations are arranged as `StoryItem` entries. The `stories` service handles complex operations like building item details with version info [backend/services/stories.py:38-79](), listing stories with batch-fetched item counts [backend/services/stories.py:114-148](), and adding items to tracks [backend/services/stories.py:249-266]().

### 3. Models and Infrastructure (`/models`)
- **VRAM Management**: Endpoints to manually `load` or `unload` specific models to free system resources [backend/routes/models.py:50-90]().
- **Model Migration**: Orchestrates moving the HuggingFace cache directory to a new path (e.g., to a larger drive) with byte-level progress reporting via SSE [backend/routes/models.py:121-200]().
- **Progress Tracking**: Uses `get_progress_manager` to stream download and migration status to the frontend [backend/routes/models.py:93-110]().

### 4. Transcription and Audio (`/transcribe`, `/audio`)
- **Transcription**: Uses Whisper for speech-to-text. The router handles temporary file management [backend/routes/transcription.py:33-37](), re-encoding WebM/Opus to WAV for backend compatibility [backend/routes/transcription.py:53-55](), and background model downloads if the requested size is missing [backend/routes/transcription.py:68-89]().
- **Audio Utility**: Provides endpoints for loading, resampling, and serving generated audio files.

Sources: [backend/routes/models.py:50-200](), [backend/routes/transcription.py:19-106](), [backend/services/stories.py:38-266](), [backend/utils/progress.py:1-20]()

## System Architecture Diagrams

### Request Orchestration
This diagram bridges the "Natural Language Space" (User Intent) to "Code Entity Space" (Specific Functions/Routes).

Title: "Request to Generation Data Flow"
```mermaid
graph TD
    User["User clicks 'Generate'"] --> API["POST /generate"]
    API --> Route["backend.routes.generations:generate_speech"]
    Route --> Resolve["_resolve_generation_engine"]
    Route --> DB_Init["backend.services.history:create_generation"]
    Route --> Queue["backend.services.task_queue:enqueue_generation"]
    
    subgraph "Serial Task Queue"
        Queue --> Worker["backend.services.task_queue:_generation_worker"]
        Worker --> Orchestrator["backend.services.generation:run_generation"]
        Orchestrator --> Load["backend.backends:load_engine_model"]
        Orchestrator --> Prompt["backend.services.profiles:create_voice_prompt_for_profile"]
        Orchestrator --> Chunk["backend.utils.chunked_tts:generate_chunked"]
    end
    
    Chunk --> Save["backend.utils.audio:save_audio"]
    Save --> DB_Done["backend.services.history:update_generation_status"]
    Orchestrator --> MCP_Notify["backend.services.generation:_notify_speak_end"]
```
Sources: [backend/routes/generations.py:91-143](), [backend/services/task_queue.py:1-66]()

### Backend Component Relationships
Title: "FastAPI Application and Service Topology"
```mermaid
classDiagram
    class FastAPI_App {
        +create_app()
        +voicebox_lifespan()
    }
    class Generations_Route {
        +generate_speech()
        +retry_generation()
    }
    class Models_Route {
        +load_model()
        +migrate_models()
    }
    class Health_Route {
        +health()
        +filesystem_health()
    }
    class TaskManager {
        +start_generation()
        +complete_generation()
        +start_download()
    }
    class GenerationService {
        +run_generation()
    }
    class Transcription_Route {
        +transcribe_audio()
    }
    
    FastAPI_App --> Generations_Route : "registers"
    FastAPI_App --> Models_Route : "registers"
    FastAPI_App --> Health_Route : "registers"
    FastAPI_App --> Transcription_Route : "registers"
    Generations_Route --> TaskManager : "tracks"
    Transcription_Route --> TaskManager : "tracks downloads"
    Generations_Route --> GenerationService : "invokes via queue"
```
Sources: [backend/app.py:130-174](), [backend/utils/tasks.py:28-116](), [backend/routes/transcription.py:68-81]()

## Implementation Details: Task Tracking

The backend uses a `TaskManager` to track the lifecycle of active downloads and generations [backend/utils/tasks.py:28-116]().

- **Download Tracking**: Tracks `DownloadTask` objects containing `model_name`, `status`, and `error` states [backend/utils/tasks.py:11-18]().
- **Generation Tracking**: Tracks `GenerationTask` objects which include a `text_preview` and `started_at` timestamp [backend/utils/tasks.py:20-26]().
- **Serialization**: TTS inference is serialized to prevent GPU OOM. The `run_generation` orchestrator interacts with the `TaskManager` to mark tasks as started and completed.
- **Cleanup**: The `clear_all` method allows resetting the task state, useful during server reboots or fatal error recovery [backend/utils/tasks.py:92-95]().

## Voice Prompt Caching

To optimize performance, especially for engines like LuxTTS that require expensive prompt encoding, the backend implements a caching layer [backend/utils/cache.py:1-154]().

- **Cache Keys**: Generated using MD5 hashes of the reference audio bytes and the reference text [backend/utils/cache.py:25-44]().
- **Storage**: Prompts are stored in an in-memory `_memory_cache` and persisted to disk as `.prompt` files using `torch.save` [backend/utils/cache.py:77-93]().
- **Engine Usage**: `LuxTTSBackend` checks the cache before invoking `encode_prompt()` [backend/backends/luxtts_backend.py:119-138]().

Sources: [backend/utils/cache.py:1-154](), [backend/backends/luxtts_backend.py:119-138](), [backend/utils/tasks.py:1-116]()

---

# Page: Generation Service and Task Queue

# Generation Service and Task Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/routes/generations.py](backend/routes/generations.py)
- [backend/services/generation.py](backend/services/generation.py)
- [backend/services/task_queue.py](backend/services/task_queue.py)
- [backend/tests/test_audio_preprocess.py](backend/tests/test_audio_preprocess.py)
- [backend/tests/test_qwen_runaway_retry.py](backend/tests/test_qwen_runaway_retry.py)
- [backend/tests/test_task_queue_cancellation.py](backend/tests/test_task_queue_cancellation.py)
- [backend/utils/audio.py](backend/utils/audio.py)
- [backend/utils/chunked_tts.py](backend/utils/chunked_tts.py)
- [backend/utils/hf_progress.py](backend/utils/hf_progress.py)
- [backend/utils/progress.py](backend/utils/progress.py)
- [docs/content/docs/developer/tts-generation.mdx](docs/content/docs/developer/tts-generation.mdx)

</details>



The generation pipeline in Voicebox is responsible for transforming text into high-quality audio while managing hardware resource constraints. It employs a serial task queue to prevent GPU contention, a unified orchestration function to handle different generation modes (new, retry, regenerate), and a real-time status streaming system using Server-Sent Events (SSE).

## Generation Orchestration

The core logic for speech synthesis is centralized in the `run_generation` function. This function acts as the single entry point for background workers, coordinating model loading, voice prompt preparation, chunked inference, and audio post-processing [backend/services/generation.py:29-50]().

### Generation Modes
The pipeline supports three distinct operational modes defined in `backend/services/generation.py` [backend/services/generation.py:8-15]():

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| `generate` | Full pipeline: generates audio, saves a "clean" version, applies optional effects, and creates a "processed" version. | Standard user request. [backend/services/generation.py:103-111]() |
| `retry` | Re-runs a failed generation using the exact same seed. Skips effects and versioning. | Recovering from transient errors. [backend/services/generation.py:112-118]() |
| `regenerate` | Re-runs with `seed=None` to force variation. Saves the result as a new version with an incremented label (e.g., "take-2"). | User wants a different performance. [backend/services/generation.py:119-127]() |

Sources: [backend/services/generation.py:8-15](), [backend/services/generation.py:29-45]()

### Data Flow: Text to Audio
The orchestration follows a strict sequence to ensure consistency and performance:
1.  **Status Update**: Sets the database status to `loading_model` via `update_generation_status` [backend/services/generation.py:67]().
2.  **Model Prep**: Calls `load_engine_model` to ensure weights are in VRAM [backend/services/generation.py:69]().
3.  **Voice Prompt**: Fetches or generates the speaker embedding (voice prompt) via `create_voice_prompt_for_profile` [backend/services/generation.py:71-76]().
4.  **Inference**: Invokes `generate_chunked` which handles long-form text by splitting it at natural boundaries [backend/services/generation.py:94]().
5.  **Post-Processing**: Applies `normalize_audio` [backend/services/generation.py:98]() and optional DSP effects via `apply_effects` [backend/services/generation.py:208]().
6.  **Persistence**: Saves `.wav` files using `save_audio` [backend/utils/audio.py:67-110]() and updates the `Generation` and `GenerationVersion` tables [backend/services/generation.py:129-135]().

Sources: [backend/services/generation.py:58-135](), [backend/utils/audio.py:67-110]()

## Serial Task Queue

To prevent multiple TTS models from attempting to utilize the GPU simultaneously—which often leads to Out-of-Memory (OOM) errors or severe latency—Voicebox uses a serial `asyncio.Queue`.

### Queue Implementation
The `backend/services/task_queue.py` module manages a global `_generation_queue` [backend/services/task_queue.py:24](). A dedicated background worker, `_generation_worker`, pulls `GenerationJob` objects from this queue one at a time [backend/services/task_queue.py:39-42]().

```mermaid
graph TD
    subgraph "API Routes (backend/routes/generations.py)"
        POST["POST /generate"]
    end

    subgraph "Task Queue (backend/services/task_queue.py)"
        EQ["enqueue_generation()"]
        Q[("_generation_queue (asyncio.Queue)")]
        Worker["_generation_worker()"]
    end

    subgraph "Execution (backend/services/generation.py)"
        RG["run_generation()"]
    end

    POST -->|1. Create Job| EQ
    EQ -->|2. Push| Q
    Q -->|3. Pop| Worker
    Worker -->|4. Await| RG
    RG -->|5. Complete| Worker
```
Sources: [backend/services/task_queue.py:1-4](), [backend/services/task_queue.py:39-66](), [backend/routes/generations.py:126-143]()

### Cancellation Logic
The system allows users to cancel jobs that are either currently running or waiting in the queue.
-   **Queued**: If the `generation_id` is in `_queued_generation_ids`, it is moved to `_cancelled_generation_ids`. The worker will see this flag and skip the job when it reaches the front [backend/services/task_queue.py:112-115]().
-   **Running**: If the job is already executing, the worker retrieves the `asyncio.Task` from `_running_generation_tasks` and calls `.cancel()` [backend/services/task_queue.py:107-110]().

Sources: [backend/services/task_queue.py:105-117](), [backend/tests/test_task_queue_cancellation.py:9-55]()

## Chunking and Concatenation

For texts exceeding `DEFAULT_MAX_CHUNK_CHARS` (800 characters), the system employs `generate_chunked` to ensure stable prosody and avoid engine limits [backend/utils/chunked_tts.py:206-217]().

1.  **Splitting**: `split_text_into_chunks` uses regex to find the last sentence-ending punctuation (`.!?`) or clause boundary (`;:,—`) that is not inside an abbreviation (e.g., "Mr.") or a paralinguistic tag (e.g., "[laugh]") [backend/utils/chunked_tts.py:63-106]().
2.  **Synthesis**: Each chunk is generated independently by the `TTSBackend.generate()` interface [backend/utils/chunked_tts.py:230-240]().
3.  **Crossfading**: Audio chunks are joined using `concatenate_audio_chunks`, which applies a linear crossfade (default 50ms) to prevent audible clicks at the boundaries [backend/utils/chunked_tts.py:174-203]().
4.  **Runaway Detection**: For specific engines (like Qwen on MLX), the system uses `has_tts_runaway` to detect if the model missed an EOS token and started hallucinating noise after a long silence [backend/utils/audio.py:113-147](). If detected, it retries the chunk at a smaller size [backend/utils/chunked_tts.py:242-262]().

Sources: [backend/utils/chunked_tts.py:22-106](), [backend/utils/chunked_tts.py:174-203](), [backend/utils/audio.py:113-147](), [backend/tests/test_qwen_runaway_retry.py:58-88]()

## Progress Monitoring and SSE

Voicebox provides real-time feedback for model downloads and generation status via Server-Sent Events (SSE).

### Progress Tracking
The `ProgressManager` in `backend/utils/progress.py` aggregates updates from various sources and throttles them [backend/utils/progress.py:13-30](). Updates are only sent if:
-   The status is `complete` or `error` [backend/utils/progress.py:125]().
-   At least 0.5 seconds have passed since the last update [backend/utils/progress.py:20, 126]().
-   The progress percentage has changed by at least 1.0% [backend/utils/progress.py:21, 127]().

Sources: [backend/utils/progress.py:13-30](), [backend/utils/progress.py:120-131]()

### Code Entity Mapping: Progress Flow
The following diagram maps the progress tracking logic from the interceptors to the SSE stream.

```mermaid
graph LR
    subgraph "Interceptors (backend/utils/hf_progress.py)"
        Tqdm["TrackedTqdm (Subclass)"]
        HFPT["HFProgressTracker"]
    end

    subgraph "Management (backend/utils/progress.py)"
        PM["ProgressManager"]
        Queue["asyncio.Queue (Listeners)"]
    end

    subgraph "API (backend/routes/models.py)"
        SSE["GET /models/progress/{model_name}"]
    end

    Tqdm -->|1. update()| HFPT
    HFPT -->|2. progress_callback| PM
    PM -->|3. _notify_listeners_threadsafe| Queue
    Queue -->|4. StreamingResponse| SSE
```
Sources: [backend/utils/hf_progress.py:35-156](), [backend/utils/progress.py:64-110](), [backend/utils/progress.py:35-62]()

### Task Manager
The `TaskManager` in `backend/utils/tasks.py` tracks high-level operation lifecycles (e.g., `start_generation`, `complete_generation`), providing a snapshot of active server work [backend/utils/tasks.py:67-73](). It uses an internal `_tasks` dictionary to maintain state for every `task_id` [backend/utils/tasks.py:28-33]().

Sources: [backend/utils/tasks.py:28-33](), [backend/utils/tasks.py:67-73]()

---

# Page: Voice Profile Service

# Voice Profile Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/Generation/EngineModelSelector.tsx](app/src/components/Generation/EngineModelSelector.tsx)
- [app/src/lib/hooks/useHistory.ts](app/src/lib/hooks/useHistory.ts)
- [app/src/lib/hooks/useProfiles.ts](app/src/lib/hooks/useProfiles.ts)
- [backend/database/migrations.py](backend/database/migrations.py)
- [backend/database/seed.py](backend/database/seed.py)
- [backend/routes/history.py](backend/routes/history.py)
- [backend/routes/profiles.py](backend/routes/profiles.py)
- [backend/services/history.py](backend/services/history.py)
- [backend/services/profiles.py](backend/services/profiles.py)
- [docs/content/docs/developer/voice-profiles.mdx](docs/content/docs/developer/voice-profiles.mdx)
- [docs/content/docs/overview/creating-voice-profiles.mdx](docs/content/docs/overview/creating-voice-profiles.mdx)
- [docs/content/docs/overview/preset-voices.mdx](docs/content/docs/overview/preset-voices.mdx)
- [docs/content/docs/overview/voice-cloning.mdx](docs/content/docs/overview/voice-cloning.mdx)
- [tauri/src-tauri/Entitlements.plist](tauri/src-tauri/Entitlements.plist)

</details>



The Voice Profile Service manages the identity, reference audio, and engine-specific configuration for speech generation. It provides a CRUD interface for voice identities, handles the storage and validation of reference audio samples, and orchestrates the import/export of portable profile archives.

## Profile Architecture and Types

Voicebox categorizes profiles into three distinct types, each with specific data requirements and engine compatibility constraints [backend/services/profiles.py:87-111]().

| Voice Type | Description | Key Fields | Compatible Engines |
|:---|:---|:---|:---|
| `cloned` | Zero-shot cloning using reference audio samples. | `samples` | Qwen, LuxTTS, Chatterbox, TADA [backend/services/profiles.py:27]() |
| `preset` | Fixed voices built into specific engine binaries. | `preset_engine`, `preset_voice_id` | Kokoro, Qwen CustomVoice [backend/services/profiles.py:65-76]() |
| `designed` | AI-generated voices based on text descriptions. | `design_prompt` | (In Development) [backend/services/profiles.py:98-103]() |

### Engine Compatibility Validation
The service enforces strict validation between profiles and TTS engines. For example, a `preset` profile created for the Kokoro engine cannot be used with the Qwen engine [backend/services/profiles.py:114-126](). In the frontend, the `EngineModelSelector` filters available engines based on the `isProfileCompatibleWithEngine` check, ensuring users only select backends that support the profile's `voice_type` [app/src/components/Generation/EngineModelSelector.tsx:48-51, 162-170]().

## Profile Management Flow

The backend utilizes a service-based architecture where `backend/routes/profiles.py` handles HTTP concerns and `backend/services/profiles.py` contains the core business logic.

### Data Flow: Profile Creation and Sampling
The following diagram illustrates the relationship between API routes, service functions, and the underlying database models.

**Profile Data Flow Diagram**
```mermaid
graph TD
    subgraph "Routes [backend/routes/profiles.py]"
        R_Create["create_profile POST"]
        R_Sample["add_profile_sample POST"]
    end

    subgraph "Services [backend/services/profiles.py]"
        S_Create["create_profile()"]
        S_Sample["add_profile_sample()"]
        S_Validate["_validate_profile_fields()"]
    end

    subgraph "Database [backend/database/models.py]"
        DB_Profile[("DBVoiceProfile")]
        DB_Sample[("DBProfileSample")]
    end

    subgraph "Filesystem [backend/config.py]"
        FS_Profiles["/profiles/{profile_id}/"]
    end

    R_Create --> S_Create
    S_Create --> S_Validate
    S_Create --> DB_Profile
    S_Create --> FS_Profiles

    R_Sample --> S_Sample
    S_Sample --> DB_Sample
    S_Sample --> FS_Profiles
```
Sources: [backend/routes/profiles.py:25-37](), [backend/services/profiles.py:138-197](), [backend/services/profiles.py:200-205]()

## Sample Management and Audio Processing

When a user uploads a reference sample for a `cloned` profile, the system performs several validation and normalization steps:

1.  **File Size/Type Check**: The route enforces a 50MB limit and validates audio extensions (`.wav`, `.mp3`, `.m4a`, etc.) [backend/routes/profiles.py:149-163]().
2.  **Reference Text**: Every sample must be accompanied by a transcript of the audio, which is stored in `DBProfileSample.reference_text` [backend/services/profiles.py:203, 212]().
3.  **Storage**: Audio files are stored in the profiles directory, resolved via `config.get_profiles_dir()` [backend/services/profiles.py:194-195]().
4.  **Path Resolution**: The database stores paths relative to the `data` directory to ensure portability across different installation paths [backend/database/migrations.py:46]().

## ZIP Import and Export

Voicebox supports a custom `.voicebox.zip` format for sharing voice profiles. This is handled by the `export_import` service.

### Archive Structure
The ZIP archive contains:
*   `manifest.json`: Profile metadata (name, description, language).
*   `samples.json`: Mapping of audio filenames to their reference transcripts.
*   `samples/`: Directory containing the raw audio files.
*   `avatar.*`: Optional profile picture.

### Import Logic
During import, the service checks for name collisions in the database. If a profile with the same name exists, it raises a `ValueError` to prompt the user for a different name [backend/services/profiles.py:155-157]().

**Import Logic Flow**
```mermaid
sequenceDiagram
    participant U as "User"
    participant R as "backend/routes/profiles.py"
    participant EI as "backend/services/export_import.py"
    participant DB as "SQLite DB"

    U->>R: "POST /profiles/import"
    R->>EI: "import_profile_from_zip(content)"
    EI->>EI: "Parse manifest.json"
    EI->>DB: "Check for name collisions"
    EI->>DB: "create_profile()"
    loop "For each sample in samples.json"
        EI->>EI: "Extract audio file"
        EI->>DB: "add_profile_sample()"
    end
    EI-->>R: "VoiceProfileResponse"
    R-->>U: "200 OK"
```
Sources: [backend/routes/profiles.py:45-67](), [backend/services/profiles.py:138-157]()

## Database Schema and Migrations

Profiles are stored in the `profiles` table. The schema has evolved to support different voice types and engine-specific defaults.

### Table: profiles
| Column | Type | Description |
|:---|:---|:---|
| `id` | VARCHAR (PK) | UUID of the profile. |
| `voice_type` | VARCHAR | 'cloned', 'preset', or 'designed' [backend/database/migrations.py:151](). |
| `preset_engine` | VARCHAR | The engine ID (e.g., 'kokoro') for preset voices [backend/database/migrations.py:153](). |
| `preset_voice_id` | VARCHAR | The specific voice ID within the preset engine [backend/database/migrations.py:155](). |
| `default_engine` | VARCHAR | Preferred engine for this profile [backend/database/migrations.py:159](). |
| `effects_chain` | TEXT | JSON string of default audio effects [backend/services/profiles.py:37-44](). |
| `personality` | TEXT | Natural language description of the voice's persona [backend/database/migrations.py:161](). |

Migrations are handled idempotently on startup by `backend/database/migrations.py`. The `_migrate_profiles` function checks for column existence before adding new fields like `voice_type`, `preset_engine`, and `design_prompt` [backend/database/migrations.py:141-161]().

Sources: [backend/database/migrations.py:141-161](), [backend/services/profiles.py:30-62](), [docs/content/docs/developer/voice-profiles.mdx:27-49]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/Generation/EngineModelSelector.tsx](app/src/components/Generation/EngineModelSelector.tsx)
- [app/src/components/ServerTab/CloudSection.tsx](app/src/components/ServerTab/CloudSection.tsx)
- [app/src/components/ServerTab/GeneralPage.tsx](app/src/components/ServerTab/GeneralPage.tsx)
- [backend/database/__init__.py](backend/database/__init__.py)
- [backend/database/migrations.py](backend/database/migrations.py)
- [backend/database/models.py](backend/database/models.py)
- [backend/database/seed.py](backend/database/seed.py)
- [backend/routes/__init__.py](backend/routes/__init__.py)
- [backend/routes/cloud.py](backend/routes/cloud.py)
- [backend/routes/profiles.py](backend/routes/profiles.py)
- [backend/services/cloud.py](backend/services/cloud.py)
- [backend/services/profiles.py](backend/services/profiles.py)

</details>



The Database Layer in Voicebox is built on **SQLAlchemy ORM** with a **SQLite** backend, designed for single-user desktop environments. It manages the persistence of voice identities, generation history, multi-track story compositions, audio processing presets, and cloud synchronization settings.

## Architecture Overview

Voicebox uses a centralized database file `voicebox.db` located within the user's data directory [backend/database/session.py:27](). The system bypasses traditional migration tools like Alembic in favor of a custom, idempotent migration framework designed to survive PyInstaller bundling and ensure reliability across schema changes [backend/database/migrations.py:3-11]().

### Data Flow: Code to Persistence

The following diagram illustrates how high-level application concepts map to the underlying SQLAlchemy models and storage.

**Entity Mapping: Application Space to Code Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserVoice["Voice Identity"]
        AudioClip["Audio Generation"]
        Project["Story / Project"]
        FX["Effect Chain"]
        VirtualCable["Audio Channel"]
        CloudSync["Cloud Sync Settings"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        VoiceProfile["VoiceProfile"]
        Generation["Generation"]
        GenVersion["GenerationVersion"]
        Story["Story"]
        StoryItem["StoryItem"]
        EffectPreset["EffectPreset"]
        AudioChannel["AudioChannel"]
        CloudSettings["CloudSettings"]
    end

    subgraph "Storage Layer"
        SQLiteDB[("voicebox.db")]
        Filesystem["Local Filesystem (data/)"]
    end

    UserVoice --> VoiceProfile
    AudioClip --> Generation
    AudioClip --> GenVersion
    Project --> Story
    Project --> StoryItem
    FX --> EffectPreset
    VirtualCable --> AudioChannel
    CloudSync --> CloudSettings

    VoiceProfile -.-> SQLiteDB
    Generation -.-> SQLiteDB
    Story -.-> SQLiteDB
    AudioChannel -.-> SQLiteDB
    CloudSettings -.-> SQLiteDB
    
    Generation -.-> Filesystem
    VoiceProfile -.-> Filesystem
```
Sources: [backend/database/models.py:17-184](), [backend/database/migrations.py:1-18](), [backend/database/__init__.py:8-26]()

## SQLAlchemy Models

The core schema is defined using SQLAlchemy's declarative base [backend/database/models.py:14](). Most models use UUID strings as primary keys for easy portability and export/import [backend/database/models.py:28,56,67]().

| Model | Description | Key Attributes |
| :--- | :--- | :--- |
| `VoiceProfile` | Represents a voice identity (cloned, preset, or designed). | `id`, `name`, `voice_type`, `preset_engine`, `effects_chain`, `personality` [backend/database/models.py:17-49]() |
| `ProfileSample` | Reference audio used for zero-shot cloning. | `profile_id`, `audio_path`, `reference_text` [backend/database/models.py:51-60]() |
| `Generation` | Metadata for a TTS request. | `text`, `engine`, `model_size`, `status`, `duration`, `source` [backend/database/models.py:62-86]() |
| `GenerationVersion` | Specific audio output (original or processed). | `generation_id`, `audio_path`, `effects_chain`, `is_default` [backend/database/models.py:129-142]() |
| `Story` | A container for multi-track audio compositions. | `name`, `description` [backend/database/models.py:88-97]() |
| `StoryItem` | An instance of a generation placed on a timeline. | `story_id`, `start_time_ms`, `track`, `trim_start_ms`, `volume` [backend/database/models.py:100-115]() |
| `EffectPreset` | Saved configurations for the FX chain. | `name`, `effects_chain`, `is_builtin`, `sort_order` [backend/database/models.py:144-156]() |
| `AudioChannel` | Virtual output routing configuration (bus). | `id`, `name`, `is_default` [backend/database/models.py:158-167]() |
| `CloudSettings` | Voicebox Cloud API keys and device metadata. | `api_key`, `device_name`, `account_user_id` [backend/database/models.py:214-224]() |

Sources: [backend/database/models.py:17-224](), [backend/database/__init__.py:8-26]()

## Idempotent Migration Framework

Voicebox implements a lightweight migration system in `backend/database/migrations.py`. This system runs on every startup and is safe to call repeatedly [backend/database/migrations.py:34-35]().

1.  **Inspection**: Uses `sqlalchemy.inspect` to read the current schema [backend/database/migrations.py:36]().
2.  **Existence Checks**: Functions like `_get_columns` check if a column exists before attempting to act [backend/database/migrations.py:51-52]().
3.  **Table Recreation**: Since SQLite lacks `DROP COLUMN` support, the framework recreates tables (e.g., `story_items_new`) to remove columns while preserving data [backend/database/migrations.py:98-122]().
4.  **Complex Migrations**: Handles data transformations, such as converting `story_items` from position-based ordering to absolute `start_time_ms` timecodes [backend/database/migrations.py:72-96]().

### Migration Logic Flow
```mermaid
flowchart TD
    Start["app.py: startup_event"] --> RunMig["run_migrations(engine)"]
    RunMig --> Inspect["Inspector: get_table_names()"]
    
    subgraph "Per-Table Migrations"
        SCheck["_migrate_story_items()"]
        PCheck["_migrate_profiles()"]
        GCheck["_migrate_generations()"]
        CCheck["_migrate_capture_settings()"]
        MCheck["_migrate_mcp_bindings()"]
    end
    
    Inspect --> SCheck
    SCheck --> PCheck
    PCheck --> GCheck
    GCheck --> CCheck
    CCheck --> MCheck
    
    SCheck --> PosExist{"Column 'position' exists?"}
    PosExist -- Yes --> CalcTime["Calculate start_time_ms from duration"]
    CalcTime --> RecreateTable["Create story_items_new & Copy Data"]
    RecreateTable --> Rename["Drop old & Rename new"]
    PosExist -- No --> AddCol["_add_column() -> ALTER TABLE"]
```
Sources: [backend/database/migrations.py:34-47](), [backend/database/migrations.py:72-128]()

## Seed and Backfill System

The seeding system ensures the database is populated with necessary defaults and handles data consistency after schema changes.

*   **Built-in Presets**: `seed_builtin_presets` populates the `EffectPreset` table with standard audio effects (e.g., "Telephone", "Radio") [backend/database/seed.py:50-71]().
*   **Version Backfills**: `backfill_generation_versions` creates "clean" `GenerationVersion` entries for legacy `Generation` records that predate the versions feature [backend/database/seed.py:12-48]().

Sources: [backend/database/seed.py:1-74]()

## Cloud Settings and Sync

The `CloudSettings` model is a singleton row (ID 1) used to manage the device's connection to Voicebox Cloud [backend/services/cloud.py:30, 127]().

*   **Login Flow**: The `start_login` function mints a secure `state` and opens the browser to the cloud authorize page [backend/services/cloud.py:61-79]().
*   **Callback Handling**: `handle_callback` exchanges a one-time code for a `voicebox_...` API key, verifies it against the Cloud API, and stores it in the `CloudSettings` table [backend/services/cloud.py:82-123]().
*   **Status Management**: `get_status` returns a masked view of the connection (prefix only) to the frontend [backend/services/cloud.py:153-166]().

Sources: [backend/services/cloud.py:1-184](), [backend/routes/cloud.py:1-76]()

## Voice Profile and Sample Management

Voice profiles are managed through `backend/services/profiles.py`. This layer handles validation of voice types (`cloned`, `preset`, `designed`) and their compatibility with specific TTS engines [backend/services/profiles.py:114-136]().

*   **Profile Creation**: `create_profile` validates that profile names are unique and ensures metadata matches the selected `voice_type` [backend/services/profiles.py:138-197]().
*   **Sample Handling**: `add_profile_sample` processes uploaded audio, saves it to the profile directory, and records metadata in the `ProfileSample` table [backend/services/profiles.py:200-244]().
*   **Compatibility**: The `isProfileCompatibleWithEngine` function in the frontend [app/src/components/Generation/EngineModelSelector.tsx:162-170]() mirrors backend logic to restrict engine selection based on whether a profile is a preset or cloned.

Sources: [backend/services/profiles.py:1-244](), [app/src/components/Generation/EngineModelSelector.tsx:162-170]()

---

# Page: Audio Utilities and Effects Service

# Audio Utilities and Effects Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/config.py](backend/config.py)
- [backend/routes/audio.py](backend/routes/audio.py)
- [backend/routes/effects.py](backend/routes/effects.py)
- [backend/routes/generations.py](backend/routes/generations.py)
- [backend/services/effects.py](backend/services/effects.py)
- [backend/services/export_import.py](backend/services/export_import.py)
- [backend/services/generation.py](backend/services/generation.py)
- [backend/services/stories.py](backend/services/stories.py)
- [backend/services/versions.py](backend/services/versions.py)
- [backend/tests/test_audio_failed_generation.py](backend/tests/test_audio_failed_generation.py)
- [backend/tests/test_audio_preprocess.py](backend/tests/test_audio_preprocess.py)
- [backend/tests/test_qwen_runaway_retry.py](backend/tests/test_qwen_runaway_retry.py)
- [backend/utils/audio.py](backend/utils/audio.py)
- [backend/utils/chunked_tts.py](backend/utils/chunked_tts.py)
- [docs/content/docs/developer/tts-generation.mdx](docs/content/docs/developer/tts-generation.mdx)

</details>



The Audio Utilities and Effects Service provides the foundational logic for audio manipulation, post-processing, and versioning within Voicebox. It encompasses low-level signal processing (normalization, trimming, resampling), the application of complex VST-like effects chains via the `pedalboard` library, and a versioning system that tracks different iterations of a single TTS generation.

## Audio Processing Utilities

The `backend/utils/audio.py` module contains standalone functions for preparing audio for TTS engines (reference audio) and cleaning up raw output from those engines.

### Reference Audio Preprocessing
Before a voice sample is used for cloning, it undergoes a cleaning pipeline to ensure engine compatibility and prevent artifacts like clipping or DC offset.

| Function | Purpose | Key Operations |
| :--- | :--- | :--- |
| `preprocess_reference_audio` | Cleans user-uploaded samples | DC offset removal, peak capping at 0.95, silence trimming with 100ms padding [backend/utils/audio.py:202-236](). |
| `normalize_audio` | Standardizes loudness | Calculates RMS, applies gain to reach target dB (default -20dB), and clips peaks at 0.85 [backend/utils/audio.py:11-44](). |
| `load_audio` | Robust loading | Uses `librosa` to load and resample to a target rate (default 24kHz) [backend/utils/audio.py:47-64](). |
| `save_audio` | Atomic disk write | Writes to a `.tmp` file and renames to prevent partial file corruption [backend/utils/audio.py:67-110](). |
| `validate_and_load_reference_audio` | Validation wrapper | Checks for minimum duration (0.5s) and silence before accepting a sample [backend/utils/audio.py:255-300](). |

### TTS Output Trimming and Chunking
TTS models, particularly the Chatterbox and Qwen-based variants, can produce "hallucinations" (low-level noise or repeats) after the intended speech ends or during long internal pauses.

*   **Trimming**: The `trim_tts_output` function analyzes RMS energy in 20ms frames. It cuts the audio if an internal silence gap exceeds `max_internal_silence_ms` (default 1000ms) and applies a cosine fade-out to the tail [backend/utils/audio.py:150-236]().
*   **Runaway Detection**: The `has_tts_runaway` function detects speech followed by long silence and then more output, a signal that a model missed its End-of-Sentence (EOS) token [backend/utils/audio.py:113-147]().
*   **Chunking**: For long text, `backend/utils/chunked_tts.py` provides `split_text_into_chunks` to divide text at sentence boundaries [backend/utils/chunked_tts.py:63-106](). These chunks are generated independently and merged using `concatenate_audio_chunks`, which applies a crossfade (default 50ms) to eliminate clicks [backend/utils/chunked_tts.py:174-203]().

**Reference Audio Flow**
```mermaid
graph TD
    UserFile["User Audio File"] --> load_audio["load_audio()"]
    load_audio --> preprocess["preprocess_reference_audio()"]
    subgraph "Preprocessing Steps (backend/utils/audio.py)"
        preprocess --> DC["Remove DC Offset"]
        DC --> Trim["Trim Silence (top_db=40)"]
        Trim --> Peak["Cap Peak (0.95)"]
        Peak --> Pad["Add 100ms Edge Padding"]
    end
    Pad --> Save["save_audio()"]
    Save --> DB["Store in ProfileSample Table"]
```
Sources: [backend/utils/audio.py:11-44](), [backend/utils/audio.py:67-110](), [backend/utils/audio.py:113-147](), [backend/utils/audio.py:150-236](), [backend/utils/chunked_tts.py:63-106](), [backend/utils/chunked_tts.py:174-203](), [backend/tests/test_audio_preprocess.py:32-68]().

---

## Effects Service

The Effects Service manages the application of post-processing chains to generated audio. It allows users to define "Presets" (collections of effects like Reverb, Chorus, and Compression) and apply them to generations.

### Implementation Details
The system uses the `pedalboard` library to apply effects. Chains are stored as JSON lists of `EffectConfig` objects in the database [backend/services/effects.py:20-30]().

*   **Previewing**: The `preview_effects` route allows real-time streaming of processed audio. It loads the "clean" version of a generation, applies the chain in memory, and returns a `StreamingResponse` [backend/routes/effects.py:18-63]().
*   **Presets**: Managed via `backend/services/effects.py`. The system distinguishes between `is_builtin` presets and user-created ones. Users cannot modify or delete built-in presets [backend/services/effects.py:90-91]().

### Unified Generation Entry Point
The `run_generation` function in `backend/services/generation.py` orchestrates the entire pipeline. It handles model loading, voice prompt creation, chunked inference, and post-processing [backend/services/generation.py:29-158]().

**Effect Application Logic**
```mermaid
sequenceDiagram
    participant UI as "EffectsTab (React)"
    participant Route as "backend/routes/effects.py"
    participant Svc as "backend/services/versions.py"
    participant Util as "backend/utils/effects.py"

    UI->>Route: "POST /effects/preview/{generation_id}"
    Route->>Util: "validate_effects_chain()"
    Route->>Svc: "list_versions()"
    Route->>Util: "apply_effects(audio, sample_rate, chain_dicts)"
    Util-->>Route: "Processed np.ndarray"
    Route-->>UI: "StreamingResponse (audio/wav)"
```
Sources: [backend/services/effects.py:55-82](), [backend/services/generation.py:29-158](), [backend/services/generation.py:175-214](), [backend/utils/effects.py:39-147]().

---

## Generation Versioning

Voicebox implements a non-destructive editing model. Every generation starts with an "original" version. Any time a user applies an effects chain or regenerates, new `GenerationVersion` entries are created.

### Version Management Logic
Managed in `backend/services/versions.py`, the system tracks iterations and default states.

*   **Default Version**: The version played when clicking "Play" in history. It is tracked by the `is_default` flag and mirrored in the `audio_path` of the parent `Generation` record [backend/services/versions.py:112-117]().
*   **Regeneration**: The `regenerate` mode creates a new version with an auto-incremented "take-N" label, allowing users to explore variations without losing previous results [backend/services/generation.py:119-127]().
*   **Cleanup**: Deleting a generation ensures all associated `.wav` files for every version are unlinked from the filesystem [backend/services/versions.py:187-204]().

### Entity Relationship: Generations and Versions
```mermaid
classDiagram
    class DBGeneration["backend/database.py: Generation"] {
        +String id
        +String audio_path
        +String text
        +String status
        +String engine
    }
    class DBGenerationVersion["backend/database.py: GenerationVersion"] {
        +String id
        +String generation_id
        +String audio_path
        +String label
        +String effects_chain
        +Boolean is_default
    }
    DBGeneration "1" -- "*" DBGenerationVersion : "referenced by generation_id"
```
Sources: [backend/services/versions.py:8-40](), [backend/services/versions.py:82-119](), [backend/services/generation.py:119-127](), [backend/services/history.py:33-34]().

---

## Story Integration

The `backend/services/stories.py` module utilizes these utilities to manage the multi-track timeline.

### Audio Resolution in Stories
The function `_build_item_detail` resolves the correct audio file for a timeline item [backend/services/stories.py:38-44](). If a specific `version_id` is assigned to the story item, it fetches that version's audio; otherwise, it falls back to the generation's primary `audio_path` [backend/services/stories.py:48-53]().

### Audio File Serving
Audio is served via `backend/routes/audio.py`. The `_audio_media_type` helper derives the Content-Type from the file extension to support various imported formats (.mp3, .m4a, .ogg) [backend/routes/audio.py:17-24]().

*   **Failed Generations**: `config.resolve_storage_path` returns `None` for empty paths, ensuring that failed generations result in a clean 404 error instead of a server crash [backend/config.py:77-105](), [backend/routes/audio.py:54-61]().
*   **Samples**: The `get_sample_audio` route serves reference audio used in voice profiles [backend/routes/audio.py:70-87]().

Sources: [backend/services/stories.py:38-78](), [backend/routes/audio.py:17-24](), [backend/routes/audio.py:27-44](), [backend/routes/audio.py:47-67](), [backend/config.py:77-105]().

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-tts-engine/SKILL.md](.agents/skills/add-tts-engine/SKILL.md)
- [backend/app.py](backend/app.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/hume_backend.py](backend/backends/hume_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/mcp_server/tools.py](backend/mcp_server/tools.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/tests/test_hume_encode_inference_mode.py](backend/tests/test_hume_encode_inference_mode.py)
- [backend/tests/test_mcp_speak.py](backend/tests/test_mcp_speak.py)
- [backend/utils/cache.py](backend/utils/cache.py)
- [backend/utils/dac_shim.py](backend/utils/dac_shim.py)
- [docs/content/docs/developer/tts-engines.mdx](docs/content/docs/developer/tts-engines.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)

</details>



The Voicebox backend includes a Model Context Protocol (MCP) server implemented via the `FastMCP` framework [backend/app.py:132-140](). This server allows local AI agents (such as Claude Desktop, Cursor, or other MCP-compatible clients) to interact directly with Voicebox's speech generation and transcription capabilities.

The MCP server is mounted at the `/mcp` path of the FastAPI application and supports both standard tool execution and a pub/sub event system for real-time UI updates [backend/app.py:170-171]().

## Architecture and Integration

The MCP server acts as a bridge between external LLM agents and the internal Voicebox service layer. It is integrated into the FastAPI application lifecycle using a composed lifespan to ensure that the MCP session manager runs within the parent ASGI lifespan [backend/app.py:142-158]().

### Client Binding and Context
To support multi-client environments, the MCP server utilizes a client binding mechanism via the `ClientIdMiddleware` and the `X-Voicebox-Client-Id` header [backend/app.py:133-168](). This allows users to pin specific agents (e.g., Claude Code, Cursor) to specific voice profiles. These bindings are managed in the **Settings → MCP** (`MCPPage`) UI.

### System Data Flow

The following diagram illustrates how an external MCP client triggers actions within the Voicebox backend.

**MCP Tool Execution Flow**
```mermaid
graph TD
    subgraph "MCP_Client_Space" ["MCP Client Space"]
        A["MCP Client (e.g. Claude Code)"]
    end

    subgraph "Voicebox_Backend" ["Voicebox Backend (FastAPI + FastMCP)"]
        B["FastMCP Server (/mcp)"]
        C["ClientIdMiddleware (X-Voicebox-Client-Id)"]
        D["Tool Dispatcher (backend/mcp_server/tools.py)"]
        E["Generation Service (generate_speech)"]
        F["Transcription Service"]
    end

    subgraph "Output_and_UI" ["Output and UI"]
        G["Audio Output (cpal)"]
        H["Pill Overlay (CapturePill)"]
    end

    A -- "Call voicebox.speak (HTTP/SSE)" --> B
    B --> C
    C --> D
    D -- "generate_speech()" --> E
    E -- "SSE Event Stream" --> H
    E -- "PCM Data" --> G
    A -- "Call voicebox.transcribe" --> B
    B --> F
```
Sources: [backend/app.py:130-171](), [backend/mcp_server/tools.py:1-50](), [backend/routes/generations.py:1-50]()

## Available Tools

The server exposes four primary tools to the Model Context Protocol [backend/mcp_server/tools.py:1-100]():

| Tool Name | Description | Key Implementation |
| :--- | :--- | :--- |
| `voicebox.speak` | Generates speech from text using a specific profile. Supports `personality: true` and explicit `model_size`. | `_speak` in `backend/mcp_server/tools.py` calls `generate_speech`. |
| `voicebox.transcribe` | Whisper transcription of a base64 blob or an absolute local path. | `_transcribe` in `backend/mcp_server/tools.py`. |
| `voicebox.list_profiles` | Returns a list of available voice identities (cloned + preset). | `_list_profiles` in `backend/mcp_server/tools.py`. |
| `voicebox.list_captures` | Retrieves history of recent system audio captures and transcripts. | `_list_captures` in `backend/mcp_server/tools.py`. |

### Tool Implementation Details

*   **`voicebox.speak`**: Triggers the standard generation pipeline. It supports an optional `personality` flag which, if true, runs the input through the local LLM personality engine. It also accepts a `model_size` parameter (e.g., "1.7B", "0.6B") which is forwarded to the `GenerationRequest` [backend/tests/test_mcp_speak.py:46-58]().
*   **`voicebox.transcribe`**: Processes audio input. Path-based transcription is typically restricted to local callers to prevent unauthenticated file access.
*   **Profile Resolution Precedence**: When `speak` is called without an explicit profile, resolution follows this order: Explicit `profile_id` arg → Per-client binding (`X-Voicebox-Client-Id`) → Global default playback voice.

## Pub/Sub Events and The Pill Overlay

Agent-initiated speech surfaces a floating on-screen "Pill" overlay. This ensures transparency, as silent background TTS is considered a trust hazard. The system uses a `publish` mechanism to broadcast events to the UI [backend/tests/test_mcp_speak.py:41-41]().

The Pill overlay transitions through states such as `speaking` or `transcribing`. When an MCP `speak` command starts, a `speak-start` event is published to the internal event bus.

**Entity Mapping: MCP to Code**
```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        NL1["'Speak this text as Morgan'"]
        NL2["'What are my recent captures?'"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        direction TB
        E1["voicebox.speak (MCP Tool)"]
        E2["voicebox.list_captures (MCP Tool)"]
        E3["ClientIdMiddleware (backend/mcp_server/context.py)"]
        E4["CapturePill (Frontend Component)"]
        E5["generate_speech (backend/routes/generations.py)"]
    end

    NL1 --> E1
    E1 --> E3
    E3 --> E5
    E5 --> E4
    NL2 --> E2
```
Sources: [backend/app.py:168-170](), [backend/mcp_server/tools.py:47-56](), [backend/tests/test_mcp_speak.py:14-42]()

## Binary Distribution (The Stdio Shim)

While the primary transport is HTTP/SSE for the React frontend, Voicebox provides a `stdio` shim for clients that do not support HTTP-based MCP (e.g., standard Claude Desktop configuration).

*   **Shim Binary**: A standalone `voicebox-mcp` binary is bundled as a Tauri sidecar.
*   **Build Process**: The build system handles the inclusion of `fastmcp` and all backend dependencies into the frozen binary.
*   **Installation**: The **Settings → MCP** (`MCPPage`) UI provides users with the exact command or JSON configuration needed to add Voicebox to their specific agent, pre-filling absolute paths to the shim binary.

Sources: [backend/app.py:132-140](), [backend/mcp_server/tools.py:1-20]()

---

# Page: LLM Service and Personality Engine

# LLM Service and Personality Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/backends/qwen_llm_backend.py](backend/backends/qwen_llm_backend.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)

</details>



The LLM Service and Personality Engine provides local Large Language Model (LLM) capabilities to Voicebox, primarily powered by the **Qwen3** model family (0.6B, 1.7B, and 4B parameters). This subsystem is responsible for three core features: rewriting input text in the "personality" of a voice profile, composing original in-character text, and refining Speech-to-Text (STT) transcripts via smart cleanup and self-correction.

## Architecture and Backend Implementation

The engine utilizes a provider-agnostic protocol `LLMBackend` [backend/backends/__init__.py:168-199]() to switch between execution environments. On Apple Silicon, it uses 4-bit quantized models via the `MLXQwenLLMBackend` [backend/backends/qwen_llm_backend.py:185-212](), while other platforms utilize `PyTorchQwenLLMBackend` via the `transformers` library [backend/backends/qwen_llm_backend.py:59-183]().

### LLM Execution Flow

The `LLMService` acts as the primary orchestrator, managing model lifecycle and dispatching requests to the appropriate backend based on the detected hardware. The backends implement a standard `generate` method that supports system prompts and few-shot examples [backend/backends/__init__.py:175-190]().

| Feature | Backend Implementation | Hardware Target |
| :--- | :--- | :--- |
| **MLX Path** | `MLXQwenLLMBackend` | Apple Silicon (macOS) [backend/backends/qwen_llm_backend.py:185]() |
| **PyTorch Path** | `PyTorchQwenLLMBackend` | NVIDIA (CUDA), AMD (ROCm), CPU [backend/backends/qwen_llm_backend.py:59]() |

**Data Flow: LLM Text Generation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Text / Character Prompt"]
        RefinedText["Refined/Rewritten Text"]
    end

    subgraph "Code Entity Space"
        [backend/backends/qwen_llm_backend.py] --> LLMService["LLMBackend Protocol"]
        LLMService --> |"load_model()"| Backend["PyTorchQwenLLMBackend / MLXQwenLLMBackend"]
        Backend --> |"generate()"| HF["HuggingFace Transformers / mlx-lm"]
        HF --> Result["LLM Output"]
    end

    UserPrompt --> LLMService
    Result --> RefinedText
```
Sources: [backend/backends/qwen_llm_backend.py:59-209](), [backend/backends/__init__.py:168-199]()

## Offline Protection and Compatibility

To ensure Voicebox remains functional in air-gapped or restricted network environments, the LLM service utilizes a specialized `hf_offline_patch`.

*   **Offline Guard**: The `force_offline_if_cached` context manager [backend/utils/hf_offline_patch.py:33-143]() wraps model loading. If model weights are detected on disk, it flips `HF_HUB_OFFLINE` globally and in `transformers` constants to prevent blocking network lookups [backend/utils/hf_offline_patch.py:63-83]().
*   **Mistral Regex Patch**: A specific monkey-patch `patch_transformers_mistral_regex` [backend/utils/hf_offline_patch.py:148-189]() is applied to `PreTrainedTokenizerBase` to prevent `huggingface_hub.model_info` calls from crashing when the server is offline [backend/tests/test_offline_patch.py:45-60]().

Sources: [backend/utils/hf_offline_patch.py:1-189](), [backend/backends/__init__.py:8-13]()

## Personality Engine

The Personality Engine allows voice profiles to have a distinct "voice" not just in audio quality, but in linguistic style. It uses personality metadata associated with a voice profile.

### Personality Rewrite
When a generation request is submitted with personality flags, the backend intercepts the text before it reaches the TTS engine. The service constructs a prompt instructing the LLM to rewrite the input text while maintaining the character's traits defined in the profile.

### In-Character Composition
The engine supports generating fresh, original utterances based solely on the profile's personality prompt. This is used in the UI to help users test a voice's character without providing their own text.

Sources: [backend/backends/qwen_custom_voice_backend.py:162-183](), [backend/backends/pytorch_backend.py:138-154]()

## Transcript Refinement (Dictation Cleanup)

The refinement service is used during the "Captures" and "Dictation" workflow to transform raw STT output into polished text.

### Refinement Logic
The engine applies three primary transformations based on user settings:
1.  **Smart Cleanup**: Removes filler words (um, ah, like), stutters, and verbal tics.
2.  **Self-Correction**: Detects when a user misspoke and corrected themselves in the same stream.
3.  **Preserve Technical**: Ensures that code snippets, technical terminology, and specific formatting remain untouched by the cleanup process.

**Data Flow: STT Refinement Pipeline**

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawSTT["Raw Transcript (with stutters)"]
        CleanText["Cleaned Final Text"]
    end

    subgraph "Code Entity Space"
        RefineSvc["Refinement Logic"]
        RefineSvc --> |"examples"| LLM["LLMBackend.generate()"]
        LLM --> |"apply_chat_template"| Tokenizer["AutoTokenizer"]
    end

    RawSTT --> RefineSvc
    Tokenizer --> CleanText
```
Sources: [backend/backends/__init__.py:182-190](), [backend/backends/qwen_llm_backend.py:158-164]()

## Model Management and Readiness

LLM models are managed with detailed download progress and readiness checks.

*   **Download Tracking**: Active downloads use `model_load_progress` to provide status updates to the UI [backend/backends/base.py:20-21]().
*   **Dynamic Loading**: Models are loaded into VRAM/RAM on first use via `load_model` [backend/backends/qwen_llm_backend.py:83-93]() and can be manually unloaded to free resources via `unload_model` [backend/backends/qwen_llm_backend.py:123-132]().
*   **Cache Integrity**: The `is_model_cached` utility verifies that weights (e.g., `.safetensors`, `.bin`) exist before attempting offline loading [backend/backends/qwen_llm_backend.py:80-81]().

### Available Model Sizes
The system supports different trade-offs of speed vs. quality:
*   **0.6B**: Extremely fast, low memory.
*   **1.7B**: Balanced; handles technical vocabulary better.
*   **4B**: Highest quality reasoning.

Sources: [backend/backends/qwen_llm_backend.py:26-36](), [backend/backends/__init__.py:226-240]()

---

# Page: TTS Engine Backends

# TTS Engine Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app.py](backend/app.py)
- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/cache.py](backend/utils/cache.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)

</details>



Voicebox features a modular, multi-engine architecture that allows it to support a diverse range of Text-to-Speech (TTS) models, from lightweight CPU-friendly engines to large-scale generative speech models. The system is designed to be "local-first," ensuring that all synthesis occurs on the user's hardware.

## Architecture Overview

The backend is structured around a declarative model registry and a standardized protocol. This allows the frontend to dynamically query available engines and their capabilities (such as language support or instruction following) without hardcoding engine-specific logic in the route handlers [backend/backends/__init__.py:1-6]().

### The TTSBackend Protocol

Every engine must implement the `TTSBackend` protocol. This ensures a consistent interface for the `run_generation` service regardless of the underlying model's library (e.g., Transformers, MLX, or custom implementations).

| Method | Description |
| :--- | :--- |
| `load_model(model_size)` | Handles lazy-loading of weights and moving to the target device [backend/backends/__init__.py:71-73](). |
| `create_voice_prompt(...)` | Encodes reference audio into a format the model can ingest for cloning [backend/backends/__init__.py:75-87](). |
| `combine_voice_prompts(...)` | Concatenates multiple reference audio samples and transcripts [backend/backends/__init__.py:89-100](). |
| `generate(...)` | The primary entry point for synthesizing speech from text [backend/backends/__init__.py:102-116](). |
| `unload_model()` | Frees VRAM/RAM by deleting model instances and clearing caches [backend/backends/__init__.py:118-120](). |

### Model Configuration Registry

The `ModelConfig` dataclass defines the metadata for each engine, including HuggingFace repository IDs, display names, supported languages, and hardware requirements like `needs_trim` or `supports_instruct` [backend/backends/__init__.py:49-62]().

### System Entity Mapping: Engine Dispatch

The following diagram illustrates how the system bridges the gap between a user's request and the specific code entities responsible for execution.

**Engine Dispatch and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Generate English speech with Qwen'"]
    end

    subgraph "Code Entity Space (backend/)"
        Registry["TTS_ENGINES Registry [backends/__init__.py]"]
        Config["ModelConfig [backends/__init__.py]"]
        Service["run_generation [services/tts.py]"]
        
        subgraph "Engine Implementations"
            Qwen["PyTorchTTSBackend [backends/pytorch_backend.py]"]
            MLXQwen["MLXTTSBackend [backends/mlx_backend.py]"]
            Chatterbox["ChatterboxTTSBackend [backends/chatterbox_backend.py]"]
            Lux["LuxTTSBackend [backends/luxtts_backend.py]"]
        end
    end

    UserRequest --> Service
    Service --> Registry
    Registry --> Config
    Config -- "engine: 'qwen'" --> Qwen
    Config -- "engine: 'qwen' (on Mac)" --> MLXQwen
    Config -- "engine: 'chatterbox'" --> Chatterbox
    Config -- "engine: 'luxtts'" --> Lux
```
**Sources:** [backend/backends/__init__.py:49-219](), [backend/backends/pytorch_backend.py:26-28](), [backend/backends/mlx_backend.py:25-26](), [backend/backends/chatterbox_backend.py:40-41](), [backend/backends/luxtts_backend.py:31-32]()

---

## Engine Groups

Voicebox categorizes its engines based on their technical implementation and performance characteristics.

### Qwen3-TTS Backends
The flagship engines for high-quality multilingual cloning. These backends support zero-shot cloning and "instruct" mode for delivery control (e.g., "speak slowly"). They are implemented using **MLX** for macOS [backend/backends/mlx_backend.py:25-31]() and **PyTorch** for Windows/Linux [backend/backends/pytorch_backend.py:26-33](). A specialized `QwenCustomVoiceBackend` provides access to 9 built-in preset speakers such as "Ryan" and "Vivian" [backend/backends/qwen_custom_voice_backend.py:37-47]().
For details, see [Qwen3-TTS Backends (MLX and PyTorch)](#5.1).

### Chatterbox, LuxTTS, and Kokoro
A group of specialized engines focusing on speed and breadth:
- **Chatterbox**: Supports 23 languages and zero-shot voice cloning [backend/backends/chatterbox_backend.py:4-7]().
- **Chatterbox Turbo**: Fast, English-only cloning with paralinguistic tag support like `[laugh]` or `[cough]` [backend/backends/chatterbox_turbo_backend.py:4-7]().
- **LuxTTS**: A lightweight engine (ZipVoice) optimized for CPU performance with 48kHz output [backend/backends/luxtts_backend.py:4-6]().
- **Kokoro**: A tiny 82M parameter model with a large library of preset voices [backend/backends/__init__.py:218]().
For details, see [Chatterbox, LuxTTS, and Kokoro Backends](#5.2).

### HumeAI TADA Backend
A sophisticated Speech-Language Model (SLM) that uses Text-Acoustic Dual Alignment (TADA). It provides high coherence for long-form audio and supports 1B and 3B-ML variants [backend/backends/__init__.py:217](). It uses specialized logic to handle gated repository access and device-specific dtype selection.
For details, see [HumeAI TADA Backend](#5.3).

---

## Common Base Utilities

All backends leverage a shared set of utilities to handle hardware detection, caching, and model lifecycle management.

**Backend Utility Architecture**
```mermaid
graph LR
    subgraph "Backend Utilities"
        PD["platform_detect.py [utils/platform_detect.py]"]
        Base["base.py [backends/base.py]"]
        Cache["cache.py [utils/cache.py]"]
        Offline["hf_offline_patch.py [utils/hf_offline_patch.py]"]
    end

    subgraph "TTS Implementations"
        Engines["TTSBackend Classes [backends/__init__.py]"]
    end

    PD -- "get_backend_type()" --> Engines
    Base -- "get_torch_device()" --> Engines
    Base -- "model_load_progress()" --> Engines
    Cache -- "get_cached_voice_prompt()" --> Engines
    Offline -- "force_offline_if_cached()" --> Engines
```
**Sources:** [backend/backends/base.py:1-21](), [backend/utils/platform_detect.py:1-20](), [backend/utils/hf_offline_patch.py:1-5]()

### Hardware Detection
The system automatically detects available accelerators including CUDA, Apple Silicon (MLX/MPS), Intel XPU (IPEX), and DirectML [backend/backends/base.py:80-126](). It includes specific checks for CUDA compute capability to warn users of incompatible PyTorch builds [backend/backends/base.py:129-169]().

### Voice Prompt Caching
To speed up generation, reference audio is hashed along with its reference text to create a cache key [backend/utils/cache.py:25-44](). The system supports both `torch.Tensor` and dictionary-based prompt formats, persisting them to disk in the configured cache directory [backend/utils/cache.py:77-93]().

### Offline Support
The `hf_offline_patch` module provides a `force_offline_if_cached` context manager that mutates `huggingface_hub` and `transformers` constants to prevent network lookups during model loading [backend/utils/hf_offline_patch.py:34-48](). It also includes a patch for `_patch_mistral_regex` to prevent metadata lookup failures from crashing tokenizer loads [backend/utils/hf_offline_patch.py:148-162]().

---

## Developer Guide: Adding Engines
Integrating a new engine requires implementing the `TTSBackend` protocol, registering the model in `ModelConfig`, and adding it to the `TTS_ENGINES` map [backend/backends/__init__.py:211-219]().
For details, see [Adding a New TTS Engine](#5.4).

**Sources:**
- [backend/backends/__init__.py:48-219]()
- [backend/backends/base.py:24-208]()
- [backend/backends/pytorch_backend.py:26-193]()
- [backend/backends/mlx_backend.py:25-176]()
- [backend/backends/chatterbox_backend.py:40-215]()
- [backend/backends/chatterbox_turbo_backend.py:40-206]()
- [backend/backends/luxtts_backend.py:31-184]()
- [backend/backends/qwen_custom_voice_backend.py:58-184]()
- [backend/utils/hf_offline_patch.py:1-185]()
- [backend/utils/cache.py:1-127]()
- [backend/routes/health.py:102-118]()

---

# Page: Qwen3-TTS Backends (MLX and PyTorch)

# Qwen3-TTS Backends (MLX and PyTorch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)

</details>



The Qwen3-TTS engine family serves as the primary high-fidelity speech synthesis capability in Voicebox. It is implemented across three distinct backend classes to support cross-platform hardware acceleration (Apple Silicon via MLX, and NVIDIA/DirectML via PyTorch) and specialized inference modes (Zero-shot cloning vs. Preset speakers).

## Architecture Overview

Voicebox uses a factory pattern to instantiate the appropriate Qwen backend based on the host's hardware and the selected model configuration. The system supports two primary model variants: **Base** (for zero-shot voice cloning) and **CustomVoice** (for preset speakers and natural language style instructions).

### Engine Dispatch and Logic
The `TTSBackend` protocol ensures a consistent interface for the generation service [backend/backends/__init__.py:64-134]().

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `MLXTTSBackend` | Apple Silicon optimized inference using `mlx-audio`. | [backend/backends/mlx_backend.py:25-26]() |
| `PyTorchTTSBackend` | CUDA, DirectML, and CPU inference for the Base model. | [backend/backends/pytorch_backend.py:26-27]() |
| `QwenCustomVoiceBackend` | Preset speaker management and `instruct` mode support. | [backend/backends/qwen_custom_voice_backend.py:58-59]() |

### Data Flow: Generation Pipeline
The following diagram illustrates how a request travels from the Natural Language space (user input) into the Code Entity space (Backend implementation).

**Title: Qwen3-TTS Generation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputText["'Hello world'"]
        Style["'Whispering and slow'"]
        Voice["Voice Profile (Cloned)"]
    end

    subgraph "CodeEntitySpace"
        Service["run_generation (generation_service.py)"]
        Registry["ModelConfig Registry (__init__.py)"]
        
        subgraph "BackendImplementation"
            MLX["MLXTTSBackend (mlx_backend.py)"]
            PT["PyTorchTTSBackend (pytorch_backend.py)"]
            CV["QwenCustomVoiceBackend (qwen_custom_voice_backend.py)"]
        end
        
        Model["Qwen3TTSModel (qwen_tts)"]
    end

    InputText --> Service
    Style --> Service
    Voice --> Service
    Service --> Registry
    Registry -- "Dispatch" --> MLX
    Registry -- "Dispatch" --> PT
    Registry -- "Dispatch" --> CV
    
    MLX -- "generate()" --> Model
    PT -- "generate()" --> Model
    CV -- "generate_custom_voice()" --> Model
```
Sources: [backend/backends/mlx_backend.py:169-210](), [backend/backends/pytorch_backend.py:26-34](), [backend/backends/qwen_custom_voice_backend.py:162-210](), [backend/backends/__init__.py:208-218]()

## MLXTTSBackend (Apple Silicon)

The `MLXTTSBackend` is designed for macOS users, leveraging the MLX framework for high-performance unified memory inference.

- **Model Loading**: Uses `mlx_audio.tts.load` to initialize weights [backend/backends/mlx_backend.py:97-101]().
- **Voice Prompting**: Stores reference audio paths and transcripts in a dictionary. Unlike PyTorch, the actual processing into latent vectors happens just-in-time during the `generate` call [backend/backends/mlx_backend.py:154-157]().
- **Zero-Shot Cloning**: Implements `create_voice_prompt` which returns a dictionary containing `ref_audio` and `ref_text` [backend/backends/mlx_backend.py:115-164]().
- **Offline Patching**: Applies `patch_huggingface_hub_offline` and `ensure_original_qwen_config_cached` at import time to ensure the MLX adapter can load without network access if cached [backend/backends/mlx_backend.py:13-18]().

Sources: [backend/backends/mlx_backend.py:25-114](), [backend/backends/mlx_backend.py:115-164]()

## PyTorchTTSBackend (NVIDIA / Windows / Linux)

The `PyTorchTTSBackend` handles standard `torch` execution. It dynamically selects the device (CUDA, XPU, DirectML, or CPU) using `get_torch_device` [backend/backends/pytorch_backend.py:32-37]().

- **Precision**: Uses `bfloat16` for GPU acceleration and `float32` for CPU fallback to ensure stability [backend/backends/pytorch_backend.py:108-121]().
- **Zero-Shot Cloning**: Implements `create_voice_clone_prompt`, which extracts speaker embeddings from reference audio [backend/backends/pytorch_backend.py:179-183]().
- **Caching**: Prompt tensors are cached via `cache_voice_prompt` to avoid re-processing the same reference audio multiple times [backend/backends/pytorch_backend.py:189-191]().
- **Unified Cache**: Routes both HuggingFace Hub and Transformers through `HF_HUB_CACHE` to prevent asset fragmentation on Windows [backend/backends/pytorch_backend.py:105-107]().

Sources: [backend/backends/pytorch_backend.py:26-137](), [backend/backends/pytorch_backend.py:138-193]()

## QwenCustomVoiceBackend (Instruct Mode)

This backend wraps the `CustomVoice` variant of Qwen3-TTS. It is distinct because it does not use zero-shot cloning from user samples; instead, it uses a set of high-quality preset speakers.

### Preset Speakers
The backend defines a list of internal IDs such as `Vivian`, `Serena`, and `Ryan` [backend/backends/qwen_custom_voice_backend.py:37-47]().

### Natural Language Instructions
The `instruct` parameter allows users to pass style descriptors (e.g., "Speak in an angry tone") directly to the model [backend/backends/qwen_custom_voice_backend.py:178-179](). This is handled by the `generate_custom_voice` method in the underlying `qwen_tts` library [backend/backends/qwen_custom_voice_backend.py:196-200]().

Sources: [backend/backends/qwen_custom_voice_backend.py:58-134](), [backend/backends/qwen_custom_voice_backend.py:162-210]()

## HuggingFace Offline Patching

To support air-gapped or offline usage, Voicebox implements a sophisticated monkey-patching system for `huggingface_hub` and `transformers`.

### The Problem: Unconditional Metadata Calls
Modern `transformers` versions (4.57+) perform unconditional network calls (e.g., `_patch_mistral_regex`) during tokenizer loading to check for model variants [backend/utils/hf_offline_patch.py:148-162](). These calls raise exceptions if `HF_HUB_OFFLINE=1` or if the network is unavailable.

### The Solution: `force_offline_if_cached`
The `force_offline_if_cached` context manager [backend/utils/hf_offline_patch.py:33-48]() provides a thread-safe way to suppress network activity:
1. **Refcounting**: Uses a global `_offline_lock` and `_offline_refcount` so concurrent inference tasks don't prematurely restore network access [backend/utils/hf_offline_patch.py:55-114]().
2. **Constant Mutation**: Directly mutates `huggingface_hub.constants.HF_HUB_OFFLINE` and `transformers.utils.hub._is_offline_mode`, as these libraries often cache environment variables at import time [backend/utils/hf_offline_patch.py:67-83]().
3. **Mistral Regex Patch**: The `patch_transformers_mistral_regex` function wraps the problematic tokenizer method to catch exceptions and return the tokenizer unchanged [backend/utils/hf_offline_patch.py:180-185]().

**Title: Offline Guard Mechanism**
```mermaid
graph TD
    subgraph "InferenceRequest"
        Start["Backend.generate()"]
        IsCached{"Model Cached?"}
    end

    subgraph "hf_offline_patch.py"
        Ctx["force_offline_if_cached"]
        Lock["_offline_lock.acquire()"]
        Inc["_offline_refcount += 1"]
        Mutate["Set HF_HUB_OFFLINE = True"]
    end

    subgraph "ExternalLibraries"
        HF["huggingface_hub (constants.py)"]
        TF["transformers (utils/hub.py)"]
    end

    Start --> IsCached
    IsCached -- "Yes" --> Ctx
    Ctx --> Lock
    Lock --> Inc
    Inc --> Mutate
    Mutate --> HF
    Mutate --> TF
```
Sources: [backend/utils/hf_offline_patch.py:1-143](), [backend/tests/test_offline_guard.py:39-74](), [backend/tests/test_offline_patch.py:45-59]()

## Model Configuration Registry

The relationship between model sizes and HuggingFace repositories is defined in the respective backend classes and the global registry.

| Model Size | HF Repo (PyTorch) | HF Repo (MLX) | Repo Source |
| :--- | :--- | :--- | :--- |
| 1.7B Base | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16` | [backend/backends/pytorch_backend.py:54](), [backend/backends/mlx_backend.py:48]() |
| 0.6B Base | `Qwen/Qwen3-TTS-12Hz-0.6B-Base` | `mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16` | [backend/backends/pytorch_backend.py:55](), [backend/backends/mlx_backend.py:49]() |
| 1.7B Custom | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` | N/A | [backend/backends/qwen_custom_voice_backend.py:53]() |
| 0.6B Custom | `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` | N/A | [backend/backends/qwen_custom_voice_backend.py:54]() |

Sources: [backend/backends/mlx_backend.py:47-58](), [backend/backends/pytorch_backend.py:53-61](), [backend/backends/qwen_custom_voice_backend.py:52-55]()

---

# Page: Chatterbox, LuxTTS, and Kokoro Backends

# Chatterbox, LuxTTS, and Kokoro Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app.py](backend/app.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/kokoro_backend.py](backend/backends/kokoro_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/utils/cache.py](backend/utils/cache.py)

</details>



This section covers the specialized TTS engine backends in Voicebox that provide multilingual support, high-performance CPU synthesis, and paralinguistic capabilities. Unlike the Qwen-based engines, these backends utilize diverse architectures such as ZipVoice (LuxTTS), the ResembleAI Chatterbox suite, and the lightweight Kokoro-82M model.

## Architecture Overview

All backends implement the `TTSBackend` protocol, ensuring a consistent interface for model loading, voice prompt creation, and audio generation [backend/backends/__init__.py:64-133](). The dispatch logic in `backend/backends/__init__.py` routes requests to the appropriate class based on the engine identifier [backend/backends/__init__.py:210-218]().

### Engine Data Flow: From Request to Audio
The following diagram illustrates how the generation pipeline dispatches requests to these specific backends.

**TTS Backend Dispatch Logic**
```mermaid
graph TD
    subgraph "backend/services/tts.py"
        GS["run_generation()"]
    end

    subgraph "backend/backends/__init__.py"
        Registry["TTS_ENGINES Registry"]
        Protocol["TTSBackend Protocol"]
    end

    subgraph "Backend Implementation Classes"
        CB["ChatterboxTTSBackend"]
        CBT["ChatterboxTurboTTSBackend"]
        LUX["LuxTTSBackend"]
        KOK["KokoroBackend"]
    end

    GS --> Registry
    Registry -- "engine=='chatterbox'" --> CB
    Registry -- "engine=='chatterbox_turbo'" --> CBT
    Registry -- "engine=='luxtts'" --> LUX
    Registry -- "engine=='kokoro'" --> KOK
    
    CB & CBT & LUX & KOK -.-> Protocol
```
**Sources:** [backend/backends/__init__.py:64-133](), [backend/backends/__init__.py:210-218]()

---

## Chatterbox Backends

Voicebox integrates two variants of the Chatterbox engine from ResembleAI. Both backends force CPU usage on macOS via `get_torch_device(force_cpu_on_mac=True)` to avoid known MPS tensor compatibility issues [backend/backends/chatterbox_backend.py:52-53](), [backend/backends/chatterbox_turbo_backend.py:52-53]().

### ChatterboxTTSBackend (Multilingual)
This backend supports 23 languages. It uses zero-shot voice cloning where the reference audio is processed at generation time rather than being pre-encoded into a fixed latent vector [backend/backends/chatterbox_backend.py:134-137]().

*   **Model Repo:** `ResembleAI/chatterbox` [backend/backends/chatterbox_backend.py:30]().
*   **Key Files:** `t3_mtl23ls_v2.safetensors`, `s3gen.pt`, and `ve.pt` [backend/backends/chatterbox_backend.py:33-37]().
*   **Attention Patching:** The backend patches the T3 transformer config to use `eager` attention implementation to support `output_attentions` [backend/backends/chatterbox_backend.py:102-109]().
*   **Language Defaults:** Includes specific `_LANG_DEFAULTS` for Hebrew (lower temperature, higher CFG) to ensure clarity [backend/backends/chatterbox_backend.py:152-159]().

### ChatterboxTurboTTSBackend (Paralinguistic)
The Turbo variant is English-only but optimized for speed and supports paralinguistic tags like `[laugh]`, `[cough]`, and `[chuckle]` within the input text [backend/backends/chatterbox_turbo_backend.py:4-5, 156-168]().

*   **Model Repo:** `ResembleAI/chatterbox-turbo` [backend/backends/chatterbox_turbo_backend.py:30]().
*   **Implementation:** Uses `ChatterboxTurboTTS.from_local` after downloading the snapshot via `huggingface_hub.snapshot_download` [backend/backends/chatterbox_turbo_backend.py:85-107]().

**Sources:** [backend/backends/chatterbox_backend.py:40-215](), [backend/backends/chatterbox_turbo_backend.py:40-206]()

---

## LuxTTS Backend (ZipVoice)

The `LuxTTSBackend` wraps the ZipVoice model, providing high-fidelity 48kHz audio output [backend/backends/luxtts_backend.py:4-5, 182](). It is highly optimized for CPU execution, achieving ~150x realtime performance [backend/backends/luxtts_backend.py:5]().

### Implementation Details
*   **Device Management:** On CPU, it limits thread usage to `min(os.cpu_count(), 8)` to prevent over-subscription [backend/backends/luxtts_backend.py:80-85]().
*   **Voice Prompt Creation:** Unlike Chatterbox, LuxTTS uses an explicit `encode_prompt()` step which runs Whisper ASR internally to process the reference audio [backend/backends/luxtts_backend.py:112-115, 127-131]().
*   **Caching:** The resulting `encoded` dict is cached using a key derived from the audio path and reference text via `get_cache_key` to avoid redundant ASR passes [backend/backends/luxtts_backend.py:119-138]().

**Voice Prompt Generation Flow**
```mermaid
sequenceDiagram
    participant GS as "backend/services/tts.py"
    participant LUX as "backend/backends/luxtts_backend.py"
    participant CACHE as "backend/utils/cache.py"
    participant ZIP as "zipvoice.luxvoice.LuxTTS"

    GS->>LUX: "create_voice_prompt(audio_path, text)"
    LUX->>CACHE: "get_cache_key(audio_path, text)"
    CACHE-->>LUX: "cache_key"
    LUX->>CACHE: "get_cached_voice_prompt(cache_key)"
    
    alt "Cache Miss"
        LUX->>ZIP: "encode_prompt(audio_path)"
        ZIP-->>LUX: "encoded_dict"
        LUX->>CACHE: "cache_voice_prompt(cache_key, encoded_dict)"
    else "Cache Hit"
        CACHE-->>LUX: "cached_dict"
    end
    
    LUX-->>GS: "(voice_prompt, was_cached)"
```
**Sources:** [backend/backends/luxtts_backend.py:103-138](), [backend/utils/cache.py:22-23](), [backend/utils/cache.py:25-44]()

---

## Kokoro Backend

The `KokoroBackend` wraps the Kokoro-82M model, providing extremely fast, lightweight synthesis using pre-built voice style vectors [backend/backends/kokoro_backend.py:4-9]().

### Voice and Language Support
*   **Presets:** Supports 82M parameters with a wide range of preset voices for American/British English, Spanish, French, Hindi, Italian, Portuguese, Japanese, and Chinese [backend/backends/kokoro_backend.py:42-109]().
*   **Pipelines:** Uses `KPipeline` from the `kokoro` library to manage G2P (Grapheme-to-Phoneme) conversion per language [backend/backends/kokoro_backend.py:182-196]().
*   **Voice Style Vectors:** Traditional zero-shot cloning is not supported; instead, the backend uses `.pt` style files hosted on HuggingFace [backend/backends/kokoro_backend.py:8-9, 230-245]().

### Implementation Details
*   **Device Selection:** Kokoro supports CUDA and CPU. While it can use MPS, it requires specific environment fallbacks, so the backend defaults to CPU on Mac where it is already realtime [backend/backends/kokoro_backend.py:133-138]().
*   **Model Loading:** Loads the `KModel` from `hexgrad/Kokoro-82M` [backend/backends/kokoro_backend.py:35, 178]().

**Kokoro Component Interaction**
```mermaid
graph LR
    subgraph "KokoroBackend"
        KModel["KModel (Weights)"]
        KPipe["KPipeline (G2P)"]
        Gen["generate()"]
    end

    subgraph "External Assets"
        Style[".pt Voice Style"]
        HF["hexgrad/Kokoro-82M"]
    end

    HF --> KModel
    KModel --> KPipe
    Style --> Gen
    KPipe --> Gen
    Gen --> Output["24kHz Audio"]
```
**Sources:** [backend/backends/kokoro_backend.py:124-280]()

---

## Common Backend Utilities

| Function | Purpose |
| :--- | :--- |
| `is_model_cached` | Verifies presence of model weights in the HF cache before loading [backend/backends/base.py:24-41](). |
| `get_torch_device` | Logic for selecting the best hardware accelerator (`cuda`, `xpu`, `mps`, `directml`, or `cpu`) [backend/backends/base.py:80-126](). |
| `empty_device_cache` | Frees VRAM/XPU memory after a model is unloaded [backend/backends/base.py:172-185](). |
| `manual_seed` | Ensures deterministic output by seeding the relevant hardware device [backend/backends/base.py:187-201](). |
| `combine_voice_prompts`| Concatenates multiple reference audio samples for many-shot cloning [backend/backends/base.py:203-218](). |

**Sources:** [backend/backends/base.py:1-218]()

---

# Page: HumeAI TADA Backend

# HumeAI TADA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-tts-engine/SKILL.md](.agents/skills/add-tts-engine/SKILL.md)
- [backend/backends/hume_backend.py](backend/backends/hume_backend.py)
- [backend/tests/test_hume_encode_inference_mode.py](backend/tests/test_hume_encode_inference_mode.py)
- [backend/utils/dac_shim.py](backend/utils/dac_shim.py)
- [docs/content/docs/developer/tts-engines.mdx](docs/content/docs/developer/tts-engines.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)

</details>



The HumeAI TADA (Text-Acoustic Dual Alignment) backend implements high-quality voice cloning using HumeAI's speech-language models. This engine leverages a causal language model (based on Llama 3.2) and a flow-matching diffusion decoder to generate coherent audio for extended durations (700s+) [backend/backends/hume_backend.py:4-13]().

## Architecture Overview

The `HumeTadaBackend` manages two primary components:
1.  **TADA Codec (Encoder/Decoder):** A shared 24kHz codec. The encoder produces 1:1 aligned token embeddings from reference audio samples, while the decoder converts latent representations back to waveforms [backend/backends/hume_backend.py:9-13]().
2.  **Causal LM:** A language model that predicts speech tokens. Voicebox supports two variants:
    *   **tada-1b:** English-only, ~2B parameters (Llama 3.2 1B base) [backend/backends/hume_backend.py:6]().
    *   **tada-3b-ml:** Multilingual, ~4B parameters (Llama 3.2 3B base) [backend/backends/hume_backend.py:7]().

### Data Flow: Natural Language to Code Entities

The following diagram traces a generation request from the frontend configuration through the backend implementation.

**TADA Generation Pipeline**
```mermaid
graph TD
    subgraph "Frontend_React_Space"
        [EngineModelSelector.tsx] -- "engine_id: 'tada'" --> [useGenerationForm.ts]
    end

    subgraph "Backend_Service_Space"
        [useGenerationForm.ts] -- "POST /generations" --> [tasks.py:run_generation]
        [tasks.py:run_generation] -- "dispatch_to_backend" --> [hume_backend.py:HumeTadaBackend]
    end

    subgraph "Engine_Implementation_Space"
        [hume_backend.py:HumeTadaBackend] --> [HumeTadaBackend.load_model]
        [hume_backend.py:HumeTadaBackend] --> [HumeTadaBackend.create_voice_prompt]
        [hume_backend.py:HumeTadaBackend] --> [HumeTadaBackend.generate]
        
        [HumeTadaBackend.create_voice_prompt] --> [tada.modules.encoder:Encoder]
        [HumeTadaBackend.generate] --> [tada.models.tada:TadaForCausalLM]
        [tada.models.tada:TadaForCausalLM] -- "diffusion" --> "24kHz_Audio"
    end

    subgraph "Model_Weights_HuggingFace"
        H1["HumeAI/tada-1b"]
        H2["HumeAI/tada-3b-ml"]
        H3["unsloth/Llama-3.2-1B_Tokenizer"]
    end

    [HumeTadaBackend.load_model] -.-> H1
    [HumeTadaBackend.load_model] -.-> H2
    [HumeTadaBackend.load_model] -.-> H3
```
Sources: [backend/backends/hume_backend.py:56-182](), [docs/content/docs/developer/tts-engines.mdx:12-23](), [backend/backends/hume_backend.py:37-44]()

---

## Key Technical Implementations

### Gated Repo Bypass Strategy
The TADA models hardcode `meta-llama/Llama-3.2-1B` as the tokenizer source in their configuration. Because this repository is gated by Meta, it requires manual license acceptance and a HuggingFace token, which breaks seamless local-first installation.

Voicebox bypasses this by:
1.  **Mirror Usage:** Downloading the tokenizer from an ungated mirror (`unsloth/Llama-3.2-1B`) [backend/backends/hume_backend.py:141-146]().
2.  **Config Patching:** Patching the `AlignerConfig.tokenizer_name` at runtime to point to the local cache path returned by `snapshot_download` [backend/backends/hume_backend.py:165-171]().
3.  **Dependency Injection:** Pre-loading the `TadaConfig` and manually injecting the `tokenizer_name` before passing it to `TadaForCausalLM.from_pretrained()` [backend/backends/hume_backend.py:179-182]().

### DAC Shim (Dependency Optimization)
TADA depends on the `descript-audio-codec` (DAC) for its `Snake1d` activation layers. The official DAC package pulls in a heavy dependency chain (ONNX, Tensorboard, Matplotlib, Protobuf) via `descript-audiotools` [backend/backends/hume_backend.py:105-108]().

Voicebox implements a **DAC Shim** to maintain a lightweight binary [backend/utils/dac_shim.py:1-16]():
*   **Lightweight Implementation:** Provides the exact MIT-licensed `Snake1d` implementation using standard PyTorch [backend/utils/dac_shim.py:38-44]().
*   **Dynamic Registration:** The `install_dac_shim()` function injects fake modules into `sys.modules` (`dac`, `dac.nn.layers`, `dac.model.dac`) if the real package is missing [backend/utils/dac_shim.py:49-95]().
*   **PyInstaller Compatibility:** The shim avoids `@torch.jit.script` because TorchScript calls `inspect.getsource()`, which fails in frozen binaries where `.py` source files are absent [backend/utils/dac_shim.py:27-29]().

### Voice Prompt Caching
Encoding reference audio into token embeddings is computationally expensive. Voicebox caches the `EncoderOutput` to skip redundant processing.
*   **Cache Keys:** The backend generates keys via `get_cache_key` based on the audio file hash and reference text [backend/backends/hume_backend.py:32]().
*   **Persistence:** Cached results are retrieved via `get_cached_voice_prompt()` to skip the `encoder.forward()` pass [backend/backends/hume_backend.py:218-220]().
*   **Inference Mode:** The backend ensures that `create_voice_prompt` runs the encoder under `torch.inference_mode()` to disable autograd, preventing memory leaks and unnecessary gradient tracking [backend/tests/test_hume_encode_inference_mode.py:1-35]().

---

## Device and Dtype Selection

The backend dynamically selects the optimal data type and device to balance performance and memory usage via `_load_model_sync` [backend/backends/hume_backend.py:98-182]().

| Platform | Device | Dtype | Reason |
| :--- | :--- | :--- | :--- |
| **Windows/Linux (NVIDIA)** | `cuda` | `bf16` | ~50% memory savings; supported on Ampere+ [backend/backends/hume_backend.py:152-158]() |
| **Windows (Intel Arc)** | `xpu` | `bf16` | Native support on Alchemist+ [backend/backends/hume_backend.py:159-161]() |
| **macOS (Apple Silicon)** | `cpu` | `fp32` | **Forced CPU:** MPS has issues with flow matching and large vocab heads [backend/backends/hume_backend.py:68-71]() |
| **Other** | `cpu` | `fp32` | Standard fallback for compatibility [backend/backends/hume_backend.py:163]() |

Sources: [backend/backends/hume_backend.py:68-71](), [backend/backends/hume_backend.py:148-163]()

---

## Model Configuration Registry

The TADA engine is registered in the global backend factory, allowing the frontend to discover its capabilities.

**TADA Model Variants**
| Model Name | Size | Engine ID | Supported Languages |
| :--- | :--- | :--- | :--- |
| `tada-1b` | 1B | `tada` | English (`en`) [backend/backends/hume_backend.py:6]() |
| `tada-3b-ml` | 3B | `tada` | Multilingual (`ml`) [backend/backends/hume_backend.py:7]() |

### Implementation Logic: Loading and Generation

**Component Interaction**
```mermaid
graph LR
    subgraph "hume_backend.py:HumeTadaBackend"
        [HumeTadaBackend.load_model] --> [dac_shim.py:install_dac_shim]
        [dac_shim.py:install_dac_shim] --> [huggingface_hub:snapshot_download]
        [huggingface_hub:snapshot_download] --> [TadaForCausalLM.from_pretrained]
        
        [HumeTadaBackend.generate] --> [base.py:manual_seed]
        [base.py:manual_seed] --> "Flow_Matching_Inference"
        "Flow_Matching_Inference" --> "24kHz_Waveform"
    end
```
Sources: [backend/backends/hume_backend.py:85-112](), [backend/utils/dac_shim.py:49-54]()

**Key Functions:**
*   `_load_model_sync`: Orchestrates the gated repo bypass, dtype selection, and weight loading [backend/backends/hume_backend.py:98-182]().
*   `create_voice_prompt`: Uses the `encoder` to generate embeddings from a `VoiceProfile` sample, handling caching logic and ensuring `inference_mode` is enabled [backend/backends/hume_backend.py:202-235](), [backend/tests/test_hume_encode_inference_mode.py:59-69]().
*   `generate`: Executes the causal LM chain and diffusion decoding to produce the final 24kHz audio [backend/backends/hume_backend.py:237-285]().

---

# Page: Adding a New TTS Engine

# Adding a New TTS Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-tts-engine/SKILL.md](.agents/skills/add-tts-engine/SKILL.md)
- [.agents/skills/draft-release-notes/SKILL.md](.agents/skills/draft-release-notes/SKILL.md)
- [.agents/skills/release-bump/SKILL.md](.agents/skills/release-bump/SKILL.md)
- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/hume_backend.py](backend/backends/hume_backend.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/tests/test_hume_encode_inference_mode.py](backend/tests/test_hume_encode_inference_mode.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/dac_shim.py](backend/utils/dac_shim.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)
- [docs/content/docs/developer/tts-engines.mdx](docs/content/docs/developer/tts-engines.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)

</details>



Adding a new Text-to-Speech (TTS) engine to Voicebox is a multi-layer process involving dependency research, backend protocol implementation, frontend UI wiring, and PyInstaller bundling configuration. The architecture is designed to be "dispatch-agnostic," meaning the route and service layers require zero changes; the system automatically discovers new engines registered in the backend registry.

## Architecture Overview

The integration follows a strict layered approach to ensure that inference logic is decoupled from the API and UI.

| Layer | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Backends** | Engine-specific inference, model loading, and voice cloning logic. | `backend/backends/` |
| **Models** | Validation of model names and engine types. | `backend/models.py` |
| **Frontend Constants** | Language support and engine metadata. | `app/src/lib/constants/` |
| **Frontend UI** | Selection menus and model management settings. | `app/src/components/` |
| **Build System** | Standalone binary packaging and dependency resolution. | `backend/build_binary.py` |

**Sources:** [docs/content/docs/developer/tts-engines.mdx:12-23](), [.agents/skills/add-tts-engine/SKILL.md:59-86]()

### System Data Flow

The following diagram bridges the Natural Language concepts (like "Voice Cloning") to the specific Code Entities that handle them.

**Diagram: TTS Engine Dispatch and Execution**

```mermaid
graph TD
    subgraph "Frontend_Space"
        A["EngineModelSelector.tsx"] -- "Select Engine/Model" --> B["useGenerationForm.ts"]
        B -- "Submit REST Request" --> C["ApiClient (client.ts)"]
    end

    subgraph "Backend_Space"
        C -- "POST /generations" --> D["backend/routes/generations.py"]
        D -- "Task Queue" --> E["backend/services/tts.py"]
        E -- "Dispatch via Registry" --> F["backend/backends/__init__.py"]
        
        subgraph "Engine_Implementations"
            F --> G["HumeTadaBackend"]
            F --> H["ChatterboxTTSBackend"]
            F --> I["YourNewEngineBackend"]
        end
        
        I -- "Inherits" --> J["TTSBackend"]
        I -- "Uses" --> K["backend/utils/audio.py"]
    end

    subgraph "Hardware_Space"
        G & H & I -- "get_torch_device()" --> L["CPU / CUDA / MLX"]
    end
```

**Sources:** [docs/content/docs/developer/tts-engines.mdx:12-23](), [backend/backends/__init__.py:64-134](), [backend/backends/hume_backend.py:68-71](), [app/src/components/Generation/EngineModelSelector.tsx]()

---

## Phase 0: Dependency Research

Before writing code, a mandatory audit of the engine's library is required to identify PyInstaller-incompatible patterns. This phase is gated; code should not be written until an audit is produced.

1.  **Inspect Source for `inspect.getsource()`**: Libraries using `@typechecked` or `torch.jit.script` often call `getsource()`, which fails in frozen binaries because `.py` files are not present [docs/content/docs/developer/tts-engines.mdx:55-61](), [docs/content/docs/developer/tts-engines.mdx:84-85]().
2.  **Identify Native Data**: Check for `Path(__file__).parent` usage that expects YAML, weights, or phoneme tables to be inside the site-packages folder [docs/content/docs/developer/tts-engines.mdx:69-70]().
3.  **HuggingFace Gating**: Verify if the model hardcodes gated repos. For example, Hume TADA hardcodes a gated Llama tokenizer, requiring an ungated mirror like `unsloth/Llama-3.2-1B` to be used instead [backend/backends/hume_backend.py:136-146](), [docs/content/docs/developer/tts-engines.mdx:90-92]().
4.  **Audio Loading**: Ensure the library does not use `torchaudio.load` (which requires `torchcodec` in newer versions); prefer `soundfile.read()` or `librosa` [docs/content/docs/developer/tts-engines.mdx:87-88]().
5. **DAC Shim**: If a model depends on `descript-audio-codec` but only needs specific layers (like `Snake1d`), use `backend/utils/dac_shim.py` to avoid the heavy `descript-audiotools` dependency chain [backend/utils/dac_shim.py:1-16](), [backend/backends/hume_backend.py:105-111]().
6. **Offline Patching**: Engines using `transformers` or `huggingface_hub` must be compatible with the offline guard to prevent network requests when models are already cached [backend/utils/hf_offline_patch.py:34-48](), [docs/content/docs/developer/tts-engines.mdx:78-80]().

**Sources:** [docs/content/docs/developer/tts-engines.mdx:25-92](), [backend/utils/dac_shim.py:1-16](), [backend/backends/hume_backend.py:105-171](), [.agents/skills/add-tts-engine/SKILL.md:36-56]()

---

## Phase 1: Backend Implementation

New engines must implement the `TTSBackend` protocol defined in `backend/backends/__init__.py` [backend/backends/__init__.py:65-134](). Create a new file `backend/backends/your_engine_backend.py`.

### Key Class Methods

*   `load_model(model_size: str)`: Handles asynchronous loading. It should check `is_model_cached` and use `model_load_progress` to notify the UI [backend/backends/hume_backend.py:85-96](), [backend/backends/hume_backend.py:104-104]().
*   `generate(...)`: The core synthesis method. It must handle device-specific dtypes (e.g., `bf16` for CUDA/XPU, `fp32` for CPU) and return the audio array with its sample rate [backend/backends/hume_backend.py:148-163](), [backend/backends/mlx_backend.py:169-188]().
*   `create_voice_prompt(...)`: Processes reference audio into an embedding or latent representation. Use `get_cached_voice_prompt` to avoid redundant encoding [backend/backends/hume_backend.py:32-32](), [backend/backends/pytorch_backend.py:158-161]().

### Registry Registration
Register the new engine in `backend/backends/__init__.py` by adding a `ModelConfig` entry and updating the `TTS_ENGINES` map [backend/backends/__init__.py:211-219](), [docs/content/docs/developer/tts-engines.mdx:150-170]().

```python
# backend/backends/__init__.py example
TTS_ENGINES["your-engine"] = "Your Engine Name"

def _get_your_engine_configs() -> list[ModelConfig]:
    return [
        ModelConfig(
            model_name="your-engine-base",
            display_name="Your Engine (Fast)",
            engine="your-engine",
            hf_repo_id="org/your-repo",
            size_mb=1000,
            languages=["en", "zh"]
        )
    ]
```

**Sources:** [backend/backends/hume_backend.py:56-180](), [backend/backends/__init__.py:49-62](), [docs/content/docs/developer/tts-engines.mdx:150-170](), [.agents/skills/add-tts-engine/SKILL.md:59-65]()

---

## Phase 2: Frontend Wiring

The frontend requires registration in five specific locations to enable the engine in the UI.

| File Path | Purpose |
| :--- | :--- |
| `app/src/lib/api/types.ts` | Add the engine name to the `TTSEngine` union type. |
| `app/src/lib/constants/languages.ts` | Define which languages this engine supports in `ENGINE_LANGUAGES`. |
| `app/src/components/Generation/EngineModelSelector.tsx` | Add the engine to `ENGINE_OPTIONS` and provide a description. |
| `app/src/lib/hooks/useGenerationForm.ts` | Update the Zod schema and model-name mapping. |
| `app/src/components/ServerSettings/ModelManagement.tsx` | Add model file size/description for the download manager. |

**Sources:** [.agents/skills/add-tts-engine/SKILL.md:66-72]()

---

## Phase 3: PyInstaller Bundling Checklist

Because Voicebox distributes as a standalone binary, the build script `backend/build_binary.py` must be updated to include the new dependencies and handle runtime environment requirements.

**Diagram: PyInstaller Resource Collection and Runtime Mapping**

```mermaid
graph LR
    subgraph "Build_Time (build_binary.py)"
        A["--hidden-import"] --> B["Python Modules"]
        C["--collect-all"] --> D["Data Files / .so / .dll"]
        E["--copy-metadata"] --> F["Version Info"]
    end

    subgraph "Runtime_Environment (server.py)"
        G["sys.frozen == True"] --> H["Set ENV Vars"]
        H --> I["Point to _MEIPASS"]
        I --> J["Native Libs (espeak/onnx)"]
    end

    B & D & F --> K["voicebox-server.exe"]
    K -- "Extracts to" --> L["Temporary Directory (_MEIPASS)"]
    L --> J
```

### Checklist for `build_binary.py`:
1.  **Hidden Imports**: Add `backend.backends.your_backend` and any modules imported dynamically by the model library.
2.  **Collect All**: Use for packages that ship non-Python files or use `inspect.getsource()` [docs/content/docs/developer/tts-engines.mdx:60-61]().
3.  **Copy Metadata**: Use for packages that call `importlib.metadata.version()` or `pkg_resources` at runtime [docs/content/docs/developer/tts-engines.mdx:67-68]().
4.  **Runtime Shims**: If the library depends on heavy packages for minor utilities (like TADA depending on `descript-audio-codec` just for a single layer), implement a shim in `backend/utils/` to avoid bloating the binary [backend/utils/dac_shim.py:1-16]().
5. **TorchScript Removal**: Ensure any `@torch.jit.script` usage in dependencies is patched out or shimmed, as it requires source files that are absent in the frozen binary [backend/utils/dac_shim.py:27-29]().

**Sources:** [backend/utils/dac_shim.py:1-45](), [docs/content/docs/developer/tts-engines.mdx:200-220](), [.agents/skills/add-tts-engine/SKILL.md:80-86]()

---

# Page: Build System and Distribution

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [app/package.json](app/package.json)
- [backend/__init__.py](backend/__init__.py)
- [backend/build_binary.py](backend/build_binary.py)
- [backend/requirements-mlx.txt](backend/requirements-mlx.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/tests/test_audioop_python313.py](backend/tests/test_audioop_python313.py)
- [backend/tests/test_mlx_smoke.py](backend/tests/test_mlx_smoke.py)
- [backend/voicebox-server.spec](backend/voicebox-server.spec)
- [justfile](justfile)
- [landing/package.json](landing/package.json)
- [package.json](package.json)
- [tauri/package.json](tauri/package.json)
- [tauri/src-tauri/Cargo.toml](tauri/src-tauri/Cargo.toml)
- [tauri/src-tauri/tauri.conf.json](tauri/src-tauri/tauri.conf.json)
- [web/package.json](web/package.json)

</details>



Voicebox is a cross-platform desktop application that integrates a complex Python-based AI backend with a native Rust/Tauri frontend. The build system is designed to handle the challenges of packaging large machine learning dependencies (PyTorch, Transformers, MLX) while maintaining a seamless user experience for updates and installation.

The distribution strategy relies on two primary artifacts:
1.  **The Server Binary**: A standalone Python executable created via PyInstaller.
2.  **The Desktop Bundle**: A native installer (DMG, MSI, AppImage) created by Tauri that embeds the server binary as a sidecar.

### System Architecture Overview

The following diagram illustrates how the build process transforms source code into distributed entities and how those entities map to the codebase.

**Build Artifact Mapping**
```mermaid
graph TD
    subgraph "Source_Space"
        B_SRC["backend/"]
        T_SRC["tauri/src-tauri/"]
        A_SRC["app/"]
    end

    subgraph "Build_Entities"
        PYI["PyInstaller (build_binary.py)"]
        TC["Tauri CLI (tauri build)"]
        BB["scripts/build-server.sh"]
    end

    subgraph "Distribution_Space"
        SB["voicebox-server (Sidecar)"]
        APP["Voicebox.app / .exe"]
        CUDA["CUDA Libs (External)"]
        ROCM["ROCm Libs (External)"]
        MCP["voicebox-mcp (Shim)"]
    end

    B_SRC --> BB
    BB --> PYI
    PYI --> SB
    PYI --> MCP
    
    A_SRC --> TC
    T_SRC --> TC
    SB --> TC
    MCP --> TC
    
    TC --> APP
    PYI -.->|"if --cuda"| CUDA
    PYI -.->|"if --rocm"| ROCM
```
**Sources:** [backend/build_binary.py:25-48](), [.github/workflows/release.yml:126-127]()

---

### PyInstaller Server Binary
The Python backend is packaged into a standalone binary to remove the requirement for a local Python installation on the user's machine. 

*   **Packaging Modes**: The system uses `--onefile` for standard CPU builds to simplify distribution, but switches to `--onedir` for CUDA and ROCm builds to facilitate a split-binary strategy where heavy GPU libraries are managed separately [backend/build_binary.py:47-52]().
*   **Runtime Hooks**: Custom hooks like `pyi_rth_numpy_compat.py` (which fixes ABI mismatches between NumPy 2.x and Torch) and `pyi_rth_torch_compiler_disable.py` (which stubs `torch.compiler.disable` to prevent crashes during module load) are used to patch library behaviors at runtime [backend/build_binary.py:73-80](), [backend/voicebox-server.spec:72-72]().
*   **Hidden Imports**: The build script manually tracks complex dependencies like `spacy_pkuseg`, `lazy_loader` (used by `librosa`), `chatterbox`, and `zipvoice` that standard analysis tools often miss [backend/build_binary.py:154-165](), [backend/voicebox-server.spec:8-61]().
*   **Python 3.13 Compatibility**: The build system explicitly bundles `audioop-lts` on Python 3.13+ to replace the removed `audioop` standard library [backend/requirements.txt:56-56]().
*   **Platform Specifics**: On Apple Silicon, the build includes `mlx`, `mlx_audio`, and `mlx_lm` via `--collect-all` to bundle `.dylib` and `.metallib` files [backend/build_binary.py:218-223]().

For details, see [PyInstaller Server Binary](#6.1).

**Sources:** [backend/build_binary.py:47-80](), [backend/voicebox-server.spec:8-72](), [backend/requirements.txt:56-56]()

---

### GPU Backend Packaging and Runtime Management
To avoid multi-gigabyte installer sizes, Voicebox uses a "thin" server binary for GPU-capable systems. The heavy GPU-specific libraries (NVIDIA CUDA or AMD ROCm) are packaged into separate archives and downloaded on-demand.

*   **Split Strategy**: `scripts/package_cuda.py` identifies NVIDIA-specific DLLs (e.g., `cublas`, `cudnn`) based on `NVIDIA_DLL_PREFIXES` and moves them from the core binary into a `cuda-libs` archive [scripts/package_cuda.py:28-43](), [scripts/package_cuda.py:156-160]().
*   **ROCm Support**: Similar logic applies to AMD GPUs, with the `justfile` detecting Navi 4 or other architectures to select the correct ROCm PyTorch index [justfile:51-60]().
*   **Verification**: The backend uses dedicated services to verify the SHA-256 integrity of downloaded archives before extraction into the `backends/` directory.
*   **UI Integration**: Users can trigger these downloads via the `GpuAcceleration` UI, which monitors progress via dedicated SSE endpoints.

For details, see [GPU Backend Packaging and Runtime Management](#6.2).

**Sources:** [scripts/package_cuda.py:28-43](), [scripts/package_cuda.py:156-160](), [justfile:51-60]()

---

### CI/CD Release Pipeline
Voicebox uses GitHub Actions to automate the creation of signed and notarized releases for macOS (Intel/ARM) and Windows.

*   **Matrix Strategy**: The workflow runs a matrix across `macos-latest` (ARM64/MLX), `macos-15-intel` (x86_64/PyTorch), and `windows-latest` (x86_64/PyTorch) [.github/workflows/release.yml:15-29]().
*   **Dependency Management**: The pipeline handles environment-specific logic, such as installing `torch` with CPU-only indices for Linux runners to save disk space, and `mlx-audio` with `--no-deps` to resolve version conflicts with the transformers cap [.github/workflows/release.yml:76-80](), [.github/workflows/release.yml:89-103]().
*   **Disk Management**: The Ubuntu/Linux runners reclaim ~25 GB of space by pruning unused toolchains to accommodate the large ML dependencies during the build [.github/workflows/release.yml:40-55]().
*   **Signing and Notarization**: macOS builds undergo Apple's official notarization process within the pipeline using imported certificates and API keys [.github/workflows/release.yml:147-162]().

For details, see [CI/CD Release Pipeline](#6.3).

**Sources:** [.github/workflows/release.yml:15-29](), [.github/workflows/release.yml:40-55](), [.github/workflows/release.yml:76-103](), [.github/workflows/release.yml:147-162]()

---

### Docker Deployment
For users who prefer running Voicebox as a headless server or on Linux servers without a GUI, a Docker-based distribution is supported.

*   **Multi-Stage Build**: The process separates frontend compilation from Python environment setup to minimize the final image size.
*   **Headless Usage**: The server can be run as a standalone FastAPI application using `uvicorn` on port 17493, as defined in the development entry points [justfile:133-139]().
*   **GPU Support**: Specific Docker configurations (e.g., `docker-compose.rocm.yml`) are used to pass through hardware acceleration to the container.

For details, see [Docker Deployment](#6.4).

**Sources:** [justfile:133-139](), [package.json:15-15]()

---

### Versioning and Updates
The application uses a unified versioning scheme managed across the monorepo, with independent tracking for GPU library versions.

| File | Role |
| :--- | :--- |
| `tauri/src-tauri/tauri.conf.json` | Version reported to the Tauri auto-updater [tauri/src-tauri/tauri.conf.json:4-4]() |
| `backend/services/cuda.py` | Tracks the independent `CUDA_LIBS_VERSION` (e.g., `cu128-v1`) [backend/services/cuda.py:36-36]() |
| `.bumpversion.cfg` | Orchestrates synchronized version updates across all files [.bumpversion.cfg:1-40]() |

**Sources:** [tauri/src-tauri/tauri.conf.json:4-4](), [backend/services/cuda.py:36-36](), [.bumpversion.cfg:1-40]()

---

# Page: PyInstaller Server Binary

# PyInstaller Server Binary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [backend/build_binary.py](backend/build_binary.py)
- [backend/pyi_hooks/hook-scipy.stats._distn_infrastructure.py](backend/pyi_hooks/hook-scipy.stats._distn_infrastructure.py)
- [backend/pyi_hooks/hook-transformers.masking_utils.py](backend/pyi_hooks/hook-transformers.masking_utils.py)
- [backend/pyi_rth_numpy_compat.py](backend/pyi_rth_numpy_compat.py)
- [backend/pyi_rth_torch_compiler_disable.py](backend/pyi_rth_torch_compiler_disable.py)
- [backend/requirements-mlx.txt](backend/requirements-mlx.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/tests/test_audioop_python313.py](backend/tests/test_audioop_python313.py)
- [backend/tests/test_mlx_smoke.py](backend/tests/test_mlx_smoke.py)
- [backend/voicebox-server.spec](backend/voicebox-server.spec)
- [justfile](justfile)

</details>



This page documents the build system and configuration for generating the standalone Python server binaries used as sidecars in the Voicebox desktop application.

The Voicebox server is packaged using PyInstaller to ensure that users do not need a pre-installed Python environment. The build process handles complex ML dependencies (PyTorch, Transformers), native extensions, and platform-specific runtime requirements.

## Build Strategy: Onefile vs Onedir

Voicebox employs two distinct packaging strategies based on the target hardware acceleration [backend/build_binary.py:46-52]().

| Mode | Strategy | Use Case | Reasoning |
| :--- | :--- | :--- | :--- |
| **CPU (Default)** | `--onefile` | Standard distribution | Simplifies distribution; the entire server is contained in a single executable [backend/build_binary.py:51-52](). |
| **CUDA / ROCm** | `--onedir` | GPU-accelerated Windows/Linux | Allows splitting the output into a "Server Core" (~200-400MB) and "GPU Libs" (~2GB). This prevents redownloading large libraries during minor app updates [backend/build_binary.py:46-52](). |

### Build Binary Orchestration
The `build_binary.py` script serves as the primary entry point for the build process, wrapping the PyInstaller CLI with project-specific logic [backend/build_binary.py:9-14](). It supports flags for `--cuda` and `--rocm` to adjust the binary name and packaging mode [backend/build_binary.py:25-45]().

**Server Binary Data Flow**
"Code Entity Space" mapping for the build pipeline:

```mermaid
graph TD
    subgraph "Build_Environment"
        A["build_binary.py"] -- "calls" --> B["PyInstaller.__main__.run"]
        B -- "reads" --> C["voicebox-server.spec"]
    end

    subgraph "Runtime_Initialization"
        D["pyi_rth_numpy_compat.py"] -- "patches" --> E["torch.from_numpy"]
        F["pyi_rth_torch_compiler_disable.py"] -- "stubs" --> G["torch._dynamo"]
        H["pyi_rth_rocm_sdk.py"] -- "fixes" --> I["rocm_sdk.find_libraries"]
    end

    subgraph "Artifact_Generation"
        C --> J["voicebox-server (Binary)"]
    end

    A -- "configures" --> D
    A -- "configures" --> F
    A -- "configures" --> H
```
Sources: [backend/build_binary.py:9-15](), [backend/voicebox-server.spec:64-76](), [backend/pyi_rth_numpy_compat.py:2-29](), [backend/pyi_rth_torch_compiler_disable.py:33-52](), [backend/pyi_rth_rocm_sdk.py:1-16]()

## Runtime Hooks and Compatibility Patches

Because PyInstaller's frozen importer environment can conflict with complex ML library patterns (like dynamic attribute access or bytecode manipulation), Voicebox uses custom runtime hooks [backend/build_binary.py:71-80]().

### 1. Numpy 2.x / Torch ABI Compatibility
`torch` is often compiled against `numpy 1.x` headers. When `numpy 2.x` is present in the bundle, `torch.from_numpy()` calls can fail with `RuntimeError: Numpy is not available` [backend/pyi_rth_numpy_compat.py:4-18]().
*   **Implementation**: `pyi_rth_numpy_compat.py` starts a background thread that waits for `torch` to load and then wraps `torch.from_numpy` with a `ctypes.memmove` fallback [backend/pyi_rth_numpy_compat.py:23-25](), [backend/pyi_rth_numpy_compat.py:95]().
*   **Data Safety**: It uses an explicit `dtype_map` to ensure bytes are not misinterpreted during the memory copy [backend/pyi_rth_numpy_compat.py:55-67](), [backend/pyi_rth_numpy_compat.py:84-86]().

### 2. Torch Compiler Disabling
The `transformers` library triggers `torch._dynamo` imports at module-load time via decorators [backend/pyi_rth_torch_compiler_disable.py:6-15](). Under PyInstaller, `torch._dynamo` dependencies like `torch._numpy._ufuncs` frequently crash with `NameError` [backend/pyi_rth_torch_compiler_disable.py:18-24]().
*   **Implementation**: `pyi_rth_torch_compiler_disable.py` replaces `torch._dynamo` with a `_NoopDynamoModule` stub before `transformers` is imported [backend/pyi_rth_torch_compiler_disable.py:35-39]().
*   **Logic**: Every attribute access on the stub returns a `_NoopDecorator` that acts as a pass-through callable, context manager, and falsey predicate [backend/pyi_rth_torch_compiler_disable.py:78-90](), [backend/pyi_rth_torch_compiler_disable.py:134-137]().

### 3. ROCm SDK Repair
The `rocm_sdk` package contains a latent bug where missing backend packages cause an `UnboundLocalError` instead of a clear error [backend/pyi_rth_rocm_sdk.py:4-9]().
*   **Implementation**: `pyi_rth_rocm_sdk.py` replaces `rocm_sdk.find_libraries` with a corrected version that properly handles dynamic imports in a frozen environment [backend/pyi_rth_rocm_sdk.py:19-82]().

Sources: [backend/pyi_rth_numpy_compat.py:35-95](), [backend/pyi_rth_torch_compiler_disable.py:121-170](), [backend/pyi_rth_rocm_sdk.py:1-86]()

## Dependency Collection

PyInstaller often fails to automatically detect dependencies that use lazy loading or dynamic imports. The `voicebox-server.spec` and `build_binary.py` use `collect-all` and `hidden-import` directives to ensure all engines are functional.

### Key Hidden Imports and Collections
| Package | Method | Reason |
| :--- | :--- | :--- |
| `spacy_pkuseg` | `--collect-all` | Ships pickled dictionary files and native extensions for Chinese segmentation [backend/build_binary.py:154-155](). |
| `librosa` / `lazy_loader` | `--collect-all` | Uses `.pyi` stubs for submodule discovery which are missed by standard analysis [backend/build_binary.py:180-183](). |
| `qwen_tts` | `--hidden-import` | Multiple submodules (inference, core, cli) must be explicitly listed [backend/build_binary.py:187-195](). |
| `tada` | `collect_submodules` | Deeply nested modules in the HumeAI TADA engine [backend/voicebox-server.spec:18](). |
| `kokoro` / `misaki` | `--collect-all` | Required for the lightweight 82M engine and its phonemizers [backend/voicebox-server.spec:40-43](). |
| `mlx` / `mlx_audio` | `collect_submodules` | Apple Silicon specific ML framework and audio extensions [backend/voicebox-server.spec:19-21](). |
| `audioop` | `--hidden-import` | Bundled specifically for Python 3.13+ via `audioop-lts` as it was removed from the stdlib [backend/tests/test_audioop_python313.py:5-6](), [backend/tests/test_audioop_python313.py:95](). |

### Source Patching (Hooks Directory)
Some modules require source-level patches because their bytecode behavior changes when frozen. These are managed in the `pyi_hooks` directory [backend/build_binary.py:83-85]().
*   **`scipy.stats._distn_infrastructure`**: Forced to bundle `.py` source via `module_collection_mode = "pyz+py"` so the runtime hook can patch a `NameError` at line 369 [backend/pyi_hooks/hook-scipy.stats._distn_infrastructure.py:5-12]().
*   **`transformers.masking_utils`**: Forced to bundle source to bypass certain `torch` context managers that the dynamo stub cannot implement [backend/pyi_hooks/hook-transformers.masking_utils.py:1-11]().

Sources: [backend/build_binary.py:84-187](), [backend/voicebox-server.spec:8-61](), [backend/pyi_hooks/hook-scipy.stats._distn_infrastructure.py:1-12](), [backend/pyi_hooks/hook-transformers.masking_utils.py:1-11](), [backend/tests/test_audioop_python313.py:60-95]()

## Platform-Specific Build Paths

The build script adjusts behavior based on the host operating system:

*   **Windows**: Adds the `--noconsole` flag to prevent a terminal window from appearing when the Tauri app launches the sidecar [backend/build_binary.py:62-63](). In CI, Windows builds use `build_binary.py` directly followed by a `--shim` build for the MCP interface [.github/workflows/release.yml:115-117]().
*   **macOS/Linux**: Retains `stdout/stderr` so that Tauri can capture and pipe logs to the frontend `logStore` [backend/build_binary.py:60-61](). These platforms typically use `scripts/build-server.sh` which wraps the python build script [.github/workflows/release.yml:108-109]().
*   **Apple Silicon**: Detected via `platform.machine() == "arm64"` to ensure correct architecture targeting and inclusion of MLX dependencies [backend/build_binary.py:20-22](), [.github/workflows/release.yml:89-92]().

**System Component Interaction**
Association of build entities with runtime execution:

```mermaid
graph LR
    subgraph "Source_Space"
        S1["server.py"]
        S2["backend/main.py"]
    end

    subgraph "PyInstaller_Spec"
        SPEC["voicebox-server.spec"]
        HOOKS["pyi_hooks/"]
        RTH1["pyi_rth_numpy_compat.py"]
        RTH2["pyi_rth_torch_compiler_disable.py"]
    end

    subgraph "Output_Binaries"
        B1["voicebox-server (macOS/Linux)"]
        B2["voicebox-server.exe (Windows)"]
    end

    S1 --> SPEC
    S2 --> SPEC
    HOOKS --> SPEC
    RTH1 --> SPEC
    RTH2 --> SPEC
    SPEC -- "Analysis" --> B1
    SPEC -- "Analysis" --> B2
```
Sources: [backend/build_binary.py:44-53](), [backend/voicebox-server.spec:64-98](), [.github/workflows/release.yml:105-130]()

---

# Page: GPU Backend Packaging and Runtime Management

# GPU Backend Packaging and Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [app/src/components/ServerSettings/GpuAcceleration.tsx](app/src/components/ServerSettings/GpuAcceleration.tsx)
- [backend/build_binary.py](backend/build_binary.py)
- [backend/requirements-mlx.txt](backend/requirements-mlx.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/routes/cuda.py](backend/routes/cuda.py)
- [backend/services/cuda.py](backend/services/cuda.py)
- [backend/tests/test_audioop_python313.py](backend/tests/test_audioop_python313.py)
- [backend/tests/test_cuda_download.py](backend/tests/test_cuda_download.py)
- [backend/tests/test_mlx_smoke.py](backend/tests/test_mlx_smoke.py)
- [backend/voicebox-server.spec](backend/voicebox-server.spec)
- [docs/content/docs/developer/building.mdx](docs/content/docs/developer/building.mdx)
- [docs/content/docs/overview/gpu-acceleration.mdx](docs/content/docs/overview/gpu-acceleration.mdx)
- [docs/content/docs/overview/introduction.mdx](docs/content/docs/overview/introduction.mdx)
- [justfile](justfile)
- [scripts/package_cuda.py](scripts/package_cuda.py)

</details>



Voicebox utilizes a **split-binary strategy** to manage the significant footprint of GPU runtime libraries—NVIDIA CUDA (~4 GB) and AMD ROCm (~2.1 GB). Instead of bundling these into the main installer, they are packaged into separate archives and managed at runtime. This allows for smaller initial downloads and independent caching of heavy GPU libraries across application updates.

## Split-Binary Strategy

Both NVIDIA (CUDA) and AMD (ROCm) backends are divided into two primary components to optimize distribution:

1.  **Server Core (`voicebox-server-{variant}.tar.gz`)**: Contains the FastAPI server executable and non-vendor dependencies. This is versioned with the application and redownloaded on each app update [backend/services/cuda.py:4-6](), [backend/services/rocm.py:4-6]().
2.  **Vendor Libs (`{variant}-libs-{version}.tar.gz`)**: Contains the heavy runtime libraries (e.g., cuBLAS for NVIDIA, HIP/Tensile for AMD). These are versioned independently (e.g., `cu128-v1` or `rocm6.3-v1`) and only redownloaded if the toolkit version or PyTorch major version changes [backend/services/cuda.py:36-38](), [backend/services/rocm.py:37-37]().

Archives are extracted into `{data_dir}/backends/{variant}/`, forming a complete PyInstaller `--onedir` directory structure that `torch` expects for GPU acceleration [backend/services/cuda.py:10-12](), [backend/services/rocm.py:10-12]().

### Packaging Workflow

Packaging scripts automate the splitting of a PyInstaller `--onedir` build into these archives by identifying vendor-specific dynamic libraries.

| Variant | Script | Identification Logic | Key Files Included |
| :--- | :--- | :--- | :--- |
| **CUDA** | `scripts/package_cuda.py` | `NVIDIA_DLL_PREFIXES` [scripts/package_cuda.py:28-43]() | `cublas.dll`, `cudnn.dll`, `cudart.dll`, `nvidia/` tree [scripts/package_cuda.py:69-82]() |
| **ROCm** | `scripts/package_rocm.py` | `is_rocm_file()` | `amdhip64.dll`, `rocblas.dll`, `miopen.dll`, `_rocm_sdk_core/` |

**Sources:** [scripts/package_cuda.py:1-20](), [backend/services/cuda.py:4-12](), [backend/services/rocm.py:1-12](), [backend/build_binary.py:47-52]()

## Runtime Management (`backend/services/cuda.py` & `rocm.py`)

The backend services manage the lifecycle of GPU binaries, including download, integrity verification, and activation.

### Implementation Logic

*   **Integrity Verification**: The service fetches a `.sha256` checksum from GitHub Releases and verifies the archive using `hashlib.sha256()` before extraction [backend/services/cuda.py:192-200](), [backend/services/rocm.py:194-202]().
*   **Version Tracking**: Installed versions are tracked via `cuda-libs.json` or `rocm-libs.json` manifests inside the respective backend directories [backend/services/cuda.py:95-97](), [backend/services/rocm.py:96-98]().
*   **Sequential Extraction**: Both Core and Libs archives are extracted into the same directory to maintain the relative paths required by the dynamic linker [backend/services/cuda.py:204-210]().
*   **Concurrency Control**: An `asyncio.Lock` (`_download_lock`) prevents race conditions between the auto-update background task and manual HTTP requests [backend/services/cuda.py:44-44](), [backend/services/rocm.py:45-45]().

### GPU Management Data Flow
Title: GPU Backend Lifecycle Flow
```mermaid
graph TD
    subgraph "Frontend [app/src/components/ServerSettings/GpuAcceleration.tsx]"
        UI["GpuAcceleration UI"]
        SSE_CUDA["SSE Cuda-Progress"]
        SSE_ROCM["SSE Rocm-Progress"]
    end

    subgraph "Backend Services [backend/services/]"
        CUDA["cuda.py: download_cuda_binary"]
        ROCM["rocm.py: download_rocm_binary"]
        PQ["get_progress_manager()"]
    end

    subgraph "Storage [backend/config.py: get_data_dir]"
        CDIR["/backends/cuda/"]
        RDIR["/backends/rocm/"]
    end

    UI -->|apiClient.downloadCudaBackend| CUDA
    UI -->|apiClient.downloadRocmBackend| ROCM
    CUDA -->|tarfile.extractall| CDIR
    ROCM -->|tarfile.extractall| RDIR
    CUDA -.->|update_progress| PQ
    ROCM -.->|update_progress| PQ
    PQ -.->|SSE Events| SSE_CUDA
    PQ -.->|SSE Events| SSE_ROCM
    SSE_CUDA -->|setDownloadProgress| UI
    SSE_ROCM -->|setRocmDownloadProgress| UI
```
**Sources:** [backend/services/cuda.py:44-58](), [backend/services/rocm.py:45-59](), [app/src/components/ServerSettings/GpuAcceleration.tsx:73-108](), [app/src/components/ServerSettings/GpuAcceleration.tsx:111-145]()

## GpuAcceleration UI

The `GpuAcceleration` component manages the user's transition between CPU and GPU backends.

### Key Functions
*   **Status Querying**: Uses `useQuery` to poll `apiClient.getCudaStatus()` and `apiClient.getRocmStatus()` every 10 seconds [app/src/components/ServerSettings/GpuAcceleration.tsx:30-53]().
*   **Download Orchestration**: Triggers background tasks via `handleDownloadCuda` and `handleDownloadRocm` which invoke the FastAPI routes [app/src/components/ServerSettings/GpuAcceleration.tsx:172-200]().
*   **SSE Tracking**: Subscribes to `/backend/cuda-progress` and `/backend/rocm-progress` for real-time extraction updates [app/src/components/ServerSettings/GpuAcceleration.tsx:73-145]().
*   **Restart Logic**: After a backend is downloaded, `handleRestart` calls `platform.lifecycle.restartServer()`. The Tauri layer then detects the presence of the GPU binary and launches it instead of the default CPU sidecar [app/src/components/ServerSettings/GpuAcceleration.tsx:202-220]().

**Sources:** [app/src/components/ServerSettings/GpuAcceleration.tsx:15-53](), [app/src/components/ServerSettings/GpuAcceleration.tsx:73-145](), [backend/routes/cuda.py:16-48](), [app/src/components/ServerSettings/GpuAcceleration.tsx:202-220]()

## Build Pipeline Integration

GPU backends are built as separate jobs in the CI/CD pipeline to accommodate specific hardware requirements (e.g., cu128 for RTX 50-series support).

### Release Pipeline Strategy
Title: GPU Build and Packaging Process
```mermaid
sequenceDiagram
    participant CI as GitHub Action [.github/workflows/release.yml]
    participant BP as backend/build_binary.py
    participant PKG as scripts/package_cuda.py
    participant GH as GitHub Releases

    Note over CI: Windows Runner
    CI->>CI: pip install torch --index-url cu128
    CI->>BP: python build_binary.py --cuda
    BP-->>CI: dist/voicebox-server-cuda/ (onedir)
    CI->>PKG: python scripts/package_cuda.py
    PKG-->>CI: voicebox-server-cuda.tar.gz (Core)
    PKG-->>CI: cuda-libs-cu128-v1.tar.gz (Libs)
    CI->>GH: Upload Archives + cuda-libs.json
```
**Sources:** [.github/workflows/release.yml:25-29](), [.github/workflows/release.yml:111-118](), [scripts/package_cuda.py:140-178](), [docs/content/docs/overview/gpu-acceleration.mdx:79-85]()

### Build Configuration
*   **`build_binary.py`**: Uses `--onedir` mode for CUDA and ROCm builds to allow the packaging scripts to identify and extract vendor DLLs [backend/build_binary.py:52-58]().
*   **Detection Fallbacks**: On Windows, the system detects NVIDIA and Intel Arc GPUs via WMI to guide the initial installation recommendation [justfile:98-109]().
*   **Environment Activation**: GPU binaries set `VOICEBOX_BACKEND_VARIANT` (to `cuda` or `rocm`) on startup, allowing the frontend to verify the active acceleration mode via the health check [backend/services/cuda.py:113-118](), [backend/services/rocm.py:114-119]().

**Sources:** [backend/build_binary.py:47-58](), [backend/services/cuda.py:113-118](), [backend/services/rocm.py:114-119](), [justfile:98-114]()

---

# Page: CI/CD Release Pipeline

# CI/CD Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/draft-release-notes/SKILL.md](.agents/skills/draft-release-notes/SKILL.md)
- [.agents/skills/release-bump/SKILL.md](.agents/skills/release-bump/SKILL.md)
- [.agents/skills/triage-prs/SKILL.md](.agents/skills/triage-prs/SKILL.md)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [backend/build_binary.py](backend/build_binary.py)
- [backend/requirements-mlx.txt](backend/requirements-mlx.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/tests/test_audioop_python313.py](backend/tests/test_audioop_python313.py)
- [backend/tests/test_mlx_smoke.py](backend/tests/test_mlx_smoke.py)
- [backend/voicebox-server.spec](backend/voicebox-server.spec)
- [justfile](justfile)

</details>



The Voicebox release pipeline automates the compilation of the Python backend into standalone binaries, the bundling of the Tauri desktop application, and the signing/notarization process for macOS and Windows. The pipeline is triggered via GitHub tags or manual dispatch and utilizes a matrix strategy to handle platform-specific dependencies such as MLX for Apple Silicon and a specialized split-binary strategy for CUDA and ROCm on Windows.

## Release Workflow Architecture

The pipeline defined in `.github/workflows/release.yml` orchestrates a multi-stage build process across three primary environments: macOS (ARM64), macOS (Intel), and Windows (x64).

### Build Matrix Strategy
The workflow uses a `strategy.matrix` to define specific configurations for each target platform:
*   **macos-latest**: Builds for `aarch64-apple-darwin` using Python 3.12 and the `mlx` backend [[.github/workflows/release.yml:17-20]]().
*   **macos-15-intel**: Builds for `x86_64-apple-darwin` using Python 3.12 and the `pytorch` backend [[.github/workflows/release.yml:21-24]]().
*   **windows-latest**: Builds for Windows x64 using Python 3.12 and the `pytorch` backend [[.github/workflows/release.yml:25-28]]().

### Release Data Flow
The following diagram illustrates the progression from source code to distributed artifacts.

**Figure 1: Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source_Space"
        ["Git Tag (v*)"] --> ["CHANGELOG.md"]
        [".bumpversion.cfg"] --> ["Version Sync"]
    end

    subgraph "Python_Build_PyInstaller"
        ["backend/requirements.txt"] --> ["build_binary.py"]
        ["voicebox-server.spec"] --> ["build_binary.py"]
        ["build_binary.py"] --> ["voicebox-server binary"]
    end

    subgraph "Frontend_Build_Bun"
        ["@voicebox/app"] --> ["tauri/dist"]
    end

    subgraph "Tauri_Bundling_Rust"
        ["tauri.conf.json"] --> ["Tauri Action"]
        ["tauri/src-tauri/binaries/"] --> ["Tauri Action"]
        ["Tauri Action"] --> ["Bundle (DMG/MSI/EXE)"]
    end

    ["voicebox-server binary"] --> ["tauri/src-tauri/binaries/"]
```
Sources: [[.github/workflows/release.yml:1-30]](), [[.github/workflows/release.yml:111-127]](), [[backend/build_binary.py:46-58]]()

---

## Environment Setup and Dependencies

### Python and ML Frameworks
The pipeline installs specific ML frameworks based on the target architecture:
*   **Linux (CI/Docker)**: Installs CPU-only PyTorch to minimize runner disk pressure [[.github/workflows/release.yml:76-79]]().
*   **Apple Silicon**: Installs MLX-specific dependencies from `backend/requirements-mlx.txt` [[.github/workflows/release.yml:89-92]](). It specifically uses `--no-deps` for `mlx-lm` and `mlx-audio` to avoid version conflicts with the core `transformers` cap [[.github/workflows/release.yml:102-103]](). A smoke test `backend/tests/test_mlx_smoke.py` is used to verify these `--no-deps` imports [[backend/tests/test_mlx_smoke.py:4-8]]().
*   **Windows**: Standard PyTorch installation via `pip` [[.github/workflows/release.yml:81-85]](). The `just setup-python` recipe automates this locally, detecting NVIDIA or Intel Arc GPUs to select the correct `torch` index [[justfile:102-108]]().
*   **Python 3.13 Support**: On Python 3.13+, the `audioop-lts` backport is explicitly required as `audioop` was removed from the standard library [[backend/requirements.txt:56]](). The build script adds `audioop` as a hidden import when building on 3.13 [[backend/tests/test_audioop_python313.py:69-95]]().

### Disk Space Management
Due to the large size of ML dependencies (PyTorch, LLVM), the workflow includes a "Free up disk space" step for Ubuntu-based runners, reclaiming ~25 GB by pruning preinstalled Android, .NET, and Haskell toolchains [[.github/workflows/release.yml:40-55]]().

---

## GPU Backend Packaging

Voicebox utilizes specialized build modes to distribute GPU-accelerated backends for CUDA and ROCm.

### Split-Binary Strategy
For CUDA and ROCm, `build_binary.py` switches to `--onedir` mode [[backend/build_binary.py:52]](). This allows the distribution to be split into:
1.  **Server Core**: Contains the executable and standard dependencies.
2.  **GPU Libs**: Contains large NVIDIA/AMD runtime libraries (e.g., `cublas`, `cudnn`, `hip`).

### Component Association: Build Logic
**Figure 2: Build Binary Mapping**
```mermaid
graph LR
    subgraph "backend_build_binary_py"
        ["build_server(cuda=True)"] -- "Sets" --> ["binary_name='voicebox-server-cuda'"]
        ["build_server(rocm=True)"] -- "Sets" --> ["binary_name='voicebox-server-rocm'"]
        ["is_apple_silicon()"] -- "Detects" --> ["platform.machine() == 'arm64'"]
    end

    subgraph "PyInstaller_Spec"
        ["voicebox-server.spec"] -- "Uses" --> ["pyi_rth_numpy_compat.py"]
        ["voicebox-server.spec"] -- "Uses" --> ["pyi_rth_torch_compiler_disable.py"]
        ["voicebox-server.spec"] -- "Excludes" --> ["nvidia.*"]
    end
```
Sources: [[backend/build_binary.py:20-58]](), [[backend/voicebox-server.spec:72-73]](), [[backend/voicebox-server.spec:64-76]]()

---

## Code Signing and Notarization

### macOS (Apple)
The pipeline handles Apple's security requirements by importing certificates and API keys:
1.  **Certificates**: The `APPLE_CERTIFICATE` (p12) is imported into the runner's keychain [[.github/workflows/release.yml:156-162]]().
2.  **API Keys**: The App Store Connect API key is written to `~/.appstoreconnect/private_keys/` for use by the Tauri bundler during the notarization phase [[.github/workflows/release.yml:147-155]]().

### Windows
Windows builds are bundled into MSI and EXE formats. The pipeline relies on Tauri's internal bundling logic to package the `voicebox-server.exe` and `voicebox-mcp.exe` sidecars located in `tauri/src-tauri/binaries/` [[.github/workflows/release.yml:111-130]]().

---

## Maintainer Automation Skills

Voicebox uses specialized agent skills to manage the release lifecycle via `.agents/skills/`:

*   **`triage-prs`**: Classifies open PRs into tiers (Merge, Candidate, Supersede, Defer) and manages the merge loop in an isolated worktree [[.agents/skills/triage-prs/SKILL.md:54-66]]().
*   **`draft-release-notes`**: Generates a narrative release story in the `[Unreleased]` section of `CHANGELOG.md` based on commits since the last tag [[.agents/skills/draft-release-notes/SKILL.md:42-51]]().
*   **`release-bump`**: Stamps the changelog, updates version strings via `.bumpversion.cfg`, and creates the tagged release commit [[.agents/skills/release-bump/SKILL.md:36-50]]().

### Version Synchronization
Version consistency is managed across the monorepo using `.bumpversion.cfg`:

| File Path | Code Entity |
| :--- | :--- |
| `tauri/src-tauri/tauri.conf.json` | `package > version` [[.agents/skills/release-bump/SKILL.md:89]]() |
| `tauri/src-tauri/Cargo.toml` | `[package] version` [[.agents/skills/release-bump/SKILL.md:90]]() |
| `package.json` (Root) | `"version"` [[.agents/skills/release-bump/SKILL.md:91]]() |
| `backend/__init__.py` | `__version__` [[.agents/skills/release-bump/SKILL.md:96]]() |

Sources: [[.agents/skills/release-bump/SKILL.md:82-97]]()

---

## Build Implementation Detail

### Sidecar Binary Preparation
Before the Tauri application is built, the Python server must be compiled into a platform-specific binary.
*   **macOS/Linux**: Executed via `scripts/build-server.sh` [[.github/workflows/release.yml:105-110]]().
*   **Windows**: Executed via `backend/build_binary.py`. This build process generates both the main server binary and the `voicebox-mcp.exe` shim [[.github/workflows/release.yml:111-118]](). The resulting executables are renamed with the Rust target triple (e.g., `voicebox-server-x86_64-pc-windows-msvc.exe`) and moved to the Tauri binaries directory [[.github/workflows/release.yml:119-130]]().

### Release Artifacts
The final step of the workflow uses `tauri-apps/tauri-action` to create the GitHub Release and upload generated bundles. It extracts release notes from `CHANGELOG.md` by matching the current version tag using a `bash` script step [[.github/workflows/release.yml:178-184]]().

Sources: [[.github/workflows/release.yml:178-200]](), [[.github/workflows/build-windows.yml:55-66]]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [Dockerfile](Dockerfile)
- [docker-compose.rocm.yml](docker-compose.rocm.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/plans/DOCKER_DEPLOYMENT.md](docs/plans/DOCKER_DEPLOYMENT.md)
- [docs/plans/OPENAI_SUPPORT.md](docs/plans/OPENAI_SUPPORT.md)
- [scripts/rocm-entrypoint.sh](scripts/rocm-entrypoint.sh)

</details>



The Voicebox Docker implementation provides a containerized environment for running the FastAPI backend and React frontend as a headless server. This deployment method is designed for high-consistency across Linux environments, supporting both CPU-only and GPU-accelerated (AMD ROCm) workloads without the need for the Tauri desktop shell.

## Multi-Stage Build Pipeline

The `Dockerfile` utilizes a 3-stage build process to minimize the final image size while ensuring all frontend and backend dependencies are correctly compiled.

### Stage 1: Frontend Build
This stage uses the `oven/bun` image to build the React application. It copies the monorepo configuration and the `web/` and `app/` directories [Dockerfile:13-21](). It performs a critical cleanup of the `package.json` to strip desktop-specific workspaces (`tauri`, `landing`) using `sed` and normalizes line endings to prevent build failures on Windows checkouts [Dockerfile:23-28](). Finally, it executes `vite build` to produce a static distribution in `web/dist` [Dockerfile:31]().

### Stage 2: Python Dependency Builder
This stage uses `python:3.11-slim` to compile and install heavy ML dependencies. It installs `build-essential` and `git` to support the installation of packages from source [Dockerfile:35-45](). Key components installed here include:
* **Torch Variants**: For ROCm builds, it specifically targets the ROCm wheel index (defaulting to version 6.3) for `torch` and `torchaudio` [Dockerfile:51-61]().
* **Standard Requirements**: Installed from `backend/requirements.txt` into a dedicated `/install` prefix [Dockerfile:63]().
* **Custom Engines**: `chatterbox-tts`, `hume-tada`, and `Qwen3-TTS` (the latter directly from the GitHub repository) are installed with `--no-deps` or from source to ensure specific version compatibility [Dockerfile:64-67]().

### Stage 3: Runtime Environment
The final stage assembles the application into a secure, minimal runtime.
* **Security**: Creates a non-root `voicebox` user and group [Dockerfile:73-75]().
* **System Deps**: Installs `ffmpeg` for audio processing, `curl` for health checks, and `gosu` for privilege dropping [Dockerfile:80-84]().
* **Assembly**: Copies the pre-installed Python packages from Stage 2 into `/usr/local` [Dockerfile:87]() and the built frontend from Stage 1 into `/app/frontend/` [Dockerfile:93]().
* **Execution**: Runs the server using `uvicorn` on port `17493`, binding to `0.0.0.0` for container networking [Dockerfile:113]().

### Docker Build Data Flow

Title: Docker Build and Asset Flow
```mermaid
graph TD
    subgraph "Stage 1: Frontend (oven/bun)"
        A["bun install"] --> B["vite build"]
        B --> C["/web/dist (Static Assets)"]
    end

    subgraph "Stage 2: Backend Builder (python:3.11-slim)"
        D["pip install requirements.txt"] --> E["pip install Qwen3-TTS"]
        E --> F["/install (Python Site-Packages)"]
    end

    subgraph "Stage 3: Runtime (python:3.11-slim)"
        C --> G["/app/frontend/"]
        F --> H["/usr/local/"]
        I["backend/ code"] --> J["/app/backend/"]
        K["scripts/rocm-entrypoint.sh"] --> L["ENTRYPOINT"]
        G & H & J & L --> M["uvicorn backend.main:app"]
    end
```
Sources: [Dockerfile:13-113]()

## Orchestration with Docker Compose

The `docker-compose.yml` file defines the service configuration, network isolation, and resource constraints for the deployment.

### Volume Mounts and Persistence
To ensure data persistence and avoid redundant downloads, three primary volumes are utilized:
1. **Bind Mount (`./output`)**: Maps the host's output directory to `/app/data/generations` for easy access to generated audio [docker-compose.yml:16-20]().
2. **Named Volume (`voicebox-data`)**: Stores the SQLite database, voice profiles, and general cache at `/app/data` [docker-compose.yml:22-23]().
3. **Named Volume (`huggingface-cache`)**: Persists downloaded model weights (e.g., Qwen, Whisper) at `/home/voicebox/.cache/huggingface` [docker-compose.yml:25-26]().

### Network and Exposure
The container listens on its native port `17493` internally [Dockerfile:100](). In the `docker-compose.yml`, this is mapped to `127.0.0.1:17600` on the host to avoid conflicts with local development or installed instances of Voicebox [docker-compose.yml:11-14]().

### Resource Management
The default configuration imposes limits to prevent host resource exhaustion:
* **CPUs**: 4 [docker-compose.yml:38]().
* **Memory**: 8G [docker-compose.yml:39]().

Sources: [docker-compose.yml:1-48](), [Dockerfile:100]()

## GPU Acceleration

Voicebox supports hardware acceleration within Docker, with a primary focus on AMD ROCm through an overlay configuration.

### AMD ROCm Support
The `docker-compose.rocm.yml` overlay enables AMD GPU passthrough:
* **Build Args**: Sets `PYTORCH_VARIANT: rocm` and allows specifying the `ROCM_VERSION` (defaulting to 6.3 for RDNA1-3) [docker-compose.rocm.yml:14-16]().
* **Device Access**: Passes `/dev/kfd` and `/dev/dri` to the container [docker-compose.rocm.yml:18-20]().
* **Environment**: Allows overriding `HSA_OVERRIDE_GFX_VERSION` to support different RDNA architectures (e.g., `11.0.0` for RDNA3) and tunes the HIP allocator [docker-compose.rocm.yml:22-37]().
* **Kernel Cache**: Redirects MIOpen kernel caches to persistent storage to prevent `miopenStatusUnknownError` and sets `MIOPEN_FIND_MODE=FAST` to avoid system stuttering on newer RDNA4 hardware [docker-compose.rocm.yml:38-48]().

### Entrypoint and Permissions
The `scripts/rocm-entrypoint.sh` script dynamically detects the GID of the GPU device nodes (`/dev/kfd`, `/dev/dri/render*`) on the host [scripts/rocm-entrypoint.sh:5-7](). It ensures the `voicebox` user inside the container has the necessary group memberships to access the hardware before dropping root privileges via `gosu` [scripts/rocm-entrypoint.sh:9-15]().

Sources: [docker-compose.rocm.yml:1-49](), [scripts/rocm-entrypoint.sh:1-15](), [Dockerfile:110-112]()

## Headless Usage and Health Monitoring

The Docker image is designed for "headless" operation, where the FastAPI backend serves the React frontend directly.

### Health Check Implementation
The `Dockerfile` includes a health check that polls the `/health` endpoint every 30 seconds using `curl` [Dockerfile:103-104](). If the FastAPI server hangs, Docker will mark the container as unhealthy and trigger a restart as defined by the `restart: unless-stopped` policy [docker-compose.yml:9]().

### Architecture Mapping: Docker to Code

Title: Docker Runtime to Backend Entity Mapping
```mermaid
graph TD
    subgraph "Docker Container Environment"
        Port["Port 17493"]
        V1["/app/data/generations"]
        V2["/app/data"]
        Env["LOG_LEVEL=info"]
    end

    subgraph "FastAPI Application (backend/main.py)"
        Route1["/health"]
        Route2["StaticFiles('/app/frontend')"]
        App["create_app()"]
    end

    Port --> Route1
    Port --> Route2
    V1 --> Route2
    V2 --> DB["SQLAlchemy Session (database.py)"]
    Env --> App

    subgraph "Code Entities"
        Health_Fn["backend/routes/health.py"]
        Base_Model["backend/database.py"]
        Config["backend/config.py"]
    end

    Route1 --- Health_Fn
    DB --- Base_Model
    App --- Config
```

Sources: [Dockerfile:92-113](), [docker-compose.yml:1-34](), [scripts/rocm-entrypoint.sh:1-15]()

---

# Page: Landing Page and Documentation Site

# Landing Page and Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [docs/README.md](docs/README.md)
- [docs/app/[[...slug]]/layout.tsx](docs/app/[[...slug]]/layout.tsx)
- [docs/app/[[...slug]]/page.tsx](docs/app/[[...slug]]/page.tsx)
- [docs/content/docs/overview/docker.mdx](docs/content/docs/overview/docker.mdx)
- [docs/lib/source.ts](docs/lib/source.ts)
- [landing/src/app/page.tsx](landing/src/app/page.tsx)
- [landing/src/components/ApiSection.tsx](landing/src/components/ApiSection.tsx)
- [landing/src/components/Footer.tsx](landing/src/components/Footer.tsx)
- [landing/src/components/Navbar.tsx](landing/src/components/Navbar.tsx)

</details>



The Voicebox project maintains two primary web-facing properties: the **Landing Page** (voicebox.sh) and the **Documentation Site** (docs.voicebox.sh). These sites serve as the entry points for users to discover the product, download the application, and for developers to integrate with the local REST API.

Both sites are hosted within the monorepo as distinct workspaces using Next.js, as defined in the root workspace configuration [bun.lock:76-106]().

## System Architecture Overview

The following diagram illustrates the relationship between the web properties, the GitHub API for distribution data, and the local Voicebox server instance.

### Web and Distribution Flow
```mermaid
graph TD
    subgraph "Public_Web_Space"
        LP["@voicebox/landing (Next.js)"]
        DOCS["@voicebox/docs (Fumadocs)"]
    end

    subgraph "External_APIs"
        GH["GitHub API (api.github.com)"]
    end

    subgraph "User_Environment"
        APP["Voicebox Desktop (Tauri)"]
        SRV["voicebox-server (FastAPI)"]
        LOCAL_DOCS["OpenAPI Swagger UI"]
    end

    LP -- "fetch /api/releases & /api/stars" --> GH
    LP -- "Download Routing" --> APP
    DOCS -- "Technical Guides" --> SRV
    SRV -- "serves UI at port 17493" --> LOCAL_DOCS
    LP -- "links to docs.voicebox.sh" --> DOCS
    LP -- "links to localhost:17493/docs" --> LOCAL_DOCS
```
Sources: [landing/src/app/page.tsx:24-37](), [landing/src/components/Navbar.tsx:19-31](), [landing/src/components/ApiSection.tsx:121-129](), [docs/README.md:21-26](), [docs/content/docs/overview/docker.mdx:18-18]()

## Landing Page
The landing page (`@voicebox/landing`) is a high-performance Next.js application designed to showcase the application's capabilities and facilitate downloads. It features interactive components that mock the application's UI to provide a "preview" experience without requiring a local installation.

### Key Capabilities
*   **Dynamic Release Management**: The site queries internal API routes (`/api/releases`) which proxy the GitHub API to determine the latest version and total download counts [landing/src/app/page.tsx:24-33]().
*   **Platform-Specific Routing**: It provides specific download links for macOS (Apple Silicon/Intel), Windows, and Linux via query parameters like `?platform=macArm` [landing/src/app/page.tsx:174-210]().
*   **API Showcase**: Provides a reference to the built-in REST API that runs on `127.0.0.1:17493`, including a `CURL_SNIPPET` for quick testing [landing/src/components/ApiSection.tsx:11-36]().
*   **Interactive Components**: Includes the `ControlUI`, `VoiceCreator`, and `CaptureSection` components which demonstrate the speech generation and dictation workflow [landing/src/app/page.tsx:128-144]().
*   **Navigation and Discovery**: The `Navbar` provides links to features, pricing, the blog, and external documentation [landing/src/components/Navbar.tsx:50-96]().

For details, see [Landing Page](#7.1).

Sources: [landing/src/app/page.tsx:20-40](), [landing/src/components/ApiSection.tsx:59-80](), [landing/src/components/Navbar.tsx:49-97]()

## Documentation Site
The documentation site (`@voicebox/docs`) is built using **Fumadocs**, a specialized framework for building documentation with Next.js [docs/README.md:1-4](). It serves as the central repository for technical guides, API references, and deployment instructions.

### Content and Structure
*   **MDX-Based Content**: All documentation is written in MDX, allowing for rich interactive components like `<Callout />` within the technical text [docs/content/docs/overview/docker.mdx:20-22]().
*   **Source Adapter**: Uses a custom `loader` in `lib/source.ts` to transform the `content/docs` directory into a searchable, hierarchical page tree [docs/lib/source.ts:6-10]().
*   **Deployment Guides**: Covers advanced topics such as Docker deployment, GPU acceleration (NVIDIA/AMD), and reverse proxy configurations [docs/content/docs/overview/docker.mdx:108-179]().

### Integration Points
The documentation bridges the gap between the static site and the live application:
1.  **OpenAPI Reference**: Directs users to the `/docs` endpoint of their local `voicebox-server` for real-time API testing [landing/src/components/ApiSection.tsx:121-131]().
2.  **AI-Assisted Actions**: Provides `MarkdownCopyButton` and `ViewOptionsPopover` components in `docs/app/[[...slug]]/page.tsx` for processing page content for AI consumption [docs/app/[[...slug]]/page.tsx:5-36]().

For details, see [Documentation Site](#7.2).

Sources: [docs/README.md:1-30](), [docs/app/[[...slug]]/layout.tsx:1-11](), [docs/content/docs/overview/docker.mdx:6-10]()

## Code Entity Mapping

The following table maps conceptual landing/docs features to their specific implementation files in the codebase.

| Feature | Implementation File | Responsibility |
| :--- | :--- | :--- |
| **Release Fetching** | `landing/src/app/page.tsx` | Calls `/api/releases` to update `version` and `totalDownloads`. [landing/src/app/page.tsx:24-37]() |
| **API Reference** | `landing/src/components/ApiSection.tsx` | Displays `ENDPOINTS` and `CURL_SNIPPET` for the local server. [landing/src/components/ApiSection.tsx:11-36]() |
| **Docs Loader** | `docs/lib/source.ts` | Configures Fumadocs `source` and `loader` for content. [docs/lib/source.ts:1-10]() |
| **Global Nav** | `landing/src/components/Navbar.tsx` | Handles GitHub `starCount` fetching and cross-site navigation. [landing/src/components/Navbar.tsx:16-31]() |
| **Footer Links** | `landing/src/components/Footer.tsx` | Links to `DONATE_URL`, `GITHUB_REPO`, and community tokens. [landing/src/components/Footer.tsx:5-11]() |
| **Docker Docs** | `docs/content/docs/overview/docker.mdx` | Defines the environment variables and volumes for containerized use. [docs/content/docs/overview/docker.mdx:74-107]() |

### Data Flow: Site to Repository
```mermaid
sequenceDiagram
    participant U as User Browser
    participant N as Next.js App (@voicebox/landing)
    participant G as GitHub API
    participant D as Fumadocs (@voicebox/docs)

    U->>N: Request Home Page
    N->>G: fetch /api/releases
    G-->>N: latest version info
    N-->>U: Render Hero with version string

    U->>D: Request /docs/overview/docker
    D->>D: source.getPage(['overview', 'docker'])
    D-->>U: Render MDX content
```
Sources: [landing/src/app/page.tsx:26-34](), [docs/lib/source.ts:6-10](), [docs/app/[[...slug]]/page.tsx:10-15]()

---

# Page: Landing Page

# Landing Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/ui/circle-button.tsx](app/src/components/ui/circle-button.tsx)
- [bun.lock](bun.lock)
- [landing/public/tutorials/05YBqrWTLQ0.jpg](landing/public/tutorials/05YBqrWTLQ0.jpg)
- [landing/public/tutorials/PyMx4L9mky4.jpg](landing/public/tutorials/PyMx4L9mky4.jpg)
- [landing/public/tutorials/RRRBxNXgeKQ.jpg](landing/public/tutorials/RRRBxNXgeKQ.jpg)
- [landing/src/app/api/releases/route.ts](landing/src/app/api/releases/route.ts)
- [landing/src/app/globals.css](landing/src/app/globals.css)
- [landing/src/app/page.tsx](landing/src/app/page.tsx)
- [landing/src/components/ApiSection.tsx](landing/src/components/ApiSection.tsx)
- [landing/src/components/ControlUI.tsx](landing/src/components/ControlUI.tsx)
- [landing/src/components/DownloadSection.tsx](landing/src/components/DownloadSection.tsx)
- [landing/src/components/Features.tsx](landing/src/components/Features.tsx)
- [landing/src/components/Footer.tsx](landing/src/components/Footer.tsx)
- [landing/src/components/Header.tsx](landing/src/components/Header.tsx)
- [landing/src/components/LandingAudioPlayer.tsx](landing/src/components/LandingAudioPlayer.tsx)
- [landing/src/components/Navbar.tsx](landing/src/components/Navbar.tsx)
- [landing/src/components/TutorialsSection.tsx](landing/src/components/TutorialsSection.tsx)
- [landing/src/components/VoiceCreator.tsx](landing/src/components/VoiceCreator.tsx)
- [landing/src/components/ui/button.tsx](landing/src/components/ui/button.tsx)
- [landing/src/components/ui/card.tsx](landing/src/components/ui/card.tsx)
- [landing/src/components/ui/feature-card.tsx](landing/src/components/ui/feature-card.tsx)
- [landing/src/components/ui/hero.tsx](landing/src/components/ui/hero.tsx)
- [landing/src/components/ui/section.tsx](landing/src/components/ui/section.tsx)
- [landing/src/lib/releases.ts](landing/src/lib/releases.ts)

</details>



The Voicebox landing page (`voicebox.sh`) is a Next.js application designed to showcase the capabilities of the voice cloning studio, provide direct download links for various platforms, and document the local REST API capabilities. It utilizes a "local-first" strategy, emphasizing that all models run on the user's hardware.

## Architecture and Data Flow

The landing page acts as a bridge between the GitHub repository (the source of truth for releases and stars) and the end-user. It uses Next.js Route Handlers to proxy and cache GitHub API requests to avoid rate limiting and improve performance.

### GitHub Data Integration
The landing page fetches dynamic data (version numbers, download counts, and star counts) from GitHub to ensure the UI is always up-to-date with the latest stable release.

Title: GitHub Data Integration Flow
```mermaid
graph TD
    subgraph "Next.js Frontend"
        Home["Home Component (page.tsx)"]
        Navbar["Navbar Component"]
    end

    subgraph "Next.js API Routes"
        RelAPI["/api/releases/route.ts"]
        StarAPI["/api/stars/route.ts"]
    end

    subgraph "Lib Utilities (releases.ts)"
        RelLib["getLatestRelease()"]
        StarLib["getStarCount()"]
        TotalLib["getTotalDownloads()"]
    end

    subgraph "External"
        GH["GitHub API (api.github.com)"]
    end

    Home -- "fetch(/api/releases)" --> RelAPI
    Navbar -- "fetch(/api/stars)" --> StarAPI
    RelAPI -- "calls" --> RelLib
    StarAPI -- "calls" --> StarLib
    RelLib -- "calls" --> TotalLib
    RelLib -- "GET /releases/latest" --> GH
    StarLib -- "GET /repos/jamiepine/voicebox" --> GH
    TotalLib -- "GET /releases (paginated)" --> GH
```
Sources: [landing/src/app/page.tsx:25-38](), [landing/src/components/Navbar.tsx:19-31](), [landing/src/lib/releases.ts:30-105](), [landing/src/lib/releases.ts:114-156](), [landing/src/app/api/releases/route.ts:6-14]()

## Key Components

### 1. Navbar & Footer
The `Navbar` provides navigation to feature sections and external links. It includes a dynamic GitHub star counter that formats counts (e.g., "1.2k") using `formatStarCount` [landing/src/components/Navbar.tsx:8-14](). The `Footer` contains project metadata and links to related projects like Spacebot and Spacedrive [landing/src/components/Footer.tsx:149-173](). Both components integrate links for the `$VOICEBOX` community token and donation options [landing/src/components/Navbar.tsx:100-120](), [landing/src/components/Footer.tsx:32-42]().

### 2. ControlUI & VoiceCreator
These components provide visual mockups of the actual Voicebox desktop application.
*   **ControlUI**: Displays a simulated interface of the generation settings, including engine selection and paralinguistic sliders [landing/src/app/page.tsx:129-132](). It uses a `DEMO_SCRIPT` to animate the selection of profiles like "Jarvis" or "Morgan Freeman" followed by simulated text generation [landing/src/components/ControlUI.tsx:118-163]().
*   **VoiceCreator**: Showcases the voice cloning workflow, emphasizing the "Clone any voice, in seconds" value proposition [landing/src/app/page.tsx:139]().

### 3. Features & Animations
The `Features` component utilizes Framer Motion to animate core value propositions.
*   **VoiceCloningAnimation**: A 3-phase animation (Sample selection -> Waveform processing -> Ready state) [landing/src/components/Features.tsx:46-112]().
*   **StoriesEditorAnimation**: Simulates a multi-track DAW interface, performing actions like "Move clip" and "Split clip" on a timeline [landing/src/components/Features.tsx:175-235]().

### 4. ApiSection
This section documents the built-in REST API that the Voicebox server exposes on `http://127.0.0.1:17493`. It highlights that every local engine becomes an endpoint, allowing for integration into games and tools without per-character fees.

Key endpoints documented in the UI:
*   `POST /generate`: Speech generation.
*   `POST /generate/{id}/cancel`: Cancellation of active tasks.
*   `GET /profiles`: Listing voice identities.
*   `GET /models/status`: Model catalog and download state.
*   `GET /health`: Server health check.

Sources: [landing/src/components/ApiSection.tsx:11-19](), [landing/src/components/ApiSection.tsx:71-78](), [landing/src/components/ApiSection.tsx:97-98]()

### 5. LandingAudioPlayer
A specialized audio player using `wavesurfer.js` [landing/src/components/LandingAudioPlayer.tsx:5]() to demonstrate voice quality. It includes logic to handle "AudioContext unlocking" required by mobile browsers (specifically iOS Safari) to allow programmatic playback after a user gesture [landing/src/components/LandingAudioPlayer.tsx:18-54]().

Title: Audio Player Initialization
```mermaid
sequenceDiagram
    participant U as User
    participant LAP as LandingAudioPlayer
    participant WS as WaveSurfer.js
    participant AC as AudioContext

    U->>LAP: Clicks Play
    LAP->>LAP: unlockAudioContext()
    LAP->>AC: Create dummy buffer & start source
    LAP->>WS: WaveSurfer.create({container, waveColor, ...})
    WS-->>LAP: 'ready' event
    LAP->>WS: ws.play()
```
Sources: [landing/src/components/LandingAudioPlayer.tsx:115-126](), [landing/src/components/LandingAudioPlayer.tsx:186-212](), [landing/src/components/LandingAudioPlayer.tsx:41-51]()

### 6. TutorialsSection
Displays a grid of community-created YouTube tutorials [landing/src/components/TutorialsSection.tsx:133-141](). It uses a static `TUTORIALS` array containing video IDs, titles, and authors, such as Kevin Stratvert's walkthrough [landing/src/components/TutorialsSection.tsx:12-49]().

## Release and Download Routing

The system automatically detects the latest assets from GitHub releases to provide direct download links for different architectures.

### Release Information Logic (`releases.ts`)
The `getLatestRelease` function parses GitHub release assets using filename patterns:

| Platform | Pattern Match | Target Extension |
| :--- | :--- | :--- |
| **macOS (ARM)** | `aarch64` or `arm64` | `.dmg` |
| **macOS (Intel)** | `x64` | `.dmg` |
| **Windows** | N/A | `.msi` |
| **Linux** | N/A | `.appimage` or `.deb` |

Sources: [landing/src/lib/releases.ts:65-73]()

### Download Fallbacks
If the GitHub API fails or assets are missing, the system constructs URLs based on the version tag using a standard naming convention defined in `getLatestRelease`:
*   **Windows**: `voicebox_{version}_x64_en-US.msi` [landing/src/lib/releases.ts:91]()
*   **macOS ARM**: `Voicebox_{version}_aarch64.dmg` [landing/src/lib/releases.ts:87]()
*   **macOS Intel**: `Voicebox_{version}_x64.dmg` [landing/src/lib/releases.ts:89]()

The `DownloadSection` component maps these links to UI cards for user selection [landing/src/components/DownloadSection.tsx:39-68](). In the current configuration, Linux is marked as disabled in the UI [landing/src/components/DownloadSection.tsx:29-30]().

## Styling and Animations
The landing page uses Tailwind CSS with a custom "dark" theme defined in `globals.css` that uses slightly warm-tinted dark surfaces (e.g., `--background: 30 4% 4%`) [landing/src/app/globals.css:31-76](). It implements a staggered fade-in effect for hero elements using the `fade-in` utility class and CSS animations [landing/src/app/globals.css:102-116]().

Sources: [landing/src/app/page.tsx:45-133](), [landing/src/app/globals.css:31-76](), [landing/src/lib/releases.ts:80-94]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/app/[[...slug]]/layout.tsx](docs/app/[[...slug]]/layout.tsx)
- [docs/app/[[...slug]]/page.tsx](docs/app/[[...slug]]/page.tsx)
- [docs/app/llms.mdx/docs/[[...slug]]/route.ts](docs/app/llms.mdx/docs/[[...slug]]/route.ts)
- [docs/bun.lock](docs/bun.lock)
- [docs/cli.json](docs/cli.json)
- [docs/components/ai/page-actions.tsx](docs/components/ai/page-actions.tsx)
- [docs/components/ui/button.tsx](docs/components/ui/button.tsx)
- [docs/components/ui/popover.tsx](docs/components/ui/popover.tsx)
- [docs/content/docs/api-reference/meta.json](docs/content/docs/api-reference/meta.json)
- [docs/content/docs/developer/meta.json](docs/content/docs/developer/meta.json)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/overview/docker.mdx](docs/content/docs/overview/docker.mdx)
- [docs/content/docs/overview/meta.json](docs/content/docs/overview/meta.json)
- [docs/lib/source.ts](docs/lib/source.ts)
- [docs/package.json](docs/package.json)

</details>



The Voicebox documentation site is a high-performance, MDX-based technical resource built using **Fumadocs** and **Next.js**. It serves as the primary source of truth for both end-user guides and deep technical specifications for developers. The site is located within the `docs/` workspace of the monorepo and features specialized AI-assisted page actions for developer productivity.

## Site Structure and Hierarchy

The documentation is organized into three primary sections defined in the root metadata: `overview`, `api-reference`, and `developer` [docs/content/docs/meta.json:1-4]().

### Content Organization
The content is authored in MDX and organized hierarchically in the filesystem. Navigation and page ordering are controlled via `meta.json` files in each directory.

| Section | Purpose | Key Pages |
| :--- | :--- | :--- |
| **Overview** | User-facing guides and installation | `introduction`, `gpu-acceleration`, `docker`, `voice-cloning`, `generating-speech`, `mcp-server` [docs/content/docs/overview/meta.json:4-24]() |
| **API Reference** | Technical REST API documentation | `general`, `profiles`, `generation`, `history`, `models` [docs/content/docs/api-reference/meta.json:1-5]() |
| **Developer** | Internal architecture and contribution | `setup`, `architecture`, `tts-engines`, `effects-pipeline`, `model-management` [docs/content/docs/developer/meta.json:4-19]() |

### Documentation Configuration
The site uses `fumadocs-mdx` for content processing. The configuration in `source.config.ts` (implied by `package.json` scripts) defines the source directory and utilizes standard schemas for frontmatter validation [docs/package.json:6-9](). The layout is managed by `DocsLayout` which consumes a `pageTree` generated from the filesystem via the `source` loader [docs/app/[[...slug]]/layout.tsx:1-11]().

## Data Flow: Content to Component

The documentation engine transforms MDX files into interactive React pages. A specialized `loader` from `fumadocs-core` provides the interface to access this content, integrated with Lucide icons [docs/lib/source.ts:6-10]().

**Documentation Build Pipeline**
```mermaid
graph TD
    subgraph "Content_Space"
        MDX[".mdx Files"]
        META["meta.json (Ordering)"]
        DOCS_META["docs/content/docs/meta.json"]
    end

    subgraph "Processing_Layer"
        MDX_PROC["fumadocs-mdx Compiler"]
        SOURCE_LOADER["docs/lib/source.ts (loader)"]
    end

    subgraph "UI_Layer_(Next.js)"
        LAYOUT["docs/app/[[...slug]]/layout.tsx"]
        PAGE["docs/app/[[...slug]]/page.tsx"]
        ACTIONS["docs/components/ai/page-actions.tsx"]
    end

    MDX --> MDX_PROC
    META --> SOURCE_LOADER
    DOCS_META --> SOURCE_LOADER
    MDX_PROC --> SOURCE_LOADER
    SOURCE_LOADER --> LAYOUT
    SOURCE_LOADER --> PAGE
    PAGE --> ACTIONS
```
Sources: [docs/lib/source.ts:6-10](), [docs/app/[[...slug]]/layout.tsx:5-11](), [docs/content/docs/meta.json:1-4](), [docs/package.json:6-7]()

## AI-Assisted Page Actions

Voicebox documentation includes custom components designed to facilitate AI interaction and developer workflows. These are integrated directly into the page header in `docs/app/[[...slug]]/page.tsx` [docs/app/[[...slug]]/page.tsx:33-36]().

*   **MarkdownCopyButton**: Implements an asynchronous fetch to retrieve the raw MDX content of the current page, caching the result in a local `Map` to optimize subsequent requests [docs/components/ai/page-actions.tsx:9-38]().
*   **ViewOptionsPopover**: Provides additional viewing and editing options, including direct links to the source file on GitHub, and deep-links to AI tools like Scira AI and ChatGPT with pre-populated prompts [docs/components/ai/page-actions.tsx:60-165]().
*   **LLM Context Route**: A specialized utility function `getLLMText` provides a clean text version of documentation pages (including the title and processed body) specifically optimized for Large Language Models [docs/lib/source.ts:21-27]().

## Technical Stack

The `docs` package is a standalone Next.js application within the monorepo using React 19 and Next.js 16 [docs/package.json:11-24]().

| Dependency | Purpose |
| :--- | :--- |
| `fumadocs-ui` | Core UI components for the documentation shell and layout [docs/package.json:17-17]() |
| `fumadocs-core` | Headless logic for content loading and search [docs/package.json:14-14]() |
| `fumadocs-openapi` | Support for rendering OpenAPI/Swagger specifications [docs/package.json:16-16]() |
| `shiki` | High-performance syntax highlighting for code blocks [docs/package.json:22-22]() |
| `radix-ui` | Underlying primitive components for popovers [docs/package.json:12-12]() |

### Build and Development
The documentation utilizes `bun` for package management and script execution:
*   `bun run dev`: Starts the development server with MDX watching [docs/package.json:7-7]().
*   `bun run build`: Executes `fumadocs-mdx` to generate the content collection before running `next build` [docs/package.json:6-6]().

## Code Entity Mapping

The documentation site structure maps directly to internal system components, ensuring that developers can find implementation details for any documented feature.

**System Mapping: Docs to Code**
```mermaid
classDiagram
    class DocumentationPage {
        +String path
        +MDXContent data
    }
    class DocsPackage {
        +source_ts_loader loader
        +layout_tsx_DocsLayout DocsLayout
        +MarkdownCopyButton copyAction
    }
    class VoiceboxBackend {
        +VoiceProfile SQLAlchemyModel
        +Generation SQLAlchemyModel
        +TTSBackend Protocol
        +TaskQueue Service
    }

    DocumentationPage --|> DocsPackage : "Managed by"
    DocumentationPage ..> VoiceboxBackend : "Documents Entities in"

    note for DocumentationPage "e.g. docs/content/docs/overview/docker.mdx"
    note for DocsPackage "docs/lib/source.ts"
    note for VoiceboxBackend "backend/database/models.py"
```
Sources: [docs/lib/source.ts:6-10](), [docs/app/[[...slug]]/layout.tsx:5-11](), [docs/components/ai/page-actions.tsx:11-19]()

### Documentation Content Examples
The site covers complex technical features such as:
*   **Docker Deployment**: Documents the 3-stage build process (Frontend build with Bun/Vite, Backend dependency installation, and Runtime combination), GPU acceleration for NVIDIA (CUDA) and AMD (ROCm), and network exposure via `docker-compose.yml` [docs/content/docs/overview/docker.mdx:24-143]().
*   **Volume Management**: Explains the persistence strategy for `./output` (generations), `voicebox-data` (profiles/database), and `huggingface-cache` (models) to prevent re-downloads [docs/content/docs/overview/docker.mdx:98-106]().

Sources: [docs/package.json:1-35](), [docs/lib/source.ts:1-28](), [docs/content/docs/meta.json:1-5](), [docs/content/docs/overview/meta.json:1-25](), [docs/content/docs/developer/meta.json:1-21](), [docs/content/docs/overview/docker.mdx:1-241](), [docs/components/ai/page-actions.tsx:1-167]().

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md)
- [backend/tests/README.md](backend/tests/README.md)
- [backend/tests/__init__.py](backend/tests/__init__.py)
- [backend/tests/test_qwen_download.py](backend/tests/test_qwen_download.py)
- [backend/tests/test_whisper_download.py](backend/tests/test_whisper_download.py)
- [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)
- [docs/content/docs/overview/troubleshooting.mdx](docs/content/docs/overview/troubleshooting.mdx)

</details>



The Voicebox testing strategy is designed to ensure stability across a complex stack involving a FastAPI backend, ML model inference, and a Tauri-based desktop frontend. Testing is divided into lightweight unit tests for core utilities and heavyweight End-to-End (E2E) tests that validate model generation against frozen binaries.

## Backend Unit and Integration Tests

The backend test suite focuses on isolating and validating critical logic within the Python layer without necessarily requiring full GPU hardware. These tests cover audio processing, security configurations, and task management.

Key test areas include:
*   **Audio Preprocessing**: Validating `preprocess_reference_audio` and `validate_and_load_reference_audio` to ensure uploaded voice samples are normalized, DC-offset is removed, and silence is trimmed correctly [backend/utils/audio.py:56-112]().
*   **CORS Security**: Ensuring the `CORSMiddleware` correctly restricts origins to local development ports and authorized Tauri schemes, while respecting the `VOICEBOX_CORS_ORIGINS` environment variable [backend/main.py:112-134]().
*   **Progress Tracking**: Specialized tests for `MLXTTSBackend` and `HFProgressTracker` to verify that SSE (Server-Sent Events) correctly report download progress by patching `tqdm` before model imports [backend/tests/test_qwen_download.py:1-15]().
*   **Task Management**: Scripts allow developers to inspect the internal state of the `TaskManager` and `ProgressManager` during complex operations, such as task cancellation [backend/tests/README.md:43-50]().
*   **ROCm/AMD Detection**: Validation of AMD GPU detection and the activation of ROCm-specific backends for Windows and Linux [backend/tests/test_rocm_backends.py:1-20]().

For details, see [Backend Unit and Integration Tests](#8.1).

### Audio Processing Validation
| Test Function | Target Logic | Verification |
|---|---|---|
| `test_peak_cap_scales_hot_input` | `preprocess_reference_audio` | Caps audio at 0.95 peak [backend/tests/test_audio_preprocess.py:32-35](). |
| `test_dc_offset_removed` | `preprocess_reference_audio` | Ensures mean amplitude is near zero [backend/tests/test_audio_preprocess.py:44-47](). |
| `test_validate_rejects_too_short` | `validate_and_load_reference_audio` | Rejects samples < 0.5s [backend/tests/test_audio_preprocess.py:100-109](). |

**Sources:** [backend/tests/test_audio_preprocess.py:1-113](), [backend/tests/README.md:1-59](), [backend/tests/test_qwen_download.py:1-92](), [backend/utils/audio.py:56-112]().

## E2E Model Tests

E2E tests are the most critical part of the Voicebox quality assurance pipeline. They exercise the full generation stack—from the FastAPI REST layer down to the model weights—using the actual frozen PyInstaller binaries that users run.

The `test_all_models_e2e.py` script executes a comprehensive matrix of generation runs [backend/tests/E2E_MODEL_TEST_DESIGN.md:7-22](). It covers:
*   **Engine Variety**: Testing `qwen`, `qwen_custom_voice`, `luxtts`, `chatterbox`, `chatterbox_turbo`, `tada`, and `kokoro` [backend/tests/test_all_models_e2e.py:54-65]().
*   **Profile Types**: Validating both `cloned` (requiring reference audio) and `preset` voice profiles [backend/tests/E2E_MODEL_TEST_DESIGN.md:24-27]().
*   **Binary Lifecycle**: The test script can auto-detect or build the server binary using `build_binary.py`, launch it with a temporary data directory, and monitor its health via the `/health` endpoint [backend/tests/test_all_models_e2e.py:94-156]().

For details, see [E2E Model Tests](#8.2).

### E2E Test Workflow
The following diagram illustrates how the E2E test script interacts with the system entities.

```mermaid
graph TD
    subgraph "TestRunner"
        A["test_all_models_e2e.py"] --> B["find_binary()"]
        B --> C["ServerProcess.start()"]
        C --> D["POST /profiles"]
        D --> E["POST /generate"]
    end

    subgraph "SUT (voicebox-server)"
        C -- "Spawn" --> F["voicebox-server"]
        F --> G["app.py (FastAPI)"]
        G --> H["TTSBackend Protocol"]
    end

    subgraph "Data & Models"
        D -- "Uses" --> I["reference_voice.wav"]
        H -- "Loads" --> J["HuggingFace Hub"]
    end

    E -- "Monitor" --> K["SSE /status"]
    K -- "Result" --> L["results/e2e-report.json"]
```
**Sources:** [backend/tests/test_all_models_e2e.py:1-198](), [backend/tests/E2E_MODEL_TEST_DESIGN.md:1-131]().

## Test Infrastructure

The testing environment relies on specific fixtures and directory structures to manage artifacts and logs.

*   **Test Fixtures**: The `backend/tests/fixtures/` directory must contain a `reference_voice.wav` and `reference_voice.txt` for cloning tests [backend/tests/fixtures/README.md:1-8]().
*   **Results Tracking**: E2E runs generate both JSON and Markdown reports in `backend/tests/results/`, including server log tails for failed runs [backend/tests/E2E_MODEL_TEST_DESIGN.md:132-171]().
*   **CI Integration**: The test design is optimized for CI, exiting with non-zero codes on any model failure and using a watchdog (`--parent-pid`) to ensure backend processes do not leak if the test runner crashes [backend/tests/E2E_MODEL_TEST_DESIGN.md:58-69]().

### Test Entity Mapping
This diagram bridges the high-level test concepts to the specific code entities responsible for them.

```mermaid
classDiagram
    class E2ETestSuite {
        +MATRIX list~MatrixRow~
        +find_binary()
        +build_binary()
    }
    class ServerProcess {
        +proc Popen
        +log_path Path
        +start()
        +stop()
        +log_tail()
    }
    class AudioUtilities {
        +preprocess_reference_audio()
        +validate_and_load_reference_audio()
    }
    class ModelResult {
        +status str
        +generation_id str
        +server_log_tail list
    }

    E2ETestSuite --> ServerProcess : "manages"
    E2ETestSuite --> ModelResult : "produces"
    AudioUtilities ..> E2ETestSuite : "prepares fixtures"
```

**Sources:** [backend/tests/test_all_models_e2e.py:45-121](), [backend/tests/fixtures/README.md:1-17](), [backend/tests/E2E_MODEL_TEST_DESIGN.md:132-158]().

---

# Page: Backend Unit and Integration Tests

# Backend Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/mcp_server/tools.py](backend/mcp_server/tools.py)
- [backend/tests/README.md](backend/tests/README.md)
- [backend/tests/__init__.py](backend/tests/__init__.py)
- [backend/tests/test_cors.py](backend/tests/test_cors.py)
- [backend/tests/test_generation_download.py](backend/tests/test_generation_download.py)
- [backend/tests/test_mcp_speak.py](backend/tests/test_mcp_speak.py)
- [backend/tests/test_profile_duplicate_names.py](backend/tests/test_profile_duplicate_names.py)
- [backend/utils/effects.py](backend/utils/effects.py)

</details>



The Voicebox backend test suite is designed to verify the reliability of the FastAPI server, model lifecycle management, audio processing utilities, and the robustness of the task orchestration layer. These tests cover critical paths such as model downloads via Server-Sent Events (SSE), offline mode enforcement, and GPU hardware detection.

## Core Test Suite Overview

The backend tests are primarily located in the `backend/tests/` directory and are executed against a running instance of the `voicebox-server` or the development FastAPI application.

### Model Download and Monitoring Tests
These tests verify that the system correctly handles large binary asset downloads from HuggingFace Hub and reports progress to the frontend via SSE.

*   **`test_qwen_download`**: Specifically targets the MLX and PyTorch TTS backend download progress. It verifies that `tqdm` is successfully patched to intercept download events and broadcast them via the `/models/progress/{model_name}` endpoint.
*   **`test_whisper_download`**: Validates the STT (Speech-to-Text) model download pipeline using `whisper-base`, ensuring that models are correctly cached and progress is reported.
*   **`test_generation_download`**: A specialized test case that captures SSE events during a generation request to identify UX regressions, such as showing download progress even when a model is already cached [backend/tests/test_generation_download.py:2-6](). It uses `monitor_sse_stream` to verify the sequence of `status` updates [backend/tests/test_generation_download.py:15-18]().

**Sources:** [backend/tests/test_generation_download.py:1-18](), [backend/tests/README.md:20-29]()

### Task Queue and Cancellation
Voicebox uses a serial `asyncio` task queue to manage GPU contention. These tests ensure that the queue remains stable under load and responds to user cancellation requests.

*   **`test_task_queue_cancellation`**: Verifies that when a cancellation request is received, the `asyncio.Task` is successfully trapped, the engine stops inference, and the database record is updated to a failed state.
*   **`test_speak_forwards_explicit_model_size`**: A specific integration test for the MCP (Model Context Protocol) toolset. It ensures that the `voicebox.speak` tool correctly forwards the `model_size` parameter (e.g., "0.6B") to the underlying `GenerationRequest` [backend/tests/test_mcp_speak.py:46-57](). This prevents the system from defaulting to heavier models when the client explicitly requests a lightweight variant [backend/tests/test_mcp_speak.py:1-7]().

**Sources:** [backend/tests/test_mcp_speak.py:1-57](), [backend/mcp_server/tools.py:38-53]()

### Offline Mode and Safety Guards
A key feature of Voicebox is its local-first, privacy-focused operation. The offline tests ensure that no telemetry or metadata lookups leak to the internet when models are cached.

*   **`test_offline_patch`**: Validates the forced mutation of HuggingFace constants. It ensures that `huggingface_hub.constants.HF_HUB_OFFLINE` is set to `True` during model loading.
*   **`test_offline_guard`**: Verifies the `force_offline_if_cached` logic which checks for model existence on disk and disables network access for the duration of the load.

### GPU Detection and ROCm Compatibility
With the expansion to AMD GPU support, specific tests validate detection logic and backend compatibility for ROCm and CUDA downloads.

*   **`test_amd_gpu_detect`**: Validates AMD GPU identification. It ensures that Windows AMD adapters are correctly identified via system detection utilities.
*   **`test_package_rocm`**: Tests the logic for bundling and verifying ROCm-specific binaries for Windows distribution.
*   **`test_rocm_backends`**: Validates that the ROCm backend correctly configures environment variables like `HSA_OVERRIDE_GFX_VERSION` for common AMD cards.

### Audio Processing and Profile Validation
*   **`test_audio_preprocess`**: Validates utility functions in `backend/utils/audio.py`. It tests DC offset removal, peak capping (scaling "hot" input), and silence trimming.
*   **`test_profile_duplicate_names`**: Integration test ensuring that `create_profile` [backend/tests/test_profile_duplicate_names.py:54-63]() and `update_profile` [backend/tests/test_profile_duplicate_names.py:110-135]() raise a `ValueError` with a user-friendly message if a duplicate name is detected. It also confirms that names are case-sensitive (e.g., "Test" and "test" are distinct) [backend/tests/test_profile_duplicate_names.py:196-218]().
*   **`test_cors`**: Validates the `CORSMiddleware` configuration [backend/tests/test_cors.py:18-20](). It ensures that known local origins like `tauri://localhost` are allowed [backend/tests/test_cors.py:88-98]() while external malicious origins are blocked [backend/tests/test_cors.py:100-108](). It also tests custom origin injection via `VOICEBOX_CORS_ORIGINS` [backend/tests/test_cors.py:123-142]().

**Sources:** [backend/tests/test_profile_duplicate_names.py:1-218](), [backend/tests/test_cors.py:1-163]()

## System Data Flow Diagrams

### MCP Speak Integration Flow
This diagram illustrates how the MCP tool layer interacts with the core generation service, specifically focusing on the `model_size` plumbing tested in `test_mcp_speak.py`.

```mermaid
graph TD
    "MCP_Client" -- "voicebox.speak(model_size='0.6B')" --> "tools.voicebox_speak"
    "tools.voicebox_speak" -- "resolve" --> "resolve_profile"
    "tools.voicebox_speak" -- "call" --> "tools._speak"
    "tools._speak" -- "Construct Request" --> "generations.GenerationRequest"
    "generations.GenerationRequest" -- "Invoke" --> "generations.generate_speech"
    
    subgraph "Validation_Layer"
        "generations.GenerationRequest" -- "Check Literal" --> "Pydantic_ValidationError"
    end
    
    "generations.generate_speech" -- "Result" --> "tools._speak_response"
```
**Sources:** [backend/mcp_server/tools.py:38-111](), [backend/tests/test_mcp_speak.py:46-57](), [backend/tests/test_mcp_speak.py:77-92]()

### Profile Name Validation Flow
This diagram maps the logic for preventing duplicate voice profile names.

```mermaid
graph TD
    "Frontend_Request" -- "name: 'Morgan'" --> "profiles.create_profile"
    "profiles.create_profile" -- "Query" --> "SQLAlchemy_DB"
    
    subgraph "Validation_Logic"
        "SQLAlchemy_DB" -- "Exists?" --> "Check_Result"
        "Check_Result" -- "Yes" --> "Raise_ValueError"
        "Check_Result" -- "No" --> "Insert_Record"
    end
    
    "Raise_ValueError" -- "Error Message" --> "User_UI"
    "Insert_Record" -- "Success" --> "User_UI"
```
**Sources:** [backend/tests/test_profile_duplicate_names.py:54-80](), [backend/tests/test_profile_duplicate_names.py:110-140]()

## Summary of Key Test Functions

| Test Function | Target Module | Purpose |
| :--- | :--- | :--- |
| `test_speak_forwards_explicit_model_size` | `backend/mcp_server/tools.py` | Verifies MCP tool correctly passes model size to the generation service [backend/tests/test_mcp_speak.py:46-57](). |
| `test_create_profile_duplicate_name` | `backend/services/profiles.py` | Ensures `ValueError` is raised when creating a profile with an existing name [backend/tests/test_profile_duplicate_names.py:54-80](). |
| `test_allowed_origins` | `backend/main.py` | Validates that default local origins are permitted by CORS middleware [backend/tests/test_cors.py:88-98](). |
| `test_generation_with_cached_model` | `backend/routes/models.py` | Monitors SSE stream to ensure no download events occur for cached models [backend/tests/test_generation_download.py:142-154](). |
| `test_case_sensitive_names_allowed` | `backend/database/models.py` | Confirms DB unique constraints respect case sensitivity for names [backend/tests/test_profile_duplicate_names.py:196-218](). |

**Sources:** [backend/tests/test_mcp_speak.py:46-57](), [backend/tests/test_profile_duplicate_names.py:54-80](), [backend/tests/test_cors.py:88-98](), [backend/tests/test_generation_download.py:142-154]()

---

# Page: E2E Model Tests

# E2E Model Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md)
- [backend/tests/E2E_MODEL_TEST_DESIGN.md](backend/tests/E2E_MODEL_TEST_DESIGN.md)
- [backend/tests/fixtures/README.md](backend/tests/fixtures/README.md)
- [backend/tests/test_all_models_e2e.py](backend/tests/test_all_models_e2e.py)
- [backend/tests/test_qwen_download.py](backend/tests/test_qwen_download.py)
- [backend/tests/test_whisper_download.py](backend/tests/test_whisper_download.py)
- [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)
- [docs/content/docs/overview/troubleshooting.mdx](docs/content/docs/overview/troubleshooting.mdx)
- [landing/public/tutorials/kqxqjRsdD5E.jpg](landing/public/tutorials/kqxqjRsdD5E.jpg)
- [landing/public/tutorials/sisnzgc73zc.jpg](landing/public/tutorials/sisnzgc73zc.jpg)
- [landing/public/tutorials/woQe90k7g3c.jpg](landing/public/tutorials/woQe90k7g3c.jpg)

</details>



The End-to-End (E2E) model test suite is designed to validate the full speech generation pipeline against real model weights using the frozen PyInstaller binary. Unlike unit tests that mock dependencies, these tests exercise the actual application lifecycle—from binary startup and model downloading to audio synthesis and shutdown—ensuring that every supported TTS engine functions correctly on the target platform (macOS and Windows).

Sources: [backend/tests/E2E_MODEL_TEST_DESIGN.md:3-5](), [backend/tests/test_all_models_e2e.py:4-11]()

## Test Design and Matrix

The test suite follows a strictly sequential execution model where only one TTS engine is loaded at a time to manage GPU/CPU memory constraints. The test matrix covers 10 distinct generation scenarios, spanning different engines, model sizes, and profile types.

### Execution Matrix

| # | Engine | Model Size | Profile Kind | Notes |
|---|---|---|---|---|
| 1 | `qwen` | `1.7B` | Cloned | Reference audio required |
| 2 | `qwen` | `0.6B` | Cloned | |
| 3 | `qwen_custom_voice` | `1.7B` | Preset | `preset_voice_id="Ryan"` |
| 4 | `qwen_custom_voice` | `0.6B` | Preset | `preset_voice_id="Ryan"` |
| 5 | `luxtts` | — | Cloned | English only |
| 6 | `chatterbox` | — | Cloned | |
| 7 | `chatterbox_turbo` | — | Cloned | English only |
| 8 | `tada` | `1B` | Cloned | `tada-1b`, English only |
| 9 | `tada` | `3B` | Cloned | `tada-3b-ml`, Multilingual |
| 10| `kokoro` | — | Preset | `preset_voice_id="af_heart"` |

Sources: [backend/tests/E2E_MODEL_TEST_DESIGN.md:7-22](), [backend/tests/test_all_models_e2e.py:54-65]()

## Implementation Details

The core logic is implemented in `test_all_models_e2e.py`, which manages the server lifecycle, profile creation, and SSE (Server-Sent Events) monitoring.

### Key Classes and Functions

*   **`MatrixRow`**: A dataclass defining the parameters for a single test run, including the engine name and the expected cache key in `/models/status`. [backend/tests/test_all_models_e2e.py:45-52]()
*   **`ServerProcess`**: Manages the `subprocess.Popen` lifecycle of the frozen binary. It captures logs into a `deque` buffer and a physical file, and implements the watchdog `parent-pid` protocol to ensure the server dies if the test script crashes. [backend/tests/test_all_models_e2e.py:126-163]()
*   **`find_binary()`**: Searches `backend/dist` for `voicebox-server` or `voicebox-server-cuda` based on the host platform. [backend/tests/test_all_models_e2e.py:94-105]()
*   **`build_binary()`**: If no binary is found, this function invokes `build_binary.py` to compile the server from source before proceeding. [backend/tests/test_all_models_e2e.py:108-121]()

### Data Flow: Generation Lifecycle

The following diagram illustrates the transition from the Python test script (Natural Language/Logic Space) to the actual Server API and file system entities (Code Entity Space).

**E2E Test Execution Flow**
```mermaid
sequenceDiagram
    participant T as "test_all_models_e2e.py"
    participant B as "voicebox-server (Binary)"
    participant FS as "File System (tempdir)"

    T->>FS: "Create temp data-dir (mkdtemp)"
    T->>B: "Spawn with --port and --data-dir"
    loop Health Check
        T->>B: "GET /health"
        B-->>T: "status: 'healthy'"
    end
    T->>B: "POST /profiles (Cloned/Preset)"
    T->>B: "POST /profiles/{id}/samples (Multipart WAV)"
    loop For each MatrixRow
        T->>B: "GET /models/status (Check cache)"
        T->>B: "POST /generate (Start task)"
        loop SSE Stream
            T->>B: "GET /generate/{id}/status"
            B-->>T: "event: 'status' (completed/failed)"
        end
        T->>FS: "Verify audio exists in data-dir"
    end
    T->>B: "SIGTERM / taskkill"
```
Sources: [backend/tests/E2E_MODEL_TEST_DESIGN.md:28-43](), [backend/tests/test_all_models_e2e.py:136-156](), [backend/tests/test_all_models_e2e.py:172-198]()

## Test Fixtures

E2E tests require a high-quality reference audio sample for cloning-capable engines. These files must be placed in `backend/tests/fixtures/`.

*   `reference_voice.wav`: A clean mono speech sample (16–24 kHz, 5–15 seconds). [backend/tests/fixtures/README.md:5]()
*   `reference_voice.txt`: The exact transcription of the audio. [backend/tests/fixtures/README.md:6]()

These fixtures are used to create the `e2e-cloned` profile via the `/profiles` and `/profiles/{id}/samples` endpoints. [backend/tests/E2E_MODEL_TEST_DESIGN.md:71-90]()

## Timeout Strategy

The suite employs a split timeout strategy based on whether the model weights are already present on the disk (cached) or need to be downloaded from Hugging Face.

| State | Timeout | Rationale |
|---|---|---|
| **Cached** | 3 Minutes | Covers inference time on slower CPU builds. |
| **Not Cached** | 20 Minutes | Allows for large downloads (e.g., `tada-3b-ml` is ~8GB). |

Sources: [backend/tests/E2E_MODEL_TEST_DESIGN.md:121-130](), [backend/tests/test_all_models_e2e.py:68-70]()

## Reporting and Results

Results are written to `backend/tests/results/` in two formats:
1.  **JSON**: A detailed record containing `elapsed_seconds`, `audio_duration`, and a `server_log_tail` for debugging failures. [backend/tests/E2E_MODEL_TEST_DESIGN.md:134-158]()
2.  **Markdown**: A summary table intended for CI/CD output or manual review. [backend/tests/E2E_MODEL_TEST_DESIGN.md:160-170]()

**System Interaction Diagram**
```mermaid
graph TD
    subgraph "Test Controller"
        SCR["test_all_models_e2e.py"]
        MAT["MATRIX (MatrixRow)"]
    end

    subgraph "Server Entity Space"
        BIN["voicebox-server.exe"]
        API["FastAPI Routes"]
        DB["SQLite (voicebox.db)"]
        TASK["TaskQueue"]
    end

    SCR -- "manages" --> BIN
    SCR -- "REST / SSE" --> API
    API -- "creates" --> DB
    API -- "enqueues" --> TASK
    TASK -- "writes" --> WAV["Generated .wav files"]
    BIN -- "logs to" --> LOG["server.log"]
    SCR -- "reads" --> LOG
    SCR -- "aggregates" --> REP["e2e-results.json"]
```
Sources: [backend/tests/test_all_models_e2e.py:36-41](), [backend/tests/test_all_models_e2e.py:126-135](), [backend/tests/E2E_MODEL_TEST_DESIGN.md:58-70]()

## Specialized Download Tests

In addition to the full E2E suite, specialized scripts exist to verify the Server-Sent Events (SSE) progress tracking for specific model types.

*   **`test_qwen_download.py`**: Verifies that the `HFProgressTracker` correctly patches `tqdm` to capture MLX-based download progress for Qwen models. [backend/tests/test_qwen_download.py:160-166]()
*   **`test_whisper_download.py`**: A utility to verify download progress tracking for Whisper STT models using the `/models/download` and `/models/progress/{model_name}` endpoints. [backend/tests/test_whisper_download.py:53-62]()

Sources: [backend/tests/test_qwen_download.py:1-6](), [backend/tests/test_whisper_download.py:1-3]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/Generation/FloatingGenerateBox.tsx](app/src/components/Generation/FloatingGenerateBox.tsx)
- [app/src/i18n/index.ts](app/src/i18n/index.ts)
- [app/src/i18n/locales/es/translation.json](app/src/i18n/locales/es/translation.json)
- [app/src/i18n/locales/fr/translation.json](app/src/i18n/locales/fr/translation.json)
- [app/src/i18n/locales/it/translation.json](app/src/i18n/locales/it/translation.json)
- [app/src/i18n/locales/ko/translation.json](app/src/i18n/locales/ko/translation.json)
- [app/src/i18n/locales/pt-BR/translation.json](app/src/i18n/locales/pt-BR/translation.json)
- [app/src/lib/constants/languages.ts](app/src/lib/constants/languages.ts)
- [app/src/lib/hooks/useGenerationForm.ts](app/src/lib/hooks/useGenerationForm.ts)
- [app/src/lib/utils/format.ts](app/src/lib/utils/format.ts)
- [tauri/vite.config.ts](tauri/vite.config.ts)

</details>



Voicebox utilizes an `i18next`-based system to manage multi-language support across the user interface. This system handles UI translation, browser-based language detection, and local storage persistence. Additionally, the codebase maintains a mapping between international language codes and the specific capabilities of various TTS engines, as well as date formatting through `date-fns`.

## Core Implementation

The i18n system is initialized in the frontend application using `i18next` and `react-i18next`. It is configured to detect the user's preferred language from the browser's `localStorage` (keyed as `voicebox:lang`) or the system navigator [app/src/i18n/index.ts:48-52]().

### Supported UI Languages
The application supports nine locales for the interface:
*   **English (en)**: Default fallback [app/src/i18n/index.ts:15-15](), [app/src/i18n/index.ts:43-43]().
*   **Spanish (es)**: [app/src/i18n/index.ts:16-16]().
*   **Portuguese (Brazilian) (pt-BR)**: [app/src/i18n/index.ts:17-17]().
*   **Japanese (ja)**: [app/src/i18n/index.ts:18-18]().
*   **Korean (ko)**: [app/src/i18n/index.ts:19-19]().
*   **Simplified Chinese (zh-CN)**: [app/src/i18n/index.ts:20-20]().
*   **Traditional Chinese (zh-TW)**: [app/src/i18n/index.ts:21-21]().
*   **French (fr)**: [app/src/i18n/index.ts:22-22]().
*   **Italian (it)**: [app/src/i18n/index.ts:23-23]().

### Initialization Logic
The `i18n` instance is configured with `load: 'currentOnly'` to prevent unnecessary loading of parent locales [app/src/i18n/index.ts:45-45](). It integrates the `initReactI18next` binding to allow React components to re-render when the language changes [app/src/i18n/index.ts:30-30](). Resources are imported from local JSON files and assigned to the translation namespace [app/src/i18n/index.ts:32-42]().

**i18n System Data Flow**
The following diagram illustrates how the `i18next` instance connects translation files to the UI components and external formatting libraries.

Title: i18n Data Flow
```mermaid
graph TD
    subgraph "TranslationResources"
        ["en_json"]["locales/en/translation.json"]
        ["es_json"]["locales/es/translation.json"]
        ["fr_json"]["locales/fr/translation.json"]
        ["pt_BR_json"]["locales/pt-BR/translation.json"]
        ["ja_json"]["locales/ja/translation.json"]
        ["ko_json"]["locales/ko/translation.json"]
        ["zh_CN_json"]["locales/zh-CN/translation.json"]
        ["zh_TW_json"]["locales/zh-TW/translation.json"]
        ["it_json"]["locales/it/translation.json"]
    end

    subgraph "CoreLogic"
        ["i18n_index"]["app/src/i18n/index.ts"]
        ["LanguageDetector"]["i18next-browser-languagedetector"]
        ["FormatUtils"]["app/src/lib/utils/format.ts"]
    end

    subgraph "UIComponents"
        ["AppUI"]["React Components (useTranslation)"]
        ["HistoryTable"]["HistoryTable.tsx"]
    end

    ["en_json"] --> ["i18n_index"]
    ["es_json"] --> ["i18n_index"]
    ["fr_json"] --> ["i18n_index"]
    ["pt_BR_json"] --> ["i18n_index"]
    ["ja_json"] --> ["i18n_index"]
    ["ko_json"] --> ["i18n_index"]
    ["zh_CN_json"] --> ["i18n_index"]
    ["zh_TW_json"] --> ["i18n_index"]
    ["it_json"] --> ["i18n_index"]
    
    ["LanguageDetector"] --> ["i18n_index"]
    ["i18n_index"] --> ["AppUI"]
    ["i18n_index"] --> ["FormatUtils"]
    ["FormatUtils"] -- "Localized Dates" --> ["HistoryTable"]
```
Sources: [app/src/i18n/index.ts:1-55](), [app/src/lib/utils/format.ts:1-26]()

## Language Constants and Engine Mapping

Voicebox distinguishes between **UI Language** (the language of the app buttons and labels) and **Generation Language** (the language the TTS engine should speak).

### Engine-Specific Support
Different TTS engines support different sets of languages. These are defined in `languages.ts` and used to filter options in the `FloatingGenerateBox` [app/src/lib/constants/languages.ts:41-73](), [app/src/components/Generation/FloatingGenerateBox.tsx:19-19]().

*   **Qwen3-TTS / Qwen Custom**: Supports 10 languages (zh, en, ja, ko, de, fr, ru, pt, es, it) [app/src/lib/constants/languages.ts:42-42]().
*   **Chatterbox**: Supports 23 languages including Arabic, Danish, and Swahili [app/src/lib/constants/languages.ts:44-68]().
*   **LuxTTS / Chatterbox Turbo**: English-only [app/src/lib/constants/languages.ts:43-43]().
*   **Kokoro**: Supports 8 languages [app/src/lib/constants/languages.ts:71-71]().

### Formatting Utilities
The `format.ts` utility bridges the `i18n` state with `date-fns` locales to provide localized relative time strings (e.g., "2 minutes ago").
*   **getDateLocale()**: Maps `i18n.language` to `date-fns` locale objects for Spanish, Japanese, Chinese (Simplified/Traditional), and French [app/src/lib/utils/format.ts:11-26]().
*   **formatAbsoluteDate()**: Uses `dateObj.toLocaleString(i18n.language, ...)` to format specific timestamps according to the user's selected locale [app/src/lib/utils/format.ts:47-55]().

**Language Entity Mapping**
This diagram bridges the natural language concepts to the specific code constants and backend structures.

Title: Language Entity Mapping
```mermaid
graph LR
    subgraph "FrontendSpace"
        ["I18N_SUPP"]["SUPPORTED_LANGUAGES (i18n/index.ts)"]
        ["TRANS_JSON"]["translation.json (locales/*)"]
        ["DATE_LOCALE"]["getDateLocale (format.ts)"]
        ["ENGINE_LANGS"]["ENGINE_LANGUAGES (languages.ts)"]
    end

    subgraph "UIComponents"
        ["FloatingGenerateBox"]["FloatingGenerateBox.tsx"]
        ["HistoryTable"]["HistoryTable.tsx"]
        ["VoicesTab"]["VoicesTab.tsx"]
        ["CapturesTab"]["CapturesTab.tsx"]
    end

    ["I18N_SUPP"] -- "Iterated for Selection" --> ["FloatingGenerateBox"]
    ["TRANS_JSON"] -- "t('nav.*')" --> ["AppUI"]
    ["TRANS_JSON"] -- "t('voicesTab.*')" --> ["VoicesTab"]
    ["TRANS_JSON"] -- "t('captures.*')" --> ["CapturesTab"]
    ["DATE_LOCALE"] -- "formatDate()" --> ["HistoryTable"]
    ["ENGINE_LANGS"] -- "getLanguageOptionsForEngine" --> ["FloatingGenerateBox"]
```
Sources: [app/src/i18n/index.ts:14-24](), [app/src/lib/utils/format.ts:11-26](), [app/src/lib/constants/languages.ts:41-82](), [app/src/components/Generation/FloatingGenerateBox.tsx:19-19]()

## Key Components

### Translation JSON Files
The translation files are structured by feature area (e.g., `common`, `nav`, `captures`, `voicesTab`). They support interpolation, such as `{{name}}` or `{{pct}}` for dynamic content [app/src/i18n/locales/pt-BR/translation.json:31-33](), [app/src/i18n/locales/it/translation.json:120-120]().

| Locale File | Purpose |
| :--- | :--- |
| `en/translation.json` | Master English strings. |
| `es/translation.json` | Spanish localization including terms for "Capturas" and "Refinamiento" [app/src/i18n/locales/es/translation.json:25-45](). |
| `pt-BR/translation.json` | Brazilian Portuguese localization [app/src/i18n/locales/pt-BR/translation.json:1-167](). |
| `ko/translation.json` | Korean localization covering "오디오 채널" (Audio Channels) [app/src/i18n/locales/ko/translation.json:197-200](). |
| `it/translation.json` | Italian localization [app/src/i18n/locales/it/translation.json:1-167](). |

### Pluralization and Context
The system supports pluralization through key suffixes (e.g., `_one`, `_other`). This is utilized in the `captures.toast.shortcutNotArmedDescription` keys to handle singular vs. multiple model download requirements [app/src/i18n/locales/es/translation.json:94-96](), [app/src/i18n/locales/ko/translation.json:94-96]().

### Integration with Forms
The `useGenerationForm` hook uses `zod` for validation, ensuring that the selected language code exists within the `LANGUAGE_CODES` constant [app/src/lib/hooks/useGenerationForm.ts:15-17](). It defaults to 'en' but respects the global engine selection [app/src/lib/hooks/useGenerationForm.ts:65-69]().

Sources: [app/src/i18n/index.ts:1-55](), [app/src/lib/utils/format.ts:1-78](), [app/src/lib/constants/languages.ts:1-91](), [app/src/lib/hooks/useGenerationForm.ts:1-193](), [tauri/vite.config.ts:1-40]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [app/src/components/ServerSettings/ModelManagement.tsx](app/src/components/ServerSettings/ModelManagement.tsx)
- [app/src/lib/api/client.ts](app/src/lib/api/client.ts)
- [app/src/lib/api/types.ts](app/src/lib/api/types.ts)
- [backend/app.py](backend/app.py)
- [backend/backends/__init__.py](backend/backends/__init__.py)
- [backend/backends/base.py](backend/backends/base.py)
- [backend/backends/chatterbox_backend.py](backend/backends/chatterbox_backend.py)
- [backend/backends/chatterbox_turbo_backend.py](backend/backends/chatterbox_turbo_backend.py)
- [backend/backends/luxtts_backend.py](backend/backends/luxtts_backend.py)
- [backend/backends/mlx_backend.py](backend/backends/mlx_backend.py)
- [backend/backends/pytorch_backend.py](backend/backends/pytorch_backend.py)
- [backend/backends/qwen_custom_voice_backend.py](backend/backends/qwen_custom_voice_backend.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [backend/routes/health.py](backend/routes/health.py)
- [backend/server.py](backend/server.py)
- [backend/tests/test_offline_guard.py](backend/tests/test_offline_guard.py)
- [backend/tests/test_offline_patch.py](backend/tests/test_offline_patch.py)
- [backend/utils/cache.py](backend/utils/cache.py)
- [backend/utils/hf_offline_patch.py](backend/utils/hf_offline_patch.py)
- [docs/content/docs/overview/quick-start.mdx](docs/content/docs/overview/quick-start.mdx)
- [landing/src/app/download/[platform]/route.ts](landing/src/app/download/[platform]/route.ts)
- [landing/src/app/download/page.tsx](landing/src/app/download/page.tsx)
- [tauri/src-tauri/Cargo.lock](tauri/src-tauri/Cargo.lock)
- [tauri/src-tauri/src/main.rs](tauri/src-tauri/src/main.rs)

</details>



This page provides a comprehensive reference for the domain-specific terminology, technical jargon, and architectural concepts used within the Voicebox codebase. It serves as a bridge between high-level synthesis concepts and the specific implementation details found in the Rust, Python, and TypeScript layers.

## System Architecture Overview

Voicebox operates as a multi-process desktop application. The frontend (React) communicates with a local backend (FastAPI) via a REST API and Server-Sent Events (SSE). The backend is managed as a sidecar by Tauri.

### Component Mapping

The following diagram bridges natural language concepts to their specific code entities.

**Diagram: "System Entity Mapping"**
```mermaid
graph TD
    subgraph "Frontend_(@voicebox/app)"
        A["UI State"] -- "Zustand" --> B["generationStore"]
        C["API Calls"] -- "Fetch" --> D["apiClient"]
        J["Form Logic"] -- "Hook" --> K["useGenerationForm"]
    end

    subgraph "Backend_(FastAPI)"
        D -- "HTTP/SSE" --> E["FastAPI_App"]
        E -- "Task Queue" --> F["run_generation"]
        F -- "Protocol" --> G["TTSBackend"]
    end

    subgraph "Storage_&_Sidecars"
        E -- "SQLAlchemy" --> H["SQLite_database"]
        F -- "File System" --> I["Audio Cache / Data Dir"]
        L["Tauri Shell"] -- "Spawn" --> M["voicebox-server binary"]
    end

    B["app/src/stores/generationStore.ts"]
    D["app/src/lib/api/client.ts"]
    E["backend/app.py"]
    G["backend/backends/base.py"]
    H["backend/database.py"]
    K["app/src/lib/hooks/useGenerationForm.ts"]
    M["tauri/src-tauri/src/main.rs"]
```
Sources: [app/src/lib/api/client.ts:73-77](), [backend/main.py:10-12](), [tauri/src-tauri/src/main.rs:124-125](), [backend/database.py:1-20]()

---

## Core Domain Terms

### TTS Engine / Backend
A "Backend" in Voicebox refers to a specific implementation of a Text-to-Speech model. All engines must implement the `TTSBackend` protocol.
*   **Implementation:** Backends are located in `backend/backends/` [backend/backends/__init__.py:1-10]().
*   **Examples:** `MLXTTSBackend` for Apple Silicon [backend/backends/mlx_backend.py:25-27](), `PyTorchTTSBackend` for CUDA/CPU [backend/backends/pytorch_backend.py:26-28](), and `QwenCustomVoiceBackend` for preset speakers [backend/backends/qwen_custom_voice_backend.py:1-15]().

### Voice Profile
A user-defined identity used for synthesis. It encapsulates reference audio (samples), engine-specific settings, and default effects.
*   **Data Model:** Defined in `VoiceProfile` and `VoiceProfileCreate` models [backend/models.py:15-54]().
*   **Components:** Includes `ProfileSample` objects which are the raw WAV files used for zero-shot cloning [backend/models.py:55-78]().

### Generation & Versioning
A "Generation" represents a single request to synthesize text. To support non-destructive editing and "re-rolling," each Generation can have multiple versions.
*   **Workflow:** When a user clicks "Regenerate," the system creates a new version while maintaining the history [backend/models.py:105-128]().
*   **Storage:** The `GenerationResponse` model tracks metadata, while `GenerationVersionResponse` links to the specific audio file and settings used [backend/models.py:91-100]().

### Sidecar
In the context of Tauri, the "Sidecar" is the standalone Python server binary (`voicebox-server`).
*   **Lifecycle:** Tauri manages the startup and shutdown of these processes, including a watchdog mechanism to ensure the server dies if the parent app crashes [backend/server.py:114-125]().
*   **Build:** Created using PyInstaller via `build_binary.py` [backend/server.py:1-6]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events. Used to stream real-time generation progress from Python to React. | `backend/routes/generations.py` |
| **Zero-Shot** | Cloning a voice using a reference sample it has never seen before, without specific fine-tuning. | `backend/backends/mlx_backend.py:115-120` |
| **MLX** | Apple's machine learning framework optimized for Silicon (M1/M2/M3) chips. | `backend/backends/mlx_backend.py:2-3` |
| **CUDA** | NVIDIA's parallel computing platform. Used for GPU acceleration on Windows/Linux. | `backend/backends/pytorch_backend.py:35-37` |
| **ROCm** | AMD's open-source software platform for GPU computing. | `backend/server.py:54-55` |
| **MCP** | Model Context Protocol. A standard for connecting AI agents to Voicebox tools. | `app/src/lib/api/types.ts:51-53` |
| **Paralinguistic** | Non-verbal vocalizations like `[laugh]` or `[sigh]` supported by Chatterbox Turbo. | `app/src/components/ServerSettings/ModelManagement.tsx:64-65` |
| **Pill** | The floating overlay UI (Dictate window) that appears during voice input or agent speech. | `tauri/src-tauri/src/main.rs:23-25` |

---

## Audio Data Flow

The following diagram traces the path of a text string from the UI to a playable audio file.

**Diagram: "Text-to-Audio Pipeline"**
```mermaid
sequenceDiagram
    participant UI as "FloatingGenerateBox"
    participant Form as "useGenerationForm"
    participant API as "apiClient"
    participant Srv as "FastAPI_(run_generation)"
    participant Eng as "TTS_Engine_(TTSBackend)"
    participant DB as "SQLAlchemy_Models"

    UI->>Form: "Submit(text, profile_id)"
    Form->>API: "POST /generations"
    API->>Srv: "Trigger Task Queue"
    Srv->>DB: "Create Generation Record"
    Srv->>Eng: "Synthesize(text, samples)"
    Eng-->>Srv: "WAV file path"
    Srv->>DB: "Update Status: completed"
    Srv->>API: "SSE: complete"
    API->>UI: "Toast: Success"
```
Sources: [app/src/lib/api/client.ts:254-257](), [backend/models.py:79-103](), [backend/main.py:10-12](), [app/src/lib/api/types.ts:68-89]()

---

## Build & Distribution Terms

### PyInstaller Bundling
The process of turning the Python backend into a native executable.
*   **Frozen Build:** The backend detects if it is running in a frozen state to adjust paths for espeak-ng data [backend/server.py:38-42]().
*   **Watchdog:** A thread that monitors the parent process ID (PID) and shuts down the server if the parent is no longer alive [backend/server.py:176-181]().

### Data Directory
The local folder where Voicebox stores the SQLite database, downloaded models, and generated WAV files.
*   **Config:** Managed via `backend/config.py` and passed as an argument to the server [backend/main.py:28-32]().

### Offline Patch
A mechanism to prevent HuggingFace Transformers from attempting to reach the internet when models are already cached, ensuring "local-first" privacy.
*   **Implementation:** Found in `backend/utils/hf_offline_patch.py` and applied during backend initialization [backend/backends/mlx_backend.py:13-19]().

### Chord
A key combination (e.g., a combination of modifiers) used to trigger global dictation or other system-wide shortcuts.
*   **Monitoring:** Rust handles global hotkey monitoring [tauri/src-tauri/src/main.rs:10-11]().
*   **Defaults:** Default chords are defined for push-to-talk and toggle-to-talk in the Pydantic models [backend/models.py:9-12]().

Sources: [backend/main.py:1-45](), [backend/server.py:1-120](), [backend/models.py:1-224](), [tauri/src-tauri/src/main.rs:1-125](), [app/src/lib/api/client.ts:1-100]()