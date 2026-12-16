# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/release.yml
- .github/workflows/verify-macos-codesign.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- CLAUDE.md
- NOTICE
- README.md
- README_EN.md
- app/novel.go
- assets/extract-demo.png
- docs/experience/edit-tool-unicode-match-failure.md
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- internal/agent/DESIGN.md

</details>



Goink is a professional desktop AI writing system designed to solve the context-loss and consistency issues common in general-purpose AI chat for long-form fiction. Unlike stateless chat interfaces, Goink maintains a **structured memory** of the novel's world, including characters, locations, story arcs, and reader knowledge, which the AI Agent autonomously queries and updates during the creative process.

Built with **Wails v2** (Go + React 19), Goink runs entirely locally, featuring a semantic search engine powered by **ONNX Runtime** and a robust version control system based on **Git**.

## System Architecture

Goink follows a layered architecture that bridges high-level AI orchestration with low-level platform abstractions and data persistence.

### High-Level Component Interaction
The following diagram illustrates how the frontend communicates through the Wails bridge to the Go backend, and how the Agent interacts with internal subsystems via the MCP (Model Context Protocol) tool registry.

**Architecture & Data Flow**
```mermaid
graph TD
    subgraph "Frontend (React 19)"
        UI["WorkspaceShell"]
        Editor["Monaco Editor"]
        Chat["ChatPanel"]
        Store["Zustand Stores"]
    end

    subgraph "Backend (Go + Wails)"
        Wails["Wails Bindings (app/App)"]
        Agent["Agent Loop (internal/agent)"]
        MCP["MCP Tool Registry"]
        
        subgraph "Internal Subsystems"
            Git["Git Engine (internal/git)"]
            RAG["Semantic Search (internal/rag)"]
            DB["SQLite/GORM (internal/storage)"]
            LLM["LLM Transport (internal/llm)"]
        end
    end

    UI <--> Wails
    Chat <--> Wails
    Wails --> Agent
    Agent --> MCP
    MCP --> Git
    MCP --> RAG
    MCP --> DB
    Agent --> LLM
    Git --> Files[".md Files"]
    DB --> SQLite["novel-agent.db"]
```
Sources: [README.md:198-210](), [CLAUDE.md:32-58](), [internal/agent/DESIGN.md:9-27]()

## Key Concepts

### 1. The ReAct Agent Loop
The core of Goink is an autonomous agent loop defined in `internal/agent/agent.go`. Instead of a simple request-response model, the Agent uses a **ReAct** (Reasoning + Acting) pattern to decide which tools to call to fulfill a user's request. It can read chapters, search memory, update character profiles, and perform multi-turn reasoning before delivering a final response.
*   **Main Agent:** Orchestrates the primary writing task.
*   **Sub-Agents:** Specialized agents (e.g., `ReviewAgent`) can be spawned to audit content or perform specific background tasks.
*   **Tooling:** Over 30 specialized tools (MCP) allow the AI to interact with every part of the system.

Sources: [internal/agent/DESIGN.md:1-8](), [README.md:38-45](), [CLAUDE.md:37-39]()

### 2. Structured Memory & World-Building
Goink moves beyond raw text by treating the novel's world as a set of structured entities stored in SQLite:
*   **Characters:** Tracked as a directed graph of relationships with historical versioning.
*   **Locations:** Represented as a spatial graph (containment and connectivity).
*   **Timeline & Arcs:** Narrative threads with target chapter anchoring to ensure foreshadowing is resolved.
*   **Reader Perspective:** Explicitly tracks what the reader knows vs. what is hidden.

Sources: [README.md:54-79](), [CLAUDE.md:43-47]()

### 3. Git-Based Version Control
Every novel in Goink is a local Git repository. The system performs automatic commits for every significant AI action.
*   **Diff Approval:** AI-generated edits to `.md` files (chapters/outlines) are presented as a diff in the UI. Changes are only written to disk after user approval via `ApproveTool`.
*   **Safety:** Path traversal is prevented using `SafePath` [app/novel.go:117-120](), and AI access is restricted to specific directories like `chapters/` and `outlines/`.

Sources: [README.md:160-174](), [app/novel.go:64-74](), [CLAUDE.md:64-64]()

### 4. Local RAG (Retrieval-Augmented Generation)
To handle massive word counts, Goink implements a local semantic search engine.
*   **Embedder:** Uses **ONNX Runtime** to run `bge-small-zh-v1.5` locally.
*   **Vector Store:** Uses `sqlite-vec` for high-performance vector similarity search within the local database.
*   **Incremental Indexing:** Chapters are automatically indexed in the background to keep the search results current.

Sources: [README.md:46-53](), [CLAUDE.md:76-86]()

## Subsystem Map

The following table maps natural language concepts to their primary code entities:

| Concept | Go Entity (Backend) | React Component (Frontend) |
| :--- | :--- | :--- |
| **Novel Management** | `novel.Novel` [app/novel.go:54-78]() | `BookshelfView` |
| **AI Orchestration** | `agent.Agent` [internal/agent/DESIGN.md:31-37]() | `ChatPanel` |
| **Tool Execution** | `mcp_tools.Registry` [internal/agent/DESIGN.md:34-34]() | `ToolCallCard` |
| **Chapter Storage** | `git.Repo` [internal/git/]() | `ContentEditor` |
| **Writing Style** | `skill.Skill` [internal/skill/]() | `SkillMarketplace` |
| **Semantic Search** | `rag.VectorStore` [internal/rag/]() | `SearchPanel` |

## Navigation

For deeper technical dives, please refer to the following child pages:

### [Getting Started & Development Setup](#1.1)
Covers the build system requirements (Go 1.25, Wails v2, CGo), platform-specific dependencies (ONNX, SQLite headers), and the team's dual-worktree Git workflow.

### [Release & CI/CD Pipeline](#1.2)
Details the GitHub Actions workflow for building Windows (Inno Setup), macOS (DMG/Codesign), and Linux (AppImage) distributions, including runtime dependency bundling.

---
**Sources:**
- `README.md`: [1-210]()
- `CLAUDE.md`: [1-86]()
- `internal/agent/DESIGN.md`: [1-180]()
- `app/novel.go`: [38-178]()
- `.github/workflows/release.yml`: [1-171]()

---

# Page: Getting Started & Development Setup

# Getting Started & Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .githooks/commit-msg
- .githooks/pre-commit
- .github/workflows/release.yml
- .github/workflows/verify-macos-codesign.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- CLAUDE.md
- Makefile
- NOTICE
- README.md
- README_EN.md
- app/app_config.go
- assets/extract-demo.png
- build/package/linux/build-appimage.sh
- build/package/macos/build-dmg.sh
- docs/experience/edit-tool-unicode-match-failure.md
- docs/feat/v1.2.0/v1.2.0-code-review.md
- internal/config/config.go
- internal/git/DESIGN.md
- internal/git/repo.go
- internal/platform/runtime.go
- scripts/download-git.sh
- scripts/download-onnx.sh

</details>



This page provides technical instructions for building, running, and developing the Goink desktop AI writing system. It covers the environment requirements, dependency management for CGo and ONNX, and the specific git workflow used by the development team.

## System Requirements & Dependencies

Goink is built using **Wails v2**, combining a Go backend with a React 19 frontend. Due to its local semantic search capabilities, it requires CGo for SQLite-vec and ONNX Runtime.

