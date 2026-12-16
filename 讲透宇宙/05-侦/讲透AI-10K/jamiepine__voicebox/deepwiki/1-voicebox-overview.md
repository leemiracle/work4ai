<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 1 Voicebox Overview · fetched 2026-11-19 -->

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

