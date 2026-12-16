# Page: Denova Overview

# Denova Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- README.en.md
- README.md
- docs/tests/large-change-regression-checklist.md
- npm/package.json
- web/package.json
- web/src/App.tsx
- web/src/components/workbench/ModeRouter.tsx
- web/src/components/workbench/WorkbenchShell.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/i18n/locales/en-US/workbench.ts
- web/src/i18n/locales/zh-CN/workbench.ts

</details>



Denova is an AI creative platform designed for long-form novel writing and interactive role-playing games (RPG). It integrates a professional writing IDE, an interactive story engine, structured lore management, and autonomous Agent workflows into a single project-centric workspace [README.md:6-7]().

The system is built to handle the complexities of long-term creative projects by maintaining durable context through structured lore, version control, and specialized Agent tools [README.en.md:50-52]().

## Core Architecture

Denova follows a client-server architecture. The backend is a Go-based service providing the Agent execution engine, filesystem management, and story orchestration. The frontend is a React application that provides a high-performance workbench for different creative modes [README.md:100-115]().

### System Concept Bridge

The following diagram maps high-level functional areas to their primary code entry points and data structures.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "User Interface (React)"
        [App.tsx] --> [WorkbenchShell.tsx]
        [WorkbenchShell.tsx] --> [ModeRouter.tsx]
        [ModeRouter.tsx] --> IDE["Writing Mode (IDE)"]
        [ModeRouter.tsx] --> Game["Game Mode (Interactive)"]
        [ModeRouter.tsx] --> Chat["Agent Chat Workspace"]
    end

    subgraph "Backend Services (Go)"
        API["Hertz API Routes"] --> AgentCore["Agent Core (agent module)"]
        API --> Workspace["Workspace & File Service"]
        API --> Director["Story Director"]
        Workspace --> Git["Git-backed Versioning"]
    end

    [ModeRouter.tsx] -- "SSE/JSON API" --> API
```
Sources: [web/src/App.tsx:69-146](), [web/src/components/workbench/ModeRouter.tsx:52-163](), [web/src/components/workbench/WorkbenchShell.tsx:113-146](), [README.md:54-64]()

## Key Operating Modes

Denova operates primarily through two specialized workbenches, coordinated by the `ModeRouter` [web/src/components/workbench/ModeRouter.tsx:52-55]().

| Mode | Purpose | Core Components |
|:---|:---|:---|
| **Writing Mode** | Professional fiction production, chapter management, and AI-assisted editing. | `WritingSidebar`, `MarkdownEditor`, `ChangeReview` |
| **Game Mode** | Interactive narrative, branching stories, and turn-based RPG mechanics. | `InteractiveLayout`, `StoryDirector`, `ActorState` |
| **Agent Workspace** | General-purpose autonomous task execution and project-wide chat. | `AgentChatWorkbenchRoute`, `AgentPanel` |

For details on setting up and running these modes, see [Getting Started & Installation](#1.1).

Sources: [web/src/components/workbench/ModeRouter.tsx:30-40](), [README.md:66-75](), [CHANGELOG.md:17-18]()

## Major Subsystems

### 1. Agent Execution Engine
The `agent` core is provider-neutral, supporting protocols like OpenAI Chat Completions, Anthropic Messages, and custom adapters [CHANGELOG.md:27-28](). It manages the `Agent` → `Session` → `Run` lifecycle and executes tools ranging from filesystem access to web search [README.md:57-59]().

### 2. Workbench & Layout System
The `WorkbenchShell` provides a persistent UI framework including the activity bar, sidebar, and a stable portal system for UI consistency [web/src/components/workbench/WorkbenchShell.tsx:158-162](). It manages the visibility of panels like `Lore`, `Versions`, and `Trajectory` [web/src/components/workbench/WorkbenchShell.tsx:68-79]().

### 3. Change Management & Review
All Agent modifications are tracked via `WorkspaceChangeGroup`. Users can review diffs, provide feedback, or perform atomic undos using the `AgentChangeSummaryCard` [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:29-30]().

**Agent Change Flow**
```mermaid
graph LR
    [AgentRun] --> [WorkspaceChangeGroup]
    [WorkspaceChangeGroup] --> Card["AgentChangeSummaryCard"]
    Card --> Review["ReviewDiffEditor"]
    Card --> Undo["undoProjectChangeGroup"]
```
Sources: [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:73-85](), [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:93-99]()

### 4. Project & Lore Domain
Denova uses a project-ID-based structure. Durable assets like characters, world-building rules, and narrative styles are stored in the `Lore` library, which serves as a structured context source for both Writing and Game modes [README.en.md:59-61]().

## Deeper Exploration

- **[Getting Started & Installation](#1.1)**: Instructions for binary installation, source builds, and initial configuration.
- **[Project Conventions & Contribution Guide](#1.2)**: Technical standards, `AGENTS.md` protocols, and development workflows.

Sources: [CHANGELOG.md:37-38](), [README.md:86-109]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- CHANGELOG.md
- README.en.md
- README.md
- cmd/denova/main.go
- cmd/denova/main_test.go
- internal/api/handler_lore_classification_test.go
- internal/api/server.go
- internal/app/image/interactive_test.go
- npm/.gitignore
- npm/package.json
- scripts/bootstrap.sh
- scripts/build-github-release.sh
- scripts/build-npm-package.mjs
- scripts/install.sh
- scripts/install_test.sh
- scripts/restart-backend.sh
- scripts/restart-dev.ps1
- web/package.json

</details>



This page provides technical details on installing, configuring, and running Denova locally. It covers the system's entry points, environment variables, build scripts, and the lifecycle of a local deployment.

## Installation Methods

Denova supports multiple installation paths depending on the target environment and user role (creator vs. developer).

### 1. One-Command Installer (macOS / Linux)
The primary installation method for Unix-like systems is a shell script that automates platform detection, binary downloading, and launcher creation.

*   **Platform Detection**: Uses `uname -s` and `uname -m` to resolve the OS (`darwin`, `linux`) and architecture (`arm64`, `x64`) [scripts/install.sh:94-108]().
*   **Verification**: Downloads `checksums.txt` from GitHub Releases and performs SHA-256 validation on the downloaded archive [scripts/install.sh:218-226]().
*   **Launcher**: Creates a shell script at `~/.local/bin/denova` that exports `DENOVA_DIR` and executes the binary [scripts/install.sh:147-161]().
*   **Managed Marker**: Places a `.installed-by-denova-install-sh` file in the installation directory to identify the installation as managed for future updates [scripts/install.sh:7-8]().

### 2. Manual Binary Installation
Users can manually download release archives (tar.gz for Unix, zip for Windows) from GitHub.
*   **Windows**: Requires running `denova.exe` directly [README.md:96-97]().
*   **Dependencies**: Release packages include a pre-compiled `ripgrep` binary, which is prioritized by the `grep` tool [README.md:98-99]().

### 3. NPM Package
Denova is distributed as a scoped NPM package `@alfredxw/denova`.
*   **Entry Point**: The package defines a binary entry point at `./bin/denova.js` [npm/package.json:6-8]().
*   **Engines**: Requires Node.js version 18 or higher [npm/package.json:25-27]().

## Configuration System

Denova uses a layered configuration model where settings are merged in a specific order of priority.

| Priority | Source | Description |
| :--- | :--- | :--- |
| 1 (Lowest) | Internal Defaults | Hardcoded values within the Go source. |
| 2 | Global `config.toml` | Found in the application root. |
| 3 | User/Workspace Config | Found in `.denova/config.toml`. |
| 4 (Highest) | Environment Variables | Variables prefixed with `DENOVA_` or legacy `NOVA_`. |

### Key Environment Variables
| Variable | Description |
| :--- | :--- |
| `DENOVA_WORKSPACE` | Path to the active project directory [cmd/denova/main.go:82-85](). |
| `DENOVA_DIR` | Path to the Denova data directory (defaults to `./.denova`) [README.md:141-141](). |
| `DENOVA_BACKEND_PORT` | Port for the Go Hertz server (default: 8080) [cmd/denova/main.go:223-228](). |
| `DENOVA_FRONTEND_PORT`| Port for the Vite dev server (default: 5173) [cmd/denova/main.go:230-235](). |

**Sources:** [README.md:122-154](), [cmd/denova/main.go:37-46](), [scripts/bootstrap.sh:106-110]()

## Running Locally

### Binary Entrypoint (`cmd/denova`)
The `main.go` file in `cmd/denova` is the entry point for the application. It initializes the logging system, reserves network ports, and bootstraps the `app.Application` instance.

**Execution Flow:**
1.  **Flag Parsing**: Parses `--workspace`, `--port`, `--dev`, and `--dev-mode` [cmd/denova/main.go:40-46]().
2.  **Logging**: Initializes structured logging via `observability.ConfigureStructuredLogging` [cmd/denova/main.go:53-56]().
3.  **Port Reservation**: Uses `reserveBackendListener` to atomically claim the HTTP port before the server starts to prevent race conditions [cmd/denova/main.go:59-64]().
4.  **Application Setup**: Calls `app.New(ctx, cfg)` to initialize the agent core, workspace services, and image adapters [cmd/denova/main.go:92-96]().
5.  **Server Start**: Initializes `api.NewServerWithListener` and calls `srv.Run()` [cmd/denova/main.go:100-139]().

### Development Mode
When the `--dev` flag is passed, Denova starts the Vite development server in the background alongside the Go backend.

*   **Vite Integration**: The backend spawns `pnpm dev` in the `./web` directory [cmd/denova/main.go:183-203]().
*   **Environment Propagation**: Ports are passed to the frontend via `DENOVA_BACKEND_PORT` and `DENOVA_FRONTEND_PORT` env vars to configure the Vite proxy [cmd/denova/main.go:205-209]().
*   **Diagnostics**: The `--dev-mode` flag enables additional diagnostics and trace content capture for the agent execution engine [cmd/denova/main.go:48-51]().

**Sources:** [cmd/denova/main.go:26-155](), [README.md:180-205]()

## Build & Development Pipeline

### System Dependencies
*   **Go**: 1.26.6+ [README.md:102-102]().
*   **Node.js**: 20+ and **pnpm** [README.md:102-102]().
*   **ripgrep**: Must be available in `PATH` for development [README.md:102-102]().

### Developer Entrypoints (Code to System Space)

The following diagram maps developer scripts to the underlying system components they manage.

```mermaid
graph TD
    subgraph "CLI Scripts"
        B_SH["scripts/bootstrap.sh"]
        RB_SH["scripts/restart-backend.sh"]
        RD_PS1["scripts/restart-dev.ps1"]
    end

    subgraph "Backend (Go)"
        MAIN["cmd/denova/main.go"]
        APP["internal/app.New"]
        API["internal/api.Server"]
    end

    subgraph "Frontend (React/Vite)"
        VITE["vite dev server"]
        PNPM["pnpm --dir web build"]
    end

    B_SH -- "spawns" --> MAIN
    B_SH -- "spawns" --> VITE
    RD_PS1 -- "kills/starts" --> MAIN
    MAIN -- "initializes" --> APP
    MAIN -- "mounts" --> API
    API -- "proxies (dev mode)" --> VITE
```
**Sources:** [scripts/bootstrap.sh:199-253](), [scripts/restart-dev.ps1:168-180](), [cmd/denova/main.go:122-126]()

### Build Process
The `scripts/build-github-release.sh` script handles the production build pipeline:
1.  **Validation**: Checks that `package.json` versions match the Git tag and that `CHANGELOG.md` is updated [scripts/build-github-release.sh:68-89]().
2.  **Frontend Build**: Executes `pnpm --dir web build` [scripts/build-github-release.sh:177-177]().
3.  **Cross-Compilation**: Uses `go build` with `GOOS` and `GOARCH` targets for Darwin, Linux, and Windows [scripts/build-github-release.sh:180-192]().
4.  **Asset Bundling**: Copies `web/dist`, `skills`, and configuration files into the platform-specific directory [scripts/build-github-release.sh:202-208]().

### Windows Development Helper
`scripts/restart-dev.ps1` provides a native PowerShell utility for Windows developers to manage the development lifecycle.
*   **Process Management**: It takes a snapshot of running processes using `Win32_Process` to identify and kill existing `go.exe` (running Denova) and `node.exe` (Vite) instances associated with the repository [scripts/restart-dev.ps1:13-57]().
*   **State Persistence**: Records the PID and repository root in a JSON file within the `log/` directory to ensure clean restarts [scripts/restart-dev.ps1:181-187]().

**Sources:** [scripts/restart-dev.ps1:1-203](), [scripts/build-github-release.sh:1-239]()

## Installation Lifecycle Diagram

This diagram bridges the natural language "Installation" concept to the code entities involved in the setup process.

```mermaid
sequenceDiagram
    participant U as User
    participant S as scripts/install.sh
    participant GH as GitHub Releases
    participant B as cmd/denova/main.go
    participant C as internal/app/app.go

    U->>S: Run install script
    S->>GH: Fetch latest version & checksums
    S->>GH: Download denova-${PLATFORM}.tar.gz
    S->>S: sha256_file() validation
    S->>S: write_launcher() to ~/.local/bin
    U->>B: Execute "denova" launcher
    B->>B: config.Load()
    B->>C: app.New(ctx, cfg)
    C-->>B: Application Ready
    B->>B: openBrowser(url)
```
**Sources:** [scripts/install.sh:216-226](), [scripts/install.sh:147-161](), [cmd/denova/main.go:37-97](), [cmd/denova/main.go:167-180]()

---

# Page: Project Conventions & Contribution Guide

# Project Conventions & Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- .gitignore
- AGENTS.md
- docs/tests/large-change-regression-checklist.md
- internal/api/handlers/handler_skills.go
- internal/app/image/interactive_test.go
- npm/.gitignore
- scripts/build-github-release.sh
- scripts/build-npm-package.mjs
- scripts/install.sh
- scripts/install_test.sh
- web/src/features/agents/AgentsView.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



This document defines the engineering standards, coding conventions, and contribution workflows for the Denova project. It ensures consistency across the Go backend and React frontend while maintaining high standards for agent interaction and system stability.

## Core Principles & Scope

Denova is an AI-powered creative tool designed for long-term maintainability and high-quality user experience. The following principles govern all development:

*   **Product-Led Development**: Never trade a working product for unfinished complexity. Grow the system in layers [AGENTS.md:27-27]().
*   **Minimalism & Reuse**: Prefer established libraries (e.g., `shadcn/ui`, `tiptap`) over custom implementations [AGENTS.md:13-13](). Use existing abstractions like `Skills` or `Tools` before creating new ones [AGENTS.md:14-14]().
*   **Dual-Language UI**: All user-facing interactions must support both Chinese and English [AGENTS.md:20-20]().
*   **English-Only Agent Context**: All content visible to the LLM (prompts, tool descriptions, schemas) must be in English only [AGENTS.md:21-21]().

**Sources:** [AGENTS.md:13-27]()

---

## Coding Standards

### Backend (Go)
*   **Safety**: Every goroutine must include a `recover` block to prevent service crashes [AGENTS.md:42-42]().
*   **Decoupling**: Packages must follow high-cohesion, low-coupling principles. Avoid large packages; split files if they exceed 800 lines [AGENTS.md:44-46]().
*   **Error Handling**: Logs and errors should be in English. Use the `message`/`error` enum system in the frontend for localized display [AGENTS.md:45-45]().
*   **Timeouts**: Do not hardcode timeouts for LLM operations. Use configurable settings for safety against infinite loops [AGENTS.md:53-53]().

### Frontend (React/TypeScript)
*   **Layout**: Use adaptive layouts instead of fixed widths to support various screen sizes [AGENTS.md:65-65]().
*   **Interaction**: List expansion should toggle on the entire parent item, not just a small arrow icon [AGENTS.md:66-66]().
*   **Consistency**: Shared menus must not automatically switch modes (e.g., between Writing and Game mode). Mode switching is an explicit user action [AGENTS.md:35-35]().

**Sources:** [AGENTS.md:35-66]()

---

## Agent Conventions (AGENTS.md)

The `AGENTS.md` file serves as the primary contract for agent-related development.

### Context & Prompt Engineering
*   **Cache Efficiency**: Changes to model context must prioritize prefix matching to improve cache hit rates [AGENTS.md:23-23]().
*   **Neutrality**: Content visible to models must be product-neutral and not mention specific brands or CLI tools [AGENTS.md:22-22]().
*   **Robustness**: Tool schemas must handle partial successes/failures and be tolerant of minor agent errors to avoid expensive retries [AGENTS.md:19-19]().

### Data Flow: Agent Change Management
When an agent modifies files, it follows a structured review pipeline to protect user data.

**Agent Change Data Flow**
```mermaid
graph TD
    subgraph "Agent Execution"
        A["Agent Run"] -->|Generates| B["WorkspaceChangeSet"]
    end
    
    subgraph "Backend Processing"
        B -->|Grouped by| C["WorkspaceChangeGroup"]
        C -->|Stored in| D["internal/workspace/change"]
    end
    
    subgraph "Frontend Review"
        E["AgentChangeSummaryCard.tsx"] -->|Queries| F["getProjectChangeGroup"]
        F -->|Displays| G["ReviewDiffEditor"]
        G -->|User Action| H{"Apply / Undo"}
    end
    
    H -->|Undo| I["undoProjectChangeGroup"]
    I -->|Refreshes| E
```
**Sources:** [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:7-12](), [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:73-90]()

---

## Contribution & PR Guidelines

### Commit Policy
*   **Language**: Pull Request titles and Commit messages must be in English [AGENTS.md:38-38]().
*   **Changelog**: The `CHANGELOG.md` "Unreleased" section tracks major features and breaking changes relative to the last release [AGENTS.md:10-10]().

### Verification Checklist
Before submitting a PR, developers must run the following validation suite:

| Step | Command | Purpose |
| :--- | :--- | :--- |
| **Lint** | `git diff --check` | Check for trailing whitespace/conflicts |
| **Backend** | `go test ./...` | Run Go unit and integration tests |
| **Frontend** | `pnpm --dir web test` | Run Vitest suite |
| **i18n** | `pnpm --dir web check:i18n` | Validate translation key parity |
| **Build** | `./scripts/build.sh` | Verify cross-platform compilation |

**Sources:** [docs/tests/large-change-regression-checklist.md:85-100](), [.github/workflows/ci.yml:50-101]()

---

## Build & Release Infrastructure

The project uses GitHub Actions for CI/CD, producing binaries for macOS, Linux, and Windows.

**Release Pipeline**
```mermaid
graph LR
    subgraph "CI Workflow (.github/workflows/ci.yml)"
        A["Push/PR"] --> B["Go Test/Vet"]
        B --> C["pnpm Build"]
        C --> D["Installer Test"]
    end
    
    subgraph "Release Workflow (scripts/build-github-release.sh)"
        E["Git Tag v*"] --> F["Cross-Compile Go"]
        F --> G["Package Assets (web/dist, skills)"]
        G --> H["Generate checksums.txt"]
        H --> I["GitHub Release"]
    end
```

### Key Build Artifacts
*   **`denova`**: The main application binary [scripts/build-github-release.sh:189-189]().
*   **`denova-updater`**: Handles in-app updates [scripts/build-github-release.sh:191-191]().
*   **`install.sh`**: One-command installation script for Unix systems [scripts/install.sh:1-5]().

**Sources:** [.github/workflows/ci.yml:13-101](), [scripts/build-github-release.sh:180-228](), [scripts/install.sh:129-141]()

---

# Page: Frontend Application Architecture

# Frontend Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/App.tsx
- web/src/components/Chat/AgentMessageItem.tsx
- web/src/components/workbench/ModeRouter.test.tsx
- web/src/components/workbench/ModeRouter.tsx
- web/src/components/workbench/WorkbenchShell.tsx
- web/src/components/workbench/WritingMainRoute.tsx
- web/src/i18n/locales/en-US/workbench.ts
- web/src/i18n/locales/zh-CN/workbench.ts

</details>



The Denova frontend is a React application built with Vite, designed as a multi-mode workbench for creative writing and interactive narrative design. It utilizes a centralized shell architecture that manages complex layouts, mode switching, and persistent UI states.

## Core Bootstrapping & Global State

The application entry point is `App.tsx`, which orchestrates the global state, settings initialization, and the primary layout shell. It manages high-level concerns such as theme application, font settings, and workspace switching [web/src/App.tsx:69-122]().

### Global Orchestration
*   **Workspace Management**: Handles switching between different book projects and local directories [web/src/App.tsx:8-11]().
*   **Settings Layering**: Fetches and applies global, user, and project-level settings [web/src/App.tsx:4-5]().
*   **Auto-save & Conflict Recovery**: Monitors file changes and manages the autosave lifecycle, including conflict resolution [web/src/App.tsx:50-53]().

### State Management
The frontend relies on `Zustand` for global UI state (via `useWorkspaceStore`) and specialized feature stores (like `useInteractiveStore` for game mode) [web/src/App.tsx:14-15]().

Sources: [web/src/App.tsx:1-122](), [web/src/stores/workspace-store.ts]()

## Workbench Shell & Layout System

The `WorkbenchShell` serves as the primary UI framework, providing a consistent container for all application modes. It implements a flexible, resizable panel system using `react-resizable-panels` [web/src/components/workbench/WorkbenchShell.tsx:8-9]().

*   **Activity Bar**: A vertical navigation strip (collapsible or expanded) that allows users to switch between major functional areas like Writing, Agent Chat, and Settings [web/src/components/workbench/WorkbenchShell.tsx:90-97]().
*   **Stable Portals**: Uses a custom `StablePortalSlot` system to ensure that heavy UI components (like the LLM chat or editor) remain mounted and preserve state during layout transitions [web/src/components/workbench/WorkbenchShell.tsx:13-16]().
*   **Responsive Design**: Automatically switches to a `WorkspaceMobileLayout` when a mobile viewport is detected [web/src/components/workbench/WorkbenchShell.tsx:148-150]().

For details, see [Workbench Shell & Layout System](#2.1).

Sources: [web/src/components/workbench/WorkbenchShell.tsx:1-162]()

## Mode Routing & Navigation

The `ModeRouter` is the functional heart of the UI, determining which "Mode" is currently active and how data flows between the sidebar, main stage, and right-hand panels [web/src/components/workbench/ModeRouter.tsx:52-163]().

### System Mode Mapping

| Mode | Component | Primary Purpose |
| :--- | :--- | :--- |
| `ide` | `WritingMainRoute` | Standard Markdown writing with chapter management. |
| `interactive` | `InteractiveLayout` | Turn-based story generation and game-like interaction. |
| `agentchat` | `AgentChatWorkbenchRoute` | Dedicated workspace for deep agent interaction. |

### Component Hierarchy
The following diagram illustrates how the frontend components map to logical application spaces.

**Frontend Component Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Interaction"]
        Mode["Application Mode"]
    end

    subgraph "Code Entity Space (React)"
        App["App.tsx"]
        Shell["WorkbenchShell.tsx"]
        Router["ModeRouter.tsx"]
        
        Writing["WritingMainRoute.tsx"]
        Game["InteractiveLayout.tsx"]
        Chat["AgentChatWorkbenchRoute.tsx"]
        
        Tabs["TabController.tsx"]
        Editor["MarkdownEditor.tsx"]
    end

    User --> App
    App --> Shell
    Shell --> Router
    Router -- "mode === 'ide'" --> Writing
    Router -- "mode === 'interactive'" --> Game
    Router -- "mode === 'agentchat'" --> Chat
    
    Writing --> Tabs
    Writing --> Editor
```
Sources: [web/src/components/workbench/ModeRouter.tsx:32-163](), [web/src/components/workbench/WritingMainRoute.tsx:132-167]()

## Major UI Subsystems

### Writing Mode (IDE)
The IDE mode is centered around the `WritingMainRoute`, which combines a `TabController` for file management and a `MarkdownEditor` (based on TipTap) for content creation [web/src/components/workbench/WritingMainRoute.tsx:142-171]().
For details, see [Writing Mode (IDE)](#2.2).

### Chat & Agent Panel
The `AgentPanel` is a persistent right-hand panel that facilitates communication with the writing assistant. It handles streaming messages, tool execution cards, and human-in-the-loop approvals [web/src/components/Chat/AgentMessageItem.tsx:32-84]().
For details, see [Chat & Agent Panel UI](#2.3).

### Agent Chat Workspace
The `AgentChatWorkbenchRoute` provides a full-screen view for managing multiple agent sessions, viewing project navigation, and accessing historical trajectories [web/src/components/workbench/AgentChatWorkbenchRoute.tsx]().
For details, see [Agent Chat Workspace](#2.4).

### Settings & Configuration
The settings system uses a layered approach, allowing users to override global defaults at the project level. The `SettingsView` manages model profiles, API keys, and typography [web/src/components/workbench/ModeRouter.tsx:178-185]().
For details, see [Settings & Configuration UI](#2.5).

### Home View & Book Management
The entry point for book selection and workspace management, including tools for importing character cards and managing the local book library [web/src/App.tsx:90-98]().
For details, see [Home View & Book Management](#2.6).

## Internationalization (i18n)
Denova supports a bilingual UI (English/Chinese). The workbench utilizes a modular i18n structure where keys are grouped by functional area (e.g., `workbench.activity.writing`) [web/src/i18n/locales/en-US/workbench.ts:17](), [web/src/i18n/locales/zh-CN/workbench.ts:17]().

Sources: [web/src/i18n/locales/en-US/workbench.ts:1-56](), [web/src/i18n/locales/zh-CN/workbench.ts:1-56]()

---

# Page: Workbench Shell & Layout System

# Workbench Shell & Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/project/registry.go
- internal/project/registry_migration.go
- internal/project/registry_migration_test.go
- web/src/App.tsx
- web/src/components/Chat/AgentChatPane.test.tsx
- web/src/components/Chat/AgentChatPane.tsx
- web/src/components/layout/adaptive-surface.test.tsx
- web/src/components/layout/adaptive-surface.tsx
- web/src/components/layout/panel-motion.test.tsx
- web/src/components/layout/panel-motion.tsx
- web/src/components/layout/use-persisted-panel-layout.test.tsx
- web/src/components/layout/use-persisted-panel-layout.ts
- web/src/components/layout/workspace-layout.tsx
- web/src/components/workbench/ModeRouter.tsx
- web/src/components/workbench/TabController.test.tsx
- web/src/components/workbench/TabController.tsx
- web/src/components/workbench/WorkbenchShell.tsx
- web/src/components/workbench/WorkbenchTabDrag.tsx
- web/src/components/workbench/WorkbenchTabStrip.tsx
- web/src/components/workbench/outline/ChapterOutline.test.tsx
- web/src/components/workbench/outline/ChapterOutline.tsx
- web/src/components/workbench/outline/ChapterOutlineItem.tsx
- web/src/components/workbench/outline/ChapterOutlineList.tsx
- web/src/components/workbench/outline/OutlineFileActions.tsx
- web/src/features/agent-chat/AgentChatTabBar.tsx
- web/src/features/agent-chat/AgentChatWorkspaceSurface.tsx
- web/src/features/motion/motion-tokens.ts
- web/src/features/writing/ProjectWritingSurface.tsx
- web/src/i18n/locales/en-US/workbench.ts
- web/src/i18n/locales/zh-CN/workbench.ts

</details>



The Workbench Shell is the primary architectural container for the Denova frontend. It provides a multi-panel, resizable environment that adapts to different application modes (Writing, Interactive, Agent Chat) and device form factors. It orchestrates the activity bar, sidebar navigation, document tabs, and the stable portal system for high-performance rendering.

## WorkbenchShell & Activity Bar

The `WorkbenchShell` is the top-level layout component defined in [web/src/components/workbench/WorkbenchShell.tsx:113-146](). It manages the distribution of space between the navigation controls, sidebars, and the main editing area.

### Activity Bar Orchestration
The Activity Bar serves as the primary navigation hub. It supports:
*   **Mode-Specific Ordering**: Activity items are scoped by `ActivityOrderScope` ('ide' or 'interactive') and persisted separately [web/src/components/workbench/WorkbenchShell.tsx:81-91]().
*   **Drag-and-Drop Reordering**: Users can reorder navigation items using `@dnd-kit/core` [web/src/components/workbench/WorkbenchShell.tsx:163-172]().
*   **Dynamic Width**: The bar supports collapsing to 64px or expanding up to 280px, with width preferences persisted in `localStorage` [web/src/components/workbench/WorkbenchShell.tsx:93-98]().

### Layout Presentation Modes
The shell supports three `WorkbenchPresentedLayout` variants [web/src/components/workbench/WorkbenchShell.tsx:31-31]():
1.  **writing**: Optimized for the IDE experience.
2.  **interactive**: Optimized for the Game/Director experience.
3.  **full**: A maximized view for specific tools.

### Natural Language to Code Entity Mapping: Shell Components

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Main Layout Container | `WorkbenchShell` | [web/src/components/workbench/WorkbenchShell.tsx:113]() |
| Resizable Panels | `PanelMotionGroup`, `CollapsibleResizablePanel` | [web/src/components/layout/panel-motion.tsx:23,103]() |
| Mobile Navigation | `WorkspaceMobileLayout` | [web/src/components/layout/workspace-mobile-layout.tsx]() |
| Mode Switching Logic | `ModeRouter` | [web/src/components/workbench/ModeRouter.tsx:52]() |
| Portal Management | `createStablePortalHost`, `StablePortalSlot` | [web/src/components/layout/stable-portal-slot.tsx:13]() |

**Sources:** [web/src/components/workbench/WorkbenchShell.tsx:31-172](), [web/src/components/layout/panel-motion.tsx:23-118](), [web/src/components/workbench/ModeRouter.tsx:52-163]()

## Resizable Panels & Motion System

Denova uses a custom wrapper around `react-resizable-panels` to handle high-performance UI transitions.

### PanelMotionGroup
Monaco and TipTap editors are sensitive to frequent DOM mutations. The `PanelMotionGroup` [web/src/components/layout/panel-motion.tsx:23]() solves this by capturing resize state at the interaction boundary. It uses a `data-nova-panel-resizing` attribute to disable CSS flex transitions globally during a drag operation, preventing layout thrashing [web/src/components/layout/panel-motion.tsx:47-50]().

### CollapsibleResizablePanel
This component allows panels to stay mounted even when collapsed, preserving their internal state (e.g., scroll position in the chapter outline).
*   **Initial Size**: Uses `initialExpandSize` for first-time mounting [web/src/components/layout/panel-motion.tsx:89]().
*   **Restoration**: The `restorationKey` allows the panel to reset its cached width when switching between different layout contexts (e.g., switching from Writing Mode to Agent Chat) [web/src/components/layout/panel-motion.tsx:90-91]().

**Sources:** [web/src/components/layout/panel-motion.tsx:23-162]()

## Tab Controller & Persistence

The `TabController` manages the lifecycle of document tabs, including files and specialized tools like the Lore database.

### Tab Lifecycle & LRU Eviction
To prevent UI clutter, Denova enforces a tab limit. When a new tab exceeds the limit, the system identifies a "victim" using a Least Recently Used (LRU) strategy, excluding pinned tabs [web/src/components/workbench/TabController.tsx:41-54]().

### Persistence Model
Tabs are persisted per workspace in `localStorage` using specific prefixes:
*   `nova.layout.tabs:[workspace_id]` [web/src/components/workbench/TabController.tsx:22]()
*   `nova.layout.activeTab:[workspace_id]` [web/src/components/workbench/TabController.tsx:23]()

### Implementation Diagram: Tab Data Flow

```mermaid
graph TD
    subgraph "Storage Space"
        LS["localStorage (nova.layout.tabs:*)"]
    end

    subgraph "Code Entity Space: TabController.tsx"
        RTF["readTabsFor(workspace)"]
        PTF["persistTabsFor(workspace, tabs)"]
        ETL["enforceTabLimit(tabs, max, activations)"]
        DDT["dedupeTabs(tabs)"]
        ORT["orderTabs(tabs)"]
    end

    subgraph "UI Space"
        WTS["WorkbenchTabStrip"]
        WBT["WorkbenchTab"]
        TC["TabController Component"]
    end

    LS --> RTF
    RTF --> DDT
    DDT --> ORT
    ORT --> TC
    TC --> ETL
    ETL --> PTF
    PTF --> LS
    TC --> WTS
    WTS --> WBT
```

**Sources:** [web/src/components/workbench/TabController.tsx:22-107, 149-161]()

## Stable Portal System

To maintain performance during heavy LLM streaming or complex editor interactions, Denova utilizes a "Stable Portal" system.

*   **Main Content Host**: The `WorkbenchShell` creates a stable DOM node `mainContentHost` using `createStablePortalHost` [web/src/components/workbench/WorkbenchShell.tsx:158-162]().
*   **Rendering Boundary**: This host ensures that the primary editing surface is not unmounted or re-rendered unnecessarily when peripheral UI elements (like the activity bar or settings) change state.
*   **Session Canvas**: In the `AgentChatPane`, the `sessionCanvas` motion variants handle the transition between different chat sessions while keeping the `InputArea` (composer) mounted and stable [web/src/components/Chat/AgentChatPane.tsx:25-33]().

**Sources:** [web/src/components/workbench/WorkbenchShell.tsx:158-162](), [web/src/components/Chat/AgentChatPane.tsx:22-46](), [web/src/features/motion/motion-tokens.ts:31-42]()

## Mobile Layout

The `WorkspaceMobileLayout` provides a responsive alternative to the desktop shell.
*   **MobileNavItem**: Defines navigation targets for the mobile bottom bar or drawer [web/src/components/workbench/WorkbenchShell.tsx:12]()
*   **Adaptive Surface**: Uses `useIsMobile` hook to toggle between the `WorkbenchShell` and mobile-optimized views [web/src/components/workbench/WorkbenchShell.tsx:148]().

### Layout Entity Relationship

```mermaid
graph LR
    subgraph "WorkbenchShell (Desktop)"
        AB["ActivityBar"]
        SB["Sidebar Panel"]
        MC["Main Content (Stable Portal)"]
        RP["Right Panel"]
    end

    subgraph "Layout Utilities"
        PM["PanelMotionGroup"]
        CRP["CollapsibleResizablePanel"]
    end

    subgraph "Mobile"
        WML["WorkspaceMobileLayout"]
    end

    AB --- PM
    SB --- CRP
    MC --- PM
    RP --- CRP
    
    WorkbenchShell -- "useIsMobile" --> WML
```

**Sources:** [web/src/components/workbench/WorkbenchShell.tsx:113-162](), [web/src/components/layout/panel-motion.tsx:23-118](), [web/src/hooks/useIsMobile.ts]()

---

# Page: Writing Mode (IDE)

# Writing Mode (IDE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/components/Editor/EditorSearchBar.tsx
- web/src/components/Editor/EditorSurface.tsx
- web/src/components/Editor/MarkdownEditor.test.tsx
- web/src/components/Editor/MarkdownEditor.tsx
- web/src/components/Editor/MarkdownRichEditor.test.tsx
- web/src/components/Editor/MarkdownRichEditor.tsx
- web/src/components/Editor/editorDocument.test.ts
- web/src/components/Editor/editorDocument.ts
- web/src/components/layout/workspace-layout.tsx
- web/src/components/monaco/DenovaMonaco.test.tsx
- web/src/components/monaco/DenovaMonaco.tsx
- web/src/components/workbench/outline/ChapterOutline.test.tsx
- web/src/components/workbench/outline/ChapterOutline.tsx
- web/src/components/workbench/outline/ChapterOutlineItem.tsx
- web/src/components/workbench/outline/ChapterOutlineList.tsx
- web/src/components/workbench/outline/OutlineFileActions.tsx
- web/src/features/changes/review/ReviewDiffEditor.test.ts
- web/src/features/changes/review/ReviewDiffEditor.tsx
- web/src/features/chapters/components/chapter-diff-view.test.tsx
- web/src/features/chapters/components/chapter-diff-view.tsx
- web/src/features/files/FilesTab.test.tsx
- web/src/features/files/ProjectSourceEditor.test.tsx
- web/src/features/files/ProjectSourceEditor.tsx
- web/src/features/writing/ProjectWritingSurface.tsx
- web/src/i18n/locales/en-US/editor.ts
- web/src/i18n/locales/zh-CN/editor.ts
- web/src/test/msw/handlers.ts

</details>



The Writing Mode (IDE) is the primary workspace for content creation within Denova. It provides a specialized environment for novel writing, combining a structured chapter outline, a rich Markdown editor, and a code-level source editor for project configuration and assets.

## Editor Subsystem

Denova employs two distinct editor implementations depending on the file type and user intent: the **Markdown Editor** (rich/visual) and the **Project Source Editor** (Monaco-based).

### Markdown Editor (TipTap)
The core writing experience is powered by a customized [TipTap](https://tiptap.dev/) editor. It supports both a "Rich" visual mode and a "Source" mode for raw Markdown editing [web/src/components/Editor/MarkdownRichEditor.tsx:39-40]().

*   **Implementation**: The `MarkdownEditor` component manages the editor lifecycle, including extensions for dialogue highlighting, search, and image rendering [web/src/components/Editor/MarkdownEditor.tsx:136-142]().
*   **Data Flow**: Content changes are captured via `onUpdate` and propagated through the `onChange` prop [web/src/components/MarkdownRichEditor.tsx:164-169]().
*   **Autosave & Conflict Resolution**: The editor integrates with `useEditorDraftPersistence` to handle background saving [web/src/components/Editor/MarkdownEditor.tsx:47](). It detects external changes (e.g., from an AI agent or Git sync) and prompts the user to resolve conflicts [web/src/components/Editor/MarkdownEditor.tsx:111]().

### Project Source Editor (Monaco)
For non-Markdown files (e.g., `.ts`, `.json`, `.toml`) or large assets, the IDE switches to `ProjectSourceEditor`, which wraps Microsoft's Monaco Editor [web/src/features/files/ProjectSourceEditor.tsx:23-27]().

*   **Language Support**: Uses `projectFileLanguage` to determine syntax highlighting based on file extension [web/src/features/files/ProjectSourceEditor.tsx:128]().
*   **State Management**: To prevent React re-renders from lagging the editor, it uses `defaultValue` for initialization and updates the underlying Monaco model directly when external revisions occur [web/src/features/files/ProjectSourceEditor.tsx:112-116]().

### Writing Mode Component Interaction
The following diagram illustrates the relationship between the UI components and the underlying editor instances.

**Diagram: IDE Editor Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["Writing Surface"]
        B["Rich Text View"]
        C["Raw Source View"]
        D["Image Preview"]
    end

    subgraph "Code Entity Space (Implementation)"
        A --> E["ProjectWritingSurface"]
        E --> F["MarkdownRichEditor"]
        E --> G["ProjectSourceEditor"]
        
        F -- "mode: 'rich'" --> H["TipTap Editor"]
        F -- "mode: 'source'" --> I["RawMarkdown Extension"]
        
        G -- "kind: 'text'" --> J["DenovaMonacoEditor"]
        G -- "kind: 'image'" --> K["ProjectImagePreview"]
    end

    Sources["Sources: web/src/features/writing/ProjectWritingSurface.tsx, web/src/components/Editor/MarkdownRichEditor.tsx, web/src/features/files/ProjectSourceEditor.tsx"]
```

## Chapter Outline & Project Navigation

The `ChapterOutline` component provides a structural view of the book, organizing files into volumes and chapters [web/src/components/workbench/outline/ChapterOutline.tsx:48-66]().

*   **Windowed Rendering**: Uses `react-virtuoso` via `ChapterOutlineList` to efficiently render long lists of chapters [web/src/components/workbench/outline/ChapterOutline.tsx:8-11]().
*   **Book Settings Shortcuts**: A pinned header provides quick access to "Ideas" and "Outline" documents, which are essential for the Writing Agent's context [web/src/components/workbench/outline/ChapterOutline.tsx:6-7]().
*   **Auto-Location**: When a file is opened via search or tabs, the outline automatically scrolls to and highlights the corresponding entry [web/src/components/workbench/outline/ChapterOutline.tsx:194-198]().

## Diff View & Change Review

When AI agents suggest modifications or when viewing version history, the IDE uses a specialized diff view.

*   **ChapterDiffView**: A read-only Monaco Diff Editor configured for side-by-side or unified comparison [web/src/features/chapters/components/chapter-diff-view.tsx:13-19]().
*   **Integration**: Used in the `ReviewDiffEditor` for accepting or rejecting agent-generated changes [web/src/features/changes/review/ReviewDiffEditor.tsx]().

## Writing Agent Integration

The IDE mode is tightly coupled with the Writing Agent, which appears in the right panel of the `WorkbenchShell`.

*   **Quote Selection**: Users can select text in the `MarkdownEditor` and use the "Quote to AI" feature (Cmd+Shift+L) to send the selection to the agent panel [web/src/components/Editor/MarkdownEditor.tsx:66]().
*   **Agent Commands**: The agent can perform file operations, such as creating new chapters or updating the outline, which triggers the `onExternalConflict` or `revision` update flow in the editor [web/src/components/Editor/MarkdownEditor.tsx:77]().
*   **Illustration Generation**: The editor includes a trigger to request chapter illustrations from the agent service [web/src/components/Editor/MarkdownEditor.tsx:106]().

### Data Flow: Selection to Agent
The following diagram shows how user interactions in the editor are transmitted to the Agent subsystem.

**Diagram: Editor to Agent Selection Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant ME as MarkdownEditor
    participant AC as AgentPanel (Right Panel)
    participant API as Backend Agent API

    U->>ME: Select Text
    U->>ME: Press Cmd+Shift+L
    ME->>ME: onQuoteSelection(TextSelection)
    ME->>AC: dispatch(ADD_TO_CONTEXT)
    AC->>API: POST /api/session/messages (with quote)
    API-->>AC: SSE Stream Response
    AC-->>U: Render Agent Message
    
    Sources["Sources: web/src/components/Editor/MarkdownEditor.tsx:66-68, web/src/test/msw/handlers.ts:3-17"]
```

## Technical Details

### Key Classes & Functions
| Entity | Location | Role |
| :--- | :--- | :--- |
| `MarkdownEditor` | `web/src/components/Editor/MarkdownEditor.tsx` | Main TipTap wrapper for novel writing. |
| `ProjectSourceEditor` | `web/src/features/files/ProjectSourceEditor.tsx` | Monaco wrapper for code/config files. |
| `ChapterOutline` | `web/src/components/workbench/outline/ChapterOutline.tsx` | Tree-view navigation for book structure. |
| `ChapterDiffView` | `web/src/features/chapters/components/chapter-diff-view.tsx` | Comparison view for versioning and agent reviews. |
| `useEditorDraftPersistence` | `web/src/components/Editor/useEditorDraftPersistence.ts` | Hook managing the autosave and dirty state lifecycle. |

### Configuration Mapping
The IDE mode is identified by the `ide` agent kind in the backend and test mocks [web/src/test/msw/handlers.ts:11](). This binding dictates the prompt blocks and tools available to the agent when the Writing Mode is active [web/src/test/msw/handlers.ts:215-220]().

**Sources:**
* `web/src/components/Editor/MarkdownEditor.tsx`
* `web/src/components/Editor/MarkdownRichEditor.tsx`
* `web/src/features/files/ProjectSourceEditor.tsx`
* `web/src/components/workbench/outline/ChapterOutline.tsx`
* `web/src/features/chapters/components/chapter-diff-view.tsx`
* `web/src/test/msw/handlers.ts`

---

# Page: Chat & Agent Panel UI

# Chat & Agent Panel UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/agent_approval.go
- internal/agents/toolapproval/policy.go
- internal/agents/toolapproval/policy_test.go
- web/src/components/Chat/AgentExecutionProcess.tsx
- web/src/components/Chat/AgentMessageList.idle-scroll.test.tsx
- web/src/components/Chat/AgentMessageList.test.tsx
- web/src/components/Chat/AgentMessageList.tsx
- web/src/components/Chat/AgentPanel.test.tsx
- web/src/components/Chat/AgentPanel.tsx
- web/src/components/Chat/AgentSubAgentSessionPanel.test.tsx
- web/src/components/Chat/AgentSubAgentSessionPanel.tsx
- web/src/components/Chat/MessageItem.test.tsx
- web/src/components/Chat/MessageItem.tsx
- web/src/components/Chat/ToolApprovalCard.tsx
- web/src/components/Chat/agent-run-presentation.ts
- web/src/components/Chat/message-content.tsx
- web/src/components/Chat/message-tool.tsx
- web/src/components/Chat/useVirtuosoBottomLock.test.tsx
- web/src/components/Chat/useVirtuosoBottomLock.ts
- web/src/components/workbench/WorkbenchNoticePill.test.tsx
- web/src/components/workbench/WorkbenchNoticePill.tsx
- web/src/features/automations/AutomationTaskCatalog.tsx
- web/src/features/automations/AutomationsView.test.tsx
- web/src/features/automations/AutomationsView.tsx
- web/src/i18n/locales/en-US/automations.ts
- web/src/i18n/locales/en-US/chat.ts
- web/src/i18n/locales/zh-CN/automations.ts
- web/src/i18n/locales/zh-CN/chat.ts
- web/src/lib/agent-message-view.test.ts
- web/src/lib/agent-message-view.ts

</details>



The **Agent Panel** is the primary interface for interacting with AI agents within Denova. It manages the lifecycle of agent conversations, renders complex message types (including streaming text, tool executions, and media), and provides specialized UI for human-in-the-loop interactions.

## Architecture Overview

The UI is built around a virtualized message list that processes a stream of `AgentUIMessage` objects into a structured timeline.

### Natural Language to Code Entity Space

| Concept | Code Entity | Role |
|:---|:---|:---|
| **Panel Container** | `AgentPanel` [web/src/components/Chat/AgentPanel.tsx:77]() | Orchestrates chat, session management, and trace views. |
| **Message Pipeline** | `buildAgentMessageViews` [web/src/lib/agent-message-view.ts:84]() | Transforms raw API messages into renderable UI views. |
| **Virtual List** | `AgentMessageList` [web/src/components/Chat/AgentMessageList.tsx:131]() | Uses `react-virtuoso` to handle long histories and auto-scroll logic. |
| **Tool Block** | `ToolExecutionBlock` [web/src/components/Chat/message-tool.tsx:18]() | Renders tool calls, inputs, and results with status indicators. |
| **Human-in-the-Loop** | `AskInteractionCard` [web/src/components/Chat/AskInteractionCard.tsx:8]() | Handles blocking agent requests for user input or approval. |

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Backend Space"
        API["SSE Stream / API"] 
    end

    subgraph "Frontend Data Space"
        UIMessages["AgentUIMessage[]"]
        Views["AgentMessageView[]"]
    end

    subgraph "UI Component Space"
        AP["AgentPanel.tsx"]
        AML["AgentMessageList.tsx"]
        MI["MessageItem.tsx"]
        TEB["ToolExecutionBlock.tsx"]
    end

    API -- "Raw JSON" --> UIMessages
    UIMessages -- "buildAgentMessageViews()" --> Views
    Views -- "Mapping" --> AML
    AML -- "Virtual Rendering" --> MI
    MI -- "Tool Role" --> TEB
```
**Sources:** [web/src/components/Chat/AgentPanel.tsx:98](), [web/src/lib/agent-message-view.ts:84](), [web/src/components/Chat/AgentMessageList.tsx:131]()

---

## AgentPanel & Chrome Modes

The `AgentPanel` serves two primary layout contexts defined by the `chrome` prop [web/src/components/Chat/AgentPanel.tsx:89]():
1.  **`panel`**: A docked sidebar within the IDE (Writing Mode).
2.  **`workbench`**: A full-width standalone surface (Agent Chat Workspace).

It supports three internal views: `chat`, `sessions` (history management), and `traces` (low-level execution logs) [web/src/components/Chat/AgentPanel.tsx:64]().

**Sources:** [web/src/components/Chat/AgentPanel.tsx:64-90]()

---

## Message Rendering Pipeline

Messages are not rendered directly from raw API responses. Instead, they pass through a projection layer to handle streaming and UI-specific groupings.

### View Transformation
`buildAgentMessageViews` [web/src/lib/agent-message-view.ts:84]() converts `AgentUIMessage` into `AgentMessageView`. This includes:
*   **Tool Approvals**: Correlating `ask` messages with their corresponding `tool` calls to render them as a single interactive block [web/src/lib/agent-message-view.ts:131]().
*   **Todo Plans**: Collapsing multiple `todo` tool calls into the latest valid plan [web/src/lib/agent-message-view.ts:157]().
*   **Media Projection**: Preferring rich `interactive-image` data over standard tool results [web/src/lib/agent-message-view.ts:109]().

### Streaming Lifecycle
The `MessageItem` component handles the transition from streaming to stable states:
1.  **Thinking/Shimmer**: If `streaming` is true and no content has arrived, a `StreamingPlaceholder` (Shimmer) is shown [web/src/components/Chat/MessageItem.tsx:116]().
2.  **Plain Text Stage**: During streaming, content is rendered as `PlainTextContent` using a cheap paragraph tree to maintain layout stability [web/src/components/Chat/MessageItem.tsx:119]().
3.  **Markdown Finalization**: Full Markdown parsing and interactive links are only enabled once `streaming` becomes false [web/src/components/Chat/MessageItem.test.tsx:55]().

**Sources:** [web/src/lib/agent-message-view.ts:84-173](), [web/src/components/Chat/MessageItem.tsx:107-124](), [web/src/components/Chat/MessageItem.test.tsx:48-59]()

---

## AgentMessageList Virtualization

`AgentMessageList` uses `react-virtuoso` to manage performance. A critical challenge is the "Bottom Lock" behavior during active streaming.

### Scroll Management Entity Space

```mermaid
sequenceDiagram
    participant V as Virtuoso
    participant L as useVirtuosoBottomLock
    participant S as useStreamingTailLayout
    participant U as User

    Note over L,S: Streaming starts
    S->>L: lockRef.current = true
    L->>V: scrollToIndex(LAST)
    U->>V: Manual Scroll Up
    V->>L: onScroll (isNearBottom = false)
    L->>L: lockRef.current = false
    Note over L: Auto-scroll paused
    U->>V: Click "Scroll to Bottom"
    L->>V: scrollToIndex(LAST)
    L->>L: lockRef.current = true
```

### Key Functions
*   **`useVirtuosoBottomLock`**: Tracks if the user is "near bottom" using `VIRTUOSO_BOTTOM_THRESHOLD` (default 80px) [web/src/components/Chat/useVirtuosoBottomLock.ts:7]().
*   **`useStreamingTailLayout`**: Specifically manages the "spacer" at the bottom of the list to ensure the latest streaming tokens are always visible even if they don't fill a full virtual item yet [web/src/components/Chat/useVirtuosoBottomLock.ts:84]().

**Sources:** [web/src/components/Chat/AgentMessageList.tsx:131](), [web/src/components/Chat/useVirtuosoBottomLock.ts:31-112]()

---

## Tool Execution & Human-in-the-Loop

### Tool Execution Blocks
`ToolExecutionBlock` renders the lifecycle of a tool call [web/src/components/Chat/message-tool.tsx:18]():
*   **Running**: Displays a loading spinner and the tool name.
*   **Pending Approval**: If the tool requires permission, it renders a `ToolApprovalPanel` [web/src/components/Chat/message-tool.tsx:20]().
*   **Success/Error**: Displays the output or error message, often collapsed by default unless it's a warning or error [web/src/components/Chat/message-tool.tsx:68]().

### Human-in-the-Loop (HITL)
Interaction cards handle `agent.ask` requests.
*   **Tool Approval**: Correlated by `tool_call_id`. The agent pauses execution until the user selects "Approve" or "Reject" [web/src/components/Chat/message-tool.tsx:112]().
*   **Generic Ask**: Used for open-ended questions where the agent needs clarification before proceeding.

**Sources:** [web/src/components/Chat/message-tool.tsx:18-125](), [web/src/lib/agent-message-view.ts:131-151]()

---

## Interaction Controls

The panel includes a footer with specialized composer settings:
*   **Narrative Style**: Selects the `tellerId` for the next turn [web/src/components/Chat/AgentPanel.tsx:69]().
*   **Writing Skills**: Allows switching between `Lite`, `Standard`, or custom workspace skills [web/src/components/Chat/AgentPanel.test.tsx:158]().
*   **Image Presets**: Configures visual style for generated chapter illustrations [web/src/components/Chat/AgentPanel.tsx:71]().

**Sources:** [web/src/components/Chat/AgentPanel.tsx:68-76](), [web/src/components/Chat/AgentPanel.test.tsx:144-167]()

---

# Page: Agent Chat Workspace

# Agent Chat Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/interactive/story_agent_commit.go
- internal/interactive/story_agent_commit_test.go
- internal/interactive/story_player_input.go
- web/src/components/Chat/tool-detail-adapters.test.tsx
- web/src/components/Chat/tool-detail/general.tsx
- web/src/features/agent-chat/AgentChatActivitySidebar.test.tsx
- web/src/features/agent-chat/AgentChatActivitySidebar.tsx
- web/src/features/agent-chat/AgentChatNewTabMenuItems.tsx
- web/src/features/agent-chat/AgentChatRoute.test.tsx
- web/src/features/agent-chat/AgentChatRoute.tsx
- web/src/features/agent-chat/AgentChatSecondaryPaneControl.test.tsx
- web/src/features/agent-chat/AgentChatSessionHistoryDialog.test.tsx
- web/src/features/agent-chat/AgentChatSessionHistoryDialog.tsx
- web/src/features/agent-chat/AgentChatSidebarProject.tsx
- web/src/features/agent-chat/AgentChatTabBar.test.tsx
- web/src/features/agent-chat/AgentChatTabContent.tsx
- web/src/features/agent-chat/AgentChatView.test.tsx
- web/src/features/agent-chat/AgentChatView.tsx
- web/src/features/agent-chat/tab-state.test.ts
- web/src/features/agent-chat/types.ts
- web/src/features/agent-chat/use-agent-chat-activity-navigator.ts
- web/src/features/lore/LoreWorkspaceTab.tsx
- web/src/i18n/locales/en-US/agentChat.ts
- web/src/i18n/locales/zh-CN/agentChat.ts

</details>



The **Agent Chat Workspace** is a standalone, multi-tab environment within Denova designed for managing multiple agent conversations, terminal sessions, and project resources simultaneously. Unlike the Writing Mode, which focuses on a single book, the Agent Chat Workspace allows users to interact with multiple projects (Books or General folders) through independent persisted workbenches.

## Architecture & Layout

The workspace is orchestrated by `AgentChatView`, which manages the state of projects, tabs, and the split-pane layout.

### Component Hierarchy
*   **`AgentChatRoute`**: The entry point that injects shared application features (Lore, Writing, Change Review) into the chat workspace [web/src/features/agent-chat/AgentChatRoute.tsx:38-52]().
*   **`AgentChatView`**: The core container managing project life cycles, workbench state reconciliation, and tab mounting [web/src/features/agent-chat/AgentChatView.tsx:101-116]().
*   **`AgentChatWorkspaceSurface`**: Handles the physical layout, including the sidebar and the split primary/secondary tab panes [web/src/features/agent-chat/AgentChatView.tsx:38-38]().
*   **`AgentChatTabBar`**: A specialized tab controller supporting drag-and-drop, pinning, and split-pane movement [web/src/features/agent-chat/AgentChatTabBar.test.tsx:42-61]().
*   **`AgentChatTabContent`**: The renderer that maps a `AgentChatTab` record to its specific runtime component (Agent, Terminal, Files, or Page) [web/src/features/agent-chat/AgentChatTabContent.tsx:65-96]().

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how UI concepts map to the underlying code structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Project' (A folder or book)"]
        B["'Chat Session' (A specific conversation)"]
        C["'Tab' (A UI view)"]
        D["'Workspace' (Split screen layout)"]
    end

    subgraph "Code Entity Space"
        A --> E["AgentChatProject (API Type)"]
        B --> F["AgentChatSession (API Type)"]
        C --> G["AgentChatTab (Union Type)"]
        D --> H["AgentChatGroupId ('primary' | 'secondary')"]
        
        E --> I["web/src/features/agent-chat/api.ts"]
        G --> J["web/src/features/agent-chat/types.ts"]
    end
```
**Sources:** [web/src/features/agent-chat/types.ts:62-138](), [web/src/features/agent-chat/api.ts:23-25]()

---

## Tab & Workbench Management

The workspace utilizes a "workbench" model where each project has its own independent set of tabs. These tabs are persisted in `localStorage` and reconciled when a project is selected.

### Tab Types
The `AgentChatTab` is a discriminated union supporting five distinct modes:
| Kind | Description | Code Reference |
| :--- | :--- | :--- |
| `agent` | A conversation with an AI agent. | [web/src/features/agent-chat/types.ts:85-92]() |
| `terminal` | A local shell or command session. | [web/src/features/agent-chat/types.ts:98-106]() |
| `page` | Built-in project pages (Reader, Lore). | [web/src/features/agent-chat/types.ts:109-112]() |
| `files` | A general project file editor. | [web/src/features/agent-chat/types.ts:115-119]() |
| `review` | A diff view for reviewing agent changes. | [web/src/features/agent-chat/types.ts:125-130]() |

### Split-Pane Logic
Tabs are assigned to a `group` (`primary` or `secondary`). This allows users to, for example, keep an Agent chat open in the primary pane while reviewing code changes or terminal output in the secondary pane [web/src/features/agent-chat/types.ts:58-64]().

**Sources:** [web/src/features/agent-chat/types.ts:9-138](), [web/src/features/agent-chat/AgentChatTabContent.tsx:147-195]()

---

## Sidebar & Project Navigation

The `AgentChatActivitySidebar` provides a tree-like navigation for all projects and their active sessions.

### Key Features
*   **Project Management**: Supports adding local directories or creating new Books [web/src/features/agent-chat/AgentChatView.tsx:157-170]().
*   **Session History**: A dedicated `AgentChatSessionHistoryDialog` allows searching and browsing past conversations that are not currently open as tabs [web/src/features/agent-chat/AgentChatSessionHistoryDialog.tsx:1-20]().
*   **Activity Status**: Displays live indicators for running agents or active terminal sessions [web/src/features/agent-chat/AgentChatSidebarProject.tsx:148-151]().
*   **Sorting**: Users can sort projects by "Recently Updated", "Recently Opened", or "Manual Order" using `dnd-kit` [web/src/features/agent-chat/AgentChatActivitySidebar.tsx:105-110]().

### Interaction Pipeline
```mermaid
sequenceDiagram
    participant User
    participant Sidebar as AgentChatActivitySidebar
    participant View as AgentChatView
    participant API as AgentChat API

    User->>Sidebar: Clicks "New Chat"
    Sidebar->>View: onCreateSession(project)
    View->>API: createAgentChatSession(projectId)
    API-->>View: AgentChatSession
    View->>View: updateWorkbench(new AgentChatTab)
    View->>User: Renders new AgentChatConversationTab
```
**Sources:** [web/src/features/agent-chat/AgentChatActivitySidebar.tsx:27-27](), [web/src/features/agent-chat/AgentChatView.tsx:118-149]()

---

## Project Page Integration

The Agent Chat Workspace reuses core components from other Denova features by wrapping them in the `AgentChatRoute`. This ensures that editing a book's Lore or Writing surface in Chat Mode behaves identically to Writing Mode.

### Component Injection
`AgentChatRoute` uses `useCallback` to define `renderPage`, which switches between:
1.  **`ProjectWritingSurface`**: For the `reader` page [web/src/features/agent-chat/AgentChatRoute.tsx:64-78]().
2.  **`LoreWorkspaceTab`**: For the `lore` page [web/src/features/agent-chat/AgentChatRoute.tsx:81-89]().
3.  **`ChangeReviewWorkspace`**: For reviewing agent-generated changes [web/src/features/agent-chat/AgentChatRoute.tsx:107-115]().

### Tool Navigation
The workspace provides a `ToolNavigationProvider`. When an agent suggests opening a file or a lore entry, the `onOpenToolTarget` handler resolves the target and opens the appropriate tab in the requested group [web/src/features/agent-chat/AgentChatTabContent.tsx:143-146]().

**Sources:** [web/src/features/agent-chat/AgentChatRoute.tsx:55-90](), [web/src/features/agent-chat/AgentChatTabContent.tsx:49-50]()

---

## Localization

UI strings for the workspace are managed in `agentChat.ts` locale files, covering sidebar actions, tab management, and terminal statuses.

| Key Example | English | Chinese |
| :--- | :--- | :--- |
| `agentChat.tabs.closeOthers` | "Close others" | "关闭其他" |
| `agentChat.project.missing` | "Directory unavailable" | "目录不可用" |
| `agentChat.sidebar.status.running` | "Running" | "运行中" |

**Sources:** [web/src/i18n/locales/en-US/agentChat.ts:1-134](), [web/src/i18n/locales/zh-CN/agentChat.ts:1-134]()

---

# Page: Settings & Configuration UI

# Settings & Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent/providers/registry.go
- config.toml
- config/config.go
- config/settings.go
- config/settings_test.go
- internal/agents/modelio/runtime.go
- internal/agents/tools/image.go
- internal/agents/tools/image_test.go
- internal/app/models/service.go
- internal/app/models/service_test.go
- web/src/components/Editor/EditorSettingsPanel.tsx
- web/src/features/agents/AgentsView.test.tsx
- web/src/features/settings/FontPicker.test.tsx
- web/src/features/settings/FontPicker.tsx
- web/src/features/settings/ImageAPIProfilesEditor.test.tsx
- web/src/features/settings/ImageAPIProfilesEditor.tsx
- web/src/features/settings/ModelDiscoveryInput.tsx
- web/src/features/settings/ModelProfilesEditor.test.tsx
- web/src/features/settings/ModelProfilesEditor.tsx
- web/src/features/settings/SettingsView.test.tsx
- web/src/features/settings/SettingsView.tsx
- web/src/features/settings/api.ts
- web/src/features/settings/font-variables.test.ts
- web/src/features/settings/font-variables.ts
- web/src/features/settings/image-profiles.ts
- web/src/features/settings/settings-section-scroll.test.ts
- web/src/features/settings/settings-section-scroll.ts
- web/src/features/settings/types.ts
- web/src/i18n/locales/en-US/settings.ts
- web/src/i18n/locales/zh-CN/settings.ts

</details>



The **Settings & Configuration UI** provides a comprehensive interface for managing Denova's multi-layered configuration system. It handles everything from low-level LLM provider credentials and image API profiles to UI aesthetics (fonts/themes) and the integrated application update lifecycle.

## Architecture Overview

The settings system is built on a layered architecture that allows configurations to be defined at the **Default**, **Global**, **User**, and **Workspace** levels [config.toml:2-7](). The UI primarily interacts with the `SettingsView` component, which utilizes a drafting mechanism to manage unsaved changes before persisting them to the backend via the `patchSettings` API [web/src/features/settings/api.ts:80-88]().

### Data Flow & Layering

Settings are fetched as a `LayeredSettings` object, containing the `effective` (merged) values and the individual layers [web/src/features/settings/types.ts:257-264]().

1.  **Fetching**: `fetchSettingsTarget` retrieves settings for either a global or project-specific scope [web/src/features/settings/api.ts:64-66]().
2.  **Drafting**: The `useLayeredSettingsDraft` hook manages a local `draft` state, allowing users to modify fields without immediate persistence [web/src/features/settings/SettingsView.tsx:70-74]().
3.  **Inheritance**: Fields can display "inherited" values from lower layers (e.g., a Workspace inheriting a User's API key) using the `inheritedSettings` utility [web/src/features/settings/SettingsView.tsx:122-122]().
4.  **Saving**: When saved, `createSettingsMergePatch` generates a minimal RFC 7386 JSON Merge Patch to update only modified fields [web/src/features/settings/api.ts:174-177]().

### Code Entity Space Mapping

| Natural Language Concept | Code Entity (Frontend) | Code Entity (Backend) |
| :--- | :--- | :--- |
| **Settings Shell** | `SettingsView` [web/src/features/settings/SettingsView.tsx:66]() | `config.Config` [config/config.go:18]() |
| **Draft Manager** | `useLayeredSettingsDraft` [web/src/features/settings/use-layered-settings-draft.ts]() | N/A (Client-side state) |
| **Model Config** | `ModelProfilesEditor` [web/src/features/settings/ModelProfilesEditor.tsx]() | `config.ModelProfileSettings` [config/settings.go:217]() |
| **Image Config** | `ImageAPIProfilesEditor` [web/src/features/settings/ImageAPIProfilesEditor.tsx]() | `config.ImageAPIProfileSettings` [config/settings.go:275]() |
| **Update UI** | `UpdatePanel` [web/src/features/settings/SettingsView.tsx:556]() | `updater.Service` |

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User clicks 'Save'"]
        Inherit["Inherited Values"]
        Profiles["Model Profiles"]
    end

    subgraph "Code Entity Space"
        SV["SettingsView.tsx"]
        Draft["useLayeredSettingsDraft"]
        Patch["patchSettings API"]
        Merge["createSettingsMergePatch"]
        GoConfig["config.Settings (Go Struct)"]
        TOML["config.toml"]
    end

    User --> SV
    SV --> Draft
    Draft --> Merge
    Merge --> Patch
    Patch --> GoConfig
    GoConfig --> TOML
    Inherit -.-> SV
    Profiles --> SV
```
**Sources:** [web/src/features/settings/SettingsView.tsx:66-74](), [web/src/features/settings/api.ts:80-88](), [config/settings.go:22-45](), [web/src/features/settings/api.ts:174-177]()

## Model Profile Editor

The `ModelProfilesEditor` manages the `model_profiles` array [web/src/features/settings/types.ts:11-11](). It supports a variety of providers (OpenAI, DeepSeek, Anthropic, etc.) and protocols (Chat Completions, Messages) [config.toml:13-28]().

### Key Features
*   **Provider Presets**: Built-in presets for major LLM providers to simplify `base_url` and `protocol` configuration [internal/agents/modelio/runtime.go:28-33]().
*   **Model Discovery**: Calls the backend `ListModels` function to fetch available models from the provider's `/models` endpoint [internal/agents/modelio/runtime.go:204-213]().
*   **Connectivity Probe**: The `Probe` function performs a minimal generation (e.g., "Reply with exactly OK") to verify API keys and network connectivity [internal/agents/modelio/runtime.go:148-172]().

**Sources:** [web/src/features/settings/ModelProfilesEditor.tsx](), [internal/agents/modelio/runtime.go:148-213](), [config/settings.go:217-234]()

## Image API Profile Editor

Similar to model profiles, the `ImageAPIProfilesEditor` handles configurations for image generation services [web/src/features/settings/ImageAPIProfilesEditor.tsx]().

*   **Supported Adapters**: Includes OpenAI (DALL-E), xAI, ComfyUI, and Google Gemini [config.toml:76-79]().
*   **ComfyUI Integration**: Supports both "builtin" and "api" workflow modes, allowing users to upload custom API Format JSON [web/src/features/settings/types.ts:194-198]().
*   **Profile Selection**: Users can define a `default_image_api_profile_id` which is used by agents for chapter illustrations and interactive mode visuals [config/settings.go:35-35]().

**Sources:** [web/src/features/settings/ImageAPIProfilesEditor.tsx](), [web/src/features/settings/types.ts:177-198](), [config.toml:76-101]()

## UI Customization: Font Picker

The `FontPicker` component provides a specialized interface for selecting `ui_font_family` and `reading_font_family` [web/src/features/settings/FontPicker.tsx]().

*   **System Fonts**: Offers recommended system sans-serif and serif options [web/src/i18n/locales/en-US/settings.ts:79-80]().
*   **Local Font Access**: Utilizes the browser's Local Font Access API (if available) to let users pick from fonts installed on their operating system [web/src/i18n/locales/en-US/settings.ts:86-93]().
*   **Live Preview**: Changes are applied via CSS variables to the workbench shell for immediate visual feedback [web/src/features/settings/font-variables.ts]().

**Sources:** [web/src/features/settings/FontPicker.tsx](), [web/src/features/settings/types.ts:40-43](), [web/src/i18n/locales/en-US/settings.ts:73-94]()

## Update Panel UI

The `UpdatePanel` (integrated into `SettingsView`) manages the in-app update lifecycle [web/src/features/settings/SettingsView.tsx:556]().

### Update Lifecycle States
1.  **Checking**: Calls `checkForUpdate` to compare `APP_VERSION` with the latest GitHub release [web/src/features/settings/api.ts:211-211]().
2.  **Downloading/Installing**: Streams progress from `installUpdateStream` [web/src/features/settings/api.ts:223-223]().
3.  **Staged**: The update is downloaded and verified. The UI prompts the user to "Restart and Install" [web/src/i18n/locales/en-US/settings.ts:65-65]().
4.  **Applying**: The backend replaces the binary and restarts. The frontend monitors for the new version to become available and then reloads [web/src/features/settings/update-reload.ts:29-29]().

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Checking: "Check Updates"
    Checking --> UpdateAvailable: New Version Found
    Checking --> UpToDate: No Update
    UpdateAvailable --> Installing: "Install Update"
    Installing --> Staged: Download & Verify Complete
    Staged --> Applying: "Restart and Install"
    Applying --> [*]: Backend Restart & Page Reload
```
**Sources:** [web/src/features/settings/SettingsView.tsx:758-845](), [web/src/i18n/locales/en-US/settings.ts:34-67](), [web/src/features/settings/api.ts:211-236]()

## Component & Type Reference

### Key Components
| Component | Description |
| :--- | :--- |
| `SettingsFieldRow` | Standard layout for a setting label and its input/inherit controls [web/src/components/forms/settings-field-row.tsx](). |
| `TerminalCommandsEditor` | UI for managing user-defined terminal shortcuts [web/src/features/settings/TerminalCommandsEditor.tsx](). |
| `ApprovalRulesEditor` | Interface for viewing and revoking agent tool execution permissions [web/src/features/settings/ApprovalRulesEditor.tsx](). |

### Configuration Types
*   **Settings**: The primary interface for all persistent configuration [web/src/features/settings/types.ts:6-75]().
*   **LabSettings**: Controls experimental features like `developer_mode` and `continual_learning` [web/src/features/settings/types.ts:77-82]().
*   **WebAccessSettings**: Configures `SearXNG` integration and web fetching limits [web/src/features/settings/types.ts:111-117]().

**Sources:** [web/src/features/settings/types.ts:6-117](), [web/src/features/settings/SettingsView.tsx:19-23]()

---

# Page: Home View & Book Management

# Home View & Book Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handler_workspace_test.go
- internal/api/handlers/handler_books.go
- internal/api/handlers/handler_character_card.go
- internal/api/handlers/handler_workspace.go
- internal/app/books_test.go
- web/src/components/Home/HomeView.tsx
- web/src/components/workbench/BookSettingsShortcuts.test.tsx
- web/src/components/workbench/BookSettingsShortcuts.tsx
- web/src/components/workbench/CharacterCardImportDialog.tsx
- web/src/i18n/locales/en-US/home.ts
- web/src/i18n/locales/en-US/importCard.ts
- web/src/i18n/locales/en-US/planning.ts
- web/src/i18n/locales/zh-CN/home.ts
- web/src/i18n/locales/zh-CN/importCard.ts
- web/src/i18n/locales/zh-CN/planning.ts
- web/src/lib/api-client/books.ts
- web/src/lib/api-client/workspace.ts

</details>



The Home View serves as the central hub for managing the library of books within the Denova data directory. It facilitates workspace switching, book creation, metadata editing, and importing external content such as novels or character cards.

## HomeView Overview

The `HomeView` component [web/src/components/Home/HomeView.tsx:60-60]() is the primary interface for library management. It displays a grid or list of `BookRecord` objects and provides tools for sorting, exporting, and deleting books.

### Key Functionalities
- **Workspace Switching**: Transitions the backend to a different project directory via `switchWorkspace` [web/src/lib/api-client/workspace.ts:12-18]().
- **Book Sorting**: Supports both "recent" (last opened) and "manual" (drag-and-drop) sorting modes [web/src/components/Home/HomeView.tsx:121-153]().
- **Metadata Management**: Handles book titles, authors, and descriptions through the `BookFormDialog` [web/src/components/Home/HomeView.tsx:30-30]().
- **Cover Generation**: Integrates with the image generation service to create or upload book covers [web/src/components/Home/HomeView.tsx:81-98]().

### Data Flow: Workspace Switching
The following diagram illustrates the transition from the UI to the backend when a user selects a different book.

**Workspace Switch Pipeline**
```mermaid
sequenceDiagram
    participant UI as "HomeView.tsx"
    participant API as "api-client/workspace.ts"
    participant H as "handler_workspace.go"
    participant App as "internal/app/App"

    UI->>API: switchWorkspace(path)
    API->>H: POST /api/workspace/switch {path}
    H->>App: h.app.SwitchWorkspace(ctx, path)
    App-->>H: New Workspace Path
    H-->>API: JSON {workspace, message}
    API-->>UI: data.workspace
    UI->>UI: onSwitch(path)
```
Sources: [web/src/components/Home/HomeView.tsx:106-114](), [web/src/lib/api-client/workspace.ts:12-18](), [internal/api/handlers/handler_workspace.go:93-111]()

## Book Management Backend

The backend management of books is handled by the `Handlers` struct in the Go API layer.

### Book Operations
| Operation | Endpoint | Backend Handler |
| :--- | :--- | :--- |
| List Books | `GET /api/books` | `HandleBooks` [internal/api/handlers/handler_books.go:23-28]() |
| Create Book | `POST /api/books/create` | `HandleCreateBook` [internal/api/handlers/handler_books.go:31-68]() |
| Export Book | `GET /api/books/export` | `HandleBookExport` [internal/api/handlers/handler_books.go:128-158]() |
| Remove Book | `POST /api/books/remove` | `HandleBookRemove` [internal/api/handlers/handler_books.go:217-227]() |

Books are stored within the `DenovaDir` defined in global settings [internal/api/handlers/handler_books.go:50-53](). The removal of a book (`HandleBookRemove`) is a "soft delete" that removes the record from the library index but preserves the physical files on disk [web/src/i18n/locales/en-US/home.ts:22-22]().

Sources: [internal/api/handlers/handler_books.go:1-227](), [web/src/i18n/locales/en-US/home.ts:1-51]()

## Book Settings & Shortcuts

Within an active workspace, the `BookSettingsShortcuts` component provides quick access to essential project files like `CREATOR.md` (Rules), `outline.md`, and `ideas.md`.

### Pinned Settings
Users can "pin" specific Markdown files to the top of the workspace explorer. The system uses a versioned local storage key `nova.outline.pinned-settings:[projectId]` to persist these preferences [web/src/components/workbench/BookSettingsShortcuts.tsx:19-23]().

### Missing File Detection
If a standard setting file (e.g., `setting/outline.md`) does not exist, the UI renders a dashed-border shortcut [web/src/components/workbench/BookSettingsShortcuts.test.tsx:126-130](). Clicking this triggers a request to the **Creation Agent** to generate the file based on the current book context [web/src/components/workbench/BookSettingsShortcuts.tsx:89-89]().

**Entity Mapping: UI Shortcuts to Files**
```mermaid
graph TD
    subgraph "UI Space (BookSettingsShortcuts.tsx)"
        A["Shortcut: Rules"]
        B["Shortcut: Outline"]
        C["Shortcut: Ideas"]
        D["Shortcut: Lore"]
    end

    subgraph "File Space (Workspace)"
        A1["CREATOR.md"]
        B1["setting/outline.md"]
        C1["ideas.md"]
        D1["@lore-tab (Virtual)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources: [web/src/components/workbench/BookSettingsShortcuts.tsx:21-24](), [web/src/components/workbench/BookSettingsShortcuts.test.tsx:109-142]()

## Character Card Import

The `CharacterCardImportDialog` allows users to import "Tavern-style" character cards (PNG or JSON) into Denova.

### Import Workflow
1. **Preview**: The file is sent to `/api/imports/character-card/preview` to extract character metadata, tags, and resident entry counts [web/src/lib/api-client/workspace.ts:39-46]().
2. **Classification**: Users can toggle `semanticClassification` to use AI for categorizing uncertain lore entries [web/src/components/workbench/CharacterCardImportDialog.tsx:123-138]().
3. **Targeting**: The card can be imported into the `current` book or used to bootstrap a `new_book` [web/src/components/workbench/CharacterCardImportDialog.tsx:140-160]().

### Implementation Details
- **Frontend Component**: `CharacterCardImportDialog` [web/src/components/workbench/CharacterCardImportDialog.tsx:36-58]().
- **Backend Handler**: `HandleCharacterCardImport` (located in `internal/api/handlers/handler_character_card.go`).
- **API Client**: `importCharacterCard` function handles `FormData` construction for file uploads [web/src/lib/api-client/workspace.ts:48-64]().

Sources: [web/src/components/workbench/CharacterCardImportDialog.tsx:1-160](), [web/src/lib/api-client/workspace.ts:39-64]()

---

# Page: Interactive (Game) Mode

# Interactive (Game) Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handlers/handler_interactive.go
- internal/api/routes.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/i18n/i18n.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- internal/interactive/story_types.go
- web/src/components/Chat/InputArea.test.tsx
- web/src/components/Chat/InputArea.tsx
- web/src/components/Chat/MessageList.tsx
- web/src/components/Chat/composer-token-input.tsx
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/components/StoryStage.test.tsx
- web/src/features/interactive/components/StoryStage.tsx
- web/src/features/interactive/types.ts
- web/src/i18n/locales/en-US/storyStage.ts
- web/src/i18n/locales/zh-CN/storyStage.ts
- web/src/index.css

</details>



Interactive Mode (or Game Mode) is a specialized environment within Denova designed for turn-based narrative generation, branching storylines, and TRPG-like mechanics. Unlike the Writing Mode (IDE) which focuses on linear manuscript editing, Interactive Mode treats the story as a stateful graph where an AI "Director" manages world rules, actor states, and plot events.

The system is orchestrated by the `InteractiveLayout` component [web/src/features/interactive/components/InteractiveLayout.tsx:53](), which manages the transition between narrative play, timeline management, and director configuration.

## System Overview

The Interactive Mode architecture bridges high-level user intent with a structured backend ledger. It uses a specialized store `useInteractiveStore` [web/src/features/interactive/stores/interactive-store.ts]() to synchronize story summaries, branches, and the current session snapshot.

### Natural Language to Code Mapping

The following diagram illustrates how narrative concepts are mapped to specific code entities within the Interactive subsystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Narrative Turn"]
        B["Story Branch"]
        C["Game Rules / TRPG"]
        D["Actor Attributes"]
    end

    subgraph "Code Entity Space"
        A1["TurnEvent"]
        B1["BranchSummary"]
        C1["RuleSystemModule"]
        D1["ActorStateModule"]
        
        A2["web/src/features/interactive/types.ts"]
        B2["internal/interactive/story_types.go"]
        C2["internal/interactive/director/rules.go"]
        D2["internal/interactive/state/actor.go"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -.-> A2
    B1 -.-> B2
    C1 -.-> C2
    D1 -.-> D2
```
**Sources:** [web/src/features/interactive/types.ts:1-200](), [internal/app/interactive_app_service.go:21-41]()

## Core Components

### 1. Story Stage & Narrative Pipeline
The `StoryStage` is the primary interface for narrative consumption. it handles the streaming of AI responses, rendering of interactive images, and the turn-based "composer" where players input actions or choices.

*   **Pipeline:** Manages `liveMessages` and `activityContent` during generation [web/src/features/interactive/components/StoryStage.tsx:91-92]().
*   **Branching:** Supports creating new branches directly from a specific turn via `onRequestCreateBranch` [web/src/features/interactive/components/StoryStage.tsx:56]().
*   **For details, see [Story Stage & Narrative Pipeline](#3.1).**

### 2. Story Director & Module System
The Director is an autonomous agent layer that evaluates the story state to trigger events or enforce rules.
*   **Modules:** The Director's behavior is defined by `ModuleRefs`, including Narrative Styles, Event Packages, and Rule Systems [web/src/features/interactive/types.ts:117-128]().
*   **Backend Logic:** The `ResolveStoryDirectorModules` function handles the assembly of these modules into a cohesive runtime [internal/app/interactive_app_service.go:163]().
*   **For details, see [Story Director & Module System](#3.2).**

### 3. Interactive Layout & Branching
`InteractiveLayout` acts as the root orchestrator, managing the visibility of side panels and the polling mechanism for pending story turns.
*   **Polling:** Uses `SNAPSHOT_POLL_INTERVAL_MS` to refresh the state when a turn is being processed by the backend [web/src/features/interactive/components/InteractiveLayout.tsx:51]().
*   **Navigation:** Switches between `submode` values like `story`, `timeline`, and `director` [web/src/features/interactive/types.ts:3]().
*   **For details, see [Interactive Layout, Branching & Story Picker](#3.3).**

### 4. Setting Panel & Lore
The `SettingPanel` allows users to configure the "Teller" (narrative style) and manage the "Lore" (world knowledge) that informs the AI's generation.
*   **Modes:** Supports `creator` (world settings) and `teller` (narrative voice) configurations [web/src/features/interactive/types.ts:3]().
*   **For details, see [Setting Panel, Lore & Preset Configuration](#3.4).**

### 5. Actor State & Ledger
The `StoryStateLedger` provides a technical view of the underlying variables, such as character health, inventory, or world flags.
*   **State Delta:** The UI visualizes changes to the `ActorState` after each turn [web/src/features/interactive/components/StoryStage.tsx:35-36]().
*   **For details, see [Actor State & Story State Ledger](#3.5).**

## Data Flow: Turn Persistence

The following diagram tracks the lifecycle of a narrative turn from user input to backend storage.

```mermaid
sequenceDiagram
    participant UI as StoryStage (Frontend)
    participant API as Interactive API (Go)
    participant Store as interactive.Store (Backend)
    participant Journal as ConversationJournal

    UI->>API: sendInteractiveMessage()
    API->>Store: Append TurnEvent
    Store->>Journal: JSONL Write [internal/interactive/story.go:41]
    Journal-->>Store: Success
    Store-->>API: InteractiveTurnPersistedEvent
    API-->>UI: SSE Stream Update [internal/app/interactive_app_service.go:31]
    UI->>UI: Update useInteractiveStore snapshot
```
**Sources:** [web/src/features/interactive/api.ts:1-50](), [internal/app/interactive_app_service.go:28-41](), [internal/interactive/story.go:37-45]()

## API Surface
The Interactive mode relies on a dedicated route group under `/api/interactive` [internal/api/routes.go:111](). Key endpoints include:
*   `GET /stories`: List all stories in the workspace.
*   `POST /stories/:id/snapshot`: Retrieve the full state of a specific branch.
*   `POST /director/run`: Manually trigger the Director's evaluation logic.

**Sources:** [internal/api/routes.go:111-150](), [web/src/features/interactive/api.ts:13-100]()

---

# Page: Story Stage & Narrative Pipeline

# Story Stage & Narrative Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent/lifecycle_run_engine.go
- internal/app/interactive/conversation_test.go
- internal/interactive/story_types.go
- web/src/components/Chat/InputArea.test.tsx
- web/src/components/Chat/InputArea.tsx
- web/src/components/Chat/MessageList.tsx
- web/src/components/Chat/composer-token-input.tsx
- web/src/features/interactive/components/StoryStage.streaming.test.tsx
- web/src/features/interactive/components/StoryStage.test.tsx
- web/src/features/interactive/components/StoryStage.tsx
- web/src/features/interactive/components/story-stage/live-stream-messages.ts
- web/src/features/interactive/components/story-stage/story-stage-stream-consumer.test.ts
- web/src/features/interactive/components/story-stage/story-stage-stream-consumer.ts
- web/src/features/interactive/components/story-stage/use-live-message-accumulator.ts
- web/src/features/interactive/components/story-stage/use-story-stage-messages.test.tsx
- web/src/features/interactive/components/story-stage/use-story-stage-messages.ts
- web/src/features/interactive/stores/interactive-store.test.ts
- web/src/features/interactive/stores/interactive-store.ts
- web/src/features/interactive/stream-parser.test.ts
- web/src/features/interactive/stream-parser.ts
- web/src/hooks/useAgentUIMessageStream.test.tsx
- web/src/hooks/useAgentUIMessageStream.ts
- web/src/i18n/locales/en-US/storyStage.ts
- web/src/i18n/locales/zh-CN/storyStage.ts
- web/src/index.css
- web/src/lib/agent-tool-input-stream.test.ts
- web/src/lib/agent-tool-input-stream.ts
- web/src/lib/agent-ui-message.test.ts
- web/src/lib/agent-ui-message.ts
- web/src/lib/agent-ui.test.ts
- web/src/lib/agent-ui.ts

</details>



The **Story Stage** is the primary interactive interface for Denova's Game Mode. It orchestrates a turn-based narrative pipeline where the user provides actions and the system (via the Director and Storyteller agents) generates prose, updates world state, rolls rules, and generates imagery.

## Overview

The narrative pipeline is built on an append-only event log of "Turns." Each turn represents a cycle of interaction:
1.  **User Input**: Textual command or selection of a "Hot Choice."
2.  **Director Execution**: Backend logic resolves state changes and rule rolls.
3.  **Prose Generation**: The Storyteller streams the narrative response.
4.  **State Synchronization**: The frontend reconciles local state with the backend's `StoryStateLedger`.

### Code-to-System Mapping

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Stage Container** | `StoryStage` [web/src/features/interactive/components/StoryStage.tsx:56-56]() | Root component managing history, streaming, and UI state. |
| **Message Accumulator** | `useLiveMessageAccumulator` [web/src/features/interactive/components/story-stage/use-live-message-accumulator.ts]() | Batches SSE chunks to prevent UI flicker during high-speed streaming. |
| **Turn Event** | `TurnEvent` [internal/interactive/story_types.go:34-41]() | The Go struct defining a narrative turn on the wire. |
| **Interactive Store** | `useInteractiveStore` [web/src/features/interactive/stores/interactive-store.ts]() | Zustand store holding the transient `storyStageRuns`. |
| **Composer** | `StoryStageComposer` [web/src/features/interactive/components/story-stage/StoryStageComposer.tsx]() | Input area with support for commands, tokens, and target word counts. |

**Sources:** [web/src/features/interactive/components/StoryStage.tsx:1-90](), [internal/interactive/story_types.go:1-60]().

---

## Narrative Pipeline Data Flow

The narrative pipeline transitions from a user's intent to a persisted turn via an SSE (Server-Sent Events) stream.

### Interaction Lifecycle Diagram

This diagram maps the flow from the UI `StoryStage` to the backend `lifecycle_run_engine.go`.

```mermaid
sequenceDiagram
    participant UI as StoryStage (React)
    participant Acc as useLiveMessageAccumulator
    participant API as Interactive API (/api/interactive/run)
    participant Engine as lifecycle_run_engine.go

    UI->>API: sendInteractiveMessage(input)
    API->>Engine: Start Run
    loop Streaming SSE
        Engine-->>API: chunk (narrative)
        Engine-->>API: thinking (director logs)
        Engine-->>API: rule_roll (D20 results)
        API-->>Acc: Raw SSE Events
        Acc->>Acc: Batching (STREAMING_RENDER_INTERVAL_MS)
        Acc-->>UI: Update liveMessages
    end
    Engine-->>UI: interactive_turn_persisted
    UI->>UI: Refresh History Window
```

**Sources:** [web/src/features/interactive/components/StoryStage.tsx:21-45](), [web/src/hooks/useAgentUIMessageStream.ts:7-30](), [internal/interactive/story_types.go:34-64]().

---

## Streaming Accumulator & Batching

To ensure a smooth reading experience, Denova uses a `RafUpdateBatcher` to aggregate incoming LLM tokens before rendering them to the DOM.

*   **Batching Logic**: Instead of rendering every individual token (which can occur at >50Hz), the `useAgentUIMessageStream` hook uses `requestAnimationFrame` to flush updates at a controlled interval (`STREAMING_RENDER_INTERVAL_MS`).
*   **Message Normalization**: The `AgentUIMessageNormalizer` ensures that fragmented chunks (like tool calls or multi-part thinking blocks) are merged into stable UI components.
*   **Thinking Disclosure**: "Thinking" blocks (Director reasoning) are rendered in a distinct style from the narrative prose, allowing users to see the "logic" behind the story before the prose appears.

**Key Functions:**
*   `consumeAgentUIStream`: Processes the `ReadableStream` and pipes it through `agentToolInputRenderChunks` [web/src/hooks/useAgentUIMessageStream.ts:59-88]().
*   `upsertAgentUIMessage`: Manages the replacement of candidate messages with final persisted turns [web/src/hooks/useAgentUIMessageStream.ts:102-106]().

**Sources:** [web/src/hooks/useAgentUIMessageStream.ts:1-106](), [web/src/features/interactive/components/story-stage/use-live-message-accumulator.ts]().

---

## Branching & Hot Choices

Denova supports non-linear storytelling through two primary mechanisms:

### 1. Branching
Users can create a new branch from any historical turn. This clones the state ledger at that point in time and starts a new timeline.
*   **Trigger**: `onRequestCreateBranch` in `StoryStage` [web/src/features/interactive/components/StoryStage.tsx:56-56]().
*   **Model**: `branchCreationSourceFromTurn` [web/src/features/interactive/components/branching/model.ts]().

### 2. Hot Choices
At the end of a turn, the Director can propose specific actions ("Hot Choices"). These are rendered as interactive buttons above the composer.
*   **UI Component**: `HotChoices` [web/src/i18n/locales/zh-CN/storyStage.ts:127-131]().
*   **Logic**: The `TurnResult` object in the backend contains the `Choices` array, which is sent via the `interactive_turn_persisted` event [internal/interactive/story_types.go:61-61]().

---

## Interactive Image System

The stage integrates a dedicated image generation pipeline to illustrate the narrative.

*   **Modes**:
    *   **Manual**: User triggers generation via a tool command.
    *   **Interval**: Automatic generation every *N* turns [web/src/i18n/locales/en-US/storyStage.ts:134-135]().
*   **Implementation**:
    *   `InteractiveImageGenerateRequest`: Sent to the backend with the current `TurnID` and a descriptive `Source` prompt derived from the prose [internal/interactive/story_types.go:99-105]().
    *   The `useStoryImages` hook manages the association between generated image URLs and specific narrative turns [web/src/features/interactive/components/story-stage/use-story-images.ts]().

**Sources:** [internal/interactive/story_types.go:99-106](), [web/src/i18n/locales/en-US/storyStage.ts:132-145]().

---

## Technical Entities & Schema

### Turn Persistence Structure
When a turn is completed, the backend emits an `AppendTurnWithStateRequest`. This structure is critical for reconciling the frontend state.

| Field | Type | Description |
| :--- | :--- | :--- |
| `Narrative` | `string` | The final prose text. |
| `Ops` | `[]interactivestate.Op` | Delta updates for the World State. |
| `ActorOps` | `[]ActorStateOp` | Delta updates for specific character cards. |
| `RuleResolution` | `*RuleResolution` | The outcome of any dice rolls or logic checks. |

**Sources:** [internal/interactive/story_types.go:43-64]().

### UI State Management
The `useInteractiveStore` maintains a map of `storyStageRuns` keyed by the `stageKey` (a combination of workspace, story, and branch IDs).

```typescript
// stageKey = `${workspace}:${storyId}:${branchId}`
const stageRun = useInteractiveStore((state) => state.storyStageRuns[stageKey]);
```
This allows the UI to maintain streaming state even if the user navigates between different stories or branches.

**Sources:** [web/src/features/interactive/components/StoryStage.tsx:83-88](), [web/src/features/interactive/stores/interactive-store.ts]().

---

# Page: Story Director & Module System

# Story Director & Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/interactive/actor_state.go
- internal/interactive/actor_state_presets.go
- internal/interactive/actor_state_v2_test.go
- internal/interactive/director_modules.go
- internal/interactive/director_modules_test.go
- internal/interactive/state_schema_adaptation_test.go
- internal/interactive/state_schema_adaptation_validation.go
- internal/interactive/story_directors.go
- internal/interactive/story_directors_test.go
- internal/interactive/turn_state_updates_test.go
- web/src/features/interactive/components/SettingPanel.test.tsx
- web/src/features/interactive/components/SettingPanel.tsx
- web/src/features/interactive/components/director-console/DirectorConsole.tsx
- web/src/features/interactive/components/director-console/DirectorConsoleHeader.tsx
- web/src/features/interactive/components/director-console/StateView.test.tsx
- web/src/features/interactive/components/director-console/StateView.tsx
- web/src/features/interactive/components/director-console/types.ts
- web/src/features/interactive/components/preset-config/PresetConfigSectionEditor.tsx
- web/src/features/interactive/components/preset-config/actor-state-explorer/ActorStateExplorer.test.tsx
- web/src/features/interactive/components/preset-config/actor-state-explorer/detail/FieldDetailEditor.tsx
- web/src/features/interactive/components/preset-config/visual-editors.tsx
- web/src/features/interactive/components/story-director/ModuleConsole.tsx
- web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx
- web/src/features/interactive/components/story-director/constants.ts
- web/src/features/interactive/components/story-director/utils.ts
- web/src/i18n/locales/en-US/settingPanel.ts
- web/src/i18n/locales/zh-CN/settingPanel.ts

</details>



The **Story Director** is the orchestration engine for Denova's Interactive Mode. It manages the high-level narrative strategy, rules, and state systems that govern how the AI storyteller behaves. The system is built on a modular architecture where a Director profile references specific sub-modules for events, rules, and actor states.

## 1. Story Director Architecture

A `StoryDirector` object acts as a container for narrative strategies and references to external modules. It defines the "brain" of the session, determining pacing, event frequency, and how game rules are applied.

### Core Data Structures
- **`StoryDirector`**: The root entity containing metadata, strategy settings, and module references `[internal/interactive/story_directors.go:42-61]()`.
- **`StoryDirectorStrategy`**: Configures the LLM's behavioral constraints, including `MainlineStrength`, `PacingCurve`, and `DirectorAgentMode` `[internal/interactive/story_directors.go:63-75]()`.
- **`DirectorPlan`**: Encapsulated in `PlanningTemplates`, these are Markdown structures used by the Director Agent to maintain hidden state (`plan`) and generate the prompt for the storyteller (`agent_brief`) `[web/src/features/interactive/components/story-director/constants.ts:7-29]()`.

### System Logic Flow
The following diagram illustrates how a Story Director is resolved and utilized by the backend.

**Diagram: Story Director Resolution & Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Instructions / Agent Brief"]
    end

    subgraph "Code Entity Space"
        SD["StoryDirector Struct"]
        RSM["ResolveStoryDirectorModules"]
        SDLS["StoryDirectorLibrary.List()"]
        SDLU["StoryDirectorLibrary.Update()"]
    end

    SDLS -->|Glob *.json| SD
    SDLU -->|Validate Revision| SD
    SD --> RSM
    RSM -->|Fetch Ref| EP["EventPackage Module"]
    RSM -->|Fetch Ref| RS["RuleSystem Module"]
    RSM -->|Fetch Ref| AS["ActorState Module"]
    
    SD -->|Strategy| DA["Director Agent"]
    DA -->|PlanningTemplates| NL
end
```
**Sources:** `[internal/interactive/story_directors.go:42-108]()`, `[web/src/features/interactive/components/story-director/constants.ts:7-29]()`.

---

## 2. Module System Components

The Director relies on four primary module types to define the "game logic" of a story.

### 2.1. EventPackage
Event packages contain a collection of `TellerEventCard` entities. These cards represent narrative beats or random encounters that the Director can inject into the story `[web/src/features/interactive/components/preset-config/visual-editors.tsx:50-53]()`.
- **Fields**: `type_name`, `category`, `intensity`, and `description_markdown` `[web/src/features/interactive/components/preset-config/visual-editors.tsx:106-114]()`.
- **Logic**: The Director evaluates `EventFrequency` (off, sparse, balanced, frequent) to decide when to pull from these packages `[internal/interactive/story_directors.go:29-33]()`.

### 2.2. RuleSystem
Defines the TRPG mechanics, such as dice rolls and attribute checks.
- **`RuleCheck`**: Defines the `Dice` (e.g., "1d20"), `Modifier`, and `FailurePolicy` `[internal/interactive/story_directors_test.go:57-65]()`.
- **Visibility**: Supports `audit_only` (hidden rolls) or `public_roll` (visible to user) `[internal/interactive/story_directors.go:26-28]()`.

### 2.3. ActorState
A centralized schema for managing character and world data.
- **Templates**: Define the structure of an actor (e.g., "Protagonist", "Opponent") `[internal/interactive/actor_state.go:28-37]()`.
- **Fields**: Support types like `number`, `string`, `bool`, `enum`, `object`, and `list` `[internal/interactive/actor_state.go:90]()`.
- **Trait Pools**: Reusable libraries of traits that are drawn during actor creation `[internal/interactive/actor_state.go:48-53]()`.

**Sources:** `[internal/interactive/actor_state.go:22-106]()`, `[web/src/features/interactive/components/preset-config/visual-editors.tsx:20-65]()`.

---

## 3. Backend Logic: Resolution & Persistence

The `StoryDirectorLibrary` manages the lifecycle of director profiles, including a mechanism for overriding built-in presets.

### Key Functions
| Function | Description |
| :--- | :--- |
| `ResolveStoryDirectorModules` | Injects the full content of referenced modules (Events, Rules, ActorState) into the Director struct for the LLM context `[internal/interactive/story_directors.go:108]()`. |
| `List()` | Scans the `nova` directory for `.json` files and materializes built-in directors `[internal/interactive/story_directors.go:85-111]()`. |
| `Update()` | Handles persistence with revision checks to prevent concurrent write conflicts `[internal/interactive/story_directors.go:174-188]()`. |
| `ensureBuiltins()` | Automatically creates default presets if they are missing from the workspace `[internal/interactive/story_directors.go:86]()`. |

**Sources:** `[internal/interactive/story_directors.go:85-188]()`, `[internal/interactive/story_directors_test.go:14-30]()`.

---

## 4. Frontend: Module Console & Editor

The UI provides a dedicated workspace for configuring the Director and its modules within the `SettingPanel`.

### ModuleConsole
The `DirectorModuleConsole` (and `ModuleConsole.tsx`) serves as the dashboard for the Story Director, allowing users to toggle narrative styles and link specific modules `[web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx:143-145]()`.

### StateView & Ledger
The `StateView` component visualizes the current `Snapshot` and `StateDelta`.
- **`splitStoryStateFacts`**: Separates state data into `actors`, `archivedActors`, and `worldFacts` `[web/src/features/interactive/components/director-console/StateView.tsx:30]()`.
- **`StateChangeRow`**: Renders individual updates from the `state_delta` to show what changed in the last turn `[web/src/features/interactive/components/director-console/StateView.tsx:70-72]()`.

**Diagram: Frontend State Management**
```mermaid
graph LR
    subgraph "UI Components"
        SDE["StoryDirectorEditor.tsx"]
        MC["DirectorModuleConsole"]
        SV["StateView.tsx"]
    end

    subgraph "Data Entities"
        DR["draft: StoryDirector"]
        SN["snapshot: Snapshot"]
        SD["state_delta: StateDelta"]
    end

    SDE -->|binds| DR
    MC -->|updates| DR
    SV -->|renders| SN
    SN -->|contains| SD
    SD -->|processed by| SC["stateChanges()"]
    SC -->|outputs| VCR["StateChangeRow"]
end
```
**Sources:** `[web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx:21-39]()`, `[web/src/features/interactive/components/director-console/StateView.tsx:27-55]()`.

---

## 5. Summary of Module Constraints

The system enforces specific limits and requirements to ensure LLM performance:
- **Prompt Limits**: Strategy prompts and planning templates are limited to 64KB (`STORY_DIRECTOR_STRATEGY_PROMPT_LIMIT`) `[web/src/features/interactive/components/story-director/constants.ts:3-4]()`.
- **Required Headings**: Planning templates must include specific Markdown headings (e.g., `## 状态连续性`, `## 伏笔与回收`) to ensure the Director Agent follows the required reasoning steps `[web/src/features/interactive/components/story-director/constants.ts:7-29]()`.
- **Revision Safety**: The `Revision` string must match the backend's current state during `Update()` calls, or a `ErrStoryDirectorRevisionConflict` is returned `[internal/interactive/story_directors.go:36, 174-188]()`.

**Sources:** `[web/src/features/interactive/components/story-director/constants.ts:3-29]()`, `[internal/interactive/story_directors.go:36-61]()`.

---

# Page: Interactive Layout, Branching & Story Picker

# Interactive Layout, Branching & Story Picker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handlers/handler_interactive.go
- internal/api/routes.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/i18n/i18n.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/components/NewStorySetupPanel.test.tsx
- web/src/features/interactive/components/NewStorySetupPanel.tsx
- web/src/features/interactive/components/StoryPicker.test.tsx
- web/src/features/interactive/components/StoryPicker.tsx
- web/src/features/interactive/types.ts
- web/src/i18n/locales/en-US/storyPicker.ts
- web/src/i18n/locales/zh-CN/storyPicker.ts

</details>



The Interactive Mode in Denova provides a turn-based narrative experience managed by the `InteractiveLayout` orchestration component. This system handles story lifecycle management (creation, selection, deletion), multi-branching timelines, and a polling mechanism to ensure the UI stays synchronized with backend agent runs.

## InteractiveLayout Orchestration

`InteractiveLayout` serves as the primary container for the game mode, managing the state transitions between narrative playback, story selection, and director configuration. It uses a multi-panel layout powered by `react-resizable-panels` to balance the story stage with auxiliary tools like the `BranchTimeline`.

### Data Flow and Initialization
The layout utilizes `useInteractiveStore` to synchronize global interactive state across components [web/src/features/interactive/components/InteractiveLayout.tsx:76-96](). Upon mounting or workspace change, it triggers a cascade of reloads:
1.  **Story Index**: Fetches all available stories via `getInteractiveStories()` [web/src/features/interactive/components/InteractiveLayout.tsx:133-139]().
2.  **Director Status**: Resolves the current director's readiness and module configuration [web/src/features/interactive/components/InteractiveLayout.tsx:216-224]().
3.  **Snapshot Loading**: Retrieves the `Snapshot` for the active story and branch, containing the turn history and current narrative state [web/src/features/interactive/components/InteractiveLayout.tsx:174-205]().

### The Polling Mechanism
To handle asynchronous turn generation (where an agent may be writing a long response), the layout implements a polling loop for "pending" snapshots.
- If a snapshot indicates a turn is still being processed, `InteractiveLayout` schedules a poll every 1000ms [web/src/features/interactive/components/InteractiveLayout.tsx:51]().
- The poll is guarded by `snapshotRequestSeqRef` to prevent race conditions and ensures only one request is active at a time [web/src/features/interactive/components/InteractiveLayout.tsx:187-205]().
- Polling automatically pauses when the tab is inactive to save resources [web/src/features/interactive/components/InteractiveLayout.test.tsx:134-158]().

Sources: [web/src/features/interactive/components/InteractiveLayout.tsx:1-120](), [web/src/features/interactive/api.ts:13-15](), [web/src/features/interactive/components/InteractiveLayout.test.tsx:133-160]()

## Branching & Timeline

Denova supports non-linear storytelling through a branching system. Every story starts with a `main` branch, but users can create new branches from any historical turn.

### BranchTimeline Component
The `BranchTimeline` visualizes the story's `StoryGraph` as a directed graph.
- **Node Resolution**: It converts `Snapshot` data into `PlotNode` objects [web/src/features/interactive/components/BranchTimeline.tsx:123]().
- **Layout Logic**: It calculates row and column positions for nodes to represent diverging paths, using `BRANCH_COLORS` to distinguish between different story threads [web/src/features/interactive/components/BranchTimeline.tsx:92-99]().
- **Interaction**: Users can click nodes to switch the active branch via `onSwitchBranch`, which calls the backend `switchInteractiveBranch` API [web/src/features/interactive/api.ts:227-231]().

### Creating Branches
Branches are created via the `CreateBranchDialog`. The backend creates a new pointer in the story's JSONL journal, effectively "forking" the narrative state from a specific `turn_id` [web/src/features/interactive/api.ts:219-225]().

### Technical Space Mapping: Branching
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Branch Summary** | `BranchSummary` | [web/src/features/interactive/types.ts:5-23]() |
| **Graph Node** | `PlotNode` | [web/src/features/interactive/components/BranchTimeline.tsx:7]() |
| **API Handler** | `HandleInteractiveBranchCreate` | [internal/api/routes.go:121]() |
| **Logic Layer** | `interactive.Store.CreateBranch` | [internal/interactive/story.go:37]() |

Sources: [web/src/features/interactive/components/BranchTimeline.tsx:1-120](), [web/src/features/interactive/api.ts:219-231](), [internal/api/routes.go:120-125]()

## Story Picker & Setup Panel

The entry point for Interactive Mode is the `StoryPicker`, which allows users to switch between existing stories or initiate a new one.

### New Story Setup
When creating a story, the `NewStorySetupPanel` (and the `createInteractiveStory` API) allows configuration of the "Narrative DNA":
- **Story Teller & Director**: Selection of the AI personas that will drive the prose and the logic [web/src/features/interactive/api.ts:17-23]().
- **Opening Configuration**: Support for `ai` (generated), `preset` (pre-defined templates), or `custom` opening text [web/src/features/interactive/types.ts:46-53]().
- **Actor Traits**: The system can roll initial state for characters based on the Director's `ActorStateModule` [internal/app/interactive_app_service.go:124-143]().

### Narrative Style Injection
The `InteractiveAppService` in the backend ensures that if a Director has a preferred narrative style (Teller), it is automatically applied to new stories unless overridden by the user [internal/app/interactive_app_service.go:167-169]().

Sources: [web/src/features/interactive/components/StoryPicker.tsx:1-50](), [web/src/features/interactive/api.ts:17-31](), [internal/app/interactive_app_service.go:72-122](), [web/src/features/interactive/types.ts:46-53]()

## Backend Orchestration

The `InteractiveAppService` acts as the bridge between the HTTP handlers and the `interactive.Store` domain logic.

### System Interaction Diagram
The following diagram illustrates how a user request to create a story flows through the system.

```mermaid
sequenceDiagram
    participant UI as NewStorySetupPanel
    participant API as api.ts (createInteractiveStory)
    participant H as handlers.HandleInteractiveStoryCreate
    participant S as InteractiveAppService
    participant Store as interactive.Store

    UI->>API: POST /api/interactive/stories {title, teller_id, ...}
    API->>H: Request JSON
    H->>S: CreateInteractiveStoryContext(ctx, req)
    S->>S: withStoryDirectorDefaults(req)
    Note over S: Resolves Narrative Style & Image Presets
    S->>Store: CreateStory(req)
    Store->>Store: Initialize story-xxx.jsonl
    Store-->>S: StorySummary
    S-->>H: StorySummary
    H-->>UI: 201 Created
```

Sources: [internal/app/interactive_app_service.go:76-122](), [internal/api/routes.go:117-118](), [web/src/features/interactive/api.ts:17-23]()

### Entity Relationship: Interactive Domain
This diagram maps the Go structures to their roles in the interactive narrative pipeline.

```mermaid
classDiagram
    class App {
        +interactiveApp: InteractiveAppService
    }
    class InteractiveAppService {
        +store(): interactive.Store
        +CreateInteractiveStory()
        +SelectInteractiveStory()
    }
    class Store {
        +root: string
        +storyJournals: map[string]storyJournalHandle
        +CreateStory()
        +Index()
    }
    class StorySummary {
        +ID: string
        +Title: string
        +StoryTellerID: string
        +StoryDirectorID: string
    }
    
    App *-- InteractiveAppService
    InteractiveAppService --> Store : manages
    Store ..> StorySummary : produces
```

Sources: [internal/app/app.go:84](), [internal/app/interactive_app_service.go:22-26](), [internal/interactive/story.go:37-45](), [web/src/features/interactive/types.ts:5-23]()

---

# Page: Setting Panel, Lore & Preset Configuration

# Setting Panel, Lore & Preset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handler_lore_image_test.go
- internal/api/handlers/handler_lore.go
- internal/interactive/director_modules.go
- internal/interactive/director_modules_test.go
- web/src/components/resource-directory/ResourceDirectory.tsx
- web/src/components/resource-directory/resource-directory.test.tsx
- web/src/components/resource-directory/types.ts
- web/src/features/interactive/components/SettingPanel.test.tsx
- web/src/features/interactive/components/SettingPanel.tsx
- web/src/features/interactive/components/SettingPanelTellerEditor.test.tsx
- web/src/features/interactive/components/SettingPanelTellerEditor.tsx
- web/src/features/interactive/components/preset-config/PresetConfigSectionEditor.tsx
- web/src/features/interactive/components/preset-config/visual-editors.tsx
- web/src/features/interactive/components/setting-panel/ImagePresetEditor.tsx
- web/src/features/interactive/components/setting-panel/LoreEditor.tsx
- web/src/features/interactive/components/setting-panel/PresetSettingsPanel.tsx
- web/src/features/interactive/components/setting-panel/preset-directory-sections.tsx
- web/src/features/interactive/components/story-director/ModuleConsole.tsx
- web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx
- web/src/features/interactive/components/story-director/constants.ts
- web/src/features/interactive/components/story-director/utils.ts
- web/src/i18n/locales/en-US/common.ts
- web/src/i18n/locales/en-US/settingPanel.ts
- web/src/i18n/locales/zh-CN/common.ts
- web/src/i18n/locales/zh-CN/settingPanel.ts
- web/src/lib/api-client/lore.test.ts
- web/src/lib/api-client/lore.ts

</details>



The **Setting Panel** is the central management interface for narrative assets and engine configurations in Denova's Interactive Mode. It provides specialized editors for world-building (Lore), narrative personas (Creator), and game mechanics (Presets).

## Setting Panel Orchestration

The `SettingPanel` component acts as a router that switches between three primary operational modes: `lore`, `creator`, and `teller`.

| Mode | Component | Purpose |
|:---|:---|:---|
| `lore` | `LoreSettingPanel` | Manages the project's knowledge base (characters, world, items). |
| `creator` | `LoreSettingPanel` | Edits `CREATOR.md`, the high-level project instruction file. |
| `teller` | `PresetSettingsPanel` | Configures narrative styles, story directors, and image presets. |

[web/src/features/interactive/components/SettingPanel.tsx:53-114]()

### Data Flow: Mode Switching
The panel utilizes a `FeaturePageShell` with a `ResourceDirectory` sidebar for navigation. Selecting an item in the directory updates the active draft in the right-hand editor pane.

```mermaid
graph TD
    subgraph "SettingPanel (web/src/features/interactive/components/SettingPanel.tsx)"
        A["Mode Switcher"] -->|"mode='lore'"| B["LoreSettingPanel"]
        A -->|"mode='teller'"| C["PresetSettingsPanel"]
        
        subgraph "Lore & Creator View"
            B --> D["ResourceDirectory"]
            B --> E["LoreEditor / CreatorEditor"]
        end
        
        subgraph "Preset View"
            C --> F["ResourceDirectory"]
            C --> G["TellerEditor / StoryDirectorEditor / ImagePresetEditor"]
        end
    end
    
    D -->|"onSelectItem"| E
    F -->|"onSelectItem"| G
```
Sources: [web/src/features/interactive/components/SettingPanel.tsx:95-114](), [web/src/features/interactive/components/SettingPanel.tsx:116-160]()

---

## Lore & Creator Configuration

### LoreEditor
The `LoreEditor` manages `LoreItem` entities. It supports two editing modes: a rich-text editor (`MarkdownRichEditor`) for structured writing and a raw text area for direct Markdown manipulation.

**Key Features:**
- **Metadata Management:** Controls `enabled` status, `type` (character, location, etc.), and `importance` (major, important, minor) [web/src/features/interactive/components/setting-panel/LoreEditor.tsx:127-140]().
- **Image Integration:** Allows generating images via AI or manual upload. The `LoreImageCompactControl` provides a preview and management interface [web/src/features/interactive/components/setting-panel/LoreEditor.tsx:97-108]().
- **Resident Memory Warning:** Displays a warning if the total size of "resident" lore items exceeds `LORE_RESIDENT_TOTAL_WARNING_BYTES` (approx. 100KB), as these are always injected into the LLM context [web/src/features/interactive/components/setting-panel/LoreEditor.tsx:75-75]().

### Config Manager Agent
Both Lore and Preset modes include a `ConfigManagerChat`. This is a specialized agent interface that allows users to modify settings via natural language commands (e.g., "Create a new character named Lin Chuan who is a cautious swordsman").

Sources: [web/src/features/interactive/components/SettingPanel.tsx:11-11](), [web/src/i18n/locales/zh-CN/settingPanel.ts:6-9]()

---

## Preset & Teller Configuration

The "Teller" mode (Presets) manages the narrative engine's behavior through several interconnected modules.

### SettingPanelTellerEditor (Narrative Styles)
The `TellerEditor` configures how the AI "tells" the story.
- **Prompt Slots:** Narrative styles consist of multiple `TellerPromptSlot` items. Each slot can target the `system` prompt or the `turn_context` [web/src/features/interactive/components/SettingPanelTellerEditor.tsx:32-34]().
- **Style References:** Users can upload or reference text files to serve as few-shot examples for the AI to emulate a specific writing style [web/src/features/interactive/components/SettingPanelTellerEditor.tsx:57-68]().

### StoryDirectorEditor
The `StoryDirector` is the "Dungeon Master" agent. The editor manages:
- **Module References:** Links the director to specific `Narrative Styles`, `Event Packages`, `Rule Systems`, and `Actor States` [web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx:93-110]().
- **Strategy Planning:** Configures `planning_templates` for how the director should think and brief the writing agent [web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx:48-53]().

### PresetConfigSectionEditor
A generic container used for managing lists of complex configurations, such as `Event Cards` or `Actor State Templates`. It handles the lifecycle of adding, deleting, and validating nested JSON fragments.

Sources: [web/src/features/interactive/components/preset-config/PresetConfigSectionEditor.tsx]() (referenced), [web/src/features/interactive/components/preset-config/visual-editors.tsx:20-88]()

---

## Three-Way Rebase Pipeline

To support concurrent edits (e.g., a user editing a lore item while an Agent is simultaneously updating it), Denova implements a three-way rebase pipeline.

### Implementation Logic
When a save operation occurs, the system checks for conflicts by comparing the current draft, the original base version, and the latest version from the server.

1. **Text Rebase:** Uses `rebaseText` for Markdown content [web/src/features/interactive/components/SettingPanel.tsx:7-7]().
2. **JSON Rebase:** Uses `rebaseJSONValue` for structured data like Actor States or Event Packages [web/src/features/interactive/components/SettingPanel.tsx:7-7]().
3. **Recovery Wrapper:** `rebaseTextWithRecovery` and `rebaseJSONWithRecovery` ensure that if a merge fails, the user's local changes are preserved in a conflict state rather than overwritten [web/src/features/interactive/components/SettingPanel.tsx:8-8]().

### Conflict Resolution Flow
```mermaid
sequenceDiagram
    participant UI as SettingPanel
    participant R as RebaseEngine (lib/three-way-rebase)
    participant API as Backend API
    
    UI->>API: readProjectFile (Base Version)
    Note over UI: User makes edits
    Agent->>API: updateProjectLoreItem (Concurrent Edit)
    UI->>API: saveProjectFile (User's Draft)
    API-->>UI: Error 409 Conflict (New Server Version)
    UI->>R: rebaseText(base, server, draft)
    R-->>UI: Merged Content
    UI->>API: saveProjectFile (Merged Version)
```
Sources: [web/src/features/interactive/components/SettingPanel.tsx:5-8](), [web/src/features/interactive/components/SettingPanel.test.tsx:7-7]()

---

## Data Schema & Types

### Preset Modules
Presets are categorized into several types, often with "Built-in" vs "Custom" distinctions.

| Entity | Code Identifier | File Path |
|:---|:---|:---|
| Event Package | `EventPackageModule` | `web/src/features/interactive/types.ts` |
| Rule System | `RuleSystemModule` | `web/src/features/interactive/types.ts` |
| Actor State | `ActorStateModule` | `web/src/features/interactive/types.ts` |
| Story Director | `StoryDirector` | `web/src/features/interactive/types.ts` |

### Visual Editors
Visual editors provide a GUI for complex JSON structures:
- **EventPackageVisualEditor:** Manages `TellerEventCard` lists with fields for `intensity`, `category`, and `trigger scenes` [web/src/features/interactive/components/preset-config/visual-editors.tsx:20-53]().
- **ActorStateVisualEditor:** Manages `ActorStateTemplate` and `ActorStateInitialActor` definitions [web/src/features/interactive/components/preset-config/visual-editors.tsx:120-149]().

Sources: [web/src/features/interactive/components/preset-config/visual-editors.tsx](), [internal/interactive/director_modules.go]() (referenced)

---

# Page: Actor State & Story State Ledger

# Actor State & Story State Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/interactive/actor_state.go
- internal/interactive/actor_state_presets.go
- internal/interactive/actor_state_runtime_context.go
- internal/interactive/actor_state_v2_test.go
- internal/interactive/actor_traits_test.go
- internal/interactive/state_schema_adaptation_test.go
- internal/interactive/state_schema_adaptation_validation.go
- internal/interactive/turn_state_update_diagnostics.go
- internal/interactive/turn_state_updates.go
- internal/interactive/turn_state_updates_test.go
- internal/interactive/turn_submission.go
- internal/interactive/turn_submission_decode.go
- internal/interactive/turn_submission_diagnostics_test.go
- internal/interactive/turn_submission_test.go
- web/src/features/interactive/components/preset-config/actor-state-explorer/ActorStateExplorer.test.tsx
- web/src/features/interactive/components/preset-config/actor-state-explorer/detail/FieldDetailEditor.tsx
- web/src/features/interactive/components/story-state/StateDisplayPreferenceMenu.tsx
- web/src/features/interactive/components/story-state/StoryStateLedger.test.tsx
- web/src/features/interactive/components/story-state/StoryStateLedger.tsx
- web/src/features/interactive/components/story-state/display-preference.test.ts
- web/src/features/interactive/components/story-state/display-preference.ts
- web/src/features/interactive/components/story-state/model.test.ts
- web/src/features/interactive/components/story-state/model.ts
- web/src/i18n/locales/en-US/snapshot.ts
- web/src/i18n/locales/zh-CN/snapshot.ts

</details>



The **Actor State** system provides a structured, schema-driven framework for tracking narrative variables in Interactive Mode. It ensures that both the LLM "Director" and the human player share a consistent understanding of character attributes (e.g., HP, inventory), world flags, and story progress. The **Story State Ledger** is the UI component responsible for rendering these states and their turn-by-turn deltas.

## 1. Actor State Schema

Denova uses a template-based schema to define the shape of story data. This schema is frozen into a `ActorStateSchemaSnapshot` at story creation to ensure long-term stability [internal/interactive/actor_state.go:112-121]().

### Core Entities
- **ActorStateTemplate**: Defines a set of fields shared by a category of actors (e.g., "Protagonist", "NPC") [internal/interactive/actor_state.go:28-37]().
- **ActorStateField**: A specific attribute with a type (`number`, `string`, `bool`, `enum`, `object`, `list`) and optional constraints like `min`/`max` or `options` [internal/interactive/actor_state.go:82-106]().
- **ActorStateInitialActor**: Defines the starting actors and their initial values when a story begins [internal/interactive/actor_state.go:144-151]().

### Natural Language to Code Entity Mapping

| Concept | Code Entity (Go) | Frontend Component |
| :--- | :--- | :--- |
| **Character Attribute** | `ActorStateField` | `FieldDetailEditor` |
| **Character Class/Type** | `ActorStateTemplate` | `ActorStateExplorer` |
| **Specific Character** | `ActorStateInitialActor` | `ActorArchiveList` |
| **State Change** | `ActorStateOp` | `ChangesSummary` |

### Field Display Metadata
Fields include optional hints for the UI ledger:
- `Group`: Clusters fields under a named section (e.g., "Inventory", "Vitals") [internal/interactive/actor_state.go:104]().
- `Display`: Pins the renderer type (`stat`, `inline`, `block`, `list`) [internal/interactive/actor_state.go:105]().

Sources: [internal/interactive/actor_state.go:15-106](), [web/src/features/interactive/components/preset-config/actor-state-explorer/detail/FieldDetailEditor.tsx:16-17]()

---

## 2. Turn State Update Pipeline

When a turn is submitted, the system processes state changes through a multi-stage pipeline to ensure they conform to the schema and narrative rules.

### The Submission Lifecycle
1. **Input Decoding**: `TurnSubmissionInput` receives `StateUpdates` from the agent [internal/interactive/turn_submission.go:72-77]().
2. **Normalization**: Target paths are resolved against the `ActorState` system [internal/interactive/turn_submission.go:151]().
3. **Compilation**: `CompileTurnStateUpdates` applies the updates to the `CurrentState`, factoring in TRPG rule resolutions (e.g., consuming resources if a check failed) [internal/interactive/turn_submission.go:156]().
4. **Validation**: The system checks for type mismatches, out-of-bounds numbers, or invalid enum options [internal/interactive/state_schema_adaptation_validation.go:80-141]().

### State Update Data Flow
```mermaid
graph TD
    subgraph "Agent Space (JSON)"
        A["submit_interactive_turn"] -->|StateUpdates| B["TurnSubmissionInput"]
    end

    subgraph "Go Backend (Logic)"
        B --> C["PrepareTurnSubmission"]
        C --> D["CompileTurnStateUpdates"]
        D --> E["validateAdaptedActorStateSystem"]
        E -->|Success| F["PreparedTurnSubmission"]
        E -->|Failure| G["TurnSubmissionDiagnostic"]
    end

    subgraph "Frontend Space (UI)"
        F --> H["StoryStateLedger"]
        G --> I["TurnStatusIndicator (Error)"]
    end
```
Sources: [internal/interactive/turn_submission.go:136-170](), [internal/interactive/state_schema_adaptation_validation.go:8-58]()

---

## 3. Story State Ledger (UI)

The `StoryStateLedger` is the primary interface for viewing character and world status. It is pinned to the end of the narrative stream in the Story Stage [web/src/features/interactive/components/story-state/StoryStateLedger.tsx:59-65]().

### Presentation Modes
Users can toggle between four display preferences via `StateDisplayPreferenceMenu` [web/src/features/interactive/components/story-state/display-preference.ts:4]():
- **Preview**: Shows only the first two ordered groups (e.g., HP and Location) [web/src/features/interactive/components/story-state/StoryStateLedger.tsx:62-63]().
- **Expanded**: Shows all groups and detailed character descriptions.
- **Collapsed**: Minimizes the ledger to a status header.
- **Director-Only**: Hides the ledger entirely from the main story view.

### State Delta Rendering
The ledger highlights changes from the current turn:
- **Summary Row**: A high-level list of what changed (e.g., "HP -10") [web/src/features/interactive/components/story-state/StoryStateLedger.tsx:156-157]().
- **Field Chips**: Individual fields show "change chips" next to values that were updated in the last turn [web/src/features/interactive/components/story-state/StoryStateLedger.tsx:63-64]().

### Custom Layouts
Users can customize the order of sections and fields. These preferences are stored in `localStorage` per story and template [web/src/features/interactive/components/story-state/layout-preference.ts](). The `StateLayoutEditor` allows drag-and-drop reordering of groups [web/src/features/interactive/components/story-state/StoryStateLedger.tsx:30]().

Sources: [web/src/features/interactive/components/story-state/StoryStateLedger.tsx:107-153](), [web/src/features/interactive/components/story-state/display-preference.ts:1-33]()

---

## 4. State Schema Adaptation

The "Director" agent has the authority to adapt the schema dynamically if the story evolves (e.g., adding a "Sanity" stat in a horror branch).

### Adaptation Mechanism
- **ApplyActorStateSchemaAdaptation**: Merges new field or template definitions into the existing `StoryDirectorActorStateSystem` [internal/interactive/state_schema_adaptation_test.go:64-67]().
- **Foundation Protection**: The system prevents the removal of "foundational" actors like the `protagonist` or `story_context` to prevent runtime crashes [internal/interactive/state_schema_adaptation_validation.go:87-89]().
- **TRPG Safety**: If a field is bound to a TRPG rule (e.g., a "Strength" field used for checks), the system rejects any adaptation that would remove or break that binding [internal/interactive/state_schema_adaptation_test.go:104-109]().

### System Architecture: State Management
```mermaid
classDiagram
    class ActorStateSchemaSnapshot {
        +int Version
        +StoryDirectorActorStateSystem System
        +map LegacyFieldPaths
    }
    class StoryDirectorActorStateSystem {
        +ActorStateTemplate[] Templates
        +ActorStateInitialActor[] InitialActors
    }
    class ActorStateTemplate {
        +string ID
        +ActorStateField[] Fields
    }
    class ActorStateField {
        +string Name
        +string Type
        +string Group
        +string Display
    }
    class TurnSubmissionContext {
        +map CurrentState
        +RuleResolution RuleResolution
    }

    ActorStateSchemaSnapshot *-- StoryDirectorActorStateSystem
    StoryDirectorActorStateSystem *-- ActorStateTemplate
    ActorStateTemplate *-- ActorStateField
    TurnSubmissionContext --> StoryDirectorActorStateSystem : Validates Against
```
Sources: [internal/interactive/actor_state.go:22-37](), [internal/interactive/actor_state.go:112-121](), [internal/interactive/turn_submission.go:79-88]()

---

## 5. Internationalization (i18n)

The ledger utilizes a comprehensive mapping of internal field keys to localized strings. This allows the LLM to work with stable English keys (e.g., `hp`, `inventory`) while the user sees localized labels (e.g., `体力`, `物品`) [web/src/i18n/locales/zh-CN/snapshot.ts:93-113]().

Key localization categories include:
- **Vitals**: `hp`, `mp`, `health` [web/src/i18n/locales/en-US/snapshot.ts:93-95]().
- **World**: `location`, `scene`, `atmosphere` [web/src/i18n/locales/en-US/snapshot.ts:96-119]().
- **Mechanics**: `action_space`, `rule_checks`, `difficulty` [web/src/i18n/locales/en-US/snapshot.ts:124-144]().

Sources: [web/src/i18n/locales/en-US/snapshot.ts:1-156](), [web/src/i18n/locales/zh-CN/snapshot.ts:1-156]()

---

# Page: Agent Core & Execution Engine

# Agent Core & Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- agent/capability_state.go
- agent/definition_engine.go
- agent/definition_engine_admission.go
- agent/definition_engine_context.go
- agent/goal.go
- agent/goal/evaluation.go
- agent/goal/goaltest/contract.go
- agent/goal/standard.go
- agent/goal/standard_test.go
- agent/goal_custom_test.go
- agent/interaction.go
- agent/interaction_test.go
- agent/tool_arguments.go
- agent/tools/ask_tool.go
- agent/tools/ask_tool_test.go
- agent/tools/schema_contract_test.go
- agent/tools/task_local_executor_interaction_test.go
- docs/agent-prompt-architecture-audit.md
- internal/api/handlers/handler_skills.go
- internal/app/agent_turn_recovery.go
- internal/app/interactive/conversation.go
- internal/app/interactive_agent_cycle.go
- web/src/features/agents/AgentsView.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



The **Agent Core** is a provider-neutral execution framework located in the `agent` Go module. It manages the full lifecycle of an agent run, from context assembly and tool orchestration to interaction handling and state persistence. By decoupling the agent logic from specific LLM providers (e.g., Anthropic, OpenAI), Denova ensures a consistent execution environment regardless of the underlying model.

### System Architecture Overview

The core engine operates on a request-response cycle where each "Turn" involves assembling a prompt, calling a model, executing tools, and managing human-in-the-loop interactions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Message"]
        SystemPrompt["System Instructions"]
        Context["Context Fragments (AGENTS.md, etc)"]
    end

    subgraph "Code Entity Space (agent module)"
        Engine["definitionEngine [agent/definition_engine.go]"]
        Session["Session [agent/session]"]
        Registry["Tool Registry [agent/registry.go]"]
        Loop["modelToolLoop [agent/definition_engine_context.go]"]
    end

    UserRequest --> Engine
    SystemPrompt --> Engine
    Context --> Engine
    
    Engine --> Loop
    Loop --> Registry
    Loop --> Session
    
    Registry --> ToolExec["Tool Execution [agent/tools]"]
    Session --> Journal["Session Journal (JSONL)"]
```
**Sources:** [agent/definition_engine.go:69-80](), [agent/definition_engine_context.go:189-202](), [agent/interaction.go:1-20]()

---

### Core Components

#### 1. The Execution Engine (`definitionEngine`)
The `definitionEngine` is the primary orchestrator. It is responsible for:
*   **Transcript Management:** Maintaining the `engineTranscript`, which tracks message history and fingerprints for caching [agent/definition_engine.go:32-53]().
*   **Interaction Resolution:** Validating and processing `InteractionRequest` objects (like `ask` or `permission` prompts) [agent/interaction.go:83-89]().
*   **State Recovery:** Decoding snapshots to resume agent runs from specific checkpoints [agent/definition_engine.go:115-118]().

#### 2. Context Assembly & Prompting
Denova uses a layered approach to build the model's context window. It differentiates between stable context (cache-friendly) and dynamic turn-based context.
*   **Leading Messages:** High-priority instructions like `AGENTS.md` and `CREATOR.md` are injected as early messages to maximize cache hits [docs/agent-prompt-architecture-audit.md:42-43](), [agent/definition_engine_context.go:166-181]().
*   **Final User Prefix:** Dynamic context related to the current turn is appended just before the user's request [agent/definition_engine_context.go:141-147]().

#### 3. Tool & Skill System
Tools are the primary way agents interact with the system.
*   **Strict Schema Enforcement:** Denova uses JSON Schema to define tool inputs, ensuring models provide structured data that the backend can parse [agent/tool_arguments.go:50-59]().
*   **Resilience:** The engine supports `oneOf` operation branches and partial success in batch tool executions, preventing a single malformed argument from failing an entire sequence [agent/tools/schema_contract_test.go:30-45](), [docs/agent-prompt-architecture-audit.md:45-46]().

---

### Execution Lifecycle

The execution follows a strictly defined path to ensure safety and predictability:

| Phase | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Prepare** | Materializes the agent definition, tools, and context fragments. | `prepareDefinitionBase` [agent/definition_engine.go:162-179]() |
| **Assemble** | Constructs the message list for the LLM, handling placement (Leading vs. Final). | `assembleCycleMessages` [agent/definition_engine_context.go:129-161]() |
| **Loop** | Executes the Model-Tool cycle until completion or interrupt. | `modelToolLoop` [agent/definition_engine_context.go:189-202]() |
| **Commit** | Persists the outcome and updates the session journal. | `CommitAgentCycle` [internal/app/interactive/conversation.go:154-157]() |

**Sources:** [agent/definition_engine.go:82-109](), [internal/app/interactive/conversation.go:138-149]()

---

### Permission & Interaction Model

Denova implements a robust Human-in-the-Loop (HITL) model. When an agent requires sensitive access or missing information, it suspends execution.

*   **Ask Tool:** Used for multi-choice or free-text questions. It uses a `oneOf` schema to separate `allow_free_text` from `options` [agent/tools/ask_tool.go:131-135]().
*   **Permission Fences:** Before executing "unsafe" tools (like shell commands), the engine emits a `PermissionPresentation` request [agent/interaction.go:62-79]().
*   **Durable Resolutions:** Interactions are correlated by stable IDs, allowing them to be resolved even if the agent definition changes mid-wait [agent/interaction_test.go:85-117]().

```mermaid
sequenceDiagram
    participant M as LLM
    participant E as Engine
    participant T as Tool (e.g. Shell)
    participant U as User (UI)

    M->>E: Call Tool: bash_execute
    E->>E: Check Permission Policy
    E->>U: InteractionRequest (Permission)
    U->>E: InteractionResponse (Allow)
    E->>T: Execute Command
    T-->>E: Result
    E-->>M: Tool Feedback
```
**Sources:** [agent/interaction.go:83-89](), [agent/tools/ask_tool.go:64-70]()

---

### Child Pages

*   **[Agent Lifecycle & Session Management](#4.1)**: Deep dive into the append-only JSONL journal and message wire formats.
*   **[Agent Tools & Skill System](#4.2)**: Detailed catalog of built-in tools and the permission fence architecture.
*   **[Agent Prompts & Context Assembly](#4.3)**: Technical details on prompt composition and cache-optimized placement.
*   **[LLM Providers & Protocol Adapters](#4.4)**: How the core communicates with Anthropic, OpenAI, and DeepSeek.
*   **[Agent Configuration & Registry](#4.5)**: Managing agent settings, approval modes, and tool parallelism.

**Sources:** [web/src/features/agents/AgentsView.tsx:24-25](), [web/src/features/skills/SkillsView.tsx:89-91]()

---

# Page: Agent Lifecycle & Session Management

# Agent Lifecycle & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- design-qa.md
- internal/agents/chat/display.go
- internal/agents/chat/display_test.go
- internal/agents/conversation/session.go
- internal/agents/session/display.go
- internal/agents/session/domain_commit.go
- internal/agents/session/journal.go
- internal/agents/session/journal_append_test.go
- internal/agents/session/journal_apply.go
- internal/agents/session/journal_projection.go
- internal/agents/session/journal_refresh.go
- internal/agents/session/journal_replay.go
- internal/agents/session/session.go
- internal/agents/session/types.go
- internal/api/agentui/message.go
- internal/api/agentui/message_test.go
- internal/api/handler_session_test.go
- internal/api/handlers/handler_agent_session.go
- internal/api/handlers/handler_session.go
- web/src/components/Chat/AskInteractionCard.tsx
- web/src/features/versions/components/version-diff-dialog.tsx
- web/src/hooks/use-agent-runtime-recovery.ts
- web/src/hooks/useAgentChat.test.tsx
- web/src/hooks/useAgentChat.ts
- web/src/hooks/useWorkspace.test.tsx
- web/src/hooks/useWorkspace.ts

</details>



This page documents the lifecycle of agent execution within Denova, focusing on how **Agents**, **Runs**, and **Sessions** are managed. It covers the append-only journal architecture, the transformation of raw execution events into displayable UI messages, and the wire format used to communicate with the React frontend.

## Overview

Denova separates the **Canonical Transcript** (what the LLM sees) from the **Display History** (what the user sees). This allows the UI to show rich interactions like tool execution progress, reasoning chains, and human-in-the-loop "Ask" cards without polluting the model's context window.

- **Session**: A durable, append-only record of a conversation, backed by a JSONL journal.
- **Run**: A single execution cycle of an agent (e.g., answering a user prompt). A Run can involve multiple tool calls and sub-agent invocations.
- **Journal**: The source of truth on disk, using `display_patch` and `session_patch` records to avoid rewriting history.

## Data Flow: Event to UI

The following diagram illustrates how an internal agent event (like a tool call) flows from the Go backend to the React frontend.

### Natural Language Space to Code Entity Space: Execution Pipeline

```mermaid
graph TD
    subgraph "Agent Execution (Go)"
        A["agentrun.Event"] -- "Record()" --> B["chat.displayEventRecorder"]
        B -- "AppendDisplayEvent()" --> C["session.Session"]
        C -- "appendJournalRecordLocked()" --> D[("JSONL Journal")]
    end

    subgraph "API & Transport"
        D -- "Replay" --> E["appsvc.AgentSessionHistoryEntry"]
        E -- "MessagesFromHistory()" --> F["agentui.Message"]
        F -- "SSE / JSON" --> G["AgentChatTransport (TS)"]
    end

    subgraph "Frontend UI (React)"
        G -- "useSyncExternalStore" --> H["AgentUIMessageNormalizer"]
        H -- "render" --> I["MessageItem / AskInteractionCard"]
    end

    [internal/agents/run/event.go:1-29]()
    [internal/agents/chat/display.go:108-111]()
    [internal/agents/session/session.go:16-24]()
    [internal/api/agentui/message.go:39-54]()
    [web/src/hooks/useAgentChat.ts:158-165]()
```
**Sources:** `internal/agents/chat/display.go`, `internal/api/agentui/message.go`, `web/src/hooks/useAgentChat.ts`

## The Session Journal (JSONL)

Sessions are stored in the workspace as `.jsonl` files. To ensure performance and data integrity, the journal is **append-only**. Instead of updating existing lines, Denova appends "patch" records.

### Record Types
| Record Type | Description | File Reference |
| :--- | :--- | :--- |
| `session` | The immutable header containing Session ID and Title. | [internal/agents/session/journal.go:46-56]() |
| `message` | A canonical message (User/Assistant/Tool) that the model sees. | [internal/agents/session/session.go:26-29]() |
| `display` | UI-only events like "Thinking" or "Tool Running" status. | [internal/agents/session/journal.go:71-75]() |
| `display_patch` | Updates a previous `display` record (e.g., tool success). | [internal/agents/session/journal.go:87-99]() |
| `session_patch` | Updates session metadata like Title or Config. | [internal/agents/session/journal.go:77-83]() |
| `clear` | A marker indicating the context window was reset. | [internal/agents/session/journal.go:58-62]() |

### Journal Materialization
When a session is loaded, the `session.Session` object replays the journal. `display_patch` records are merged into their target `display` records based on a `TargetRecordID` [internal/agents/session/journal.go:89](). This allows the UI to show the final state of a tool execution even though it was recorded across multiple physical writes.

**Sources:** `internal/agents/session/journal.go`, `internal/agents/session/session.go`, `internal/agents/session/journal_append_test.go`

## Agent UI Wire Format (`agentui.Message`)

The backend converts `session.HistoryEntry` objects into a specific `agentui.Message` format designed for the frontend's AI SDK integration.

### Message Structure
A message consists of `Parts`, which allows a single "Assistant" role message to contain multiple types of data (e.g., text, reasoning, and a tool result).

```go
type Message struct {
	ID       string           `json:"id"`
	Role     string           `json:"role"`
	Metadata map[string]any   `json:"metadata,omitempty"`
	Parts    []map[string]any `json:"parts"`
}
```
[internal/api/agentui/message.go:30-35]()

### Data Types (`DataType`)
The `Parts` field uses specific `type` strings to trigger different UI components in `AgentPanel.tsx`:
- `data-agent-ask`: Renders the `AskInteractionCard` for user approval [internal/api/agentui/message.go:14-14]().
- `data-agent-tool-result`: Displays the output of a tool execution [internal/api/agentui/message.go:24-24]().
- `data-agent-workspace-change`: Triggers a UI refresh or diff view when the agent modifies files [internal/api/agentui/message.go:25-25]().

**Sources:** `internal/api/agentui/message.go`

## Interaction Lifecycle: The "Ask" System

Human-in-the-loop interactions (like tool approvals or clarifying questions) follow a specific state machine managed via `AskInteraction`.

### Ask State Machine
```mermaid
stateDiagram-v2
    [*] --> Pending: RecordDisplayAsk
    Pending --> Answered: RecordDisplayAsk (with Answers)
    Pending --> Cancelled: RecordDisplayAsk (Status: cancelled)
    Answered --> [*]
    Cancelled --> [*]

    note right of Pending
      UI renders AskInteractionCard
      with inputs/buttons
    end note
```
[internal/agents/session/types.go:25-31]()

### Ask Implementation
1. **Creation**: An agent calls a tool that requires approval. The `displayEventRecorder` emits a `RecordDisplayAsk` event [internal/agents/chat/display.go:61-63]().
2. **Frontend Rendering**: The `AskInteractionCard` component detects the `pending` status and renders a form [web/src/components/Chat/AskInteractionCard.tsx:138-146]().
3. **Resolution**: The user submits the form, calling the `onResolve` handler, which hits the `/api/agent/session/:id/ask/answer` endpoint [web/src/components/Chat/AskInteractionCard.tsx:79-101]().
4. **Persistence**: The backend appends a `display_patch` to the journal, marking the interaction as `answered` [internal/agents/session/journal_append_test.go:154-183]().

**Sources:** `web/src/components/Chat/AskInteractionCard.tsx`, `internal/agents/session/types.go`, `internal/agents/session/journal_append_test.go`

## Workspace & Session Integration

Sessions are tightly coupled with the active Workspace. The `useWorkspace` hook manages the project state, while `useAgentChat` handles the active session within that project.

### Session Switching Logic
When a user switches sessions:
1. `useAgentChat` calls `switchSession` [web/src/hooks/useAgentChat.test.tsx:191-195]().
2. The `AgentChatTransport` is reset with the new `sessionId`.
3. `getMessagesPage` is called to populate the initial UI message list from the journal history [web/src/hooks/useAgentChat.test.tsx:206-211]().

**Sources:** `web/src/hooks/useWorkspace.ts`, `web/src/hooks/useAgentChat.ts`, `web/src/hooks/useAgentChat.test.tsx`

---

# Page: Agent Tools & Skill System

# Agent Tools & Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- CLAUDE.md
- agent/permission.go
- agent/tools/filesystem_glob.go
- agent/tools/filesystem_glob_directories.go
- agent/tools/filesystem_grep.go
- agent/tools/filesystem_grep_command.go
- agent/tools/filesystem_grep_command_test.go
- agent/tools/filesystem_grep_normalize.go
- agent/tools/filesystem_grep_policy.go
- agent/tools/filesystem_read_access.go
- agent/tools/read_tool.go
- agent/tools/tool_contract.go
- agent/tools/tools_test.go
- internal/agents/chat/public_interaction.go
- internal/agents/prompts/skills.go
- internal/agents/prompts/skills_test.go
- internal/agents/skillassembly/assembly.go
- internal/agents/skills/runtime_invocation.go
- internal/agents/tools/catalog.go
- internal/agents/tools/catalog_test.go
- internal/api/handlers/handler_skills.go
- skills/config-manager/references/agent-profile.md
- web/src/components/Chat/message-tool-detail.test.tsx
- web/src/components/Chat/message-tool-detail.tsx
- web/src/features/agents/AgentsView.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



The Agent Tools & Skill System provides a provider-neutral framework for extending agent capabilities. It encompasses a built-in catalog of filesystem and system tools, a permission-gated execution environment, and a dynamic "Skill" system that allows users to define custom agent behaviors using Markdown-based instructions and supporting files.

## Tool Catalog & Architecture

Denova implements a structured tool system where each tool is defined by a `ToolDescriptor` and a `ToolDefinition`. The `Catalog` class acts as the central factory for constructing these tools based on the active workspace and agent settings [internal/agents/tools/catalog.go:22-26]().

### Tool Contracts

Tools follow a strict contract defined in the `agent` module. Every tool must provide an `Info` method (returning JSON Schema for the LLM) and a `Run` method for execution [agent/tools/read_tool.go:196-208]().

| Descriptor Field | Purpose | Source |
|:---|:---|:---|
| `Execution` | Defines if a tool runs in parallel or requires exclusive workspace access. | [agent/tools/tool_contract.go:68-114]() |
| `MutationScope` | Indicates if the tool modifies the filesystem, external state, or nothing. | [agent/tools/tool_contract.go:68-114]() |
| `MaxResultBytes` | Enforces a hard limit on the data returned to the model context. | [agent/tools/tool_contract.go:40-43]() |
| `ResultRecoveryKind` | Specifies the capability used to reconstruct results after context pressure. | [agent/tools/tool_contract.go:52-56]() |

### Core Built-in Tools

1.  **Filesystem (Read/Write/Edit/Glob/Grep):** Managed via `workspaceToolsFactory`, providing safe access to the project directory [internal/agents/tools/catalog.go:81-107]().
2.  **Shell (Bash/Pwsh):** Provides controlled command execution. It is marked as `ToolMutationExternal` because commands can affect host state outside the workspace boundary [agent/tools/tool_contract.go:97-114]().
3.  **Web Access:** Includes `web_search` and `web_fetch` using a managed `webaccess.Client` [internal/agents/tools/catalog.go:109-145]().
4.  **Skills:** A specialized tool that allows the agent to discover and invoke user-defined workflows [internal/agents/tools/catalog.go:172-174]().

**Sources:** [agent/tools/tool_contract.go:1-114](), [internal/agents/tools/catalog.go:1-174](), [agent/tools/read_tool.go:1-208]()

---

## Skill System Mechanics

Skills are high-level abstractions that combine prompts, metadata, and optional supporting files into a single deployable unit. They are stored as `SKILL.md` files within the `.denova/skills` directory of a workspace or the user's global config directory [web/src/features/skills/skill-utils.ts:24]().

### Data Flow: Skill Invocation

The following diagram illustrates how a natural language request triggers a Skill through the Go backend entities.

**Diagram: Skill Execution Pipeline**
```mermaid
graph TD
    User["User Request"] -- "Natural Language" --> Session["agent.Session"]
    Session -- "Prompt Assembly" --> Assembler["skillassembly.Assembler"]
    Assembler -- "Fetch Active Skills" --> SkillBackend["novaskills.Backend"]
    
    subgraph "Code Entity Space"
        SkillBackend -- "Load SKILL.md" --> FS["internal/agents/skills/runtime_invocation.go"]
        FS -- "Parse Frontmatter" --> Meta["SkillDocument"]
    end
    
    Meta -- "Inject System Prompt" --> LLM["LLM Provider"]
    LLM -- "tool_call: skill" --> SkillTool["internal/agents/tools/newSkillTool"]
    SkillTool -- "Execute" --> Runner["internal/agents/skills/runtime_invocation.go:Invoke"]
```
**Sources:** [internal/agents/skillassembly/assembly.go:1-20](), [internal/agents/skills/runtime_invocation.go:1-50](), [web/src/features/skills/SkillsView.tsx:15-24]()

### Skill Scopes & Overrides

Skills exist in three scopes, managed by `SkillsView.tsx` [web/src/features/skills/SkillsView.tsx:115-135]():
1.  **Built-in:** Read-only skills provided by Denova.
2.  **User:** Global skills available across all projects.
3.  **Project:** Skills specific to the current workspace.

When a user edits a **Built-in** skill, the system automatically creates a **User** or **Project** scope override, preserving the original while allowing customization [web/src/features/skills/SkillsView.test.tsx:161-165]().

---

## Permission Fences & Safety

Tool execution is governed by a capability-based permission system. The `agent_tools` configuration determines which tools an agent can see and execute [web/src/features/agents/AgentsView.tsx:94-101]().

### Filesystem Safety
The `read` tool uses `ReadAdapter` interfaces to ensure that only authorized paths are accessed. For example, the `LocalTextAdapter` is bound to the workspace root [agent/tools/tools_test.go:41-54](). 

*   **Result Truncation:** Tools like `grep` and `read` enforce a `MaxResultBytes` limit (default 128KB) to prevent context window overflow. If a result is too large, it is truncated with a `[filesystem result truncated...]` marker [agent/tools/tool_contract.go:13-29]().
*   **Mutation Receipts:** Write operations return a `workspace_change.tool_result.v1` envelope, which the UI uses to render diffs and summary cards [web/src/components/Chat/message-tool-detail.test.tsx:107-132]().

**Diagram: Tool Permission & Routing**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Search for TODOs'"]
    end

    subgraph "Code Entity Space"
        Agent["agent.Run"] -- "Check Capability" --> Policy["config.ResolvedAgentToolSettings"]
        Policy -- "Allowed: AgentToolFilesystemRead" --> Catalog["internal/agents/tools/Catalog"]
        Catalog -- "Construct" --> GrepTool["agent/tools/filesystem_grep.go"]
        GrepTool -- "Exec rg" --> Host["OS Process"]
    end

    Req -.-> Agent
```
**Sources:** [agent/tools/tool_contract.go:35-38](), [internal/agents/tools/catalog.go:109-120](), [web/src/features/agents/AgentsView.tsx:94-101]()

---

## Skills View & Management

The `SkillsView` component provides a full IDE-like experience for managing skills, including a file tree for supporting assets [web/src/features/skills/SkillsView.tsx:90-107]().

### Key Components
*   **SkillListPanel:** Navigates between different scopes and categories (e.g., General, Writing, Image) [web/src/features/skills/SkillsView.tsx:23]().
*   **SkillEditor:** A Markdown editor for the primary `SKILL.md` file and its YAML frontmatter [web/src/features/skills/SkillsView.tsx:21]().
*   **SkillConfigPanel:** Manages agent assignments and specific capability toggles (e.g., `writing-workflow`) [web/src/features/skills/SkillsView.tsx:19]().
*   **SkillInstallPanel:** Handles remote skill installation via ZIP or URL [web/src/features/skills/SkillsView.tsx:22]().

### Skill Lifecycle Functions
*   `getSkills(target)`: Fetches a snapshot of all available skills for a given resource target [web/src/lib/api:15]().
*   `saveSkillDocument(...)`: Persists changes to the `SKILL.md` and handles revision conflicts using a three-way rebase strategy [web/src/features/skills/SkillsView.tsx:15-17]().
*   `deleteSkillDocument(...)`: Removes a skill or deletes a user override to restore a built-in default [web/src/features/skills/SkillsView.tsx:15]().

**Sources:** [web/src/features/skills/SkillsView.tsx:1-150](), [web/src/features/skills/skill-utils.ts:1-30](), [web/src/lib/api-client/skills.ts:1-20]()

---

# Page: Agent Prompts & Context Assembly

# Agent Prompts & Context Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agent-package-migration-parity-audit.md
- docs/continual-learning-user-state-design.md
- docs/dynamic-tool-orchestration-design.md
- internal/agents/builder_prompt_test.go
- internal/agents/chat/context_analysis_test.go
- internal/agents/chat/public_events.go
- internal/agents/chat/public_events_test.go
- internal/agents/chat/public_interactive_output.go
- internal/agents/chat/turn_test.go
- internal/agents/context/assembler_test.go
- internal/agents/context/context.go
- internal/agents/conversation/agent_cleanup.go
- internal/agents/conversation/agent_cleanup_test.go
- internal/agents/conversation/conversation_test.go
- internal/agents/conversation/model_context.go
- internal/agents/harnessstate/manager_test.go
- internal/agents/prompts/chat.go
- internal/agents/prompts/product.go
- internal/agents/prompts/product_test.go
- internal/agents/prompts/runtime_contract.go
- internal/agents/prompts/runtime_contract_test.go
- internal/agents/prompts/system.go
- internal/agents/prompts/system_test.go
- internal/agents/subagent_test.go
- internal/agents/tools/workspace_mutation_adapter.go
- internal/agents/tools/workspace_mutation_adapter_test.go
- internal/app/agent_session.go
- internal/app/agent_session_global_test.go
- internal/app/interactive/conversation_context_ledger_test.go
- web/src/features/agents/ContinualLearningPage.tsx
- web/src/features/trajectory/TrajectoryRunList.tsx

</details>



This page details the architecture and implementation of Denova's agent prompting system. It covers how system instructions are composed, how runtime contracts are enforced, and how the context assembler dynamically manages model inputs within token budgets.

## 1. Prompt Architecture & Composition

Denova uses a layered approach to system prompt construction. Every agent, regardless of its specific role, is bound by a **Runtime Contract** that defines core behaviors, followed by role-specific instructions and user-defined extensions.

### 1.1 Composition Hierarchy
The final system prompt is assembled in a specific order to ensure that runtime safety and protocol rules take precedence over custom instructions.

1.  **Runtime Contract**: Defines shared behavior (e.g., tool usage rules, language alignment).
2.  **Output Protocol**: Specifies the exact format the agent must use (e.g., "Output only story prose").
3.  **Built-in System Instruction**: The core logic for the specific `AgentKind` (IDE, Interactive, etc.).
4.  **User State / Custom Prompts**: Optional overrides or additions provided by the user.

| Layer | Source | Enforcement |
| :--- | :--- | :--- |
| **Runtime Contract** | `prompts.runtimeContractForAgent` | Required; cannot be overridden. |
| **Output Protocol** | `prompts.outputProtocolForAgent` | Required; defines the model's terminal output format. |
| **Built-in Logic** | `prompts.ComposeBuiltinSystemInstruction` | Defined in `internal/agents/prompts/`. |
| **User State** | `prompts.AppendUserStatePrompt` | Appended at the end to allow for task-specific guidance. |

**Sources:**
- `internal/agents/prompts/runtime_contract.go:10-35`()
- `internal/agents/prompts/runtime_contract_test.go:23-31`()

### 1.2 Language Alignment
Denova enforces a strict "Input Language Alignment" policy. The agent is instructed to use the same language as the user's current input for all internal reasoning (thinking), streamed updates, and user-facing output, while preserving technical identifiers like JSON keys and code paths [internal/agents/prompts/runtime_contract.go:79-85]().

## 2. Context Assembly Pipeline

The `ContextAssembler` is responsible for transforming raw session history and system fragments into a final payload that fits within the LLM's token limits.

### 2.1 The Assembly Process
The `Assemble` function in `internal/agents/context/context.go` (referenced via `NewAssembler` in `internal/agents/conversation/model_context.go:68-71`()) performs the following steps:
1.  **Fragment Injection**: Combines system prompts, skill definitions, and runtime context.
2.  **Message Selection**: Retrieves the canonical message history from the `session.Store`.
3.  **Budget Auditing**: Evaluates the total token count against the `ModelProfile` limit.
4.  **Truncation**: If the budget is exceeded, the assembler applies truncation strategies to history while attempting to preserve the most recent turns and the original system instructions.

### 2.2 IDE Runtime Context
For the IDE (Writing) mode, the assembler injects specific workspace metadata:
- **Stable Context**: Persistent project rules like `CREATOR.md` and `ideas.md` [internal/agents/prompts/system_test.go:8-25]().
- **Dynamic Context**: Request-scoped information such as the currently focused file and the list of open tabs in the frontend [internal/agents/prompts/product.go:57-70]().

**Sources:**
- `internal/agents/conversation/model_context.go:19-83`()
- `internal/agents/prompts/product.go:25-52`()

## 3. Dynamic Tool Orchestration

Denova supports **Script Tools**, allowing agents to execute JavaScript (via the Goja engine) to orchestrate multiple tool calls in a single turn.

### 3.1 Script Execution Flow
When an agent calls the `script` tool, the `script.Engine` executes the provided JavaScript body. This allows for complex logic like loops, conditional branching, and parallel execution of other tools.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Model["LLM Reasoning"]
    end

    subgraph "Code Entity Space"
        ScriptTool["agent/tools.ScriptTool"]
        Engine["agent/script.Engine (Goja)"]
        Host["ctx.tools.call / parallel"]
        Executor["agent.ToolExecutor"]
        Registry["agent.Registry"]
    end

    User --> Model
    Model -- "calls 'script'" --> ScriptTool
    ScriptTool --> Engine
    Engine -- "evaluates JS" --> Host
    Host -- "re-enters pipeline" --> Executor
    Executor -- "lookup" --> Registry
```

**Sources:**
- `docs/dynamic-tool-orchestration-design.md:91-124`()
- `docs/dynamic-tool-orchestration-design.md:181-193`()

### 3.2 Tool Contracts within Scripts
Scripts interact with the host via `ctx.tools.call(name, input)` and `ctx.tools.parallel(calls)`. Each call returns a structured object containing `ok`, `status`, and `output` [docs/dynamic-tool-orchestration-design.md:208-218]().

## 4. SubAgent & Skill Injection

Denova allows for hierarchical agent delegation. A parent agent (e.g., IDE) can delegate tasks to a SubAgent (e.g., a "Researcher").

### 4.1 Delegation Protocol
The **SubAgent Delegation Contract** is injected into any agent capable of spawning child runs. It mandates:
- Providing self-contained goals and constraints.
- Passing references (paths) instead of copying large file contents.
- Verifying the child's result before reporting back to the user.

**Sources:**
- `internal/agents/prompts/runtime_contract.go:87-93`()
- `internal/agents/subagent_test.go:131-155`()

### 4.2 Skill Injection
Skills are specialized prompts or toolsets loaded dynamically. If a user message includes a `/<skill-name>` trigger, the `PublicEventProjector` and `ContextAssembler` ensure the relevant skill instructions are injected into the system prompt for that turn [internal/agents/prompts/runtime_contract.go:64-65]().

## 5. Prose Style & Narrative Rules

For creative writing tasks, Denova assembles a specific **Prose Style Reference** section.

### 5.1 Style Rules Assembly
The `BuildSystemInstruction` function in `internal/agents/prompts/system.go` aggregates:
- **Global Style**: Applies to all prose (e.g., "maintain a third-person perspective").
- **Scene-Specific Style**: Injected only when the current scene matches a specific reference (e.g., "Fast-paced action" for a combat scene).

```mermaid
graph TD
    subgraph "Prompt Assembly Logic"
        BSI["prompts.BuildSystemInstruction"]
        SRPH["prompts.StyleRulesProtocolHeader"]
        SREI["prompts.StyleRuleEntryInstruction"]
        SRPF["prompts.StyleRulesProtocolFooter"]
    end

    subgraph "Workspace Files"
        StyleMD[".denova/styles/*.md"]
        CreatorMD["CREATOR.md"]
    end

    BSI --> SRPH
    BSI --> SREI
    SREI -- "reads" --> StyleMD
    BSI --> CreatorMD
    BSI --> SRPF
```

**Sources:**
- `internal/agents/prompts/system.go:14-76`()
- `internal/agents/prompts/system.go:102-125`()
- `internal/agents/prompts/system_test.go:49-67`()

## 6. Prompt Architecture Audit Findings

Based on the `agent-package-migration-parity-audit.md` and related tests:
- **Recency Bias**: The system prompt repeats the `currentInputLanguageContract` at the end of the user message in turn-aware conversations to ensure the model follows language rules even with long histories [internal/agents/prompts/runtime_contract.go:73-75]().
- **Tool Result Projection**: The `PublicEventProjector` ensures that tool results (like workspace changes) are projected into the display transcript without duplicating model-only metadata [internal/agents/chat/public_events.go:101-143]().
- **Plan Mode**: When in `Plan Mode`, the system prompt is modified to instruct the agent to use the `ask` tool for clarifications and to wrap its output in `<proposed_plan>` tags [internal/agents/chat/turn_test.go:130-142]().

**Sources:**
- `internal/agents/chat/public_events.go:21-44`()
- `internal/agents/chat/turn_test.go:154-170`()

---

# Page: LLM Providers & Protocol Adapters

# LLM Providers & Protocol Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent/providers/builtin/registry.go
- agent/providers/builtin/registry_test.go
- agent/providers/protocols/anthropicmessages/model_test.go
- agent/providers/protocols/anthropicmessages/models.go
- agent/providers/protocols/anthropicmessages/models_test.go
- agent/providers/protocols/openaichatcompletions/model_test.go
- agent/providers/protocols/openairesponses/model_test.go
- agent/providers/protocols/openairesponses/request.go
- agent/providers/registry.go
- config/model_profiles.go
- config/model_profiles_test.go
- internal/agents/modelio/runtime.go
- internal/app/models/service.go
- internal/app/models/service_test.go
- web/src/components/Editor/editorDecorations.ts
- web/src/components/Editor/editorDialogueDecorations.test.ts
- web/src/components/Editor/editorDialogueDecorations.ts
- web/src/features/settings/ModelDiscoveryInput.tsx
- web/src/features/settings/ModelProfilesEditor.test.tsx
- web/src/features/settings/ModelProfilesEditor.tsx
- web/src/features/settings/api.ts
- web/src/features/settings/model-profiles.ts

</details>



Denova implements a provider-neutral abstraction layer for Large Language Models (LLMs). This system decouples the high-level agent logic from specific API wire formats, allowing the application to support diverse providers like OpenAI, Anthropic, and DeepSeek, as well as local or custom compatible endpoints through a unified configuration and execution pipeline.

## Provider Registry & Architecture

The core of the LLM integration is the `providers.Registry` [agent/providers/registry.go:1](), which manages the mapping between **Providers** (logical service identities), **Protocols** (wire format adapters), and **Model Profiles** (user-defined configurations).

### Key Components

*   **Registry**: The central authority that holds registered `ProtocolAdapter` implementations and `ProviderPreset` definitions [agent/providers/registry.go:18-38]().
*   **Protocol Adapters**: Implementations of the `ProtocolAdapter` interface that know how to translate generic `agent.Message` objects into provider-specific requests (e.g., `openairesponses.ChatModel`) [agent/providers/builtin/registry.go:19-27]().
*   **Provider Presets**: Pre-configured settings for known vendors, including default endpoints and protocol-specific compatibility options (e.g., DeepSeek's specific reasoning replay behavior) [agent/providers/builtin/registry.go:154-177]().
*   **Model Profiles**: User-defined instances of a provider/protocol pair, containing credentials and specific model IDs [config/model_profiles.go:16-35]().

### LLM Adapter Resolution Flow

The following diagram illustrates how a request from an Agent is routed through the registry to a specific protocol adapter.

**LLM Adapter Resolution (Natural Language to Code)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User selects 'DeepSeek' in Settings"]
        AgentReq["Agent needs to generate text"]
    end

    subgraph "Code Entity Space"
        Config["config.ModelProfileSettings"]
        Resolved["config.ResolvedModelSettings"]
        Registry["providers.Registry"]
        Adapter["providers.ProtocolAdapter"]
        Model["agent.ToolCallingChatModel"]
        
        Config -->|ResolveAgentModel| Resolved
        Resolved -->|NewChatModelWithResolvedConfig| Registry
        Registry -->|Lookup| Adapter
        Adapter -->|New| Model
    end

    User -.-> Config
    AgentReq -.-> Model
```
**Sources:** [config/model_profiles.go:86-162](), [internal/agents/modelio/runtime.go:148-160](), [agent/providers/builtin/registry.go:17-39]()

---

## Built-in Protocol Adapters

Denova supports three primary protocols, each handled by a dedicated adapter in `agent/providers/protocols/`.

### 1. OpenAI Chat Completions
The standard `/v1/chat/completions` protocol.
*   **Implementation**: `openaichatcompletions.Adapter` [agent/providers/builtin/registry.go:20]().
*   **Features**: Supports standard tool calling, system messages, and reasoning effort for models like `o1` [agent/providers/protocols/openaichatcompletions/model_test.go:89-107]().

### 2. OpenAI Responses
The newer OpenAI `/v1/responses` API, designed for stateful interactions and complex outputs.
*   **Implementation**: `openairesponses.Adapter` [agent/providers/builtin/registry.go:21]().
*   **Continuation Replay**: Implements byte-for-byte exact replay of previous outputs using `param.Override` to ensure stateless continuation works across tool calls [agent/providers/protocols/openairesponses/request.go:128-175]().

### 3. Anthropic Messages
The `/v1/messages` protocol used by Claude models.
*   **Implementation**: `anthropicmessages.Adapter` [agent/providers/builtin/registry.go:22]().
*   **Thinking Mode**: Supports native Anthropic thinking budgets and adaptive modes [agent/providers/builtin/registry.go:103-112]().

---

## Provider Presets & Compatibility

Denova includes presets that handle the nuances of specific providers. These are defined in `agent/providers/builtin/registry.go`.

| Provider | Default Protocol | Notable Compatibility Settings |
| :--- | :--- | :--- |
| **OpenAI** | `openai-responses` | `prompt_cache_key` body mapping for session affinity [agent/providers/builtin/registry.go:156-167](). |
| **DeepSeek** | `openai-chat` | `ReasoningReplayAlways` and `reasoning_content` field mapping [agent/providers/builtin/registry.go:169-177](). |
| **Anthropic** | `anthropic-messages` | Default max output tokens of 65,536 [agent/providers/builtin/registry.go:179-185](). |
| **Volcengine** | `openai-chat` | Pre-configured Ark API v3 endpoints [agent/providers/builtin/registry.go:203-210](). |

### Reasoning & Thinking Levels
Denova normalizes "Thinking Levels" (e.g., `Low`, `Medium`, `High`) across different provider-specific concepts like "Reasoning Effort" (OpenAI) or "Thinking Budget" (Anthropic) [config/model_profiles_test.go:169-197]().

**Data Flow: Thinking Level Normalization**
```mermaid
graph LR
    subgraph "UI / Config"
        UI["ThinkingLevel (e.g. 'High')"]
    end

    subgraph "Protocol Logic"
        Mapper["mappedEffort / thinkingFields"]
        Wire["Wire Format JSON"]
    end

    UI --> Mapper
    Mapper -->|"OpenAI Responses"| Wire
    Mapper -->|"Anthropic Messages"| Wire
    Mapper -->|"DeepSeek Chat"| Wire
```
**Sources:** [agent/providers/protocols/openaichatcompletions/model_test.go:89-148](), [agent/providers/protocols/openairesponses/model_test.go:22-52]()

---

## Model Profile Configuration

Model profiles are defined in `config.toml` and resolved at runtime.

### Schema
The `ModelProfileSettings` struct defines the configuration for a single model endpoint [config/model_profiles.go:16-35]().

*   **`id`**: Unique identifier for the profile.
*   **`provider`**: The preset ID (e.g., `openai`, `deepseek`).
*   **`protocol`**: The wire format (e.g., `openai-chat`).
*   **`session_key_mapping`**: Configures how the `SessionKey` (used for prompt caching/affinity) is sent to the provider, either in headers or the request body [agent/providers/protocols/openaichatcompletions/model_test.go:27-48]().

### Resolution Logic
`ResolveAgentModel` merges global defaults with specific agent overrides. If a specific agent (e.g., `IDE` or `InteractiveDirector`) doesn't define a `profile_id`, it falls back to the `default` profile [config/model_profiles.go:86-162]().

### Legacy Migration
Denova automatically migrates legacy OpenAI-specific fields (`openai_api_key`, `openai_base_url`) into the generic provider/protocol schema during settings read [config/model_profiles_test.go:12-55]().

---

## Frontend Integration

The `ModelProfilesEditor` component provides the UI for managing these configurations.

*   **Discovery**: The `discoverModels` API calls the backend's `ListModels` method to fetch available models from a provider's `/models` endpoint [web/src/features/settings/api.ts:1-12](), [internal/agents/modelio/runtime.go:204-220]().
*   **Testing**: The `pingModelProfile` API triggers a minimal generation request ("Reply with exactly OK") to verify credentials and connectivity [internal/agents/modelio/runtime.go:148-200]().
*   **Endpoint Defaults**: When a user selects a provider, the editor automatically fills in the default `base_url` and `protocol` based on the `ModelCatalog` fetched from the backend [web/src/features/settings/ModelProfilesEditor.tsx:99-114]().

**Sources:**
- `config/model_profiles.go`
- `agent/providers/registry.go`
- `agent/providers/builtin/registry.go`
- `agent/providers/protocols/openairesponses/request.go`
- `internal/agents/modelio/runtime.go`
- `web/src/features/settings/ModelProfilesEditor.tsx`

---

# Page: Agent Configuration & Registry

# Agent Configuration & Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- config/agent_approval.go
- config/agent_registry.go
- config/agent_registry_test.go
- config/agent_tools.go
- config/agent_tools_test.go
- internal/agents/builder.go
- internal/agents/harness_optimizer_builder_test.go
- internal/agents/skill_catalog_integration_test.go
- internal/agents/toolapproval/policy.go
- internal/agents/toolapproval/policy_test.go
- internal/api/handlers/handler_skills.go
- web/src/components/Chat/ToolApprovalCard.tsx
- web/src/features/agents/AgentsView.tsx
- web/src/features/agents/agent-registry.ts
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US/agents.ts
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN/agents.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



The Agent Configuration and Registry system provides a unified framework for defining, discovering, and configuring the diverse set of AI agents within Denova. It manages the lifecycle of agent definitions, their tool capability ceilings, and the layered settings (Global vs. Workspace) that govern their behavior.

## Agent Registry & Definitions

Denova utilizes a central registry to define the roles and capabilities of various agent kinds. This registry ensures that each agent has a stable identity and a hard ceiling on the tools it can access, regardless of user configuration.

### Agent Kinds
The system categorizes agents into specific "Kinds" which determine their primary function and available toolset:

| Kind | Code Identifier | Primary Purpose |
|:---|:---|:---|
| **Writing Agent** | `AgentKindIDE` | Chapter continuation, file editing, and lore synchronization. [config/agent_registry.go:74-88]() |
| **General Agent** | `AgentKindGeneral` | General-purpose tasks across project directories. [config/agent_registry.go:42-56]() |
| **Interactive Story** | `AgentKindInteractiveStory` | Turn-based narrative generation for game mode. [config/agent_registry.go:90-102]() |
| **Config Manager** | `AgentKindConfigManager` | Managing settings, Skills, and automations via chat. [config/agent_registry.go:104-118]() |
| **Interactive Director** | `AgentKindInteractiveDirector`| Background analysis of actor states and planning. [config/agent_registry.go:120-132]() |
| **Harness Optimizer** | `AgentKindHarnessOptimizer` | Continual learning from trajectories. [config/agent_registry.go:58-72]() |

### Implementation Details
The `AgentKindDefinition` struct in [config/agent_registry.go:27-39]() acts as the source of truth for each agent. It defines:
- **ToolCapabilities**: The authoritative ceiling of tool categories the agent is allowed to use [config/agent_registry.go:32]().
- **Accessors**: Function pointers (e.g., `ModelOverride`, `ToolOverride`) that extract agent-specific settings from the global `Config` object [config/agent_registry.go:33-38]().

**Sources:** [config/agent_registry.go:9-22](), [config/agent_registry.go:27-39](), [config/agent_registry.go:41-140]()

## Tool Configuration & Capability Ceilings

Denova implements a "Capability" system where tools are grouped into logical permissions. This prevents agents from escaping their intended scope even if an LLM attempts to call a tool it shouldn't have.

### Capability Mapping
Capabilities are stable policy names (e.g., `filesystem_read`) rather than concrete tool names (e.g., `read`, `glob`).
- **Filesystem Read**: Includes `read`, `glob`, `grep`. [config/agent_tools.go:8]()
- **Workspace Write**: Includes `write`, `edit`. [config/agent_tools.go:9]()
- **Delegation**: Allows spawning SubAgents via the `task` tool. [config/agent_tools.go:17]()

### Resolution Logic
The `ResolveAgentTools` function calculates the effective permissions for an agent by merging:
1. **Registry Ceiling**: The hard-coded limits for that agent kind. [config/agent_tools.go:182-187]()
2. **Layered Settings**: User or Workspace overrides. [config/agent_tools.go:175-180]()

**Sources:** [config/agent_tools.go:7-26](), [config/agent_tools.go:167-195](), [config/agent_tools_test.go:92-132]()

## Data Flow: From Registry to Runtime

The following diagram illustrates how a requested Agent Kind is transformed into a functional `agent.Definition` with specific tools and prompts.

### Agent Assembly Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User initiates Chat (IDE/Game)"]
    end

    subgraph "Code Entity Space"
        Registry["agentKindRegistry (config/agent_registry.go)"]
        Builder["builder.go (internal/agents)"]
        Settings["AgentToolSettings (config/agent_tools.go)"]
        
        Registry -->|"Lookup Kind"| Builder
        Settings -->|"Resolve Capabilities"| Builder
        
        Builder -->|"Call"| ToolCatalog["agenttoolruntime.NewCatalog (internal/agents/toolruntime)"]
        Builder -->|"Compose"| PromptComp["prompts.ComposeInstruction (internal/agents/prompts)"]
        
        ToolCatalog -->|"Filtered by Capability"| FinalDef["agent.Definition"]
        PromptComp --> FinalDef
    end

    UserRequest --> Registry
```
**Sources:** [config/agent_registry.go:41-140](), [internal/agents/builder.go:54-72](), [config/agent_tools.go:167-195]()

## SubAgent Definitions

SubAgents are specialized agents spawned by a parent agent to handle specific sub-tasks.
- **Inheritance**: SubAgents are constrained by the parent's tool ceiling; they cannot gain capabilities the parent lacks. [web/src/i18n/locales/zh-CN/agents.ts:134]()
- **Delegation**: Managed via the `AgentToolDelegation` capability. [config/agent_tools.go:17]()
- **UI Management**: The `AgentsView` allows users to define custom SubAgents, including their specific System Prompts and model profiles. [web/src/features/agents/AgentsView.tsx:132-153]()

**Sources:** [config/agent_tools.go:17](), [web/src/features/agents/AgentsView.tsx:132-153](), [web/src/i18n/locales/en-US/agents.ts:132-153]()

## AgentsView UI Implementation

The `AgentsView` component provides a centralized interface for managing agent settings across different layers (User vs. Workspace).

### Key Features
- **Layered Settings**: Uses `useLayeredSettingsDraft` to manage unsaved changes and persistence to `config.toml`. [web/src/features/agents/AgentsView.tsx:42-46]()
- **Sectioned Navigation**: Groups settings into Model, Tools, Skills, and Context. [web/src/features/agents/AgentsView.tsx:23]()
- **Tool Toggles**: Renders a list of capabilities derived from the backend manifest via `toolDefinitionsFromManifest`. [web/src/features/agents/AgentsView.tsx:96](), [web/src/features/agents/agent-registry.ts:146-159]()

### Component Interaction Diagram
```mermaid
graph LR
    subgraph "Frontend UI (web/src/features/agents)"
        AV["AgentsView.tsx"]
        ACS["AgentConfigurationSections.tsx"]
        AR["agent-registry.ts"]
    end

    subgraph "Backend API / Config"
        Hertz["API Handlers"]
        Conf["config/agent_tools.go"]
    end

    AV -->|"Uses"| AR
    AV -->|"Renders"| ACS
    AV -->|"Fetch/Save"| Hertz
    Hertz -->|"Read/Write"| Conf
```
**Sources:** [web/src/features/agents/AgentsView.tsx:23-25](), [web/src/features/agents/AgentsView.tsx:92-101](), [web/src/features/agents/agent-registry.ts:56-121]()

## Context & Tool Parallelism

Settings also govern how agents handle their context window and tool execution:
- **Parallelism**: Users can configure `tool_parallelism` to set the maximum concurrent `parallel_read` calls, while maintaining strict barriers for workspace writes. [web/src/i18n/locales/en-US/agents.ts:76]()
- **Compaction**: Agents support automatic context compaction based on a configurable threshold (%) to prevent context overflow. [web/src/i18n/locales/en-US/agents.ts:91-92]()
- **Fragment Limits**: Hard limits on single fragment size (KB) and total turn injection limits to optimize provider costs and performance. [web/src/i18n/locales/en-US/agents.ts:94-98]()

**Sources:** [web/src/i18n/locales/en-US/agents.ts:75-76](), [web/src/i18n/locales/en-US/agents.ts:91-98]()

---

# Page: Backend Services & API Layer

# Backend Services & API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent/go.mod
- agent/go.sum
- cmd/denova/main.go
- cmd/denova/main_test.go
- go.mod
- go.sum
- internal/api/handler_lore_classification_test.go
- internal/api/handlers/handler_interactive.go
- internal/api/routes.go
- internal/api/server.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/i18n/i18n.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- internal/workspace/change/limits_test.go
- internal/workspace/change/service_test.go
- internal/workspace/documentreview/service_test.go
- internal/workspace/documentreview/target.go
- scripts/bootstrap.sh
- scripts/restart-backend.sh
- scripts/restart-dev.ps1
- web/pnpm-lock.yaml
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/types.ts

</details>



The Denova backend is a high-performance Go application built on the **Hertz** HTTP framework. It serves as the orchestration layer between the React frontend and the underlying Agent Core, filesystem, and LLM providers. The backend follows a service-oriented architecture where a central `App` object aggregates specialized domain services.

## Application Architecture

The core of the backend is the `App` struct, which acts as a facade for the entire system. It manages the lifecycle of the agent execution runtime, workspace file watching, and coordinates transitions between different books or projects.

### The App Object
The `App` struct [internal/app/app.go:39-100]() maintains the global state and provides access to specialized services:
*   **Domain Services**: `interactiveApp`, `loreApp`, `automationApp`, `continualLearning`, etc. [internal/app/app.go:84-96]()
*   **Infrastructure**: `executionRuntime` (Agent Core), `projectRegistry` (Workspace tracking), and `terminals` (PTY management). [internal/app/app.go:48-79]()
*   **Concurrency**: Uses `concurrency.Scope` to manage goroutine lifecycles and `sync.RWMutex` for thread-safe state access. [internal/app/app.go:65-99]()

### Backend Service Map
The following diagram bridges the conceptual "Services" to their concrete Go entities and data stores.

**Diagram: Backend Service to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (internal/app)"
        App["App Struct (app.go)"]
        InteractiveSvc["InteractiveAppService (interactive_app_service.go)"]
        ChatSvc["ChatAppService (chat_app_service.go)"]
        AutomationSvc["AutomationService (automation/service.go)"]
    end

    subgraph "Domain Space"
        AgentCore["Agent Execution Runtime"]
        Workspace["Workspace / File System"]
        StoryStore["Story Store (JSONL)"]
    end

    App --> InteractiveSvc
    App --> ChatSvc
    App --> AutomationSvc
    App --> AgentCore
    
    InteractiveSvc --> StoryStore
    ChatSvc --> AgentCore
    App --> Workspace
```
Sources: [internal/app/app.go:39-100](), [internal/app/interactive_app_service.go:22-26](), [internal/app/chat_app_service.go:43-47]()

## API Layer & Routing

The API is served via the Hertz framework, organized into logical route groups under the `/api` prefix [internal/api/routes.go:21]().

### Route Groups
The routing system is partitioned by domain to ensure clear separation of concerns:
*   **Projects**: `/api/projects/:project_id` — File CRUD, book metadata, and lore management. [internal/api/routes.go:41-62]()
*   **Interactive**: `/api/interactive` — Story branching, director controls, and actor state. [internal/api/routes.go:111-135]() (Note: full interactive routes are defined in the handler file).
*   **Agents**: `/api/agent-runs` — Global and project-specific execution traces. [internal/api/routes.go:24, 100]()
*   **Skills**: `/api/projects/:project_id/skills` — Skill installation (ZIP, GitHub, Remote) and management. [internal/api/routes.go:77-89]()
*   **Continual Learning**: `/api/continual-learning` — Harness optimization and trajectory analysis. [internal/api/routes.go:25-40]()

### Communication Protocols
1.  **RESTful JSON**: Standard request/response for configuration and file operations.
2.  **SSE (Server-Sent Events)**: Used for streaming LLM responses, agent tool execution logs, and real-time workspace events. [internal/api/routes.go:31, 92]()

**Diagram: Request Flow (Natural Language to API Handler)**
```mermaid
sequenceDiagram
    participant User as "User Action (UI)"
    participant Hertz as "Hertz Router (routes.go)"
    participant Handler as "API Handler (handlers/)"
    participant Service as "App Service (internal/app/)"
    
    User->>Hertz: POST /api/interactive/stories
    Hertz->>Handler: HandleInteractiveStoryCreate
    Handler->>Service: app.CreateInteractiveStory()
    Service->>Service: withStoryDirectorDefaults()
    Service-->>User: JSON (StorySummary)
```
Sources: [internal/api/routes.go:19-21](), [internal/app/interactive_app_service.go:72-82](), [web/src/features/interactive/api.ts:17-23]()

## Domain Service Overview

### HTTP API Routes & Handlers
Details the Hertz server configuration, middleware (like `ProjectScopeMiddleware`), and the specific handlers for each feature set.  
For details, see [HTTP API Routes & Handlers](#5.1).

### Configuration System
Manages the hierarchical configuration (TOML) that allows settings to be overridden at the global, user, and workspace levels.  
For details, see [Configuration System](#5.2).

### Workspace & File Management
Handles the physical layout of books on disk, provides safe file operations, and powers the "Document Review" system.  
For details, see [Workspace & File Management](#5.3).

### Book & Project Domain
Defines the structure of a Denova project, including chapter management, character cards, and the `CREATOR.md` instruction set.  
For details, see [Book & Project Domain](#5.4).

### Version Control (Git-backed)
Provides an automated snapshot system using a detached Git repository to allow users to undo agent changes or restore previous book states.  
For details, see [Version Control (Git-backed Snapshots)](#5.5).

### Image Generation Service
An adapter-based service that connects to various providers (OpenAI, ComfyUI, etc.) to generate chapter illustrations and character portraits.  
For details, see [Image Generation Service](#5.6).

### Automations System
A background task runner that evaluates triggers and executes "Host Effects" or agent commands based on schedules or workspace events.  
For details, see [Automations System](#5.7).

## Data Integrity & Persistence
The backend prioritizes local-first storage:
*   **JSONL Journals**: Interactive stories and agent sessions are stored as append-only JSONL files to ensure durability and easy replaying [internal/interactive/story.go:48-53]().
*   **TOML Config**: All settings are human-readable and version-controllable.
*   **Concurrency Control**: The `App` uses a `mu sync.RWMutex` to prevent race conditions during workspace transitions or concurrent API calls [internal/app/app.go:99, 153]().

Sources: [internal/app/app.go:39-100](), [internal/api/routes.go:1-115](), [internal/interactive/story.go:37-45](), [internal/app/interactive_app_service.go:22-41]()

---

# Page: HTTP API Routes & Handlers

# HTTP API Routes & Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handler_interactive_test.go
- internal/api/handler_session_test.go
- internal/api/handlers/handler_agent_session.go
- internal/api/handlers/handler_interactive.go
- internal/api/handlers/handler_session.go
- internal/api/routes.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/i18n/i18n.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/types.ts
- web/src/features/versions/components/version-diff-dialog.tsx
- web/src/lib/api-client/types.ts
- web/src/lib/api.ts

</details>



The Denova backend utilizes the **Hertz** high-performance HTTP framework to expose a comprehensive suite of RESTful and streaming APIs. These APIs serve as the primary interface for the React frontend, orchestrating interactions between the user, the workspace filesystem, and the asynchronous agent execution engine.

## Server Architecture & Routing

The server entry point is defined in `internal/api/routes.go`, where the `registerRoutes` function initializes the `handlers.Handler` and configures route groups [internal/api/routes.go:19-20](). The API is structured into functional groups, often scoped by a `project_id` to ensure multi-workspace isolation.

### Middleware & Observability
- **Project Scope Middleware**: Most routes under `/api/projects/:project_id` are wrapped in `apiHandlers.ProjectScopeMiddleware` [internal/api/routes.go:41](). This ensures that the requested project exists and that the handler operates within the correct directory boundary.
- **Request Observability**: The backend uses `slog` for structured logging of API requests and internal state transitions, such as workspace switching [internal/app/app.go:163-168]().

### Route Groups Overview

| Group | Path Prefix | Purpose |
| :--- | :--- | :--- |
| **Workspace** | `/api/projects/:id/files` | CRUD operations on the filesystem, asset resolution, and tree management [internal/api/routes.go:42-46](). |
| **Interactive** | `/api/interactive` | Management of branching stories, Director plans, and turn-based game logic [internal/api/routes.go:118-164](). |
| **Agent Chat** | `/api/projects/:id/agent-chat` | Session creation, message history, and real-time command execution [internal/api/routes.go:111-117](). |
| **Lore & Skills** | `/api/projects/:id/book/lore` | Management of character cards, lore items, and external skill/tool installation [internal/api/routes.go:52-89](). |
| **Versions** | `/api/projects/:id/versions` | Git-backed snapshot creation, diffing, and restoration [internal/api/routes.go:105-110](). |
| **Continual Learning** | `/api/continual-learning` | Trajectory inspection and Harness optimizer streaming for model tuning [internal/api/routes.go:25-40](). |

**Sources:** [internal/api/routes.go:19-164](), [internal/app/app.go:163-168]().

---

## Data Flow: Frontend to Domain Services

Denova follows a tiered architecture where the API handlers act as thin wrappers around the `App` facade, which in turn delegates to specialized domain services.

### System Mapping: API to Code Entities

The following diagram bridges the Natural Language space (API requests) to the Code Entity space (Go Structs and Services).

"API to Service Mapping"
```mermaid
graph TD
    subgraph "HTTP Request Space"
        R1["POST /api/interactive/stories"]
        R2["GET /api/projects/:id/files/file"]
        R3["POST /api/agent-chat/sessions/:id/commands"]
    end

    subgraph "Handler Layer (internal/api/handlers)"
        H1["HandleInteractiveStoryCreate"]
        H2["HandleProjectFileRead"]
        H3["HandleAgentChatCommand"]
    end

    subgraph "Application Facade (internal/app/app.go)"
        App["App struct"]
    end

    subgraph "Domain Service Space"
        S1["InteractiveAppService"]
        S2["ProjectFilesService"]
        S3["AgentChatAppService"]
    end

    R1 --> H1
    R2 --> H2
    R3 --> H3

    H1 --> App
    H2 --> App
    H3 --> App

    App --> S1
    App --> S2
    App --> S3

    S1 --> D1["interactive.Store"]
    S2 --> D2["filewatch.Service"]
    S3 --> D3["agentexecution.Runtime"]
```
**Sources:** [internal/api/routes.go:19-21](), [internal/app/app.go:81-96](), [internal/app/interactive_app_service.go:22-26]().

---

## Interactive Mode Handlers

The Interactive (Game) mode involves complex state management for branching narratives. The backend provides endpoints for story lifecycle, branching, and "Director" orchestration.

### Key Interactive Operations
- **Story Lifecycle**: Handlers like `HandleInteractiveStoryCreate` [internal/api/routes.go:118]() and `HandleInteractiveStorySelect` [internal/api/routes.go:121]() manage the `interactive.Store`, which persists story metadata in `.jsonl` format [internal/interactive/story.go:37-45]().
- **Branching**: The system allows switching between branches via `switchInteractiveBranch` [web/src/features/interactive/api.ts:9]().
- **Snapshot Polling**: The frontend uses `getInteractiveSnapshot` [web/src/features/interactive/api.ts:68]() to poll for state updates. If a turn is pending, the backend returns a status indicating the Agent is still generating [web/src/features/interactive/components/InteractiveLayout.tsx:122-126]().

"Interactive Story Data Flow"
```mermaid
sequenceDiagram
    participant UI as "InteractiveLayout (React)"
    participant API as "Hertz API (internal/api)"
    participant Svc as "InteractiveAppService"
    participant Store as "interactive.Store (Go)"

    UI->>API: POST /api/interactive/stories
    API->>Svc: CreateInteractiveStory(req)
    Svc->>Svc: withStoryDirectorDefaults()
    Svc->>Store: CreateStory(req)
    Store-->>UI: StorySummary (JSON)
    
    UI->>API: GET /api/interactive/stories/:id/snapshot
    API->>Svc: GetInteractiveSnapshot()
    Svc->>Store: StoryContext()
    Store-->>UI: Snapshot (Current State + Graph)
```
**Sources:** [internal/api/routes.go:118-125](), [internal/app/interactive_app_service.go:84-122](), [web/src/features/interactive/api.ts:68-71](), [internal/interactive/story.go:47-53]().

---

## SSE Streaming & Real-time Events

Denova uses Server-Sent Events (SSE) for long-running processes, such as Agent reasoning, Harness optimization, and configuration management.

### Streaming Implementation
1. **Agent Execution**: The `HandleAgentChatCommandStream` [internal/api/routes.go:114]() (referenced in routes) opens a persistent connection. As the `agentexecution.Runtime` processes turns, it pushes `agentui.Message` objects to the client.
2. **Interactive Events**: When a turn is persisted in Game Mode, an `InteractiveTurnPersistedEvent` is emitted [internal/app/interactive_app_service.go:31-41](). This allows the UI to update the `StoryStage` and `BranchTimeline` without a full page reload.
3. **Task Monitoring**: The `HandleConfigManagerTaskStream` [internal/api/routes.go:93]() provides updates on background automation or configuration tasks.

**Sources:** [internal/api/routes.go:93-114](), [internal/app/interactive_app_service.go:31-41](), [web/src/lib/api-client/types.ts:28-52]().

---

## Request & Response Models

The communication protocol is strictly typed using Go structs that are mirrored in TypeScript.

### Messagewire Format
The `ChatMessage` discriminated union in the frontend [web/src/lib/api-client/types.ts:153-166]() corresponds to the display events generated by the backend's session journal. This includes specialized roles like `tool_call`, `ask` (for human-in-the-loop), and `context_compaction` [web/src/lib/api-client/types.ts:82-122]().

### Error Handling & i18n
API errors are localized on the backend before being sent to the client. The `i18n.Localizer` uses the `Accept-Language` header to select between `zh-CN` and `en-US` [internal/i18n/i18n.go:22-39](). Standard error keys like `api.common.invalidRequest` ensure consistent messaging [internal/i18n/i18n.go:80-85]().

**Sources:** [web/src/lib/api-client/types.ts:153-166](), [internal/i18n/i18n.go:22-85]().

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.toml
- config/agent_context.go
- config/agent_context_test.go
- config/config.go
- config/config_test.go
- config/labs.go
- config/labs_test.go
- config/settings.go
- config/settings_test.go
- internal/app/settings_test.go
- web/src/components/workbench/WorkbenchShell.responsive.test.tsx
- web/src/features/settings/SettingsView.tsx
- web/src/features/settings/types.ts
- web/src/i18n/locales/en-US/settings.ts
- web/src/i18n/locales/zh-CN/settings.ts

</details>



The configuration system in Denova implements a robust, multi-layered settings model that allows for fine-grained control over application behavior, ranging from global defaults to workspace-specific overrides. It ensures that security boundaries are respected while providing flexibility for agent-specific tuning and user preferences.

## Layered Settings Model

Denova uses a hierarchical approach to resolve the final "effective" configuration. Settings are merged in order of increasing priority, where higher layers override lower ones.

### Hierarchy of Layers

1.  **Default**: Hardcoded values within the Go source code providing a functional baseline [config/settings.go:22-101](), [config/settings_test.go:15-139]().
2.  **Global (Startup)**: A `config.toml` file located in the application root or next to the executable. This is primarily for bootstrapping parameters like `denova_dir` [config.toml:1-11](), [config/config.go:102-109]().
3.  **User**: A `config.toml` stored in the user's data directory (`<denova_dir>/config.toml`). This contains cross-project preferences like UI themes, font sizes, and API keys [config/config.go:93-96](), [config.toml:5-5]().
4.  **Workspace**: A `config.toml` stored within the specific project directory (`<workspace>/.denova/config.toml`). This layer is restricted to agent-specific overrides to maintain security boundaries [config/config.go:153-176](), [internal/app/settings_test.go:183-207]().
5.  **Environment Variables**: The highest priority layer. Variables like `OPENAI_API_KEY` or `DENOVA_DIR` override all file-based settings but are not persisted to disk [config/config.go:93-96](), [config.toml:7-7]().

### The Merge Logic

The `Merge` function (and its variants like `MergeAgentContextSettings`) performs a deep merge of configuration structs. Denova uses pointer types (e.g., `*int`, `*bool`) to distinguish between an unset field (which inherits from the parent) and an explicit zero value (which overrides the parent) [config/settings.go:21-22](), [config/settings_test.go:141-167]().

```mermaid
graph TD
    subgraph "Layered Resolution"
    A["DefaultSettings()"] --> B["Global config.toml"]
    B --> C["User config.toml"]
    C --> D["Workspace config.toml"]
    D --> E["Environment Variables"]
    E --> F["Effective Config"]
    end

    subgraph "Code Entities"
    G["config.Settings struct"]
    H["config.LoadWithWorkspace()"]
    I["config.Merge()"]
    end

    H -- "orchestrates" --> A
    H -- "uses" --> G
    I -- "implements" --> B
    I -- "implements" --> C
    I -- "implements" --> D
```
*Sources: [config/settings.go:21-101](), [config/config.go:93-110](), [config/agent_context.go:96-109]()*

---

## Configuration Schema (config.toml)

The configuration is serialized using TOML. The schema is divided into several logical sections:

### 1. Model Profiles
Denova supports multiple LLM providers. The `model_profiles` list allows defining various endpoints, each with its own protocol (e.g., `openai-chat-completions`, `anthropic-messages`) and provider presets [config/settings.go:29-29](), [config.toml:13-67]().

### 2. Agent Specific Tuning
Settings for different agent roles (IDE, Interactive Story, Config Manager, etc.) can be overridden individually. This includes:
*   **agent_models**: Which `profile_id` to use and the `thinking_level` [web/src/features/settings/types.ts:209-220](), [config.toml:36-40]().
*   **agent_tools**: Permission toggles for specific tools like `web_search` or `shell` [web/src/features/settings/types.ts:228-239](), [config.toml:113-121]().
*   **agent_context**: Compaction thresholds and injection limits [config/agent_context.go:45-56](), [config/agent_context.go:82-94]().

### 3. Workspace Security Boundary
To prevent malicious projects from gaining host-level access, the **Workspace Layer** is filtered during loading. Fields such as `shell_environment_mode`, `agent_bash_path`, and `denova_dir` are ignored if defined in a workspace `config.toml`. Only agent-related overrides (models, tools, prompts) are permitted [config/config.go:153-176](), [internal/app/settings_test.go:183-207]().

---

## Implementation Details

### Backend: Configuration Management
The Go backend manages the loading and patching of settings via the `SettingsService`.

| Function | Role | Source |
| :--- | :--- | :--- |
| `LoadWithWorkspace` | Entry point for loading the full layered stack for a project. | [config/config.go:93-96]() |
| `Snapshot` | Returns a `LayeredSettings` object containing all layers for UI display. | [internal/app/settings_test.go:29-32]() |
| `Patch` | Applies a JSON patch to a specific layer and persists it to the correct TOML file. | [internal/app/settings_test.go:56-58]() |
| `configFromLayered` | Converts the resolved `Settings` struct into the runtime `Config` object. | [config/config.go:111-130]() |

### Frontend: Settings UI & Drafting
The frontend provides a tabbed interface for managing settings, supporting an "Inherit" display mode where users can see values coming from lower layers [web/src/features/settings/SettingsView.tsx:45-54](), [web/src/features/settings/SettingsView.tsx:118-122]().

*   **useLayeredSettingsDraft**: A hook that manages a local draft of settings, allowing users to make multiple changes before autosaving or manually saving [web/src/features/settings/SettingsView.tsx:70-74]().
*   **ModelProfilesEditor**: A specialized component for managing the complex `ModelProfileSettings` array [web/src/features/settings/SettingsView.tsx:35-35]().

```mermaid
sequenceDiagram
    participant UI as SettingsView.tsx
    participant Hook as useLayeredSettingsDraft
    participant API as settings/api.ts
    participant BE as SettingsService (Go)

    UI->>Hook: Change Field (e.g., Theme)
    Hook->>Hook: Update Local Draft
    Note over Hook: Debounce / Autosave
    Hook->>API: patchSettings(layer, delta)
    API->>BE: POST /api/settings/patch
    BE->>BE: Filter Workspace Fields
    BE->>BE: toml.Marshal & Write to File
    BE-->>API: Updated LayeredSettings
    API-->>Hook: Update State
    Hook-->>UI: Re-render with new "Effective" values
```
*Sources: [web/src/features/settings/SettingsView.tsx:66-85](), [internal/app/settings_test.go:47-66](), [config/config.go:153-176]()*

---

## Agent Context Configuration

Denova implements a sophisticated context maintenance policy. Users can control the `CompactionThreshold` (when the agent should summarize or prune history) and whether tool results are retained in the rich context [config/agent_context.go:58-67]().

*   **Default Thresholds**: Compaction typically triggers at 85% of the context window [config/agent_context.go:19-19]().
*   **Injection Limits**: Hard boundaries on the size of injected files and metadata to prevent context overflow [config/agent_context.go:26-33]().

*Sources: [config/agent_context.go:3-40](), [config/agent_context.go:111-128]()*

---

# Page: Workspace & File Management

# Workspace & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent/go.mod
- agent/go.sum
- go.mod
- go.sum
- internal/api/handler_workspace_test.go
- internal/api/handlers/handler_character_card.go
- internal/api/handlers/handler_workspace.go
- internal/workspace/change/apply.go
- internal/workspace/change/limits_test.go
- internal/workspace/change/service_test.go
- internal/workspace/change/types.go
- internal/workspace/documentreview/service_test.go
- internal/workspace/documentreview/target.go
- web/pnpm-lock.yaml
- web/src/components/workbench/CharacterCardImportDialog.tsx
- web/src/hooks/use-agent-runtime-recovery.ts
- web/src/hooks/useAgentChat.test.tsx
- web/src/hooks/useAgentChat.ts
- web/src/hooks/useWorkspace.test.tsx
- web/src/hooks/useWorkspace.ts
- web/src/i18n/locales/en-US/importCard.ts
- web/src/i18n/locales/zh-CN/importCard.ts
- web/src/lib/api-client/workspace.ts

</details>



The Workspace & File Management system provides a robust, project-scoped abstraction for handling filesystem operations, document state, and transactional changes. It bridges the gap between the raw filesystem and high-level agentic operations through a managed **Change Service**, ensuring data integrity with revision-based concurrency control and an undo/redo pipeline.

## Workspace Layout & Project Identity

A Denova workspace is anchored to a specific filesystem path, typically representing a book or a project. The backend identifies the active workspace via the `Application` service, which exposes the current path and a unique `project_id` [internal/api/handlers/handler_workspace.go:114-121]().

The frontend consumes this through the `useWorkspace` hook, which maintains the stable project identity required for all scoped API calls [web/src/hooks/useWorkspace.ts:55-57]().

### Data Flow: Workspace Initialization
The following diagram illustrates the bootstrap process for the workspace UI:

"Workspace Bootstrap Pipeline"
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["useWorkspace Hook"] -- "1. getCurrentWorkspace()" --> B["API Client"]
        B -- "2. GET /api/workspace/current" --> C["Hertz Handler"]
        F["useWorkspace Hook"] -- "3. getProjectBookTree(projectId)" --> G["API Client"]
    end

    subgraph "Backend (Go)"
        C -- "app.Workspace()" --> D["Internal App"]
        D -- "Returns path & ID" --> C
        G -- "4. HandleBookTree" --> H["Book Service"]
        H -- "Walks filesystem" --> I["Filesystem"]
    end

    C -- "JSON {workspace, project_id}" --> B
    B -- "setWorkspace(path)" --> A
    I -- "FileNode[]" --> H
    H -- "JSON Tree" --> G
    G -- "setTree(nodes)" --> F
```
Sources: [web/src/hooks/useWorkspace.ts:153-172](), [internal/api/handlers/handler_workspace.go:114-121](), [web/src/lib/api-client/workspace.ts:20-22]()

## File CRUD & Concurrency Control

Denova implements **Optimistic Concurrency Control (OCC)** using revisions. Every file read returns a `revision` (a hash of the content), and every write must provide the `base_revision` it was built upon [internal/workspace/change/apply.go:40-51]().

### Key Functions
- **`ApplyEdits`**: Validates text-based diffs against a base snapshot and commits them [internal/workspace/change/apply.go:24-64]().
- **`ReplaceFile`**: Performs a full-file overwrite or creates a new file [internal/workspace/change/apply.go:68-143]().
- **`DeleteFile`**: Safely removes a file while verifying its revision [internal/workspace/change/apply.go:148-205]().

### Error Handling
If the `base_revision` provided by the client does not match the `actualRevision` on disk, the system returns an `ErrorCodeRevisionConflict` [internal/workspace/change/apply.go:223-228](). The frontend handles this via `WorkspaceFileRevisionConflictError` to prevent data loss from race conditions [web/src/hooks/useWorkspace.ts:14-16]().

Sources: [internal/workspace/change/apply.go:207-228](), [web/src/hooks/useWorkspace.ts:114-120]()

## The Change Service (Undo/Redo)

The `change.Service` acts as a transactional layer. It records changes into a journal, allowing for complex multi-file operations to be summarized and reverted.

### Implementation Details
- **Journaling**: Changes are captured as `ChangeSet` objects containing the `Before` and `After` states, along with specific `AppliedEdit` hunks [internal/workspace/change/apply.go:57-60]().
- **Auto-Accept**: Metadata can specify `AutoAccept`, which determines if a change is immediately finalized or requires a manual **Document Review** [internal/workspace/change/apply.go:116-119]().
- **Limits**: The service enforces strict limits, such as a 16MB file mutation limit and a 256-edit limit per request [internal/workspace/change/apply.go:14-20]().

Sources: [internal/workspace/change/apply.go:1-20](), [internal/workspace/change/apply.go:181-185]()

## Workspace Change Event Pipeline

Denova utilizes a Server-Sent Events (SSE) and CustomEvent pipeline to keep the UI in sync with agent-driven or background filesystem changes.

"Event Distribution Pipeline"
```mermaid
graph TD
    subgraph "Backend Engine"
        Agent["Agent Tool Execution"] -- "Mutates File" --> CS["change.Service"]
        CS -- "Emits Change Event" --> SSE["SSE Stream Handler"]
    end

    subgraph "Frontend (React)"
        SSE -- "data-agent-workspace-change" --> UC["useAgentChat Hook"]
        UC -- "dispatchEvent('nova:workspace-change')" --> Window["window"]
        Window -- "Listener" --> UW["useWorkspace Hook"]
        UW -- "fetchBookSnapshot()" --> UI["Update UI Tree/Content"]
    end
```
Sources: [web/src/hooks/useAgentChat.ts:144-149](), [web/src/hooks/useWorkspace.ts:228-235]()

## Document Review & Character Card Import

Denova supports specialized workflows for reviewing changes and importing structured data.

### Document Review
Changes generated by agents that are not "Auto-Accepted" enter a `ReviewStatusPending` state [internal/workspace/change/apply.go:182-185](). These are exposed to the user through the **Agent Change Summary** and **Review Diff Editor** (covered in Section 6).

### Character Card Management
The system includes a dedicated handler for character card imports, supporting both PNG (with embedded metadata) and JSON formats [web/src/components/workbench/CharacterCardImportDialog.tsx:64-70]().
- **`previewCharacterCard`**: Generates a `CharacterCardPreview` including entry counts and compatibility reports [web/src/lib/api-client/workspace.ts:39-46]().
- **`importCharacterCard`**: Finalizes the import into the current book or a new project, with optional **Semantic Classification** for lore entries [web/src/lib/api-client/workspace.ts:48-64]().

Sources: [web/src/components/workbench/CharacterCardImportDialog.tsx:101-121](), [web/src/lib/api-client/workspace.ts:39-64]()

## Summary of Key API Handlers

| Route | Function | Description |
| :--- | :--- | :--- |
| `POST /api/workspace/switch` | `HandleWorkspaceSwitch` | Switches the active directory [internal/api/handlers/handler_workspace.go:93-111]() |
| `GET /api/workspace/current` | `HandleWorkspaceCurrent` | Returns active project metadata [internal/api/handlers/handler_workspace.go:114-121]() |
| `GET /api/workspace/search` | `HandleWorkspaceSearch` | Regex/Text search across project files [internal/api/handlers/handler_workspace.go:19-46]() |
| `POST /api/workspace/replace` | `HandleWorkspaceReplace` | Recoverable CAS global replacement [internal/api/handlers/handler_workspace.go:49-86]() |

Sources: [internal/api/handlers/handler_workspace.go:1-139]()

---

# Page: Book & Project Domain

# Book & Project Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handler_lore_image_test.go
- internal/api/handlers/handler_books.go
- internal/api/handlers/handler_lore.go
- internal/app/books_test.go
- internal/app/lore/service.go
- internal/app/workspace_app_service.go
- internal/book/chapter_paths.go
- internal/book/chapter_paths_test.go
- internal/book/state.go
- internal/book/state_test.go
- internal/image/asset/lore.go
- internal/image/asset/lore_test.go
- web/src/components/Home/HomeView.tsx
- web/src/features/interactive/components/setting-panel/LoreEditor.tsx
- web/src/i18n/locales/en-US/home.ts
- web/src/i18n/locales/zh-CN/home.ts
- web/src/lib/api-client/books.ts
- web/src/lib/api-client/lore.test.ts
- web/src/lib/api-client/lore.ts

</details>



The **Book & Project Domain** manages the lifecycle, structure, and metadata of creative works within Denova. It handles the organization of physical files into logical entities such as chapters, lore entries, and character states, while providing the necessary infrastructure for project-level instructions and asset management (e.g., covers and lore images).

## Domain Model & State Management

The core of the project domain is managed by the `State` struct, which orchestrates the directory structure and metadata for a specific workspace.

### Workspace Structure
Denova enforces a standardized directory layout for every book project to ensure compatibility between the IDE, Interactive Mode, and Agent services.

| Path | Description | Code Reference |
|:---|:---|:---|
| `/book.json` | Project metadata (Title, Author, CreatedAt). | [internal/book/state.go:149-156]() |
| `/ideas.md` | Initial ideation and brainstorm conclusions. | [internal/book/state.go:68-68]() |
| `/chapters/` | Markdown files representing the manuscript. | [internal/book/state.go:83-83]() |
| `/setting/` | Project-specific configuration and continuity. | [internal/book/state.go:58-60]() |
| `/setting/lore/` | Structured knowledge base (Lore). | [internal/book/state.go:53-55]() |
| `/setting/character-states.md` | Current continuity tracking for characters. | [internal/book/state.go:74-74]() |

### Project Metadata (`BookMeta`)
Metadata is persisted in `book.json` at the root of the workspace. The system automatically maintains `CreatedAt` and `UpdatedAt` timestamps during write operations [internal/book/state.go:163-180](). If the file is missing, the system defaults the title to the directory name [internal/book/state.go:183-193]().

### State Initialization
The `InitWorkspace` function is responsible for bootstrapping a new project. It creates necessary directories, ensures the existence of `ideas.md` (migrating from legacy `brainstorm.md` if necessary), and initializes the Lore store [internal/book/state.go:77-102]().

**Sources:** [internal/book/state.go:17-102](), [internal/book/state.go:149-180](), [internal/book/state_test.go:90-113]()

---

## Chapter Paths & Discovery

The system provides a dynamic projection of the manuscript structure, supporting nested directories (volumes) while maintaining a sorted order for the LLM context and UI.

### Discovery Logic
Chapter discovery is handled by `scanChapterPaths`, which recursively traverses the `/chapters` directory [internal/book/chapter_paths.go:61-74](). 
- **Filtering:** It ignores hidden files (starting with `.`) and non-text files [internal/book/chapter_paths.go:102-105]().
- **Sorting:** Entries are sorted using `compareChapterLikeNames` to ensure that "Chapter 2" follows "Chapter 1" even if lexicographical sorting would place "Chapter 10" earlier [internal/book/chapter_paths.go:66-72]().

### Caching and Invalidation
To avoid redundant disk I/O, `State` maintains a cache of chapter entries. The cache is invalidated only if the directory structure (entry names or types) changes [internal/book/chapter_paths.go:32-46](). Content-only changes within a file do not trigger a path refresh [internal/book/chapter_paths_test.go:40-58]().

**Entity Mapping: Filesystem to Code**

| Logic Component | Code Entity | Role |
|:---|:---|:---|
| Path Cache | `chapterPathEntries` | Stores `[]chapterPathEntry` [internal/book/state.go:21-21]() |
| Change Detection | `chapterDirectoriesUnchanged` | Compares directory snapshots [internal/book/chapter_paths.go:48-59]() |
| Invalidation | `InvalidateChapterPaths` | Resets the dirty flag [internal/book/chapter_paths.go:23-30]() |

**Sources:** [internal/book/chapter_paths.go:1-121](), [internal/book/chapter_paths_test.go:10-58]()

---

## Lore & Character Cards

Lore represents the "World Building" aspect of the project. It is a structured database of items (Characters, Locations, Items, Concepts) stored as JSON.

### Lore Management UI
The `LoreEditor` component provides the interface for editing metadata, importance levels, and load modes (e.g., "resident" for always-in-context) [web/src/features/interactive/components/setting-panel/LoreEditor.tsx:24-66](). It integrates with the Image Generation service to allow users to generate or upload portraits for lore items [web/src/features/interactive/components/setting-panel/LoreEditor.tsx:86-90]().

### Lore Image Pipeline
The backend supports a multi-stage image pipeline for lore items:
1.  **Generation:** Calls the `GenerateItemImage` service, which uses the configured `ImageAPIProfile` [internal/api/handlers/handler_lore.go:57-73]().
2.  **Upload:** Handles multipart form uploads via `HandleLoreItemImageUpload`, enforcing size limits defined in `MaxLoreImageUploadBytes` [internal/api/handlers/handler_lore.go:75-118]().
3.  **Storage:** Assets are stored in `assets/lore/images/{item_id}/` [internal/api/handler_lore_image_test.go:42-42]().

**Lore Execution Flow**
```mermaid
sequenceDiagram
    participant UI as LoreEditor (React)
    participant API as Lore API Client
    participant H as Lore Handlers (Go)
    participant S as Lore Service
    participant FS as Filesystem

    UI->>API: uploadLoreItemImage(projectId, itemId, file)
    API->>H: POST /api/projects/:id/book/lore/items/:id/image/upload
    H->>S: UploadItemImage(ctx, projectID, itemID, data)
    S->>FS: Write to assets/lore/images/
    S->>FS: Update lore/items.json (Image Metadata)
    H-->>UI: Return updated LoreItem
```

**Sources:** [web/src/features/interactive/components/setting-panel/LoreEditor.tsx:24-136](), [internal/api/handlers/handler_lore.go:57-118](), [web/src/lib/api-client/lore.ts:33-40](), [internal/api/handler_lore_image_test.go:23-51]()

---

## Book Management & Import/Export

The `HomeView` serves as the entry point for managing multiple books (workspaces) within the `novaDir`.

### Workspace Switching
When a user selects a book, the frontend calls `switchWorkspace` [web/src/components/Home/HomeView.tsx:106-114](). The backend then initializes the `State` for that specific path.

### Import/Export Pipeline
- **Novel Import:** Users can import existing manuscripts via the `NovelImportDialog` [web/src/components/Home/HomeView.tsx:62-62]().
- **Export:** The system supports exporting the manuscript as a `.txt` file. The frontend triggers `exportBook`, which prepares the file, followed by `downloadBookExport` to trigger a browser download [web/src/components/Home/HomeView.tsx:170-182]().
- **Tavern Cards:** Support for importing "Tavern" character cards to create new book projects based on character definitions [web/src/components/Home/HomeView.tsx:48-49]().

### Sorting & Organization
Books on the bookshelf can be sorted by "Recently opened" or "Manual order" [web/src/components/Home/HomeView.tsx:139-153](). Manual sorting uses `@dnd-kit` for drag-and-drop interactions and persists the order via `reorderBooks` [web/src/components/Home/HomeView.tsx:121-137]().

**Project Management Mapping**

| UI Component | API Function | Backend Handler |
|:---|:---|:---|
| `HomeView` | `switchWorkspace` | `HandleWorkspaceSwitch` |
| `BookFormDialog` | `WriteBookMeta` | `HandleUpdateBookMeta` |
| `NovelImportDialog` | `exportBook` | `HandleExportBook` |

**Sources:** [web/src/components/Home/HomeView.tsx:59-182](), [web/src/i18n/locales/en-US/home.ts:1-51](), [internal/book/state.go:158-180]()

---

# Page: Version Control (Git-backed Snapshots)

# Version Control (Git-backed Snapshots)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/app/version_summary.go
- internal/book/version.go
- internal/book/versions/auto.go
- internal/book/versions/create.go
- internal/book/versions/diff.go
- internal/book/versions/files.go
- internal/book/versions/git_store.go
- internal/book/versions/history.go
- internal/book/versions/restore.go
- internal/book/versions/service.go
- internal/book/versions/service_test.go
- internal/book/versions/status.go
- internal/book/versions/types.go
- web/src/components/Versions/AutoSummary.tsx
- web/src/components/Versions/ChangesList.tsx
- web/src/components/Versions/VersionHeader.tsx
- web/src/components/Versions/VersionPanel.tsx
- web/src/components/Versions/version-panel-utils.ts
- web/src/features/versions/components/version-timeline.tsx

</details>



Denova implements a version control system designed specifically for novel writing, utilizing a **detached Git store** to provide robust snapshotting without cluttering the user's workspace with `.git` directories. It supports manual saves, automated timed versions, and LLM-generated summaries of changes.

## Architecture & Data Flow

The version control system is built around the `versions.Service` in the Go backend, which orchestrates interactions between the workspace filesystem and a hidden Git repository located within the project's internal state directory.

### Detached Git Store
Unlike standard Git usage, Denova uses a "detached" storage model. The Git metadata (objects, refs, index) is stored in a separate directory (`.nova/versions` or a project-owned path), while the "worktree" is the user's actual workspace [internal/book/versions/git_store.go:23-30](). This prevents standard Git tools from interfering with the project while providing full `go-git` functionality.

### Snapshot Collection Pipeline
When a version is created, the system performs a "snapshot" of the workspace.
1.  **File Discovery**: `collectVersionFiles` walks the workspace, skipping excluded directories like `runs`, `changes`, and `reviews` [internal/book/versions/files.go:41-62]().
2.  **Blob Storage**: For each file, it computes a Git hash. During a `Create` operation, it writes these bytes directly into the Git store as blobs [internal/book/versions/files.go:78-85]().
3.  **Tree Construction**: A Git tree is built from the `workspaceSnapshot` and committed [internal/book/versions/git_store.go:229-235]().

### Component Interaction Diagram: Snapshot Creation
This diagram shows the flow from a user action to the creation of a Git commit.

```mermaid
graph TD
    subgraph "Frontend (React)"
        VP["VersionPanel.tsx"] -- "POST /api/versions" --> API["API Layer"]
    end

    subgraph "Backend (Go) - Service Space"
        API -- "Create()" --> VS["versions.Service"]
        VS -- "collectWorkspaceSnapshot()" --> Snapshot["workspaceSnapshot"]
        VS -- "inferVersionMessage()" --> Summary["Version Summary Generator"]
    end

    subgraph "Storage Space"
        Snapshot -- "WalkDir" --> FS["Local Filesystem"]
        VS -- "commitWorkspaceSnapshot()" --> GS["GitStore (go-git)"]
        GS -- "Write Objects" --> GitRepo[".git (Detached)"]
    end

    Summary -- "LLM Prompt" --> LLM["LLM Provider"]
    LLM -- "Generated Summary" --> VS
```
**Sources:** [web/src/components/Versions/VersionPanel.tsx:90-98](), [internal/book/versions/service.go:11-20](), [internal/book/versions/files.go:37-39](), [internal/book/versions/git_store.go:229-235](), [internal/app/version_summary.go:69-100]().

---

## Key Implementation Details

### Version Metadata & Sources
Every version entry tracks its origin via a `Source` field [internal/book/versions/types.go:33-41]():
*   `manual`: Explicitly triggered by the user.
*   `timer`: Automatic periodic saves.
*   `agent`: Saves triggered by AI agent actions.
*   `rollback_backup`: Created automatically before a restore operation to prevent data loss [internal/book/versions/types.go:15-20]().

### Automatic Timed Versions
The `Service` includes a debounced timer for automatic versions.
*   **Default Interval**: 10 minutes [internal/book/versions/types.go:11]().
*   **Idle Delay**: The system waits for a period of inactivity (default 10s) before committing a timed version to avoid interrupting active typing [internal/book/versions/service_test.go:22-25]().
*   **Retention**: By default, the system keeps the last 100 automatic versions [internal/book/versions/types.go:12]().

### Restore & Rollback
Denova supports both full workspace restoration and selective file restoration.
1.  **Restore Plan**: Before applying, `RestorePlan` calculates the `VersionRestoreChange` set, identifying which files will be added, modified, or deleted [internal/book/versions/restore.go:41-91]().
2.  **Safety Backup**: If the workspace is "dirty" (has uncommitted changes), a `rollback_backup` is created automatically before the restore proceeds [internal/book/versions/restore.go:101-107]().
3.  **Atomic-ish Apply**: Files are restored by reading the Git blobs and writing them back to the workspace [internal/book/versions/restore.go:235-240]().

---

## LLM-Generated Summaries

Instead of generic "Auto-save" messages, Denova uses LLMs to generate meaningful summaries of what changed in a version.

### Summary Generation Pipeline
1.  **Context Assembly**: The system identifies the top 8 changed files [internal/app/version_summary.go:18]().
2.  **Snippet Extraction**: For text files, it reads a snippet (up to 900 runes) of both the old and new content [internal/app/version_summary.go:19, 137-150]().
3.  **Prompting**: An instruction is built, asking the LLM to summarize the "creative content changes" while ignoring technical Git details [internal/app/version_summary.go:110-115]().
4.  **Fallback**: If the LLM fails or is unavailable, it falls back to a template like "Manual Save: modified 2 files (chapter1.md...)" [internal/app/version_summary.go:172-207]().

---

## UI: VersionPanel

The `VersionPanel` provides the primary interface for version management.

### Features
*   **Timeline View**: A vertical list of versions rendered by `VersionTimeline` [web/src/components/Versions/VersionPanel.tsx:12-17]().
*   **Change Preview**: Displays a list of currently modified files in the workspace using `ChangesList` [web/src/components/Versions/ChangesList.tsx:10-27]().
*   **Diff View**: An integrated diff dialog that compares the workspace version of a file with a historical version [web/src/components/Versions/VersionPanel.tsx:125-149]().

### Mapping: UI to Code Entities

| UI Concept | Frontend Component | Backend API Route / Function |
| :--- | :--- | :--- |
| Version History | `VersionTimeline` | `GET /api/versions` -> `Service.History` |
| Pending Changes | `ChangesList` | `GET /api/versions/status` -> `Service.Status` |
| Save Button | `createMutation` | `POST /api/versions` -> `Service.Create` |
| Restore Action | `RollbackDialog` | `POST /api/versions/:id/restore` -> `Service.Restore` |
| File Diff | `VersionDiffDialog` | `GET /api/versions/:id/diff` -> `Service.Diff` |

**Sources:** [web/src/components/Versions/VersionPanel.tsx:30-64](), [internal/book/versions/status.go:3-7](), [internal/book/versions/history.go:49-63]().

### Version Creation Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User (UI)"
    participant VP as "VersionPanel.tsx"
    participant App as "app.workspaceService"
    participant VS as "versions.Service"
    participant LLM as "LLM (Summary)"
    participant Git as "GitStore (go-git)"

    User->>VP: Click "Save Version"
    VP->>App: createVersion(projectId)
    App->>VS: Status() (Check for changes)
    VS-->>App: VersionStatus (List of changes)
    App->>LLM: inferVersionMessage(changes, snippets)
    LLM-->>App: "Added climax to Chapter 3"
    App->>VS: Create(message, "manual")
    VS->>Git: commitWorkspaceSnapshot()
    Git-->>VS: Commit Hash (ID)
    VS-->>App: VersionEntry
    App-->>VP: Success (Toast notification)
```
**Sources:** [web/src/components/Versions/VersionPanel.tsx:90-98](), [internal/app/version_summary.go:69-100](), [internal/book/versions/create.go:11-26](), [internal/book/versions/git_store.go:229-235]().

---

## File Exclusions
The versioning system explicitly ignores certain paths to avoid bloat and recursive tracking [internal/book/versions/files.go:167-178]():
*   `.git/`: Standard Git directories.
*   `.nova/runs/`: Agent execution logs.
*   `.nova/changes/`: Intermediate workspace change sets.
*   `.nova/reviews/`: Document review metadata.
*   `.nova/interactive/`: Interactive mode state.

**Sources:**
* `internal/book/versions/files.go`
* `internal/book/versions/service.go`
* `internal/book/versions/git_store.go`
* `internal/book/versions/types.go`
* `internal/app/version_summary.go`
* `web/src/components/Versions/VersionPanel.tsx`
* `web/src/components/Versions/ChangesList.tsx`
* `internal/book/versions/restore.go`
* `internal/book/versions/diff.go`

---

# Page: Image Generation Service

# Image Generation Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/image_api_profiles.go
- config/image_api_profiles_test.go
- internal/agents/tools/image.go
- internal/agents/tools/image_test.go
- internal/app/image_app_service_test.go
- web/src/features/agents/AgentsView.test.tsx
- web/src/features/settings/ImageAPIProfilesEditor.test.tsx
- web/src/features/settings/ImageAPIProfilesEditor.tsx
- web/src/features/settings/SettingsView.test.tsx
- web/src/features/settings/image-profiles.ts

</details>



The Image Generation Service provides a provider-neutral framework for generating, processing, and storing visual assets within the Denova workspace. It supports multiple backend adapters (OpenAI, xAI, ComfyUI, Volcengine Ark, and Google Gemini) and exposes specialized tools for automated chapter illustrations and interactive story art.

## Architecture Overview

The service is divided into a frontend configuration layer, a backend resolution engine, and a set of agent tools that interface with external providers.

### System Entity Map

The following diagram illustrates the relationship between user-defined profiles and the internal Go entities that execute generation requests.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["SettingsView / ImageAPIProfilesEditor"] -- "Configures" --> B["ImageAPIProfileSettings"]
        B -- "Selects" --> C["ImageAPIProvider"]
        B -- "Selects" --> D["ImageAPIProtocol"]
    end

    subgraph "Code Entity Space (Go Backend)"
        E["config.ImageAPIProfileSettings"] -- "ResolveImageAPIProfile()" --> F["config.ResolvedImageAPIProfile"]
        F -- "Passed to" --> G["imagegen.GenerateRequest"]
        G -- "Executed by" --> H["internal/agents/tools/image.go"]
        H -- "Saves to" --> I["assets/image/generated/"]
        H -- "Saves to" --> J["assets/illustrations/"]
    end

    subgraph "Provider Adapters"
        D -- "openai-images" --> K["OpenAI Adapter"]
        D -- "xai-images" --> L["xAI Adapter"]
        D -- "comfyui-workflow" --> M["ComfyUI Adapter"]
        D -- "ark-images" --> N["Volcengine Adapter"]
        D -- "gemini-images" --> O["Gemini Adapter"]
    end

    H --> K
    H --> L
    H --> M
    H --> N
    H --> O
```
**Sources:** [web/src/features/settings/image-profiles.ts:9-41](), [config/image_api_profiles.go:56-93](), [internal/agents/tools/image.go:17-30]()

## Image API Profiles

Denova uses a layered configuration system for image generation. Profiles allow users to define different models or providers for different purposes (e.g., a fast model for interactive turns and a high-quality model for chapter covers).

### Profile Resolution Logic
The backend resolves the effective profile by merging global defaults, user settings, and environment variables:
1.  **Defaults:** A hardcoded `DefaultImageAPIProfile` provides the baseline (OpenAI, DALL-E) [config/image_api_profiles.go:105-116]().
2.  **Environment:** `ApplyImageAPIEnvironment` looks for `DENOVA_IMAGE_API_KEY`, `DENOVA_IMAGE_BASE_URL`, etc., to override the default profile without persisting secrets to disk [config/image_api_profiles.go:120-162]().
3.  **Registry:** The `ResolveImageAPIProfile` function fetches the requested profile by ID, applying provider-specific defaults for any missing fields [config/image_api_profiles.go:176-210]().

### Supported Providers and Protocols
| Provider | Protocol | Key Features |
| :--- | :--- | :--- |
| **OpenAI** | `openai-images` | Standard DALL-E 2/3 integration. Supports `quality` (hd/standard) and `size`. |
| **xAI** | `xai-images` | Grok Imagine integration. Supports `1k/2k` resolutions and specific aspect ratios. |
| **ComfyUI** | `comfyui-workflow` | Local execution. Supports `builtin` (Denova graph) or `api` (uploaded JSON) modes. |
| **Volcengine** | `ark-images` | Doubao Seedream integration. Supports `1K/2K/4K` resolution tiers. |
| **Google** | `gemini-images` | Gemini Imagen integration. Supports wide range of aspect ratios (1:8 to 8:1). |

**Sources:** [web/src/features/settings/image-profiles.ts:19-41](), [config/image_api_profiles.go:10-33]()

## Agent Tool Integration

The primary interface for image generation is the `generate_image` tool, which handles both general-purpose generation and specialized storytelling tasks.

### Tool Execution Flow
When an agent calls `generate_image`, the following sequence occurs:

```mermaid
sequenceDiagram
    participant A as Agent Execution
    participant T as tools.generateImageTool
    participant R as config.ResolveImageAPIProfile
    participant G as imagegen.Generate
    participant W as Workspace Assets

    A->>T: Invoke(generateImageInput)
    T->>R: Get Resolved Profile (ProfileID)
    R-->>T: ResolvedImageAPIProfile
    T->>G: Generate(GenerateRequest)
    G-->>T: []imagegen.GeneratedImage
    T->>W: Save binary files (.png/.webp)
    T->>W: Save metadata (.json)
    T-->>A: generatedImageToolResult (Markdown + Paths)
```
**Sources:** [internal/agents/tools/image.go:123-140](), [internal/app/image_app_service_test.go:56-86]()

### Specialized Purposes
The `generate_image` tool accepts a `purpose` parameter that alters the storage location and metadata:
*   **`chapter_illustration`**: Saves to `assets/illustrations/` and associates the image with a specific chapter file [internal/agents/tools/image.go:27-36]().
*   **`interactive_image`**: Requires `story_id`, `branch_id`, and `turn_id`. Saves to `assets/interactive/images/` for use in Game Mode [internal/agents/tools/image.go:28-39]().

## ComfyUI Workflow System

Denova provides a deep integration with ComfyUI, allowing for local, high-performance image generation using Stable Diffusion.

### Workflow Modes
1.  **Built-in Mode (`builtin`)**: Uses a pre-configured Denova workflow optimized for text-to-image with common checkpoints [config/image_api_profiles.go:31]().
2.  **API Mode (`api`)**: Allows users to upload a custom ComfyUI workflow in "API Format" (JSON). The service automatically injects prompts and dimensions into the graph before execution [web/src/features/settings/ImageAPIProfilesEditor.tsx:96-117](), [config/image_api_profiles.go:32]().

### UI Implementation
The `ImageAPIProfilesEditor` handles the complexity of ComfyUI configuration, including file uploads for API workflows and validation of workflow size (max 5MB) [web/src/features/settings/ImageAPIProfilesEditor.tsx:27-48]().

**Sources:** [web/src/features/settings/ImageAPIProfilesEditor.tsx:96-117](), [config/image_api_profiles_test.go:45-66]()

## Data Persistence and Receipts

To prevent redundant LLM context consumption, the tool returns a "receipt" rather than the full generation metadata in subsequent turns.

*   **`generatedImageToolResult`**: The full result returned immediately after generation, containing revised prompts and binary metadata [internal/agents/tools/image.go:51-81]().
*   **`generatedImageReceiptDetails`**: A stable, cross-turn projection that retains canonical paths to files already in the workspace, ensuring the agent knows the image exists without re-processing the generation prompt [internal/agents/tools/image.go:87-115]().

**Sources:** [internal/agents/tools/image.go:83-106](), [internal/agents/tools/image_test.go:135-164]()

---

# Page: Automations System

# Automations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handlers/handler_automations.go
- internal/automation/automation_test.go
- internal/automation/store.go
- internal/automation/types.go
- web/src/components/Chat/AgentMessageList.idle-scroll.test.tsx
- web/src/components/Chat/AgentSubAgentSessionPanel.test.tsx
- web/src/components/Chat/AgentSubAgentSessionPanel.tsx
- web/src/components/Chat/useVirtuosoBottomLock.test.tsx
- web/src/components/Chat/useVirtuosoBottomLock.ts
- web/src/features/automations/AutomationTaskCatalog.tsx
- web/src/features/automations/AutomationsView.test.tsx
- web/src/features/automations/AutomationsView.tsx
- web/src/i18n/locales/en-US/automations.ts
- web/src/i18n/locales/zh-CN/automations.ts
- web/src/lib/api-client/automations.ts

</details>



The Automations System in Denova provides a framework for background agent tasks, scheduled maintenance, and event-driven narrative processing. It allows users to define `AutomationTask` objects that execute specific prompts or templates based on time, chapter counts, or semantic triggers.

## System Architecture

The system is split between a Go-based persistence and evaluation engine and a React-based configuration and monitoring UI.

### Core Components

| Component | Code Entity | Responsibility |
|:---|:---|:---|
| **Automation Store** | `automation.Store` | Manages persistence across User and Workspace scopes. |
| **Task Definition** | `automation.Task` | Defines the prompt, triggers, and execution strategy. |
| **Trigger Evaluator** | `internal/automation/trigger.go` | Evaluates if conditions (e.g., `chapter_batch`) are met. |
| **Run Lifecycle** | `automation.RunRecord` | Tracks the execution state and links to Agent sessions. |
| **UI View** | `AutomationsView` | Main workbench interface for managing tasks and the Inbox. |

### Natural Language to Code Mapping

The following diagram bridges the conceptual "Automations" domain to the specific implementation entities in the codebase.

**Automation Domain Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Automation Task"]
        B["Trigger Condition"]
        C["Execution History"]
        D["Trigger Inbox"]
    end

    subgraph "Code Entity Space"
        A1["Task (internal/automation/types.go)"]
        B1["TriggerDefinition (internal/automation/types.go)"]
        C1["RunRecord (internal/automation/types.go)"]
        D1["InboxItem (internal/automation/types.go)"]
        
        S["Store (internal/automation/store.go)"]
        H["Handler (internal/api/handlers/handler_automations.go)"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -.-> S
    S -.-> H
```
Sources: [internal/automation/types.go:1-100](), [internal/automation/store.go:20-30](), [internal/api/handlers/handler_automations.go:1-50]()

---

## Data Model and Persistence

Automations are persisted in two distinct scopes to ensure that global utilities and project-specific logic remain separated.

### Scoping Strategy
1.  **User Scope (`ScopeUser`)**: Tasks stored in the user's global Denova directory. These are typically generic utilities (e.g., "Daily Writing Habit").
2.  **Workspace Scope (`ScopeWorkspace`)**: Tasks stored within the `.nova/automations/tasks.json` of a specific project. These are tailored to the project's lore and structure (e.g., "Review Character Consistency").

### Key Data Structures
The `Task` struct [internal/automation/types.go:1-100]() contains the definition and runtime state:
- **`Revision`**: A hash used for optimistic locking during updates to prevent stale UI writes [internal/automation/store.go:38-58]().
- **`TriggerState`**: Persists the "last seen" state for triggers (e.g., `LastEvidenceFingerprint`) so triggers don't fire repeatedly for the same data [internal/automation/automation_test.go:88-107]().
- **`SessionStrategy`**: Determines if the automation reuses a single `AgentChat` session (`per_task`) or creates a new one every time (`per_run`) [web/src/i18n/locales/en-US/automations.ts:80-83]().

Sources: [internal/automation/store.go:109-171](), [internal/automation/types.go:1-100](), [internal/automation/automation_test.go:109-151]()

---

## Trigger Evaluation

The system supports multiple trigger types defined in `TriggerDefinition`.

| Trigger Type | Implementation Logic | Use Case |
|:---|:---|:---|
| `manual` | Triggered via `startAutomationRun` API. | On-demand processing. |
| `schedule` | Evaluated against system time (Daily, Weekly, Hourly). | Periodic maintenance. |
| `chapter_batch` | Fires every $N$ chapters added to the book. | Automatic review/summary. |
| `semantic` | Evaluated by an LLM against recent changes. | Event-driven (e.g., "A character dies"). |

### Evaluation Flow
When a workspace changes, the backend calls `ListForTriggerEvaluation` [internal/automation/store.go:218-220](). This includes both workspace-specific tasks and user-scoped tasks that might apply to the current context.

**Trigger to Run Lifecycle**
```mermaid
sequenceDiagram
    participant W as Workspace/Timer
    participant E as Trigger Evaluator
    participant I as Inbox / Scheduler
    participant A as Agent Execution

    W->>E: Check Conditions
    E->>E: Compare Fingerprint (TriggerState)
    alt Condition Met & NotifyPolicy == 'inbox'
        E->>I: Create InboxItem (Pending)
        I->>UI: Show Notification
        UI->>I: confirmAutomationInboxItem
        I->>A: startAutomationRun
    else Condition Met & NotifyPolicy == 'auto_run'
        E->>A: startAutomationRun
    end
    A->>E: Update TriggerState (Success)
```
Sources: [internal/automation/store.go:218-230](), [web/src/features/automations/AutomationsView.tsx:15-30](), [internal/automation/types.go:120-150]()

---

## UI Components

### AutomationsView
The primary entry point is `AutomationsView.tsx`. It manages a complex state machine for drafts, active runs, and the trigger inbox.

- **`AutomationTaskCatalog`**: A specialized `ResourceDirectory` that groups tasks by Project. It displays the running status and enabled/disabled state [web/src/features/automations/AutomationTaskCatalog.tsx:26-71]().
- **Autosave Integration**: Uses `useAutomationAutosave` to perform three-way rebasing of task definitions, ensuring that if an agent updates a task's `TriggerState` while a user is editing the `Prompt`, no data is lost [web/src/features/automations/AutomationsView.tsx:61-69](), [web/src/features/automations/AutomationsView.tsx:155-165]().

### Run Integration with AgentChat
When an automation runs, it typically spawns an Agent session. The UI facilitates navigation between the automation log and the live chat:
- **`AUTOMATION_NAVIGATION_EVENT`**: Used to switch the workbench to the `AgentChatView` focusing on the specific `sessionId` generated by the run [web/src/features/automations/AutomationsView.tsx:48-51]().
- **`consumeAgentChatSessionNavigation`**: A utility used in tests and the main app to handle the redirect after clicking "Run Now" [web/src/features/automations/AutomationsView.test.tsx:83-90]().

Sources: [web/src/features/automations/AutomationsView.tsx:73-160](), [web/src/features/automations/AutomationTaskCatalog.tsx:1-118](), [web/src/features/automations/AutomationsView.test.tsx:54-90]()

---

## Implementation Details: Scroll Locking

Automations often produce long streaming outputs in the Agent panel. The system uses `useVirtuosoBottomLock` to manage scroll behavior during these runs.

- **`lockedRef`**: Tracks if the view is currently "snapped" to the bottom [web/src/components/Chat/useVirtuosoBottomLock.ts:35]().
- **`afterContentInteractionRef`**: Prevents the view from jumping back to the bottom if the user has manually scrolled up to read previous output [web/src/components/Chat/useVirtuosoBottomLock.ts:36]().
- **`syncStreamingTailLayout`**: A specialized layout sync that accounts for the "streaming tail" (the active message currently being generated) [web/src/components/Chat/useVirtuosoBottomLock.ts:82-92]().

Sources: [web/src/components/Chat/useVirtuosoBottomLock.ts:31-92](), [web/src/components/Chat/AgentSubAgentSessionPanel.tsx:44-50]()

---

# Page: Change Review & Agent Change Management

# Change Review & Agent Change Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- docs/tests/large-change-regression-checklist.md
- internal/api/handler_document_review_test.go
- internal/api/handler_lore_workspace_test.go
- internal/app/chat_review_feedback.go
- internal/app/chat_review_feedback_test.go
- web/src/components/Chat/ModelProfileSwitcher.tsx
- web/src/components/Chat/ModelProfileSwitcher.ui.test.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/features/changes/review/ChangeReviewWorkspace.test.tsx
- web/src/features/changes/review/ChangeReviewWorkspace.tsx
- web/src/features/changes/review/ReviewFileNavigator.test.tsx
- web/src/features/changes/review/ReviewFileNavigator.tsx
- web/src/features/changes/review/ReviewToolbar.tsx
- web/src/features/changes/review/review-diff.css
- web/src/features/document-review/api.test.ts
- web/src/features/document-review/use-document-review.test.tsx
- web/src/features/document-review/use-document-review.ts
- web/src/i18n/locales/en-US/changes.ts
- web/src/i18n/locales/zh-CN/changes.ts

</details>



Denova implements a robust change management system to handle modifications proposed by AI agents. This system ensures that every file change is tracked, reviewable, and reversible. It bridges the gap between the **Agent Execution Space** (where tools modify files) and the **User Review Space** (where changes are audited before final acceptance).

## System Overview

The change management workflow is centered around the lifecycle of a `WorkspaceChangeGroup`. When an agent uses a tool to edit a file, the system creates a durable record of the "before" and "after" states. Users interact with these changes through summary cards in the chat and a dedicated full-screen diff review workspace.

### Core Data Entities

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Change Group** | `WorkspaceChangeGroup` | A collection of changes produced by a single agent run. |
| **Change Set** | `WorkspaceChangeSet` | A single atomic file modification within a group. |
| **Review Thread** | `ReviewThread` | An aggregation of one or more change groups that require user attention. |
| **Change Summary** | `WorkspaceChangeGroupSummary` | A lightweight metadata object for UI listing and state tracking. |

**Sources:**
- `web/src/features/changes/types.ts`
- [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:29-30]()

---

## Agent Change Summary & Undo

The `AgentChangeSummaryCard` serves as the primary entry point for change management within the agent chat panel. It provides an immediate overview of the impact of an agent's actions, including line statistics (additions/deletions) and affected file paths.

### Key Features
*   **Durable Summary:** Tracks the state of a specific agent run even across page refreshes [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:29-30]().
*   **Line Statistics:** Calculates total `additions` and `deletions` using `lineDiffStats` [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:11-11]().
*   **Undo Logic:** Allows users to revert a specific change group via `undoProjectChangeGroup`. The UI prevents undo operations while an agent run is active to maintain consistency [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:137-138]().
*   **Eager Preloading:** To ensure a smooth transition to the diff editor, the card can prefetch review thread data and the diff editor components when the user hovers over the card or when the card mounts [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:50-68]().

For implementation details on the summary logic and undo state management, see **[Agent Change Summary & Undo (#6.1)](#)**.

**Sources:**
- [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:30-100]()
- [web/src/features/changes/agent/AgentChangeSummaryCard.test.ts:72-78]()

---

## Review Diff Editor & Document Review

The `ChangeReviewWorkspace` is a comprehensive UI for auditing proposed changes. It renders a unified or split diff view using a customized Monaco-based `ReviewDiffEditor`.

### Workflow Components
*   **Review Toolbar:** Controls the diff layout (unified/split), scope (cumulative vs. specific group), and final decisions (Accept/Reject) [web/src/features/changes/review/ReviewToolbar.tsx:39-50]().
*   **File Navigator:** A sidebar (`ReviewFileNavigator`) that allows users to jump between affected files in the current review thread [web/src/features/changes/review/ReviewFileNavigator.tsx]().
*   **Document Review System:** A separate but integrated feedback mechanism (`useDocumentReview`) where users can add comments/feedback directly to specific lines of code or lore items. These comments are then resolved and consumed by agents as "Review Feedback" in subsequent runs [web/src/features/document-review/use-document-review.ts:28-29]().

### Feedback Resolution Pipeline
When a user submits feedback, the backend resolves the comment's anchor (position) against the current file state to ensure the agent receives accurate context, even if the file has changed since the comment was made.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        User["User"] -- "Adds Comment" --> CommentUI["DocumentReviewComment"]
        CommentUI -- "Feedback Selection" --> FeedbackTray["ReviewFeedbackTray"]
    end

    subgraph "Code Entity Space (Backend)"
        FeedbackTray -- "ChatRequest.ReviewFeedback" --> ChatService["ChatAppService.resolveReviewFeedback"]
        ChatService -- "Anchor Resolution" --> DocReview["documentreview.ForWorkspace"]
        DocReview -- "Resolved Anchor" --> AgentRun["agentrun.Options"]
    end

    AgentRun -- "Context Injection" --> LLM["LLM Prompt"]
```

For details on the diff editor integration and the feedback threading system, see **[Review Diff Editor & Document Review (#6.2)](#)**.

**Sources:**
- [web/src/features/changes/review/ChangeReviewWorkspace.tsx:75-115]()
- [web/src/features/document-review/use-document-review.ts:149-165]()
- [internal/app/chat_review_feedback.go:11-17]()
- [internal/app/chat_review_feedback_test.go:35-58]()

---

## Change Management Lifecycle

The following diagram illustrates how changes flow from the Agent's tool execution to the final user decision.

```mermaid
sequenceDiagram
    participant A as Agent Tool
    participant S as Change Service
    participant UI as AgentChangeSummaryCard
    participant R as ChangeReviewWorkspace

    A->>S: Apply Edit (Tool Call)
    S->>S: Create WorkspaceChangeSet
    S->>S: Group into WorkspaceChangeGroup
    S-->>UI: Update Summary (SSE/Query)
    UI->>R: Open Review (onReview)
    R->>S: Fetch ReviewThread
    Note over R: User audits Diffs
    R->>S: Accept / Reject / Undo
    S->>S: Commit to Disk / Revert
    S-->>UI: Invalidate Queries
```

**Sources:**
- [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:73-90]()
- [web/src/features/changes/review/ChangeReviewWorkspace.tsx:57-72]()
- [internal/workspace/change/service.go]() *(Referenced by context of `undoProjectChangeGroup`)*

---

# Page: Agent Change Summary & Undo

# Agent Change Summary & Undo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- docs/tests/large-change-regression-checklist.md
- internal/workspace/change/apply.go
- internal/workspace/change/types.go
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx

</details>



This page details the technical implementation of the agent change review system, focusing on how Denova summarizes file mutations, provides undo capabilities, and optimizes the diff review experience through eager preloading.

## Overview

When an agent executes tools like `edit_file`, `replace_file`, or `delete_file`, the backend generates a **WorkspaceChangeGroup**. The frontend captures these changes in an `AgentChangeSummaryCard`, which provides a high-level overview of additions and deletions, allows for immediate undo, and serves as the entry point for detailed diff review.

### Key Data Structures

*   **`WorkspaceChangeGroup`**: A logical collection of changes resulting from a single agent run or user action. It acts as the boundary for undo/redo operations [internal/workspace/change/types.go:180-195]().
*   **`ChangeSet`**: A single file mutation within a group, containing `before_content`, `after_content`, and specific `AppliedEdit` hunks [internal/workspace/change/types.go:124-153]().
*   **`WorkspaceChangeGroupSummary`**: A lightweight projection of a group used for rendering lists and cards without loading full file blobs [internal/workspace/change/types.go:163-178]().

## Implementation Details

### File Change Summarization

The `summarizeGroupFiles` function processes a `WorkspaceChangeGroup` to produce a per-file summary of line-level changes. It is designed to handle repeated edits to the same file within a single run by comparing the initial state (first `before_content`) to the final state (last `after_content`) [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:41-47]().

**Logic for Multi-Edit Runs:**
1.  Filters out "housekeeping" changes (e.g., changes with an `undo` origin) [web/src/features/changes/agent/AgentChangeSummaryCard.test.ts:56-69]().
2.  Aggregates edits by file path.
3.  Calculates `additions` and `deletions` using `lineDiffStats` based on the cumulative diff of that file within the group [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:11-12]().

### Undo Mechanism

The `canUndoAgentChange` utility determines if a change group is eligible for reversal. Undo is blocked if an agent run is currently active to prevent race conditions and state corruption [web/src/features/changes/agent/AgentChangeSummaryCard.test.ts:72-78]().

The undo flow follows this path:
1.  **Trigger**: User clicks the "Undo" button in `AgentChangeSummaryCard` [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:133-143]().
2.  **API Call**: Calls `undoProjectChangeGroup` [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:74]().
3.  **Backend Logic**: The `Service.Undo` (in Go) identifies the group, reverts the filesystem to the `before_content` snapshots, and records a new `ChangeSet` with the origin `undo` [internal/workspace/change/types.go:39]().
4.  **UI Update**: Upon success, the frontend invalidates project change queries and triggers the `onWorkspaceChanged` callback to refresh the editor and file tree [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:75-85]().

### Eager Preload Strategy

To ensure a zero-latency transition to the `ReviewDiffEditor`, Denova employs an eager preloading strategy:

1.  **Mount Preload**: If `eagerPreload` is true (typically for the most recent message), the card immediately fetches the review thread and pre-fetches the diff editor component [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:66-68]().
2.  **Intent Preload**: For older cards, preloading triggers on `onPointerEnter` or `onFocusCapture`, warming the cache before the user actually clicks [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:104-105]().
3.  **Component Preload**: `preloadReviewDiffEditor` ensures the heavy Monaco-based diff editor code is loaded in the background [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:55]().

## Data Flow Diagrams

### Agent Change Lifecycle

This diagram maps the flow from an Agent's tool execution to the UI Summary Card.

```mermaid
sequenceDiagram
    participant A as Agent Tool
    participant S as change.Service (Go)
    participant J as Journal/Ledger
    participant UI as AgentChangeSummaryCard (React)

    A->>S: ApplyEdits(path, edits)
    Note over S: Validates BaseRevision
    S->>S: planTextEdits()
    S->>J: commitChangeLocked()
    S-->>A: ChangeSet (ID, Rev)
    
    Note over UI: useQuery(projectChangeKeys.detail)
    UI->>S: GET /api/workspace/changes/groups/:id
    S-->>UI: WorkspaceChangeGroup
    UI->>UI: summarizeGroupFiles()
    UI->>UI: Render additions/deletions stats
```
*Sources: [internal/workspace/change/apply.go:24-64](), [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:35-47]()*

### Undo Request Flow

Associating UI actions with backend service methods.

```mermaid
graph TD
    subgraph "Frontend (React/TanStack)"
        Btn["Undo Button Click"] --> Mut["undoMutation (useMutation)"]
        Mut --> API["undoProjectChangeGroup()"]
    end

    subgraph "Backend (Go Service)"
        API --> Route["POST /groups/:id/undo"]
        Route --> Service["change.Service.Undo"]
        Service --> FS["Restore Filesystem"]
        Service --> Ledger["Append 'undo' ChangeSet"]
    end

    Ledger --> Mut
    Mut --> Invalidate["invalidateProjectChangeQueries"]
    Invalidate --> Refresh["onWorkspaceChanged(paths)"]
```
*Sources: [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:73-90](), [internal/workspace/change/types.go:39]()*

## Component Interface: AgentChangeSummaryCard

| Prop | Type | Description |
| :--- | :--- | :--- |
| `projectId` | `string` | The active workspace identifier. |
| `summary` | `WorkspaceChangeGroupSummary` | Lightweight metadata for the change group. |
| `eagerPreload` | `boolean` | If true, pre-fetches diff data on mount. |
| `onReview` | `function` | Callback to open the full `ReviewDiffEditor`. |
| `onWorkspaceChanged`| `function` | Callback to notify the workbench of file updates. |

*Sources: [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:14-21]()*

## Technical Constraints & Safety

*   **Revision Check**: The backend enforces `BaseRevision` matching. If a file was modified by another process before the agent's edit is applied, the service returns `ErrorCodeRevisionConflict` [internal/workspace/change/apply.go:219-225]().
*   **Size Limits**: Individual file mutations are capped at 16MB (`maxWorkspaceMutationFileBytes`) to prevent memory exhaustion [internal/workspace/change/apply.go:15]().
*   **UTF-8 Requirement**: Workspace edits only support valid UTF-8 text files [internal/workspace/change/apply.go:172-176]().

*Sources: [internal/workspace/change/apply.go:14-20](), [internal/workspace/change/types.go:9-16]()*

---

# Page: Review Diff Editor & Document Review

# Review Diff Editor & Document Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handler_document_review_test.go
- internal/api/handler_lore_workspace_test.go
- internal/app/chat_review_feedback.go
- internal/app/chat_review_feedback_test.go
- web/src/components/Chat/ModelProfileSwitcher.tsx
- web/src/components/Chat/ModelProfileSwitcher.ui.test.tsx
- web/src/components/monaco/DenovaMonaco.test.tsx
- web/src/components/monaco/DenovaMonaco.tsx
- web/src/features/changes/review/ChangeReviewWorkspace.test.tsx
- web/src/features/changes/review/ChangeReviewWorkspace.tsx
- web/src/features/changes/review/ReviewDiffEditor.test.ts
- web/src/features/changes/review/ReviewDiffEditor.tsx
- web/src/features/changes/review/ReviewFileNavigator.test.tsx
- web/src/features/changes/review/ReviewFileNavigator.tsx
- web/src/features/changes/review/ReviewToolbar.tsx
- web/src/features/changes/review/review-diff.css
- web/src/features/chapters/components/chapter-diff-view.test.tsx
- web/src/features/chapters/components/chapter-diff-view.tsx
- web/src/features/document-review/api.test.ts
- web/src/features/document-review/use-document-review.test.tsx
- web/src/features/document-review/use-document-review.ts
- web/src/features/files/FilesTab.test.tsx
- web/src/features/files/ProjectSourceEditor.test.tsx
- web/src/features/files/ProjectSourceEditor.tsx
- web/src/i18n/locales/en-US/changes.ts
- web/src/i18n/locales/zh-CN/changes.ts

</details>



The Change Review system provides a high-fidelity interface for inspecting, commenting on, and applying changes generated by agents or users. It bridges the gap between raw file modifications and human-in-the-loop decision-making through a specialized Monaco-based diffing environment and a robust document review service.

## Architecture Overview

The review system is orchestrated by the `ChangeReviewWorkspace`, which serves as the primary container for the multi-file review experience. It integrates file navigation, version history, and inline feedback.

### Key Components

| Component | Responsibility |
|:---|:---|
| `ChangeReviewWorkspace` | Orchestrates the review state, manages layout preferences, and handles API interactions for accepting/rejecting changes. |
| `ReviewDiffEditor` | A specialized Monaco editor wrapper that supports both "Unified" and "Split" diff modes with inline comment injection. |
| `ReviewToolbar` | Provides controls for switching between cumulative and per-group views, toggling layouts, and executing review decisions. |
| `ReviewFileNavigator` | A sidebar component for navigating between changed files, showing addition/deletion stats per file. |
| `ReviewEditorAdapter` | Manages the lifecycle of Monaco view zones and decorations to inject React-based comment threads into the editor. |

**Sources:**
- `web/src/features/changes/review/ChangeReviewWorkspace.tsx:75-120`
- `web/src/features/changes/review/ReviewDiffEditor.tsx:55-80`
- `web/src/features/changes/review/ReviewToolbar.tsx:39-50`

---

## Data Flow: Review Decision Pipeline

When a user reviews a change, the system transitions the `WorkspaceChangeGroup` state through the backend `ReviewProjectChangeGroup` handler.

### Natural Language to Code Entity Mapping

| Concept | Code Entity |
|:---|:---|
| **Review Session** | `ReviewThread` [web/src/features/changes/types.ts]() |
| **Change Batch** | `WorkspaceChangeGroup` [web/src/features/changes/types.ts]() |
| **Review Action** | `reviewProjectChangeGroup` [web/src/features/changes/api.ts]() |
| **Feedback Thread** | `documentreview.Thread` [internal/workspace/documentreview/thread.go]() |

### Review Sequence Diagram

This diagram illustrates the flow from a UI interaction in the `ReviewToolbar` to the backend state update.

```mermaid
sequenceDiagram
    participant U as User
    participant RT as ReviewToolbar
    participant CRW as ChangeReviewWorkspace
    participant API as Backend API
    participant WS as WorkspaceService

    U->>RT: Click "Accept Run"
    RT->>CRW: onReview("accept")
    CRW->>API: reviewProjectChangeGroup(projectId, groupId, {decision: "accept"})
    Note over API: internal/app/chat_review_feedback.go
    API->>WS: Apply WorkspaceChangeSet
    WS-->>API: affectedPaths[]
    API-->>CRW: WorkspaceChangeMutationResult
    CRW->>CRW: invalidateProjectChangeQueries()
    CRW-->>U: Toast Success & Refresh Diff
```

**Sources:**
- `web/src/features/changes/review/ReviewToolbar.tsx:30-31`
- `web/src/features/changes/review/ChangeReviewWorkspace.tsx:234-260`
- `internal/app/chat_review_feedback.go:67-85`

---

## Review Diff Editor Implementation

The `ReviewDiffEditor` is a complex integration of `@monaco-editor/react` that handles dynamic content projection.

### Diff Layouts
1.  **Split View**: Standard side-by-side comparison using `DenovaMonacoDiffEditor` [web/src/features/changes/review/ReviewDiffEditor.tsx:7-7]().
2.  **Unified View**: A custom projection implemented via `UnifiedReviewEditorAdapter`. It calculates which lines to show based on change proximity and comment anchors to provide a continuous reading experience [web/src/features/changes/review/ReviewDiffEditor.tsx:109-117]().

### Inline Comment Injection
Comments are injected into the Monaco editor using **View Zones**. The `ReviewEditorAdapter` calculates the correct vertical space to reserve and uses React Portals (`createPortal`) to render `InlineCommentThread` components directly within the editor's scrollable area.

```mermaid
graph TD
    subgraph "ReviewDiffEditor"
        A["ReviewDiffEditor.tsx"] --> B["ReviewEditorAdapter"]
        B --> C["Monaco ViewZones"]
        B --> D["React Portals"]
        D --> E["InlineCommentThread.tsx"]
    end
    
    subgraph "Data Management"
        F["useProjectChangeReviewThread"] --> A
        G["Utf8OffsetIndex"] --> B
    end

    style A stroke-width:2px
    style E stroke-width:2px
```

**Sources:**
- `web/src/features/changes/review/ReviewDiffEditor.tsx:66-73`
- `web/src/features/changes/review/monaco/review-editor-adapter.ts:1-20`
- `web/src/features/changes/review/monaco/utf8-offset-index.ts:1-10`

---

## Document Review Service

The backend document review service manages persistent feedback threads attached to specific file versions (revisions).

### Anchor Resolution
A critical feature of the review service is the ability to project anchors across file edits. When a file is modified, existing comment anchors (defined by `Start`, `End`, `Prefix`, and `Suffix`) are re-calculated using the `documentreview` service to ensure feedback stays relevant even if the surrounding text moves.

### Feedback Lifecycle in Chat
When an agent is invoked, the system resolves pending review feedback into the agent's context.
1.  **Resolution**: The `resolveReviewFeedback` function in `internal/app/chat_review_feedback.go` maps `ReviewThreadID` to actual file content and anchors [internal/app/chat_review_feedback.go:32]().
2.  **Consumption**: Once the agent generates a response based on the feedback, `consumeResolvedReviewFeedback` marks those comments as resolved, removing them from the active review UI [internal/app/chat_review_feedback.go:32]().

### Target Types
The review system supports multiple target kinds:
- `TargetKindWorkspaceFile`: Standard file paths (e.g., `chapters/ch01.md`).
- `TargetKindLoreItem`: Structured lore entries, targeting specific fields like `content` [internal/app/chat_review_feedback.go:32]().

**Sources:**
- `internal/workspace/documentreview/thread.go`
- `internal/app/chat_review_feedback.go:35-90`
- `internal/app/chat_review_feedback.go:92-147`

---

## UI Components & Navigation

### Review Toolbar
The `ReviewToolbar` (`web/src/features/changes/review/ReviewToolbar.tsx`) manages the top-level state of the review session:
- **Scope Selection**: Toggle between "Cumulative" (all changes in the thread) and specific "History Groups" [web/src/features/changes/review/ReviewToolbar.tsx:60-84]().
- **Stats**: Displays total additions (`+`) and deletions (`-`) for the current scope [web/src/features/changes/review/ReviewToolbar.tsx:58-59]().

### Review File Navigator
The `ReviewFileNavigator` provides a vertical list of all files impacted by the current change group. It allows users to quickly jump to specific diff sections within the main scroll area of the `ChangeReviewWorkspace` [web/src/features/changes/review/ChangeReviewWorkspace.tsx:91-93]().

**Sources:**
- `web/src/features/changes/review/ReviewToolbar.tsx:52-150`
- `web/src/features/changes/review/ReviewFileNavigator.tsx`
- `web/src/features/changes/review/ChangeReviewWorkspace.tsx:119-123`

---

# Page: Developer Tools: Trajectory & Continual Learning

# Developer Tools: Trajectory & Continual Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/continual-learning-user-state-design.md
- internal/agents/builder_prompt_test.go
- internal/agents/chat/public_events.go
- internal/agents/chat/public_events_test.go
- internal/agents/chat/public_interactive_output.go
- internal/agents/harnessstate/manager_test.go
- internal/agents/subagent_test.go
- web/src/features/agents/ContinualLearningPage.tsx
- web/src/features/trajectory/TrajectoryContentInspector.tsx
- web/src/features/trajectory/TrajectoryContentLedger.tsx
- web/src/features/trajectory/TrajectoryConversationRows.tsx
- web/src/features/trajectory/TrajectoryInspector.tsx
- web/src/features/trajectory/TrajectoryLedger.tsx
- web/src/features/trajectory/TrajectoryPage.test.tsx
- web/src/features/trajectory/TrajectoryPage.tsx
- web/src/features/trajectory/TrajectoryTimeline.tsx
- web/src/features/trajectory/TrajectoryTraceWorkspace.tsx
- web/src/features/trajectory/trajectory-content-types.ts
- web/src/features/trajectory/trajectory-content.ts
- web/src/i18n/locales/en-US/trajectory.ts
- web/src/i18n/locales/zh-CN/trajectory.ts

</details>



Denova provides a suite of developer-focused tools for inspecting the inner workings of Agent execution and optimizing Agent behavior over time. These tools are primarily accessed through the **Trajectory** and **Continual Learning** interfaces in Developer Mode.

The system captures high-fidelity traces of every Agent interaction, including model-visible prompts, tool execution details, and precise timing metrics. These traces serve as the foundation for the **Continual Learning** pipeline, where specific runs can be selected as "evidence" to guide the system's automated optimization of prompts and strategies.

## Trajectory Inspection

The Trajectory system provides a multi-layered view of Agent runs, moving from high-level timing overviews to exact, raw protocol exchanges. It is implemented primarily via the `TrajectoryPage` component [web/src/features/trajectory/TrajectoryPage.tsx:23-25]().

### Core Components
*   **Trajectory Ledger**: A hierarchical tree view of model calls, tool calls, and events. It supports filtering by kind (Model, Tools, Context, Errors) and searching across metadata [web/src/i18n/locales/en-US/trajectory.ts:117-130]().
*   **Trajectory Content Ledger**: Reconstructs the readable conversation and exact per-request message sources [web/src/features/trajectory/TrajectoryContentLedger.tsx:27-32]().
*   **Trajectory Timeline**: Visualizes the execution flow, highlighting Time to First Token (TTFT), tool execution latency, and idle gaps [web/src/features/trajectory/TrajectoryTimeline.tsx]().
*   **Record Inspector**: A detailed pane for examining the specific arguments, schemas, and raw JSON of any selected event [web/src/features/trajectory/TrajectoryContentInspector.tsx:34-40]().

### Data Reconstruction Pipeline
The system reconstructs the Agent's "mental state" at any point in time by analyzing the `AgentRunTrace` [web/src/features/trajectory/trajectory-content.ts:57-60]().

| Code Entity | Role |
| :--- | :--- |
| `analyzeTrajectoryContent` | Main pipeline for reconstructing conversation history from raw JSONL traces [web/src/features/trajectory/trajectory-content.ts:57](). |
| `TrajectoryContentEntry` | Represents a single semantic unit (System Prompt, User Message, Assistant History) [web/src/features/trajectory/trajectory-content-types.ts:36](). |
| `TrajectoryToolExchange` | Pairs a tool call with its corresponding result and execution metadata [web/src/features/trajectory/trajectory-content-types.ts:61](). |

For details, see [Trajectory Inspector](#7.1).

## Continual Learning & Harness Optimizer

Continual Learning is the process of using past Trajectory data to improve future Agent performance. This is managed through the **Harness State**, which acts as a persistent memory of "learned" behaviors and project-specific optimizations.

### Harness State Management
The `HarnessWorkspace` allows developers to select specific trajectories as "Evidence" [web/src/features/trajectory/TrajectoryPage.tsx:124-132](). This evidence is then fed into the `HarnessOptimizerChat`, an agentic interface designed to refine the `CREATOR.md` or other system instructions based on observed successes or failures.

### Backend Orchestration
The backend manages the lifecycle of these improvements through the `harnessstate` package.

| Service / Class | Responsibility |
| :--- | :--- |
| `harnessstate.Manager` | Manages the durable storage and versioning of the harness state [internal/agents/subagent_test.go:51-55](). |
| `PublicEventProjector` | Projects internal agent events into the SSE stream for the UI to display [internal/agents/chat/public_events.go:21-25](). |
| `HarnessOptimizerChat` | (UI) Interface for interacting with the optimization agent. |

For details, see [Continual Learning & Harness Optimizer](#7.2).

## System Architecture: Trace to UI

The following diagram illustrates how raw execution events from the Go backend are transformed into the interactive Trajectory UI.

### Data Flow: Execution to Inspection
```mermaid
graph TD
    subgraph "Backend (Go)"
        A["agent.Event"] -- "Project()" --> B["PublicEventProjector"]
        B -- "SSE / JSONL" --> C["agentrun.Event"]
    end

    subgraph "Frontend (React)"
        C -- "API Call" --> D["getAgentRunTrace"]
        D --> E["analyzeTrajectoryContent"]
        E --> F["TrajectoryTraceWorkspace"]
        
        subgraph "UI Views"
            F --> G["TrajectoryTimeline"]
            F --> H["TrajectoryContentLedger"]
            F --> I["TrajectoryContentInspector"]
        end
    end
    
    style A stroke-dasharray: 5 5
    style C stroke-width: 2px
```
**Sources:** [internal/agents/chat/public_events.go:101-105](), [web/src/features/trajectory/trajectory-content.ts:57-60](), [web/src/features/trajectory/TrajectoryPage.tsx:88-91]()

### Continual Learning Feedback Loop
This diagram shows how the developer uses the tools to close the loop between execution and optimization.

```mermaid
graph LR
    subgraph "Execution"
        Run["Agent Run"] --> Trace["AgentRunTrace (JSONL)"]
    end

    subgraph "Inspection"
        Trace --> Insp["TrajectoryPage"]
        Insp --> Select["Select Evidence"]
    end

    subgraph "Optimization"
        Select --> State["Harness State"]
        State --> Opt["HarnessOptimizerChat"]
        Opt -- "Refine" --> Prompt["System Prompt / CREATOR.md"]
    end

    Prompt -- "Injects into" --> Run
```
**Sources:** [web/src/features/trajectory/TrajectoryPage.tsx:23-33](), [internal/agents/subagent_test.go:59-70](), [docs/continual-learning-user-state-design.md]()

## Developer Mode Controls
In the UI, these tools are gated by the `DeveloperMode` flag in `config.toml` [internal/agents/subagent_test.go:50](). When enabled:
*   The **Trajectory** tab appears in the workbench shell.
*   The system captures **full content** (prompts/responses) instead of just metadata [web/src/i18n/locales/en-US/trajectory.ts:65]().
*   **SubAgents** can be inspected as nested runs within the parent trajectory [internal/agents/chat/public_events.go:111-116]().

### Key Metrics Tracked
The system provides several key performance indicators (KPIs) for every model call:
*   **TTFT**: Time to First Token [web/src/i18n/locales/en-US/trajectory.ts:47]().
*   **Throughput**: Tokens generated per second [web/src/i18n/locales/en-US/trajectory.ts:48]().
*   **Token Usage**: Breakdown of prompt, completion, and cached tokens [internal/agents/chat/public_events_test.go:31-35]().
*   **Tool Gap**: The time spent between the model requesting a tool and the tool starting execution [web/src/i18n/locales/en-US/trajectory.ts:132]().

---

# Page: Trajectory Inspector

# Trajectory Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/agents/run/ledger.go
- internal/agents/run/trace_content.go
- internal/agents/run/trace_content_test.go
- internal/agents/run/tracing.go
- web/src/features/trajectory/TrajectoryContentInspector.tsx
- web/src/features/trajectory/TrajectoryContentLedger.tsx
- web/src/features/trajectory/TrajectoryConversationRows.tsx
- web/src/features/trajectory/TrajectoryInspector.tsx
- web/src/features/trajectory/TrajectoryLedger.tsx
- web/src/features/trajectory/TrajectoryPage.test.tsx
- web/src/features/trajectory/TrajectoryPage.tsx
- web/src/features/trajectory/TrajectoryTimeline.tsx
- web/src/features/trajectory/TrajectoryTraceWorkspace.tsx
- web/src/features/trajectory/trajectory-analysis.ts
- web/src/features/trajectory/trajectory-content-types.ts
- web/src/features/trajectory/trajectory-content.test.ts
- web/src/features/trajectory/trajectory-content.ts
- web/src/i18n/locales/en-US/trajectory.ts
- web/src/i18n/locales/zh-CN/trajectory.ts

</details>



The **Trajectory Inspector** is a developer-mode diagnostic suite designed to provide deep observability into Agent execution. It allows engineers to inspect hierarchical call structures, analyze model-visible prompts and responses, and profile latency across three primary dimensions: model inference, tool execution, and system idle time.

## Overview and Data Flow

The trajectory system functions as a post-mortem and real-time analysis tool for Agent "Runs." A Run is a single execution loop of an agent (e.g., a Writing Agent or Director Agent).

### System Mapping: Natural Language to Code Entities

| System Concept | Code Entity (Frontend) | Code Entity (Backend) |
| :--- | :--- | :--- |
| **Run Trace** | `AgentRunTrace` [[web/src/lib/api.ts:10-10]]() | `Ledger` [[internal/agents/run/ledger.go:20-25]]() |
| **Execution Span** | `TrajectorySpan` [[web/src/features/trajectory/trajectory-analysis.ts:7-7]]() | `TraceSpanRecord` [[internal/agents/run/tracing.go:102-113]]() |
| **Model Content** | `TrajectoryContentEntry` [[web/src/features/trajectory/trajectory-content-types.ts:36-59]]() | `TraceContentRecord` [[internal/agents/run/tracing.go:118-124]]() |
| **Content Pipeline** | `analyzeTrajectoryContent` [[web/src/features/trajectory/trajectory-content.ts:57-57]]() | `trace_content.go` [[internal/agents/run/trace_content.go:1-1]]() |

### Data Flow Diagram

The following diagram illustrates how raw JSONL traces from the backend are transformed into the interactive UI components.

```mermaid
graph TD
    subgraph "Backend (Go)"
        A["Agent Loop"] -->|Record| B["Ledger (.jsonl)"]
        B -->|HTTP GET /api/agent/run/trace| C["Trace Service"]
    end

    subgraph "Frontend Analysis Pipeline"
        C --> D["analyzeTrajectory (Metrics/Spans)"]
        C --> E["analyzeTrajectoryContent (Prompts/Tools)"]
    end

    subgraph "UI Layer (TrajectoryPage)"
        D --> F["TrajectoryTimeline"]
        D --> G["TrajectoryLedger (Call Tree)"]
        E --> H["TrajectoryContentLedger (Conversation)"]
        F & G & H --> I["TrajectoryContentInspector (Detail Pane)"]
    end
```
**Sources:** [[internal/agents/run/ledger.go:20-25]](), [[web/src/features/trajectory/TrajectoryPage.tsx:88-106]](), [[web/src/features/trajectory/trajectory-content.ts:57-65]]()

---

## Core UI Components

### TrajectoryPage
The top-level container [[web/src/features/trajectory/TrajectoryPage.tsx:23-23]]() manages the state for the current trace, selected runs, and the active workspace tab (Trajectory vs. Harness). It handles the initial fetch of global runs via `getGlobalAgentRunTraces` [[web/src/features/trajectory/TrajectoryPage.tsx:48-48]]() and coordinates the export of traces to local files [[web/src/features/trajectory/TrajectoryPage.tsx:108-122]]().

### TrajectoryTraceWorkspace
The primary workspace for a single trace. It synchronizes selection across the timeline, the call tree, and the conversation view [[web/src/features/trajectory/TrajectoryTraceWorkspace.tsx:1-1]]().

### TrajectoryTimeline
A three-lane visualization tool for profiling latency [[web/src/features/trajectory/TrajectoryTimeline.tsx:30-36]]().
- **Lanes**: Input, Model, and Tools [[web/src/features/trajectory/TrajectoryTimeline.tsx:109-111]]().
- **Latency Modes**: Supports "Actual time", "Compress idle" (removes large gaps between steps), and "Equal steps" [[web/src/i18n/locales/en-US/trajectory.ts:51-53]]().
- **Interactions**: Wheel zoom, right-drag pan, and range selection to filter the content ledger [[web/src/features/trajectory/TrajectoryTimeline.tsx:120-144]]().

### TrajectoryLedger
Displays the **Call Tree** [[web/src/i18n/locales/en-US/trajectory.ts:118-118]](). It uses the span hierarchy to show parent-child relationships between agent tasks, sub-agent calls, and tool executions.

---

## Content Analysis Pipeline

The `analyzeTrajectoryContent` function is the core logic for reconstructing what the model "saw" during execution [[web/src/features/trajectory/trajectory-content.ts:57-57]]().

### Reconstruction Logic
1. **Request Capturing**: Identifies `llm_input` and `llm_output` records to form `RequestCapture` objects [[web/src/features/trajectory/trajectory-content.ts:67-85]]().
2. **Context Diffing**: Compares the message list of the current request against the previous one. If the prefix changed, it inserts a "Input Snapshot Changed" entry to signal context compression or rotation [[web/src/features/trajectory/trajectory-content.ts:121-137]]().
3. **Tool Exchange Matching**: Pairs `tool_call` entries from assistant responses with corresponding `tool_output` records found in subsequent system messages or execution logs [[web/src/features/trajectory/trajectory-content.ts:185-185]]().

### TrajectoryContentLedger
This component renders the reconstructed conversation [[web/src/features/trajectory/TrajectoryContentLedger.tsx:27-27]]().
- **Readable Mode**: A cleaned-up view similar to a chat interface.
- **Debug Mode**: Shows raw internal entries, including exact system prompt updates and context snapshots [[web/src/features/trajectory/TrajectoryConversationRows.tsx:110-122]]().
- **Search**: Supports filtering entries by text content, tool names, or specific latency ranges selected on the timeline [[web/src/features/trajectory/TrajectoryContentLedger.tsx:85-88]]().

**Sources:** [[web/src/features/trajectory/trajectory-content.ts:94-182]](), [[web/src/features/trajectory/TrajectoryContentLedger.tsx:77-89]]()

---

## The Record Inspector

The `TrajectoryContentInspector` provides a detailed breakdown of a selected entry or tool call [[web/src/features/trajectory/TrajectoryContentInspector.tsx:34-34]]().

| Tab | Purpose |
| :--- | :--- |
| **Summary** | High-level metadata: tokens, duration, and status [[web/src/features/trajectory/TrajectoryContentInspector.tsx:140-147]](). |
| **Arguments** | Raw JSON arguments passed to a tool [[web/src/features/trajectory/TrajectoryContentInspector.tsx:117-117]](). |
| **Response** | The output returned by the tool or model [[web/src/features/trajectory/TrajectoryContentInspector.tsx:117-117]](). |
| **Schema** | The JSON Schema definition for the tool at the time of the call [[web/src/features/trajectory/TrajectoryContentInspector.tsx:117-117]](). |
| **Prompt** | The full System Prompt active during that specific request [[web/src/features/trajectory/TrajectoryContentInspector.tsx:100-104]](). |

**Sources:** [[web/src/features/trajectory/TrajectoryContentInspector.tsx:98-134]](), [[web/src/i18n/locales/en-US/trajectory.ts:152-156]]()

---

## Backend Tracing Implementation

Tracing is implemented via a `TraceSink` interface in Go [[internal/agents/run/ledger.go:42-44]]().

### Capture Levels
The system supports three levels of detail, configured via `SetTraceRuntimeConfig` [[internal/agents/run/tracing.go:43-49]]():
1. **Off**: No tracing.
2. **Summary**: Captures spans and metadata only (minimal disk impact).
3. **Debug**: Captures full model-visible content (prompts, tool results). This is restricted to Developer Mode to prevent accidental leakage of large amounts of data in production-like environments [[internal/agents/run/tracing.go:54-58]]().

### Span Lifecycle
Spans are managed via Go context [[internal/agents/run/tracing.go:133-142]](). A span starts with `StartTraceSpan` and must be closed with `Finish` to record duration and status [[internal/agents/run/tracing.go:222-233]]().

```mermaid
sequenceDiagram
    participant A as Agent Loop
    participant T as Tracing Module
    participant L as Ledger (JSONL)

    A->>T: StartRootTraceSpan(attrs)
    T->>L: Write "run_created"
    A->>T: StartTraceSpan("llm_call")
    T->>L: (In Memory) Track StartTime
    A->>T: RecordContent("llm_input", payload)
    T->>L: Write "llm_input" + Payload
    A->>T: Span.Finish("success")
    T->>L: Write TraceSpanRecord (Duration, Status)
```
**Sources:** [[internal/agents/run/tracing.go:178-204]](), [[internal/agents/run/ledger.go:103-119]]()

---

# Page: Continual Learning & Harness Optimizer

# Continual Learning & Harness Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/continual-learning-user-state-design.md
- internal/agents/builder_prompt_test.go
- internal/agents/chat/public_events.go
- internal/agents/chat/public_events_test.go
- internal/agents/chat/public_interactive_output.go
- internal/agents/harnessstate/manager_test.go
- internal/agents/subagent_test.go
- internal/agents/trajectory/catalog.go
- internal/app/continuallearning/contracts.go
- internal/app/continuallearning/optimizer.go
- internal/app/continuallearning/service.go
- internal/app/continuallearning/service_test.go
- web/src/features/agents/ContinualLearningPage.test.tsx
- web/src/features/agents/ContinualLearningPage.tsx
- web/src/features/agents/HarnessOptimizerChat.tsx

</details>



The Continual Learning system provides a self-improving feedback loop for Denova agents. It leverages the **Harness Optimizer**—a specialized agent session—to analyze execution trajectories and outcomes, subsequently refining the **Harness State** (prompts, tool descriptions, and sub-agent definitions) to improve future performance.

## 1. System Architecture

The architecture separates the reusable Agent state mechanics from the product-level versioning and optimization logic.

### 1.1 Logical Flow
The system follows a cyclic improvement pattern where environment traces are transformed into state improvements.

Title: Continual Learning Feedback Loop
```mermaid
flowchart LR
    ENV["Writing / Game Environment"] --> TRAJ["Trajectory Catalog (Sessions + Traces + Outcomes)"]
    TRAJ --> TRIGGER["Manual / Scheduled Trigger"]
    TRIGGER --> OPT["Harness Optimizer (Agent)"]
    OPT --> DRAFT["Harness State Draft"]
    DRAFT --> VALIDATE["Schema Validation"]
    VALIDATE --> PUBLISH["Atomic Publish & Git Record"]
    PUBLISH --> STATE["Authoritative Harness State"]
    STATE --> RUN["New Agent Runs"]
    RUN --> ENV
```
**Sources:** [docs/continual-learning-user-state-design.md:10-20](), [internal/app/continuallearning/optimizer.go:182-186]()

### 1.2 Module Boundaries
| Module | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `agent/state` | Reusable state mechanics (no Denova schema) | `ChangeSet`, `Snapshot`, `Revision` |
| `internal/agents/harnessstate` | Denova-specific schema & validation | `Manager`, `Harness`, `ScriptToolMetadata` |
| `internal/app/continuallearning` | Orchestration, Git history, & Optimization | `Service`, `stateHistory`, `HarnessOptimizer` |
| `internal/agents/trajectory` | Redacted resource projection | `Catalog`, `OutcomeStore`, `ReadAdapter` |

**Sources:** [docs/continual-learning-user-state-design.md:38-60](), [internal/app/continuallearning/service.go:27-45]()

## 2. Harness State Manager

The `harnessstate.Manager` acts as the bridge between the raw file system and the structured agent definitions. It is only active when `Labs.DeveloperMode` is enabled [internal/agents/harnessstate/manager_test.go:16-28]().

### 2.1 State Schema
The Harness State is persisted in `<DenovaDir>/state/` and comprises four primary categories:

1.  **Prompts**: Located in `prompts/<agent-kind>.md`. These are appended to the immutable runtime contract [docs/continual-learning-user-state-design.md:109-118]().
2.  **Context**: Fragments in `context/*.md` used for durable memory (e.g., style preferences) [docs/continual-learning-user-state-design.md:123-135]().
3.  **Tool Descriptions**: Defined in `tools.toml` to override how agents understand existing tools [docs/continual-learning-user-state-design.md:141-146]().
4.  **Sub-Agents**: Defined in `subagents/<id>.md` to create specialized delegated agents [docs/continual-learning-user-state-design.md:148-165]().

### 2.2 Validation & Diagnostics
The manager enforces strict schema validation during updates. If a change violates the schema (e.g., invalid frontmatter or exceeding token limits), it returns a `ValidationError` containing multiple `Diagnostic` objects [internal/agents/harnessstate/manager_test.go:140-160]().

**Sources:** [internal/agents/harnessstate/manager_test.go:61-93](), [internal/app/continuallearning/contracts.go:105-111]()

## 3. Trajectory Catalog

The Trajectory system projects historical data as read-only resources for the Optimizer. It uses a custom URI scheme: `trajectory://`.

### 3.1 Resource Types
| URI | Description |
| :--- | :--- |
| `trajectory://index` | List of projects, sessions, and run summaries [internal/agents/trajectory/catalog.go:191-196](). |
| `trajectory://outcomes` | Append-only feedback (positive/negative) [internal/agents/trajectory/catalog.go:136-138](). |
| `trajectory://projects/{p}/runs/{r}` | Detailed trace of a specific agent run [internal/agents/trajectory/catalog.go:167-172](). |

### 3.2 Security & Redaction
To prevent prompt injection or leaking sensitive paths, the `trajectory.Catalog` performs:
*   **Path Redaction**: Replaces machine-specific absolute paths with relative workspace placeholders [internal/agents/trajectory/catalog.go:164-172]().
*   **Thinking Suppression**: Excludes internal model "thinking" blocks from the history projected to the agent [docs/continual-learning-user-state-design.md:199-200]().
*   **Cap Enforcement**: Limits the number of entries (default 100, max 500) to prevent context window overflow [internal/agents/trajectory/catalog.go:29-33]().

**Sources:** [internal/agents/trajectory/catalog.go:35-46](), [internal/agents/trajectory/catalog.go:89-101]()

## 4. Harness Optimizer

The `HarnessOptimizer` is a specialized agent cycle that executes with a specific `RuntimeMode` and enhanced tool access.

Title: Harness Optimizer Execution Data Flow
```mermaid
graph TD
    subgraph "Denova App Layer"
        Service["continuallearning.Service"]
        History["stateHistory (Git-backed)"]
    end

    subgraph "Agent Runtime"
        Cycle["agentexecution.Cycle"]
        HarnessAgent["HarnessOptimizerAgent"]
        TrajectoryAdapter["trajectory.ReadAdapter"]
    end

    Service -->|StartTask| Cycle
    Cycle --> HarnessAgent
    HarnessAgent -->|read trajectory://| TrajectoryAdapter
    HarnessAgent -->|write harness state| Service
    Service -->|recordSuccess| History
    History -->|commit| Git[".git/ in state root"]
```
**Sources:** [internal/app/continuallearning/optimizer.go:29-57](), [internal/app/continuallearning/optimizer.go:123-154]()

### 4.1 Execution Lifecycle
1.  **Initialization**: The service acquires a root operation and builds an agent cycle [internal/app/continuallearning/optimizer.go:76-84]().
2.  **Tool Binding**: A `trajectory.ReadAdapter` is bound to the agent's `read` tool, allowing it to "see" the `trajectory://` scheme [internal/app/continuallearning/optimizer.go:144-161]().
3.  **Instruction**: Depending on the trigger (Manual vs. Scheduled), the agent is given specific goals to minimize unnecessary changes [internal/app/continuallearning/optimizer.go:48-53]().
4.  **Settlement**: Upon successful completion, the `recordCurrentState` function triggers a Git commit in the state history [internal/app/continuallearning/optimizer.go:182-197]().

**Sources:** [internal/app/continuallearning/optimizer.go:170-186](), [internal/app/continuallearning/service.go:169-175]()

## 5. Continual Learning UI

The frontend implementation provides a management interface for the Harness State and the Optimizer's history.

### 5.1 ContinualLearningPage
The main management view (`ContinualLearningPage.tsx`) facilitates:
*   **State Editing**: A Markdown/TOML editor with live diagnostics [web/src/features/agents/ContinualLearningPage.tsx:29-30]().
*   **Version Timeline**: A view of previous state versions using `VersionTimeline`, allowing for diffing and restoration [web/src/features/agents/ContinualLearningPage.tsx:25-26]().
*   **Script Tool Management**: Dialogs for creating new script-based tools [web/src/features/agents/ContinualLearningPage.tsx:149-155]().

### 5.2 HarnessOptimizerChat
The `HarnessOptimizerChat.tsx` component provides a specialized chat interface for interacting with the Optimizer agent. It handles the SSE stream of events (chunks, thinking, tool calls) specific to the optimization process.

**Sources:** [web/src/features/agents/ContinualLearningPage.tsx:52-75](), [web/src/features/agents/ContinualLearningPage.tsx:198-210]()

## 6. Data Consistency & Versioning

### 6.1 Git-backed History
The `stateHistory` class manages a `go-git` repository inside `<DenovaDir>/state/.git`. This is an internal implementation detail not exposed to the agent [docs/continual-learning-user-state-design.md:78-83]().
*   **Atomic Updates**: Updates are wrapped in a file lock to prevent concurrent Git operations [internal/app/continuallearning/service.go:158-165]().
*   **Opaque IDs**: Versions are referenced via `StateVersionID`, which are opaque strings (typically Git hashes) [internal/app/continuallearning/contracts.go:36-45]().

### 6.2 Run Consistency
To ensure stability, all cycles within a single Agent Run use a pinned `Revision` of the Harness State. Even if the state is updated globally during a long-running session, the active agent continues using the snapshot it was initialized with [docs/continual-learning-user-state-design.md:168-172]().

**Sources:** [internal/app/continuallearning/service.go:188-197](), [internal/app/continuallearning/contracts.go:47-57]()

---

# Page: Infrastructure & Build Pipeline

# Infrastructure & Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- cmd/denova/main.go
- cmd/denova/main_test.go
- internal/api/handler_lore_classification_test.go
- internal/api/server.go
- internal/app/image/interactive_test.go
- npm/.gitignore
- scripts/bootstrap.sh
- scripts/build-github-release.sh
- scripts/build-npm-package.mjs
- scripts/install.sh
- scripts/install_test.sh
- scripts/restart-backend.sh
- scripts/restart-dev.ps1

</details>



The Denova infrastructure encompasses the complete lifecycle of the application, from local development and automated testing to cross-platform release packaging and in-app updates. The pipeline is designed to ensure consistency across Go and Node.js environments while providing a robust distribution mechanism for end-users.

### Pipeline Overview

The infrastructure is centered around GitHub Actions for CI/CD, with local shell and PowerShell scripts facilitating development workflows. The build process unifies the Go backend and Vite-based React frontend into a single distributable archive.

Denova Build Hierarchy:
1.  **Validation**: Linting, i18n key checks, and unit tests for both Go and TypeScript.
2.  **Frontend Build**: Production compilation of the React application via Vite.
3.  **Backend Compilation**: Cross-platform Go builds with version metadata injection.
4.  **Packaging**: Bundling binaries, assets, and skills into platform-specific archives (tar.gz/zip).
5.  **Distribution**: GitHub Release assets and `npm` package publishing.

### CI/CD & Release Process

Automated workflows handle the verification of every pull request and the generation of production releases. The release pipeline performs rigorous metadata validation to ensure that `package.json` versions, `CHANGELOG.md` entries, and Git tags are perfectly synchronized before artifacts are published [.github/workflows/release.yml:49-61]().

For details on GitHub Actions, cross-platform compilation, and the npm distribution, see **[CI/CD & Release Process](#8.1)**.

### In-App Update System

Denova includes a self-updating mechanism that allows users to upgrade to the latest version directly from the UI. This system relies on a secondary `denova-updater` binary that manages the process of downloading, verifying checksums, and replacing the application files while the main process is staged for restart [scripts/build-github-release.sh:190-192]().

For details on the update manifest, verification logic, and the updater binary, see **[In-App Update System](#8.2)**.

### Development Environment Tools

To maintain high developer velocity, the codebase includes scripts to manage the dual-process (Go + Vite) architecture. These tools handle port conflict resolution, LAN access configuration, and clean process termination.

| Script | Platform | Purpose |
| :--- | :--- | :--- |
| `bootstrap.sh` | Linux/macOS | Starts backend (Go) and frontend (Vite) concurrently [.scripts/bootstrap.sh:247-253](). |
| `restart-dev.ps1` | Windows | Safely stops existing Denova/Vite processes and restarts the environment [.scripts/restart-dev.ps1:116-141](). |
| `install.sh` | POSIX | One-command installation script for end-users [.scripts/install.sh:1-6]() |

### Build Pipeline Logic

The following diagram illustrates how the build scripts bridge the gap between source code and the final distribution artifacts.

**Build Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC_GO["cmd/denova/*.go"]
        SRC_TS["web/src/**/*"]
        SKILLS["skills/"]
    end

    subgraph "Build Entity Space (Code)"
        B_SH["build-github-release.sh"]
        B_INFO["internal/buildinfo"]
        VITE["pnpm build (Vite)"]
    end

    subgraph "Artifact Space"
        BIN_DENOVA["denova binary"]
        BIN_UPDATER["denova-updater binary"]
        DIST_WEB["web/dist/"]
        ARCHIVE["denova-{version}-{platform}.tar.gz"]
    end

    SRC_GO -->|go build -ldflags| BIN_DENOVA
    SRC_GO -->|go build| BIN_UPDATER
    B_INFO -->|Injected Version| BIN_DENOVA
    SRC_TS --> VITE --> DIST_WEB
    
    B_SH --> BIN_DENOVA
    B_SH --> BIN_UPDATER
    B_SH --> DIST_WEB
    B_SH --> SKILLS
    
    BIN_DENOVA --> ARCHIVE
    BIN_UPDATER --> ARCHIVE
    DIST_WEB --> ARCHIVE
    SKILLS --> ARCHIVE

    Sources: [scripts/build-github-release.sh:179-228](), [internal/buildinfo/buildinfo.go:1-7]()
```

### System Process Management

During development and installation, the system must manage process lifecycles to avoid port collisions and stale instances. The `reserveBackendListener` function in the backend ensures that the HTTP port is claimed atomically before the server starts [cmd/denova/main.go:240-244]().

**Process & Port Management**
```mermaid
sequenceDiagram
    participant Script as scripts/bootstrap.sh
    participant Main as cmd/denova/main.go
    participant Net as internal/api/server.go
    participant Vite as Vite Dev Server

    Script->>Main: go run (with --dev)
    Main->>Main: reserveBackendListener()
    Note over Main: Claims port (default 8080)
    Main->>Vite: startViteDev(frontendPort, backendPort)
    Main->>Net: NewServerWithListener()
    Vite->>Main: Proxy requests to backendPort
    Net->>Net: srv.Run()
    Note over Net: Hertz starts on reserved listener
```
Sources: [cmd/denova/main.go:59-64](), [cmd/denova/main.go:122-126](), [internal/api/server.go:32-34]()

---
**Sources:**
- [scripts/build-github-release.sh:1-239]()
- [.github/workflows/ci.yml:1-118]()
- [.github/workflows/release.yml:1-61]()
- [cmd/denova/main.go:26-140]()
- [scripts/bootstrap.sh:1-253]()
- [scripts/install.sh:1-222]()
- [scripts/restart-dev.ps1:13-141]()

---

# Page: CI/CD & Release Process

# CI/CD & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- cmd/denova/main.go
- cmd/denova/main_test.go
- internal/api/handler_lore_classification_test.go
- internal/api/server.go
- internal/app/image/interactive_test.go
- npm/.gitignore
- scripts/bootstrap.sh
- scripts/build-github-release.sh
- scripts/build-npm-package.mjs
- scripts/install.sh
- scripts/install_test.sh
- scripts/restart-backend.sh
- scripts/restart-dev.ps1

</details>



The Denova infrastructure manages automated testing, cross-platform binary distribution, and multi-channel package releases. The pipeline is anchored by GitHub Actions and specialized shell scripts that handle complex build requirements, such as embedding frontend assets into Go binaries and generating platform-specific installers.

## Continuous Integration Pipeline

The `ci.yml` workflow provides the primary quality gate for all code changes. It executes in parallel across Ubuntu and Windows environments to ensure cross-platform compatibility, specifically targeting filesystem durability which is critical for the Git-backed snapshot system.

### Workflow Execution Flow

```mermaid
graph TD
    subgraph "CI Pipeline (.github/workflows/ci.yml)"
        Trigger["git push / PR"] --> Setup["Setup Go 1.23+ & Node 22"]
        Setup --> Frontend["Frontend: pnpm install & test"]
        Setup --> Backend["Backend: go test & go vet"]
        
        subgraph "Go Module Validation"
            Backend --> Tidy["go mod tidy -diff"]
            Backend --> Vuln["govulncheck"]
        end
        
        subgraph "Cross-Platform Durability"
            Setup --> WinTest["Windows FS Durability Test"]
            WinTest --> LocalFS["internal/localfs"]
            WinTest --> Change["internal/workspace/change"]
        end
        
        Frontend --> BuildFE["pnpm build (Vite)"]
        BuildFE --> Dist["scripts/build.sh"]
        Tidy --> Dist
    end
```

### Key Validation Steps
*   **Go Module Tidy**: Ensures that `go.mod` and `go.sum` are synchronized for both the root module and the `agent` submodule [[.github/workflows/ci.yml:56-63]]().
*   **Security Scanning**: Uses `govulncheck` to identify reachable vulnerabilities in the Go dependency graph [[.github/workflows/ci.yml:83-93]]().
*   **Windows Durability**: Specifically tests `internal/localfs` and `internal/workspace/change` on `windows-latest` runners to prevent regressions in atomic file writing and workspace persistence [[.github/workflows/ci.yml:103-119]]().

**Sources:** [[.github/workflows/ci.yml:1-119]]()

---

## Release Process & Binary Distribution

The release process is triggered by Git tags (e.g., `v*`) or manual dispatch. It utilizes `scripts/build-github-release.sh` to orchestrate a multi-stage build that produces optimized binaries for five major platform targets.

### Build Target Matrix
The system builds for the following architectures:
*   `darwin-arm64` / `darwin-x64` (Apple Silicon and Intel Macs)
*   `linux-arm64` / `linux-x64`
*   `windows-x64` [[scripts/build-github-release.sh:17-23]]()

### Release Artifact Generation

```mermaid
sequenceDiagram
    participant GH as GitHub Action (release.yml)
    participant Script as build-github-release.sh
    participant Vite as Vite (Frontend)
    participant Go as Go Compiler
    participant Assets as scripts/ripgrep-assets

    GH->>Script: Execute with VERSION tag
    Script->>Script: validate_release_metadata()
    Note right of Script: Checks CHANGELOG.md & package.json versions
    Script->>Vite: pnpm build
    loop For each Target (OS/Arch)
        Script->>Go: go build -ldflags "-X buildinfo.Version"
        Script->>Assets: Extract ripgrep binary for target
        Script->>Script: Bundle web/dist, skills/, and config.toml
        Script->>Script: Compress (tar.gz or zip)
    end
    Script->>Script: Generate checksums.txt
    Script->>GH: Upload to GitHub Release
```

### Critical Functions
*   `validate_release_metadata`: Ensures that the version in `web/package.json` and `npm/package.json` matches the Git tag, and verifies that `CHANGELOG.md` contains the corresponding entry [[scripts/build-github-release.sh:68-89]]().
*   `write_release_notes`: Automatically extracts the latest version's notes from `CHANGELOG.md` to populate the GitHub Release description [[scripts/build-github-release.sh:104-156]]().
*   `ripgrep-assets`: A Go helper that ensures the correct architecture-specific `ripgrep` binary is included in the package, enabling fast filesystem searches within the agent tools [[scripts/build-github-release.sh:193-195]]().

**Sources:** [[scripts/build-github-release.sh:1-240]](), [[.github/workflows/release.yml:1-62]]()

---

## Installer & Update Infrastructure

Denova provides a unified shell-based installer (`scripts/install.sh`) for Unix-like systems and a specialized `denova-updater` binary for in-app updates.

### Unified Installer (`install.sh`)
The installer handles:
1.  **Platform Detection**: Identifies OS and Architecture to fetch the correct archive [[scripts/install.sh:94-108]]().
2.  **Checksum Verification**: Validates the downloaded archive against `checksums.txt` using `sha256sum` [[scripts/install.sh:129-140]]().
3.  **Managed Installation**: Places binaries in `~/.local/lib/denova` and creates a launcher script in `~/.local/bin` [[scripts/install.sh:179-188]]().
4.  **Configuration Preservation**: Ensures that existing `config.toml` files are not overwritten during upgrades [[scripts/install_test.sh:95-100]]().

### Development & Bootstrap Tools
*   `scripts/bootstrap.sh`: The primary entry point for developers. It handles starting the backend (Go) and frontend (Vite) simultaneously, managing port resolution and LAN access flags [[scripts/bootstrap.sh:106-127]]().
*   `scripts/restart-dev.ps1`: A Windows-specific utility that manages process trees to cleanly stop and restart the Go backend and Vite server, avoiding orphaned processes [[scripts/restart-dev.ps1:116-141]]().

**Sources:** [[scripts/install.sh:1-222]](), [[scripts/bootstrap.sh:1-253]](), [[scripts/restart-dev.ps1:1-211]]()

---

## Versioning & Build Information

Version strings are injected into the binary at compile time using `-ldflags`. This allows the application to report its version via the CLI or UI without relying on external files.

| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `denova/internal/buildinfo.Version` | Global variable holding the semver string | [[scripts/build-github-release.sh:189]]() |
| `hasVersionArg` | Function in `main.go` that intercepts `--version` | [[cmd/denova/main.go:157-164]]() |
| `binary_version` | Local variable in build script stripped of 'v' prefix | [[scripts/build-github-release.sh:187]]() |

**Sources:** [[cmd/denova/main.go:33-36]](), [[scripts/build-github-release.sh:180-192]]()

---

# Page: In-App Update System

# In-App Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- config.toml
- config/config.go
- config/settings.go
- config/settings_test.go
- internal/app/image/interactive_test.go
- npm/.gitignore
- scripts/build-github-release.sh
- scripts/build-npm-package.mjs
- scripts/install.sh
- scripts/install_test.sh
- web/src/features/settings/SettingsView.tsx
- web/src/features/settings/types.ts
- web/src/i18n/locales/en-US/settings.ts
- web/src/i18n/locales/zh-CN/settings.ts

</details>



The In-App Update System provides an end-to-end workflow for detecting, downloading, verifying, and applying software updates for the Denova desktop application. It ensures that users can transition to newer versions with minimal friction while maintaining security through checksum verification and staged restarts.

## System Overview

The update system is divided into a Go-based backend service (responsible for file operations and process management) and a React-based frontend UI within the `SettingsView`.

### Key Components

| Component | Responsibility |
|:---|:---|
| **Updater Service** | A dedicated binary (`denova-updater`) that handles the file replacement during the restart phase to avoid "file in use" errors on Windows/Linux. |
| **Update Manifest** | The `checksums.txt` file hosted on GitHub Releases, used to verify the integrity of downloaded archives [scripts/build-github-release.sh:230-234](). |
| **UpdatePanel** | The UI section in `SettingsView` that displays current version, checks for updates, and shows progress [web/src/features/settings/SettingsView.tsx:474-555](). |
| **Version Checker** | Logic to compare the local `APP_VERSION` against the latest GitHub release tag [web/src/features/settings/SettingsView.tsx:27-28](). |

## Data Flow: Update Lifecycle

The following diagram illustrates the flow from version checking to the final staged restart.

### Update Execution Pipeline
```mermaid
sequenceDiagram
    participant UI as UpdatePanel (SettingsView)
    participant API as API Client (web/src/features/settings/api.ts)
    participant BE as Backend (Go)
    participant GH as GitHub Releases
    participant UPD as denova-updater (Binary)

    UI->>API: checkForUpdate()
    API->>GH: GET /releases/latest
    GH-->>API: Release Metadata (Tag, Assets)
    API-->>UI: UpdateCheckResult

    Note over UI: User clicks "Install Update"

    UI->>API: installUpdateStream()
    API->>BE: POST /api/settings/update/install
    BE->>GH: Download archive & checksums.txt
    BE->>BE: Verify SHA-256
    BE->>BE: Extract to temporary stage
    BE-->>UI: SSE Stream (Progress/Phase)

    Note over UI: User clicks "Restart and Install"

    UI->>API: applyUpdate()
    API->>BE: POST /api/settings/update/apply
    BE->>UPD: Spawn updater process
    BE->>BE: Exit Denova process
    UPD->>UPD: Replace old files with staged files
    UPD->>BE: Restart Denova
    BE-->>UI: Page Auto-Refresh
```
**Sources:** [web/src/features/settings/SettingsView.tsx:76-83](), [web/src/features/settings/api.ts:10-10](), [scripts/build-github-release.sh:190-191]()

## Technical Implementation

### Version Checking & Caching
The frontend utilizes a local cache to prevent redundant API calls to GitHub. The `shouldRunAutoUpdateCheck` utility determines if a check is necessary based on the `update_check_enabled` setting [web/src/features/settings/SettingsView.tsx:28]().

*   **Current Version:** Stored in `web/src/app-version.ts` [web/src/features/settings/SettingsView.tsx:27]().
*   **Comparison:** The system parses the version tag (e.g., `v0.1.5`) and compares it against the local constant.

### Update Installation Phases
During the `installUpdateStream` process, the backend reports its status via a series of phases defined in the i18n system:
1.  `checking`: Validating Release information [web/src/i18n/locales/en-US/settings.ts:51]().
2.  `downloading`: Fetching the platform-specific archive (`.tar.gz` or `.zip`) [web/src/i18n/locales/en-US/settings.ts:52]().
3.  `verifying`: Checking the archive against `checksums.txt` [web/src/i18n/locales/en-US/settings.ts:59]().
4.  `extracting`: Unpacking files to a temporary staging directory [web/src/i18n/locales/en-US/settings.ts:53]().
5.  `staged`: Ready for restart [web/src/i18n/locales/en-US/settings.ts:57]().

### The Updater Binary (`denova-updater`)
Because the main `denova` executable cannot overwrite itself while running, the build pipeline generates a secondary `denova-updater` binary [scripts/build-github-release.sh:190-191](). 

*   **Platform Support:** Built for `darwin-arm64`, `darwin-x64`, `linux-arm64`, `linux-x64`, and `windows-x64` [scripts/build-github-release.sh:17-23]().
*   **Execution:** When `applyUpdate` is called, the backend spawns the updater. The updater waits for the main process to exit, copies the staged files to the installation directory, and re-launches the application.

## UI Integration

The `UpdatePanel` within `SettingsView.tsx` provides the user interface for this system.

### Component Logic Association
```mermaid
classDiagram
    class SettingsView {
        +updateStatus: UpdateCheckResult
        +installingUpdate: boolean
        +updateInstallProgress: UpdateInstallProgress
        +checkForUpdate()
        +handleInstallUpdate()
        +handleApplyUpdate()
    }
    class UpdatePanel {
        <<UI Section>>
        +RenderVersionInfo()
        +RenderProgressBar()
        +RenderActionButton()
    }
    class UpdateAPI {
        +checkForUpdate()
        +installUpdateStream()
        +applyUpdate()
    }
    SettingsView ..> UpdateAPI : calls
    SettingsView --> UpdatePanel : renders
```
**Sources:** [web/src/features/settings/SettingsView.tsx:66-83](), [web/src/features/settings/api.ts:10-10]()

### Configuration Settings
Update behavior is governed by the `Settings` interface:
*   `update_check_enabled`: A boolean flag (defaulting to `true`) that controls whether the app automatically checks for updates on startup [config/settings.go:81](), [config/settings_test.go:109-111]().

## Build & Distribution
The update system relies on the `build-github-release.sh` script to prepare the necessary assets.

1.  **Checksum Generation:** The script calculates SHA-256 hashes for all platform archives and writes them to `checksums.txt` [scripts/build-github-release.sh:230-234]().
2.  **Metadata Validation:** Ensures that the `package.json` version matches the Git tag before allowing a release build [scripts/build-github-release.sh:68-89]().
3.  **Asset Packaging:** Includes the `denova` binary, `denova-updater`, `web/dist`, and `skills/` in the final archive [scripts/build-github-release.sh:180-208]().

**Sources:**
- `web/src/features/settings/SettingsView.tsx:76-102`
- `web/src/features/settings/types.ts:6-81`
- `config/settings.go:81-82`
- `scripts/build-github-release.sh:17-23, 180-208, 230-234`
- `web/src/i18n/locales/en-US/settings.ts:34-67`

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- internal/api/handlers/handler_skills.go
- web/src/components/resource-directory/ResourceDirectory.tsx
- web/src/components/resource-directory/resource-directory.test.tsx
- web/src/components/resource-directory/types.ts
- web/src/features/agents/AgentsView.tsx
- web/src/features/interactive/components/setting-panel/ImagePresetEditor.tsx
- web/src/features/interactive/components/setting-panel/PresetSettingsPanel.tsx
- web/src/features/interactive/components/setting-panel/preset-directory-sections.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US.ts
- web/src/i18n/locales/en-US/common.ts
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN.ts
- web/src/i18n/locales/zh-CN/common.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



Denova implements a comprehensive dual-language system supporting **Simplified Chinese (zh-CN)** and **English (en-US)**. The architecture ensures that while the user interface remains accessible to bilingual users, the underlying communication with Large Language Models (LLMs) remains consistent and performant by adhering to an English-only policy for model-visible content.

## System Overview

The i18n system is built upon `react-i18next` and follows a modular structure where locale strings are categorized by feature area. This allows for scalable management of UI text, error messages, and tooltips across the IDE and Interactive modes.

### Key Principles
- **Bilingual UI**: All user-facing elements (buttons, labels, dialogs, errors) must provide both Chinese and English translations [AGENTS.md:20-20]().
- **English-Only Model Space**: All prompts, tool descriptions, and schemas injected into the LLM context must be English-only to optimize token usage and maintain consistency [AGENTS.md:21-21]().
- **Product Neutrality**: Built-in content visible to models must not reference specific brands or competitor products [AGENTS.md:22-22]().

### i18n Data Flow
The following diagram illustrates how locale keys are resolved from the feature modules to the UI components.

**Natural Language to Code Entity Space: UI Localization**
```mermaid
graph TD
    subgraph "Natural Language Space (User View)"
        UI_CN["界面 (中文)"]
        UI_EN["Interface (English)"]
    end

    subgraph "Code Entity Space (Frontend)"
        useTrans["useTranslation() Hook"]
        T_Func["t('key') Function"]
        
        subgraph "Locale Aggregators"
            ZH_Index["zh-CN.ts"]
            EN_Index["en-US.ts"]
        end
        
        subgraph "Feature Modules"
            Common["common.ts"]
            Skills["skills.ts"]
            Agents["agents.ts"]
        end
    end

    useTrans --> T_Func
    T_Func --> ZH_Index
    T_Func --> EN_Index
    
    ZH_Index --> Common
    ZH_Index --> Skills
    EN_Index --> Common
    EN_Index --> Skills
    
    Common -.-> UI_CN
    Common -.-> UI_EN
```
**Sources:** [web/src/i18n/locales/zh-CN.ts:1-47](), [web/src/i18n/locales/en-US.ts:1-47](), [web/src/features/agents/AgentsView.tsx:31-31]()

## Language Policy & Validation

To maintain code quality and ensure no user-facing strings are missed during development, Denova employs strict validation rules and a specific policy regarding LLM interactions.

### Model-Visible Content Policy
As defined in the project conventions, all content that the LLM "sees" must be in English. This includes:
- System prompts and context fragments [AGENTS.md:21-21]().
- Tool definitions and parameter descriptions [AGENTS.md:21-21]().
- Feedback from tool executions [AGENTS.md:21-21]().

This policy ensures that the model's reasoning remains stable across different UI language settings and prevents "bilingual pollution" in the context window, which can degrade performance [AGENTS.md:23-23]().

### Validation Tooling
The project includes automated checks to ensure parity between `zh-CN` and `en-US` locale files.
- **`pnpm check:i18n`**: A validation script that identifies missing keys in either language or orphaned keys that are no longer used in the codebase.
- **Frontend Errors**: Error messages are managed via `message` or `error` enums to ensure they are correctly localized before being displayed to the user [AGENTS.md:45-45]().

For details on running these checks and the specific rules for model prompts, see [i18n Validation & Language Policy](#9.2).

## Locale Organization

Locales are not stored in a single monolithic file. Instead, they are broken down into feature-specific modules (e.g., `chat.ts`, `editor.ts`, `skills.ts`) and aggregated in main entry points.

### File Structure
| Path | Description |
|:---|:---|
| `web/src/i18n/locales/zh-CN.ts` | Aggregator for all Chinese translations [web/src/i18n/locales/zh-CN.ts:48-96](). |
| `web/src/i18n/locales/en-US.ts` | Aggregator for all English translations [web/src/i18n/locales/en-US.ts:48-96](). |
| `web/src/i18n/locales/[lang]/common.ts` | Shared strings like "Save", "Cancel", "Loading" [web/src/i18n/locales/en-US/common.ts:1-59](). |
| `web/src/i18n/locales/[lang]/[feature].ts` | Feature-specific strings (e.g., `skills.ts` for the Skills system) [web/src/i18n/locales/en-US/skills.ts:1-107](). |

### Key Structure Example
Keys follow a dot-notation based on their feature module:
- `common.save`: Used for generic save buttons [web/src/i18n/locales/en-US/common.ts:21-21]().
- `skills.create.title`: Used in the Skill creation dialog [web/src/i18n/locales/en-US/skills.ts:13-13]().

**Natural Language to Code Entity Space: Resource Directory Localization**
```mermaid
graph LR
    subgraph "UI Component"
        RD["ResourceDirectory.tsx"]
    end

    subgraph "i18n Keys"
        K_Empty["'common.searchNoResults'"]
        K_Expand["'common.expandAll'"]
    end

    subgraph "Locale Files"
        ZH_C["zh-CN/common.ts"]
        EN_C["en-US/common.ts"]
    end

    RD -- "t('common.searchNoResults')" --> K_Empty
    K_Empty -- "无匹配结果" --> ZH_C
    K_Empty -- "No matching results" --> EN_C
```
**Sources:** [web/src/components/resource-directory/ResourceDirectory.tsx:158-158](), [web/src/i18n/locales/zh-CN/common.ts:39-39](), [web/src/i18n/locales/en-US/common.ts:39-39]()

For details on how to add new keys or organize feature modules, see [Locale Files & Key Organization](#9.1).

## Child Pages
- [Locale Files & Key Organization](#9.1)
- [i18n Validation & Language Policy](#9.2)

**Sources:**
- [AGENTS.md:20-23]() (Language Policy)
- [AGENTS.md:45-45]() (Frontend error localization)
- [web/src/i18n/locales/zh-CN.ts:1-98]() (Chinese Aggregator)
- [web/src/i18n/locales/en-US.ts:1-98]() (English Aggregator)
- [web/src/i18n/locales/en-US/common.ts:1-61]() (Common Strings)
- [web/src/i18n/locales/en-US/skills.ts:1-109]() (Feature Strings)
- [web/src/components/resource-directory/ResourceDirectory.tsx:79-84]() (i18next usage)

---

# Page: Locale Files & Key Organization

# Locale Files & Key Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/agent_registry.go
- config/agent_registry_test.go
- config/agent_tools.go
- config/agent_tools_test.go
- web/src/components/resource-directory/ResourceDirectory.tsx
- web/src/components/resource-directory/resource-directory.test.tsx
- web/src/components/resource-directory/types.ts
- web/src/features/agents/agent-registry.ts
- web/src/features/interactive/components/setting-panel/ImagePresetEditor.tsx
- web/src/features/interactive/components/setting-panel/PresetSettingsPanel.tsx
- web/src/features/interactive/components/setting-panel/preset-directory-sections.tsx
- web/src/i18n/locales/en-US.ts
- web/src/i18n/locales/en-US/agents.ts
- web/src/i18n/locales/en-US/common.ts
- web/src/i18n/locales/zh-CN.ts
- web/src/i18n/locales/zh-CN/agents.ts
- web/src/i18n/locales/zh-CN/common.ts

</details>



This page details the internationalization (i18n) architecture of Denova, covering the structure of locale files, feature-based module organization, and the relationship between backend capabilities and frontend display keys.

## Architecture Overview

Denova uses a modular i18n system where UI strings are categorized by feature and aggregated into language-specific bundles. The system supports English (`en-US`) and Simplified Chinese (`zh-CN`).

### Data Flow & Aggregation
Locale strings are defined in small, feature-specific TypeScript files within `web/src/i18n/locales/[lang]/`. These modules are then imported and spread into a central aggregator file for each language.

```mermaid
graph TD
    subgraph "Feature Modules (en-US)"
        A1["common.ts"]
        A2["agents.ts"]
        A3["chat.ts"]
        A4["...others"]
    end

    subgraph "Feature Modules (zh-CN)"
        B1["common.ts"]
        B2["agents.ts"]
        B3["chat.ts"]
        B4["...others"]
    end

    A1 & A2 & A3 & A4 --> C["en-US.ts (Aggregator)"]
    B1 & B2 & B3 & B4 --> D["zh-CN.ts (Aggregator)"]

    C --> E["i18next / useTranslation()"]
    D --> E
```

**Sources:** [web/src/i18n/locales/en-US.ts:1-98](), [web/src/i18n/locales/zh-CN.ts:1-98]()

## Locale File Structure

### Aggregators
The aggregator files (`en-US.ts` and `zh-CN.ts`) serve as the single entry point for the frontend translation engine. They export a default object containing all keys, marked `as const` for type safety.

- **English Entry:** `web/src/i18n/locales/en-US.ts` [web/src/i18n/locales/en-US.ts:48-98]()
- **Chinese Entry:** `web/src/i18n/locales/zh-CN.ts` [web/src/i18n/locales/zh-CN.ts:48-98]()

### Feature Modules
Each feature module contains a flat object where keys follow a dot-notation naming convention (e.g., `feature.category.action`).

| Module | Purpose | Example Key |
| :--- | :--- | :--- |
| `common` | Shared UI elements (Save, Cancel, Loading) | `common.save` |
| `agents` | Agent configuration, tools, and prompts | `agents.field.systemPrompt` |
| `storyStage` | Interactive mode narrative UI | `storyStage.nextTurn` |
| `trajectory` | Developer tools for tracing LLM calls | `trajectory.timeline.latency` |

**Sources:** [web/src/i18n/locales/en-US/common.ts:1-59](), [web/src/i18n/locales/en-US/agents.ts:1-125]()

## Mapping Backend to UI
A critical part of the locale system is mapping backend constants (defined in Go) to UI display strings. This is primarily seen in the Agent and Tooling subsystems.

### Agent Tool Capabilities
Backend tool capabilities defined in `config/agent_tools.go` map to i18n keys via the `AgentToolDescriptorSummary` received from the API.

```mermaid
sequenceDiagram
    participant BE as Backend (Go)
    participant API as API Response
    participant FE as Frontend (TS)
    participant i18n as Locale Files

    Note over BE: const AgentToolFilesystemRead = "filesystem_read"
    BE->>API: { capability: "filesystem_read", title_key: "agents.tool.filesystemRead.title" }
    API->>FE: toolDefinitionsFromManifest(manifest)
    FE->>i18n: lookup "agents.tool.filesystemRead.title"
    i18n-->>FE: "Read and Search Local Files"
```

**Sources:** [config/agent_tools.go:7-26](), [web/src/features/agents/agent-registry.ts:146-159](), [web/src/i18n/locales/en-US/agents.ts:29-30]()

## Implementation Details

### Key Organization in `agents.ts`
The `agents.ts` module is one of the most complex, organizing keys by hierarchy:
1.  **Groups:** `agents.group.writing`, `agents.group.interactive` [web/src/i18n/locales/en-US/agents.ts:6-10]()
2.  **Field Labels:** `agents.field.modelProfile`, `agents.field.thinkingLevel` [web/src/i18n/locales/en-US/agents.ts:79-82]()
3.  **Tool Metadata:** Each tool has a `.title` and `.subtitle` key [web/src/i18n/locales/en-US/agents.ts:29-65]()
4.  **Prompts:** Metadata for system prompt sources [web/src/i18n/locales/en-US/agents.ts:107-113]()

### Usage in Components
Components use the `useTranslation` hook from `react-i18next` to access these keys.

```tsx
// Example from PresetSettingsPanel.tsx
const { t } = useTranslation();
// Accessing a common key
toast.error(t('common.autosave.error'));
```
**Sources:** [web/src/features/interactive/components/setting-panel/PresetSettingsPanel.tsx:66-141]()

## Adding New Keys

To add a new localized string:

1.  **Identify the Module:** Determine if the key belongs in an existing module (e.g., `chat.ts`) or requires a new one.
2.  **Add to `en-US`:** Add the key-value pair to the corresponding file in `web/src/i18n/locales/en-US/`.
3.  **Add to `zh-CN`:** Add the translated key-value pair to the corresponding file in `web/src/i18n/locales/zh-CN/`.
4.  **Register Module:** If a new module was created, import and spread it in both `en-US.ts` and `zh-CN.ts` aggregators.
5.  **Validation:** Run `pnpm check:i18n` (see section 9.2) to ensure both languages are synchronized and no keys are missing.

**Sources:** [web/src/i18n/locales/en-US.ts:1-46](), [web/src/i18n/locales/zh-CN.ts:1-46]()

---

# Page: i18n Validation & Language Policy

# i18n Validation & Language Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AGENTS.md
- docs/tests/large-change-regression-checklist.md
- internal/api/handlers/handler_skills.go
- web/src/features/agents/AgentsView.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US.ts
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



Denova implements a strict dual-language policy for user-facing interfaces while maintaining a strictly English-only environment for Large Language Model (LLM) interactions. This separation ensures a localized user experience without compromising the reasoning capabilities or context efficiency of the underlying models.

## Language Policy

The project enforces specific language rules based on the consumer of the content:

### 1. User-Facing Content (Bilingual)
All UI elements, including buttons, labels, error messages, and tooltips, must support both **English (en-US)** and **Simplified Chinese (zh-CN)** [AGENTS.md:20-20](). Developers are prohibited from updating only one language; any UI change must include both translations [AGENTS.md:62-62]().

### 2. Model-Visible Content (English Only)
To optimize for model performance and context window efficiency, all content visible to the LLM must be in English only [AGENTS.md:21-21](). This includes:
*   System prompts and context fragments.
*   Tool descriptions and JSON schema definitions.
*   Feedback from tool executions.
*   Skill definitions and documentation.

This policy prevents redundant tokens from bilingual repetitions and ensures compatibility with models primarily trained on English technical documentation [AGENTS.md:21-21](). Additionally, model-visible content must remain product-neutral, avoiding mentions of specific brands or CLI names [AGENTS.md:22-22]().

### 3. Developer Logs and Code (English Only)
All internal technical artifacts, including comments, log messages, error objects (before translation), and terminal output, must be in English [AGENTS.md:45-45](). Pull Request titles and Commit messages must also be English-only [AGENTS.md:38-38]().

## Technical Implementation: i18next Integration

Denova uses `react-i18next` for frontend localization. Locale files are organized by feature to prevent monolithic translation files [web/src/i18n/locales/zh-CN.ts:1-46]().

### Data Flow: Localization Pipeline

The following diagram illustrates how the system selects and serves localized strings to the UI while keeping the Agent logic isolated in English.

**Language Space to Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        ZH["zh-CN (Simplified Chinese)"]
        EN["en-US (English)"]
    end

    subgraph "Code Entity Space (Frontend)"
        Hook["useTranslation() Hook"]
        TFunc["t(key) Function"]
        AggregatorZH["web/src/i18n/locales/zh-CN.ts"]
        AggregatorEN["web/src/i18n/locales/en-US.ts"]
        FeatureFile["e.g., web/src/i18n/locales/en-US/skills.ts"]
    end

    subgraph "Model Space (English Only)"
        Prompt["System Prompt / Context"]
        Schema["Tool Schema / Definitions"]
    end

    ZH --> AggregatorZH
    EN --> AggregatorEN
    AggregatorZH --> FeatureFile
    AggregatorEN --> FeatureFile
    FeatureFile --> TFunc
    TFunc --> Hook
    
    Hook -.-> |"Render UI"| UI_Comp["React Components"]
    
    AgentLogic["Agent Runtime"] --> |"English Only"| Prompt
    AgentLogic --> |"English Only"| Schema
    
    Sources["Sources: web/src/i18n/locales/en-US.ts, web/src/i18n/locales/en-US/skills.ts, AGENTS.md"]
```

### Key Localization Entities
*   **`useTranslation`**: React hook used in components to access the `t` function [web/src/features/agents/AgentsView.tsx:31-31]().
*   **`t(key, options)`**: Function used to look up strings. It supports interpolation (e.g., `{{count}}`) [web/src/i18n/locales/en-US/skills.ts:65-65]().
*   **Locale Aggregators**: Files like `zh-CN.ts` and `en-US.ts` that combine feature-specific modules into a single object [web/src/i18n/locales/zh-CN.ts:48-96]().

## i18n Validation Tooling

To ensure compliance with the language policy, Denova includes automated validation in the CI/CD pipeline.

### `pnpm check:i18n`
The command `pnpm --dir web check:i18n` is a mandatory gate for all large-scale changes [docs/tests/large-change-regression-checklist.md:97-97](). This tool performs the following checks:
1.  **Key Alignment**: Ensures that every key present in `en-US.ts` has a corresponding entry in `zh-CN.ts` and vice versa [docs/tests/large-change-regression-checklist.md:114-114]().
2.  **Missing Keys**: Detects usages of the `t()` function in the source code that refer to non-existent keys in the locale files.
3.  **Unused Keys**: Identifies keys defined in locale files that are no longer referenced in the codebase.

### Validation Workflow
The validation is integrated into the developer's local workflow and the GitHub Actions CI [docs/tests/large-change-regression-checklist.md:81-100]().

**Validation Sequence**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as pnpm check:i18n
    participant CI as GitHub Actions (ci.yml)

    Dev->>Dev: Add UI Component with t('new.key')
    Dev->>Dev: Add 'new.key' to en-US/feature.ts
    Dev->>Script: Run validation locally
    Script-->>Dev: Error: 'new.key' missing in zh-CN/feature.ts
    Dev->>Dev: Add 'new.key' to zh-CN/feature.ts
    Dev->>Script: Run validation locally
    Script-->>Dev: Success
    Dev->>CI: Push PR
    CI->>Script: Automated Check
    CI-->>Dev: PR Pass/Fail
    
    Sources["Sources: docs/tests/large-change-regression-checklist.md, AGENTS.md"]
```

## Best Practices for Developers

*   **Avoid Inline Strings**: Never hardcode user-visible strings in React components. Always use the `t()` function [AGENTS.md:62-62]().
*   **Agent Prompts**: When writing system prompts in the backend or skills, do not include Chinese translations. Use clear, descriptive English [AGENTS.md:21-21]().
*   **Error Handling**: Frontend errors should use enums or keys that can be translated via the `messages` or `inlineError` locale modules [AGENTS.md:45-45](), [web/src/i18n/locales/zh-CN.ts:7-38]().
*   **Testing**: When verifying a change, developers must check the UI in both Light/Dark modes and Chinese/English languages to ensure layout stability [docs/tests/large-change-regression-checklist.md:151-158]().

| Content Type | Language | Implementation |
| :--- | :--- | :--- |
| **UI Labels** | Dual (ZH/EN) | `web/src/i18n/locales/*` |
| **System Prompts** | English Only | Backend Go strings / `internal/agent/prompts` |
| **Tool Schemas** | English Only | Go struct tags / JSON definitions |
| **Developer Logs** | English Only | `log.Info()`, `fmt.Errorf()` |
| **Comments** | English Only | Source code files |

Sources: [AGENTS.md:20-22](), [AGENTS.md:45-45](), [AGENTS.md:62-62](), [docs/tests/large-change-regression-checklist.md:97-114](), [web/src/i18n/locales/en-US/skills.ts:1-109]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AGENTS.md
- CHANGELOG.md
- README.en.md
- README.md
- config.toml
- config/config.go
- config/settings.go
- config/settings_test.go
- docs/tests/large-change-regression-checklist.md
- internal/api/handlers/handler_interactive.go
- internal/api/handlers/handler_skills.go
- internal/api/routes.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/app/version_summary.go
- internal/book/versions/auto.go
- internal/book/versions/create.go
- internal/book/versions/diff.go
- internal/book/versions/files.go
- internal/book/versions/git_store.go
- internal/book/versions/history.go
- internal/book/versions/service_test.go
- internal/book/versions/status.go
- internal/book/versions/types.go
- internal/i18n/i18n.go
- internal/interactive/director_modules.go
- internal/interactive/director_modules_test.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- internal/interactive/story_types.go
- npm/package.json
- web/package.json
- web/src/components/Chat/AgentMessageList.test.tsx
- web/src/components/Chat/AgentMessageList.tsx
- web/src/components/Chat/AgentPanel.test.tsx
- web/src/components/Chat/AgentPanel.tsx
- web/src/components/Chat/InputArea.test.tsx
- web/src/components/Chat/InputArea.tsx
- web/src/components/Chat/MessageItem.test.tsx
- web/src/components/Chat/MessageItem.tsx
- web/src/components/Chat/MessageList.tsx
- web/src/components/Chat/composer-token-input.tsx
- web/src/components/Chat/message-tool.tsx
- web/src/features/agents/AgentsView.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/components/SettingPanel.test.tsx
- web/src/features/interactive/components/SettingPanel.tsx
- web/src/features/interactive/components/StoryStage.test.tsx
- web/src/features/interactive/components/StoryStage.tsx
- web/src/features/interactive/components/preset-config/PresetConfigSectionEditor.tsx
- web/src/features/interactive/components/preset-config/visual-editors.tsx
- web/src/features/interactive/components/story-director/ModuleConsole.tsx
- web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx
- web/src/features/interactive/components/story-director/constants.ts
- web/src/features/interactive/components/story-director/utils.ts
- web/src/features/interactive/types.ts
- web/src/features/settings/SettingsView.tsx
- web/src/features/settings/types.ts
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/features/trajectory/TrajectoryContentInspector.tsx
- web/src/features/trajectory/TrajectoryContentLedger.tsx
- web/src/features/trajectory/TrajectoryConversationRows.tsx
- web/src/features/trajectory/TrajectoryInspector.tsx
- web/src/features/trajectory/TrajectoryLedger.tsx
- web/src/features/trajectory/TrajectoryPage.test.tsx
- web/src/features/trajectory/TrajectoryPage.tsx
- web/src/features/trajectory/TrajectoryTimeline.tsx
- web/src/features/trajectory/TrajectoryTraceWorkspace.tsx
- web/src/features/trajectory/trajectory-content-types.ts
- web/src/features/trajectory/trajectory-content.ts
- web/src/i18n/locales/en-US/chat.ts
- web/src/i18n/locales/en-US/settingPanel.ts
- web/src/i18n/locales/en-US/settings.ts
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/en-US/storyStage.ts
- web/src/i18n/locales/en-US/trajectory.ts
- web/src/i18n/locales/zh-CN/chat.ts
- web/src/i18n/locales/zh-CN/settingPanel.ts
- web/src/i18n/locales/zh-CN/settings.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/i18n/locales/zh-CN/storyStage.ts
- web/src/i18n/locales/zh-CN/trajectory.ts
- web/src/index.css
- web/src/lib/api-client/skills.ts

</details>



This page provides definitions and technical context for the core concepts, jargon, and domain-specific terms used throughout the Denova codebase.

## Core Concepts & Jargon

### Project & Workspace
A **Project** is the primary organizational unit in Denova, representing a novel or a specific creative work. It maps to a physical directory on the user's filesystem [CHANGELOG.md:17-18](). The **Workspace** refers to the active environment where the user interacts with a project, including open tabs, agent sessions, and the file tree.
*   **Implementation**: Project-scoped requests are handled via the `ProjectScopeMiddleware` in the backend [internal/api/routes.go:41-41]().
*   **Key File**: `.denova/config.toml` inside the project directory stores project-specific overrides [config.toml:1-5]().

### Agent & Session
An **Agent** is a provider-neutral execution entity capable of calling tools and interacting with LLMs [README.md:57-57](). A **Session** is a single conversation instance within an agent's scope, persisting history and settings like `thinking_level` [CHANGELOG.md:19-20]().
*   **Code Pointers**: `AgentUIMessage` [web/src/lib/agent-ui.ts:1-10]() defines the wire format; `AgentChatPane` [web/src/components/Chat/AgentChatPane.tsx:1-37]() manages the UI lifecycle.

### Skill
A **Skill** is a packaged set of instructions, tools, or sub-agent workflows that extend an agent's capabilities [README.md:6-6](). Skills can be installed from local directories, ZIP files, or remote GitHub repositories [internal/api/routes.go:84-89]().
*   **Storage**: Located in the `skills` directory, configurable via `DENOVA_SKILLS_DIR` [README.md:142-142]().

### Turn (Interactive Mode)
In **Game Mode**, a **Turn** represents a single exchange between the player and the Story Director. Unlike standard chat messages, turns are versioned and can branch [CHANGELOG.md:33-34]().
*   **Implementation**: `switchInteractiveTurnVersion` and `updateInteractiveTurnNarrative` manage the state of a specific turn [web/src/features/interactive/api.ts:21-21]().

### Story Director
The **Story Director** is a specialized agent responsible for maintaining narrative coherence, managing world rules, and responding to player choices in Game Mode [README.md:70-70]().
*   **Configuration**: Directors are composed of Narrative Styles, Event Packages, and TRPG Checks [README.md:72-72]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used for streaming LLM responses and agent activity to the frontend [internal/api/routes.go:114-114](). |
| **PTY** | Pseudo-Terminal | Used by the embedded terminal to manage shell processes [CHANGELOG.md:59-60](). |
| **GFM** | GitHub Flavored Markdown | The standard used for rendering assistant messages [web/src/components/Chat/MessageItem.test.tsx:114-114](). |
| **TTFT** | Time To First Token | A performance metric tracked in the Trajectory Inspector. |
| **TOML** | Tom's Obvious Minimal Language | The format used for `config.toml` settings [config/settings.go:13-13](). |

---

## Data Flow Diagrams

### Natural Language to Code Entity Mapping: Agent Execution
This diagram illustrates how a user's natural language prompt is transformed into code entities and executed by the Agent system.

```mermaid
graph TD
    UserPrompt["'Write a scene...' (User Prompt)"] --> |"POST /api/projects/:id/agent-chat/runs"| RunHandler["HandleAgentChatRun (internal/api/handlers)"]
    RunHandler --> |"Initiates"| Session["AgentSession (internal/app/chat_app_service.go)"]
    Session --> |"Context Assembly"| ContextAssembler["ContextAssembler (agent/context)"]
    ContextAssembler --> |"Injects AGENTS.md"| Instructions["Project Instructions (AGENTS.md)"]
    Session --> |"LLM Call"| ProviderAdapter["ProviderAdapter (agent/providers)"]
    ProviderAdapter --> |"Tool Call"| ToolRegistry["ToolRegistry (agent/tools)"]
    ToolRegistry --> |"Execution"| WriteTool["WriteFileTool (agent/tools/fs)"]
    WriteTool --> |"Result"| SSE["SSE Stream (AgentUIMessage)"]
    SSE --> |"Render"| MessageItem["MessageItem.tsx"]
```
**Sources**: [internal/api/routes.go:112-114](), [web/src/components/Chat/MessageItem.tsx:60-60](), [CHANGELOG.md:23-24]().

### Natural Language to Code Entity Mapping: Interactive Story Turn
This diagram shows how a player's action in Game Mode triggers the Story Director pipeline.

```mermaid
graph LR
    PlayerAction["'I draw my sword.'"] --> |"runInteractiveDirector"| DirectorAPI["api.ts: runInteractiveDirector"]
    DirectorAPI --> |"POST /interactive/director/run"| DirectorHandler["HandleInteractiveDirectorRun"]
    DirectorHandler --> |"Load State"| StoryStateLedger["StoryStateLedger (internal/interactive)"]
    DirectorHandler --> |"Apply Rules"| RuleSystem["RuleSystem (internal/interactive)"]
    RuleSystem --> |"Narrative Generation"| NarrativeStyle["NarrativeStyle (features/interactive/narrative-style.ts)"]
    NarrativeStyle --> |"Stream Turn"| StoryStage["StoryStage.tsx"]
    StoryStage --> |"Accumulate"| LiveAccumulator["useLiveMessageAccumulator.ts"]
    LiveAccumulator --> |"Update UI"| TurnNavigator["TurnNavigator.tsx"]
```
**Sources**: [web/src/features/interactive/api.ts:21-21](), [web/src/features/interactive/components/StoryStage.tsx:40-45](), [README.md:72-72]().

---

## Domain Concepts Table

| Term | Code Entity / Pointer | Description |
| :--- | :--- | :--- |
| **Thinking Level** | `thinking_level` [web/src/features/settings/types.ts:225-225]() | Controls the reasoning intensity of models (e.g., DeepSeek R1). |
| **Actor State** | `ActorState` [internal/interactive/story_types.go]() | The data structure tracking character attributes, resources, and relationships in Game Mode. |
| **Change Group** | `WorkspaceChangeGroup` [internal/api/routes.go:67-68]() | A logical grouping of file changes made by an agent, used for review and undo. |
| **Lore Item** | `LoreItem` [internal/api/routes.go:52-55]() | A structured entry in the Lore Library (Character, Location, Rule). |
| **Trajectory** | `AgentRunTrace` [internal/api/routes.go:100-102]() | A detailed log of an agent's execution, including LLM prompts, tool calls, and latencies. |
| **Narrative Style** | `NarrativeStyle` [web/src/features/interactive/narrative-style.ts:9-9]() | Presets that define prose style, tone, and specific prompt slots for the Director. |

---

## Implementation Details: Layered Settings

Denova uses a layered configuration system to resolve the final value of any setting. The hierarchy is:
1.  **Default**: Hardcoded in the application.
2.  **Global**: Found in the system-wide `config.toml`.
3.  **User**: Saved in the user's profile (browser local storage or user-level config).
4.  **Workspace**: Found in the project's `.denova/config.toml` [config.toml:1-5]().
5.  **Environment**: OS environment variables starting with `DENOVA_` [README.md:150-154]().

### Settings Data Flow
```mermaid
graph TD
    Start["Request Setting X"] --> Env["Check Environment Variable"]
    Env -- "Not Found" --> WS["Check Workspace (.denova/config.toml)"]
    WS -- "Not Found" --> User["Check User Settings"]
    User -- "Not Found" --> Global["Check Global config.toml"]
    Global -- "Not Found" --> Default["Use Internal Default"]
    
    Env -- "Found" --> Final["Apply Value"]
    WS -- "Found" --> Final
    User -- "Found" --> Final
    Global -- "Found" --> Final
    Default -- "Found" --> Final
```
**Sources**: [config/settings.go:22-22](), [README.md:150-154](), [web/src/features/settings/use-layered-settings-draft.ts]().