### Platform-Specific Dependencies
- **Windows**: [Go 1.25+](https://go.dev/), [Node.js 24+](https://nodejs.org/), [Wails CLI](https://wails.io/docs/gettingstarted/installation), and a C compiler (e.g., MinGW-w64).
- **macOS**: [Go 1.25+](https://go.dev/), [Node.js 24+](https://nodejs.org/), [Wails CLI](https://wails.io/docs/gettingstarted/installation), and Xcode Command Line Tools.
- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo apt install libsqlite3-dev libgtk-3-dev libwebkit2gtk-4.1-dev gcc pkg-config
  ```
  [README.md:190-190]() | [CLAUDE.md:28-28]()

### Runtime Dependencies
Goink bundles several external binaries and models that are not included in the source tree:
1.  **MinGit**: A portable Git distribution for per-novel version control.
2.  **ONNX Runtime**: Shared libraries (`.dll`, `.so`, or `.dylib`) for local embedding execution.
3.  **BGE Model**: The `bge-small-zh-v1.5` (int8 quantized) model for semantic search.

Sources: [CLAUDE.md:30-30](), [scripts/download-onnx.sh:6-9]()

---

## Local Development Setup

The development lifecycle is managed via a `Makefile`.

### 1. Initialize Dependencies
Before the first run, you must download the runtime dependencies. These are stored in `build/runtime/` and `build/runtime/models/`.
```bash
make deps
```
This command executes `scripts/download-git.sh` and `scripts/download-onnx.sh`.
[Makefile:13-23]() | [scripts/download-onnx.sh:136-154]()

### 2. Run in Development Mode
To start Goink with hot-reloading for both the Go backend and the React frontend:
```bash
make dev
```
This wraps `wails dev -tags webkit2_41`. The `webkit2_41` tag is required for Linux compatibility.
[Makefile:9-10]() | [CLAUDE.md:10-10]()

### 3. Production Build
To create a standalone executable:
```bash
make build
```
The resulting binary will be located in the project root (e.g., `goink.exe` on Windows).
[Makefile:30-31]() | [CLAUDE.md:9-9]()

---

## Build System & Data Flow

Goink uses a specific resolution logic for its runtime files to ensure it works both in development and when packaged.

### Runtime Path Resolution
The application looks for the ONNX model and libraries in a prioritized chain:
1.  **Bundled Path**: `<appdir>/runtime/` (Production).
2.  **User Data Path**: `~/Goink/runtime/` or `~/Goink/models/` (Development fallback).

### Build Architecture Diagram
The following diagram illustrates how the Wails build process integrates Go code, the React frontend, and CGo dependencies.

**Goink Build & Dependency Flow**
```mermaid
graph TD
    subgraph "Source Space"
        GO["Go Backend (internal/*)"]
        FE["React Frontend (frontend/*)"]
        CGO["CGo Components (sqlite-vec, ONNX)"]
    end

    subgraph "Build System (Makefile/Wails)"
        DEPS["make deps"]
        SCRIPTS["scripts/download-onnx.sh"]
        WAILS["wails build"]
    end

    subgraph "External Dependencies"
        ONNX_LIB["onnxruntime.dll/so/dylib"]
        BGE["BGE ONNX Model (int8)"]
        GIT["MinGit Binaries"]
    end

    DEPS --> SCRIPTS
    SCRIPTS --> ONNX_LIB
    SCRIPTS --> BGE
    SCRIPTS --> GIT

    GO --> WAILS
    FE --> WAILS
    CGO --> WAILS
    
    ONNX_LIB -.-> |Linked at Runtime| WAILS
    BGE -.-> |Loaded at Runtime| WAILS

    WAILS --> BIN["Final Executable (goink)"]
```
Sources: [Makefile:30-31](), [scripts/download-onnx.sh:37-91](), [internal/config/config.go:81-92](), [CLAUDE.md:81-82]()

---

## Git Worktree Workflow

The Goink team uses a **dual-worktree** Git layout to facilitate multi-agent development. This allows two separate AI agents to work on different branches (e.g., `master` and `dev`) simultaneously without clobbering each other's files.

### Layout Configuration
| Worktree | Directory | Branch | Role |
| :--- | :--- | :--- | :--- |
| **Main** | `/path/to/todo` | `master` | Primary agent works here |
| **Secondary** | `/path/to/goink` | `dev` | Secondary agent works here |

### Rules for Development
1.  **Stay in your Worktree**: Never `cd` into the other worktree. Each worktree has its own HEAD and `node_modules`.
2.  **Frontend Commands**: Always run from the `frontend/` subdirectory within your current worktree. Use `npm run build`, never raw `vite` commands.
3.  **Go Commands**: Run from the root of the current worktree.
4.  **Pre-commit Hooks**: The project uses `.githooks/pre-commit` to automatically run `golangci-lint` and frontend tests based on which files were staged.

Sources: [CLAUDE.md:13-27](), [CLAUDE.md:71-71]()

---

## Platform-Specific Packaging

Goink provides scripts to package the application into platform-native installers.

### Packaging Commands
- **Windows**: `make package-windows` (Requires Inno Setup `iscc`).
- **macOS**: `make package-macos` (Creates a DMG with `hdiutil`).
- **Linux**: `make package-linux` (Creates an AppImage).

### macOS Code Signing
The macOS build process (`build/package/macos/build-dmg.sh`) performs an ad-hoc signature after injecting the runtime dependencies into the `.app` bundle.
1.  Copies `git` and `libonnxruntime.dylib` into `Contents/Resources/runtime/`.
2.  Generates a standard `Info.plist`.
3.  Executes `codesign --force --sign - "$APP_BUNDLE"` to ensure the bundle seal is consistent.

**Code Entity Mapping: Packaging Pipeline**
```mermaid
graph LR
    subgraph "Frontend Entities"
        NPM_B["npm run build"]
    end

    subgraph "Backend Entities"
        W_BUILD["wails build"]
        VER["internal/version.Version"]
    end

    subgraph "Packaging Scripts"
        WIN_ISS["build/package/windows/setup.iss"]
        MAC_SH["build/package/macos/build-dmg.sh"]
        LIN_SH["build/package/linux/build-appimage.sh"]
    end

    NPM_B --> W_BUILD
    W_BUILD --> WIN_ISS
    W_BUILD --> MAC_SH
    W_BUILD --> LIN_SH

    WIN_ISS --> EXE["goink-setup.exe"]
    MAC_SH --> DMG["goink-arm64.dmg"]
    LIN_SH --> APPIMG["goink.AppImage"]
```
Sources: [Makefile:59-78](), [build/package/macos/build-dmg.sh:13-64](), [.github/workflows/release.yml:54-67]()

---

## Release Process

Releases are semi-automated via GitHub Actions and a specific release skill for AI agents.

### Manual Release Steps (via `release` skill)
1.  **Tagging**: Create an annotated tag locally: `git tag -a vX.Y.Z -m "Release description"`.
2.  **Release Creation**: Use `gh release create` to create the release with **Chinese notes** *before* pushing the tag.
3.  **CI Trigger**: Push the tag `git push origin vX.Y.Z` to trigger the `release.yml` workflow.
4.  **CI Verification**: The workflow builds all three platforms, performs "smoke tests" (checking for binary architecture and runtime DLL existence), and uploads artifacts to the release.

Sources: [.claude/skills/release/SKILL.md:7-65](), [.github/workflows/release.yml:68-93]()

---

# Page: Release & CI/CD Pipeline

# Release & CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/checks.yml
- .github/workflows/release.yml
- .github/workflows/test.yml
- .github/workflows/verify-macos-git.yml
- .gitignore
- .gitleaks.toml
- .trae/skills/release/SKILL.md
- NOTICE
- README.md
- README_EN.md
- assets/extract-demo.png
- build/package/linux/build-appimage.sh
- build/package/macos/build-dmg.sh
- build/package/windows/setup.iss
- build/runtime/models/vocab.txt
- internal/mcp_tools/search_replace_test.go

</details>



Goink utilizes a multi-stage CI/CD pipeline built on GitHub Actions to ensure cross-platform compatibility and automated distribution. The system handles complex CGo dependencies (SQLite, ONNX Runtime) and bundles necessary runtime binaries (MinGit) to provide a zero-dependency installation experience for end-users.

## GitHub Actions Workflow Architecture

The release process is defined in [.github/workflows/release.yml](). It triggers on version tags (`v*`), manual dispatches, or specific CI branches [.github/workflows/release.yml:3-9](). The pipeline is divided into three parallel jobs: `build-windows`, `build-linux`, and `build-macos`.

### Build Environment and Dependencies
Each job initializes a standard environment with Go 1.25 and Node.js 24 [.github/workflows/release.yml:17-21](). A critical step is the resolution of CGo headers and runtime libraries:
*   **SQLite**: The pipeline downloads the SQLite amalgamation and sets `CGO_CFLAGS` to point to the temporary include directory [.github/workflows/release.yml:34-39]().
*   **ONNX & Git**: Runtime dependencies are cached using `actions/cache` and managed via external scripts [.github/workflows/release.yml:23-28](). If the cache misses, `scripts/download-git.sh` and `scripts/download-onnx.sh` are executed [.github/workflows/release.yml:41-47]().

### Build and Release Logic
The Wails CLI is used to compile the application. The version string is extracted from the git tag and injected into the Go binary via `ldflags` at `internal/version.Version` [.github/workflows/release.yml:52-54]().

**Release Data Flow**
"CI Release Flow"
```mermaid
graph TD
    Tag["Push Tag (vX.Y.Z)"] --> Trigger[".github/workflows/release.yml"]
    Trigger --> Matrix["Parallel Jobs (Win/Mac/Linux)"]
    
    subgraph Build["Build Stage"]
        Matrix --> Deps["Download Runtime Deps (ONNX/Git)"]
        Deps --> Wails["wails build (Inject version.Version)"]
    end
    
    subgraph Packaging["Packaging Stage"]
        Wails -- "Windows" --> Inno["Inno Setup (setup.iss)"]
        Wails -- "Linux" --> AppImage["build-appimage.sh"]
        Wails -- "macOS" --> DMG["build-dmg.sh"]
    end
    
    Inno --> Artifacts["Upload to GitHub Release"]
    AppImage --> Artifacts
    DMG --> Artifacts
```
**Sources:** [.github/workflows/release.yml:1-171](), [.github/workflows/test.yml:1-33]()

---

## Platform-Specific Packaging

Goink provides native installers for each platform to manage bundled dependencies like the ONNX runtime and local Git binaries.

### Windows (Inno Setup)
The Windows build uses **Inno Setup** to create an `.exe` installer. 
*   **Logic**: The script [build/package/windows/setup.iss]() defines the installation directory (defaulting to `D:\Goink` if available) and recursively includes the `build/runtime` folder [.build/package/windows/setup.iss:9-21]().
*   **Smoke Test**: The CI verifies the `PE32+` architecture of `goink.exe` and checks for the presence of `onnxruntime.dll` and VC++ Runtime DLLs (`vcruntime140.dll`, etc.) [.github/workflows/release.yml:72-91]().

### Linux (AppImage)
Linux distribution is handled via a self-contained **AppImage**.
*   **Logic**: The script [build/package/linux/build-appimage.sh]() creates an `AppDir` containing the binary and the `runtime` directory [.build/package/linux/build-appimage.sh:9-16](). It generates a `.desktop` entry and uses `appimagetool` to bundle the final file [.build/package/linux/build-appimage.sh:19-58]().
*   **Verification**: CI runs `ldd` to ensure no critical libraries are missing and performs an `--appimage-extract` test to verify bundle integrity [.github/workflows/release.yml:150-162]().

### macOS (DMG)
The macOS build produces an arm64 DMG.
*   **Logic**: The script [build/package/macos/build-dmg.sh]() injects the runtime dependencies into the `.app` bundle's `Contents/Resources/runtime/` directory [.build/package/macos/build-dmg.sh:12-19](). 
*   **Signing**: Because the script modifies the `Info.plist` after the Wails build, it performs an ad-hoc `codesign` on the `.app` bundle to maintain system compatibility [.build/package/macos/build-dmg.sh:53-56]().

**Sources:** [build/package/windows/setup.iss:1-37](), [build/package/linux/build-appimage.sh:1-60](), [build/package/macos/build-dmg.sh:1-66]()

---

## Release Skill & Human-in-the-Loop Process

To maintain consistency in release notes and branch management, the team uses a structured "Release Skill" (documented in [.claude/skills/release/SKILL.md]()). This process ensures that the GitHub Release is created manually *before* the tag is pushed, preventing the CI from creating a release with an empty body.

### Release Workflow Steps
1.  **State Confirmation**: Ensure `master` is clean and identify all commits since the last tag [.claude/skills/release/SKILL.md:10-18]().
2.  **PR Merging**: If `dev` is ahead, merge into `master` using `--no-ff` to preserve history [.claude/skills/release/SKILL.md:20-36]().
3.  **Manual Release Creation**: Create a release via `gh release create` with hand-written Chinese notes [.claude/skills/release/SKILL.md:47-56]().
4.  **Tag Push**: Push the tag to trigger the `release.yml` workflow, which uploads the built artifacts to the existing release [.claude/skills/release/SKILL.md:58-64]().

**Release Entity Mapping**
"Release Process to Code Entities"
```mermaid
graph LR
    subgraph "Git State"
        master["branch: master"]
        dev["branch: dev"]
        tag["git tag -a v*"]
    end

    subgraph "CI Logic"
        release_yml[".github/workflows/release.yml"]
        version_go["internal/version/version.go"]
    end

    subgraph "Distribution"
        gh_release["GitHub Release (Web UI)"]
        dist_bin["build/dist/*"]
    end

    dev -- "merge --no-ff" --> master
    master -- "trigger" --> tag
    tag -- "on: push tags" --> release_yml
    release_yml -- "ldflags -X" --> version_go
    release_yml -- "upload" --> gh_release
    gh_release -- "contains" --> dist_bin
```
**Sources:** [.claude/skills/release/SKILL.md:1-83](), [.github/workflows/release.yml:52-54]()

---

## Quality Assurance & Checks

Before a release is triggered, the codebase undergoes several automated checks defined in [.github/workflows/checks.yml]() and [.github/workflows/test.yml]().

| Check Type | Entity/Command | Purpose |
| :--- | :--- | :--- |
| **Secret Scan** | `gitleaks` | Prevents API keys/secrets from being committed [.github/workflows/checks.yml:10-20]() |
| **Lint (Go)** | `golangci-lint` | Static analysis for Go code [.github/workflows/checks.yml:48-69]() |
| **Lint (TS)** | `eslint` / `prettier` | Code style and quality for React frontend [.github/workflows/checks.yml:21-47]() |
| **Unit Tests** | `go test ./internal/...` | Functional verification across OS matrix [.github/workflows/test.yml:10-33]() |
| **MCP Validation**| `scripts/check_mcp_args` | Ensures Tool parameters follow naming conventions [.github/workflows/checks.yml:82-92]() |

**Sources:** [.github/workflows/checks.yml:1-92](), [.github/workflows/test.yml:1-33]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .golangci.yml
- app/handler.go
- app/novel.go
- frontend/src/components/search/SearchPanel.tsx
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- go.mod
- go.sum
- internal/git/rw.go
- internal/logger/logger.go
- internal/search/service.go
- internal/search/service_bench_test.go
- internal/search/service_test.go
- internal/search/types.go
- internal/storage/sqlite.go
- internal/web/fetch.go
- internal/web/fetch_internal_test.go
- internal/web/realworld_test.go
- main.go

</details>



Goink is built as a desktop application using the **Wails** framework, which bridges a **Go backend** with a **React frontend**. The architecture follows a modular design where the backend serves as a robust engine for novel management, version control, and AI agent orchestration, while the frontend provides a high-performance workspace for writers.

## System Overview

The system is organized into three primary layers: the **Frontend (UI)**, the **App Layer (Bindings)**, and the **Internal Packages (Core Logic)**. Communication between the frontend and backend is handled via Wails-generated TypeScript bindings that call Go methods exposed by the `app.App` struct.

### High-Level Data Flow

The following diagram illustrates how a user action (e.g., searching for a character) flows through the system:

```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["SearchPanel.tsx"] -- "calls" --> B["App.SearchAll()"]
    end

    subgraph "App Layer (Go Bindings)"
        B -- "delegates to" --> C["search.Service"]
    end

    subgraph "Internal Space (Go Logic)"
        C -- "SQL Query" --> D["character.Store"]
        C -- "SQL Query" --> E["location.Store"]
        C -- "Vector Search" --> F["rag.VectorStore"]
        D -- "GORM" --> G[("SQLite DB")]
        F -- "sqlite-vec" --> G
    end

    Sources: ["frontend/src/components/search/SearchPanel.tsx:164-184"(), "app/handler.go:225-243"(), "internal/search/service.go:63-87"()]
```

---

## The App Layer & Wails Bindings

The `app` package acts as the entry point for all frontend requests. The central `App` struct holds references to all major internal services and stores.

*   **Initialization**: The application lifecycle is managed through `OnStartup` and `OnShutdown` [app/handler.go:83-122]().
*   **Domain Handlers**: Backend logic is partitioned into domain-specific files (e.g., `app/novel.go`, `app/chapter.go`) that extend the `App` struct.
*   **Binding Generation**: Wails automatically generates TypeScript models and function proxies in `frontend/src/lib/wailsjs/go/` [frontend/src/lib/wailsjs/go/app/App.d.ts:1-176]().

For details, see [App Layer & Wails Bindings](#2.1).

---

## Internal Package Structure

The `internal/` directory contains the core business logic, isolated from the Wails framework.

| Package | Responsibility | Key Entity |
| :--- | :--- | :--- |
| `agent` | ReAct-based AI agent loop and tool execution. | `Agent` [app/handler.go:50]() |
| `git` | Git repository management and file I/O safety. | `SafePath` [internal/git/rw.go:92]() |
| `storage` | Database connection management and GORM hooks. | `RegisterOplogHooks` [app/handler.go:176]() |
| `search` | Unified search facade (SQL + Vector + Content). | `Service` [internal/search/service.go:26]() |
| `rag` | Vector storage and ONNX embedding management. | `VectorStore` [app/handler.go:54]() |

### Code Entity Relationship Map

This diagram maps natural language concepts to the specific Go structs and interfaces used in the codebase.

```mermaid
classDiagram
    class App {
        +ctx context.Context
        +db *gorm.DB
        +agent *agent.Agent
        +novel *novel.Store
        +Initialize(dataDir)
    }
    class Agent {
        +llmClient *llm.Client
        +registry *mcp_tools.Registry
        +Run(input)
    }
    class GitRepo {
        +Commit(message)
        +StageAll()
    }
    class SearchService {
        +SearchAll(query)
    }

    App *-- Agent : "orchestrates"
    App *-- SearchService : "queries"
    App *-- GitRepo : "manages novel files"
    Agent o-- LLMClient : "uses for inference"

    Sources: ["app/handler.go:40-73"(), "internal/search/service.go:26-40"(), "app/novel.go:54-78"()]
```

---

## Data Storage & Versioning

Goink uses a dual-storage strategy:
1.  **SQLite (GORM)**: Stores structured metadata such as character profiles, location graphs, and timeline entries [internal/search/service_test.go:38-50]().
2.  **Git**: Every novel is a standalone Git repository. Prose (chapters) and plans are stored as Markdown files within the repository to ensure versioning and easy diffing [app/novel.go:64-68]().

For details, see [Data Storage & Migration](#2.2) and [Git Integration & Version Control](#2.3).

---

## Configuration & Platform Abstraction

The system abstracts platform-specific details (Windows vs macOS vs Linux) via the `internal/platform` and `internal/config` packages. This includes:
*   **Path Resolution**: Dynamically locating data directories and bundled ONNX libraries [main.go:36-41]().
*   **Encryption**: Securely storing LLM API keys.
*   **Safety**: Using `SafePath` to prevent directory traversal attacks when the AI agent writes files [internal/git/rw.go:92-110]().

For details, see [Configuration & Platform Abstraction](#2.4).

---

## AI Agent Integration

The AI system is integrated deeply into the core architecture. The `agent.Agent` is initialized during `OnStartup` and has access to the `mcp_tools.Registry`, allowing it to perform actions like creating chapters or updating character notes directly via backend stores [app/handler.go:218-221]().

For details, see [AI Agent System](#3).

---

# Page: App Layer & Wails Bindings

# App Layer & Wails Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chapter.go
- app/chapter_test.go
- app/character_view.go
- app/character_view_test.go
- app/config.go
- app/config_test.go
- app/content_test.go
- app/handler.go
- app/handler_test.go
- app/history_test.go
- app/location_view.go
- app/location_view_test.go
- app/novel.go
- app/novel_test.go
- app/preference_test.go
- app/reader_test.go
- frontend/src/components/search/SearchPanel.tsx
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- internal/chapter/store.go
- internal/character/store.go
- internal/location/DESIGN.md
- internal/location/store.go
- internal/location/types.go
- internal/search/service.go
- internal/search/service_bench_test.go
- internal/search/service_test.go
- internal/search/types.go

</details>



The `app/` package serves as the entry point and binding layer for the Goink application. It defines the `App` struct, which acts as the bridge between the Go backend and the React frontend via the [Wails](https://wails.io/) framework. This layer is responsible for orchestrating the lifecycle of the application, managing internal service dependencies, and exposing domain-specific methods (Novels, Chapters, Characters, etc.) to the frontend's global `window.go` namespace.

### Architecture Overview

Goink utilizes a hub-and-spoke model where the `App` struct holds references to all core stores and services. This design ensures that frontend calls can easily access any part of the system (e.g., a Chapter update triggering a Git commit and a RAG index refresh).

#### Entity Relationship Diagram: Natural Language to Code
This diagram maps high-level system concepts to the specific Go entities that implement them within the `app` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Actions"]
        B["Application Lifecycle"]
        C["Domain Data"]
    end

    subgraph "Code Entity Space (app/ package)"
        A -->|"Calls"| D["App struct methods (e.g. CreateNovel, Chat)"]
        B -->|"Triggers"| E["OnStartup / OnShutdown"]
        C -->|"Managed by"| F["Domain Stores (novel.Store, character.Store, etc.)"]
    end

    D -->|"Defined in"| G["app/handler.go"]
    D -->|"Defined in"| H["app/novel.go"]
    D -->|"Defined in"| I["app/chapter.go"]
    E -->|"Implements"| G
    F -->|"Injected into"| G
```
**Sources:** [app/handler.go:38-73](), [app/novel.go:38-78]()

---

### The App Struct & Lifecycle

The `App` struct is the central registry for the backend. It contains pointers to database connections (`gorm.DB`), LLM clients, AI agents, and all domain-specific stores.

#### Initialization Pipeline (`OnStartup`)
When Wails launches, it triggers `OnStartup`. The initialization follows a strict sequence to ensure data integrity:
1.  **Config Loading:** Loads `AppConfig` to determine data directories [app/handler.go:86-95]().
2.  **ONNX Initialization:** Starts loading the embedding model for RAG asynchronously to avoid blocking the UI [app/handler.go:151-151]().
3.  **Database & Migration:** Opens the SQLite global database and runs GORM auto-migrations [app/handler.go:154-165]().
4.  **Store Injection:** Instantiates all internal stores (e.g., `novel.Store`, `character.Store`) and assigns them to the `App` instance [app/handler.go:181-192]().
5.  **Agent & Tools:** Registers MCP (Model Context Protocol) tools and initializes the ReAct agent [app/handler.go:203-220]().

#### Resource Cleanup (`OnShutdown`)
To prevent data corruption, `OnShutdown` performs the following:
1.  Cancels the root `context.Context` to stop all running AI agents [app/handler.go:102-105]().
2.  Stops the RAG refresh queue and closes the ONNX embedder [app/handler.go:108-114]().
3.  Closes the SQLite database connection [app/handler.go:117-121]().

**Sources:** [app/handler.go:40-73](), [app/handler.go:83-96](), [app/handler.go:99-122](), [app/handler.go:147-250]()

---

### Data Flow: Frontend to Backend

Wails generates TypeScript bindings (`frontend/src/lib/wailsjs/go/app/App.js`) that map directly to Go methods on the `App` struct.

#### Request-Response Cycle
The following diagram illustrates the flow of a typical data request, such as searching for a character.

```mermaid
sequenceDiagram
    participant FE as "Frontend (SearchPanel.tsx)"
    participant W as "Wails Bridge (App.js)"
    participant H as "Go Handler (app/handler.go)"
    participant S as "Search Service (internal/search)"
    participant DB as "SQLite (gorm.io)"

    FE->>W: "App.SearchAll(novelID, query)"
    W->>H: "Invoke SearchAll method"
    H->>S: "svc.SearchAll(ctx, novelID, query)"
    par Parallel Execution
        S->>DB: "searchEntities (SQL LIKE)"
        S->>S: "searchContent (In-memory cache)"
        S->>DB: "searchRAG (sqlite-vec)"
    end
    S-->>H: "Merge Results[]"
    H-->>W: "Return JSON Result"
    W-->>FE: "Promise.resolve(data)"
```
**Sources:** [frontend/src/components/search/SearchPanel.tsx:107-113](), [internal/search/service.go:63-88](), [app/handler.go:226-249]()

---

### Domain-Specific Handlers

The `app/` package is split into multiple files to organize the API surface by domain.

| File | Responsibility | Key Functions |
| :--- | :--- | :--- |
| `handler.go` | Lifecycle, AI Chat, Initialization | `OnStartup`, `Chat`, `ApproveTool` |
| `novel.go` | Novel management & Git repos | `CreateNovel`, `DeleteNovel`, `ExportNovel` |
| `chapter.go` | Chapter CRUD & file sync | `CreateChapter`, `GetChapters`, `UpdateChapter` |
| `character_view.go` | Character profiles & relations | `GetCharacters`, `CreateCharacter`, `DeleteCharacter` |
| `location_view.go` | Hierarchical & spatial locations | `GetLocations`, `CreateLocation`, `GetLocationRelations` |

#### Novel Management (`app/novel.go`)
The `CreateNovel` function demonstrates the integration between the database and the filesystem. When a novel is created, the handler:
1.  Inserts a record into the `novels` table [app/novel.go:60-62]().
2.  Initializes a new Git repository for the novel's ID [app/novel.go:64-68]().
3.  Creates an initial `goink.md` file within that repository [app/novel.go:71-74]().

#### Search Integration
The `App` struct holds an `atomic.Pointer` to the `search.Service`. This service coordinates three types of search:
1.  **Entity Search:** SQL `LIKE` queries against characters, locations, and arcs [internal/search/service.go:91-202]().
2.  **Content Search:** Precise string matching against an in-memory cache of chapter text [internal/search/service.go:78-78]().
3.  **RAG Search:** Semantic search using `sqlite-vec` and ONNX embeddings [internal/search/service.go:79-79]().

**Sources:** [app/novel.go:54-78](), [internal/search/service.go:26-60](), [app/character_view.go:15-24](), [app/location_view.go:15-24]()

---

### Binding Models

Data structures used for communication are defined in Go and automatically translated to TypeScript models in `frontend/src/lib/wailsjs/go/models.ts`.

*   **Inputs:** Structs ending in `Input` (e.g., `ChatInput`, `CreateNovelInput`) are used for arguments [frontend/src/lib/wailsjs/go/models.ts:3-24](), [app/novel.go:47-51]().
*   **Results:** Structs ending in `Result` (e.g., `ChatResult`, `CommitFileListResult`) wrap complex return values [frontend/src/lib/wailsjs/go/models.ts:25-40](), [frontend/src/lib/wailsjs/go/models.ts:41-72]().

**Sources:** [frontend/src/lib/wailsjs/go/models.ts:1-100](), [app/novel.go:31-33]()

---

# Page: Data Storage & Migration

# Data Storage & Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .golangci.yml
- app/setting.go
- app/testhelpers_test.go
- app/timeline_view_test.go
- docs/feat/v1.2.0/chapter-field-rename.md
- go.mod
- go.sum
- internal/apperr/business.go
- internal/chapter/store_test.go
- internal/character/store_test.go
- internal/character/types.go
- internal/location/store_test.go
- internal/logger/logger.go
- internal/migrate/migrate.go
- internal/novel/store.go
- internal/novel/store_test.go
- internal/novel/types.go
- internal/reader/store_test.go
- internal/storage/operation_log.go
- internal/storage/operation_log_inherit_test.go
- internal/storage/pagination.go
- internal/storage/pagination_test.go
- internal/storage/sqlite.go
- internal/storyarc/store_test.go
- internal/timeline/DESIGN.md
- internal/timeline/store_test.go
- internal/timeline/types.go
- internal/web/fetch.go
- internal/web/fetch_internal_test.go
- internal/web/realworld_test.go

</details>



Goink utilizes **SQLite** as its primary data store, managed through the **GORM** ORM. The system is designed for high data integrity and auditability, featuring an automated migration engine and a comprehensive operation logging system that facilitates turn-level rollbacks during AI-assisted writing.

## 1. Database Architecture & Schema

The application maintains a central SQLite database (typically `goink.db` in the data directory) which stores novel metadata, character relationships, world-building entities, and AI session history.

### 1.1 Key Data Entities
The schema is partitioned into domain-specific tables, each represented by a Go struct.

| Entity | Table Name | Purpose | Key Fields |
| :--- | :--- | :--- | :--- |
| **Novel** | `novels` | Root entity for a writing project. | `id`, `title`, `genre` |
| **Chapter** | `chapters` | Chapter metadata and structure. | `id`, `novel_id`, `chapter_number` |
| **Character** | `characters` | Character profiles (JSON-based traits). | `name`, `personality`, `abilities` |
| **Timeline** | `time_entries` | Foreshadowing and user directives. | `category`, `target_chapter`, `status` |
| **Message** | `messages` | Append-only log of AI/User chat. | `session_id`, `role`, `content` |
| **OpLog** | `operation_log` | Audit trail for all database mutations. | `table_name`, `old_values`, `new_values` |

### 1.2 Entity Relationships Diagram
This diagram maps the high-level concepts to the specific GORM models and table names used in the code.

Title: Data Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Novel Project"]
        C1["Character Profile"]
        T1["Foreshadowing/Plot Point"]
        S1["AI Chat Session"]
    end

    subgraph "Code Entity Space (GORM Models)"
        MN["novel.Novel"] -->|"Table: novels"| TN["novels"]
        MC["character.Character"] -->|"Table: characters"| TC["characters"]
        MT["timeline.TimelineEntry"] -->|"Table: time_entries"| TT["time_entries"]
        MS["session.Message"] -->|"Table: messages"| TS["messages"]
    end

    N1 -.-> MN
    C1 -.-> MC
    T1 -.-> MT
    S1 -.-> MS
```
**Sources:** `[internal/novel/types.go:7-15]()`, `[internal/character/types.go:7-16]()`, `[internal/timeline/types.go:79-94]()`, `[internal/migrate/migrate.go:84-104]()`

---

## 2. Automated Migration System

Goink implements a robust, idempotent migration system in `internal/migrate/migrate.go`. It handles schema evolution through a two-step process: manual SQL patches followed by GORM's `AutoMigrate`.

### 2.1 Migration Lifecycle
1.  **Manual Patches:** Before GORM takes control, the system executes manual `ALTER TABLE` statements to handle complex operations like renaming columns or dropping unused fields that `AutoMigrate` cannot safely automate `[internal/migrate/migrate.go:27-82]()`.
2.  **Auto-Migration:** The `Run` function iterates through a registry of model structs, calling `db.AutoMigrate(m)` to ensure tables and columns match the Go definitions `[internal/migrate/migrate.go:84-110]()`.

### 2.2 Column Renaming Strategy
To support migration from the legacy Python prototype, the system specifically targets fields where ID-based references were converted to semantic numbers (e.g., `chapter_id` to `chapter_number`) `[internal/migrate/migrate.go:33-49]()`.

**Sources:** `[internal/migrate/migrate.go:26-114]()`, `[docs/feat/v1.2.0/chapter-field-rename.md:1-20]()`

---

## 3. Operation Logging & Rollback

The `operation_log` is a critical subsystem that tracks every `create`, `update`, and `delete` operation performed on the database. This log powers the **Turn-level Rollback** mechanism, allowing the system to revert all database changes made during a specific AI agent turn.

### 3.1 GORM Callbacks
The system registers hooks into the GORM lifecycle to capture state transitions automatically.

Title: Operation Capture Flow
```mermaid
sequenceDiagram
    participant Store as "Domain Store (e.g., CharacterStore)"
    participant GORM as "GORM Hook (beforeUpdate)"
    participant DB as "SQLite Database"
    participant Log as "OperationLogRecord"

    Store->>GORM: db.Save(&entity)
    GORM->>DB: fetchOldRow()
    DB-->>GORM: Returns current JSON state
    GORM->>GORM: InstanceSet("oplog:update_old", oldRow)
    Store->>GORM: Commit Update
    GORM->>Log: buildRecord(old, new)
    Log->>DB: INSERT INTO operation_log
```
**Sources:** `[internal/storage/operation_log.go:69-107]()`, `[internal/storage/operation_log.go:168-205]()`

### 3.2 The Turn Context
Operations are grouped by `SessionID` and `TurnID`. The `agent.Run()` loop injects this metadata into the context using `storage.WithTurn` `[internal/storage/operation_log.go:24-26]()`.
*   **AI Operations:** Automatically tagged with the current turn ID.
*   **User Operations:** If no `TurnInfo` is found in the context (e.g., manual UI edits), the system attempts to inherit the `TurnID` from the entity's previous log entry to ensure user edits are rolled back if the surrounding AI turn is reverted `[internal/storage/operation_log.go:134-139]()`.

**Sources:** `[internal/storage/operation_log.go:13-63]()`, `[internal/storage/operation_log.go:130-164]()`

---

## 4. Append-Only Models

Several core entities use an append-only strategy to preserve history and prevent data loss during AI hallucinations.

### 4.1 Character Relations
Instead of updating a relationship, the system marks the old record as `is_current = false` and inserts a new record. This provides a complete evolutionary history of how two characters' feelings towards each other have changed over the course of the novel `[internal/character/types.go:23-32]()`.

### 4.2 Message History
Messages are strictly append-only. The agent context is constructed by reading these messages in sequence. Context compression is handled by creating a new "summary" message and marking previous segments, rather than deleting records `[internal/migrate/migrate.go:99]()`.

**Sources:** `[internal/character/types.go:47-57]()`, `[internal/character/types.go:21-44]()`

---

## 5. Pagination Utilities

The `internal/storage/pagination.go` file provides a unified interface for paginated queries, ensuring consistency between the Go backend and the React frontend.

*   **`PageParams`**: Standardizes `Page` and `Size`. A `Size` of `-1` is normalized to return all records `[internal/storage/pagination.go:13-29]()`.
*   **`PageResult[T]`**: A generic wrapper that includes the items, total count, and total pages `[internal/storage/pagination.go:4-10]()`.
*   **`NewPageResult`**: A helper function that handles edge cases, such as ensuring `Items` is never `null` in JSON output (initializing to an empty slice instead) `[internal/storage/pagination.go:37-59]()`.

**Sources:** `[internal/storage/pagination.go:1-59]()`, `[internal/storage/pagination_test.go:5-14]()`

---

# Page: Git Integration & Version Control

# Git Integration & Version Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/app_config.go
- frontend/src/components/git/GitHistoryList.test.tsx
- frontend/src/components/git/GitHistoryList.tsx
- frontend/src/components/git/useCommitFiles.ts
- frontend/src/components/git/useFileDiff.ts
- frontend/src/components/git/useGitStore.ts
- frontend/src/components/git/useInfiniteCommitLog.ts
- frontend/src/components/novel/NovelDialogs.tsx
- frontend/src/components/shell/StatusBar.tsx
- frontend/src/stores/useEditorStore.ts
- internal/config/config.go
- internal/git/DESIGN.md
- internal/git/repo.go
- internal/git/rw.go
- internal/platform/runtime.go
- internal/rollback/rollback.go
- internal/rollback/store.go
- internal/rollback/types.go
- main.go
- scripts/download-git.sh
- scripts/download-onnx.sh

</details>



Goink implements a granular version control system by treating every novel as a standalone Git repository. This integration ensures that every change—whether made by the user or an AI agent—is tracked, auditable, and reversible.

## Repository Architecture

Each novel is isolated within its own Git repository located in the `novels/{novelID}` subdirectory of the application data directory [internal/config/config.go:54-56](). 

### Repository Initialization
When a novel is created or opened, the `git.New` function ensures the environment is ready:
1.  **Binary Resolution**: It locates the `git` executable, prioritizing bundled versions (MinGit on Windows) before falling back to the system PATH [internal/platform/runtime.go:31-60]().
2.  **Initialization**: If `.git` is missing, it runs `git init` and sets local `user.name` and `user.email` to prevent commit failures in environments without global Git configurations [internal/git/repo.go:82-91]().
3.  **Bootstrap**: An initial empty commit is created with a `.gitkeep` file in the `chapters/` directory to establish the `main` branch [internal/git/repo.go:92-104]().

### File Path Safety (`SafePath`)
To prevent directory traversal attacks (where an AI agent might attempt to write to sensitive system files), all file operations are wrapped in `SafePath` [internal/git/rw.go:92-110]().
*   **Validation**: It resolves the absolute path of the target and ensures it resides strictly within the novel's root directory or the `~/.goink/` configuration folder [internal/git/rw.go:76-89]().
*   **Platform Adaptation**: On Windows, it performs case-insensitive prefix checks to account for NTFS behavior [internal/git/rw.go:98-103]().

## Commit Model & Turn Lifecycle

Goink follows a **Per-Turn Commit Model**. Every interaction (a "turn") in the AI chat that results in file modifications is committed to the repository.

### User vs. AI Changes
*   **User Changes**: Manual edits in the `ContentEditor` trigger autosaves and subsequent commits labeled with user intent.
*   **AI Changes**: When an agent uses a tool (e.g., `write_chapter`), the changes are staged. If the user has "Approval Mode" enabled, these changes are held in a pending state for diff review.

### Diff & Approval Workflow
Before an AI-generated change is finalized, the system can generate a unified diff using `DiffContent` [internal/git/repo.go:125-161]().
1.  **Temporary Comparison**: The system writes the proposed content to a temporary file and uses `git diff --no-index` to compare it against the current workspace version [internal/git/repo.go:151-152]().
2.  **Path Sanitization**: The resulting diff output is sanitized to replace temporary system paths with the relative project paths (e.g., `chapters/001.md`) for display in the frontend `DiffView` [internal/git/repo.go:156-160]().

**Entity Mapping: Git Operations to Code**

```mermaid
graph TD
    subgraph "Frontend (React)"
        A["GitHistoryList.tsx"] -- "calls" --> B["useInfiniteCommitLog"]
        C["GitCommitView.tsx"] -- "subscribes" --> D["useGitStore"]
    end

    subgraph "Backend Bindings (app/)"
        B -- "Wails: GetCommitLog" --> E["App.GetCommitLog"]
        E -- "invokes" --> F["git.Repo.Log"]
    end

    subgraph "Internal Git Logic (internal/git/)"
        F -- "exec" --> G["git log --format"]
        H["git.Repo.Commit"] -- "exec" --> I["git commit -m"]
        J["git.Repo.DiffContent"] -- "exec" --> K["git diff --no-index"]
    end

    G -.-> L[".git/ Storage"]
    I -.-> L
```
Sources: [internal/git/repo.go:21-25](), [internal/git/repo.go:125-161](), [frontend/src/components/git/GitHistoryList.tsx:51-56](), [internal/platform/runtime.go:31-60]()

## Rollback Mechanism

Goink provides a "Turn-level Rollback" which allows users to revert the state of the entire novel (files and database entities) to a specific point in time.

### The Operation Log
The `operation_log` table in SQLite tracks every significant change. Each log entry links a database state change to a specific Git commit hash [internal/git/repo.go:28-38]().

### Rollback Execution Flow
When a rollback is triggered for a specific turn:
1.  **Identify Hashes**: The system retrieves all Git commit hashes associated with the turns occurring *after* the target rollback point.
2.  **Git Revert**: The `RevertNoCommit` function is called with the list of hashes in reverse chronological order [internal/git/repo.go:195-206]().
3.  **Conflict Handling**: If a revert fails due to a merge conflict, the system executes `RevertAbort` to clean the working directory and returns an error to the user [internal/git/repo.go:209-215]().
4.  **Finalization**: Once files are reverted, the database stores (Characters, Locations, etc.) perform a corresponding internal state restoration.

**Data Flow: Rollback Lifecycle**

```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant R as rollback.Service
    participant G as git.Repo
    participant D as SQLite (operation_log)

    U->>R: Trigger Rollback (Turn ID)
    R->>D: Query commit hashes > Turn ID
    D-->>R: List of Hashes [H3, H2]
    R->>G: RevertNoCommit([H3, H2])
    loop Reverse Order
        G->>G: git revert --no-commit H3
        G->>G: git revert --no-commit H2
    end
    G-->>R: Success
    R->>G: Commit("Rollback to Turn X")
    R->>D: Truncate logs > Turn ID
    R-->>U: UI Refresh
```
Sources: [internal/git/repo.go:195-206](), [internal/git/repo.go:209-215](), [internal/config/config.go:49-51]()

## Key Implementation Details

### Git Binary Resolution Order
To ensure portability, the system searches for Git in the following order:
1.  **App Bundled**: `runtime/git/` relative to the executable [internal/platform/runtime.go:42-46]().
2.  **Data Directory**: `runtime/git/` in the user's data folder (common in development) [internal/platform/runtime.go:49-52]().
3.  **System PATH**: The standard `git` command [internal/platform/runtime.go:55-57]().

### Summary Table: Git Package Components

| Function/Struct | Responsibility | File Reference |
| :--- | :--- | :--- |
| `Repo` struct | Encapsulates the novel directory and git binary path. | [internal/git/repo.go:21-25]() |
| `DiffContent` | Generates unified diffs for uncommitted strings. | [internal/git/repo.go:125-161]() |
| `SafePath` | Prevents path traversal and ensures OS compatibility. | [internal/git/rw.go:92-110]() |
| `ResolveGit` | Platform-specific logic to find a working Git binary. | [internal/platform/runtime.go:31-60]() |
| `RevertNoCommit` | Reverts multiple commits without creating new ones immediately. | [internal/git/repo.go:195-206]() |

Sources: [internal/git/repo.go:1-230](), [internal/git/rw.go:1-110](), [internal/platform/runtime.go:1-130]()

---

# Page: Configuration & Platform Abstraction

# Configuration & Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/app_config.go
- app/update.go
- frontend/src/components/update/useUpdateCheck.ts
- internal/config/config.go
- internal/config/store.go
- internal/git/DESIGN.md
- internal/git/repo.go
- internal/platform/runtime.go
- scripts/download-git.sh
- scripts/download-onnx.sh

</details>



Goink utilizes a multi-layered configuration system and platform abstraction layer to manage application state, data persistence, and external runtime dependencies (Git and ONNX). This ensures consistent behavior across Windows, macOS, and Linux while handling sensitive information like LLM API keys through encryption.

## Application Configuration Lifecycle

The configuration system is split into two primary entities: the **AppConfig** (bootstrap pointer) and **AppSettings** (database-backed state).

### Bootstrap Configuration (AppConfig)
The `AppConfig` is stored in a "pointer file" at `~/.goink/config.json`. Its primary role is to define the `DataDir`, which tells the application where the main SQLite database and novel repositories reside [internal/config/config.go:37-41]().

*   **Initialization**: If the pointer file is missing, the application returns `ErrNotInitialized`, triggering the frontend initialization wizard [internal/config/config.go:15-16]().
*   **Resolution**: The system automatically expands home directory tildes (`~`) to absolute paths [internal/config/config.go:142-152]().

### Runtime Settings (AppSettings)
Persistent application state is stored in the `app_config` table within the global SQLite database. This table is managed via GORM and follows a single-row singleton pattern (ID=1) [internal/config/store.go:13-25]().

| Field | Purpose |
| :--- | :--- |
| `LastNovelID` | Tracks the last opened novel for workspace restoration [internal/config/store.go:15](). |
| `ApprovalMode` | Controls whether AI file edits require manual user confirmation (`manual` vs `auto`) [internal/config/store.go:18](). |
| `GitName` / `GitEmail` | Used to configure local Git repository identity [internal/config/store.go:21-22](). |
| `LastUpdateCheckAt` | Stores the timestamp of the last GitHub release check for 12h throttling [internal/config/store.go:24](). |

**Sources:** [internal/config/config.go:1-182](), [internal/config/store.go:1-50]()

---

## Platform & Runtime Abstraction

The `platform` package abstracts OS-specific path logic and runtime dependency resolution. This is critical for the "zero-install" experience where Goink bundles its own Git and ONNX binaries.

### Data Directory Resolution
The `DataDir()` function determines the root for all user data [internal/platform/runtime.go:132-150]():
1.  **Environment Variable**: Overridden by `GOINK_DATA_DIR` (used in E2E tests).
2.  **Windows**: Defaults to the executable's directory (Portable Mode), unless running from a temp folder.
3.  **macOS/Linux**: Defaults to `~/Goink/`.

### Runtime Dependency Resolution
Goink requires `git` for version control and `onnxruntime` for local embeddings. The resolution logic follows a strict priority:
1.  **Bundled Runtime**: `app_dir/runtime/` (highest priority).
2.  **User Runtime**: `data_dir/runtime/`.
3.  **System Path**: Fallback to system-installed binaries (e.g., `/usr/bin/git`).

### Entity Mapping: Platform Paths
The following diagram bridges the abstract "Runtime Dependencies" to the specific file resolution logic in the `platform` package.

**Diagram: Runtime Dependency Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request Git Binary"]
        B["Request ONNX Library"]
    end

    subgraph "Code Entity Space (internal/platform/runtime.go)"
        A --> R_Git["ResolveGit()"]
        B --> R_Onnx["ResolveOnnxLib()"]

        R_Git --> B_Git["bundledGitPath()"]
        R_Git --> D_Git["dataDirBundledGitPath()"]
        R_Git --> S_Git["exec.LookPath('git')"]

        R_Onnx --> B_Onnx["bundledRuntimeDirs()"]
        R_Onnx --> D_Onnx["DataDir() + '/runtime'"]
        R_Onnx --> S_Onnx["systemOnnxPaths()"]
    end

    subgraph "Platform Specifics"
        B_Git -- "Windows" --> W_Git["mingw64/bin/git.exe"]
        B_Onnx -- "macOS" --> M_Onnx["libonnxruntime.dylib"]
        B_Onnx -- "Linux" --> L_Onnx["libonnxruntime.so"]
    end
```
**Sources:** [internal/platform/runtime.go:25-130](), [internal/platform/runtime.go:152-214]()

---

## External Dependency Management

Goink uses shell scripts to automate the acquisition of binary dependencies during the build process.

### Git (MinGit)
On Windows, the system downloads **MinGit**, a portable Git distribution (~48MB) [scripts/download-git.sh:8-27](). On macOS and Linux, it attempts to copy the native system Git into the runtime directory to ensure portability within the AppImage or DMG [scripts/download-git.sh:29-51]().

### ONNX & BGE Model
The system downloads the `onnxruntime` shared libraries and the **BGE-Small-ZH-v1.5** embedding model (quantized to `int8` for performance) [scripts/download-onnx.sh:11-35](). On Windows, it also harvests `vcruntime140.dll` and related VC++ redistributables from the system to prevent "DLL not found" errors on clean installs [scripts/download-onnx.sh:93-134]().

**Sources:** [scripts/download-git.sh:1-58](), [scripts/download-onnx.sh:1-154]()

---

## Update Checker Logic

The update system implements a dual-layer throttling mechanism to minimize GitHub API usage.

1.  **Backend Throttling**: `CheckUpdate(skipDismiss bool)` in `app/update.go` enforces a `12 * time.Hour` interval using the `LastUpdateCheckAt` timestamp [app/update.go:13-23]().
2.  **Frontend Scheduling**: The `useUpdateCheck` hook triggers an initial check 30 seconds after startup, followed by a periodic check every 12 hours and 5 minutes [frontend/src/components/update/useUpdateCheck.ts:7-11]().
3.  **Version Dismissal**: Users can choose to "Ignore" a specific version. This is stored in `AppSettings.DismissedVersion` and prevents future prompts for that specific `tagName` [app/update.go:40-46]().

**Diagram: Update Check Sequence**
```mermaid
sequenceDiagram
    participant FE as React (useUpdateCheck)
    participant BE as Go (App.CheckUpdate)
    participant DB as SQLite (app_config)
    participant GH as GitHub API

    FE->>BE: CheckUpdate(skipDismiss=false)
    BE->>DB: Load AppSettings
    DB-->>BE: LastUpdateCheckAt, DismissedVersion
    
    alt TimeSince(LastUpdate) < 12h
        BE-->>FE: return nil (Throttled)
    else TimeSince(LastUpdate) >= 12h
        BE->>GH: Get Latest Release
        GH-->>BE: tagName: "v1.2.0"
        BE->>DB: Update LastUpdateCheckAt
        alt tagName == DismissedVersion
            BE-->>FE: return nil
        else
            BE-->>FE: return CheckResult{hasUpdate: true}
            FE->>FE: setShowUpdate(true)
        end
    end
```
**Sources:** [app/update.go:1-57](), [frontend/src/components/update/useUpdateCheck.ts:1-53]()

---

## Directory Structure Summary

The following table describes the standard directory layout resolved by the `config` and `platform` packages.

| Path Component | Code Reference | Description |
| :--- | :--- | :--- |
| `~/.goink/config.json` | `configPath()` | Bootstrap pointer to the Data Directory. |
| `{DataDir}/novel-agent.db` | `GlobalDBPath()` | Main SQLite database for settings and metadata. |
| `{DataDir}/novels/{id}/` | `NovelDirPath(id)` | Git repository for a specific novel. |
| `{AppDir}/runtime/models/` | `ModelsDir()` | Bundled ONNX embedding models. |
| `~/.goink/llm_config.enc` | `LLMConfigPath()` | Encrypted LLM provider and API key configuration. |
| `~/.goink/skills/` | `UserSkillsDir()` | Directory for user-defined writing skills (YAML). |

**Sources:** [internal/config/config.go:48-92](), [internal/platform/runtime.go:132-150]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat.go
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/ContextRing.tsx
- frontend/src/components/chat/types.ts
- internal/agent/DESIGN.md
- internal/agent/agent.go
- internal/agent/events.go
- internal/agent/tokens.go

</details>



The AI Agent System in Goink is a ReAct-based orchestration engine designed for long-form creative writing. It manages the interaction between Large Language Models (LLMs), structured novel data, and a suite of specialized tools. The system supports multi-agent collaboration, streaming events to the frontend, and proactive context management to maintain performance within LLM token limits.

### System Overview Diagram

The following diagram illustrates the relationship between the natural language interaction layer and the core code entities that drive the agent loop.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input (ChatPanel)"]
        AIResponse["Streaming Response (Thinking/Content)"]
        ToolFeedback["Tool Execution Feedback"]
    end

    subgraph "Code Entity Space (internal/agent)"
        AgentLoop["Agent.Run() [internal/agent/agent.go]"]
        Registry["mcp_tools.Registry [internal/mcp_tools/registry.go]"]
        SessionStore["session.Store [internal/session/store.go]"]
        LLMClient["llm.Client [internal/llm/client.go]"]
        
        subgraph "Agent Configuration"
            Identity["agentcfg.AgentIdentity"]
            Allowlist["agentcfg.Allowlist"]
        end
    end

    UserPrompt -->|"App.Chat()"| AgentLoop
    AgentLoop -->|"Streaming Request"| LLMClient
    LLMClient -->|"EventContent / EventThinking"| AIResponse
    AgentLoop -->|"Tool Call"| Registry
    Registry -->|"ToolResult"| ToolFeedback
    ToolFeedback -->|"Append to Messages"| AgentLoop
    AgentLoop -->|"Persist Turn"| SessionStore
    Identity -.-> AgentLoop
    Allowlist -.-> AgentLoop
```
**Sources:** [internal/agent/agent.go:28-39](), [app/chat.go:41-172](), [internal/agent/DESIGN.md:11-27]()

---

## Core Components

### 3.1 Agent Loop & Execution
The `Agent.Run` method is the heart of the system. It implements a ReAct (Reasoning and Acting) loop that continues until the LLM provides a final response or hits the `MaxTurns` limit (default 100). The loop handles:
*   **Streaming:** Real-time push of `EventThinking` and `EventContent` to the frontend via Wails events.
*   **Tool Lifecycle:** Transitioning through `PhaseSelected`, `PhaseExecuting`, and `PhaseCompleted`.
*   **Error Recovery:** Automatic retries for transient LLM errors and stuck-loop detection.
*   **Sub-Agents:** The ability for the Main Agent to delegate tasks to specialized agents (e.g., `ReviewAgent`) via the `run_subagent` tool.

For details, see [Agent Loop & Execution](#3.1).
**Sources:** [internal/agent/agent.go:152-213](), [internal/agent/events.go:5-17](), [internal/agent/DESIGN.md:180-205]()

### 3.2 Agent Configuration & System Prompts
Agents are defined by their identity and tool access. The system distinguishes between `MainAgent`, `ReviewAgent`, and `MemoryAgent`. 
*   **System Prompts:** Constructed from static identity templates and dynamic "System 2" context, which includes a snapshot of the novel's current state (e.g., character profiles, recent plot points).
*   **Tool Allowlists:** Each agent type is restricted to a subset of tools to prevent hallucination or unauthorized state modification.

For details, see [Agent Configuration & System Prompts](#3.2).
**Sources:** [internal/agent/agent.go:93-106](), [app/chat.go:101-108](), [internal/agent/DESIGN.md:81-87]()

### 3.3 MCP Tools Registry
Goink uses a Model Context Protocol (MCP) inspired registry to manage tools. Tools are grouped into categories such as `novel`, `character`, `timeline`, and `web`.
*   **Schema Generation:** The registry automatically generates OpenAI-compatible JSON schemas for tool definitions.
*   **Execution:** Tools have access to the database and file system, with sensitive operations requiring manual approval.

For details, see [MCP Tools Registry](#3.3).
**Sources:** [internal/agent/agent.go:169-170](), [internal/agent/DESIGN.md:91-110]()

### 3.4 Context Compression & Session Management
To handle the massive context of a novel, the agent tracks token usage per role (`system`, `user`, `assistant`, `tool`).
*   **Automatic Trigger:** When usage exceeds 80% of the model's context window, the agent triggers a compression cycle.
*   **Session Versioning:** Conversations are versioned. Compression creates a new version with a summarized history, keeping the message list lean for the LLM while preserving the full audit log in the database.

For details, see [Context Compression & Session Management](#3.4).
**Sources:** [internal/agent/agent.go:201-213](), [internal/agent/tokens.go:15-27](), [internal/agent/tokens.go:65-80]()

### 3.5 Approval Workflow
Sensitive tools (like those that modify chapter content) are routed through an `Approver` interface.
*   **Manual Mode:** The agent loop pauses, emits a `PhaseAwaitingApproval` event, and waits for a frontend signal.
*   **Auto Mode:** Bypasses the wait if the user has enabled automatic edits in settings.

For details, see [Approval Workflow](#3.5).
**Sources:** [internal/agent/agent.go:34](), [frontend/src/components/chat/ChatPanel.tsx:47-58](), [internal/agent/events.go:29]()

---

## Event Data Flow

The frontend `ChatPanel` listens for `AgentEvent` payloads emitted during the `Agent.Run` loop. These events are sequenced to ensure correct ordering in the UI.

### Event Mapping Diagram

```mermaid
sequenceDiagram
    participant Agent as Agent Loop (Go)
    participant Wails as Wails Event Bus
    participant UI as ChatPanel (React)

    Agent->>Wails: EventsEmit("agent:turn_id", EventThinking)
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Update ThinkingBlock

    Agent->>Wails: EventsEmit("agent:turn_id", EventToolCall {Phase: "executing"})
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Render ToolCallCard (Loading)

    Agent->>Wails: EventsEmit("agent:turn_id", EventToolCall {Phase: "completed"})
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Update ToolCallCard (Success)

    Agent->>Wails: EventsEmit("agent:turn_id", EventUsage)
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Update ContextRing (%)
```
**Sources:** [internal/agent/events.go:21-44](), [frontend/src/components/chat/ChatPanel.tsx:129-133](), [frontend/src/components/chat/types.ts:4-13]()

### Event Types Summary
| Event Type | Code Symbol | Description |
| :--- | :--- | :--- |
| **Thinking** | `EventThinking` | Raw reasoning text (e.g., DeepSeek R1). |
| **Content** | `EventContent` | Standard assistant response chunks. |
| **Tool Call** | `EventToolCall` | Updates on tool selection, execution, or failure. |
| **Usage** | `EventUsage` | Token counts and context window percentage. |
| **Compression** | `EventCompression` | Notification that context is being summarized. |
| **Retry** | `EventRetrying` | Notification of a transient failure and backoff status. |

**Sources:** [internal/agent/events.go:8-17](), [frontend/src/components/chat/types.ts:4-13]()

---

# Page: Agent Loop & Execution

# Agent Loop & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat.go
- docs/experience/golang-traps.md
- docs/issue/open-issues-pending-features.md
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/ContextRing.tsx
- frontend/src/components/chat/types.test.ts
- frontend/src/components/chat/types.ts
- internal/agent/DESIGN.md
- internal/agent/agent.go
- internal/agent/compress.go
- internal/agent/errors.go
- internal/agent/events.go
- internal/agent/interrupt.go
- internal/agent/retry.go
- internal/agent/retry_test.go
- internal/agent/tokens.go
- internal/agentcfg/skill_catalog.go
- internal/mcp_tools/schema_test.go
- internal/session/DESIGN.md
- internal/session/types.go
- internal/session/types_test.go
- internal/storage/operation_log_design.md

</details>



The Agent Loop is the core orchestration engine of Goink, responsible for managing the lifecycle of a conversation turn. It handles the iterative process of calling Large Language Models (LLMs), executing tools via the Model Context Protocol (MCP), and managing context state. The implementation resides primarily in `internal/agent/agent.go` and is designed to be a robust, re-entrant loop capable of handling both primary user interactions and specialized sub-agent tasks.

## 1. Core Execution Loop (`Run`)

The `Run` function is the entry point for all agent activities [internal/agent/agent.go:152-152](). It orchestrates a multi-turn ReAct (Reasoning and Acting) cycle where the LLM can generate text or call tools sequentially until a final response is produced or a safety limit is reached.

### Loop Lifecycle
1.  **Initialization**: Sets up token trackers, event sequences, and the interrupt tracker [internal/agent/agent.go:167-176]().
2.  **Token Budget Check**: Before each LLM call, the agent checks if the current message history exceeds 80% of the model's context window. If so, it triggers context compression [internal/agent/agent.go:201-207]().
3.  **LLM Streaming**: Calls `llm.ChatStream` to receive chunks of thinking content, text, or tool calls [internal/agent/agent.go:231-231]().
4.  **Event Emission**: Real-time events (e.g., `EventThinking`, `EventContent`, `EventToolCall`) are emitted via Wails to the frontend [internal/agent/events.go:5-17]().
5.  **Tool Execution**: If the LLM requests tool calls, the agent iterates through them, performing validation, approval checks (if required), and execution [internal/agent/agent.go:289-328]().
6.  **Context Injection**: Tool results are appended to the message history, and the loop repeats [internal/agent/agent.go:338-344]().

### Data Flow: Chat Request to Agent Loop
This diagram bridges the high-level `App` binding to the internal `Agent` execution logic.

```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        A["ChatPanel.tsx"] -- "App.Chat(input)" --> B["app/chat.go"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "1. Load Session" --> C["session.Store"]
        B -- "2. Build Context" --> D["agentcfg.BuildSystemMessages"]
        B -- "3. Invoke" --> E["agent.Agent.Run()"]
        
        E -- "Stream Loop" --> F["llm.Client.ChatStream()"]
        F -- "Tool Call" --> G["mcp_tools.Registry.Execute()"]
        G -- "Result" --> E
        
        E -- "EventsEmit" --> H["AgentEvent"]
        H -- "WebSocket/Wails" --> A
    end
    
    style E stroke-width:4px
```
**Sources:** [app/chat.go:41-172](), [internal/agent/agent.go:152-360](), [frontend/src/components/chat/ChatPanel.tsx:131-184]()

---

## 2. Tool Call Lifecycle & Approval

Tool execution follows a strict state machine to ensure safety and provide UI feedback.

| Phase | Description | Source |
| :--- | :--- | :--- |
| `selected` | The LLM has proposed using this tool. | [internal/agent/events.go:29-29]() |
| `executing` | Arguments are parsed and the tool logic is running. | [internal/agent/events.go:29-29]() |
| `awaiting_approval` | Tool requires manual user confirmation (e.g., file writes). | [internal/agent/events.go:29-29]() |
| `completed` | Tool finished successfully. | [internal/agent/events.go:29-29]() |
| `failed` | Tool encountered a system or logic error. | [internal/agent/events.go:29-29]() |

### Stuck-Loop & Failure Detection
The agent utilizes an `interruptTracker` to prevent infinite loops or repeated failures:
*   **System Failures**: 5 consecutive errors (e.g., DB connection loss) trigger an interrupt [internal/agent/interrupt.go:105-107]().
*   **Argument Failures**: 5 consecutive invalid argument errors from the LLM trigger an interrupt [internal/agent/interrupt.go:108-110]().
*   **Global Streak**: 10 total consecutive failures of any kind trigger a safety halt [internal/agent/interrupt.go:111-113]().

**Sources:** [internal/agent/interrupt.go:69-122](), [internal/agent/agent.go:167-167]()

---

## 3. Context Compression Mechanism

When the token budget is nearly exhausted, the agent performs a "Context Compression" to shrink the history while preserving essential state.

### Process Logic
1.  **Summary Generation**: The agent sends the entire history to the LLM with a specialized `compressionPrompt` to generate a structured summary [internal/agent/compress.go:19-47]().
2.  **Message Retention**: Only the last 15 user messages and the most recent turns are kept as raw history [internal/agent/compress.go:40-41]().
3.  **Version Increment**: The `Session.ActiveVersion` is incremented in the database [internal/agent/compress.go:204-208]().
4.  **New Baseline**: The summary and retained messages are written as the first messages of the new version. All future queries for that session will only see messages associated with the new `ActiveVersion` [internal/agent/compress.go:210-222]().

**Sources:** [internal/agent/compress.go:68-119](), [internal/session/types.go:11-11]()

---

## 4. Sub-Agent Execution (`RunSubAgent`)

The `RunSubAgent` mechanism allows the Main Agent to delegate specialized tasks (like `memory` updates or `review` analysis) to isolated agent instances.

### Implementation Details
*   **Encapsulation**: Sub-agents are spawned via the `run_subagent` tool. They receive a fresh system prompt based on their `AgentType` [internal/agent/agent.go:92-95]().
*   **Shared Event Sequence**: Sub-agents share the `EventSeq` pointer with their parent, ensuring that events emitted by the sub-agent are ordered correctly within the main turn's UI [internal/agent/agent.go:118-118]().
*   **Memory Management**: Sub-agents perform "In-Memory" compression if they hit token limits, avoiding database version bloat for transient tasks [internal/agent/compress.go:122-193]().

### Sub-Agent Lifecycle Diagram
This diagram shows how `RunSubAgent` bridges the tool registry and the core loop.

```mermaid
sequenceDiagram
    participant M as Main Agent Loop
    participant R as MCP Registry
    participant S as Sub-Agent Loop
    participant L as LLM Provider

    M->>L: Chat Request
    L-->>M: ToolCall: run_subagent(type="review", ...)
    M->>R: Execute("run_subagent")
    R->>S: Agent.RunSubAgent(ctx, subOpts)
    Note over S: Inherits EventSeq pointer
    S->>L: Sub-task Chat Request
    L-->>S: Final Text (Report)
    S-->>R: Return Report
    R-->>M: ToolResult (Report)
    M->>L: Continue with Report context
```
**Sources:** [internal/agent/agent.go:91-137](), [internal/agent/agent.go:42-57]()

---

## 5. Token Tracking & Retry Logic

### Token Budget Tracking
The agent tracks tokens per role (`system`, `user`, `assistant`, `tool`) [internal/agent/tokens.go:15-16](). It calculates a `usage_ratio` based on the model's `ContextWindow` to inform the compression trigger [internal/agent/tokens.go:74-76]().

### Retry Logic
The `streamLoop` includes a retry mechanism for transient LLM errors:
*   **Max Retries**: The loop attempts to resume the stream up to a defined limit.
*   **Exponential Backoff**: Retries wait for an increasing duration to allow provider rate limits to reset.
*   **Partial Recovery**: When a retry occurs, the agent emits an `EventRetrying` with a `ClearFromSeq` ID, telling the frontend to wipe any partial, unconfirmed text chunks from the failed attempt [internal/agent/events.go:42-42](), [frontend/src/components/chat/types.ts:107-112]().

**Sources:** [internal/agent/tokens.go:32-93](), [internal/agent/agent.go:231-280](), [internal/agent/events.go:15-15]()

---

# Page: Agent Configuration & System Prompts

# Agent Configuration & System Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/agent/DESIGN.md
- internal/agentcfg/identity.go
- internal/agentcfg/novel_profile.go
- internal/llm/web_search.go
- internal/mcp_tools/delete_tools.go
- internal/mcp_tools/preference_tools.go
- internal/mcp_tools/registry.go
- internal/mcp_tools/setting_tools.go
- internal/mcp_tools/web_fetch_tools.go
- internal/mcp_tools/web_search_tools.go
- internal/preference/format.go
- internal/preference/types.go
- internal/setting/format.go
- internal/setting/store.go
- internal/setting/types.go
- internal/web/fetch_test.go

</details>



The Agent Configuration system defines the identities, capabilities, and contextual awareness of the AI agents within Goink. It utilizes a dual-prompt strategy (System1 and System2) to balance static identity with dynamic novel state while remaining KV-cache friendly.

## Agent Identities & Types

Goink defines three distinct agent types, each with a specialized role in the creative process. These identities are managed in `internal/agentcfg/identity.go` [internal/agentcfg/identity.go:3-10]().

| Agent Type | Code Identifier | Primary Responsibility |
|:---|:---|:---|
| **Main Agent** | `MainAgent` | The primary creative assistant responsible for writing, planning, and world-building maintenance. |
| **Review Agent** | `ReviewAgent` | A professional editor role that critiques drafts and identifies consistency issues. |
| **Memory Agent** | `MemoryAgent` | A specialized agent for deep retrieval and analysis of story history. |

### Tool Allowlists
Each agent type is restricted to a specific subset of MCP tools to ensure focused execution and prevent unauthorized operations (e.g., preventing the Review Agent from deleting character records). These are defined as string slices and converted to sets for $O(1)$ lookup during the agent loop [internal/agentcfg/identity.go:17-70]().

- **Main Agent**: Full access to novel management, RW operations, web search, and sub-agent invocation [internal/agentcfg/identity.go:17-36]().
- **Review/Memory Agents**: Restricted to read-only tools and memory search to perform analysis without modifying the underlying database [internal/agentcfg/identity.go:38-50]().

**Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        MA["Main Creative Assistant"]
        RA["Chapter Reviewer"]
        MeA["Memory Analyst"]
    end

    subgraph "Code Entity Space (internal/agentcfg)"
        MA_Type["MainAgent (AgentType)"]
        RA_Type["ReviewAgent (AgentType)"]
        MeA_Type["MemoryAgent (AgentType)"]
        
        MA_List["mainAgentAllowlist (map[string]bool)"]
        RA_List["reviewAgentAllowlist (map[string]bool)"]
        MeA_List["memoryAgentAllowlist (map[string]bool)"]
    end

    MA --> MA_Type
    RA --> RA_Type
    MeA --> MeA_Type
    
    MA_Type --> MA_List
    RA_Type --> RA_List
    MeA_Type --> MeA_List
    
    MA_List -.-> T1["edit / upsert_setting"]
    RA_List -.-> T2["read / search_story_memory"]
```
Sources: [internal/agentcfg/identity.go:3-85](), [internal/agent/DESIGN.md:77-88]()

## System Prompt Construction

The system prompt is constructed by concatenating two distinct layers: **System1 (Identity)** and **System2 (Novel Context)**.

### System1: The Identity Layer
Generated via `AgentIdentity(t AgentType)`, this prompt contains the core logic, behavioral guidelines, and operational protocols for the specific agent [internal/agentcfg/identity.go:91-102](). 

For the `MainAgent`, this includes:
- **Core Philosophy**: Emphasis on continuous state maintenance [internal/agentcfg/identity.go:107-111]().
- **Creation Workflow**: A strict sequence of *Intent Judgment* -> *Context Gathering* -> *Outline Creation* -> *Execution* -> *State Maintenance* [internal/agentcfg/identity.go:114-154]().
- **Output Norms**: Separation of `<thinking>` and `<content>` blocks [internal/agentcfg/identity.go:167-175]().

### System2: The Novel Profile & State
System2 provides the "ground truth" of the current novel. It is split into two components to optimize for LLM context windows and KV-caching.

#### NovelProfile vs. NovelState
| Component | Function | Implementation |
|:---|:---|:---|
| **NovelProfile** | Stable snapshots of world-building facts and user preferences. | `NovelProfile(ctx, db, novelID)` [internal/agentcfg/novel_profile.go:29-72]() |
| **NovelState** | Highly dynamic content (e.g., the `goink.md` status file). | Handled by the agent loop caller [internal/agent/DESIGN.md:17]() |

**Context Injection Flow**
```mermaid
sequenceDiagram
    participant H as App Chat Handler
    participant P as NovelProfile
    participant S1 as AgentIdentity
    participant DB as SQLite DB

    H->>S1: AgentIdentity(MainAgent)
    S1-->>H: Static System1 Prompt
    
    H->>P: NovelProfile(ctx, db, novelID)
    P->>DB: Query settings (updated_at DESC)
    P->>DB: Query preferences (is_global DESC, updated_at DESC)
    P-->>H: Formatted System2 Text
    
    Note over H: Final System Message = System1 + System2
```
Sources: [internal/agentcfg/novel_profile.go:15-29](), [internal/agent/DESIGN.md:12-27]()

## Data Split: NovelProfile Details

The `NovelProfile` function aggregates `SettingItem` and `PreferenceItem` records into a single text block.

### Settings (In-Fiction Facts)
Settings represent facts within the story world (e.g., magic systems, item descriptions).
- **Scope**: Always novel-specific (`novel_id = ?`) [internal/agentcfg/novel_profile.go:30-37]().
- **Budget**: 12,000 tokens (`SettingsTokenBudget`) [internal/setting/format.go:13]().
- **Truncation**: If the budget is exceeded, items are sorted by `updated_at DESC` so the most recently active facts are preserved, while older ones are truncated with a warning to the LLM [internal/setting/format.go:39-54]().

### Preferences (Writing Rules)
Preferences represent procedural rules for the AI (e.g., "Use a cold tone", "Avoid flowery prose").
- **Scope**: Can be **Global** (applies to all novels) or **Local** (specific to one novel) [internal/preference/types.go:10]().
- **Budget**: 8,000 tokens (`PreferencesTokenBudget`) [internal/preference/format.go:13]().
- **Formatting**: Grouped into "Global Preferences" and "Novel-Specific Preferences" [internal/preference/format.go:40-71]().

### Budget Management & Tooling
The LLM can modify these profiles using the `upsert_setting` and `upsert_preference` tools. To prevent context bloat, the tools encourage the LLM to **merge** similar entries by providing the `setting_id` or `preference_id` in the prompt [internal/mcp_tools/setting_tools.go:31-36](), [internal/mcp_tools/preference_tools.go:32-37]().

Sources: [internal/agentcfg/novel_profile.go:29-72](), [internal/setting/format.go:25-55](), [internal/preference/format.go:25-80]()

## Record Deletion & Approval
Agents can delete records using the `delete_record` tool. This tool includes a built-in safety mechanism that triggers the `ApprovalService` for sensitive operations [internal/mcp_tools/delete_tools.go:43-58]().

- **Impact Analysis**: Before deletion, the tool checks for foreign key relationships (e.g., checking if a character has existing `CharacterRelation` entries) and rejects the deletion if dependencies exist [internal/mcp_tools/delete_tools.go:135-148]().
- **User Feedback**: If the user rejects a deletion, the feedback is injected back into the agent's context as a `user` message wrapped in `<system-reminder>` tags [internal/mcp_tools/delete_tools.go:106-121]().

Sources: [internal/mcp_tools/delete_tools.go:21-122]()

---

# Page: MCP Tools Registry

# MCP Tools Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/content.go
- frontend/src/components/help/HelpDialog.tsx
- internal/agent/display.go
- internal/agent/safety.go
- internal/agentcfg/identity.go
- internal/agentcfg/novel_profile.go
- internal/llm/web_search.go
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/delete_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/preference_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/registry.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/rw_tools.go
- internal/mcp_tools/setting_tools.go
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go
- internal/mcp_tools/web_fetch_tools.go
- internal/mcp_tools/web_search_tools.go
- internal/preference/format.go
- internal/preference/types.go
- internal/setting/format.go
- internal/setting/store.go
- internal/setting/types.go
- internal/web/fetch_test.go

</details>



The Model Context Protocol (MCP) Tools Registry is the execution engine for the AI Agent's capabilities. It provides a structured interface for the Agent to interact with the novel's database, file system (Git), and external services (Web Search). The system handles automatic JSON schema generation, runtime validation, and a secure execution lifecycle with panic recovery and approval hooks.

## Registry Architecture

The `Registry` struct serves as the central manager for all tools. It does not use a global singleton; instead, it is instantiated during application startup and injected into the Agent.

### Tool Interface and Registration
Every tool must implement the `Tool` interface, which defines its metadata, schema, and execution logic [internal/mcp_tools/base.go:26-34](). Tools are grouped by `ToolCategory` (e.g., `writing_assistant`, `memory_retrieval`) for organizational purposes [internal/mcp_tools/base.go:112-117]().

### Execution Lifecycle
The `Registry.Execute` method manages the full lifecycle of a tool call:
1.  **Lookup & Authorization**: Checks if the tool exists and is in the agent's `allowed` list [internal/mcp_tools/base.go:227-234]().
2.  **Schema Validation**: Uses `go-playground/validator` to ensure the LLM-provided arguments match the struct constraints (e.g., `min`, `max`, `oneof`) [internal/mcp_tools/base.go:237-251]().
3.  **Panic Recovery**: Wraps the execution in a `defer/recover` block to prevent tool-level crashes from terminating the entire backend [internal/mcp_tools/base.go:253-261]().
4.  **Context Injection**: Provides the tool with access to the DB, Git, and Sub-Agent runners via `ToolContext` [internal/mcp_tools/base.go:50-63]().

### Data Flow: Natural Language to Code Execution

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["LLM Prompt: 'Create a new character named Alice'"]
        B["LLM Output: tool_call(create_character, {characters: [{name: 'Alice'}]})"]
    end

    subgraph "Code Entity Space (Registry)"
        C["Registry.Execute(name, rawArgs, tc)"]
        D["validator.Validate(args)"]
        E["character.Store.Create(ctx, novelID, entity)"]
        F["ToolResult{Success: true, Data: {ids: [1]}}"]
    end

    A --> B
    B -- "JSON RPC" --> C
    C --> D
    D -- "Valid Args" --> E
    E --> F
    F -- "JSON Response" --> B
```
**Sources:** [internal/mcp_tools/base.go:227-270](), [internal/mcp_tools/character_tools.go:182-208]()

## Core Tool Domains

Tools are categorized by their functional domain. Each domain is implemented in a specific `_tools.go` file.

| Domain | File | Primary Responsibility |
| :--- | :--- | :--- |
| **Character** | `character_tools.go` | CRUD for characters and their relationship graph. |
| **Location** | `location_tools.go` | Spatial hierarchy (parent/child) and connectivity network. |
| **Timeline** | `timeline_tools.go` | Tracking foreshadowing, user directives, and chapter plans. |
| **Story Arc** | `storyarc_tools.go` | Managing narrative threads and sequential arc nodes. |
| **Reader** | `reader_perspective_tools.go` | Tracking what the reader knows vs. misconceptions (suspense). |
| **RW (File)** | `rw_tools.go` | High-level file operations (read/edit) with Git diff support. |
| **Sub-Agent** | `subagent_tools.go` | Spawning specialized agents (Memory/Review). |
| **Web** | `web_search_tools.go` | Real-time search and webpage content fetching. |

**Sources:** [internal/mcp_tools/registry.go:5-20]()

## Writing & Editing (RW) Tools

The `edit` tool is the most critical component for content generation. It supports three modes: `full_replace`, `search_replace`, and `line_range_replace` [internal/mcp_tools/rw_tools.go:27-37]().

### The Edit Lifecycle
1.  **Read**: The tool reads the current file state from the Git repository [internal/mcp_tools/rw_tools.go:65-78]().
2.  **Apply**: Changes are applied in-memory [internal/mcp_tools/rw_tools.go:81]().
3.  **Approval**: If the change involves sensitive content (e.g., chapter text), it triggers the `tc.Approver.RequestApproval` flow, which blocks the agent until the user confirms the diff [internal/mcp_tools/rw_tools.go:102-137]().
4.  **Write & Index**: Upon approval, the file is written to disk via `git.WriteFile`, and the chapter's vector index is asynchronously refreshed [internal/mcp_tools/rw_tools.go:184-200]().

```mermaid
sequenceDiagram
    participant LLM
    participant EditTool
    participant Approver
    participant Git
    participant RAG

    LLM->>EditTool: Execute(edit, args)
    EditTool->>Git: ReadFile(path)
    EditTool->>EditTool: applyChange(args, current)
    EditTool->>Approver: RequestApproval(diff)
    Note over Approver: User views diff in UI
    Approver-->>EditTool: Approved
    EditTool->>Git: WriteFile(path, proposed)
    EditTool->>RAG: SubmitRefresh(chapNum, content)
    EditTool-->>LLM: Success
```
**Sources:** [internal/mcp_tools/rw_tools.go:51-200](), [app/content.go:64-70]()

## Memory and Consistency Tools

Tools like `get_timeline`, `get_story_arcs`, and `get_reader_perspective` use a **Windowing Pattern**. When a `current_chapter` is provided, the tool automatically filters for:
*   **Recent History**: The last 10 relevant entries [internal/mcp_tools/timeline_tools.go:58-62]().
*   **Anomalies**: Pending items that should have been resolved or future items resolved too early [internal/mcp_tools/timeline_tools.go:64-82]().
*   **Future Plans**: Upcoming planned events for the next few chapters [internal/mcp_tools/timeline_tools.go:72-75]().

### ID Referencing
To ensure the LLM can accurately update records, all formatted outputs include bracketed IDs (e.g., `[entry_id:123]`) [internal/mcp_tools/rules.md:95-97](). The LLM uses these IDs in subsequent tool calls (e.g., `update_timeline_entry`) to maintain referential integrity.

**Sources:** [internal/mcp_tools/timeline_tools.go:18-34](), [internal/mcp_tools/reader_perspective_tools.go:88-90]()

## Display and UI Mapping

The system maps technical tool names to human-readable strings and activity icons for the frontend `ChatPanel`.

*   **toolDisplayNames**: Maps `create_location` to "创建新地点" (Create New Location) [internal/agent/display.go:11-44]().
*   **toolActivityKinds**: Maps tools to UI icons like `browse`, `memory`, `write`, or `edit` [internal/agent/display.go:47-80]().
*   **Dynamic Labels**: The `buildDisplay` function dynamically resolves chapter titles or record types (e.g., "Delete Character" vs "Delete Location") to provide context-aware feedback in the chat UI [internal/agent/display.go:121-189]().

**Sources:** [internal/agent/display.go:11-189]()

---

# Page: Context Compression & Session Management

# 3.4 Context Compression & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/experience/golang-traps.md
- docs/issue/open-issues-pending-features.md
- frontend/src/components/chat/DeleteSessionDialog.tsx
- frontend/src/components/chat/RecentSessions.tsx
- frontend/src/components/chat/SessionHistory.tsx
- frontend/src/components/chat/useChatStore.ts
- frontend/src/components/chat/useDeleteSession.ts
- frontend/src/components/chat/useInfiniteSessions.ts
- frontend/src/components/chat/useSession.ts
- frontend/src/components/chat/useSessionMessages.ts
- frontend/src/components/chat/useSessions.ts
- frontend/src/components/chat/useSlashCommands.ts
- internal/agent/compress.go
- internal/agent/errors.go
- internal/agent/interrupt.go
- internal/agentcfg/skill_catalog.go
- internal/mcp_tools/schema_test.go
- internal/session/DESIGN.md
- internal/session/store.go
- internal/session/types.go
- internal/session/types_test.go
- internal/storage/operation_log_design.md

</details>



This section details the persistence layer for AI interactions in Goink. The system utilizes an append-only, versioned message model designed for long-running novel writing sessions. It implements a three-path query architecture and a KV-cache-friendly context compression mechanism that preserves full history while managing LLM token limits.

## 1. Data Model & Storage Strategy

Goink abandons the "delete-and-rewrite" session model in favor of an **append-only** architecture. The `session.Store` manages two primary entities: `Session` (metadata) and `Message` (the immutable log).

### Session Metadata
The `Session` struct tracks the state of a conversation, including the active context version and the last turn ID used for rollback operations [internal/session/types.go:12-26]().

| Field | Description |
| :--- | :--- |
| `ActiveVersion` | The current generation of the context. Incremented during compression [internal/session/types.go:21](). |
| `LastTurnID` | Atomic counter for conversation turns, used to group messages for rollback [internal/session/types.go:22](). |
| `Summary` | The latest structural summary generated by the compression agent [internal/session/types.go:18](). |

### Message Structure
Messages are never modified or deleted (except during full session deletion). Each message contains visibility flags and version markers [internal/session/types.go:53-70]().

*   **`ToAPI`**: Determines if the message is sent to the LLM [internal/session/types.go:63]().
*   **`ToFrontend`**: Determines if the message is rendered in the UI [internal/session/types.go:64]().
*   **`Version`**: Associates the message with a specific `ActiveVersion` of the session [internal/session/types.go:62]().

**Sources:** [internal/session/types.go:9-72](), [internal/session/DESIGN.md:49-79]()

---

## 2. The Three Query Paths

To decouple the LLM's context needs from the user's display needs, the `Store` implements three distinct retrieval paths.

### Data Flow Diagram: Message Retrieval
```mermaid
graph TD
    DB[("SQLite: messages table")]
    
    subgraph "Query Paths"
        API["GetMessagesForAPI"]
        FE["GetMessagesForFrontend"]
        Audit["Full Audit/Rollback"]
    end

    DB -->|"WHERE to_api=true AND version=active"| API
    DB -->|"WHERE to_frontend=true"| FE
    DB -->|"WHERE session_id=?"| Audit

    API --> LLM["LLM Context Builder"]
    FE --> UI["ChatPanel Component"]
    Audit --> RB["Rollback Logic"]
```
**Sources:** [internal/session/store.go:202-220](), [internal/session/DESIGN.md:87-100]()

1.  **API Path (`GetMessagesForAPI`)**: Returns messages where `to_api = true` and the `version` matches the session's current `active_version`. This allows the LLM to see a compressed view of the past while maintaining the "current" turn details [internal/session/store.go:202-211]().
2.  **Frontend Path (`GetMessagesForFrontend`)**: Returns all messages where `to_frontend = true`. This ensures the user sees the full conversation history, including "boundary events" like compression markers, even if the LLM no longer sees those specific messages [internal/session/store.go:213-220]().
3.  **Audit Path**: A full sequential retrieval of every message in the session, used for internal debugging or complex state reconstruction [internal/session/DESIGN.md:98-100]().

---

## 3. Context Compression Mechanism

Compression is triggered when the token count exceeds the model's budget. It uses a "Version Bump + Summarization" strategy to reduce context size without losing narrative progress.

### Compression Lifecycle
When `Agent.Compress` is invoked, the following steps occur:
1.  **Summarization**: A specialized prompt [internal/agent/compress.go:19-36]() instructs the LLM to generate a structured summary of completed tasks, ongoing breakpoints, user preferences, and key decisions [internal/agent/compress.go:44-64]().
2.  **Version Increment**: The `ActiveVersion` in the `sessions` table is incremented [internal/agent/compress.go:204-207]().
3.  **Context Reconstruction**:
    *   System messages (Identity, Skills, Novel State) are re-inserted with the **new version** [internal/agent/compress.go:225-245]().
    *   The generated **Summary** is inserted as a system message with the new version [internal/agent/compress.go:248-258]().
    *   A specific number of recent user/assistant turns are "retained" by updating their `version` to the new value [internal/agent/compress.go:62](), [internal/agent/compress.go:261-266]().
4.  **Boundary Event**: A message with `EventType = "compression"` is inserted. This is visible only to the frontend (`to_api = false`, `to_frontend = true`) to inform the user that compression occurred [internal/agent/compress.go:271-282]().

### Sub-Agent Compression
For sub-agents (e.g., `ReviewAgent`), compression is handled **in-memory** to avoid database bloat, only writing a boundary marker to the DB to maintain the UI timeline [internal/agent/compress.go:122-193]().

**Sources:** [internal/agent/compress.go:68-119](), [internal/agent/compress.go:196-290]()

---

## 4. KV-Cache Friendly Design

The system is optimized for "Prefix Caching" (KV-cache) in modern LLM providers (e.g., DeepSeek, Claude).

*   **Static Prefix**: System messages (Identity, Novel Profile) are always inserted at the start of a version cycle.
*   **Ordered Append**: During a single version (e.g., `active_version = 1`), messages are strictly appended. Since the prefix remains identical, the LLM provider can cache the computation of the system prompts and early history.
*   **Re-indexing**: Only when a version bump occurs is the cache invalidated, as the summary replaces the old detailed history [internal/session/DESIGN.md:155-158]().

---

## 5. Frontend Session Management

The frontend interacts with sessions through a set of specialized hooks and components.

### Implementation Mapping
```mermaid
classDiagram
    class SessionHistory {
        +useInfiniteSessions()
        +useTimeAgo()
        +onSelectSession()
    }
    class useChatStore {
        +selectedModel
        +reasoningEffort
        +deletingSession
    }
    class AppGo {
        +GetSessions(novel_id)
        +DeleteSession(session_id)
    }

    SessionHistory --> useChatStore : updates deletingSession
    SessionHistory --> AppGo : calls via useInfiniteSessions
    useChatStore --> ChatPanel : provides model/effort state
```
**Sources:** [frontend/src/components/chat/SessionHistory.tsx:16-42](), [frontend/src/components/chat/useChatStore.ts:12-32]()

*   **Infinite Scrolling**: `SessionHistory` uses `useInfiniteSessions` (powered by TanStack Query) to fetch session lists in batches of 20, supporting server-side search via the `search` parameter [frontend/src/components/chat/useInfiniteSessions.ts:10-31]().
*   **Session Deletion**: Deletion is a two-step process. A component sets the `deletingSession` in `useChatStore`, which triggers a global `DeleteSessionDialog`. The actual deletion clears the session, all messages, and the associated `operation_log` in a single transaction [internal/session/store.go:165-183](), [frontend/src/components/chat/RecentSessions.tsx:49-58]().

**Sources:** [frontend/src/components/chat/SessionHistory.tsx:37-75](), [internal/session/store.go:43-85]()

---

# Page: Approval Workflow

# Approval Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat.go
- app/content.go
- docs/todo/tool-completed-state-display.md
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/SubagentCard.tsx
- frontend/src/components/chat/ToolCallCard.css
- frontend/src/components/chat/ToolCallCard.tsx
- frontend/src/components/chat/types.ts
- frontend/src/components/help/HelpDialog.tsx
- frontend/src/components/ui/AutoGrowTextarea.tsx
- internal/agent/agent.go
- internal/agent/display.go
- internal/agent/safety.go
- internal/mcp_tools/rw_tools.go
- internal/mcp_tools/subagent_tools.go

</details>



The **Approval Workflow** is a critical safety and control mechanism within Goink that intercepts sensitive tool operations—specifically file edits and record deletions—requiring human confirmation before the changes are persisted to the filesystem or database. It bridges the asynchronous AI agent loop with the synchronous user interface.

## System Architecture

The workflow is distributed across the Go backend (agent loop and tool registry) and the React frontend (event handling and approval UI).

### Core Components

| Component | Responsibility |
| :--- | :--- |
| `internal/agent/agent.go` | The orchestrator that runs the ReAct loop and calls tools. |
| `internal/mcp_tools/rw_tools.go` | Implements the `edit` tool, which triggers the approval request. |
| `internal/approval/approval.go` | Interface defining the `Approver` and `RequestApproval` mechanism. |
| `frontend/src/components/chat/ChatPanel.tsx` | Subscribes to approval events and manages the UI state for pending decisions. |
| `frontend/src/components/chat/ToolCallCard.tsx` | Renders the diff preview, reason for change, and approval/rejection buttons. |

### Logic Flow Diagram

"Natural Language Space" to "Code Entity Space" mapping:

```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant Agent as "internal/agent.Agent"
    participant Tool as "mcp_tools.EditTool"
    participant App as "app.App (Approver)"
    participant FE as "frontend/ChatPanel"

    LLM->>Agent: tool_call: edit(path, reason, new_content)
    Agent->>Tool: Execute(ctx, args, tc)
    
    Note over Tool: Generate Diff & Payload
    Tool->>FE: EventsEmit("agent:{turn}", PhaseAwaitingApproval)
    Tool->>App: RequestApproval(ctx, toolID, payload)
    
    Note over App: Block Execution
    App-->>FE: UI displays ToolCallCard (Awaiting)
    
    FE->>App: ApproveTool(toolID, feedback)
    App-->>Tool: Return Approval{Approved: true}
    
    Tool->>Tool: git.WriteFile()
    Tool-->>Agent: ToolResult{Success: true}
    Agent->>LLM: Continue loop with result
```
**Sources:** [internal/agent/agent.go:152-185](), [internal/mcp_tools/rw_tools.go:100-137](), [frontend/src/components/chat/ChatPanel.tsx:75-130]()

---

## Backend Implementation

### The Approval Interface
The `Agent` struct holds an `approval.Approver` instance [internal/agent/agent.go:29-39](). When a tool requires approval, it calls `RequestApproval`, which is a blocking call.

### Edit Tool Integration
The `EditTool` is the primary consumer of the approval workflow. It follows these steps:
1. **Validation**: Checks path safety and file existence [internal/mcp_tools/rw_tools.go:59-79]().
2. **Preview Generation**: Applies the requested `change_type` (e.g., `search_replace`) to the current content to generate a `proposed` version [internal/mcp_tools/rw_tools.go:81-91]().
3. **Blocking Request**: If an approver is present, it emits an event to the frontend and calls `tc.Approver.RequestApproval` [internal/mcp_tools/rw_tools.go:102-113]().
4. **Decision Handling**:
   - If **Rejected**: Returns a `ToolResult` with `Success: false` and injects the user's feedback back into the LLM context so the agent can try again [internal/mcp_tools/rw_tools.go:120-135]().
   - If **Approved**: Proceeds to write the file using `git.WriteFile` [internal/mcp_tools/rw_tools.go:184-189]().

**Sources:** [internal/mcp_tools/rw_tools.go:100-190](), [internal/agent/agent.go:59-71]()

---

## Frontend Integration

The frontend handles the visual representation of the "Awaiting Approval" state and provides the user with the means to submit a decision.

### Event Handling
The `ChatPanel` listens for `AgentEvent` objects via Wails `EventsOn`. When an event with `phase: "awaiting_approval"` arrives, the segment status is updated to `awaiting_approval` [frontend/src/components/chat/types.ts:52](), [frontend/src/components/chat/ChatPanel.tsx:129-133]().

### UI Components
The `ToolCallCard` component changes its visual state based on the tool status:
- **Awaiting Approval**: Displays a `tool-amber` background and shows the `ApprovalBody` [frontend/src/components/chat/ToolCallCard.tsx:173-191]().
- **Diff Preview**: For `file_edit`, it shows the `change_type` and the AI's `reason` for the edit [frontend/src/components/chat/ToolCallCard.tsx:180-188]().
- **Feedback Input**: Provides an `AutoGrowTextarea` for the user to explain why they are rejecting or what they want changed [frontend/src/components/chat/ToolCallCard.tsx:16-18]().

### Interaction Logic
```mermaid
graph TD
    A["AgentEvent(phase='awaiting_approval')"] --> B["ToolCallCard (Amber State)"]
    B --> C{"User Action"}
    C -- "Click Approve" --> D["App.ApproveTool(toolId, feedback)"]
    C -- "Click Reject" --> E["App.RejectTool(toolId, feedback)"]
    D --> F["Backend: RequestApproval returns"]
    E --> F
```
**Sources:** [frontend/src/components/chat/ToolCallCard.tsx:21-35](), [frontend/src/components/chat/ChatPanel.tsx:45-61](), [frontend/src/components/chat/ToolCallCard.css:14-17]()

---

## Approval Modes

Goink supports two approval modes, configurable in the settings and managed via `useChatStore` [frontend/src/components/chat/ChatPanel.tsx:107-112]():

1.  **Manual Mode (`manual`)**: Every `edit` or `delete_record` operation blocks until the user interacts with the UI.
2.  **Auto Mode (`auto`)**: The backend bypasses the `RequestApproval` block. This is typically used for trusted sessions or when the user wants the AI to perform large-scale refactoring without interruption.

**Sources:** [frontend/src/components/chat/ChatPanel.tsx:163-168](), [internal/agent/agent.go:56]()

## Data Flow for File Edits

When an edit is proposed, the following data structure is passed through the workflow:

| Field | Description |
| :--- | :--- |
| `path` | The novel-relative path (e.g., `chapters/001.md`). |
| `original` | The content before the tool execution. |
| `modified` | The content after applying the AI's requested change. |
| `change_type` | `full_replace`, `search_replace`, or `line_range_replace`. |
| `reason` | The AI-generated justification for the edit. |

This payload allows the `ToolCallCard` to render a detailed preview and ensures the user knows exactly what the AI intends to do.

**Sources:** [internal/mcp_tools/rw_tools.go:27-37](), [internal/mcp_tools/rw_tools.go:103-109]()

---

# Page: LLM Integration Layer

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat_api.go
- app/chat_test.go
- app/style_test.go
- docs/feat/v1.2.0/chat-interruption-error-feedback.md
- docs/feat/v1.3.0/multi-provider-adapter.md
- frontend/src/components/settings/BuiltinProviderPane.tsx
- frontend/src/components/settings/CustomProviderPane.tsx
- frontend/src/components/settings/ModelConfigTab.tsx
- frontend/src/components/settings/TestResultWithHint.tsx
- internal/git/repo_test.go
- internal/import/epub.go
- internal/llm/config.go
- internal/llm/hooks_moonshot.go
- internal/llm/hooks_qwen.go
- internal/llm/providers.go
- internal/llm/stream.go
- internal/llm/stream_test.go
- internal/llm/test_connection.go
- internal/llm/test_connection_test.go
- internal/llm/types.go

</details>



The LLM Integration Layer is the transport and configuration foundation of Goink, responsible for abstracting multiple AI providers into a unified, OpenAI-compatible interface. It manages the lifecycle of LLM requests, from provider-specific request transformation to SSE (Server-Sent Events) stream parsing and token usage tracking.

## Architecture Overview

The system centers around the `llm.Client`, which acts as a multi-provider transport layer. Instead of a single hardcoded endpoint, the client maintains a map of `llm.Provider` configurations and selects the appropriate backend at runtime based on the requested model's provider name [internal/llm/stream.go:21-28]().

### Request & Response Flow

The following diagram illustrates how a generic agent request is transformed and routed through the transport layer:

**LLM Transport Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space (Agent)"
        A["Agent.Run()"] -- "messages[] / tools[]" --> B["llm.Client.ChatStream"]
    end

    subgraph "Code Entity Space (Transport)"
        B -- "Select Provider" --> C["llm.Provider"]
        C -- "BuildRequest Hook" --> D["Payload Normalization"]
        D -- "http.Client (No Timeout)" --> E["LLM API (OpenAI/DeepSeek/etc)"]
        E -- "SSE Stream" --> F["llm.parseSSE"]
        F -- "StreamEvent" --> G["Agent Event Queue"]
    end
    
    style E stroke-dasharray: 5 5
```
Sources: [internal/llm/stream.go:71-93](), [internal/llm/stream.go:183-187](), [internal/llm/types.go:16-27]()

## Multi-Provider Management

Goink supports both **Built-in Providers** (e.g., DeepSeek, Doubao, Qwen) and **Custom Providers** defined by the user. 

*   **Configuration Merging**: The system uses `llm.Merge` to combine hardcoded templates with encrypted user settings [internal/llm/config.go:38-72]().
*   **Provider Hooks**: To handle non-standard API behaviors (like specific headers for MiMo or request body structures for Qwen), the `Provider` struct exposes hook functions: `BuildRequest`, `BuildHeaders`, and `ParseError` [internal/llm/types.go:24-27]().
*   **Encryption**: API keys are stored in an encrypted JSON format via `UserLLMConfig` to ensure local security [internal/llm/config.go:7-11]().

For a deep dive into how providers are discovered and managed, see [Provider Configuration & Model Management](#4.1).

Sources: [internal/llm/config.go:94-149](), [internal/llm/providers.go:4-32](), [internal/llm/types.go:16-27]()

## Streaming & Protocol Handling

The transport layer standardizes all incoming streams into a unified `StreamEvent` format. This allows the agent to process content, thinking process, and tool calls regardless of the provider's native format.

### SSE Parsing Strategy
The `parseSSE` function handles the complexities of stream interruptions and partial data [internal/llm/stream.go:183](). It specifically supports:
*   **Thinking/Reasoning**: Capturing `reasoning_content` (e.g., from DeepSeek) as `EventThinking` [internal/llm/types.go:84]().
*   **Tool Call Accumulation**: Incrementally building tool arguments from chunks until a complete JSON object can be parsed [internal/llm/types.go:104-112]().
*   **Usage Tracking**: Extracting token counts from the final usage chunk to update the session's token budget [internal/llm/types.go:89]().

### Connection Reliability
To prevent long-running reasoning models from being cut off, the `http.Client` is configured with a `Timeout: 0`, relying instead on `ResponseHeaderTimeout` for initial connection health and `context.Context` for lifecycle control [internal/llm/stream.go:44-56]().

**Entity Mapping: Protocol to Code**
```mermaid
classDiagram
    class StreamEvent {
        +StreamEventType Type
        +string Data
        +ToolCallDelta Delta
        +map Usage
        +error Error
    }
    class ToolCallDelta {
        +string ToolName
        +string ToolID
        +string ArgumentsText
        +json.RawMessage ArgumentsJSON
    }
    class APIError {
        +int StatusCode
        +string Message
        +bool Retryable
        +time.Duration RetryAfter
    }
    StreamEvent --> ToolCallDelta
    StreamEvent --> APIError : Error
```
Sources: [internal/llm/types.go:96-112](), [internal/llm/types.go:41-47]()

For detailed information on SSE chunk parsing and provider-specific quirks, see [Streaming Protocol & Token Counting](#4.2).

## Connectivity & Testing

Goink implements a robust `TestConnection` utility to ensure providers are correctly configured before use. This utility performs "multi-layer fallback" detection, automatically trying common path suffixes (like `/v1/chat/completions`) if the user provides a bare domain [internal/llm/test_connection.go:32-42]().

*   **Validation**: A test is considered successful only if it returns a 200 status (or 429 Rate Limit) and a valid SSE header with at least one data chunk [internal/llm/test_connection.go:181-185]().
*   **Auto-Correction**: If a fallback URL works, the system suggests or automatically updates the configuration to the verified endpoint [internal/llm/test_connection.go:100-111]().

Sources: [internal/llm/test_connection.go:95-112](), [internal/llm/test_connection_test.go:169-200](), [app/chat_api.go:175-182]()

---

# Page: Provider Configuration & Model Management

# Provider Configuration & Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat_api.go
- app/style_test.go
- docs/frontend/theme-design.md
- docs/frontend/theme-rules.md
- frontend/scripts/theme-check.mjs
- frontend/src/components/chat/useCompressContext.ts
- frontend/src/components/settings/BuiltinProviderPane.tsx
- frontend/src/components/settings/CustomProviderPane.tsx
- frontend/src/components/settings/ModelConfigTab.tsx
- frontend/src/components/settings/ModelDiscoveryPanel.tsx
- frontend/src/components/settings/ModelEditForm.tsx
- frontend/src/components/settings/SettingsDialog.tsx
- frontend/src/components/settings/TestResultWithHint.tsx
- frontend/src/components/settings/useLLMConfig.ts
- frontend/src/components/settings/useModels.ts
- frontend/src/components/settings/useSaveLLMConfig.ts
- frontend/src/components/settings/useSettings.ts
- frontend/src/components/settings/useTestConnection.ts
- frontend/src/components/storyarc/arcColors.ts
- internal/git/repo_test.go
- internal/import/epub.go
- internal/llm/config.go
- internal/llm/discover.go
- internal/llm/hooks_moonshot.go
- internal/llm/hooks_qwen.go
- internal/llm/providers.go
- internal/llm/stream_test.go
- internal/llm/test_connection.go
- internal/llm/test_connection_test.go

</details>



The Provider Configuration system in Goink manages the lifecycle of Large Language Model (LLM) integrations, spanning from low-level API communication to high-level UI components. It supports a dual-provider model: **Built-in Providers** (pre-configured templates for popular services like DeepSeek, Qwen, and GLM) and **Custom Providers** (user-defined OpenAI-compatible endpoints).

## 1. Provider Architecture

Goink maintains a distinction between the static templates provided by the application and the dynamic configurations provided by the user.

### Data Structures
- **`Provider`**: The internal Go representation containing API details and request-building logic [internal/llm/config.go:44-69]().
- **`ModelInfo`**: Metadata for specific models, including context window size and capability flags (thinking, vision) [internal/llm/providers.go:12-20]().
- **`UserLLMConfig`**: The persistence format for user settings, which is stored as an encrypted JSON file [internal/llm/config.go:9-11]().
- **`ProviderView`**: The frontend-facing DTO that merges built-in templates with user-supplied API keys and custom models [internal/llm/config.go:80-91]().

### Configuration Merging Logic
The `Merge` function in `internal/llm/config.go` is responsible for combining static code-defined providers with user-persisted data. Built-in models are always included to ensure they update with new app versions, while user-defined custom models are appended after deduplication [internal/llm/config.go:38-72]().

### Entity Mapping Diagram
This diagram maps the high-level configuration concepts to the specific Go structs and TypeScript interfaces used in the codebase.

"Entity Mapping: Configuration Space to Code Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Provider"]
        B["Model Metadata"]
        C["User Settings"]
    end

    subgraph "Code Entity Space (Go)"
        A1["llm.Provider struct"]
        B1["llm.ModelInfo struct"]
        C1["llm.UserLLMConfig struct"]
        D1["llm.AvailableModel struct"]
    end

    subgraph "Code Entity Space (TS)"
        A2["llm.ProviderView interface"]
        B2["llm.ModelInfo interface"]
    end

    A --- A1
    B --- B1
    C --- C1
    A1 --- A2
    B1 --- B2
    D1 -.->|"Used by"| E["app.GetModels()"]
```
Sources: [internal/llm/config.go:9-25](), [internal/llm/config.go:80-91](), [app/chat_api.go:35-40]()

---

## 2. Model Discovery & Discovery Pipeline

Goink supports automatic model discovery by querying the `/models` endpoint of OpenAI-compatible providers.

### Automatic Discovery Flow
1. The frontend `ModelDiscoveryPanel` triggers a discovery request via `DiscoverModels` [frontend/src/components/settings/ModelDiscoveryPanel.tsx:60-78]().
2. The backend `app.App.DiscoverModels` calls the internal `llm.DiscoverModels` utility [app/chat_api.go:158-160]().
3. The system fetches the model list, parses the response, and returns a list of `ModelInfo` objects.
4. Users can then preview and selectively import these models into their configuration [frontend/src/components/settings/ModelDiscoveryPanel.tsx:80-98]().

### Manual Management
Users can manually add models by specifying the ID, Name, Context Window, and Output Token limits via the `ModelEditForm` [frontend/src/components/settings/ModelDiscoveryPanel.tsx:157-166]().

---

## 3. Connection Testing & URL Fallback

To ensure high reliability despite varying proxy configurations (e.g., OneAPI, NewAPI, or direct provider access), Goink implements a multi-layer fallback mechanism for connection testing.

### Fallback Logic
The `expandChatURLCandidates` function generates a list of potential endpoints from a single user input [internal/llm/test_connection.go:43-93]():
- **Original**: The exact URL provided by the user.
- **Base URL Suffixes**: Appends `/chat/completions` or `/v1/chat/completions`.
- **Domain Correction**: If a user provides a bare domain, it probes for standard API paths.
- **Path Correction**: Swaps `/v1` variants if the initial probe fails.

### Test Execution (`probeCandidate`)
The system sends a minimal "Hi" request with `max_tokens: 1` and `stream: true` [internal/llm/test_connection.go:134-141](). A connection is considered successful if:
1. The HTTP status is `200 OK` OR `429 Too Many Requests` (429 indicates the key/URL are valid but rate-limited) [internal/llm/test_connection.go:203-205]().
2. The `Content-Type` starts with `text/event-stream` (to avoid false positives from HTML error pages) [internal/llm/test_connection.go:214-218]().
3. The SSE stream contains at least one valid data chunk with a `choices` field [internal/llm/test_connection.go:220-222]().

"Data Flow: Connection Testing & Fallback"
```mermaid
sequenceDiagram
    participant UI as "ModelConfigTab (React)"
    participant App as "app.App (Go)"
    participant Test as "llm.TestConnection (Go)"
    participant Srv as "LLM API Provider"

    UI->>App: TestConnection(input)
    App->>Test: TestConnection(ctx, Builtin, input)
    Note over Test: expandChatURLCandidates()
    loop For each Candidate URL
        Test->>Srv: POST /chat/completions (stream=true, max_tokens=1)
        Srv-->>Test: 200 OK + SSE Stream
        Note over Test: probeCandidate() validates Content-Type & SSE Chunks
        alt Valid Response
            Test-->>App: Return Successful URL + Warning (if 429)
        else Error/Timeout
            Test->>Test: Try next candidate
        end
    end
    App-->>UI: TestConnectionResult {URL, Warning}
    UI->>UI: Update provider.chat_url with resolved URL
```
Sources: [internal/llm/test_connection.go:112-173](), [internal/llm/test_connection.go:186-218](), [frontend/src/components/settings/ModelConfigTab.tsx:191-210]()

---

## 4. UI Components

The management interface is split into two primary panes within the `SettingsDialog`.

### Built-in Provider Pane
`BuiltinProviderPane` handles providers defined in `internal/llm/providers.go` (e.g., DeepSeek, Doubao). It displays registration guides, platform links, and a list of hardcoded models that are automatically updated with the software [frontend/src/components/settings/BuiltinProviderPane.tsx:31-41]().

### Custom Provider Pane
`CustomProviderPane` allows users to define entirely new providers by specifying a name and a base Chat URL. It uses a circular icon generated from the provider's first initial as a fallback [frontend/src/components/settings/CustomProviderPane.tsx:132-141]().

### Model Picker UI
The `ModelPicker` (utilized within the Chat interface) consumes the output of `app.GetModels()`, which returns `AvailableModel` objects. These objects combine the provider and model IDs into a single key (e.g., `deepseek/deepseek-v4-pro`) to ensure uniqueness across different backends [internal/llm/config.go:181-206]().

### Configuration Persistence
When saving, the `LLMConfigView` is converted back to `UserLLMConfig`. Crucially, only providers with an `APIKey` are persisted to the user's configuration file to keep the storage clean [internal/llm/config.go:158-178](). The backend then triggers a hot-reload of the `llmClient` [app/chat_api.go:148-151]().

Sources:
- `frontend/src/components/settings/BuiltinProviderPane.tsx`
- `frontend/src/components/settings/CustomProviderPane.tsx`
- `frontend/src/components/settings/ModelConfigTab.tsx`
- `internal/llm/config.go`
- `internal/llm/test_connection.go`
- `app/chat_api.go`

---

# Page: Streaming Protocol & Token Counting

# Streaming Protocol & Token Counting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat_test.go
- app/style_test.go
- docs/build-setup.md
- docs/context-module-design.md
- docs/feat/v1.2.0/chat-interruption-error-feedback.md
- docs/feat/v1.3.0/multi-provider-adapter.md
- docs/go-rewrite-design.md
- docs/optional-design.md
- docs/rag-feasibility-report.md
- internal/git/repo_test.go
- internal/import/epub.go
- internal/llm/generate.go
- internal/llm/hooks_moonshot.go
- internal/llm/hooks_qwen.go
- internal/llm/lookup.go
- internal/llm/o200k_base.tiktoken
- internal/llm/providers.go
- internal/llm/stream.go
- internal/llm/stream_test.go
- internal/llm/token_counter.go
- internal/llm/types.go

</details>



The Goink streaming layer handles the communication between the agent engine and various LLM providers. It implements an OpenAI-compatible Server-Sent Events (SSE) protocol while providing deep integration for specialized model features such as reasoning/thinking content and tool calling. The system is designed to be provider-agnostic at the core, using specific hooks to adapt to the idiosyncratic behaviors of providers like Moonshot (Kimi), Qwen, and MiniMax.

## 1. Streaming Protocol Implementation

The `llm.Client` serves as the transport layer, managing a pool of providers and executing streaming requests via `ChatStream` [internal/llm/stream.go:71-78](). It uses a custom `http.Client` with `ResponseHeaderTimeout` set to 10 minutes to accommodate long "thinking" times from reasoning models while avoiding the global `http.Client.Timeout` which would prematurely sever long-running streams [internal/llm/stream.go:45-56]().

### Data Flow: API to Frontend
The following diagram illustrates how raw SSE chunks are transformed into structured `StreamEvent` objects.

**Stream Processing Architecture**
```mermaid
graph TD
    subgraph "Provider API Space"
        A["HTTP SSE Stream"]
    end

    subgraph "Code Entity Space: internal/llm"
        B["Client.ChatStream()"]
        C["Client.parseSSE()"]
        D["sseDiagnostics"]
        E["StreamEvent"]
    end

    subgraph "Event Types"
        F["EventThinking"]
        G["EventContent"]
        H["EventToolCallEnd"]
    end

    A -->|"Raw Chunks"| B
    B --> C
    C -->|"Line Parsing"| D
    C -->|"Event Dispatch"| E
    E --> F
    E --> G
    E --> H
```
Sources: [internal/llm/stream.go:71-187](), [internal/llm/types.go:83-102]()

### Chunk Parsing & Event Types
The `parseSSE` function iterates through the stream, identifying data lines and mapping them to `StreamEventType` constants [internal/llm/stream.go:201-205]().

| Event Type | Logic | Source Field |
|:---|:---|:---|
| `EventThinking` | Captures reasoning/thought process | `reasoning_content` |
| `EventContent` | Captures standard message output | `content` |
| `EventToolCallStart` | Detects new tool invocation | `tool_calls` (index + id) |
| `EventToolCallEnd` | Finalizes and validates tool JSON | `tool_calls` (arguments) |

Sources: [internal/llm/types.go:83-91](), [internal/llm/stream.go:271-334]()

## 2. Provider-Specific Hooks

Goink uses a hook-based architecture to normalize requests and responses across different providers. Each `Provider` struct can define `BuildRequest`, `BuildHeaders`, and `ParseError` functions [internal/llm/types.go:16-27]().

### Adapted Providers
*   **Moonshot (Kimi):** The `moonshotBuildRequest` hook removes fixed `temperature` parameters and adapts the `max_tokens` field to `max_completion_tokens` for K3 series models [internal/llm/hooks_moonshot.go:15-29]().
*   **Qwen:** Uses `qwenBuildRequest` to handle Alibaba DashScope's specific requirements [internal/llm/providers.go:88]().
*   **MiniMax:** Implements `minimaxBuildRequest` for specific payload transformations [internal/llm/providers.go:188]().
*   **MiMo:** Uses `mimoBuildHeaders` for custom authentication header structures [internal/llm/providers.go:222]().

Sources: [internal/llm/hooks_moonshot.go:1-38](), [internal/llm/providers.go:4-241]()

## 3. Token Counting & Context Management

Goink performs local token counting to manage context window budgets and trigger compression. It uses the `tiktoken-go` library with the `o200k_base` encoding (compatible with GPT-4o and many modern models) [internal/llm/token_counter.go:15-20]().

### Implementation Details
*   **Zero-Network Dependency:** The BPE (Byte Pair Encoding) data is embedded into the binary using `go:embed`, ensuring token counting works offline [internal/llm/token_counter.go:15-20]().
*   **Message Counting:** `CountMessageTokens` calculates tokens for the entire OpenAI message object, including `content`, `tool_calls`, and `reasoning_content` [internal/llm/token_counter.go:85-107]().
*   **System Message Merging:** Before sending to the API, `mergeSystemMessages` combines multiple system prompts (Identity + Novel Context + State) into a single block to improve compatibility with providers that only support one system message [internal/llm/stream.go:198](), [internal/llm/stream.go:276-310]().

**Token Counting Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Text["User Input / AI Response"]
    end

    subgraph "Code Entity Space: internal/llm"
        TC["token_counter.go"]
        CT["CountTokens()"]
        CMT["CountMessageTokens()"]
        EB["embedLoader"]
    end

    subgraph "Resources"
        BPE["o200k_base.tiktoken"]
    end

    Text --> CT
    CT --> CMT
    CMT --> TC
    TC --> EB
    EB --> BPE
```
Sources: [internal/llm/token_counter.go:23-55](), [internal/llm/token_counter.go:72-122]()

## 4. Error Handling & Reliability

The protocol includes sophisticated error detection to handle the "Chat Interruption" issues common in high-latency reasoning models [docs/feat/v1.2.0/chat-interruption-error-feedback.md:20-22]().

### APIError and Retry Logic
The `APIError` struct includes a `Retryable` flag and a `RetryAfter` duration parsed from HTTP headers [internal/llm/types.go:41-47]().
*   **Retryable Errors:** 429 (Rate Limit), 408 (Timeout), and 5xx (Server Error) are marked as retryable [internal/llm/stream_test.go:83-107]().
*   **Diagnostics:** The `sseDiagnostics` struct tracks stream health, recording the number of data lines, whether `[DONE]` was received, and snapshots of the HTTP response headers [internal/llm/types.go:117-134]().

Sources: [internal/llm/stream.go:155-180](), [internal/llm/types.go:142-167](), [docs/feat/v1.2.0/chat-interruption-error-feedback.md:103-114]()

---

# Page: RAG & Semantic Search

# RAG & Semantic Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/handler.go
- frontend/src/components/content/ContentPanel.css
- frontend/src/components/search/SearchPanel.tsx
- internal/mcp_tools/memory_tools.go
- internal/rag/embedder_onnx.go
- internal/rag/mmr.go
- internal/rag/mmr_test.go
- internal/rag/refresh_queue.go
- internal/rag/splitter.go
- internal/rag/splitter_test.go
- internal/rag/tokenizer.go
- internal/rag/types.go
- internal/rag/vector_store.go
- internal/search/service.go
- internal/search/service_bench_test.go
- internal/search/service_test.go
- internal/search/types.go

</details>



The RAG (Retrieval-Augmented Generation) and Semantic Search system provides Goink with the ability to perform natural language queries across large volumes of novel content. Unlike traditional keyword matching, this system understands context and meaning, enabling both the user (via the UI) and the AI Agent (via tools) to retrieve relevant plot points, character interactions, and setting details from hundreds of chapters.

The system is built on a local vector database architecture using `sqlite-vec`, ensuring all data remains private and searchable without internet connectivity.

## System Architecture Overview

The search infrastructure is divided into a high-level coordination service and a low-level vector processing pipeline.

### Unified Search Flow
The `search.Service` acts as a facade that orchestrates three distinct search strategies in parallel:
1.  **Entity Search**: SQL `LIKE` queries against structured data (Characters, Locations, Timeline, etc.).
2.  **Content Search**: In-memory substring matching against cached chapter text.
3.  **RAG Search**: Vector similarity search using embeddings generated by a local ONNX model.

### Natural Language to Code Entity Mapping

The following diagram illustrates how a user's natural language query is transformed into specific code operations across the search and RAG subsystems.

**Search Execution Pipeline**
```mermaid
graph TD
    User["User Query / Agent Tool Call"] -- "natural language string" --> Service["search.Service.SearchAll"]
    
    subgraph "Parallel Execution"
        Service -- "SQL LIKE" --> EntityStore["Entity Stores (Character/Location/etc)"]
        Service -- "Substring Match" --> MemCache["search.Service.cache (map[int64]map[int]string)"]
        Service -- "Vector Search" --> VStore["rag.VectorStore.Search"]
    end

    VStore -- "Invoke" --> ONNX["rag.OnnxEmbedder.Embed"]
    ONNX -- "Compute" --> BGE["BGE-Small-ZH-v1.5 (int8)"]
    
    BGE -- "Embedding (float32[512])" --> VStore
    VStore -- "MATCH" --> VecTable["vec0 Virtual Table (sqlite-vec)"]
    
    EntityStore --> Merger["Result Merger & Reranker"]
    MemCache --> Merger
    VecTable --> Merger
    
    Merger -- "[]search.Result" --> UI["SearchPanel UI / Agent Context"]
```
**Sources:** [internal/search/service.go:24-88](), [internal/rag/vector_store.go:119-135](), [internal/rag/embedder_onnx.go:32-41]()

---

## Vector Store & ONNX Embedder

The core of the semantic search is a local embedding pipeline. Goink bundles the `bge-small-zh-v1.5` model in `int8` quantized format to perform high-performance vectorization on the user's CPU via ONNX Runtime.

*   **Embedding Model**: A 512-dimension vector space is used to represent text chunks [internal/rag/embedder_onnx.go:97-97]().
*   **Vector Database**: Uses `sqlite-vec` to create virtual tables (e.g., `vec_novel_{id}`) that support the `MATCH` operator for cosine distance queries [internal/rag/vector_store.go:51-66]().
*   **Async Indexing**: A `RefreshQueue` manages background indexing of chapters as they are edited, preventing UI freezes during heavy write operations [internal/rag/refresh_queue.go:25-38]().
*   **MMR Reranking**: To avoid redundant results, the system applies Maximal Marginal Relevance (MMR) to balance relevance with result diversity [internal/mcp_tools/memory_tools.go:89-90]().

For implementation details on chunking strategies and ONNX initialization, see **[Vector Store & ONNX Embedder](#5.1)**.

**Sources:** [internal/rag/vector_store.go:17-23](), [internal/rag/refresh_queue.go:79-89](), [internal/rag/embedder_onnx.go:109-118]()

---

## Search Service & SearchPanel UI

The frontend provides a unified interface for exploring the novel's data, while the backend `search.Service` handles the heavy lifting of data retrieval and caching.

*   **Unified Facade**: `search.Service` implements `SearchAll`, which triggers concurrent searches across all entity types and content [internal/search/service.go:62-88]().
*   **In-Memory Caching**: To speed up content search, the service maintains a `map[int64]map[int]string` cache of chapter contents, significantly reducing disk I/O during multi-chapter scans [internal/search/service.go:38-40]().
*   **React SearchPanel**: A debounced search UI that groups results by type (Character, Chapter, RAG match, etc.) and provides instant navigation to the editor or entity views [frontend/src/components/search/SearchPanel.tsx:115-140]().
*   **Agent Integration**: The `search_story_memory` tool allows the AI Agent to access this same RAG pipeline to answer questions about the story history [internal/mcp_tools/memory_tools.go:27-39]().

For details on the UI implementation and the search result grouping logic, see **[Search Service & SearchPanel UI](#5.2)**.

**Sources:** [internal/search/service.go:26-40](), [frontend/src/components/search/SearchPanel.tsx:96-108](), [internal/mcp_tools/memory_tools.go:166-174]()

---

## Data Relationship: Code to Content

The RAG system bridges the gap between structured database entities and raw text files.

**RAG Data Mapping**
| Concept | Code Symbol | Storage/Implementation |
| :--- | :--- | :--- |
| **Vector Index** | `rag.VectorStore` | `sqlite-vec` virtual tables |
| **Text Chunker** | `rag.SplitText` | Recursive splitting by Paragraph -> Sentence |
| **Embedder** | `rag.OnnxEmbedder` | ONNX Runtime (Local CPU) |
| **Search Result** | `search.Result` | Unified struct for SQL & Vector matches |
| **Indexing Task** | `rag.RefreshTask` | Background queue for chapter updates |

**Sources:** [internal/rag/types.go:14-22](), [internal/rag/splitter.go:19-111](), [internal/search/types.go:26]()

---

## Child Pages

*   **[Vector Store & ONNX Embedder](#5.1)**: Deep dive into the `sqlite-vec` integration, the BGE embedding model, and the `RefreshQueue` lifecycle.
*   **[Search Service & SearchPanel UI](#5.2)**: Details on the unified search service, the React-based search interface, and the AI tool bindings for memory retrieval.

---

# Page: Vector Store & ONNX Embedder

# Vector Store & ONNX Embedder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/e2e-ci.yml
- app/app_config.go
- frontend/src/components/content/ContentPanel.css
- internal/config/config.go
- internal/e2e/app_lifecycle_test.go
- internal/e2e/chinese_content_test.go
- internal/e2e/e2e_test.go
- internal/e2e/edge_cases_test.go
- internal/e2e/git_operations_test.go
- internal/e2e/git_resolve_test.go
- internal/e2e/helpers_test.go
- internal/e2e/onnx_concurrent_test.go
- internal/e2e/onnx_embed_test.go
- internal/e2e/refresh_queue_test.go
- internal/e2e/vector_store_test.go
- internal/git/DESIGN.md
- internal/git/repo.go
- internal/mcp_tools/memory_tools.go
- internal/platform/runtime.go
- internal/rag/embedder_onnx.go
- internal/rag/mmr.go
- internal/rag/mmr_test.go
- internal/rag/refresh_queue.go
- internal/rag/splitter.go
- internal/rag/splitter_test.go
- internal/rag/tokenizer.go
- internal/rag/types.go
- internal/rag/vector_store.go
- scripts/download-git.sh
- scripts/download-onnx.sh

</details>



The RAG (Retrieval-Augmented Generation) system in Goink provides local semantic search capabilities using a CGo-based architecture. It combines `sqlite-vec` for vector storage, ONNX Runtime for local embedding generation, and a prioritized chunking strategy to provide the AI agent with relevant novel context.

## Architecture Overview

The system bridges the gap between natural language content (chapters, summaries) and high-dimensional vector space.

### Code Entity to Semantic Space Mapping

This diagram illustrates how Goink entities are transformed into searchable vector representations.

**Data Flow: Entity to Vector Store**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["chapter.Chapter"] -- "Content/Summary" --> B["rag.ChapterChunkParams"]
    end

    subgraph "Processing Layer"
        B -- "SplitText()" --> C["rag.Chunk"]
        C -- "EmbedBatch()" --> D["ONNX Embedder (BGE)"]
    end

    subgraph "Code Entity Space"
        D -- "SerializeFloat32()" --> E["sqlite-vec (vec0)"]
        E -- "Stored in" --> F["vec_novel_{id} table"]
    end

    subgraph "Logic Controllers"
        G["rag.RefreshQueue"] -- "Orchestrates" --> B
        H["rag.VectorStore"] -- "Manages" --> F
    end
```
**Sources:** [internal/rag/types.go:14-48](), [internal/rag/vector_store.go:30-67](), [internal/rag/refresh_queue.go:158-184]()

## Local ONNX Embedder

Goink uses the `bge-small-zh-v1.5` model, quantized to **int8** for local execution. The `internal/rag` package wraps `onnxruntime_go` to provide thread-safe embedding generation.

### Key Characteristics
- **Model**: BGE (Beijing General Embedding) small Chinese v1.5.
- **Dimensions**: 512-dimensional vectors [internal/rag/embedder_onnx.go:97-97]().
- **Max Input**: 512 tokens (BERT limit) [internal/rag/embedder_onnx.go:17-17]().
- **Quantization**: int8 to minimize CPU and memory footprint.
- **Query Instruction**: BGE requires a specific prefix for queries: `"为这个句子生成表示以用于检索相关文章："` [internal/rag/embedder_onnx.go:22-22]().

### Initialization and Lifecycle
The embedder is initialized via `InitEmbedder`, which loads the `vocab.txt` synchronously and the `.onnx` model asynchronously to avoid blocking application startup [internal/rag/embedder_onnx.go:46-66](). The `OnnxEmbedder` struct uses a `sync.Mutex` to protect the `ort.DynamicAdvancedSession` during inference [internal/rag/embedder_onnx.go:192-194]().

**Sources:** [internal/rag/embedder_onnx.go:34-41](), [internal/rag/embedder_onnx.go:100-128]()

## Vector Storage with sqlite-vec

Instead of a separate vector database, Goink uses the `sqlite-vec` extension to store embeddings directly within SQLite.

### Schema Design
Each novel has its own virtual table named `vec_novel_{novelID}` using the `vec0` module [internal/rag/vector_store.go:30-32]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `embedding` | `float[512]` | 512-d vector, `distance_metric=cosine` |
| `chunk_id` | `text` | Unique ID (e.g., `1_summary`, `1_0`) |
| `content` | `text` | The raw text chunk |
| `chunk_type` | `text` | `summary`, `chapter_brief`, or `content` |
| `chapter_number`| `integer` | Source chapter for filtering |
| `start_position`| `integer` | Rune offset in the original chapter |

**Sources:** [internal/rag/vector_store.go:51-59](), [internal/rag/types.go:14-22]()

## Chunking & Splitting Strategy

The `internal/rag/splitter.go` logic ensures that text is broken down into manageable pieces while preserving context.

### Multi-Layer Chunking
For every chapter, Goink generates three types of chunks:
1.  **Summary Chunk**: The chapter's AI-generated summary [internal/rag/splitter.go:131-140]().
2.  **Chapter Brief**: A combination of Title + Summary + First 280 runes of content [internal/rag/splitter.go:143-165]().
3.  **Content Chunks**: The full text split into segments [internal/rag/splitter.go:168-179]().

### Splitting Parameters
- **Chunk Size**: 420 tokens [internal/rag/splitter.go:10-10]().
- **Overlap**: 50 tokens (copied from the end of the previous chunk to the start of the next) [internal/rag/splitter.go:11-11]().
- **Boundary Priority**: The splitter attempts to cut at paragraph boundaries (`\n`), falling back to sentence boundaries (`。`, `！`, `？`, etc.) if a paragraph exceeds the token limit [internal/rag/splitter.go:42-93]().

**Sources:** [internal/rag/splitter.go:206-210](), [internal/rag/splitter.go:97-108]()

## Async Refresh Queue

To prevent UI lag during document edits, vector indexing is handled by the `RefreshQueue`.

**Indexing Pipeline**
```mermaid
sequenceDiagram
    participant Editor as "frontend.ContentEditor"
    participant App as "app.NovelHandler"
    participant RQ as "rag.RefreshQueue"
    participant VS as "rag.VectorStore"

    Editor->>App: SaveChapter(content)
    App->>RQ: SubmitRefresh(novelID, chNum, content)
    Note over RQ: 500ms Debounce/Merge
    RQ->>RQ: BuildChapterChunks()
    RQ->>VS: DeleteChapterChunks(chNum)
    RQ->>VS: IndexChunks(batch)
    VS-->>RQ: Commit Transaction
```

### Key Features
- **Debouncing**: Merges multiple updates to the same chapter within 500ms into a single task [internal/rag/refresh_queue.go:104-105]().
- **Rate Limiting**: Uses a channel-based consumer to process tasks sequentially [internal/rag/refresh_queue.go:114-150]().
- **Full Rebuild**: Supports `RebuildNovel` for fresh imports, processing chapters in batches of `maxBatchSize` (64) to prevent OOM [internal/rag/refresh_queue.go:187-247]().

**Sources:** [internal/rag/refresh_queue.go:25-38](), [internal/rag/refresh_queue.go:92-98]()

## Search & Reranking

Retrieval is performed using Cosine Similarity via `sqlite-vec`.

### MMR (Maximal Marginal Relevance)
To avoid redundant results (e.g., three chunks that say almost the same thing), the system implements MMR reranking. It balances **Relevance** (distance to query) with **Diversity** (distance to already selected results) [internal/rag/types.go:33-34]().

### Filtered Search
The `Search` method supports filtering by `chapter_number` or `chunk_type`, allowing the agent to specifically look for "summaries only" or "content from the last 5 chapters" [internal/rag/vector_store.go:139-163]().

**Sources:** [internal/rag/vector_store.go:119-135](), [internal/rag/vector_store.go:165-208]()

## Runtime Dependency Management

Since ONNX and Git are external binaries, Goink includes scripts and platform logic to resolve these at runtime.

- **`scripts/download-onnx.sh`**: Downloads `onnxruntime` shared libraries and the BGE model files (`model.onnx`, `vocab.txt`) during build [scripts/download-onnx.sh:11-35]().
- **`internal/platform/runtime.go`**: Locates the libraries by searching `AppDir/runtime`, `DataDir/runtime`, and finally system paths [internal/platform/runtime.go:97-130]().

**Sources:** [internal/config/config.go:81-92](), [scripts/download-onnx.sh:37-91]()

---

# Page: Search Service & SearchPanel UI

# Search Service & SearchPanel UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/handler.go
- frontend/src/components/search/SearchPanel.test.tsx
- frontend/src/components/search/SearchPanel.tsx
- internal/search/service.go
- internal/search/service_bench_test.go
- internal/search/service_test.go
- internal/search/types.go

</details>



The unified search system in Goink provides a central interface for querying the entire novel project. It aggregates results from structured entity stores (SQL `LIKE`), raw chapter content (in-memory string search), and semantic vector search (RAG). The frontend provides a debounced, grouped results panel with keyboard navigation and deep-linking to specific entities or chapter positions.

## 1. Unified Search Service

The `search.Service` acts as a facade that coordinates three distinct search strategies concurrently to provide a comprehensive result set.

### 1.1 Search Architecture & Data Flow

When a search is initiated via `SearchAll`, the service spawns three goroutines to query different data sources:
1.  **Entity Search**: Queries SQLite tables for Characters, Locations, Timelines, Story Arcs, Reader Perspectives, Preferences, and Settings using SQL `LIKE` patterns [internal/search/service.go:91-230]().
2.  **Content Search**: Performs exact substring matching against chapter text. To ensure performance, chapter contents are cached in a `map[int64]map[int]string` (novelID → chapterNum → content) [internal/search/service.go:38-40]().
3.  **RAG Search**: Utilizes the `VectorStore` to perform semantic similarity searches, returning chunks of text that are conceptually related to the query even if keywords don't match exactly [internal/search/service.go:273-305]().

### 1.2 Implementation Details

| Component | Logic | Limit |
| :--- | :--- | :--- |
| **Entities** | SQL `LIKE %query%` across multiple tables | `EntityLimit` (5) per type [internal/search/types.go:22]() |
| **Content** | `strings.Index` on cached chapter strings | `ContentLimit` (10) [internal/search/types.go:24]() |
| **RAG** | Vector similarity via `VectorStore.Search` | `RagTopK` (8) [internal/search/types.go:23]() |

**Search Data Flow Diagram**
This diagram maps the logical search request to the internal Go code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input Query"]
    end

    subgraph "Code Entity Space (internal/search)"
        Service["search.Service.SearchAll()"]
        Res["search.Result"]
        
        subgraph "Concurrent Workers"
            Ent["searchEntities()"]
            Cont["searchContent()"]
            Sem["searchRAG()"]
        end
    end

    subgraph "Data Sources"
        DB[("SQLite Stores: charStore, locStore, etc.")]
        Cache["service.cache (In-Memory Chapters)"]
        Vec["rag.VectorStore (sqlite-vec)"]
    end

    UserQuery --> Service
    Service --> Ent
    Service --> Cont
    Service --> Sem

    Ent --> DB
    Cont --> Cache
    Sem --> Vec

    Ent & Cont & Sem --> Res
    Res --> Service
```
Sources: [internal/search/service.go:63-88](), [internal/search/service.go:38-40](), [internal/search/types.go:4-18]()

## 2. SearchPanel UI Component

The `SearchPanel` is a React component located in the side panel that provides a real-time search interface with result grouping and navigation.

### 2.1 UI Logic & Debouncing
The UI employs a 300ms debounce strategy to prevent excessive backend calls during typing [frontend/src/components/search/SearchPanel.tsx:96-105](). It uses a "five-state" rendering approach:
1.  **Empty**: Shows a hint to input keywords [frontend/src/components/search/SearchPanel.tsx:208-213]().
2.  **Debouncing**: Immediately clears previous results to provide instant feedback [frontend/src/components/search/SearchPanel.tsx:111-112]().
3.  **Loading**: Displays a `Loader2` spinner during active fetching [frontend/src/components/search/SearchPanel.tsx:220-223]().
4.  **Error**: Shows a load failure message, integrated with the global `toastError` middleware [frontend/src/components/search/SearchPanel.test.tsx:93-109]().
5.  **Success**: Displays results grouped by type (Characters, Locations, etc.) based on `GROUP_ORDER` [frontend/src/components/search/SearchPanel.tsx:73-85]().

### 2.2 Navigation & Callbacks
Results are interactive and trigger specific navigation logic based on the `Result.Type`:
*   **Content/RAG/Chapter**: Triggers `onNavigateChapter`, which opens the editor and scrolls to the `match_position` [frontend/src/components/search/SearchPanel.tsx:165-175]().
*   **Entities**: Triggers `onNavigateEntity`, passing the `panel_id` and `entity_id`. For `storyarc`, it specifically distinguishes between "arc" and "node" targets [frontend/src/components/search/SearchPanel.tsx:176-183]().

**UI to Backend Mapping**
This diagram bridges the React UI components to the Wails-bound Go handlers.

```mermaid
graph LR
    subgraph "Frontend (React)"
        UI["SearchPanel.tsx"]
        Hook["useSearch.ts"]
        Store["useSearchStore.ts"]
    end

    subgraph "Wails Bridge"
        Wails["window.go.main.App.SearchAll"]
    end

    subgraph "Backend (Go)"
        App["app.App.SearchAll()"]
        Svc["search.Service.SearchAll()"]
    end

    UI --> Store
    Store --> Hook
    Hook -- "calls" --> Wails
    Wails -- "IPC" --> App
    App -- "delegates" --> Svc
```
Sources: [frontend/src/components/search/SearchPanel.tsx:93-107](), [app/handler.go:246-255](), [internal/search/service.go:63-67]()

## 3. Performance & Caching

The `search.Service` maintains an in-memory cache of chapter contents to avoid expensive disk I/O during rapid global searches.

### 3.1 Cache Management
*   **Lazy Loading**: Chapters are loaded into the cache when first requested.
*   **Structure**: The cache is partitioned by `novelID` and `chapterNum` [internal/search/service.go:39]().
*   **Benchmark Performance**: In a 3000-chapter novel (~27MB of text), a full content search across the in-memory cache takes approximately 10-20ms [internal/search/service_bench_test.go:194-238]().

### 3.2 Result Context Generation
For content and RAG matches, the service generates a context snippet around the hit using `buildContext`. It calculates a radius of `ContextRadius` (15 characters) around the match to provide the user with surrounding text [internal/search/types.go:25]().

```go
// Example of context building logic
// match_prefix: "... surrounding text before "
// match_hit: "keyword"
// match_suffix: " surrounding text after ..."
```
Sources: [internal/search/service.go:307-353](), [internal/search/types.go:11-13]()

## 4. Key Functions and Types

### 4.1 Data Structures
*   **`search.Result`**: The unified DTO containing `Type`, `ID`, `Title`, and match metadata (prefix, hit, suffix, position) [internal/search/types.go:4-18]().
*   **`TYPE_CONFIG`**: Frontend mapping of result types to Lucide icons and i18n keys [frontend/src/components/search/SearchPanel.tsx:39-71]().

### 4.2 Key Methods
*   **`search.NewService(...)`**: Initializes the service with references to all entity stores and the vector store [internal/search/service.go:43-60]().
*   **`search.SearchAll(ctx, novelID, query)`**: The entry point for performing a full-spectrum search [internal/search/service.go:63-88]().
*   **`SearchPanel.handleKeyDown(e)`**: Implements keyboard navigation (Up/Down/Enter/Esc) for search results [frontend/src/components/search/SearchPanel.tsx:145-162]().

Sources: [internal/search/service.go:43-88](), [internal/search/types.go:4-18](), [frontend/src/components/search/SearchPanel.tsx:39-162]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/feat/v1.4.0/refactor-plan/02-workspaceview.md
- frontend/README.md
- frontend/eslint.config.js
- frontend/index.html
- frontend/package-lock.json
- frontend/package.json
- frontend/public/favicon.svg
- frontend/public/icons.svg
- frontend/src/App.tsx
- frontend/src/components/Markdown.css
- frontend/src/components/Markdown.tsx
- frontend/src/components/chat/MessageBubble.tsx
- frontend/src/components/shell/WindowControls.tsx
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/index.css
- frontend/src/lib/queryErrorToast.ts
- frontend/src/lib/queryKeys.ts
- frontend/src/main.tsx
- frontend/src/views/InitView.tsx
- frontend/src/views/WorkspaceView.test.tsx
- frontend/src/views/WorkspaceView.tsx
- frontend/tsconfig.app.json

</details>



Goink's frontend is a high-performance desktop application built with **React 19**, **TypeScript**, and **Vite**, integrated with a Go backend via **Wails v2**. The architecture emphasizes predictable state management, atomic UI components using **shadcn/ui**, and a robust communication bridge with the Go runtime.

## High-Level Component Stack

The frontend follows a "Shell + Panel" pattern, where a central workspace manages routing and focus while specialized panels handle domain logic.

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **View Layer** | React 19 | Component-based UI with Concurrent Rendering. |
| **State** | Zustand | Global UI state (panels, focus, themes). |
| **Data Fetching** | TanStack Query v5 | Server state caching, auto-refetching, and CRUD mutations. |
| **Bridge** | Wails Bindings | Calling Go methods and receiving backend events. |
| **Styling** | Tailwind CSS 4 | Utility-first styling with OKLCH color space support. |
| **i18n** | i18next | Multi-language support (zh-CN, en). |

### Component Hierarchy Diagram
This diagram shows how the main application entry point delegates responsibilities to the workspace shell.

```mermaid
graph TD
    subgraph "App Layer [frontend/src/App.tsx]"
        A["App Component"] --> B{"IsInitialized?"}
        B -- "No" --> C["InitView"]
        B -- "Yes" --> D["WorkspaceView"]
    end

    subgraph "Shell Layer [frontend/src/views/WorkspaceView.tsx]"
        D --> E["ActivityBar"]
        D --> F["SidePanel"]
        D --> G["ContentPanel"]
        D --> H["StatusBar"]
        D --> I["WindowControls"]
    end

    subgraph "State Providers"
        J["QueryClientProvider"]
        K["TooltipProvider"]
        L["useThemeStore"]
    end

    A -.-> J
    A -.-> K
    D -.-> L
```
**Sources:** [frontend/src/App.tsx:15-87](), [frontend/src/views/WorkspaceView.tsx:74-143]()

## The Wails Bridge
The frontend interacts with the Go backend through generated bindings in `@/lib/wailsjs/go/app/App`.

*   **Commands:** Frontend calls backend methods (e.g., `GetNovels`, `CreateNovel`) which return Promises [frontend/src/views/WorkspaceView.test.tsx:60-73]().
*   **Initialization:** On startup, `App.tsx` calls `IsInitialized()` to determine if the user should see the setup screen (`InitView`) or the main workspace [frontend/src/App.tsx:21-35]().
*   **Platform Adaptation:** The `GetPlatform` call retrieves OS-specific paths and information to adjust the UI (e.g., hiding window controls on macOS) [frontend/src/views/InitView.tsx:97-100](), [frontend/src/components/shell/WindowControls.tsx]().

## State Management Strategy

Goink uses a dual-track state management system to separate UI-only state from persistent server data.

### 1. Global UI State (Zustand)
Zustand stores handle high-frequency UI updates and cross-component coordination without prop drilling.
*   `usePanelStore`: Tracks `activePanel`, `sidebarPanel`, and `sidebarClosed` [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:151-175]().
*   `useFocusStore`: Manages the `focusMap` for navigating to specific entities (characters, locations) from search results [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:177-185]().
*   `useThemeStore`: Manages light/dark mode and persistence [frontend/src/views/InitView.tsx:75]().

### 2. Server State (TanStack Query)
TanStack Query manages all data fetched from the Go backend. It uses a standardized `queryKeys` system to handle cache invalidation [frontend/src/lib/queryKeys.ts:1-3]().
*   **Automatic Error Handling:** A global middleware `queryErrorToast` subscribes to the query cache to show localized toast notifications whenever a background fetch fails [frontend/src/lib/queryErrorToast.ts:69-92]().

For details, see [State Management: Zustand Stores & TanStack Query](#6.2).

## Workspace Shell & Navigation

The `WorkspaceView` serves as the primary layout hub. It coordinates the `ActivityBar` (far left), `SidePanel` (collapsible list), and `ContentPanel` (main editor/viewer).

### Navigation Flow Diagram
This diagram bridges the "Natural Language" action of searching to the "Code Entity" updates in the stores.

```mermaid
sequenceDiagram
    participant U as User
    participant SP as SidePanel
    participant FS as useFocusStore
    participant PS as usePanelStore
    participant CV as CharacterListView

    U->>SP: Clicks Search Result (Character ID: 5)
    Note over SP: handleSearchNavigateEntity("characters", 5)
    SP->>FS: setFocusEntity("characters", 5)
    SP->>PS: setActivePanel("characters")
    PS-->>CV: Re-render (activePanel matches)
    FS-->>CV: focusId = 5 (via selector)
    Note over CV: useEffect: scroll to element with data-id="5"
```
**Sources:** [frontend/src/views/WorkspaceView.tsx:106-117](), [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:130-148]()

For details, see [Workspace Shell & Navigation](#6.1).

## Internationalization (i18n)
Goink uses `react-i18next` for localization. Language files are stored in `frontend/src/i18n/locales/`.
*   **Namespace structure:** Common terms (`common`), app-wide strings (`app`), and domain-specific sections (`chat`, `sidebar`, `workspace`) [frontend/src/i18n/locales/zh-CN.json:1-124]().
*   **Dynamic Fallbacks:** The system supports dynamic keys, such as mapping `queryKey` prefixes to error messages [frontend/src/lib/queryErrorToast.ts:10-55]().

## Theming
The application uses **Tailwind CSS 4** with CSS variables defined in `index.css`. It supports a sophisticated `oklch` color palette for both light and dark modes [frontend/src/index.css:27-182]().
*   **Theme Selection:** Handled during the initialization phase in `InitView` [frontend/src/views/InitView.tsx:133-173]().
*   **Markdown Styling:** Custom prose styles are applied to AI-generated content and editor previews [frontend/src/components/Markdown.css]().

## Testing Strategy
Frontend logic is tested using **Vitest** and **React Testing Library**.
*   **Mocking Wails:** The Wails bridge is mocked at the Vitest level to simulate backend responses [frontend/src/views/WorkspaceView.test.tsx:60-73]().
*   **State Reset:** Global stores (Zustand) are reset between tests to ensure isolation [frontend/src/views/WorkspaceView.test.tsx:27-35]().

---

## Child Pages
- [Workspace Shell & Navigation](#6.1) — Layout coordination and focus pipeline.
- [State Management: Zustand Stores & TanStack Query](#6.2) — Global state and data caching patterns.
- [Content Editor & Chapter Management](#6.3) — The tabbed editor and chapter workflows.
- [Chat Interface](#6.4) — Agent interaction, tool cards, and event streaming.

---

# Page: Workspace Shell & Navigation

# Workspace Shell & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/feat/v1.4.0/refactor-plan/02-workspaceview.md
- frontend/src/components/shell/ActivityBar.tsx
- frontend/src/components/shell/WindowControls.tsx
- frontend/src/components/sidebar/BookCover.tsx
- frontend/src/components/sidebar/NovelList.tsx
- frontend/src/components/sidebar/SidePanel.tsx
- frontend/src/lib/wailsjs/runtime/package.json
- frontend/src/lib/wailsjs/runtime/runtime.d.ts
- frontend/src/lib/wailsjs/runtime/runtime.js
- frontend/src/stores/useFocusStore.ts
- frontend/src/views/WorkspaceView.test.tsx
- frontend/src/views/WorkspaceView.tsx

</details>



The **Workspace Shell** serves as the primary user interface framework for Goink, providing a structured layout that facilitates novel management, content editing, and AI-assisted workflows. It is architected around a central routing hub, `WorkspaceView`, which coordinates the interaction between persistent navigation elements and dynamic content panels.

## Shell Architecture & Layout

The shell follows a classic IDE-style layout, partitioned into distinct functional areas. This layout is managed through a combination of global state stores and platform-specific adaptations.

### Layout Components

1.  **ActivityBar**: A narrow vertical strip on the far left containing icons for top-level navigation (Bookshelf, Chapters, Characters, etc.) [frontend/src/components/shell/ActivityBar.tsx:53-84]().
2.  **SidePanel**: A resizable panel adjacent to the ActivityBar that displays list-based views or search results corresponding to the active activity [frontend/src/components/sidebar/SidePanel.tsx:111-187]().
3.  **ContentPanel**: The central workspace area that hosts the tabbed editor, diff views, and specialized entity dashboards [frontend/src/views/WorkspaceView.tsx:556-563]().
4.  **ChatPanel**: A collapsible right-hand panel dedicated to the AI agent interface [frontend/src/views/WorkspaceView.tsx:563]().
5.  **StatusBar**: A thin horizontal bar at the bottom for application status and background task indicators [frontend/src/views/WorkspaceView.tsx:563]().
6.  **WindowControls**: A platform-adaptive component for window management (minimize, maximize, close) [frontend/src/components/shell/WindowControls.tsx:22-105]().

### Visual Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Shell["Application Shell"]
        Nav["Navigation Hub"]
        Platform["Platform Adaptation"]
    end

    subgraph "Code Entity Space"
        WV["WorkspaceView"]
        AB["ActivityBar"]
        SP["SidePanel"]
        CP["ContentPanel"]
        WC["WindowControls"]
        UPS["usePanelStore"]
        UWS["useWindowState"]
    end

    Shell --> WV
    WV --> AB
    WV --> SP
    WV --> CP
    Nav --> UPS
    Platform --> WC
    Platform --> UWS

    WV -- "mounts" --> AB
    WV -- "mounts" --> SP
    WV -- "mounts" --> CP
    WV -- "mounts" --> WC
```
**Sources:** [frontend/src/views/WorkspaceView.tsx:11-36](), [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:1-17]()

---

## Panel Switching & Routing Logic

Goink uses a custom routing mechanism rather than a traditional URL-based router. The state is governed by `usePanelStore`, which tracks the `activePanel` and `sidebarPanel` [frontend/src/stores/usePanelStore.ts]().

### Panel Routing Pipeline

The `activePanel` determines which view is rendered in the main workspace. A subset of panels is designated as "Content Panels" via the `CONTENT_PANEL_IDS` set [frontend/src/views/WorkspaceView.tsx:67]().

*   **Content Panels**: (e.g., `chapters`, `skills`) These are rendered within the `ContentPanel` component, which manages its own internal tab state [frontend/src/views/WorkspaceView.tsx:556-563]().
*   **Stand-alone Views**: (e.g., `novels`, `profile`) These are rendered directly as top-level views within the `WorkspaceView` routing logic [frontend/src/views/WorkspaceView.tsx:516-549]().

```mermaid
sequenceDiagram
    participant User
    participant AB as ActivityBar
    participant UPS as usePanelStore
    participant WV as WorkspaceView
    participant CP as ContentPanel

    User->>AB: Click "Chapters"
    AB->>UPS: setActivePanel("chapters")
    UPS-->>WV: State Change
    WV->>WV: Check CONTENT_PANEL_IDS.has("chapters")
    WV->>CP: Render ContentPanel
    Note over CP: Internal Tab Management
```
**Sources:** [frontend/src/views/WorkspaceView.tsx:103-111](), [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:64-82]()

---

## Focus & Navigation Pipeline

To support cross-panel navigation (e.g., clicking a search result to jump to a specific character's location in a list), Goink implements a "Focus" system managed by `useFocusStore` [frontend/src/stores/useFocusStore.ts:10-35]().

### The Nonce Mechanism
Because a user might click the same entity multiple times, a simple `id` check is insufficient for triggering effects. The `FocusEntry` object includes a `nonce` (timestamp) to ensure that every navigation event is unique and detectable by `useEffect` hooks [frontend/src/stores/useFocusStore.ts:4-8]().

| Function | Purpose | Implementation |
| :--- | :--- | :--- |
| `focusEntity` | Sets a specific entity as the focus target for a panel. | Updates `focusMap` with `{id, nonce, type}` [frontend/src/stores/useFocusStore.ts:23-28]() |
| `clearFocus` | Removes the focus state for a panel. | Deletes key from `focusMap` [frontend/src/stores/useFocusStore.ts:29-35]() |
| `handleSearchNavigateEntity` | Orchestrates panel switching and focus setting. | Calls `focusEntity` + `setActivePanel` [frontend/src/views/WorkspaceView.tsx:325-344]() |

**Sources:** [frontend/src/stores/useFocusStore.ts:1-35](), [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:129-149]()

---

## Window Adaptation

Goink adapts its header and window controls based on the host operating system. This is handled by the `WindowControls` component and the `useWindowState` hook.

### Platform Logic
*   **macOS (Darwin)**: The application hides custom window controls, allowing the native macOS "traffic lights" to occupy the title bar area [frontend/src/components/shell/WindowControls.tsx:29]().
*   **Windows/Linux**: The application renders custom Minimize, Maximize/Restore, and Close buttons that call Wails runtime functions [frontend/src/components/shell/WindowControls.tsx:33-102]().

### Wails Runtime Integration
The window controls interact directly with the Wails frontend runtime:
*   `WindowMinimise()`: Minimizes the application window [frontend/src/lib/wailsjs/runtime/runtime.js:156-158]().
*   `WindowToggleMaximise()`: Toggles between maximized and restored states [frontend/src/lib/wailsjs/runtime/runtime.js:144-146]().
*   `Quit()`: Terminates the application [frontend/src/lib/wailsjs/runtime/runtime.js:188-190]().

**Sources:** [frontend/src/components/shell/WindowControls.tsx:1-105](), [frontend/src/lib/wailsjs/runtime/runtime.js:140-190]()

---

# Page: State Management: Zustand Stores & TanStack Query

# State Management: Zustand Stores & TanStack Query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/feat/v1.4.0/refactor-plan/00-conventions.md
- docs/feat/v1.4.0/refactor-plan/03-novel-template.md
- docs/feat/v1.4.0/refactor-plan/04-entities-batch.md
- docs/feat/v1.4.0/refactor-plan/04a-query-error-toast.md
- docs/feat/v1.4.0/refactor-plan/04b-search-preference-setting-reader.md
- docs/feat/v1.4.0/refactor-plan/07-localstorage-persist.md
- docs/feat/v1.4.0/refactor-plan/README.md
- docs/feat/v1.4.0/update-semantics-refactor.md
- frontend/src/components/character/useCharacterRelations.ts
- frontend/src/components/character/useCharacters.ts
- frontend/src/components/novel-setting/NovelSettingView.tsx
- frontend/src/components/novel/useNovelStore.ts
- frontend/src/components/preference/PreferenceView.tsx
- frontend/src/components/skill/SkillMarketplace.tsx
- frontend/src/components/skill/useInstallRemoteSkill.ts
- frontend/src/components/skill/useRemoteSkillContent.ts
- frontend/src/components/skill/useRemoteSkills.ts
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/lib/queryClient.ts
- frontend/src/lib/queryErrorToast.ts
- frontend/src/lib/queryKeys.ts

</details>



This page details the global and domain-specific state management architecture in Goink. The system follows a "Dual-Library" approach: **TanStack Query** handles all server-state (asynchronous data fetching, caching, and mutations), while **Zustand** manages client-state (UI transitions, focus tracking, and cross-component coordination).

## Purpose and Scope

Goink's frontend architecture was refactored in v1.4.0 to move away from a monolith `WorkspaceView` towards a domain-driven design [docs/feat/v1.4.0/refactor-plan/README.md:8-8](). The state management layer serves to:
1.  **Eliminate Prop Drilling**: Using Zustand for UI states like active panels and focused entities.
2.  **Centralize Server State**: Using TanStack Query to cache novel data (characters, locations, etc.) across different views (e.g., List View vs. Graph View) [docs/feat/v1.4.0/refactor-plan/04-entities-batch.md:35-37]().
3.  **Standardize CRUD**: Implementing a "Four-Piece Template" (Query, Store, Mutation, Dialogs) for every entity domain [docs/feat/v1.4.0/refactor-plan/04-entities-batch.md:20-31]().

---

## State Architecture Overview

The following diagram illustrates the relationship between the UI, the state management libraries, and the Wails backend.

### Data Flow & State Ownership
```mermaid
graph TD
    subgraph "Frontend (React)"
        UI["React Components"]
        
        subgraph "Client State (Zustand)"
            PS["usePanelStore (Navigation)"]
            FS["useFocusStore (Search/Jump)"]
            GS["useGitStore (History)"]
            TS["useThemeStore (UI)"]
        end
        
        subgraph "Server State (TanStack Query)"
            QC["Query Cache"]
            Hooks["useQuery / useMutation"]
        end
    end

    subgraph "Backend (Go/Wails)"
        Handlers["App Layer Handlers"]
        DB[("SQLite DB")]
    end

    UI --> PS
    UI --> FS
    UI --> Hooks
    Hooks <--> QC
    Hooks -- "Wails Bindings" --> Handlers
    Handlers <--> DB
```
**Sources:** [docs/feat/v1.4.0/refactor-plan/README.md:6-15](), [docs/feat/v1.4.0/refactor-plan/00-conventions.md:90-106]()

---

## Zustand Stores: Client-Side UI State

Zustand stores are categorized into **Application-Level Stores** (in `src/stores/`) and **Domain-Level Stores** (in `src/components/{domain}/`).

### Key Stores
| Store Name | File Path | Responsibility |
| :--- | :--- | :--- |
| `usePanelStore` | `src/stores/usePanelStore.ts` | Tracks the active activity bar icon and side panel visibility. |
| `useFocusStore` | `src/stores/useFocusStore.ts` | Manages entity highlighting and jumping (e.g., from search to character list). |
| `useGitStore` | `src/stores/useGitStore.ts` | Manages commit history navigation and diff views. |
| `useNovelStore` | `src/components/novel/useNovelStore.ts` | Tracks the currently active `novelId` across the workspace. |
| `useThemeStore` | `src/hooks/useTheme.ts` | Manages Light/Dark mode and system preferences. |

### Focus Mechanism (`useFocusStore`)
To avoid issues where a view remounts and triggers a stale focus event, the `useFocusStore` utilizes a `nonce` (number used once) [docs/feat/v1.4.0/refactor-plan/04b-search-preference-setting-reader.md:160-165]().
*   **Trigger**: Search results call `focusEntity(type, id)`.
*   **Consumption**: Views use `useFocusWithNonce(type)` and a `useEffect` to scroll the target element into view only when the `nonce` changes [frontend/src/components/preference/PreferenceView.tsx:47-63]().

---

## TanStack Query: Server-State Management

Goink uses TanStack Query to manage all data retrieved via Wails bindings.

### Query Key Convention
All keys are centralized in `src/lib/queryKeys.ts` to prevent cache fragmentation [docs/feat/v1.4.0/refactor-plan/00-conventions.md:7-13]().
*   **Lists**: `[domain + "s", novelId]` (e.g., `["characters", 1]`) [frontend/src/lib/queryKeys.ts:24-24]().
*   **Details**: `[domain, id]` (e.g., `["character", 101]`) [frontend/src/lib/queryKeys.ts:25-25]().
*   **Relations**: `[domain + "-relations", novelId]` [frontend/src/lib/queryKeys.ts:26-26]().

### Global Error Handling (`queryErrorToast`)
Instead of `try/catch` in every `useQuery` hook, Goink uses a global middleware that subscribes to the `QueryCache` [frontend/src/lib/queryErrorToast.ts:69-70]().
*   **Behavior**: When a query enters an `error` state, the middleware maps the `queryKey` prefix to an i18n key and displays a toast [frontend/src/lib/queryErrorToast.ts:82-89]().
*   **Silent Unmount**: If a component is unmounted (observers === 0), errors do not trigger toasts to avoid confusing the user [frontend/src/lib/queryErrorToast.ts:79-81]().

**Sources:** [frontend/src/lib/queryKeys.ts:1-184](), [frontend/src/lib/queryErrorToast.ts:10-55]()

---

## The Four-Piece CRUD Template

Every entity domain (Character, Location, StoryArc, etc.) follows a standard implementation pattern to ensure consistency.

### Implementation Pattern
1.  **`useXxxList` Query**: Fetches the list of entities. Uses `staleTime` to prevent excessive refetching.
2.  **`useXxxStore`**: Small Zustand store for cross-component UI state (e.g., `activeId` for highlighting, `isDeleting` for confirmation dialogs) [docs/feat/v1.4.0/refactor-plan/04-entities-batch.md:27-27]().
3.  **`useMutation` (Create/Update/Delete)**:
    *   Uses `mutateAsync` for operations.
    *   **Invalidation**: On `onSuccess`, it calls `queryClient.invalidateQueries` for the relevant `queryKey` [docs/feat/v1.4.0/refactor-plan/04-entities-batch.md:28-28]().
    *   **PUT Semantics**: Update mutations send the full entity object back to the backend [docs/feat/v1.4.0/update-semantics-refactor.md:97-104]().
4.  **`<XxxDialogs>`**: A standalone component containing Create/Edit/Delete dialogs, consuming the domain store to reduce main view complexity [docs/feat/v1.4.0/refactor-plan/04-entities-batch.md:29-29]().

### Example: Preference Domain Entity Flow
```mermaid
sequenceDiagram
    participant UI as PreferenceView
    participant Store as usePreferenceStore
    participant Mut as useDeletePreference
    participant QC as QueryCache
    participant Backend as Wails (DeletePreference)

    UI->>Store: setDeleteTarget(id)
    UI->>UI: Show ConfirmDialog
    UI->>Mut: mutateAsync(id)
    Mut->>Backend: Call Wails Binding
    Backend-->>Mut: Success
    Mut->>QC: invalidateQueries(["preferences", novelId])
    QC->>UI: Trigger Refetch & Re-render
```
**Sources:** [frontend/src/components/preference/PreferenceView.tsx:67-75](), [docs/feat/v1.4.0/refactor-plan/04-entities-batch.md:20-31]()

---

## Invalidation Patterns

Goink uses aggressive invalidation to ensure data consistency across the workspace:

*   **Novel Switching**: When `useNovelStore` changes the `novelId`, all novel-specific queries (keyed by `novelId`) automatically refetch or clear based on their `gcTime`.
*   **AI Tool Calls**: When the AI Agent modifies an entity via a tool (e.g., `update_character`), the backend emits a Wails event. The frontend `useApp` or specific hooks listen for these events to invalidate the cache [docs/feat/v1.4.0/refactor-plan/README.md:72]().
*   **Search Consistency**: The `SearchAll` query has a `staleTime` of 0 and a short `gcTime` to ensure users always see fresh results when typing [frontend/src/lib/queryKeys.ts:169-169]().

**Sources:** [frontend/src/lib/queryKeys.ts:166-172](), [docs/feat/v1.4.0/refactor-plan/04b-search-preference-setting-reader.md:7-14]()

---

# Page: Content Editor & Chapter Management

# Content Editor & Chapter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chapter.go
- frontend/src/components/chapter/ChapterList.test.tsx
- frontend/src/components/chapter/ChapterList.tsx
- frontend/src/components/chapter/useChapters.ts
- frontend/src/components/chapter/useCreateChapter.ts
- frontend/src/components/chapter/useUpdateChapterTitle.ts
- frontend/src/components/content/ContentEditor.tsx
- frontend/src/components/content/ContentPanel.test.tsx
- frontend/src/components/content/ContentPanel.tsx
- frontend/src/components/content/OutlineViewer.tsx
- frontend/src/components/content/useFileContent.ts
- frontend/src/components/content/useSaveContent.ts
- frontend/src/components/git/GitCommitView.tsx
- frontend/src/components/git/GitHistoryList.test.tsx
- frontend/src/components/git/GitHistoryList.tsx
- frontend/src/components/git/useGitStore.ts
- frontend/src/components/graphColors.ts
- frontend/src/components/novel/NovelDialogs.tsx
- frontend/src/components/shell/StatusBar.tsx
- frontend/src/hooks/useEditorTabs.ts
- frontend/src/stores/useEditorStore.ts
- frontend/src/stores/useThemeStore.ts
- internal/chapter/store.go

</details>



The Content Editor and Chapter Management system provides the primary interface for writing, organizing, and versioning novel content. It utilizes a tabbed interface powered by Monaco Editor, integrated with a Git-backed versioning system and a structured SQLite chapter database.

## ContentPanel Tab System

`ContentPanel` is the central container for all content-related views. It manages multiple open files (chapters, outlines, skills) using a tabbed architecture defined in `useEditorTabs`.

### Tab Management & Data Flow
The system distinguishes between several view modes based on the file path and user selection:
- **File Content**: Standard text editing for `.md` files (chapters/skills) [frontend/src/components/content/ContentPanel.tsx:128-137]().
- **Outline View**: A specialized read-only view for chapter outlines [frontend/src/components/content/ContentPanel.tsx:23]().
- **Diff View**: A Monaco `DiffEditor` used for approving AI suggestions or browsing Git history [frontend/src/components/content/ContentPanel.tsx:9]().
- **Skill Preview/Edit**: Specialized forms for managing writing methodology skills [frontend/src/components/content/ContentPanel.tsx:24-27]().

### Auto-Save Mechanism
`ContentPanel` implements a debounced auto-save strategy to prevent data loss while minimizing disk I/O.
1. **Dirty State**: When the editor content changes, `setIsDirty(true)` is called [frontend/src/components/content/ContentPanel.tsx:140-147]().
2. **Debounce**: A timer (typically 1000ms) is started via `saveTimerRef` [frontend/src/components/content/ContentPanel.tsx:98]().
3. **Persistence**: The `useSaveContent` mutation is invoked, which calls the backend to write the file to the Git worktree [frontend/src/components/content/ContentPanel.tsx:82]().

### System Mapping: Tab Lifecycle
```mermaid
graph TD
    subgraph "Frontend Space"
        A["ContentPanel.tsx"] -- "calls" --> B["useEditorTabs.ts"]
        B -- "manages" --> C["EditorTab Object"]
        A -- "triggers" --> D["ContentEditor.tsx"]
        A -- "triggers" --> E["DiffEditor (Monaco)"]
    end

    subgraph "Backend Space"
        F["app/chapter.go: GetChapters"] -- "returns" --> G["chapter.Chapter Model"]
        H["internal/git/fs.go: WriteFile"] -- "persists" --> I["Git Worktree (.md)"]
    end

    C -- "references path" --> G
    D -- "autosave" --> H
```
**Sources:** [frontend/src/components/content/ContentPanel.tsx:81-94](), [app/chapter.go:19-25](), [frontend/src/components/content/ContentEditor.tsx:1-48]()

## Chapter Management

`ChapterList` manages the structural organization of the novel. It interacts with the `chapter.Store` in the backend to handle metadata while the actual text resides in Git-managed Markdown files.

### Implementation Details
- **Virtualization/Blocking**: For large novels, chapters are grouped into blocks of 100 to maintain UI performance [frontend/src/components/chapter/ChapterList.tsx:23-94]().
- **Creation Logic**: When `CreateChapter` is called, the backend increments the `chapter_number`, creates a database entry, and initializes an empty `.md` file in the `chapters/` directory [app/chapter.go:38-61]().
- **Reactive Updates**: The list listens for `file:changed` Wails events to refresh word counts and titles dynamically [frontend/src/components/chapter/ChapterList.tsx:53-69]().

### Chapter Data Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `NovelID` | `int64` | Foreign key to the novel [internal/chapter/store.go:42]() |
| `ChapterNumber` | `int` | Sequential order (1-indexed) [app/chapter.go:46]() |
| `Title` | `string` | User-defined chapter title [app/chapter.go:47]() |
| `FilePath` | `string` | Relative path in git repo (e.g., `chapters/001.md`) [app/chapter.go:58]() |

**Sources:** [frontend/src/components/chapter/ChapterList.tsx:39-41](), [app/chapter.go:38-61](), [internal/chapter/store.go:33-60]()

## Version Control & Diff UI

Goink uses Git for every novel, providing granular history and a robust approval workflow for AI-generated content.

### Git History (GitHistoryList)
`GitHistoryList` provides an infinite-scrolling log of commits [frontend/src/components/git/GitHistoryList.tsx:50-56](). 
- **Infinite Scroll**: Uses `react-intersection-observer` to fetch pages of 50 commits [frontend/src/components/git/GitHistoryList.tsx:45-53]().
- **File Diffing**: Selecting a commit fetches the file list via `GetCommitFileList`, and selecting a file fetches the specific diff via `GetFileDiff` [frontend/src/components/git/GitHistoryList.tsx:58-63]().

### Diff Approval (DiffView)
When an AI agent proposes an edit via the `ApproveTool` service, a `DiffView` is opened in the `ContentPanel`.
- **Side-by-Side Comparison**: Uses Monaco's `DiffEditor` to show `original` vs `modified` text [frontend/src/components/git/GitCommitView.tsx:64-71]().
- **Approval Flow**: The user can `handleDiffApprove` (which commits the changes to Git) or `handleDiffReject` (which discards the proposal) [frontend/src/components/content/ContentPanel.tsx:67-68]().

### Entity Relationship: Versioning
```mermaid
graph LR
    subgraph "UI Components"
        GL["GitHistoryList"]
        GV["GitCommitView"]
        DV["DiffEditor"]
    end

    subgraph "Data Stores"
        GS["useGitStore"]
        QC["TanStack Query Cache"]
    end

    subgraph "Backend Handlers"
        BC["GetCommitLog"]
        BD["GetFileDiff"]
    end

    GL -- "fetch" --> BC
    GL -- "select commit" --> GS
    GS -- "triggers" --> BD
    BD -- "populates" --> GS
    GS -- "renders" --> GV
    GV -- "embeds" --> DV
```
**Sources:** [frontend/src/components/git/GitHistoryList.tsx:77-82](), [frontend/src/components/git/GitCommitView.tsx:33-38](), [frontend/src/components/git/useGitStore.ts]()

## Statistics & Status Bar

The `StatusBar` component provides real-time writing metrics by analyzing the `activeContent` stored in `useEditorStore` [frontend/src/components/shell/StatusBar.tsx:75-76]().

### Metric Calculation
The `computeStats` function performs a linear scan of the text to calculate:
- **Word Count**: Sum of Chinese characters and English word regex matches [frontend/src/components/shell/StatusBar.tsx:63]().
- **Character Counts**: Differentiates between total characters and characters excluding whitespace [frontend/src/components/shell/StatusBar.tsx:67-68]().
- **Structure**: Paragraph counts based on newline detection [frontend/src/components/shell/StatusBar.tsx:57]().

**Sources:** [frontend/src/components/shell/StatusBar.tsx:17-71]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat.go
- app/slash_command.go
- docs/compatibility/old-webview2-oklch-fallback.md
- docs/frontend/chat-plan.md
- docs/todo/tool-completed-state-display.md
- frontend/postcss.config.js
- frontend/src/components/chat/ChatInput.tsx
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/CompressionBlock.css
- frontend/src/components/chat/DeleteSessionDialog.tsx
- frontend/src/components/chat/RecentSessions.tsx
- frontend/src/components/chat/SessionHistory.tsx
- frontend/src/components/chat/SlashMenu.tsx
- frontend/src/components/chat/SubagentCard.css
- frontend/src/components/chat/SubagentCard.tsx
- frontend/src/components/chat/ThinkingBlock.css
- frontend/src/components/chat/ThinkingBlock.tsx
- frontend/src/components/chat/ToolCallCard.css
- frontend/src/components/chat/ToolCallCard.tsx
- frontend/src/components/chat/WebFetchCard.css
- frontend/src/components/chat/WebFetchCard.tsx
- frontend/src/components/chat/WebSearchCard.css
- frontend/src/components/chat/WebSearchCard.tsx
- frontend/src/components/chat/types.ts
- frontend/src/components/chat/useCancelChat.ts
- frontend/src/components/chat/useChatStore.ts
- frontend/src/components/chat/useDeleteSession.ts
- frontend/src/components/chat/useSetApprovalMode.ts
- frontend/src/components/chat/useSetLastSession.ts
- frontend/src/components/chat/useSetReasoningEffort.ts
- frontend/src/components/chat/useSetSelectedModel.ts
- frontend/src/components/ui/AutoGrowTextarea.tsx
- internal/agent/agent.go
- internal/mcp_tools/subagent_tools.go
- internal/session/store.go

</details>



The Chat Interface is the primary interaction point between the user and the AI agent system. It provides a real-time, streaming conversation experience that supports complex agent behaviors, including tool execution, sub-agent orchestration, and context management.

## Architecture Overview

The chat system follows a streaming event-driven architecture. The frontend `ChatPanel` initiates requests via the Wails-bound `App.Chat` method, which orchestrates the backend `Agent` loop. The backend emits fine-grained events that are queued and reordered on the frontend to ensure a consistent UI despite network jitter.

### Data Flow: Natural Language to Execution

The following diagram bridges the user's natural language input to the underlying code entities that process it.

**Chat Execution Pipeline**
```mermaid
graph TD
    User["User Input (Natural Language)"] --> ChatInput["ChatInput.tsx"]
    ChatInput --> AppChat["app.App.Chat()"]
    AppChat --> SessionStore["session.Store.NextTurn()"]
    AppChat --> AgentRun["agent.Agent.Run()"]
    
    subgraph "Agent Loop (agent.go)"
        AgentRun --> LLMCall["llm.Client.Stream()"]
        LLMCall --> EventEmit["wails.EventsEmit('agent:turnID', AgentEvent)"]
        LLMCall --> ToolExecution["mcp_tools.Registry.Execute()"]
    end
    
    EventEmit --> FrontendQueue["ChatPanel.tsx (EventQueue)"]
    FrontendQueue --> TurnRendering["TurnSegment Rendering"]
    TurnRendering --> UI["Chat UI (Thinking/Tool/Text)"]
```
**Sources:** [frontend/src/components/chat/ChatPanel.tsx:75-82](), [internal/agent/agent.go:152-185](), [app/chat.go:41-58]()

## ChatPanel & Event Management

`ChatPanel` is the root component for the chat interface. It manages session state, handles incoming events, and maintains the scroll position [frontend/src/components/chat/ChatPanel.tsx:75-128]().

### Event Queue and Reordering
Because Wails events can occasionally arrive out of sequence due to the asynchronous nature of the bridge, the `ChatPanel` implements an `EventQueue` [frontend/src/components/chat/ChatPanel.tsx:64-68](). 
- **Sequence Tracking**: Each `AgentEvent` carries a `seq` (sequence number) [frontend/src/components/chat/types.ts:19]().
- **Buffering**: Events are buffered in a `Map` until the `nextSeq` is received or a timeout (`EVENT_REORDER_TIMEOUT = 120ms`) occurs [frontend/src/components/chat/ChatPanel.tsx:62-66]().
- **Retries**: When the backend triggers a retry (e.g., due to a malformed tool call), it emits an `EventRetrying` with a `clear_from_seq`. The frontend uses `filterSegmentsBySeq` to prune partial segments and prevent UI flickering [frontend/src/components/chat/types.ts:107-112]().

## Rendering Logic

Conversations are structured into **Turns**, and each Turn is composed of multiple **Segments**.

### Turn and Segment Model
A `Turn` represents one exchange (User message + AI response). The AI response is broken into `TurnSegment` objects based on the event type [frontend/src/components/chat/types.ts:42-82]().

| Segment Type | UI Component | Description |
| :--- | :--- | :--- |
| `text` | `MessageBubble` | Standard Markdown response content. |
| `tool` | `ToolCallCard` | Displays tool execution status, parameters, and results. |
| `subagent` | `SubagentCard` | A nested container for recursive agent calls (Memory/Review). |
| `compression` | `CompressionBlock` | Indicates a context window summarization event. |

**Sources:** [frontend/src/components/chat/types.ts:42-82](), [frontend/src/components/chat/ChatPanel.tsx:24-30]()

### Specialized UI Components

#### ThinkingBlock
Displays the model's internal reasoning process (the `<thinking>` tag content). It supports streaming updates and can be collapsed by the user [frontend/src/components/chat/ThinkingBlock.tsx]().

#### ToolCallCard
Handles the lifecycle of a tool execution: `executing`, `awaiting_approval`, `completed`, and `failed` [frontend/src/components/chat/ToolCallCard.tsx:24]().
- **Approval Workflow**: For sensitive operations (like `file_edit`), the card renders an `ApprovalBody` with Accept/Reject buttons and a feedback textarea [frontend/src/components/chat/ToolCallCard.tsx:98-191]().
- **Rich Results**: Tools like `web_search` or `delete_record` provide structured results rendered within the card [frontend/src/components/chat/ToolCallCard.tsx:195-255]().

#### SubagentCard
Renders the execution of specialized sub-agents (e.g., `MemoryAgent`, `ReviewAgent`). It is essentially a recursive chat interface within a card, containing its own set of segments and thinking blocks [frontend/src/components/chat/SubagentCard.tsx:35-41]().

#### WebSearch & WebFetch Cards
Specialized tool cards for internet access. `WebFetchCard` includes a markdown preview of the fetched page content and a safety check via `ConfirmDialog` before opening external URLs [frontend/src/components/chat/WebFetchCard.tsx:14-85]().

## ChatInput and Slash Commands

The `ChatInput` component provides a multi-line textarea with auto-grow capabilities and a command system [frontend/src/components/chat/ChatInput.tsx:37-46]().

### Command Resolution
Slash commands allow users to inject specific context or trigger skills.
- **Trigger**: Typing `/` opens the `SlashMenu` [frontend/src/components/chat/ChatInput.tsx:101-120]().
- **Matching**: Uses a scoring algorithm (exact match > prefix > includes > fuzzy) to filter commands [frontend/src/components/chat/ChatInput.tsx:7-24]().
- **Injection**: On the backend, `app.resolveSlashCommand` determines if a command is a built-in quick command or a skill-based instruction, which is then injected into the message stream as a hidden `user` message [app/chat.go:86-97]().

**Sources:** [frontend/src/components/chat/ChatInput.tsx:168-180](), [app/chat.go:88-97]()

## Session Management

Sessions are persisted in SQLite and managed via the `session.Store`.

### Session History
The interface provides two ways to access past sessions:
1. **RecentSessions**: A quick-access list shown in the empty state [frontend/src/components/chat/RecentSessions.tsx]().
2. **SessionHistory**: A full-screen searchable panel implementing infinite scroll using `useInfiniteSessions` and `react-intersection-observer` [frontend/src/components/chat/SessionHistory.tsx:16-50]().

### Lifecycle Hooks
- **Initialization**: `ChatPanel` uses `restoredRef` to ensure that model settings and the last active session are recovered exactly once during component mount [frontend/src/components/chat/ChatPanel.tsx:140-185]().
- **Deletion**: Handled via `DeleteSessionDialog`. Deleting a session triggers a cascading delete of all associated messages and operation logs in a single transaction [internal/session/store.go:165-183]().

**Sources:** [internal/session/store.go:28-85](), [frontend/src/components/chat/useSessions.ts](), [frontend/src/components/chat/SessionHistory.tsx:128-172]()

---

# Page: Novel & World-Building Management

# Novel & World-Building Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/novel.go
- app/timeline_view.go
- docs/rules/frontend-crud-patterns.md
- frontend/src/components/character/CharacterListView.tsx
- frontend/src/components/location/LocationListView.tsx
- frontend/src/components/reader/ReaderView.tsx
- frontend/src/components/storyarc/ArcListView.tsx
- frontend/src/components/timeline/TimelineView.tsx
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go

</details>



This section provides a technical overview of Goink's structured memory system for novel entities. The system is designed to provide the AI Agent with a high-level, queryable representation of the story world, separate from the raw prose. It manages characters, locations, plot arcs, timelines, and reader knowledge to ensure narrative consistency across large-scale works.

## Entity Management Overview

The management system bridges the gap between the React frontend and the SQLite backend using a standardized CRUD pattern. Most entities follow a specific lifecycle: they are stored in the database via GORM, exposed to the AI via **Model Context Protocol (MCP)** tools, and rendered in the frontend using specialized graph or list views.

### Relationship Between Code Entities and System Concepts

The following diagram maps the logical world-building domains to their corresponding Go backend stores and MCP tool implementations.

```mermaid
graph TD
    subgraph "Natural Language Space (AI Context)"
        A["World Context"]
        B["Character Profiles"]
        C["Plot Trajectory"]
    end

    subgraph "Code Entity Space (Backend)"
        direction LR
        S1["character.Store"]
        S2["location.Store"]
        S3["storyarc.Store"]
        S4["timeline.Store"]
        S5["reader.Store"]
    end

    subgraph "Tool Layer (MCP)"
        T1["character_tools.go"]
        T2["location_tools.go"]
        T3["storyarc_tools.go"]
        T4["timeline_tools.go"]
    end

    A --> T2 & T4
    B --> T1
    C --> T3
    
    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
    
    style S1 stroke-dasharray: 5 5
    style S2 stroke-dasharray: 5 5
    style S3 stroke-dasharray: 5 5
    style S4 stroke-dasharray: 5 5
```
Sources: [internal/mcp_tools/base.go:23-63](), [internal/mcp_tools/character_tools.go:1-50](), [internal/mcp_tools/location_tools.go:1-60]()

---

## 7.1 Characters & Locations
Characters and locations are the primary entities of the world-building system. 

*   **Characters**: Managed via `character.Character` models. The system supports directed relationship graphs and tracks attributes like personality and abilities [frontend/src/lib/wailsjs/go/models.ts:145-162]().
*   **Locations**: Managed via `location.Location` models. These support a hierarchical spatial graph (containment tree) and undirected adjacency edges to represent travel paths [internal/mcp_tools/location_tools.go:206-213]().

For implementation details on graph visualizations and append-only relationship tracking, see **[Characters & Locations](#7.1)**.

Sources: [frontend/src/components/character/CharacterListView.tsx:45-77](), [frontend/src/components/location/LocationListView.tsx:52-81]()

---

## 7.2 Story Arcs, Timeline & Reader Perspective
This domain handles the temporal and structural elements of the novel.

*   **Story Arcs**: Uses `storyarc.StoryArc` and `storyarc.ArcNode` to anchor plot points to specific target chapters [frontend/src/lib/wailsjs/go/models.ts:113-130]().
*   **Timeline**: Tracks `timeline.TimelineEntry` items, categorized as either `foreshadowing` or `user_directive` [internal/mcp_tools/timeline_tools.go:115-124](). It utilizes a "sliding window" rendering pattern in the UI to manage large chapter counts [frontend/src/components/timeline/TimelineView.tsx:155-194]().
*   **Reader Perspective**: Tracks what the reader knows versus the actual "truth" using `reader.ReaderPerspective` models, helping the AI manage suspense and misconceptions [frontend/src/components/reader/ReaderView.tsx:71-110]().

For details on the three-slot chapter plan and perspective tracking, see **[Story Arcs, Timeline & Reader Perspective](#7.2)**.

Sources: [internal/mcp_tools/timeline_tools.go:18-34](), [frontend/src/components/storyarc/ArcListView.tsx:101-138]()

---

## 7.3 Preferences, Novel Settings & Novel Lifecycle
This domain manages the metadata and configuration for the entire novel project.

*   **Novel Settings**: Project-specific configurations, including genre and description [app/novel.go:47-51]().
*   **Lifecycle**: Handled by the `app.App` layer, which manages the creation of the underlying Git repository for each novel [app/novel.go:54-78](), and performs cascading deletions when a novel is removed [app/novel.go:109-177]().
*   **Export**: A dedicated pipeline for converting the novel into distribution formats like EPUB or Markdown [app/novel.go:204-210]().

For details on token budget monitoring and the export pipeline, see **[Preferences, Novel Settings & Novel Lifecycle](#7.3)**.

Sources: [app/novel.go:1-26](), [frontend/src/lib/wailsjs/go/app/App.d.ts:95-97]()

---

## Data Interaction Flow

The following diagram illustrates how the system processes a request to update a world-building entity (e.g., a Character) from the UI through to the DB and Git.

```mermaid
sequenceDiagram
    participant UI as "CharacterListView.tsx"
    participant Wails as "Wails Bridge (Go)"
    participant Store as "character.Store"
    participant Git as "git.Service"
    participant DB as "SQLite (GORM)"

    UI->>Wails: UpdateCharacter(id, input)
    Wails->>Store: Update(ctx, id, data)
    Store->>DB: Transaction Start
    DB->>DB: Update character record
    Store->>Git: Stage changes (goink.md)
    Git->>Git: Commit "update character: [Name]"
    Store->>DB: Transaction Commit
    Wails-->>UI: Success Response
    UI->>UI: Invalidate "character" query
```
Sources: [frontend/src/components/character/CharacterListView.tsx:121-138](), [app/novel.go:123-160](), [internal/mcp_tools/base.go:50-63]()

---

# Page: Characters & Locations

# Characters & Locations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/character_view.go
- app/location_view.go
- docs/feat/v1.2.0/chapter-field-rename.md
- frontend/src/components/character/CharacterGraph.tsx
- frontend/src/components/character/CharacterList.test.tsx
- frontend/src/components/character/CharacterList.tsx
- frontend/src/components/character/CharacterListView.test.tsx
- frontend/src/components/character/useCreateCharacter.ts
- frontend/src/components/character/useUpdateCharacter.ts
- frontend/src/components/location/LocationGraph.tsx
- frontend/src/components/location/LocationList.test.tsx
- frontend/src/components/location/LocationList.tsx
- frontend/src/components/location/useCreateLocation.ts
- frontend/src/components/location/useUpdateLocation.ts
- frontend/src/components/storyarc/StoryArcGraph.tsx
- internal/character/store.go
- internal/character/types.go
- internal/location/DESIGN.md
- internal/location/store.go
- internal/location/types.go
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go

</details>



This section details the implementation of the world-building entity system in Goink, specifically focusing on Characters and Locations. These entities are stored in a structured format to provide the AI agent with a coherent "world memory" while offering users visual tools (graphs and trees) to manage narrative complexity.

## System Overview

The system bridges natural language descriptions with structured graph data. Characters are modeled via directed relationship graphs, while Locations utilize a dual-graph approach: a hierarchical containment tree and an undirected spatial connectivity graph.

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how user/AI input flows through the system into the structured storage layer.

**Diagram: Entity Creation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input / AI Agent Narrative"]
    end

    subgraph "MCP Tool Layer"
        CC["CreateCharacterTool [internal/mcp_tools/character_tools.go:168]"]
        CL["CreateLocationTool [internal/mcp_tools/location_tools.go:219]"]
    end

    subgraph "Backend Store Layer"
        CS["character.Store [internal/character/store.go]"]
        LS["location.Store [internal/location/store.go]"]
        DB[("SQLite (GORM)")]
    end

    Input -->|Invoke| CC
    Input -->|Invoke| CL
    CC -->|Transaction| CS
    CL -->|Transaction| LS
    CS -->|Save| DB
    LS -->|Save| DB
```
**Sources:** [internal/mcp_tools/character_tools.go:168-204](), [internal/mcp_tools/location_tools.go:219-250](), [app/location_view.go:44-61]()

---

## Character Management

Characters are defined by their identity attributes (personality, abilities) and their evolving relationships with others.

### Character Model & Relationships
Characters are stored in the `characters` table. Relationships are stored in `character_relations`, which are directed edges (`SourceCharacterID` -> `TargetCharacterID`) [internal/character/types.go]().

*   **Directed Relationships**: Relationships have a specific direction and a `RelationDescribe` field (e.g., "A hates B") [internal/mcp_tools/character_tools.go:140]().
*   **Append-only History**: While the current implementation focuses on the latest state, the architecture supports versioning through the `operation_log` to track how character traits change over chapters.

### Character Visualization
The `CharacterGraph` component [frontend/src/components/character/CharacterGraph.tsx]() uses AntV G6 to render a force-directed graph. 
*   **Nodes**: Represent `character.Character` entities.
*   **Edges**: Represent `character.CharacterRelation` entities.
*   **Focus System**: Clicking a node triggers `focusEntity`, which synchronizes the view across the `CharacterList` and the detail panel [frontend/src/components/character/CharacterList.tsx:73]().

**Sources:** [internal/character/types.go](), [internal/mcp_tools/character_tools.go:79-118](), [frontend/src/components/character/CharacterList.tsx:17-25]()

---

## Location Management

Locations handle spatial hierarchy (e.g., a "Throne Room" inside a "Castle") and adjacency (e.g., "Castle" is next to "Dark Forest").

### Dual-Graph Architecture
The location system implements two distinct structures:
1.  **Containment Tree**: Managed via `ParentLocationID`. A `nil` parent indicates a root node [app/location_view.go:65-72]().
2.  **Spatial Graph**: Managed via `location_relations`, representing undirected connectivity between locations [internal/location/types.go]().

### Hierarchical CRUD Logic
*   **Create**: Supports nesting by providing a `parent_location_id` [internal/mcp_tools/location_tools.go:212]().
*   **Delete**: Implements a "soft" hierarchical cleanup. When a location is deleted, its children are not deleted but instead "reparented" to `nil` (becoming root nodes), and all associated spatial relations are purged [app/location_view.go:96-113]().

### Location Visualization
The system provides two views for locations:
*   **LocationList**: A recursive tree view that reflects the containment hierarchy [frontend/src/components/location/LocationList.tsx:75-121]().
*   **LocationGraph**: A spatial map showing how locations are connected, facilitating "macro-spatial awareness" for the AI [internal/mcp_tools/location_tools.go:34]().

**Sources:** [internal/location/types.go](), [app/location_view.go:96-113](), [internal/mcp_tools/location_tools.go:48-56](), [frontend/src/components/location/LocationList.tsx:18-35]()

---

## Backend Store & MCP Tools

The backend provides a standardized interface for both the React frontend and the AI Agent (via MCP Tools).

### Key Functions and Methods

| Function | File | Purpose |
| :--- | :--- | :--- |
| `GetLocations` | `app/location_view.go` | Returns full location list ordered by name for tree rendering [app/location_view.go:15-24](). |
| `ListByNovel` | `internal/character/store.go` | Paged retrieval of characters with search support [internal/character/store.go](). |
| `Execute` (GetLocations) | `internal/mcp_tools/location_tools.go` | Supports `list`, `detail`, and `network` modes for AI context [internal/mcp_tools/location_tools.go:42-56](). |
| `formatRelationEdges` | `internal/mcp_tools/character_tools.go` | Converts DB relations into a natural language adjacency list for the LLM [internal/mcp_tools/character_tools.go:120-150](). |

### Entity Relationship Diagram (Code Entities)

This diagram maps the Go structs and their relationships within the `internal/storage` and domain packages.

**Diagram: Backend Entity Schema**
```mermaid
erDiagram
    "novel.Novel" ||--o{ "character.Character" : contains
    "novel.Novel" ||--o{ "location.Location" : contains
    
    "character.Character" ||--o{ "character.CharacterRelation" : "source"
    "character.Character" ||--o{ "character.CharacterRelation" : "target"
    
    "location.Location" ||--o{ "location.Location" : "parent_id (Tree)"
    "location.Location" ||--o{ "location.LocationRelation" : "location_a"
    "location.Location" ||--o{ "location.LocationRelation" : "location_b"

    "character.Character" {
        int64 ID
        string Name
        string Description
        json Personality
    }
    
    "location.Location" {
        int64 ID
        string Name
        int64 ParentLocationID
        string LocationType
    }
```
**Sources:** [internal/character/types.go](), [internal/location/types.go](), [app/location_view.go:34-41](), [internal/mcp_tools/character_tools.go:155-160]()

---

## Visualization & UI Integration

The frontend utilizes **Zustand** for state management and **TanStack Query** for data synchronization.

1.  **Shared Cache**: `useCharacters` and `useLocations` hooks ensure that the Sidebar List and the Graph View stay synchronized. When a character is created via a tool, `invalidateQueries` triggers a refetch for all dependent components [frontend/src/components/character/CharacterList.tsx:17]().
2.  **Focus Store**: The `useFocusStore` provides a `focusEntity(type, id)` method. When called, the corresponding view (e.g., `CharacterListView`) scrolls the entity into view and applies a highlight effect [frontend/src/components/character/CharacterList.tsx:25]().
3.  **Graph Interaction**: `StoryArcGraph` [frontend/src/components/storyarc/StoryArcGraph.tsx]() and `CharacterGraph` implement viewport centering and node selection logic to handle large datasets by centering on relevant chapters or entities [frontend/src/components/storyarc/StoryArcGraph.tsx:43-56]().

**Sources:** [frontend/src/components/character/CharacterList.tsx:15-25](), [frontend/src/components/location/LocationList.tsx:39-50](), [frontend/src/components/storyarc/StoryArcGraph.tsx:58-89]()

---

# Page: Story Arcs, Timeline & Reader Perspective

# Story Arcs, Timeline & Reader Perspective

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/reader.go
- app/storyarc_view.go
- app/storyarc_view_test.go
- app/timeline_view.go
- docs/feat/v1.4.0/refactor-plan/05-misc-modules.md
- docs/rules/frontend-crud-patterns.md
- frontend/src/components/character/CharacterListView.tsx
- frontend/src/components/location/LocationListView.tsx
- frontend/src/components/novel-setting/NovelSettingList.tsx
- frontend/src/components/preference/PreferenceList.tsx
- frontend/src/components/reader/ReaderList.tsx
- frontend/src/components/reader/ReaderView.tsx
- frontend/src/components/storyarc/ArcList.tsx
- frontend/src/components/storyarc/ArcListView.tsx
- frontend/src/components/storyarc/useArcNodes.ts
- frontend/src/components/storyarc/useCreateArcNode.ts
- frontend/src/components/storyarc/useCreateStoryArc.ts
- frontend/src/components/storyarc/useDeleteArcNode.ts
- frontend/src/components/storyarc/useDeleteStoryArc.ts
- frontend/src/components/storyarc/useUpdateArcNode.ts
- frontend/src/components/storyarc/useUpdateStoryArc.ts
- frontend/src/components/timeline/TimelineList.tsx
- frontend/src/components/timeline/TimelineView.tsx
- frontend/src/components/timeline/useTimelineEntries.ts
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go
- internal/reader/store.go
- internal/storyarc/DESIGN.md
- internal/storyarc/store.go
- internal/storyarc/types.go
- internal/timeline/store.go
- python-master/backend/context/context_builder.py

</details>



This page details the implementation of Goink's structured memory systems for narrative planning and tracking. These systems allow both the user and the AI agent to maintain consistency across long-form narratives by anchoring narrative elements to specific chapter milestones.

## Narrative Memory Architecture

Goink separates narrative tracking into three distinct domains, each managed by dedicated backend stores and frontend views:

1.  **Story Arcs**: High-level narrative threads (Main, Sub, Character, Background) composed of discrete nodes anchored to target chapters.
2.  **Timeline**: A chronological log of "Foreshadowing" and "User Directives," including a three-slot tactical plan (Next, Near, Far).
3.  **Reader Perspective**: A state-tracking mechanism for managing what the reader knows, what they suspect, and what they are currently misled about.

### Data Flow & Component Mapping

The following diagram bridges the Natural Language concepts to the specific Code Entities used in the implementation.

**Narrative Memory System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Narrative Thread"]
        B["Foreshadowing/Hook"]
        C["Reader Suspense"]
        D["Chapter Plan"]
    end

    subgraph "Code Entity Space (Go & TS)"
        A --> E["storyarc.StoryArc"]
        A --> F["storyarc.ArcNode"]
        B --> G["timeline.TimelineEntry"]
        C --> H["reader.ReaderPerspective"]
        D --> I["timeline.ChapterPlan"]
    end

    subgraph "MCP Tools (internal/mcp_tools)"
        E & F -.-> J["GetStoryArcsTool"]
        G & I -.-> K["GetTimelineTool"]
        H -.-> L["GetReaderPerspectiveTool"]
    end

    subgraph "Frontend Components"
        E & F --> M["ArcListView.tsx"]
        G & I --> N["TimelineView.tsx"]
        H --> O["ReaderView.tsx"]
    end
```
**Sources:** [internal/mcp_tools/storyarc_tools.go:27-34](), [internal/mcp_tools/timeline_tools.go:27-34](), [internal/mcp_tools/reader_perspective_tools.go:21-28](), [frontend/src/components/storyarc/ArcListView.tsx:101-118]()

---

## Story Arcs & Arc Nodes

Story arcs are implemented as containers for `ArcNode` entities. An arc has a type (`main`, `sub`, `character`, `background`) and a status (`active`, `paused`, `completed`, `abandoned`) [frontend/src/components/storyarc/ArcListView.tsx:42-49]().

### Anchoring Logic
Nodes within an arc are anchored using `target_chapter`. This allows the system to calculate the "Narrative Window" for the AI. When the AI agent calls `get_story_arcs` with a `current_chapter` [internal/mcp_tools/storyarc_tools.go:19](), the backend performs windowed slicing:
*   **History**: Nodes where `target_chapter < current_chapter` (limit 10) [internal/mcp_tools/storyarc_tools.go:73]().
*   **Anomalies**: Pending nodes where `target_chapter < current_chapter` (missed milestones) [internal/mcp_tools/storyarc_tools.go:77]().
*   **Future**: Upcoming nodes where `target_chapter >= current_chapter` [internal/mcp_tools/storyarc_tools.go:81]().

**Story Arc Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as Agent (MainAgent)
    participant MCP as GetStoryArcsTool
    participant Store as storyarc.Store
    participant DB as SQLite (GORM)

    LLM->>MCP: Execute(current_chapter=15)
    MCP->>Store: ListNonArchived(novelID)
    Store->>DB: SELECT * FROM story_arcs WHERE status IN ('active', 'paused')
    MCP->>Store: ListNodesBeforeByArc(activeIDs, 15)
    MCP->>Store: ListPendingNodesBeforeByArc(activeIDs, 15)
    MCP->>Store: ListNodesAfterByArc(activeIDs, 15)
    Store->>DB: Queries filtered by target_chapter
    DB-->>MCP: Results
    MCP-->>LLM: Formatted Markdown (History/Anomalies/Future)
```
**Sources:** [internal/mcp_tools/storyarc_tools.go:40-115](), [internal/storyarc/store.go:1-50]()

---

## Timeline & Chapter Planning

The Timeline system manages `TimelineEntry` objects, which represent atomic narrative events like foreshadowing or specific user requirements [internal/mcp_tools/timeline_tools.go:115-123]().

### Three-Slot Tactical Plan
Unlike the long-term Story Arc nodes, the Chapter Plan provides immediate tactical guidance across three scopes [frontend/src/components/timeline/TimelineView.tsx:48-52]():
*   **Next**: Detailed plan for the immediate next chapter.
*   **Near**: High-level goals for the next 3-5 chapters.
*   **Far**: Vague milestones for the current volume or arc.

The `GetTimelineTool` injects these plans directly into the agent's context during the `executeContext` phase [internal/mcp_tools/timeline_tools.go:57-89]().

**Sources:** [internal/mcp_tools/timeline_tools.go:27-55](), [frontend/src/components/timeline/TimelineView.tsx:158-164]()

---

## Reader Perspective Tracking

The Reader Perspective system tracks the "perceived truth" vs. "actual truth." It uses three categories defined in `internal/reader/store.go`:
*   **Known**: Facts the reader has confirmed.
*   **Suspense**: Questions the reader is actively asking.
*   **Misconception**: False beliefs planted by the author (requires a `related_truth` field) [internal/mcp_tools/reader_perspective_tools.go:109-121]().

### Sliding Window Rendering
On the frontend, all three views (`ArcListView`, `TimelineView`, `ReaderView`) utilize a **Sliding Window Rendering Pattern**. This handles large novels by only rendering entities within a chapter range relative to a `windowCenter` [frontend/src/components/timeline/TimelineView.tsx:155-156]().

*   **Window Logic**: `windowFrom = windowCenter - WINDOW` to `windowTo = windowCenter + WINDOW` [frontend/src/components/storyarc/ArcListView.tsx:32]().
*   **Focus Sync**: When a user clicks a search result, the `useFocusWithNonce` hook triggers a `windowCenter` shift to align the view with the target chapter [frontend/src/components/timeline/TimelineView.tsx:141-153]().

**Sources:** [frontend/src/components/reader/ReaderView.tsx:151-164](), [frontend/src/components/storyarc/ArcListView.tsx:171-190](), [internal/mcp_tools/reader_perspective_tools.go:41-68]()

---

## Implementation Summary Table

| Feature | Backend Entity | MCP Tool | Frontend Component |
| :--- | :--- | :--- | :--- |
| **Story Arcs** | `storyarc.StoryArc` | `get_story_arcs` | `ArcListView.tsx` |
| **Arc Nodes** | `storyarc.ArcNode` | `create_arc_node` | `StoryArcGraph.tsx` |
| **Foreshadowing** | `timeline.TimelineEntry` | `get_timeline` | `TimelineView.tsx` |
| **Tactical Plan** | `timeline.ChapterPlan` | `get_timeline` | `TimelineView.tsx` |
| **Suspense/Lies** | `reader.ReaderPerspective`| `get_reader_perspective` | `ReaderView.tsx` |

**Sources:** [internal/mcp_tools/storyarc_tools.go:25-34](), [internal/mcp_tools/timeline_tools.go:25-34](), [internal/mcp_tools/reader_perspective_tools.go:19-28](), [frontend/src/components/storyarc/ArcListView.tsx:69-83]()

---

# Page: Preferences, Novel Settings & Novel Lifecycle

# Preferences, Novel Settings & Novel Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/import_novel.go
- app/preference.go
- docs/feat/v1.4.0/refactor-plan/04-entities-batch.md
- frontend/src/components/export/ExportDialog.tsx
- frontend/src/components/novel-setting/NovelSettingView.tsx
- frontend/src/components/novel-setting/useCreateNovelSetting.ts
- frontend/src/components/novel-setting/useUpdateNovelSetting.ts
- frontend/src/components/novel/BookshelfView.tsx
- frontend/src/components/novel/NovelDeleteDialog.tsx
- frontend/src/components/novel/NovelEditDialog.tsx
- frontend/src/components/preference/PreferenceView.tsx
- frontend/src/components/preference/useCreatePreference.ts
- frontend/src/components/preference/useUpdatePreference.ts
- frontend/src/components/reader/useCreateReaderPerspective.ts
- frontend/src/components/reader/useUpdateReaderPerspective.ts
- frontend/src/components/timeline/useCreateTimelineEntry.ts
- frontend/src/components/timeline/useSaveChapterPlan.ts
- frontend/src/components/timeline/useUpdateTimelineEntry.ts
- frontend/src/hooks/useImportNovel.ts
- internal/import/import.go
- internal/import/import_test.go
- internal/import/llm.go
- internal/import/llm_test.go
- internal/import/txt.go
- internal/import/txt_test.go
- internal/preference/store.go
- internal/preference/store_test.go

</details>



This page details the implementation of novel management, configuration systems (Preferences and Settings), and the lifecycle stages of a novel from creation and import to export and deletion.

## 1. Preferences and Novel Settings

Goink distinguishes between **Preferences** (writing style, tone, and behavioral constraints) and **Novel Settings** (world-building rules, magic systems, or plot constraints). Both systems utilize a token budget monitoring mechanism to ensure the LLM context remains within manageable limits.

### 1.1 Global vs. Per-Novel Preferences
Preferences are divided into two scopes:
1.  **Global Preferences**: Applied to all novels (e.g., "Always use simplified Chinese").
2.  **Novel Preferences**: Specific to the current work (e.g., "Maintain a noir detective tone").

The `PreferenceView` component manages these using TanStack Query for caching and mutations for updates [frontend/src/components/preference/PreferenceView.tsx:35-44]().

### 1.2 Token Budget Monitoring
Both Preferences and Novel Settings track their impact on the LLM's context window. The backend calculates the `token_count` and determines if the current configuration is `over_budget` [frontend/src/components/preference/PreferenceView.tsx:40-41](). If the budget is exceeded, a warning is displayed in the UI [frontend/src/components/novel-setting/NovelSettingView.tsx:187-191]().

### 1.3 Data Flow: Preference & Setting Updates
Updates follow a "Full Return" (PUT-like) semantics where the entire input object is sent to the backend [frontend/src/components/preference/useUpdatePreference.ts:10-12]().

**System Mapping: Preference/Setting Entities**

```mermaid
graph TD
    subgraph "Frontend (React + TanStack Query)"
        PV["PreferenceView.tsx"] -- "calls" --> UP["useUpdatePreference"]
        NSV["NovelSettingView.tsx"] -- "calls" --> UNS["useUpdateNovelSetting"]
        UP -- "invalidates" --> PK["preferenceKeys.list"]
        UNS -- "invalidates" --> NSK["novelSettingKeys.list"]
    end

    subgraph "Backend (Wails Bindings)"
        APB["app/preference.go"] -- "UpdatePreference()" --> PS["internal/preference/Store"]
        ASB["app/novel_setting.go"] -- "UpdateNovelSetting()" --> SS["internal/setting/Store"]
    end

    UP -- "Wails Bridge" --> APB
    UNS -- "Wails Bridge" --> ASB
```
*Sources: [frontend/src/components/preference/PreferenceView.tsx:112-122](), [frontend/src/components/preference/useUpdatePreference.ts:6-28](), [frontend/src/components/novel-setting/useUpdateNovelSetting.ts:6-29]()*

---

## 2. Novel Lifecycle Management

The `BookshelfView` serves as the primary interface for managing the novel lifecycle, including creation, cover management, and deletion [frontend/src/components/novel/BookshelfView.tsx:24-28]().

### 2.1 Novel Creation and Editing
Novel metadata (Title, Genre, Description) is handled via the `NovelEditDialog` [frontend/src/components/novel/NovelEditDialog.tsx:17-22](). Genres can be selected from presets or custom-defined [frontend/src/components/novel/NovelEditDialog.tsx:30-39]().

### 2.2 Import Pipeline (Regex & LLM)
Goink supports importing existing works from `.txt` or `.md` files through a multi-stage pipeline:
1.  **Regex Parsing**: The system uses `chapterPatterns` (e.g., `strict_line_start`, `loose_inline`, `english`) to identify chapter boundaries [internal/import/txt.go:15-66]().
2.  **Statistical Selection**: It counts matches for each pattern and selects the most reliable one (preferring line-start patterns over inline ones) [internal/import/txt.go:132-166]().
3.  **LLM Fallback**: If regex parsing fails or produces unreasonable chapter counts, the system sets `NeedsLLM: true` [internal/import/txt.go:199-207](). The user is then prompted to use an LLM to analyze the file structure [frontend/src/hooks/useImportNovel.ts:149-158]().

**Import Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant H as useImportNovel.ts
    participant B as internal/import/txt.go
    participant L as internal/import/llm.go

    U->>H: Select File
    H->>B: parseTxt(filePath)
    B-->>H: Result (NeedsLLM=true)
    H->>U: Show "AI Analysis" Prompt
    U->>H: Confirm AI Import
    H->>L: ImportWithLLM(provider, model)
    L-->>H: ImportResult
    H->>H: onImported()
```
*Sources: [internal/import/txt.go:77-213](), [frontend/src/hooks/useImportNovel.ts:116-211]()*

### 2.3 Cascading Deletion
When a novel is deleted, the system performs a cascading cleanup. This involves:
- Removing the SQLite database records for the novel and all associated entities (Chapters, Characters, Locations, etc.).
- Deleting the Git repository associated with the novel.
- Removing local assets like the `cover.png`.

---

## 3. Export Pipeline

The export system transforms the internal Git-versioned Markdown chapters into distributable formats.

### 3.1 Export Formats
| Format | Implementation Detail |
| :--- | :--- |
| **EPUB** | Generates a structured ebook with metadata, cover, and navigation. |
| **Markdown** | Exports chapters as individual `.md` files or a single concatenated file. |
| **TXT** | Plain text export, typically used for legacy compatibility. |

### 3.2 Export Workflow
The `ExportDialog` allows users to select specific chapters and the target format. The backend then aggregates the content from the current Git state of the novel's repository.

*Sources: [frontend/src/components/export/ExportDialog.tsx:1-20](), [frontend/src/components/novel/BookshelfView.tsx:37]()*

---

## 4. Technical Implementation Details

### 4.1 State Management (Zustand + Query)
Novel-level state is synchronized across the bookshelf and the workspace using `useNovelStore` [frontend/src/components/novel/useNovelStore.ts](). 
- `activeNovelId`: Tracks the currently open novel [frontend/src/components/novel/BookshelfView.tsx:33]().
- `useNovels()`: A TanStack Query hook that fetches the list of all novels and shares the cache with the sidebar [frontend/src/components/novel/BookshelfView.tsx:31-32]().

### 4.2 Text Decoding in Import
The import system includes a robust `DecodeText` utility that handles UTF-8 BOM and falls back to `GB18030` for legacy Chinese text files [internal/import/txt.go:230-241]().

```go
func DecodeText(data []byte) (string, error) {
	data = trimUTF8BOM(data)
	if utf8.Valid(data) {
		return string(data), nil
	}
	decoded, err := simplifiedchinese.GB18030.NewDecoder().Bytes(data)
    // ...
}
```
*Sources: [internal/import/txt.go:231-241]()*

### 4.3 Regex Priorities
The `parseTxt` function uses a weighted selection logic. If a "loose" pattern (like finding "Chapter 1" anywhere in a line) wins, but a "strict" pattern (line starts with "Chapter 1") has a significant number of matches, the strict pattern is preferred to avoid false positives in the body text [internal/import/txt.go:147-166]().

*Sources: [internal/import/txt.go:15-66](), [internal/import/txt.go:132-166]()*

---

# Page: Skill System

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/skill_api.go
- docs/experience/filepath-join-embedfs-windows.md
- docs/feat/v1.4.0/refactor-plan/00-conventions.md
- docs/feat/v1.4.0/refactor-plan/03-novel-template.md
- docs/feat/v1.4.0/refactor-plan/07-localstorage-persist.md
- docs/feat/v1.4.0/update-semantics-refactor.md
- frontend/src/components/content/SkillPreview.tsx
- frontend/src/components/content/types.ts
- frontend/src/components/novel/useNovelStore.ts
- frontend/src/components/skill/SkillEditForm.tsx
- frontend/src/components/skill/SkillList.test.tsx
- frontend/src/components/skill/SkillList.tsx
- frontend/src/components/skill/SkillMarketplace.tsx
- frontend/src/components/skill/useDeleteSkill.ts
- frontend/src/components/skill/useInstallRemoteSkill.ts
- frontend/src/components/skill/useRemoteSkillContent.ts
- frontend/src/components/skill/useRemoteSkills.ts
- frontend/src/components/skill/useSkills.ts
- frontend/src/utils/wailsResult.test.ts
- frontend/src/utils/wailsResult.ts
- internal/skill/builtin.go
- internal/skill/parse.go
- internal/skill/store.go
- internal/skill/types.go

</details>



The **Skill System** in Goink provides a framework for defining and invoking writing methodologies, templates, and style guides. Skills are essentially Markdown files with YAML frontmatter that define how the AI agent should behave or what templates it should follow during the writing process.

The system uses a hierarchical resolution strategy (Novel > User > Built-in) and supports different execution modes, ranging from manual command-based invocation to automatic context injection.

## High-Level Architecture

The skill system bridges the gap between static writing templates and active AI agent context. Skills are stored as `.md` files in specific directories and managed by a centralized Go `Store`.

### Code Entity Mapping

| System Concept | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Skill Metadata** | `skill.SkillMeta` | [internal/skill/types.go:34-45]() |
| **Skill Store** | `skill.Store` | [internal/skill/store.go:12-18]() |
| **Wails API** | `app.ListSkills` | [app/skill_api.go:24-29]() |
| **Frontend Hook** | `useSkills` | [frontend/src/components/skill/useSkills.ts:1-20]() |
| **Marketplace UI** | `SkillMarketplace` | [frontend/src/components/skill/SkillMarketplace.tsx:100-105]() |

### Skill Resolution Flow
This diagram illustrates how a skill request is resolved across the three-layer priority stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User/Agent requests 'Writer' skill"]
    end

    subgraph "Code Entity Space"
    B["skill.Store.Get(novelID, 'Writer')"]
    C{"Check novel-level"}
    D["Load from novel dir"]
    E{"Check user-level"}
    F["Load from ~/.goink/skills/"]
    G{"Check builtin-level"}
    H["Load from embed.FS"]
    I["Return Skill Content"]
    end

    A --> B
    B --> C
    C -- "Found" --> D --> I
    C -- "Not Found" --> E
    E -- "Found" --> F --> I
    E -- "Not Found" --> G
    G -- "Found" --> H --> I
    G -- "Not Found" --> J["Error: Not Found"]
```
Sources: [internal/skill/store.go:40-56](), [internal/skill/store.go:71-97]()

## Skill Definition & Resolution

Skills are defined using Markdown files. The behavior of a skill is determined by its **Mode** defined in the YAML frontmatter:
*   **Auto**: Automatically injected into the AI agent's catalog.
*   **Manual**: Only invoked when explicitly called by a command.
*   **Always**: Permanently active in the agent's system prompt.

The system resolves skills using a priority stack:
1.  **Novel**: Specific to a project (stored in the novel's git repo).
2.  **User**: Global to the user (stored in `~/.goink/skills/`).
3.  **Built-in**: Bundled with the application.

For technical details on frontmatter fields, hot-reloading, and the resolution logic, see **[Skill Definition & Resolution](#8.1)**.

Sources: [internal/skill/store.go:39-56](), [internal/skill/types.go:15-22](), [frontend/src/components/skill/SkillList.tsx:23-34]()

## Skill Marketplace & Remote Skills

Goink includes a built-in **Marketplace** that allows users to browse and install skills from a remote GitHub repository. The marketplace supports:
*   **Remote Discovery**: Searching and filtering skills via the `githubapi` client.
*   **Version Management**: Detecting updates for already installed skills.
*   **Installation**: Downloading remote `.md` files into either the `User` or `Novel` layer.

The frontend uses `TanStack Query` to manage remote list caching and `useMutation` for the installation flow.

For details on the remote service architecture and the installation workflow, see **[Skill Marketplace & Remote Skills](#8.2)**.

Sources: [app/skill_api.go:109-131](), [frontend/src/components/skill/SkillMarketplace.tsx:148-159](), [frontend/src/components/skill/useInstallRemoteSkill.ts:1-20]()

## Management UI

The skill management interface allows users to create, edit, and delete skills. It integrates with the standard Goink **Approval Workflow** for file-based changes.

### Management Components
| Component | Responsibility |
| :--- | :--- |
| `SkillList` | Displays grouped skills (Novel/User/Builtin) and handles search. |
| `SkillEditForm` | Provides a YAML + Markdown editor for skill modification. |
| `useDeleteSkill` | Mutation to remove skill files and invalidate the local cache. |

### Data Flow: Deleting a Skill
```mermaid
sequenceDiagram
    participant UI as SkillList.tsx
    participant Hook as useDeleteSkill.ts
    participant Backend as app.DeleteSkill
    participant Disk as OS File System

    UI->>Hook: mutate({novel_id, name, source})
    Hook->>Backend: DeleteSkill(DeleteSkillInput)
    Backend->>Disk: os.Remove(filePath)
    Disk-->>Backend: Success
    Backend-->>Hook: nil
    Hook->>Hook: queryClient.invalidateQueries(["skills", novelId])
    Hook-->>UI: Refresh List
```
Sources: [frontend/src/components/skill/SkillList.tsx:83-96](), [frontend/src/components/skill/useDeleteSkill.ts:13-21](), [app/skill_api.go:39-95]()

---

# Page: Skill Definition & Resolution

# Skill Definition & Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/skill_api.go
- docs/experience/filepath-join-embedfs-windows.md
- frontend/src/components/content/SkillPreview.tsx
- frontend/src/components/content/types.ts
- frontend/src/components/skill/SkillEditForm.tsx
- internal/agentcfg/novel_profile.go
- internal/mcp_tools/delete_tools.go
- internal/mcp_tools/setting_tools.go
- internal/preference/format.go
- internal/preference/types.go
- internal/setting/format.go
- internal/setting/store.go
- internal/setting/types.go
- internal/skill/builtin.go
- internal/skill/builtin/brainstorm-composer.md
- internal/skill/builtin/character-design.md
- internal/skill/builtin/deai-flavor.md
- internal/skill/builtin/dialogue-subtext.md
- internal/skill/builtin/pacing-control.md
- internal/skill/builtin/plot-hook.md
- internal/skill/builtin/revision-pass.md
- internal/skill/builtin/scene-beats.md
- internal/skill/parse.go
- internal/skill/store.go
- internal/skill/types.go

</details>



The Skill system in Goink provides a framework for defining and applying writing methodologies. Skills are structured Markdown files containing YAML frontmatter that dictate how the AI agent should utilize specific writing techniques, stylistic patterns, or structural templates.

## 1. Skill Definition Format

Skills are stored as `.md` files. They consist of a YAML frontmatter block for metadata and a Markdown body for the instructional content [internal/skill/parse.go:68-80]().

### YAML Frontmatter Fields
The frontmatter is parsed into the `Skill` struct [internal/skill/types.go:25-34]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique identifier for the skill. Used as the filename on disk [internal/skill/parse.go:141-147](). |
| `description` | `string` | A summary of what the skill does and when the AI should invoke it [internal/skill/types.go:39](). |
| `category` | `string` | Logical grouping (e.g., "Plot", "Character", "Style"). |
| `mode` | `string` | Resolution behavior: `auto`, `manual`, or `always` [internal/skill/types.go:4-8](). |
| `author` | `string` | The creator of the skill (defaults to "builtin" or "user") [internal/skill/parse.go:57-59](). |
| `version` | `int` | Version number for tracking updates. |

### Execution Modes
The `mode` field determines how the skill interacts with the Agent Loop [internal/skill/types.go:4-8]():
*   **`auto`**: The skill is injected into the **Skill Catalog**. The AI agent can autonomously decide to invoke it via tools, and users can trigger it via slash commands.
*   **`manual`**: The skill is excluded from the AI's catalog. It is only available for manual invocation by the user via the chat interface.
*   **`always`**: The skill content is injected directly into the `system` message at the start of every session. It acts as a permanent behavioral constraint.

## 2. The Three-Layer Priority Stack

Skills are resolved through a hierarchical stack. If a skill with the same `name` exists in multiple layers, the higher-priority layer overrides the lower ones [internal/skill/store.go:39-54]().

### Priority Layers (High to Low)
1.  **Novel Layer**: Skills specific to the current novel, stored in the novel's data directory [internal/skill/store.go:44-48]().
2.  **User Layer**: Global skills defined by the user, stored in `~/.goink/skills/` [internal/skill/store.go:49-51]().
3.  **Built-in Layer**: Hardcoded methodology templates bundled with the Goink binary [internal/skill/store.go:52-54]().

### Data Flow: Skill Resolution
The following diagram illustrates how `internal/skill.Store` resolves a skill request.

**Skill Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User /command"]
        AICatalog["AI Tool Catalog"]
    end

    subgraph "Code Entity Space (internal/skill)"
        Store["Store Struct"]
        NovelMap["Store.novel [map[int64][]Skill]"]
        UserList["Store.user []Skill"]
        BuiltinList["Store.builtin []Skill"]
        
        GetFunc["Store.Get(novelID, name)"]
    end

    UserCmd --> GetFunc
    AICatalog --> GetFunc

    GetFunc --> NovelMap
    NovelMap -- "Found?" --> Result["Return Skill"]
    NovelMap -- "Not Found" --> UserList
    UserList -- "Found?" --> Result
    UserList -- "Not Found" --> BuiltinList
    BuiltinList -- "Found?" --> Result
    BuiltinList -- "Not Found" --> Error["404 Not Found"]
```
Sources: [internal/skill/store.go:12-18](), [internal/skill/store.go:39-56]()

## 3. Implementation & Resolution Logic

### Skill Store Initialization
The `Store` manages the in-memory cache of skills and handles disk synchronization. It is initialized during the App startup sequence [internal/skill/store.go:21-37]().

*   **Hot-Reloading**: The `ListMeta` function automatically triggers a reload of the User and Novel layers from disk before returning results [internal/skill/store.go:60-66]().
*   **Renaming Logic**: If the `name` in the YAML frontmatter changes, the system automatically renames the underlying `.md` file to match the new name during the next scan [internal/skill/parse.go:141-147]().

### Injection into Agent Context
Skills are transformed into different context formats depending on their mode:
1.  **Catalog Injection**: `ListMetaForCatalog` filters for `auto` mode skills [internal/skill/store.go:104-112](). These are formatted as a concise list (name + description) and provided to the AI so it knows what tools are available.
2.  **Always Injection**: Skills marked as `always` are fetched by the agent configuration service and appended to the system prompt.

**Agent Context Construction**
```mermaid
graph LR
    subgraph "Data Storage"
        YAML[".md Files"]
        DB["SQLite (Settings/Prefs)"]
    end

    subgraph "Context Assembly"
        Store["skill.Store"]
        Profile["agentcfg.NovelProfile"]
    end

    subgraph "LLM System Prompt"
        S1["System 1: Identity"]
        S2["System 2: Novel Context"]
        S3["System 3: Always Skills"]
    end

    YAML -- "Parse" --> Store
    Store -- "mode: always" --> S3
    DB -- "updated_at DESC" --> Profile
    Profile -- "FormatSettings" --> S2
```
Sources: [internal/skill/store.go:104-112](), [internal/agentcfg/novel_profile.go:29-72](), [internal/setting/format.go:25-55]()

## 4. Built-in Skills

Goink includes a suite of built-in skills that define the default "AI Writer" persona. These are embedded into the binary using `embed.FS` [internal/skill/builtin.go:1-14]().

Key built-in methodologies include:
*   **`scene-beats`**: Breaking down chapters into actionable structural units [internal/skill/builtin/scene-beats.md]().
*   **`dialogue-subtext`**: Enhancing character interactions by adding layers of meaning [internal/skill/builtin/dialogue-subtext.md]().
*   **`pacing-control`**: Managing the flow of information and tension [internal/skill/builtin/pacing-control.md]().
*   **`revision-pass`**: A framework for self-critique and iterative editing [internal/skill/builtin/revision-pass.md]().

## 5. Token Budgeting in Resolution
When skills or settings are resolved for the AI context, the system enforces token budgets to prevent context overflow:
*   **Settings Budget**: 12,000 tokens [internal/setting/format.go:13]().
*   **Preferences Budget**: 8,000 tokens [internal/preference/format.go:13]().

If the content exceeds these limits, `FormatSettings` and `FormatPreferences` truncate the list, retaining the most recently updated items (`updated_at DESC`) and appending a warning message to the LLM [internal/setting/format.go:35-52](), [internal/preference/format.go:73-80]().

Sources:
- [internal/skill/types.go:1-58]()
- [internal/skill/store.go:1-155]()
- [internal/skill/parse.go:1-151]()
- [internal/setting/format.go:1-55]()
- [internal/agentcfg/novel_profile.go:1-72]()
- [app/skill_api.go:1-95]()

---

# Page: Skill Marketplace & Remote Skills

# Skill Marketplace & Remote Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/feat/v1.2.0/error-code-system.md
- docs/feat/v1.2.0/skill-marketplace.md
- docs/feat/v1.3.0/apperr-coder-interface.md
- docs/feat/v1.4.0/refactor-plan/00-conventions.md
- docs/feat/v1.4.0/refactor-plan/03-novel-template.md
- docs/feat/v1.4.0/refactor-plan/07-localstorage-persist.md
- docs/feat/v1.4.0/update-semantics-refactor.md
- frontend/src/components/novel/useNovelStore.ts
- frontend/src/components/skill/SkillContributeDialog.tsx
- frontend/src/components/skill/SkillMarketplace.tsx
- frontend/src/components/skill/useInstallRemoteSkill.ts
- frontend/src/components/skill/useRemoteSkillContent.ts
- frontend/src/components/skill/useRemoteSkills.ts
- internal/apperr/apperr.go
- internal/apperr/apperr_test.go
- internal/githubapi/client.go
- internal/githubapi/client_test.go
- internal/skill/remote/service.go
- internal/skill/remote/service_test.go
- internal/skill/remote/types.go

</details>



The Skill Marketplace provides a centralized interface for users to browse, install, and update writing methodology templates (Skills) hosted on GitHub. It bridges the local writing environment with community-contributed content via a structured remote service layer and a robust error-handling system.

## 1. System Architecture

The remote skill system is built on a three-tier architecture: the **GitHub API Client** for network transport, the **Remote Service** for business logic and caching, and the **React Marketplace UI** for presentation.

### Data Flow Diagram
This diagram illustrates the flow from a user interaction in the `SkillMarketplace` to the final file persistence on disk.

```mermaid
graph TD
    subgraph "Frontend (React + TanStack Query)"
        UI["SkillMarketplace.tsx"] -- "useRemoteSkills" --> Q["Query Cache"]
        UI -- "useInstallRemoteSkill" --> M["Mutation"]
    end

    subgraph "App Layer (Wails Bindings)"
        API["app/skill_api.go"] -- "ListRemoteSkills" --> SVC
        API -- "InstallRemoteSkill" --> SVC
    end

    subgraph "Backend Service Layer"
        SVC["internal/skill/remote/service.go"] -- "HTTP Get" --> GH["internal/githubapi/client.go"]
        SVC -- "WriteFile" --> OS["OS / File System"]
        SVC -- "Reload" --> STORE["internal/skill/store.go"]
    end

    GH -- "api.github.com" --> Internet["GitHub Repository"]
```
**Sources:** [frontend/src/components/skill/SkillMarketplace.tsx:100-128](), [internal/skill/remote/service.go:48-60](), [internal/githubapi/client.go:105-118]()

---

## 2. Remote Skill Service

The `remote.Service` handles the orchestration of remote skill metadata and content. It implements a TTL-based memory cache to stay within GitHub's unauthenticated rate limits (60 requests/hour).

### Key Components

| Component | Role | Implementation |
|:---|:---|:---|
| **GitHub Client** | Low-level HTTP transport | `internal/githubapi/client.go` |
| **Memory Cache** | TTL-based metadata storage | `Service.cacheSkills` (TTL: 1 hour) |
| **Directory Resolver** | Maps installation targets to paths | `defaultDirResolver` |
| **Hot Reload** | Updates local skill registry after install | `skillReloader` interface |

### Installation Logic
The `InstallRemoteSkill` function performs the following steps:
1.  **Safety Check**: Validates the skill name using `filepath.Base` to prevent directory traversal attacks [internal/skill/remote/service.go:171-174]().
2.  **Fetch**: Retrieves the raw markdown content from GitHub [internal/skill/remote/service.go:176-179]().
3.  **Resolve**: Determines the target directory based on the `target` parameter (`user` vs `novel`) [internal/skill/remote/service.go:181-184]().
4.  **Persist**: Writes the file to disk using `git.SafePath` for additional path security [internal/skill/remote/service.go:190-196]().
5.  **Reload**: Triggers a hot-reload of the `skill.Store` so the new skill is immediately available to the AI agent [internal/skill/remote/service.go:199-208]().

**Sources:** [internal/skill/remote/service.go:21-29](), [internal/skill/remote/service.go:118-146](), [internal/skill/remote/service.go:168-211]()

---

## 3. GitHub API Integration

The `githubapi.Client` is a lightweight, anonymous client optimized for the GitHub Contents API.

### Error Classification
GitHub API uses non-standard error codes (e.g., 403 for rate limiting). The client maps these to a semantic `Kind` for frontend consumption:

| HTTP Status | Condition | `githubapi.Kind` |
|:---|:---|:---|
| `403` | `X-RateLimit-Remaining == 0` | `KindRateLimited` |
| `404` | Resource not found | `KindNotFound` |
| `403` | Other cases (Private repo, etc.) | `KindForbidden` |
| `429` | Standard Rate Limit | `KindRateLimited` |
| `0` | DNS/Timeout/Connection | `KindNetwork` |

**Sources:** [internal/githubapi/client.go:28-53](), [internal/githubapi/client.go:185-200]()

---

## 4. Frontend Implementation

The marketplace is implemented as a modal component (`SkillMarketplace.tsx`) using TanStack Query for state management.

### Query and Mutation Hooks
*   **`useRemoteSkills`**: Fetches the list of skills from the remote `index.json`. It uses `unwrapResult` to handle the `apperr.Result` wrapper [frontend/src/components/skill/useRemoteSkills.ts:21-35]().
*   **`useInstallRemoteSkill`**: Executes the installation. On success, it invalidates both local `skills` and `remote-skills` keys to refresh the UI state [frontend/src/components/skill/useInstallRemoteSkill.ts:19-31]().

### UI State Machine
The UI transitions through three primary phases:
1.  **`browse`**: The default grid view of available remote skills.
2.  **`detail`**: A markdown preview of a selected skill's content.
3.  **`confirm_overwrite`**: A comparison view shown if the user attempts to install a skill that already exists locally.

### Semantic Mapping: UI to Backend
This diagram maps UI components and frontend hooks to their corresponding backend Go entities.

```mermaid
graph LR
    subgraph "Frontend Entities"
        UI_MKT["SkillMarketplace"] -- "uses" --> H_LIST["useRemoteSkills"]
        UI_MKT -- "uses" --> H_INST["useInstallRemoteSkill"]
        H_LIST -- "calls" --> W_LIST["ListRemoteSkills (Wails)"]
        H_INST -- "calls" --> W_INST["InstallRemoteSkill (Wails)"]
    end

    subgraph "Backend Entities"
        W_LIST -- "invokes" --> S_LIST["remote.Service.ListRemoteSkills"]
        W_INST -- "invokes" --> S_INST["remote.Service.InstallRemoteSkill"]
        S_LIST -- "calls" --> G_RAW["githubapi.Client.GetRawContent"]
        S_INST -- "calls" --> G_RAW
        S_INST -- "updates" --> STORE["skill.Store"]
    end
```
**Sources:** [frontend/src/components/skill/SkillMarketplace.tsx:110-128](), [frontend/src/components/skill/useRemoteSkills.ts:21-35](), [internal/skill/remote/service.go:118-167]()

---

## 5. Error Handling & The `apperr` System

Goink uses a structured error system (`apperr`) to pass machine-readable error codes from the backend to the frontend.

### Error Code Propagation
1.  **Backend**: A `githubapi.Error` is generated in the client [internal/githubapi/client.go:57-63]().
2.  **Service**: The error is wrapped and returned to the Wails binding [internal/skill/remote/service.go:130-132]().
3.  **App Layer**: `apperr.ErrT` maps the Go error to a `Result` struct containing an `err_code` string (e.g., `"githubapi.rate_limited"`) [docs/feat/v1.2.0/error-code-system.md:124-130]().
4.  **Frontend**: The `unwrapResult` utility throws an `AppErr` if `err_code` is present [frontend/src/components/skill/useRemoteSkills.ts:29-31]().
5.  **UI**: `classifyQueryError` translates the code into a localized user message [frontend/src/components/skill/SkillMarketplace.tsx:91-98]().

### Error Classification Table
| Backend `apperr.Code` | Frontend Message Key |
|:---|:---|
| `githubapi.network` | `skill.marketplace.errorNetwork` |
| `githubapi.rate_limited` | `skill.marketplace.errorRateLimited` |
| `githubapi.not_found` | `skill.marketplace.errorNotFound` |
| `githubapi.forbidden` | `skill.marketplace.errorForbidden` |

**Sources:** [docs/feat/v1.2.0/error-code-system.md:63-70](), [frontend/src/components/skill/SkillMarketplace.tsx:62-87](), [internal/apperr/apperr.go:1-30]()

---

# Page: Style Distillation & Pattern Extraction

# Style Distillation & Pattern Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .trae/documents/pattern-extract-resilience-refactor.md
- app/style.go
- docs/feat/v1.3.0/memory-weighting-design.md
- docs/feat/v1.3.0/toolcall-refactor-design.md
- frontend/src/components/chat/ChatControls.tsx
- frontend/src/components/extract/ExtractWorkspaceView.tsx
- frontend/src/components/model/ModelPicker.tsx
- frontend/src/components/novel/ImportProgressDialog.tsx
- frontend/src/components/pattern/PatternExtractView.test.tsx
- frontend/src/components/pattern/PatternExtractView.tsx
- frontend/src/components/pattern/PatternSessionView.tsx
- frontend/src/components/settings/ProviderIcon.tsx
- frontend/src/components/shared/PopSelect.tsx
- frontend/src/components/shared/TagInput.tsx
- frontend/src/components/style/StyleSampleList.tsx
- frontend/src/components/style/StyleView.test.tsx
- frontend/src/components/style/StyleView.tsx
- frontend/src/components/style/useCreateStyleSample.ts
- frontend/src/components/style/useDeleteStyleSample.ts
- frontend/src/components/style/useInfiniteStyleSamples.ts
- frontend/src/components/style/useStyleSample.ts
- frontend/src/components/style/useStyleSamples.ts
- frontend/src/components/style/useUpdateStyleSample.ts
- frontend/src/hooks/usePatternProgress.ts
- internal/llm/calltool.go
- internal/pattern/extract.go
- internal/pattern/extract_test.go
- internal/pattern/prompts.go
- internal/pattern/types.go
- internal/style/extract.go
- internal/style/service_test.go
- internal/style/store.go
- internal/style/types.go

</details>



The Style and Pattern extraction systems in Goink allow users to transform raw writing samples and existing novel chapters into structured **User Skills**. This process bridges the gap between natural language writing and the agent's internal methodology by using LLM-driven pipelines to analyze, compress, and codify writing styles and narrative structures.

## 1. Style Sample Management

Style samples are the raw materials for style distillation. The system provides a full CRUD interface for managing these samples, allowing users to store fragments of text that exemplify specific writing tones or techniques.

### Implementation Details
*   **Scoping**: Samples can be scoped as `global` (available to all novels) or specific to a `novel_id` [frontend/src/components/style/StyleView.tsx:113-119]().
*   **Storage**: Samples are managed via the `internal/style` package. The `StyleSample` entity includes metadata such as `tags`, `word_count`, and an `is_global` flag [frontend/src/components/style/StyleView.test.tsx:149-165]().
*   **Data Flow**: The frontend uses TanStack Query hooks (`useStyleSamples`, `useStyleSample`) for fetching and mutations (`useCreateStyleSample`, `useDeleteStyleSample`) to manage state [frontend/src/components/style/StyleView.tsx:55-60]().

### Sources
Sources: [frontend/src/components/style/StyleView.tsx](), [frontend/src/components/style/StyleSampleList.tsx](), [frontend/src/components/style/useStyleSamples.ts]().

---

## 2. Style Distillation Pipeline

Style Distillation is the process of using an LLM to analyze one or more writing samples and generate a "Writing Style Skill" in YAML/Markdown format.

### Extraction Flow
1.  **Model Selection**: Users select a provider and model via the `ModelPicker` [frontend/src/components/style/StyleView.tsx:81-86]().
2.  **Execution**: The frontend calls the Wails binding `ExtractStyle` [frontend/src/components/style/StyleView.tsx:50]().
3.  **Analysis**: The backend (typically in `internal/style/extract.go`) sends the sample content to the LLM with instructions to identify linguistic patterns, vocabulary preferences, and sentence structures.
4.  **Preview & Save**: The result is returned as a temporary skill which the user can preview using the `Markdown` component before saving it to the permanent skill store via `SaveContent` [frontend/src/components/style/StyleView.tsx:87-91]().

### Sources
Sources: [frontend/src/components/style/StyleView.tsx](), [frontend/src/components/style/StyleView.test.tsx](), [internal/style/extract.go]().

---

## 3. Pattern Extraction Pipeline

Pattern Extraction performs structural analysis across a range of chapters to identify narrative beats, pacing, and recurring tropes. This is a multi-stage pipeline designed to handle large volumes of text by recursive compression.

### The Pipeline Stages
The `Extractor.Extract` function in `internal/pattern/extract.go` manages the lifecycle of the extraction [internal/pattern/extract.go:39-40]().

| Stage | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Pre-step** | `preAnalyzeBoundaries` | Analyzes chapter titles to find "narrative boundaries" (arcs) [internal/pattern/extract.go:82-87](). |
| **Step 1** | `ensureSummaries` | Generates or retrieves summaries for every selected chapter [internal/pattern/extract.go:101-102](). |
| **Step 2** | `initialChunks` | Groups summaries into initial narrative phase blocks [internal/pattern/extract.go:115-121](). |
| **Step 3** | `compressChunks` | **Recursive Compression**: If tokens exceed `finalChunkBudget` (80k), it compresses chunks iteratively until they fit the LLM context [internal/pattern/extract.go:137-152](). |
| **Final** | `finalSkill` | Converts the final compressed chunks into a structured User Skill [internal/pattern/extract.go:212-220](). |

### Pattern Extraction Data Flow
This diagram shows how the `PatternExtractView` coordinates with the backend `Extractor`.

```mermaid
sequenceDiagram
    participant UI as PatternExtractView
    participant S as PatternSessionView
    participant WB as Wails Binding (App.ExtractPattern)
    participant E as internal/pattern.Extractor
    participant LLM as LLM Provider

    UI->>S: handleExtract(params)
    S->>WB: ExtractPattern(input)
    WB->>E: Extract(ctx, input)
    
    rect rgb(240, 240, 240)
    Note over E, LLM: Recursive Compression Loop
    E->>LLM: Analyze Boundaries
    E->>LLM: Summarize Chapters
    E->>LLM: Compress Chunks (Round N)
    end
    
    E->>WB: Return ExtractPatternResult
    WB->>S: setResult(result)
    S->>UI: Save to User Skill
```
Sources: [internal/pattern/extract.go:39-243](), [frontend/src/components/pattern/PatternExtractView.tsx:131-155](), [frontend/src/components/pattern/PatternSessionView.tsx:57-95]().

---

## 4. Technical Implementation: Budgeting & Resilience

Because pattern extraction can process hundreds of chapters, the system implements strict token budgeting and stall detection.

### Token Budgeting
The system calculates a `BatchBudget` based on the model's context window. It typically uses 70% of the available window for processing to leave room for the system prompt and tool overhead [internal/pattern/extract_test.go:24-37]().
*   **`finalChunkBudget`**: Set to 80,000 tokens to ensure the final distillation has enough high-density information without overflowing [internal/pattern/extract.go:28]().
*   **`minReductionRatio`**: Each compression round must reduce token count by at least 5% [internal/pattern/extract.go:139]().

### Resilience Features
*   **Stall Detection**: If compression fails to reduce tokens for 2 consecutive rounds, the process terminates with an error to prevent infinite loops [internal/pattern/extract.go:140-199]().
*   **Retry Logic**: If the LLM returns an empty result during compression, the system waits 30 seconds and retries once before failing [internal/pattern/extract.go:157-170]().
*   **Progress Streaming**: The backend emits `Progress` events via a callback function, which the frontend tracks using the `usePatternProgress` hook to show real-time status [internal/pattern/extract.go:77-80](), [frontend/src/components/pattern/PatternSessionView.tsx:54]().

### Sources
Sources: [internal/pattern/extract.go](), [internal/pattern/extract_test.go](), [frontend/src/components/pattern/PatternSessionView.tsx]().

---

## 5. User Skill Generation

Both pipelines culminate in the creation of a **User Skill**. 

### Data Mapping: Code to Entity
The following diagram illustrates how the extraction results are transformed into a `Skill` object.

```mermaid
classDiagram
    class ExtractPatternResult {
        +string Name
        +string Description
        +string RawContent
        +string FilePath
    }
    
    class SkillEntity {
        +string name
        +string description
        +string content
        +string scope
    }

    class App_SaveContent {
        +int novel_id
        +string path
        +string content
    }

    ExtractPatternResult --|> App_SaveContent : Map result to Save Params
    App_SaveContent --|> SkillEntity : Persist to ~/.goink/skills/
```

1.  **Parsing**: The raw LLM output is parsed by `skill.ParseBytes` to ensure it adheres to the YAML frontmatter + Markdown body format [internal/pattern/extract.go:224-227]().
2.  **Sanitization**: The filename is generated using `skill.SanitizeFileName` [internal/pattern/extract.go:229]().
3.  **Persistence**: The frontend calls `saveMutation` (which wraps `App.SaveContent`) to write the file to the user's skill directory, typically `~/.goink/skills/[name].md` [frontend/src/components/pattern/PatternSessionView.tsx:113-126](), [internal/pattern/extract.go:240]().

### Sources
Sources: [internal/pattern/extract.go](), [frontend/src/components/pattern/PatternSessionView.tsx](), [frontend/src/components/content/useSaveContent.ts]().

---

# Page: User Profile & Writing Statistics

# User Profile & Writing Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/profile/ProfileView.tsx
- frontend/src/components/profile/useProfileSettings.ts
- frontend/src/components/profile/useSaveAvatar.ts
- frontend/src/components/profile/useSaveUserName.ts
- frontend/src/components/profile/useWritingActivity.ts
- frontend/src/components/profile/useWritingStats.ts
- internal/writing/store.go
- internal/writing/types.go

</details>



The User Profile system manages personal identity (nicknames, avatars) and tracks long-term writing productivity. It combines a React-based frontend view with a persistent SQLite-backed logging system to generate heatmaps, streaks, and cumulative statistics.

## Overview & Purpose

The profile system serves two primary functions:
1.  **Identity Management**: Allows users to set a custom nickname and upload an avatar, which are stored in the global application settings [frontend/src/components/profile/ProfileView.tsx:16-17]().
2.  **Activity Tracking**: Records every word count change across all novels and chapters via a `WritingLog` [internal/writing/types.go:7-14](). This data is aggregated to calculate streaks, total word counts, and daily activity heatmaps [internal/writing/store.go:59-87]().

## Data Flow: Writing Statistics

Writing activity is captured at the database level whenever content changes. The backend uses a `WritingLog` table to store granular deltas rather than just final totals, allowing for time-series analysis.

### The Writing Log Store
The `writing.Store` manages the persistence of `WritingLog` entities. Every time a user or the AI modifies a chapter, the system calculates the `WordDelta` (difference in word count) and records it [internal/writing/store.go:23-36]().

| Entity | Purpose | Key Fields |
| :--- | :--- | :--- |
| `WritingLog` | Raw event log | `Date`, `NovelID`, `WordDelta` [internal/writing/types.go:7-14]() |
| `DailyActivity` | Aggregated daily view | `Date`, `Words` (SUM of deltas) [internal/writing/types.go:19-22]() |
| `WritingStats` | Global summary | `TotalWords`, `CurrentStreak`, `LongestStreak` [internal/writing/types.go:25-32]() |

### Streak Calculation Logic
The system calculates streaks by analyzing the sequence of dates in the `writing_log` where `word_delta > 0` [internal/writing/store.go:90-97]().
*   **Longest Streak**: The maximum number of consecutive days with positive word deltas [internal/writing/store.go:112-124]().
*   **Current Streak**: Calculated by counting backwards from "Today" or "Yesterday". If the last recorded activity was more than 48 hours ago, the current streak resets to 0 [internal/writing/store.go:127-140]().

### Natural Language to Code Entity Mapping (Stats)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'My Writing Heatmap'"]
        B["'Current Streak'"]
        C["'Total Word Count'"]
    end

    subgraph "Code Entity Space"
        A --> D["GetDailyActivity()"]
        B --> E["computeStreaks()"]
        C --> F["GetWritingStats()"]
        
        D -- "SQL: SUM(word_delta)" --> G[("writing_log table")]
        E -- "Date Sequence Analysis" --> G
        F -- "SQL: COALESCE(SUM(word_delta), 0)" --> G
    end

    Sources["Sources: internal/writing/store.go:38-143"]
```
Sources: [internal/writing/store.go:38-143](), [internal/writing/types.go:7-32]()

## Frontend Implementation: ProfileView

The `ProfileView` component is a centralized dashboard for user settings and statistics. It utilizes TanStack Query for data fetching and mutations to ensure UI synchronization.

### State & Hooks
The view is powered by several specialized hooks that interface with the Wails backend:
*   `useWritingActivity`: Fetches data for the contribution grid (heatmap) [frontend/src/components/profile/useWritingActivity.ts:13-21]().
*   `useWritingStats`: Retrieves the `WritingStats` object [frontend/src/components/profile/useWritingStats.ts:12-19]().
*   `useProfileSettings`: Fetches the user's nickname and avatar path from global config [frontend/src/components/profile/useProfileSettings.ts:15-22]().
*   `useSaveAvatar` & `useSaveUserName`: Mutations for updating profile information [frontend/src/components/profile/useSaveAvatar.ts:10-14](), [frontend/src/components/profile/useSaveUserName.ts:11-19]().

### Avatar & Name Management
*   **Avatar Upload**: Files are read as an `ArrayBuffer`, converted to a `Uint8Array`, and sent to the backend via `SaveAvatar` [frontend/src/components/profile/ProfileView.tsx:57-70]().
*   **Cache Busting**: To handle avatar updates without URL changes, the frontend uses an `avatarKey` state to append a versioning query parameter (`/avatar?v=...`) to the image source [frontend/src/components/profile/ProfileView.tsx:44](), [frontend/src/components/profile/ProfileView.tsx:130]().

### UI Interaction Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant P as ProfileView
    participant Q as TanStack Query
    participant B as Wails Backend (App.go)

    U->>P: Edit Nickname
    P->>B: SaveUserName(newName)
    B-->>P: Success
    P->>Q: invalidateQueries(settingsKeys.all)
    Q->>B: GetSettings()
    B-->>Q: Updated AppSettings
    Q-->>P: Render New Name
```
Sources: [frontend/src/components/profile/ProfileView.tsx:12-91](), [frontend/src/components/profile/useSaveUserName.ts:11-19](), [frontend/src/components/profile/useSaveAvatar.ts:10-14]()

## Data Persistence & Queries

The backend uses GORM to interact with the SQLite database for writing logs.

### Daily Activity Aggregation
The `GetDailyActivity` function aggregates word counts over a rolling window (default 12 months). It filters for `word_delta > 0` to ensure that deletions do not negatively impact the visual heatmap, focusing on "creative effort" rather than net document size [internal/writing/store.go:39-57]().

### Global Statistics
`GetWritingStats` combines several aggregate queries:
1.  **Total Words**: Sum of all positive deltas [internal/writing/store.go:62-67]().
2.  **Active Days**: Count of distinct dates with positive deltas [internal/writing/store.go:70-75]().
3.  **Entity Counts**: The total number of novels and chapters currently in the database [internal/writing/store.go:84-85]().

Sources: [internal/writing/store.go:12-87](), [internal/writing/types.go:7-32]()

---

# Page: Testing & Quality Assurance

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .githooks/commit-msg
- .githooks/pre-commit
- .github/workflows/checks.yml
- .github/workflows/e2e-ci.yml
- .github/workflows/test.yml
- .gitleaks.toml
- Makefile
- app/timeline_view_test.go
- docs/feat/v1.2.0/v1.2.0-code-review.md
- frontend/src/components/search/SearchPanel.test.tsx
- internal/character/store_test.go
- internal/e2e/app_lifecycle_test.go
- internal/e2e/chinese_content_test.go
- internal/e2e/e2e_test.go
- internal/e2e/edge_cases_test.go
- internal/e2e/git_operations_test.go
- internal/e2e/git_resolve_test.go
- internal/e2e/helpers_test.go
- internal/e2e/onnx_concurrent_test.go
- internal/e2e/onnx_embed_test.go
- internal/e2e/refresh_queue_test.go
- internal/e2e/vector_store_test.go
- internal/location/store_test.go
- internal/mcp_tools/search_replace_test.go
- internal/reader/store_test.go
- internal/storyarc/store_test.go
- internal/timeline/store_test.go

</details>



Goink employs a multi-layered testing strategy to ensure the reliability of its AI-driven writing environment. This spans from low-level Go unit tests for data persistence to complex end-to-end (E2E) tests involving the ONNX Runtime and Git subsystems.

## 1. Backend Testing Strategy

The Go backend follows a standard testing pattern using the `testing` package, supplemented by GORM's in-memory SQLite driver for store-level validation.

### 1.1 Unit & Integration Tests
Backend tests are categorized into two main types:
*   **Store Tests**: Validate CRUD operations, pagination, and complex SQL filtering (e.g., `internal/timeline/store_test.go`). These use `sqlite.Open(":memory:")` to ensure a clean state for every test case [internal/timeline/store_test.go:17-20]().
*   **Logic Tests**: Validate internal algorithms like search-replace logic or tool schema generation [internal/mcp_tools/search_replace_test.go]().

### 1.2 End-to-End (E2E) Tests
Located in `internal/e2e`, these tests verify the integration of bundled binary dependencies (Git, ONNX Runtime) and the RAG pipeline.

**Key Requirements for E2E:**
*   `GOINK_TESTING=1` environment variable must be set to bypass system-wide path resolution [internal/e2e/e2e_test.go:25-29]().
*   `CGO_ENABLED=1` is required for `sqlite-vec` and ONNX bindings [internal/e2e/e2e_test.go:1]().

**Data Flow in E2E Setup:**
The `TestMain` function orchestrates a shared environment for all E2E tests:
1.  **Dependency Resolution**: Calls `platform.ResolveGit()` and `platform.ResolveOnnxLib()` to ensure bundled binaries are used [internal/e2e/e2e_test.go:32-60]().
2.  **Model Loading**: Verifies `model.onnx` and `vocab.txt` exist in the expected directory [internal/e2e/e2e_test.go:71-83]().
3.  **Service Initialization**: Initializes the global `rag.Embedder` and `rag.VectorStore` using a shared SQLite database [internal/e2e/e2e_test.go:92-114]().

**E2E Entity Interaction Map:**
```mermaid
graph TD
    subgraph "E2E Test Environment"
        "TestMain" --> "platform.ResolveGit()"
        "TestMain" --> "platform.ResolveOnnxLib()"
        "TestMain" --> "rag.InitEmbedder()"
        "TestMain" --> "storage.Open(e2e-shared.db)"
    end

    subgraph "Validation Logic"
        "TestOnnxEdge_EmptyText" --> "rag.GetEmbedder()"
        "TestOnnxEdge_VeryLongText" --> "Truncation Logic"
        "verifyEmbedding" --> "L2 Norm Check"
    end

    "TestMain" -- "m.Run()" --> "Validation Logic"
```
*Sources: [internal/e2e/e2e_test.go:23-125](), [internal/e2e/edge_cases_test.go:18-87]()*

## 2. Frontend Testing & Mocking

Frontend quality is maintained via **Vitest** and **React Testing Library**. A critical component of the frontend test suite is the ability to mock Wails-generated Go bindings.

### 2.1 Wails Mocking Pattern
Since frontend components call Go methods via `@/lib/wailsjs/go/app/App`, tests use `vi.mock` to intercept these calls and return predictable data.

**Example: SearchPanel Test**
*   **Wails Mocking**: `SearchAll` is mocked to return specific search results or simulate network failures [frontend/src/components/search/SearchPanel.test.tsx:25-28]().
*   **Middleware Integration**: The `installQueryErrorToast` middleware is manually installed in the test `QueryClient` to verify that backend errors correctly trigger UI notifications [frontend/src/components/search/SearchPanel.test.tsx:37-45]().

### 2.2 Component Validation Lifecycle
1.  **Setup**: Clear mocks and reset Zustand stores (e.g., `useSearchStore`) [frontend/src/components/search/SearchPanel.test.tsx:61-65]().
2.  **Action**: Trigger UI events like `fireEvent.change` for search inputs [frontend/src/components/search/SearchPanel.test.tsx:85-85]().
3.  **Assertion**: Use `await screen.findByText` to wait for async state updates and DOM renders [frontend/src/components/search/SearchPanel.test.tsx:89-89]().

*Sources: [frontend/src/components/search/SearchPanel.test.tsx:1-160]()*

## 3. CI/CD & Quality Checks

Goink uses GitHub Actions to enforce code quality across all supported platforms (Windows, macOS, Linux).

### 3.1 Automated Workflows
*   **Test Workflow**: Runs `go test` across all OS matrices with CGO enabled [ .github/workflows/test.yml:10-33](). On Windows, it dynamically downloads `sqlite-amalgamation` to provide necessary headers for CGO [ .github/workflows/test.yml:24-30]().
*   **Checks Workflow**: Performs linting (`golangci-lint`, `eslint`), formatting (`gofmt`, `prettier`), and secret scanning (`gitleaks`) [ .github/workflows/checks.yml:1-93]().
*   **MCP Validation**: A specialized script `check_mcp_args` ensures that all Model Context Protocol tools use the correct naming conventions for entity identifiers [ .github/workflows/checks.yml:91-93]().

### 3.2 Git Hooks
Local development is guarded by pre-commit and commit-msg hooks:
*   **`pre-commit`**: Detects staged files and runs the relevant toolchain (Go build/test/lint for `.go` files; npm build/lint/test for `frontend/` files) [ .githooks/pre-commit:1-62]().
*   **`commit-msg`**: Enforces **Conventional Commits** (e.g., `feat:`, `fix:`) and requires a blank line between the subject and the body [ .githooks/commit-msg:1-94]().

## 4. Benchmarking & RAG Quality

The system includes specific checks for the embedding model's performance and RAG accuracy.

| Test Category | Entity/Function | Purpose |
| :--- | :--- | :--- |
| **ONNX Edge Cases** | `TestOnnxEdge_EmptyText` | Ensures empty inputs yield valid L2-normalized vectors [internal/e2e/edge_cases_test.go:38-64]() |
| **Context Length** | `TestOnnxEdge_VeryLongText` | Validates BERT truncation for text exceeding 512 tokens [internal/e2e/edge_cases_test.go:68-87]() |
| **Multilingual** | `TestOnnxEdge_MixedLanguage` | Verifies CJK and English mixed embedding stability [internal/e2e/edge_cases_test.go:111-125]() |
| **Concurrency** | `onnx_concurrent_test.go` | Tests thread-safety of the singleton ONNX session |

**RAG Data Flow & Quality Verification:**
```mermaid
graph LR
    "Input Text" -- "rag.Embed()" --> "ONNX Session"
    "ONNX Session" -- "float32[512]" --> "L2 Normalization"
    "L2 Normalization" -- "Vector" --> "verifyEmbedding()"
    "verifyEmbedding()" -- "Pass/Fail" --> "Test Result"
    
    subgraph "Quality Constraints"
        "dim == 512"
        "norm ≈ 1.0"
    end
    "verifyEmbedding()" -.-> "Quality Constraints"
```
*Sources: [internal/e2e/edge_cases_test.go:18-33](), [internal/e2e/e2e_test.go:92-94]()*

## 5. Code Review Process

For major releases (e.g., v1.2.0), the team utilizes a tiered AI-assisted code review process:
1.  **Parallel Domain Review**: Multiple sub-agents review specific areas (AI Core, Business Tools, Frontend CI) [docs/feat/v1.2.0/v1.2.0-code-review.md:7-7]().
2.  **Consistency Audit**: Manual/AI verification of field renames across the MCP tool layer and database entities to prevent `Unmarshal` failures [docs/feat/v1.2.0/v1.2.0-code-review.md:53-64]().
3.  **Severity Tracking**: Issues are categorized into "Critical" (e.g., SlashMenu index mismatch), "Warning" (e.g., network retry logic), and "Hint" [docs/feat/v1.2.0/v1.2.0-code-review.md:13-32]().

*Sources: [docs/feat/v1.2.0/v1.2.0-code-review.md:1-136]()*

---

# Page: Python Prototype (python-master)

# Python Prototype (python-master)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/release.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- NOTICE
- README.md
- README_EN.md
- assets/extract-demo.png
- internal/agent/DESIGN.md

</details>



The Python prototype served as the foundational proof-of-concept for Goink. It established the core multi-agent orchestration patterns and the structured memory model that were later ported to Go for improved performance, distribution, and local resource efficiency.

## Overview and Scope

The prototype was built using **FastAPI** for the backend, **LangGraph** for agent orchestration, and **ChromaDB** for vector storage. It demonstrated the feasibility of an AI writing system that doesn't just "chat," but actively manages a structured novel state (characters, locations, arcs) through autonomous tool usage.

**Key objectives of the prototype:**
*   Validate the **ReAct (Reasoning and Acting)** loop for creative writing.
*   Implement a **Multi-Agent architecture** where a "Reviewer" agent audits the "Writer" agent.
*   Test the **Structured Memory** concept using a vector-database-backed RAG pipeline.
*   Establish the **WebSocket-based streaming interface** for real-time AI interaction.

## Multi-Agent Architecture (LangGraph)

The prototype utilized LangGraph to define a stateful, multi-actor workflow. Unlike a linear pipeline, this architecture allowed the AI to loop between thinking, tool execution, and self-correction.

### Agent Roles
1.  **Main Agent:** The primary "Writer" responsible for drafting content and calling tools to update the novel state.
2.  **Review Agent:** A secondary agent that monitors the Main Agent's output for consistency against the established "World Bible" (characters, timeline).
3.  **Memory Agent:** A specialized agent focused on summarizing long-form content into vector embeddings for retrieval.

### Implementation Logic
The orchestration logic defined in the prototype informed the current Go implementation in `internal/agent/agent.go` [internal/agent/agent.go:32-57](). While the Go version removed the LangGraph dependency to reduce binary size, it retained the core `RunOptions` and `AgentLoopResult` structures [internal/agent/DESIGN.md:39-56]().

Sources: [internal/agent/DESIGN.md:1-57](), [README.md:38-44]()

## Data Flow: Natural Language to Code Entities

The prototype bridged the gap between a user's natural language intent and structured data modifications. The following diagram illustrates how a user request (e.g., "Add a new character") flows through the prototype's components.

**Prototype Data Flow Diagram**
```mermaid
graph TD
    User["User (WebSocket/Frontend)"] -- "NL Request" --> FastAPI["FastAPI (app/main.py)"]
    FastAPI -- "Message History" --> LangGraph["LangGraph Orchestrator"]
    
    subgraph "Agent Logic Space"
        LangGraph --> MainAgent["MainAgent (core/agent.py)"]
        MainAgent -- "Tool Call" --> ToolRegistry["ToolRegistry (core/tools/)"]
        ToolRegistry -- "SQL Update" --> SQLite["SQLite (Novel Data)"]
        ToolRegistry -- "Vector Insert" --> ChromaDB["ChromaDB (Semantic Index)"]
    end

    MainAgent -- "Draft Content" --> ReviewAgent["ReviewAgent (core/reviewer.py)"]
    ReviewAgent -- "Feedback/Approval" --> MainAgent
    MainAgent -- "Final SSE/WS Event" --> User
```
Sources: [internal/agent/DESIGN.md:9-27](), [README.md:202-210]()

## RAG & Semantic Search (ChromaDB)

The prototype's retrieval system was the precursor to the current `sqlite-vec` implementation. It utilized **ChromaDB** to store document chunks and perform similarity searches.

*   **Embedding Model:** Used OpenAI or local HuggingFace models (preceding the move to **ONNX BGE** [README.md:50-53]()).
*   **Chunking Strategy:** Established the 400-500 token window with overlap to maintain narrative context during retrieval.
*   **Functionality:** Allowed the agent to "remember" details from Chapter 1 while writing Chapter 50 by querying the vector store via a `search_context` tool.

Sources: [README.md:46-53](), [internal/agent/DESIGN.md:63-68]()

## Informed Design for Go Rewrite

The transition from the Python prototype to the Go "Master" version was driven by several technical requirements discovered during prototype testing:

| Feature | Python Prototype (python-master) | Go Implementation (Current) | Reason for Change |
| :--- | :--- | :--- | :--- |
| **Runtime** | Python 3.10+ (Requires Interpreter) | Go 1.25 (Single Binary) | Distribution & Ease of Install |
| **Orchestration** | LangGraph | Custom ReAct Loop [internal/agent/agent.go:321-380]() | Performance & Reduced Overhead |
| **Vector DB** | ChromaDB | `sqlite-vec` + ONNX Runtime | Local execution without heavy C++ deps |
| **UI Bridge** | FastAPI + WebSockets | Wails + `EventsEmit` [internal/agent/DESIGN.md:69-75]() | Tighter Desktop Integration |
| **Version Control** | Manual Snapshots | Internal Git Integration [README.md:207-207]() | Turn-level rollback reliability |

### Mapping Python Concepts to Go Entities
The following diagram maps the prototype's Python classes/concepts to their corresponding Go entities in the current codebase.

**Component Mapping Diagram**
```mermaid
graph LR
    subgraph "Python Prototype"
        PY_Agent["core.agent.Agent"]
        PY_Tools["core.tools.registry"]
        PY_DB["SQLAlchemy Models"]
        PY_Loop["LangGraph.compile()"]
    end

    subgraph "Go Codebase"
        GO_Agent["internal/agent.Agent struct"]
        GO_Tools["internal/mcp_tools.Registry"]
        GO_DB["internal/db.NovelStore (GORM)"]
        GO_Loop["internal/agent.Run() loop"]
    end

    PY_Agent -.-> GO_Agent
    PY_Tools -.-> GO_Tools
    PY_DB -.-> GO_DB
    PY_Loop -.-> GO_Loop
```
Sources: [internal/agent/DESIGN.md:29-57](), [internal/agent/DESIGN.md:77-88](), [README.md:199-210]()

## Technical Debt and Lessons Learned
1.  **Concurrency:** The Python prototype struggled with managing async SQLAlchemy sessions within the recursive LangGraph loops. The Go version moved to a synchronous-looking but internally concurrent loop using `gorm.DB` [internal/agent/DESIGN.md:59-68]().
2.  **Event Handling:** WebSocket management in Python was complex for a desktop app. Switching to **Wails Events** simplified the "Thinking -> Content -> ToolCall" event stream [internal/agent/DESIGN.md:137-179]().
3.  **Safety:** The prototype lacked a formal sandbox. The Go version introduced the **SafePath** and **Approval Service** to prevent the AI from modifying files outside the novel directory [README.md:172-174]().

Sources: [internal/agent/DESIGN.md:1-10](), [README.md:38-45]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/release.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- NOTICE
- README.md
- README_EN.md
- app/chat.go
- app/skill_api.go
- assets/extract-demo.png
- docs/experience/filepath-join-embedfs-windows.md
- docs/experience/golang-traps.md
- docs/feat/v1.4.0/refactor-plan/02-workspaceview.md
- docs/issue/open-issues-pending-features.md
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/types.ts
- frontend/src/components/content/ContentPanel.css
- frontend/src/components/content/SkillPreview.tsx
- frontend/src/components/content/types.ts
- frontend/src/components/shell/WindowControls.tsx
- frontend/src/components/skill/SkillEditForm.tsx
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/lib/queryErrorToast.ts
- frontend/src/lib/queryKeys.ts
- frontend/src/views/WorkspaceView.test.tsx
- frontend/src/views/WorkspaceView.tsx
- internal/agent/DESIGN.md
- internal/agent/agent.go
- internal/agent/compress.go
- internal/agent/errors.go
- internal/agent/interrupt.go
- internal/agentcfg/skill_catalog.go
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/memory_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/schema_test.go
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go
- internal/rag/embedder_onnx.go
- internal/rag/mmr.go
- internal/rag/mmr_test.go
- internal/rag/refresh_queue.go
- internal/rag/splitter.go
- internal/rag/splitter_test.go
- internal/rag/tokenizer.go
- internal/rag/types.go
- internal/rag/vector_store.go
- internal/rollback/rollback.go
- internal/rollback/store.go
- internal/rollback/types.go
- internal/session/DESIGN.md
- internal/session/types.go
- internal/session/types_test.go
- internal/skill/builtin.go
- internal/skill/parse.go
- internal/skill/store.go
- internal/skill/types.go
- internal/storage/operation_log_design.md

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within Goink. It serves as a technical reference for onboarding engineers to understand how high-level writing concepts map to specific Go and TypeScript entities.

## 1. Core Concepts

### Novel & Entity System
In Goink, a **Novel** is the root aggregate. Each novel is backed by a dedicated SQLite database and a Git repository for versioning.
*   **Novel**: The top-level project container. [app/chat.go:26-26]().
*   **Entity**: Structured data representing story elements like Characters, Locations, Story Arcs, and Timeline entries.
*   **SafePath**: A utility to ensure file operations stay within the novel's data directory, preventing path traversal attacks.

### The "Turn" Model
Goink uses a "Turn" based interaction model for both the UI and data persistence.
*   **Turn**: A single exchange consisting of one User message and one or more AI segments (text, tool calls, or sub-agent executions). [frontend/src/components/chat/types.ts:115-129]().
*   **Segment**: A granular piece of an AI response. Types include `text`, `tool`, `subagent`, and `compression`. [frontend/src/components/chat/types.ts:42-82]().
*   **EventSeq**: A monotonically increasing integer used to order events within a single turn, crucial for reassembling streaming chunks in the frontend. [internal/agent/agent.go:54-54]().

### Natural Language to Code Mapping: Interaction Flow
The following diagram illustrates how a user interaction flows from the React frontend through the Wails bridge into the Go Agent loop.

**Diagram: Interaction Flow Mapping**
```mermaid
graph TD
    subgraph "Frontend (React/TS)"
        UI["ChatPanel.tsx"] -- "Chat(input)" --> WB["Wails Bridge"]
        Store["useChatStore.ts"]
    end

    subgraph "Backend (Go)"
        WB -- "Invoke" --> AppChat["app/chat.go: Chat()"]
        AppChat -- "Run(opts)" --> AgentLoop["internal/agent/agent.go: Run()"]
        AgentLoop -- "EventsEmit" --> WB
        
        subgraph "Agent Subsystems"
            AgentLoop --> MCP["internal/mcp_tools: Registry"]
            AgentLoop --> Sess["internal/session: Store"]
            AgentLoop --> LLM["internal/llm: Client"]
        end
    end

    WB -- "chat:started / agent:turnID" --> UI
```
Sources: [frontend/src/components/chat/ChatPanel.tsx:6-14](), [app/chat.go:41-58](), [internal/agent/agent.go:152-185]()

---

## 2. AI & Agent Terms

### MCP (Model Context Protocol) Tools
Goink implements a local version of MCP to allow the AI to interact with the novel's data.
*   **Registry**: The central hub where all tools are registered and dispatched. [internal/mcp_tools/base.go:142-146]().
*   **ToolContext**: A struct injected into every tool execution providing access to the DB, Search Service, and Sub-Agent runners. [internal/mcp_tools/base.go:50-63]().
*   **InjectMessage**: A mechanism for tools to insert hidden `system` or `user` messages back into the LLM context after execution. [internal/mcp_tools/base.go:102-105]().

### Sub-Agents
Specialized agent loops triggered by the Main Agent to perform specific cognitive tasks.
*   **MemoryAgent**: Responsible for analyzing the current turn and updating the long-term memory (entities/world-building). [internal/agent/agent.go:145-145]().
*   **ReviewAgent**: Used to critique or verify content generated by the Main Agent. [internal/agent/agent.go:142-143]().

### Context Compression
A process that summarizes older parts of a conversation to fit within the LLM's `ContextWindow` while preserving essential narrative state.
*   **ActiveVersion**: An integer in the `Session` that increments after a compression event. Messages are filtered by this version to provide a "clean" window to the LLM. [app/chat.go:114-114]().
*   **CompressionPhase**: Tracks whether the agent is currently summarizing (`compressing`) or has finished (`done`). [frontend/src/components/chat/types.ts:65-66]().

---

## 3. Storage & Infrastructure

### Version Control (Git)
Goink uses Git not just for files, but as a transaction log for the entire novel.
*   **Auto-Commit**: The system automatically commits changes at two points: `commitUserChanges` (before AI starts) and `commitAIChanges` (after AI finishes). [app/chat.go:81-82]().
*   **Operation Log**: A specialized table in SQLite used to track atomic entity changes, enabling "Undo" functionality for AI tool executions.

### Vector Search & RAG
*   **sqlite-vec**: The SQLite extension used for storing and querying vector embeddings.
*   **RefreshQueue**: An asynchronous task queue that rebuilds the semantic index when novel content changes.
*   **MMR (Maximal Marginal Relevance)**: A reranking algorithm used to ensure search results are both relevant and diverse.

**Diagram: Search Service Architecture**
```mermaid
graph LR
    subgraph "search.Service (Facade)"
        SS["internal/search/service.go"]
    end

    subgraph "Search Providers"
        SQL["Entity Search (SQLite GORM)"]
        RAG["Semantic Search (sqlite-vec)"]
        Mem["In-Memory Content Cache"]
    end

    SS --> SQL
    SS --> RAG
    SS --> Mem

    subgraph "Code Entities"
        RAG_E["internal/rag/vector_store.go"]
        REFRESH["internal/rag/refresh_queue.go"]
    end
    
    RAG -.-> RAG_E
    RAG_E --> REFRESH
```
Sources: [internal/agent/agent.go:37-37](), [internal/mcp_tools/base.go:60-60]()

---

## 4. Frontend State & UI Patterns

### Zustand Stores
The frontend uses Zustand for reactive global state management.
*   **useNovelStore**: Manages the `activeNovelId` and novel-related dialog states. [frontend/src/views/WorkspaceView.tsx:92-97]().
*   **usePanelStore**: Controls the workspace layout, including which sidebars and content tabs are visible. [frontend/src/views/WorkspaceView.tsx:106-111]().
*   **useFocusStore**: Manages the "Focus" state, allowing the system to highlight specific entities (e.g., a character) across different views. [frontend/src/views/WorkspaceView.tsx:114-114]().

### TanStack Query Keys
Goink follows a strict naming convention for query keys to ensure cache consistency.
*   **novelKeys.all**: `["novels"]`. Used to invalidate all novel lists. [frontend/src/lib/queryKeys.ts:5-8]().
*   **contentKeys.detail**: `["content", novelId, filePath]`. Used for caching the text content of chapters or files. [frontend/src/lib/queryKeys.ts:18-21]().

### Workspace Components
*   **ActivityBar**: The leftmost vertical bar for high-level navigation (Bookshelf, Chapters, Characters). [frontend/src/views/WorkspaceView.tsx:11-11]().
*   **ContentPanel**: The central tabbed area where editors and viewers reside. [frontend/src/views/WorkspaceView.tsx:15-17]().
*   **ChatPanel**: The right-hand AI interaction interface. [frontend/src/views/WorkspaceView.tsx:28-28]().

---

## 5. Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CGo** | Go's mechanism for calling C code, used here for SQLite and ONNX Runtime. | [.github/workflows/release.yml:34-39]() |
| **ONNX** | Open Neural Network Exchange, used for running the embedding models locally. | [.github/workflows/release.yml:46-46]() |
| **Wails** | The framework used to build the cross-platform desktop app using Go and Webview. | [app/chat.go:10-10]() |
| **StaleTime** | A TanStack Query configuration determining how long data is considered "fresh". | [frontend/src/views/WorkspaceView.tsx:86-87]() |
| **Backoff** | The delay strategy used when retrying failed LLM API calls. | [frontend/src/components/chat/types.ts:36-36]() |
| **i18n** | Internationalization system (Goink supports English and Chinese). | [frontend/src/i18n/locales/zh-CN.json:1-1]() |

Sources: [frontend/src/views/WorkspaceView.tsx:1-143](), [frontend/src/components/chat/ChatPanel.tsx:1-188](), [internal/agent/agent.go:1-215](), [app/chat.go:1-240](), [internal/mcp_tools/base.go:1-238](), [frontend/src/lib/queryKeys.ts:1-184](), [frontend/src/components/chat/types.ts:1-230](), [frontend/src/lib/queryErrorToast.ts:1-92]().