<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- afterPack.js
- docs/assets/video-23-thumbnail-v2.png
- docs/assets/video-23-thumbnail.png
- package.json

</details>



Open Generative AI is a free, uncensored, open-source alternative to proprietary creative platforms like Higgsfield AI, Freepik, and Krea AI [README.md:1-6](). It provides a unified interface for generating AI images, videos, cinematic shots, and lip-synced animations using over 400 state-of-the-art models [README.md:6]().

The project is built on a **Bring Your Own Key (BYOK)** model, where users provide their own [Muapi.ai](https://muapi.ai) API key to access high-performance inference engines while maintaining full control over their data and creative workflows [README.md:3-6]().

### High-Level System Architecture

The application is structured as a monorepo that supports three distinct distribution channels: a hosted Next.js web application, a local Vite-based development environment, and a cross-platform Electron desktop application [package.json:14-37]().

#### Code Entity Mapping: From UI to Logic
The following diagram illustrates how user-facing "Studio" concepts and external submodules map to specific code entities within the monorepo.

**System Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["Image/Video/Cinema Studios"]
        B["Workflow Studio"]
        C["Agent Studio"]
        D["Design Agent"]
    end

    subgraph "Code Entity Space (Logic)"
        E["packages/studio"]
        F["packages/Vibe-Workflow"]
        G["packages/Open-Poe-AI"]
        H["packages/Open-AI-Design-Agent"]
        I["MuapiClient (lib/muapi.js)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    
    E & F & G & H --> I["MuapiClient (Unified SDK)"]
```
**Sources:** [package.json:8-13](), [package.json:123-126](), [README.md:76-78]()

### Monorepo Organization

The project uses `npm workspaces` to manage dependencies and shared logic across core studios and integrated submodules [package.json:8-13]().

| Path | Description | Role |
| :--- | :--- | :--- |
| `packages/studio` | Core Component Library | Shared React UI for Image, Video, Lip Sync, and Cinema studios [package.json:9](). |
| `packages/Vibe-Workflow` | Workflow Builder | Node-based AI pipeline builder [package.json:10](). |
| `packages/Open-Poe-AI` | Agent Platform | Conversational AI agent framework [package.json:11](). |
| `packages/Open-AI-Design-Agent` | Design Canvas | Creative agent for design tasks [package.json:12](). |
| `app/` | Next.js Application | Primary web entry point [package.json:15](). |
| `electron/` | Electron Main Process | Desktop wrapper and local inference management [package.json:139](). |

#### Architecture Data Flow
This diagram shows how different frontend entry points consume shared packages to communicate with the Muapi.ai backend or local inference binaries.

**Data Flow & Dependency Diagram**
```mermaid
graph LR
    subgraph "Entry Points"
        Next["Next.js App (app/)"]
        Vite["Vite/Electron (src/)"]
    end

    subgraph "Logic Layers"
        Studio["packages/studio"]
        LocalAI["Local Inference (sd.cpp/Wan2GP)"]
    end

    subgraph "External"
        API["api.muapi.ai"]
    end

    Next --> Studio
    Vite --> Studio
    Vite -.-> LocalAI
    Studio --> API
    LocalAI -.-> API
```
**Sources:** [package.json:14-37](), [package.json:123-126](), [afterPack.js:8-16]()

### Core Concepts

#### 1. The BYOK Model
The application does not manage its own user accounts or billing. It captures an API key and uses it in the `x-api-key` header for requests to the Muapi backend [README.md:3](). For desktop users, it also supports local inference via `sd.cpp` and `Wan2GP` [package.json:33]().

#### 2. Submodule Integration
The project leverages Git submodules to include specialized tools like `Vibe-Workflow` and `Open-Poe-AI`. These are built as separate workspaces and integrated into the main UI [package.json:8-13](), [package.json:24]().

#### 3. Desktop Distribution
The project includes a robust Electron build pipeline that packages the app for macOS, Windows, and Linux [package.json:27-37](). It features specialized post-build scripts to prune foreign SWC binaries and handle macOS ad-hoc signing [afterPack.js:5-38]().

### Next Steps

To dive deeper into specific areas of the codebase, refer to the following child pages:

*   **[Getting Started](#1.1)**: Step-by-step guide for local setup, npm workspace configuration, and obtaining Muapi.ai API keys.
*   **[Monorepo Architecture](#1.2)**: Detailed breakdown of the npm workspaces, submodule management, and how the Next.js and Electron shells consume shared packages.

**Sources:** [README.md:1-81](), [package.json:1-140](), [afterPack.js:1-38]()

---

